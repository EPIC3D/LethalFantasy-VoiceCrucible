"""Which engine made each file of a voice pack: voices/<language>/pack.json, written next to the files it describes.

Some engines limit what may be done with their audio (Breeze: non-commercial only; ElevenLabs: depends on the plan).
In a mixed pack nobody could tell later which files that concerns, so every saved file is listed with its engine.
Files that were there before this list existed, or were copied in from elsewhere, count as "unknown" – never guessed.
"""

from __future__ import annotations

import json
import threading
import time
from collections import Counter
from collections.abc import Callable, Iterable
from pathlib import Path

from voicecrucible.core import log

_log = log.get(__name__)
_lock = threading.Lock()
FILE = "pack.json"
UNKNOWN = "unknown"
AUDIO = (".ogg", ".wav")
NOTES = {
    "chatterbox": "Chatterbox (MIT); the audio carries Resemble AI's inaudible watermark (marks it as AI-generated)",
    "qwen": "Qwen3-TTS (Apache-2.0)",
    "qwen_vc": "Qwen3-TTS (Apache-2.0), voice converted with Seed-VC (program and model GPL-3.0)",
    "breeze": "NON-COMMERCIAL ONLY: BreezeBlue Research and Non-Commercial License, also for the generated audio",
    "elevenlabs": "ElevenLabs' terms for the plan it was made with; free plan: NON-COMMERCIAL ONLY",
    "skip sound": "the profile's own skip_sound file, not rendered; the licence of that sound applies",
    "test": "test beeps, not a voice",
    UNKNOWN: "not recorded which engine made these files; check before you share them",
}
LIMITED = ("breeze", "elevenlabs", UNKNOWN)  # engines whose audio needs a look before sharing


def _place(file: Path) -> tuple[Path, str]:
    """(pack folder voices/<language>, '<CHARACTER>/<file>') of a voice file."""
    return file.parent.parent, f"{file.parent.name}/{file.name}"


def read(pack: Path) -> dict[str, str]:
    """{'<CHARACTER>/<file>': engine} of a pack folder; {} without a readable list."""
    try:
        files = json.loads((pack / FILE).read_text(encoding="utf-8")).get("files", {})
    except (OSError, ValueError, AttributeError):
        return {}
    return {str(k): str(v) for k, v in files.items()} if isinstance(files, dict) else {}


def engine_of(file: Path) -> str:
    """The engine that made one voice file ('unknown' when it is not listed)."""
    pack, name = _place(file)
    return read(pack).get(name, UNKNOWN)


def counts(pack: Path) -> dict[str, int]:
    """Voice files per engine as they are on disk now (backups, skipped takes and audiobook parts do not count)."""
    files = read(pack)
    found: Counter = Counter()
    for folder in (p for p in pack.iterdir() if p.is_dir() and not p.name.startswith("_")) if pack.is_dir() else ():
        for f in folder.iterdir():
            if f.suffix in AUDIO and ".bak." not in f.name and ".skipped." not in f.name:
                found[files.get(f"{folder.name}/{f.name}", UNKNOWN)] += 1
    return dict(sorted(found.items()))


def notes(engines: Iterable[str]) -> dict[str, str]:
    """Licence note per engine; an audiobook page made by several engines ('a+b') brings the note of each."""
    single = sorted({part for e in engines for part in e.split("+")})
    return {e: NOTES.get(e, "unknown engine; check its licence") for e in single}


def limited(engines: Iterable[str]) -> list[str]:
    """The engines among these whose audio needs a look before it is shared or sold."""
    return [e for e in notes(engines) if e in LIMITED or e not in NOTES]


def _update(pack: Path, change: Callable[[dict[str, str]], object]) -> None:
    """Read the list, apply `change(files)` and write it back atomically. A list that cannot be written never stops
    a render: the files then show as 'unknown', with a warning in the log."""
    with _lock:
        files = read(pack)
        change(files)
        data = {"about": "Which engine made each voice file (written by Voice Crucible). Keep it with the files.",
                "licence_notes": notes(files.values()), "files": dict(sorted(files.items()))}
        tmp = pack / (FILE + ".part")
        for attempt in range(5):  # Windows: another program may have the file open for a moment
            try:
                tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
                tmp.replace(pack / FILE)
                return
            except OSError as e:
                if attempt == 4:
                    _log.warning("could not write %s (%s) – the engine of the new files is not recorded", pack / FILE, e)
                time.sleep(0.05)


def saved(file: Path, engine: str, backup: Path | None = None) -> None:
    """A voice file was written with `engine`; `backup` = where the file before it was moved to."""
    saved_many([(file, engine, backup)])


def saved_many(items: list[tuple[Path, str, Path | None]]) -> None:
    """Like saved() for many files (one write per pack folder)."""
    for pack in {_place(f)[0] for f, _, _ in items}:
        def change(files: dict[str, str], pack: Path = pack) -> None:
            for file, engine, backup in items:
                if _place(file)[0] != pack:
                    continue
                name = _place(file)[1]
                if backup is not None:
                    files[_place(backup)[1]] = files.get(name, UNKNOWN)
                files[name] = engine or UNKNOWN
        _update(pack, change)


def moved(old: Path, new: Path) -> None:
    """A voice file was renamed (e.g. to .skipped)."""
    def change(files: dict[str, str]) -> None:
        files[_place(new)[1]] = files.pop(_place(old)[1], UNKNOWN)
    _update(_place(old)[0], change)


def swapped(a: Path, b: Path) -> None:
    """Two voice files changed places (Restore old)."""
    def change(files: dict[str, str]) -> None:
        x, y = _place(a)[1], _place(b)[1]
        files[x], files[y] = files.get(y, UNKNOWN), files.get(x, UNKNOWN)
    _update(_place(a)[0], change)


def removed(file: Path) -> None:
    """A voice file was deleted."""
    _update(_place(file)[0], lambda files: files.pop(_place(file)[1], None))
