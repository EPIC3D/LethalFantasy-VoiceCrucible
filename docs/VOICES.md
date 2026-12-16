# Adding voices

Voice Crucible comes **without voices**. You give each character one short recording – the *reference clip* – and the
engine speaks the game's lines in that voice. Without voices the program starts and works normally; it only cannot
render until you add one.

## Which voices may I use?

Only a voice you have the right or permission to use:

- your own voice,
- a synthetic voice whose licence allows it,
- another person's voice with their clear permission for this use.

Do not use recordings of actors, streamers or other people without permission. If you share the finished voice pack,
the permission must cover that too.

## What makes a good clip

| | |
|---|---|
| Length | 10–25 seconds work best (5–30 s is fine) |
| Content | one person speaking normally, full sentences; what is said does not matter (except for Breeze, see below) |
| Sound | clean: no music, no noise, no echo, no second voice |
| Format | WAV, FLAC, OGG or MP3 – the watcher converts it to WAV |

## Add them in the watcher (easiest)

1. Start `coordinator.cmd` and `watcher.cmd`, open the **Voices** tab.
2. **Show voices for**: `chatterbox` (the default engine; Qwen uses the same clips).
3. Press **Add…** next to a character and choose your clip.
4. The first time, Voice Crucible makes **your own copy** of the bundled profile and asks for a name (e.g. `mine`).
   Updates never change your own profile.
5. Repeat for every character: **Akipo**, **RedTwin**, **BlueTwin**. **Narrator** is only needed for the audiobook.
6. Listen with ▶. The **Workflow** tab now shows "3 / 3 characters have a voice for chatterbox".

You can start with one character: lines of characters without a voice are skipped, and you can render them later.

## Add them by hand

1. `crucible.cmd profile new mine --from lethalfantasy`, then set `[render] profile = "mine"` in `voicecrucible.toml`
   (or **Use** it in the watcher).
2. Copy your clips into the profile, with exactly these names:

   | File in `profiles\mine\` | Used for |
   |---|---|
   | `voices\chatterbox\Akipo.wav` | Akipo |
   | `voices\chatterbox\RedTwin.wav` | Red |
   | `voices\chatterbox\BlueTwin.wav` | Blue |
   | `voices\chatterbox\Narrator.wav` | only the Memory Orb audiobook |
   | `voices\skip_sound.wav` | optional: played for lines you skip |

3. Check it: `crucible.cmd render --lines <export> --dry-run` names every character that has no voice.

The file names are set in `characters.json` (and `story.json` for the narrator). Paths must stay inside the profile.

## Other engines

- **Qwen + Seed-VC**: uses the Chatterbox clips. An own clip for it goes to `voices\acting\<name>.wav`, with an entry
  `"qwen_vc"` in `characters.json`.
- **Breeze TTS 2**: needs a recording of the text in `reference_text.txt`, **word for word**, as
  `voices\reference\<name>.wav`. Easiest: add the Chatterbox clips first, then let Chatterbox read it:
  `crucible.cmd reference`, listen in the watcher, then `crucible.cmd reference --install`.
- **ElevenLabs**: no clip needed, the voice is in your ElevenLabs account: [ELEVENLABS.md](ELEVENLABS.md).

## A voice pack or a profile from someone else

- A **profile with voices** (zip): Voices tab → **Import profile…**. Make sure its voices may be used.
- A **finished voice pack** (thousands of `.ogg` files) is something else: it goes straight into the game and does not
  need Voice Crucible.
