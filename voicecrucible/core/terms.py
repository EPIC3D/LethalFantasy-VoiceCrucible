"""The licence terms a person accepts once before Voice Crucible works on a computer.

Accepted in the watcher (a check box at the first start) or on the command line (an explicit yes). The answer stays on
this computer, in work/terms_accepted.json. Raise VERSION only when the terms change in substance: everybody is then
asked again.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

VERSION = 1
FILE = "terms_accepted.json"
ROOT = Path(__file__).parents[2]
POINTS = (
    "Voice Crucible is free software under the MIT License, without any warranty. One file, the Seed-VC bridge, is under "
    "the GPL-3.0-or-later.",
    "The voice engines and models have their own licences, and some limit what you may do with the audio. Breeze: "
    "non-commercial use only. ElevenLabs: the terms of your plan; free plan: non-commercial use only.",
    "Use only voices you have the right or permission to use. Voice Crucible comes without voices.",
    "The game's texts, names and characters belong to its author, LadyAlice. Respect the author's rights when you make "
    "or share a voice pack.",
    "You are responsible for the voices you add and for what you make and share.",
)
DOCUMENTS = (("LICENSE (MIT)", "LICENSE"), ("Licences of all components", "docs/LICENSES.md"),
             ("GPL-3.0 (Seed-VC bridge)", "voicecrucible/vc_bridge/LICENSE-GPL-3.0.txt"))


def accepted(work: Path) -> bool:
    """True when the current terms were accepted on this computer."""
    try:
        return json.loads((work / FILE).read_text(encoding="utf-8")).get("version") == VERSION
    except (OSError, ValueError, AttributeError):
        return False


def accept(work: Path) -> None:
    """Remember the yes (version and time only, nothing about the person)."""
    work.mkdir(parents=True, exist_ok=True)
    data = {"version": VERSION, "accepted_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    (work / FILE).write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def documents() -> list[dict[str, str]]:
    """The full licence texts, so they can be read without the internet."""
    out = []
    for title, name in DOCUMENTS:
        try:
            text = (ROOT / name).read_text(encoding="utf-8")
        except OSError:
            text = f"This file is missing: {name}"
        out.append({"title": title, "text": text})
    return out


def ask(work: Path) -> bool:
    """Command line: show the terms once and ask. Without a terminal to answer, the answer is no."""
    if accepted(work):
        return True
    print("LICENCE TERMS – please read:\n" + "\n".join(f"  {i}. {p}" for i, p in enumerate(POINTS, 1)))
    print("Full texts: " + ", ".join(name for _, name in DOCUMENTS))
    if not sys.stdin or not sys.stdin.isatty():
        print("Not accepted yet: accept them in the watcher, or run this command in a console window.")
        return False
    if input("I have read and accept the licence terms [y/N] ").strip().lower() not in ("y", "yes"):
        print("Not accepted – nothing was started.")
        return False
    accept(work)
    return True
