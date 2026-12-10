"""ElevenLabs (cloud, paid; EXPERIMENTAL, untested with a real account): text to speech over its HTTPS API.

Runs on any worker, no GPU needed for the voice (the quality checks still run on the worker). The API key is read
from the environment variable ELEVENLABS_API_KEY on the worker – never from a file, never logged, never sent to the
coordinator. The game's text leaves your network: `crucible render --engine elevenlabs` asks first.

Line params (set by the line builder from the profile): voice_id (an ElevenLabs voice of the character), tags (audio
tags from the direction, e.g. "[shouting] [urgent]"), model_id, voice_settings. ElevenLabs bills per character; the
engine checks the account's remaining characters before each batch and stops instead of going over.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np

from voicecrucible.core import log
from voicecrucible.core.jobs import Line
from voicecrucible.engines.base import Audio, Engine, seed_for, spoken_text

_log = log.get(__name__)

API = "https://api.elevenlabs.io"
KEY_ENV = "ELEVENLABS_API_KEY"
LIMIT_ENV = "ELEVENLABS_MAX_CHARACTERS"  # optional: stop after this many characters in one worker run
MODEL = "eleven_v3"  # audio tags; 5,000 characters per request
SAMPLE_RATE = 24000
FORMAT = f"pcm_{SAMPLE_RATE}"  # raw 16-bit mono: no decoder needed (44.1 kHz PCM needs a Pro plan)
VOICE_SETTINGS = {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "speed": 1.0}
TIMEOUT = 120


class ElevenLabsError(RuntimeError):
    """The API refused the request (no key, wrong key, no characters left, unknown voice)."""


def spoken_with_tags(line: Line) -> str:
    """What ElevenLabs gets: the direction's audio tags, then the line ("[nervous] [softly] Oh... hi")."""
    tags = str(line.params.get("tags", "")).strip()
    text = spoken_text(line)
    return f"{tags} {text}" if tags else text


class ElevenLabsEngine(Engine):
    """Eleven v3 over HTTPS, one request per line."""

    name = "elevenlabs"
    batch_lines = 4  # small jobs: a stop takes effect quickly, a refused key fails fast

    def __init__(self, api: str = API) -> None:
        self.api = api.rstrip("/")
        self._key = ""
        self._used = 0
        self._limit = 0

    def load(self, device: str) -> None:
        """Read the key from the environment and check it (and the characters left) once."""
        self._key = os.environ.get(KEY_ENV, "").strip()
        if not self._key:
            raise ElevenLabsError(f"engine 'elevenlabs' needs your API key in the environment variable {KEY_ENV} on "
                                  "this worker (setx ELEVENLABS_API_KEY \"...\", then start the worker again)")
        self._limit = int(os.environ.get(LIMIT_ENV, "0") or 0)
        left = self.characters_left()
        _log.info("ElevenLabs: %s characters left in this billing period", "unknown" if left is None else left)

    def subscription(self) -> dict:
        """The account's character usage: used, limit, left and when it starts again (unix time or None)."""
        sub = self._request("GET", "/v1/user/subscription")
        used, limit = int(sub.get("character_count", 0)), int(sub.get("character_limit", 0))
        return {"used": used, "limit": limit, "left": max(0, limit - used),
                "reset": sub.get("next_character_count_reset_unix"), "tier": str(sub.get("tier", ""))}

    def characters_left(self) -> int | None:
        """Characters left in the account's billing period, or None when the account does not say."""
        sub = self._request("GET", "/v1/user/subscription")
        try:
            return int(sub["character_limit"]) - int(sub["character_count"])
        except (KeyError, TypeError, ValueError):
            return None

    def render(self, lines: list[Line], voices: dict[str, Path]) -> list[Audio]:
        texts = [spoken_with_tags(ln) for ln in lines]
        need = sum(len(t) for t in texts)
        if self._limit and self._used + need > self._limit:
            raise ElevenLabsError(f"ElevenLabs: the limit of {self._limit} characters for this worker run "
                                  f"({LIMIT_ENV}) is reached – {self._used} used")
        left = self.characters_left()
        if left is not None and left < need:
            raise ElevenLabsError(f"ElevenLabs: only {left} characters left in your plan, this batch needs {need} – "
                                  "stopped before going over")
        out = []
        for line, text in zip(lines, texts, strict=True):
            voice_id = str(line.params.get("voice_id", "")).strip()
            if not voice_id:
                raise ElevenLabsError(f"{line.file_stem}: no ElevenLabs voice for this character (elevenlabs_voice_id "
                                      "in the profile's characters.json – see docs/ELEVENLABS.md)")
            body = {"text": text, "model_id": line.params.get("model_id", MODEL),
                    "voice_settings": {**VOICE_SETTINGS, **(line.params.get("voice_settings") or {})},
                    "seed": seed_for(line) % 4_294_967_295}
            pcm = self._request("POST", f"/v1/text-to-speech/{voice_id}?output_format={FORMAT}", body, raw=True)
            self._used += len(text)
            samples = np.frombuffer(pcm[: len(pcm) // 2 * 2], dtype="<i2").astype(np.float32) / 32768.0
            out.append(Audio(samples, SAMPLE_RATE))
        return out

    def _request(self, method: str, path: str, body: dict | None = None, raw: bool = False):
        """One API call with the key header; busy/rate-limited answers are retried, refusals explained."""
        data = json.dumps(body).encode() if body is not None else None
        headers = {"xi-api-key": self._key, "Content-Type": "application/json"}
        for wait in (5, 20, 60, None):
            req = urllib.request.Request(self.api + path, data=data, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                    payload = r.read()
                    return payload if raw else json.loads(payload)
            except urllib.error.HTTPError as e:
                detail = e.read()[:300].decode("utf-8", "replace")
                if e.code in (429, 500, 502, 503) and wait is not None:
                    _log.warning("ElevenLabs answered %d – trying again in %d s", e.code, wait)
                    time.sleep(wait)
                    continue
                raise ElevenLabsError(_explain(e.code, detail)) from None
            except (urllib.error.URLError, ConnectionError, TimeoutError) as e:  # a dropped connection is retried
                if wait is None:
                    raise ElevenLabsError(f"ElevenLabs not reachable: {getattr(e, 'reason', e)}") from None
                time.sleep(wait)
        raise ElevenLabsError("ElevenLabs not reachable")


def _explain(code: int, detail: str) -> str:
    """A refusal in plain words (the key itself is never part of the message)."""
    if code == 401 and "quota" in detail.lower():
        return "ElevenLabs: no characters left in your plan (quota exceeded)"
    if code == 401:
        return f"ElevenLabs refused the API key ({KEY_ENV}) – check it in your ElevenLabs profile"
    if code == 402 and "library" in detail.lower():
        return ("ElevenLabs: Voice Library voices need a paid plan through the API (the free plan can use them only on "
                "the website) – upgrade, or design a voice with 'crucible elevenlabs design'")
    if code == 402:
        return f"ElevenLabs: this needs a paid plan ({detail})"
    if code == 404:
        return f"ElevenLabs: voice not found – check elevenlabs_voice_id in characters.json ({detail})"
    return f"ElevenLabs API error {code}: {detail}"


ENGINE = ElevenLabsEngine
