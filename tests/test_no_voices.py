"""Voice Crucible comes without voices: everything works without them and says what to add."""

import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import soundfile as sf

from voicecrucible.core.config import Config
from voicecrucible.lethalfantasy import build, commands, story
from voicecrucible.lethalfantasy import profile as profile_mod
from voicecrucible.lethalfantasy.lines import SourceLine
from voicecrucible.watcher import tasks
from voicecrucible.watcher.server import Controls

REPO = Path(__file__).parents[1]


@pytest.fixture
def empty(tmp_path):
    target = tmp_path / "profiles" / "lethalfantasy"
    shutil.copytree(REPO / "profiles" / "lethalfantasy", target, ignore=shutil.ignore_patterns("*.wav"))
    return target


def test_the_repository_has_no_voices():
    r = subprocess.run(["git", "ls-files"], cwd=REPO, capture_output=True, text=True)
    if r.returncode != 0:
        pytest.skip("not a git checkout")
    audio = [f for f in r.stdout.splitlines() if f.lower().endswith((".wav", ".ogg", ".mp3", ".flac"))]
    assert [f for f in audio if not f.startswith("tests/data/")] == []


def test_a_release_with_voices_is_not_signed(tmp_path):
    sys.path.insert(0, str(REPO / "tools"))
    try:
        import sign_release
    finally:
        sys.path.pop(0)
    with zipfile.ZipFile(tmp_path / "r.zip", "w") as z:
        z.writestr("VoiceCrucible/profiles/lethalfantasy/voices/chatterbox/Akipo.wav", "x")
        z.writestr("VoiceCrucible/tests/data/profile/voices/Mira.wav", "x")
    assert len(sign_release.audio_in(tmp_path / "r.zip")) == 1
    with pytest.raises(SystemExit, match="NOT signed"):
        sign_release.sign(tmp_path / "key", tmp_path / "r.zip")


def test_watcher_works_and_adds_the_first_voices(empty, tmp_path):
    c = Controls(Config(base_dir=tmp_path), 5130, empty, root=tmp_path)
    st = c.status()
    assert st["voices_error"] == "" and st["engine_voices"]["chatterbox"]["ready"] == 0
    assert not any(v["exists"] for v in st["voices"])
    assert [v["character"] for v in st["voices"] if v["story_only"]] == ["Narrator"]
    clip = tmp_path / "clip.wav"
    sf.write(clip, np.zeros(24000 * 6, np.float32), 24000)
    c.action("/api/profile-new", {"name": "mine", "source": "lethalfantasy"},
             SimpleNamespace(profile="lethalfantasy", check_settings={}))
    for who in ("Akipo", "Narrator"):
        tasks.replace_voice(c.profile_folder, who, "chatterbox", str(clip))
    st = c.status()
    assert st["engine_voices"]["chatterbox"]["missing"] == ["RedTwin", "BlueTwin"]
    assert {v["character"] for v in st["voices"] if v["exists"]} == {"Akipo", "Narrator"}


def test_render_and_audiobook_explain_what_is_missing(empty, tmp_path, monkeypatch, caplog):
    profile = profile_mod.load(empty)
    monkeypatch.setattr(commands, "_load_profile", lambda *a: profile)
    monkeypatch.setattr(commands.lines, "read_export", lambda *a: [])
    monkeypatch.setattr(commands.build, "build", lambda *a, **k: build.BuildResult(missing_voices={"Akipo"}))
    args = SimpleNamespace(engine="chatterbox", lines=tmp_path, texts=None, only="", all=False, limit=0, dry_run=False)
    with caplog.at_level("INFO"):
        assert commands.render(Config(base_dir=tmp_path), args) == 1
    assert "comes without voices" in caplog.text.replace("\n", " ")
    with pytest.raises(FileNotFoundError, match="VOICES.md"):
        story.build_lines({}, story.load_config(empty), profile.lexicon, str)


def test_elevenlabs_needs_its_voice_id_but_no_clip(empty):
    data = json.loads((empty / "characters.json").read_text(encoding="utf-8"))
    data["Akipo"]["elevenlabs_voice_id"] = "v1"
    (empty / "characters.json").write_text(json.dumps(data), encoding="utf-8")
    profile = profile_mod.load(empty)
    assert build.can_speak(profile, "Akipo", "elevenlabs") and not build.can_speak(profile, "RedTwin", "elevenlabs")
    src = SourceLine.__new__(SourceLine)
    src.__dict__.update({f: "" for f in SourceLine.__dataclass_fields__})
    src.__dict__.update(key="AKIPO_DIALOGUE_X_1", character="Akipo", text="Hello there.", expression="Neutral")
    original, build.filters.is_voiced = build.filters.is_voiced, lambda s: True
    try:
        got = build.build(profile, [src], "elevenlabs", {}, lambda p: pytest.fail("no clip to add"))
    finally:
        build.filters.is_voiced = original
    assert len(got.lines) == 1 and got.lines[0].voice == ""
