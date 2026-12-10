"""ElevenLabs engine against a fake API server (no real account, no network)."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np
import pytest

from voicecrucible.core.jobs import Line
from voicecrucible.engines import elevenlabs as el


class _Fake(BaseHTTPRequestHandler):
    left = 1000
    calls: list = []

    def log_message(self, *a):  # quiet
        pass

    def _send(self, code, body, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):  # noqa: N802
        if self.headers.get("xi-api-key") != "test-key":
            return self._send(401, b'{"detail": "invalid api key"}')
        self._send(200, json.dumps({"character_count": 10_000 - _Fake.left, "character_limit": 10_000}).encode())

    def do_POST(self):  # noqa: N802
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        _Fake.calls.append((self.path, body))
        if "/missing" in self.path:
            return self._send(404, b'{"detail": "voice not found"}')
        pcm = (np.ones(2400, dtype="<i2") * 1000).tobytes()  # 0.1 s at 24 kHz
        self._send(200, pcm, "audio/pcm")


@pytest.fixture()
def api(monkeypatch):
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Fake)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    _Fake.left, _Fake.calls = 1000, []
    monkeypatch.setenv(el.KEY_ENV, "test-key")
    monkeypatch.delenv(el.LIMIT_ENV, raising=False)
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def _line(text="Stand back!", **params):
    return Line(key="K_1", character="MIRA", text=text, params={"voice_id": "v123", "tags": "[shouting] [urgent]",
                                                              **params})


def test_renders_with_tags_seed_and_key(api):
    engine = el.ElevenLabsEngine(api)
    engine.load("cpu")
    audio = engine.render([_line()], {})
    assert audio[0].sample_rate == 24000 and len(audio[0].samples) == 2400
    assert abs(float(audio[0].samples[0]) - 1000 / 32768) < 1e-6
    path, body = _Fake.calls[-1]
    assert path == "/v1/text-to-speech/v123?output_format=pcm_24000"
    assert body["text"] == "[shouting] [urgent] Stand back!" and body["model_id"] == "eleven_v3"
    assert isinstance(body["seed"], int) and body["voice_settings"]["stability"] == 0.5


def test_no_key_is_a_clear_error(monkeypatch, api):
    monkeypatch.delenv(el.KEY_ENV)
    with pytest.raises(el.ElevenLabsError, match="ELEVENLABS_API_KEY"):
        el.ElevenLabsEngine(api).load("cpu")


def test_wrong_key_is_explained_without_the_key(monkeypatch, api):
    monkeypatch.setenv(el.KEY_ENV, "wrong-secret")
    with pytest.raises(el.ElevenLabsError) as e:
        el.ElevenLabsEngine(api).load("cpu")
    assert "refused the API key" in str(e.value) and "wrong-secret" not in str(e.value)


def test_stops_before_going_over_the_plan(api):
    engine = el.ElevenLabsEngine(api)
    engine.load("cpu")
    _Fake.left = 5
    with pytest.raises(el.ElevenLabsError, match="characters left"):
        engine.render([_line()], {})
    assert not _Fake.calls  # nothing was sent


def test_own_character_limit(monkeypatch, api):
    monkeypatch.setenv(el.LIMIT_ENV, "10")
    engine = el.ElevenLabsEngine(api)
    engine.load("cpu")
    with pytest.raises(el.ElevenLabsError, match="limit of 10"):
        engine.render([_line()], {})


def test_missing_voice(api):
    engine = el.ElevenLabsEngine(api)
    engine.load("cpu")
    with pytest.raises(el.ElevenLabsError, match="no ElevenLabs voice"):
        engine.render([_line(voice_id="")], {})
    with pytest.raises(el.ElevenLabsError, match="voice not found"):
        engine.render([_line(voice_id="missing")], {})


def test_tags_from_expression_and_direction():
    from types import SimpleNamespace
    from voicecrucible.lethalfantasy import emotions
    profile = SimpleNamespace(emotions={"sanitize": []})
    direction = {"energy": "5", "delivery": "urgent, strained voice with a hint of panic; very long cue words here"}
    assert emotions.elevenlabs_tags(profile, "Hurt", direction) == "[strained] [loudly] [urgent]"
    assert emotions.elevenlabs_tags(profile, "Neutral", None) == ""
    assert emotions.elevenlabs_tags(profile, "Sad", {"energy": "1"}) == "[sad] [softly]"


def test_set_voice_keeps_the_rest(tmp_path):
    from voicecrucible.lethalfantasy.cloud_voices import _set_voice
    f = tmp_path / "characters.json"
    f.write_text(json.dumps({"_comment": "x", "Mira": {"folder": "MIRA", "prefix": "MIRA_"}}), encoding="utf-8")
    _set_voice(f, "Mira", "abc")
    data = json.loads(f.read_text(encoding="utf-8"))
    assert data["Mira"] == {"folder": "MIRA", "prefix": "MIRA_", "elevenlabs_voice_id": "abc"} and data["_comment"] == "x"


def test_consent_needs_an_explicit_yes(monkeypatch, capsys):
    from voicecrucible.core import consent
    monkeypatch.setattr("builtins.input", lambda q: "y")
    assert consent.ask("ElevenLabs", "3 line(s)")
    shown = capsys.readouterr().out
    assert "outside your network" in shown and "permission of the text's owner" in shown and "3 line(s)" in shown
    monkeypatch.setattr("builtins.input", lambda q: "")
    assert not consent.ask("ElevenLabs")

    def no_terminal(q):
        raise EOFError
    monkeypatch.setattr("builtins.input", no_terminal)
    assert not consent.ask("ElevenLabs")  # nothing is sent without someone saying yes


def test_subscription_numbers(api):
    engine = el.ElevenLabsEngine(api)
    engine.load("cpu")
    sub = engine.subscription()
    assert sub["used"] == 9000 and sub["limit"] == 10_000 and sub["left"] == 1000


def test_sample_is_saved_and_set(api, tmp_path):
    from types import SimpleNamespace
    from voicecrucible.lethalfantasy import cloud_voices
    (tmp_path / "characters.json").write_text(json.dumps({"Mira": {"folder": "MIRA", "prefix": "MIRA_"}}), "utf-8")
    engine = el.ElevenLabsEngine(api)
    engine.load("cpu")
    rel = cloud_voices._sample(engine, SimpleNamespace(reference_text_short="Good morning."), tmp_path, "Mira", "v1")
    assert rel == "voices/elevenlabs/Mira.wav" and (tmp_path / rel).exists()
    cloud_voices._set_voice(tmp_path / "characters.json", "Mira", "v1", rel)
    data = json.loads((tmp_path / "characters.json").read_text("utf-8"))
    assert data["Mira"]["voices"] == {"elevenlabs": rel} and data["Mira"]["elevenlabs_voice_id"] == "v1"
