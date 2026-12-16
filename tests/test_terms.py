"""Nothing works before the licence terms are accepted on this computer."""

import http.client
import json
import socket
import threading

import pytest

from voicecrucible import cli
from voicecrucible.coordinator import app
from voicecrucible.coordinator import run as coordinator_run
from voicecrucible.core import terms
from voicecrucible.core.config import Config
from voicecrucible.core.jobs import Line
from voicecrucible.watcher import server as watcher_server


@pytest.fixture
def watcher(tmp_path):
    state = coordinator_run.build_state(Config(base_dir=tmp_path))
    state.need_terms = True
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = watcher_server.make_server(state, port)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def call(method, path, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        conn.request(method, path, json.dumps(body or {}), {"X-Voice-Crucible": "1"})
        r = conn.getresponse()
        answer = r.status, json.loads(r.read())
        conn.close()
        return answer
    yield state, call
    server.shutdown()
    server.server_close()
    state.queue.close()


def test_nothing_works_before_the_yes(watcher):
    state, call = watcher
    state.queue.add("test", [Line(key="K", character="C", text="t")])
    assert call("GET", "/api/terms")[1]["accepted"] is False
    assert call("POST", "/api/pairing-code")[0] == 403
    assert app._claim(state, "w", {}, "127.0.0.1")[1] == {"job": None}
    assert call("POST", "/api/accept-terms", {"accepted": False})[0] == 400  # the box is not ticked
    assert not state.terms_ok()
    assert call("POST", "/api/accept-terms", {"accepted": True})[0] == 200
    assert call("GET", "/api/terms")[1]["accepted"] is True and call("POST", "/api/pairing-code")[0] == 200
    assert app._claim(state, "w", {}, "127.0.0.1")[1]["job"] is not None


def test_full_texts_are_there():
    texts = [d["text"] for d in terms.documents()]
    assert "MIT License" in texts[0] and "Breeze" in texts[1] and "GNU GENERAL PUBLIC LICENSE" in texts[2]


def test_changed_terms_are_asked_again(tmp_path, monkeypatch):
    terms.accept(tmp_path)
    assert terms.accepted(tmp_path)
    monkeypatch.setattr(terms, "VERSION", terms.VERSION + 1)
    assert not terms.accepted(tmp_path)


def test_command_line_asks_too(tmp_path, monkeypatch, capsys):
    assert terms.ask(tmp_path) is False  # no terminal to answer: no
    assert "LICENCE TERMS" in capsys.readouterr().out
    monkeypatch.setattr(terms.sys, "stdin", type("Tty", (), {"isatty": lambda self: True})())
    monkeypatch.setattr("builtins.input", lambda _: "y")
    assert terms.ask(tmp_path) and terms.accepted(tmp_path)
    assert {"pair", "render", "direct"} <= cli.NEED_TERMS and "worker" not in cli.NEED_TERMS
