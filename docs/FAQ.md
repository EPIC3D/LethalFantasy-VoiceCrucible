# FAQ – Voice Crucible

Questions about **playing** voices in the game: see the
[LethalFantasy TTS FAQ](https://github.com/EPIC3D/LethalFantasy-TTS/blob/main/docs/FAQ.md).

### Can I use any voice – also a male voice?

Yes. A character speaks with the voice of its **reference clip** (5–30 s of clean speech, 10–25 s works best). Make your own
profile (`crucible.cmd profile new my-voices --from lethalfantasy`), replace that character's clip in its
`voices\chatterbox\` folder and select the profile – see [PROFILES.md](PROFILES.md). Only use voices you have
the right to use.

### Where do the lines come from? What about new lines on Weblate?

From **your own game**: the LethalFantasy TTS plugin exports them (`[Developer] ExportLines = true`, start the
game once) – every line with its speaker and facial expression, exactly as your game version has them.

Weblate is only an extra option: `render --texts <file>` takes the texts of another language from it, e.g. for
a Hungarian pack. New lines are **not** taken from Weblate automatically. Lines that are already on Weblate but
not in the game yet come in with the next game update: export again and run `render` – only the new lines are
rendered, the ones you already have are skipped.

### Can I add a new character?

No. Voice Crucible only voices the dialogue lines of the game (from your game's export) – it cannot create new
characters or new lines. If a game update adds a new speaking character, it is picked up automatically: it is
added to your profile and rendered once you give it a reference clip.

### Which voices does it use out of the box?

None: Voice Crucible comes without voices, you add one short clip per character ([VOICES.md](VOICES.md)). The settings
are ready: the bundled `lethalfantasy` profile has those of the LethalFantasy TTS demo packs (emotions, pronunciation, no
acting director). It is updated with every Voice Crucible release. Your own profiles are never changed by updates.

### Do I need an NVIDIA GPU? What about AMD / Intel / Mac?

Rendering needs an NVIDIA RTX 20 or newer (or GTX 16) with 8 GB VRAM. AMD and Intel are not supported yet;
a PC without a supported GPU can still be the coordinator. See [GPU.md](GPU.md).

### How long does a full render take?

About 6,300 lines (measured times: [GPU.md](GPU.md)). On one 8 GB RTX 40-series card with Chatterbox: roughly 3–4 s per line, so about 6–7 hours
(acting packs: about 14 s per line). More PCs as workers divide the time.

### Can I stop and continue later?

Yes. Stop the worker or the coordinator with Ctrl+C; the queue is kept and continues where it stopped. Lines
already in the queue are not queued twice.

### How much disk space?

About 11 GB for the default packs, about 22 GB with acting packs, plus a few hundred MB for the finished
voice pack. `INSTALLED.txt` shows what is installed where.

### Is my game text sent anywhere?

Not by default – everything runs on your PCs. There are two exceptions, and Voice Crucible asks first in both:

- an **online AI director** (`crucible direct` with a cloud API): the lines of the scenes you direct go to that
  service ([DIRECTOR.md](DIRECTOR.md));
- the cloud engine **ElevenLabs**: every line rendered with it goes to ElevenLabs ([ELEVENLABS.md](ELEVENLABS.md)).

### Does it make the Memory Orb audiobook?

Yes. In the watcher's Render tab: **Audiobook: queue pages** renders the pages with Chatterbox (a narrator, and the
Twins' coloured lines in their own voices); when they are done, **Audiobook: join pages** builds the finished files in
`voices\<language>\STORY\`. Your profile needs a `story.json` (the bundled one has it). There are no sound effects.

### Linux?

Not tested yet (planned). Windows 11 is the supported system for now.

### Where do I report a bug?

Open an issue and paste the output of `crucible.cmd diagnose` (personal data is removed). See
[TROUBLESHOOTING.md](TROUBLESHOOTING.md) first.
