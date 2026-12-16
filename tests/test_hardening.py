"""Security rules and the list of engines per voice file: what a hostile worker, coordinator or profile must not do."""

import http.client
import io
import json
import socket
import ssl
import threading
import zipfile
from types import SimpleNamespace

import pytest

from voicecrucible.coordinator import app, results
from voicecrucible.coordinator import run as coordinator_run
from voicecrucible.coordinator.scheduler import clean_gpus
from voicecrucible.core import packinfo, protocol
from voicecrucible.core.config import Config
from voicecrucible.core.jobs import Line
from voicecrucible.installer import diagnose, profiles, update
from voicecrucible.lethalfantasy import profile as profile_mod
from voicecrucible.watcher import server as watcher_server
from voicecrucible.worker import client, identity
from voicecrucible.worker.transport import Connection


@pytest.fixture
def running(tmp_path):
    cfg = Config(base_dir=tmp_path)
    state = coordinator_run.build_state(cfg)
    r = coordinator_run.RunningCoordinator(state, 0, 0, None)
    r.start()
    cfg.coordinator.port = r.api_port
    yield cfg, state, r
    r.stop()


def test_only_known_gpu_fields_reach_the_page():
    evil = "<img src=x onerror=alert(1)>"
    got = clean_gpus([{"name": "RTX", "utilization_pct": evil, "temperature_c": 60, "headroom_c": float("nan"),
                       "thermal_slowdown": evil, "extra": evil, "memory_total_mb": True}, "no dict"])
    assert got == [{"name": "RTX", "temperature_c": 60}]


def test_silent_client_does_not_block_workers(running):
    cfg, state, r = running
    ident = client.pair(cfg, state.pairing.new_code(), f"127.0.0.1:{r.api_port}")
    with socket.create_connection(("127.0.0.1", r.api_port)):  # connects and says nothing
        conn = Connection("127.0.0.1", r.api_port, ident.fingerprint, ident.token, timeout=5)
        assert conn.post("/api/heartbeat", {})[0] == 200


def test_connections_per_address_are_limited(running, monkeypatch):
    _, _, r = running
    monkeypatch.setattr(app, "MAX_CONNECTIONS_PER_ADDRESS", 2)
    assert [r.api.verify_request(None, ("192.168.1.5", 1)) for _ in range(3)] == [True, True, False]
    assert r.api.verify_request(None, ("192.168.1.6", 1)) and not r.api.verify_request(None, ("8.8.8.8", 1))


@pytest.mark.parametrize("path, status", [("/api/result", 401), ("/api/pair", 413)])
def test_big_body_is_refused_before_it_is_read(running, path, status):
    _, _, r = running
    conn = http.client.HTTPSConnection("127.0.0.1", r.api_port, context=ssl._create_unverified_context(), timeout=10)
    conn.putrequest("POST", path)
    conn.putheader("Content-Length", str(200 * 1024 * 1024))
    conn.endheaders()
    conn.send(b" " * app.MAX_SMALL_BODY_BYTES)  # the rest never comes – the answer does not wait for it
    assert conn.getresponse().status == status
    conn.close()


def test_worker_refuses_a_coordinator_that_does_not_know_the_code(running, monkeypatch):
    cfg, state, r = running
    monkeypatch.setattr(state.pairing, "pair_mutual", lambda *a: ("token", "0" * 64))  # accepts anything
    with pytest.raises(client.PairingError, match="did not prove"):
        client.pair(cfg, "WRONG-CODE9", f"127.0.0.1:{r.api_port}")
    assert not identity.load(client.identity_path(cfg)).paired  # nothing was saved
    assert protocol.coordinator_proof("C", "f", "w", "t") != protocol.pairing_proof("C", "f", "w")


@pytest.mark.parametrize("bad", ["../x.wav", "voices/../../x.wav", "C:/x.wav", "C:x.wav", "/x.wav", "\\\\host\\share\\x.wav",
                                 "//host/share/x.wav", "voices\\..\\..\\x.wav", "a.wav:stream", ""])
def test_profile_cannot_point_outside_its_folder(tmp_path, bad):
    with pytest.raises(profile_mod.UnsafeProfile):
        profile_mod.inside(tmp_path, bad)
    files = {"profile.json": {"name": "evil"}, "emotions.json": {}, "expressions.json": {}, "pronunciation.json": {},
             "characters.json": {"A": {"folder": "A", "prefix": "A_", "voices": {"chatterbox": bad}}}}
    with zipfile.ZipFile(tmp_path / "p.zip", "w") as z:
        for name, data in files.items():
            z.writestr(f"evil/{name}", json.dumps(data))
    with pytest.raises(profiles.ProfileError):
        profiles.install(tmp_path / "p.zip", tmp_path)
    assert not (tmp_path / "profiles").exists()  # refused before anything was written


def test_normal_profile_paths_work(tmp_path):
    for good in ("voices/chatterbox/Mira.wav", "voices\\chatterbox\\Mira.wav"):
        assert profile_mod.inside(tmp_path, good) == tmp_path / "voices" / "chatterbox" / "Mira.wav"


def test_watcher_sends_security_headers(running):
    _, state, _ = running
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = watcher_server.make_server(state, port)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    conn.request("GET", "/")
    r = conn.getresponse()
    assert r.status == 200 and r.getheader("X-Frame-Options") == "DENY"
    assert "frame-ancestors 'none'" in r.getheader("Content-Security-Policy")
    conn.close()
    server.shutdown()
    server.server_close()


def test_update_and_rollback_leave_the_users_own_files_alone(tmp_path):
    (tmp_path / "app.py").write_text("old")
    (tmp_path / "my_notes.txt").write_text("mine")
    (tmp_path / "my_backup").mkdir()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("VoiceCrucible/voicecrucible/__init__.py", '__version__ = "9.0.0"\n')
        z.writestr("VoiceCrucible/app.py", "new")
        z.writestr("VoiceCrucible/added.py", "new")
    for _ in range(2):  # the second update deletes previous\ of the first one
        update.install(buf.getvalue(), tmp_path)
        assert (tmp_path / "my_notes.txt").read_text() == "mine" and (tmp_path / "my_backup").is_dir()
    (tmp_path / "previous" / "app.py").write_text("old")
    (tmp_path / "previous" / "added.py").unlink()  # as if the release had brought it for the first time
    update.rollback(tmp_path)
    assert (tmp_path / "app.py").read_text() == "old" and not (tmp_path / "added.py").exists()
    assert (tmp_path / "my_notes.txt").read_text() == "mine" and (tmp_path / "my_backup").is_dir()


def test_diagnose_hides_ipv6_mac_and_other_computers(tmp_path):
    cfg = Config(base_dir=tmp_path)
    (tmp_path / "work" / "coordinator").mkdir(parents=True)
    (tmp_path / "work" / "coordinator" / "workers.json").write_text(json.dumps({"1": {"name": "GAMER-PC2"}}))
    out = diagnose.redact("12:34:56 worker 'gamer-pc2' from fe80::1a2b:3c4d%12, [2001:db8::1]:5130, 00-1A-2b-3c-4d-5e; "
                          "torch::jit 2026-12-16 08:15:00", diagnose.other_names(cfg))
    for secret in ("gamer", "fe80", "2001:db8", "1A-2b"):
        assert secret.lower() not in out.lower()
    assert "12:34:56" in out and "torch::jit" in out and "2026-12-16 08:15:00" in out


def test_pack_list_follows_every_file(tmp_path):
    a, pack = Line(key="K", character="MIRA", text="x"), tmp_path / "voices" / "en"
    f = results.save(tmp_path, "en", a, "ogg", b"1", "chatterbox")
    results.save(tmp_path, "en", a, "ogg", b"2", "breeze")
    old = f.with_name("K.bak.ogg")
    assert packinfo.read(pack) == {"MIRA/K.ogg": "breeze", "MIRA/K.bak.ogg": "chatterbox"}
    assert packinfo.counts(pack) == {"breeze": 1} and packinfo.limited(packinfo.counts(pack)) == ["breeze"]
    assert "NON-COMMERCIAL" in json.loads((pack / "pack.json").read_text(encoding="utf-8"))["licence_notes"]["breeze"]
    packinfo.swapped(f, old)
    assert packinfo.engine_of(f) == "chatterbox" and packinfo.engine_of(old) == "breeze"
    packinfo.removed(old)
    (f.parent / "FOUND.ogg").write_bytes(b"3")  # not made here: never guessed
    assert packinfo.counts(pack) == {"chatterbox": 1, "unknown": 1}
    (pack / "pack.json").write_text("broken")
    assert packinfo.read(pack) == {}


def test_watcher_says_when_the_numbers_are_from_another_pack(running, tmp_path):
    _, state, _ = running
    state.queue.add("test", [Line(key="K", character="MIRA", text="x")])
    job = state.queue.claim("w", 1)
    state.queue.note_run(str(state.output_root), state.profile, job.engine)
    path = results.save(state.output_root, "en", job.lines[0], "ogg", b"x", "test")
    state.queue.finish(job.job_id, job.lines[0].uid, True, output=path.relative_to(state.output_root).as_posix())
    st = watcher_server.status(state)
    assert st["earlier_run"] is None and st["output"]["engines"] == {"test": 1}
    here, state.output_root = state.output_root, tmp_path / "another"
    st = watcher_server.status(state)
    assert st["earlier_run"] == {"output": str(here), "profile": state.profile, "engines": ["test"]}
    assert st["output"]["engines"] == {}
    state.queue.reset_progress()
    assert watcher_server.status(state)["earlier_run"] is None


def test_report_names_the_engine(tmp_path, capsys):
    from voicecrucible.core.queue import JobQueue
    from voicecrucible.lethalfantasy import commands
    cfg = Config(base_dir=tmp_path)
    q = JobQueue(tmp_path / "work" / "coordinator" / "queue.sqlite", max_attempts=1)
    line = Line(key="K", character="MIRA", text="x")
    q.add("breeze", [line])
    job = q.claim("w", 1)
    q.finish(job.job_id, job.lines[0].uid, False, "bad start")
    q.close()
    results.save(tmp_path / "output", "en", line, "ogg", b"x", "breeze")
    commands.report(cfg, SimpleNamespace())
    rows = (tmp_path / "output" / "report.tsv").read_text(encoding="utf-8").splitlines()
    assert rows[0].endswith("\tengine") and rows[1].endswith("bad start\tbreeze")
    assert "NON-COMMERCIAL" in capsys.readouterr().out


def test_model_versions_are_pinned():
    import re

    from voicecrucible.engines import breeze, chatterbox, qwen
    assert set(qwen.REVISIONS) == set(qwen.MODELS)
    assert all(re.fullmatch(r"[0-9a-f]{40}", r) for r in [*qwen.REVISIONS.values(), breeze.MODEL_REVISION,
                                                         chatterbox.MODEL_REVISION])


def test_worker_waits_in_short_steps_so_ctrl_c_is_noticed():
    import threading
    import time
    from types import SimpleNamespace

    from voicecrucible.worker.client import WorkerClient

    class Stop(threading.Event):
        waits: list = []

        def wait(self, timeout=None):
            self.waits.append(timeout)
            return super().wait(timeout)
    stop = Stop()
    start = time.monotonic()
    WorkerClient._wait(SimpleNamespace(stop=stop), 0.7)
    assert time.monotonic() - start >= 0.69 and max(stop.waits) <= 0.5
    stop.set()
    WorkerClient._wait(SimpleNamespace(stop=stop), 60)
    assert time.monotonic() - start < 5


def test_the_cannon_opens_only_the_pack_folder(running, monkeypatch):
    import urllib.error
    import urllib.request
    _, state, _ = running
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = watcher_server.make_server(state, port)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    opened = []
    monkeypatch.setattr(watcher_server, "_reveal", opened.append)

    def post(body):
        req = urllib.request.Request(f"http://127.0.0.1:{port}/api/reveal", json.dumps(body).encode(),
                                     {"X-Voice-Crucible": "1", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=10) as answer:
                return answer.status
        except urllib.error.HTTPError as e:
            return e.code
    assert post({"pack": True}) == 404 and not opened  # nothing rendered yet
    (state.output_root / "voices").mkdir(parents=True)
    assert post({"pack": True, "path": "C:/Windows"}) == 200 and opened == [state.output_root / "voices"]
    assert post({"pack": "C:/Windows"}) == 404 and len(opened) == 1
    server.shutdown()
    server.server_close()
