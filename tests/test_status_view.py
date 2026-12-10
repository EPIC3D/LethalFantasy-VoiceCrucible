"""The read-only phone status view: only with its key, only GET, only numbers."""

import json
import threading
import urllib.error
import urllib.request

import pytest

from voicecrucible.coordinator import run as coordinator_run
from voicecrucible.core.config import Config
from voicecrucible.core.jobs import Line
from voicecrucible.watcher import status_view


@pytest.fixture
def view(tmp_path):
    state = coordinator_run.build_state(Config(base_dir=tmp_path))
    state.queue.add("test", [Line(key="SECRET_KEY_1", character="MIRA", text="A secret game line")])
    key = status_view.access_key(tmp_path)
    server = status_view.make_status_server(state, 0, key)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}", key
    server.shutdown()
    state.queue.close()


def _get(url, method="GET"):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method=method), timeout=5) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def test_needs_the_key(view):
    base, key = view
    assert _get(base + "/")[0] == 403
    assert _get(base + "/api/public?k=wrong")[0] == 403
    assert _get(base + "/?k=" + key)[0] == 200


def test_only_numbers_no_texts(view):
    base, key = view
    code, body = _get(base + "/api/public?k=" + key)
    data = json.loads(body)
    assert code == 200 and data["total"] == 1 and data["remaining"] == 1 and data["state"] == "running"
    assert data["attention"] and data["attention_text"] == "no worker online"
    assert b"secret" not in body.lower() and b"MIRA" not in body


def test_read_only(view):
    base, key = view
    assert _get(base + "/?k=" + key, method="POST")[0] == 405
    assert _get(base + "/api/pause?k=" + key)[0] == 404


def test_key_is_kept(tmp_path):
    assert status_view.access_key(tmp_path) == status_view.access_key(tmp_path)
    assert len(status_view.access_key(tmp_path)) >= 20
