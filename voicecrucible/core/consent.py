"""The question asked before the game's text leaves your network (cloud voice engines, an online AI director).

One wording everywhere – command line and watcher – so the person always reads the same two facts: the text goes to
a third party, and sending it needs the permission of whoever owns the text (for a game: its author).
"""

from __future__ import annotations

CONSENT = (
    "CLOUD / API MODE – please read:\n"
    "  1. The game's text (the lines being processed) is sent outside your network to {service}.\n"
    "  2. Sending that text to a third party needs the permission of the text's owner (for LethalFantasy: its "
    "author, LadyAlice). Use this mode only if you have that permission.\n"
    "You are responsible for this choice."
)
QUESTION = "I have read this and accept it – continue? [y/N] "


def ask(service: str, details: str = "") -> bool:
    """Print the notice (and details, e.g. how many lines) and return True only for an explicit yes. Without a
    terminal to answer (a script, a pipe) the answer is no – nothing is ever sent by default."""
    print(CONSENT.format(service=service))
    if details:
        print(details)
    try:
        return input(QUESTION).strip().lower() in ("y", "yes")
    except EOFError:
        return False
