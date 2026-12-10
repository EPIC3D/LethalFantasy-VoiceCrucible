"""`crucible elevenlabs`: set up the characters' ElevenLabs voices (EXPERIMENTAL, untested with a real account).

  crucible elevenlabs usage                                   characters left in your plan
  crucible elevenlabs design --character Akipo --description "..."   design voices from a description (previews)
  crucible elevenlabs create --character Akipo --generated-id ID     keep one preview as the character's voice
  crucible elevenlabs set --character Akipo --voice-id ID            use a voice you already have in ElevenLabs

Voice Design works from a text description – no recording leaves your PC. The chosen voice's ID is written into the
active profile's characters.json (elevenlabs_voice_id). The key comes from ELEVENLABS_API_KEY only.
"""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path

from voicecrucible.coordinator.run import profile_dir
from voicecrucible.core import log
from voicecrucible.core.config import Config
from voicecrucible.engines.elevenlabs import ElevenLabsEngine, ElevenLabsError
from voicecrucible.lethalfantasy import profile as profile_mod

_log = log.get("crucible")
DESIGN_MODEL = "eleven_ttv_v3"
BUNDLED = "lethalfantasy"


def run(cfg: Config, args: argparse.Namespace, api: str = "") -> int:
    """Dispatch the sub-action; every ElevenLabs refusal becomes one clear line."""
    engine = ElevenLabsEngine(api) if api else ElevenLabsEngine()
    try:
        engine.load("cpu")  # reads and checks the key
        if args.action == "usage":  # load() has just logged the characters left
            return 0
        folder = profile_dir(cfg)
        profile = profile_mod.load(folder)
        if args.character not in profile.characters:
            _log.error("unknown character '%s' (profile has: %s)", args.character, ", ".join(profile.characters))
            return 1
        if args.action == "design":
            return _design(cfg, engine, args)
        if folder.name == BUNDLED:
            _log.error("the bundled profile '%s' is replaced by updates – make your own copy first "
                       "(crucible profile new <name> --from %s) and select it in [render] profile", BUNDLED, BUNDLED)
            return 1
        if args.action == "create":
            voice = engine._request("POST", "/v1/text-to-voice", {
                "voice_name": f"Voice Crucible – {args.character}", "generated_voice_id": args.generated_id,
                "voice_description": args.description or f"{args.character} (Voice Crucible)"})
            voice_id = voice["voice_id"]
        else:
            voice_id = args.voice_id
        sample = _sample(engine, profile, folder, args.character, voice_id)
        _set_voice(folder / "characters.json", args.character, voice_id, sample)
        _log.info("%s now speaks with ElevenLabs voice %s (characters.json); sample to listen to: %s",
                  args.character, voice_id, folder / sample if sample else "none")
        return 0
    except ElevenLabsError as e:
        _log.error("%s", e)
        return 1


def _design(cfg: Config, engine: ElevenLabsEngine, args: argparse.Namespace) -> int:
    """Ask Voice Design for previews and save them to listen to; prints their IDs for `create`."""
    if not args.description:
        _log.error("describe the voice with --description, e.g. \"young adult woman, warm, gentle and shy, "
                   "soft mid-range voice, American English\"")
        return 1
    body = {"voice_description": args.description, "model_id": DESIGN_MODEL}
    if args.text:
        body["text"] = args.text
    else:
        body["auto_generate_text"] = True
    answer = engine._request("POST", "/v1/text-to-voice/design", body)
    out = cfg.path(cfg.paths.work_dir) / "elevenlabs" / args.character
    out.mkdir(parents=True, exist_ok=True)
    for i, p in enumerate(answer.get("previews", []), 1):
        ext = "mp3" if "mpeg" in str(p.get("media_type", "audio/mpeg")) else "wav"
        file = out / f"preview_{i}_{p['generated_voice_id']}.{ext}"
        file.write_bytes(base64.b64decode(p["audio_base_64"]))
        _log.info("preview %d: %s  (keep it: crucible elevenlabs create --character %s --generated-id %s)",
                  i, file, args.character, p["generated_voice_id"])
    return 0


SAMPLE_FALLBACK = "Good morning! The weather changed again overnight, so I packed a warm jacket and a jar of honey."


def _sample(engine: ElevenLabsEngine, profile, folder: Path, character: str, voice_id: str) -> str:
    """Speak a short neutral text (the profile's short reference text) with the voice and save it in the profile as
    the character's elevenlabs reference: the watcher's Voices panel plays it and the voice-match check compares every
    take with it. Returns the path relative to the profile ('' if it could not be made)."""
    import soundfile as sf
    from voicecrucible.core.jobs import Line
    text = profile.reference_text_short or SAMPLE_FALLBACK
    try:
        audio = engine.render([Line(key="ELEVENLABS_SAMPLE", character=character, text=text,
                                    params={"voice_id": voice_id})], {})[0]
    except ElevenLabsError as e:
        _log.warning("no sample made (%s) – the voice-match check stays off for %s", e, character)
        return ""
    rel = f"voices/elevenlabs/{character}.wav"
    (folder / rel).parent.mkdir(parents=True, exist_ok=True)
    sf.write(folder / rel, audio.samples, audio.sample_rate)
    return rel


def _set_voice(characters_json: Path, character: str, voice_id: str, sample: str = "") -> None:
    """Write the character's elevenlabs_voice_id (and its sample as voices.elevenlabs); the rest stays as it is."""
    data = json.loads(characters_json.read_text(encoding="utf-8"))
    data[character]["elevenlabs_voice_id"] = voice_id
    if sample:
        data[character].setdefault("voices", {})["elevenlabs"] = sample
    characters_json.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
