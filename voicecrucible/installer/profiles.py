"""Profile packs: install a profile zip into profiles/<name>/, update it without losing your changes, list them.

A pack is a zip with one top folder holding profile.json (name, version, ...), characters.json, emotions.json,
expressions.json, pronunciation.json, director_brief.md and voices/. Installing over an existing profile first
copies the old one to profiles/<name>.backup-<date>/, and keeps reference voices the new pack does not bring.
"""

from __future__ import annotations

import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

from voicecrucible.core import log
from voicecrucible.installer import layout

_log = log.get("profile")
MAX_FILES, MAX_UNPACKED_BYTES = 5000, 1024 ** 3  # far above any real profile; stops a zip bomb
REQUIRED = ("profile.json", "characters.json", "emotions.json", "expressions.json", "pronunciation.json")


class ProfileError(RuntimeError):
    """The pack is not a valid profile; nothing was changed."""


def profiles_dir(root: Path = layout.ROOT) -> Path:
    """Where profiles live."""
    return root / "profiles"


def _manifest(zf: zipfile.ZipFile) -> tuple[str, dict]:
    """Top folder and profile.json of a pack, after checking that every required file is there."""
    tops = {n.split("/")[0] for n in zf.namelist() if n.strip("/")}
    if len(tops) != 1:
        raise ProfileError("a profile pack must contain exactly one folder")
    top = tops.pop()
    missing = [f for f in REQUIRED if f"{top}/{f}" not in zf.namelist()]
    if missing:
        raise ProfileError(f"not a profile pack – missing: {', '.join(missing)}")
    meta = json.loads(zf.read(f"{top}/profile.json"))
    name = str(meta.get("name", ""))
    if not name or not name.replace("-", "").replace("_", "").isalnum() or name == "template":
        raise ProfileError(f"invalid profile name {name!r}")
    return top, meta


def _check(zf: zipfile.ZipFile, top: str, target: Path) -> None:
    """Refuse a pack before anything is written: too big, files outside the profile, or a profile that points to files
    outside its own folder (a pack can come from anybody)."""
    from voicecrucible.lethalfantasy.profile import UnsafeProfile, inside
    members = zf.infolist()
    if len(members) > MAX_FILES or sum(m.file_size for m in members) > MAX_UNPACKED_BYTES:
        raise ProfileError("the pack is far too big for a profile")
    for m in members:
        if not m.is_dir() and target.resolve() not in (target / m.filename[len(top) + 1:]).resolve().parents:
            raise ProfileError(f"unsafe path in pack: {m.filename}")
    try:
        characters = json.loads(zf.read(f"{top}/characters.json"))
        paths = [p for name, c in characters.items() if not name.startswith("_") for p in c.get("voices", {}).values()]
        if f"{top}/story.json" in zf.namelist():
            paths += json.loads(zf.read(f"{top}/story.json")).get("voices", {}).values()
        for p in paths:
            inside(target, p)
    except UnsafeProfile as e:
        raise ProfileError(str(e)) from None
    except (AttributeError, TypeError) as e:
        raise ProfileError(f"characters.json or story.json is not valid: {e}") from None


def install(pack: Path, root: Path = layout.ROOT) -> tuple[dict, Path | None]:
    """Install or update a profile pack; returns its profile.json and the backup folder (if one was made)."""
    with zipfile.ZipFile(pack) as zf:
        top, meta = _manifest(zf)
        target = profiles_dir(root) / meta["name"]
        _check(zf, top, target)
        backup = None
        if target.exists():
            backup = target.with_name(f"{target.name}.backup-{datetime.now():%Y%m%d-%H%M%S}")
            shutil.copytree(target, backup)
        for member in zf.infolist():
            rel = member.filename[len(top) + 1:]
            if not rel or member.is_dir():
                continue
            out = (target / rel).resolve()
            if target.resolve() not in out.parents:
                raise ProfileError(f"unsafe path in pack: {member.filename}")
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(zf.read(member))
    return meta, backup


BUNDLED = ("template", "lethalfantasy")  # shipped with Voice Crucible and replaced by program updates


def new_profile(name: str, root: Path = layout.ROOT, source: str = "template") -> Path:
    """Create profiles/<name>: an empty start from the template, or an editable copy of another profile."""
    if not name.replace("-", "").replace("_", "").isalnum() or name in BUNDLED:
        raise ProfileError(f"choose another name than {name!r} (letters, digits, - and _; "
                           f"not {' or '.join(BUNDLED)}, those are bundled)")
    target = profiles_dir(root) / name
    if target.exists():
        raise ProfileError(f"profile '{name}' already exists: {target}")
    src = profiles_dir(root) / source
    if not (src / "characters.json").exists():
        raise ProfileError(f"there is no profile '{source}' to copy")
    shutil.copytree(src, target, ignore=shutil.ignore_patterns(".gitignore"))
    meta = json.loads((target / "profile.json").read_text(encoding="utf-8"))
    meta.update(name=name, title=name, version="1.0.0", description=f"Created from '{source}'.")
    (target / "profile.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    chars = json.loads((target / "characters.json").read_text(encoding="utf-8"))
    if source == "template":  # empty start: speakers are added from the game export
        chars = {k: v for k, v in chars.items() if k.startswith("_")}
    if source in BUNDLED and "_comment" in chars:  # the copy is the user's own: no "do not edit" note
        chars["_comment"] = (f"Your own profile (copied from '{source}'); edit freely, program updates never change it. "
                             "folder = the plugin's voice pack folder; voices = reference clip per engine.")
    (target / "characters.json").write_text(json.dumps(chars, indent=2) + "\n", encoding="utf-8")
    for engine in ("chatterbox", "acting"):
        (target / "voices" / engine).mkdir(parents=True, exist_ok=True)
    return target


def new_command(name: str | None, source: str = "template") -> int:
    """`crucible profile new <name> [--from <profile>]`."""
    if not name:
        _log.error("give the profile a name: crucible profile new my-voices [--from lethalfantasy]")
        return 1
    try:
        target = new_profile(name, source=source)
    except (ProfileError, OSError) as e:
        _log.error("%s", e)
        return 1
    _log.info("profile created: %s – use it with [render] profile = \"%s\" in voicecrucible.toml", target, name)
    if source == "template":
        _log.info("next: 'crucible render --lines <export> --dry-run' adds the game's speakers to characters.json; "
                  "then put one reference clip per speaker into %s (file names are shown)",
                  target / "voices" / "chatterbox")
    return 0


def installed(root: Path = layout.ROOT) -> list[dict]:
    """profile.json of every installed profile (backups excluded)."""
    out = []
    for folder in sorted(profiles_dir(root).glob("*/profile.json")):
        if ".backup-" not in folder.parent.name:
            meta = json.loads(folder.read_text(encoding="utf-8"))
            meta["folder"] = folder.parent.name
            out.append(meta)
    return out


def install_command(pack: Path | None) -> int:
    """`crucible profile install <zip>`."""
    if pack is None or not pack.exists():
        _log.error("give the profile pack zip: crucible profile install <file.zip>")
        return 1
    try:
        meta, backup = install(pack)
    except (ProfileError, zipfile.BadZipFile, ValueError, OSError) as e:
        _log.error("profile not installed: %s", e)
        return 1
    _log.info("profile '%s' %s installed (%s)", meta["name"], meta.get("version", "?"), meta.get("title", ""))
    if backup is not None:
        _log.info("the previous version (with your changes) is kept in %s", backup)
    _log.info("use it with [render] profile = \"%s\" (the default is \"lethalfantasy\")", meta["name"])
    return 0


def list_command(active: str) -> int:
    """`crucible profile list`."""
    for meta in installed():
        mark = "*" if meta["folder"] == active else " "
        print(f"{mark} {meta['folder']:<20} {meta.get('version', '?'):<8} {meta.get('title', '')}")
    print("(* = active, set with [render] profile)")
    return 0
