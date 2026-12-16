# Licenses


- **Voice Crucible code: MIT** ([LICENSE](../LICENSE)) – except the file below.
- **`voicecrucible/vc_bridge/seedvc_bridge.py`: GPL-3.0-or-later**
  ([license text](../voicecrucible/vc_bridge/LICENSE-GPL-3.0.txt)). It imports Seed-VC (GPL-3.0) and runs
  only as a separate process inside the separately installed Seed-VC folder. The MIT code never imports
  it; it talks to it through stdin/stdout. Seed-VC itself is an optional component, downloaded from
  <https://github.com/Plachtaa/seed-vc> at a pinned commit, never bundled.
- Engines and checks are downloaded from their own sources (code + model weights), never bundled:

| Component | Code | Weights |
|---|---|---|
| Chatterbox (Resemble AI) | MIT | MIT (output carries the Perth watermark) |
| Qwen3-TTS (Alibaba Qwen) | Apache-2.0 | Apache-2.0 |
| Seed-VC (optional) | GPL-3.0 | GPL-3.0 |
| – models Seed-VC downloads itself | – | BigVGAN (NVIDIA) MIT; RMVPE MIT; CAM++ Apache-2.0; Whisper small: see below |
| Breeze TTS 2 (optional, BreezeBlue) | Apache-2.0 | **BreezeBlue Research and Non-Commercial License** – also covers the audio it generates |
| ElevenLabs (optional cloud service, nothing is downloaded) | – | – ; the audio is under [ElevenLabs' terms](https://elevenlabs.io/terms-of-use) for your plan (free plan: non-commercial only) – see [ELEVENLABS.md](ELEVENLABS.md) |
| Whisper (OpenAI) | MIT | MIT |
| resemblyzer | Apache-2.0 | Apache-2.0 |
| UTMOS / SpeechMOS | MIT | MIT (+ Apache-2.0 parts) |
| librosa | ISC | – |
| PyTorch | BSD-3-Clause; the NVIDIA CUDA libraries inside it: NVIDIA's own license | – |
| Python 3.12 | PSF License | – |
| cryptography / numpy / soundfile (core packages) | Apache-2.0 or BSD-3-Clause / BSD-3-Clause / BSD-3-Clause (libsndfile inside it: LGPL-2.1-or-later) | – |
| uv (bundled in the release, unchanged; license texts in `third_party/uv/`) | MIT / Apache-2.0 | – |

- **Voices: none included.** You add the reference clips yourself ([VOICES.md](VOICES.md)) and are responsible for having
  the right to use them. Versions up to 0.2.0b1 contained demo clips.
- **Game names:** the character and place names in `profiles/lethalfantasy/` belong to the game's author, LadyAlice; they
  are used only to match the game's lines.
- **Which engine made which file:** Voice Crucible lists every voice file with its engine in
  `output\voices\<language>\pack.json`, with the licence note of each engine. Keep the file with the pack. Files made
  before this list existed show as `unknown`.
- Rendered voice files are not covered by these licenses; voice packs made from the game's lines have
  their own terms (see the LethalFantasy TTS repository).

**Breeze TTS 2:** its model weights *and the voices it generates* may only be used for personal, research and other
non-commercial purposes – never sold. Voice packs rendered with Breeze inherit that limit, also a
pack with only a few Breeze lines; share them for free only. Whether donations are allowed is not stated here: read the
license or ask BreezeBlue before you take any.
Breeze is an optional component and is downloaded from its own sources only when you choose it in `setup.cmd`.
