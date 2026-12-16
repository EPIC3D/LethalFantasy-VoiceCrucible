# ElevenLabs (cloud engine) – experimental

> **Experimental and untested with a real account.** The engine is covered by automated tests against a fake
> server, but nobody has rendered a pack with it yet. Reports welcome.

ElevenLabs is a paid cloud text-to-speech service. Engine `elevenlabs` sends each line, with audio tags made from the
acting directions (e.g. `[strained] [loudly] [urgent] Stand back!`), to ElevenLabs' **Eleven v3** model and gets the
voice back. No GPU is needed for the voice; the usual quality checks (words, audio, pitch) still run on the worker.
The voice-match check compares each take with the character's own ElevenLabs sample, which `elevenlabs create` and
`elevenlabs set` save in your profile; without that sample it is off for the character.

## Before you start – please read

- **The game's text leaves your network.** Every line rendered with this engine is sent to ElevenLabs.
- **You need the permission of the text's owner.** Sending a game's text to a third party needs the permission of
  whoever owns it – for LethalFantasy, its author. Use this engine only if you have that permission.
- **It costs characters of your plan** (retakes too). `Check (dry run)` shows about how many characters a render
  needs. The whole game is about 300,000 characters.

Voice Crucible asks before anything is sent (in the watcher a pop-up, on the command line a question; `--yes` skips
it for scripts), and sends nothing if nobody answers.

## Set up

1. Create an ElevenLabs account and an API key (ElevenLabs → profile → API keys). Give the key only what Voice
   Crucible uses – everything else **No Access**:

   | Endpoint | Setting | Used for |
   |---|---|---|
   | Text to Speech | Access | rendering the lines |
   | Voice Generation | Access | `elevenlabs design` (voices from a description) |
   | Voices | Write | `elevenlabs create` (keep a designed voice) |
   | User | Access | `elevenlabs usage` and the check of the characters left |

   Not needed: History (Voice Crucible keeps every voice itself and never reads your history), Terms of Service
   Accept, Models, Workspace, Dubbing, Agents and all the others. Recommended: set **Usage Limits (Credits)** to a
   cap instead of Unlimited (ElevenLabs' own safety limit) and keep **Auto-disable if leaked** on.
   ElevenLabs keeps the generated audio in your account's history whatever the key allows; delete it there if you
   do not want it kept. The key is shown only once and starts with `sk_` – copy only the key.
2. On the worker PC, put the key into an environment variable – never into a file:

   ```bat
   setx ELEVENLABS_API_KEY "your-key"
   ```

   Open a new window afterwards. A worker without this variable never takes ElevenLabs lines.
   Optional safety limit per worker run: `setx ELEVENLABS_MAX_CHARACTERS 20000`.

   `setx` keeps these in your Windows user settings, also after you delete the Voice Crucible folder. To remove them:

   ```bat
   reg delete HKCU\Environment /F /V ELEVENLABS_API_KEY
   reg delete HKCU\Environment /F /V ELEVENLABS_MAX_CHARACTERS
   ```
3. Make your own profile (the bundled one is replaced by updates):
   `crucible.cmd profile new myvoices --from lethalfantasy`, then set `[render] profile = "myvoices"`.
4. Give every character an ElevenLabs voice – design one from a description (works on the free plan, no recording
   leaves your PC):

   ```bat
   crucible.cmd elevenlabs design --character Akipo --description "young adult woman, warm, gentle and shy, soft mid-range voice, American English"
   ```

   Listen to the previews in `work\elevenlabs\Akipo\`, then keep one:

   ```bat
   crucible.cmd elevenlabs create --character Akipo --generated-id <id of the preview>
   ```

   Already have a voice in ElevenLabs? `crucible.cmd elevenlabs set --character Akipo --voice-id <voice id>`.
   The voice ID is written into your profile's `characters.json` (`elevenlabs_voice_id`).
5. `crucible.cmd elevenlabs usage` shows the characters left in your plan.

## Render

Watcher → Render → Engine **elevenlabs** → **Check (dry run)** (shows the characters) → **Start rendering** (asks
first). Or: `crucible.cmd render --lines <export> --engine elevenlabs --limit 20`.

Start small (`--limit 20`, or one category with "Only these lines") and listen before rendering more. The
engine checks the characters left before every batch and stops instead of going over your plan.

## Settings (optional)

In your profile's `emotions.json`, section `"elevenlabs"`:

```json
"elevenlabs": {
  "model_id": "eleven_v3",
  "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "speed": 1.0},
  "tags": {"Hurt": "pained", "Glowing": "warm"}
}
```

`tags` replaces the audio tag of an expression. Lower `stability` = more emotional range, higher = steadier.

## Licence

ElevenLabs' own terms apply to the voices it generates, and they depend on your plan. **Free plan: non-commercial use
only** (terms of 9 October 2026); paid plans allow commercial use within the terms. Other conditions may apply (e.g.
naming ElevenLabs), so read the current terms before you share a voice pack:
[terms](https://elevenlabs.io/terms-of-use) ([EEA, UK, Switzerland](https://elevenlabs.io/terms-of-use-eu)) ·
[plans](https://elevenlabs.io/pricing). Voice Crucible's code is MIT.
