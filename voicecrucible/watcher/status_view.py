"""Read-only status view for a phone on the local network (off by default: [coordinator] status_view = true).

A separate small server on its own port that answers only two GET requests – the page and a few numbers – and only
with the access key in the link (`/?k=...`, kept in work/coordinator/status_key.txt). It shows how far the render is
and whether something needs attention; no line texts, no file names, no controls. Everything that changes anything
stays in the watcher, which answers this computer only. Plain HTTP: the numbers are not secret, the key keeps
strangers out; anyone on the network who sees the link can watch the progress.
"""

from __future__ import annotations

import hmac
import json
import secrets
import socket
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from voicecrucible.coordinator.app import CoordinatorState
from voicecrucible.coordinator.discovery import is_local_address
from voicecrucible.core import log
from voicecrucible.watcher.server import SECURITY_HEADERS

_log = log.get(__name__)
_PAGE = Path(__file__).with_name("status.html")


def access_key(folder: Path) -> str:
    """The access key of the status link (made once, kept in the coordinator's work folder)."""
    file = folder / "status_key.txt"
    if not file.exists():
        file.write_text(secrets.token_urlsafe(16), encoding="utf-8")
    return file.read_text(encoding="utf-8").strip()


def lan_address() -> str:
    """This PC's address on the local network (no packet is sent: a UDP 'connect' only picks the route)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def public_status(state: CoordinatorState) -> dict:
    """Only what the phone shows: progress, state, and whether something needs attention."""
    counts = state.queue.progress_counts()
    total = sum(counts[k] for k in ("pending", "leased", "done", "failed"))
    remaining = counts["pending"] + counts["leased"]
    workers = state.registry.snapshot()
    online = [w for w in workers if w["online"]]
    speed = sum(w["lines_per_min"] for w in online)
    problems = state.queue.counts()["failed"]
    stuck = bool(remaining) and not online
    return {
        "done": counts["done"] + counts["failed"], "total": total, "remaining": remaining,
        "state": "paused" if state.registry.paused and remaining else "running" if remaining else "done" if total
        else "idle",
        "eta_seconds": round(remaining / speed * 60) if speed > 0 and remaining else None,
        "workers_online": len(online), "workers_busy": sum(1 for w in online if w.get("busy_lines")),
        "problems": problems, "attention": bool(problems) or stuck,
        "attention_text": "no worker online" if stuck else f"{problems} line(s) to check" if problems else "",
        "time": time.time(),
    }


def make_status_server(state: CoordinatorState, port: int, key: str) -> ThreadingHTTPServer:
    """The read-only status server on all interfaces (not started)."""
    page = _PAGE.read_bytes()

    class Handler(BaseHTTPRequestHandler):
        """GET / (the page) and GET /api/public (the numbers) – both only with the key; nothing else."""

        timeout = 15  # drop connections that send nothing

        def log_message(self, *args) -> None:  # no access log (it would show the key)
            pass

        def _send(self, code: int, body: bytes, ctype: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            for name, value in SECURITY_HEADERS.items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            url = urlsplit(self.path)
            given = parse_qs(url.query).get("k", [""])[0]
            if not hmac.compare_digest(given.encode(), key.encode()):
                self._send(403, b"Voice Crucible status: the link is missing its key - open the link shown in the "
                                b"watcher (System tab).", "text/plain; charset=utf-8")
                return
            if url.path == "/":
                self._send(200, page, "text/html; charset=utf-8")
            elif url.path == "/api/public":
                self._send(200, json.dumps(public_status(state)).encode(), "application/json")
            else:
                self._send(404, b"not found", "text/plain")

        def do_POST(self) -> None:  # noqa: N802 - this server never changes anything
            self._send(405, b"read-only", "text/plain")

    class Server(ThreadingHTTPServer):
        """Answers devices of the local network only, like the worker API."""

        daemon_threads = True

        def verify_request(self, request, client_address) -> bool:
            return is_local_address(client_address[0])

    return Server(("0.0.0.0", port), Handler)
