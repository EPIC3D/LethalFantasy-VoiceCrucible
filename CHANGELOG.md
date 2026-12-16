# Changelog

## 0.2.0b2 – 2026-12-16

**Read this first:** no voices are included any more – you add your own, and clips you already have stay when you update.
At the first start you read and accept the licence terms; nothing is rendered before.

Tested on Windows 11 with NVIDIA RTX 40 and 50 series cards: setup on an installed copy, the watcher (all tabs, several window
sizes), Chatterbox renders (10 lines at a time) on this computer, and on a second PC that still had an older version.
**Not tested with this version:** full renders with Breeze, Qwen, Qwen + Seed-VC and ElevenLabs (the pinned Qwen model was
only loaded), pairing a new PC over the network, and a worker with this version on a second PC.

- **Voices per engine:** the Workflow step "Voices" and the Voices list follow the engine chosen in the Render tab
  ("N / M characters have a voice for …"), and starting a render warns when a character has none.
- Watcher texts: correct singular and plural, the AI director step is "recommended", clips show their length at once.
- **Licence terms at the first start:** the watcher shows them with a check box; nothing is rendered before you accept.
  The command line asks the same once. Workers that are already paired keep working.
- **No voices included any more:** you add one short clip per character (Voices tab, **Add…**; guide: docs/VOICES.md).
  Without voices everything else works; the watcher and the commands say what is missing. Clips you already have stay
  where they are when you update. The audiobook's narrator is now in the Voices list too.
- ElevenLabs no longer needs a local clip for a character that has an ElevenLabs voice.
- **Which engine made which file:** every voice file is listed with its engine in `voices\<language>\pack.json`, with the
  licence note of each engine. The Output panel and the report say when a pack has Breeze (non-commercial), ElevenLabs
  or unknown files. `report.tsv` has an `engine` column.
- **Numbers of an earlier render** are marked as such when you change the voice pack folder or the profile.
- The progress starts from zero when the coordinator starts and no lines are waiting. Nothing is deleted; open problems
  stay in the Review tab.
- Fixed: rendering into a new, empty voice pack folder queued nothing when the lines were already rendered for another
  folder.
- **Sounds (off by default):** the loudspeaker in the header – render finished, finished with problems, no worker left.
  Made by the browser, no sound files.
- Workflow tab: a click on the cannon opens the folder with the finished voices, or goes to the step that is next.
- Workflow tab: little pixel heroes show the workers (at work or asleep), and a giantess walks up and down
  (hard times for the houses) while lines are rendered, then catches the finished pack, eats it, grows, gets a voice,
  and sits down to chat with the heroes.
- Render tab: a frame around **Start rendering** glows when everything is ready, and stays lit while lines are rendered.
- **Overview, Review, Voices, System:** one sentence says what is going on and which button comes next; wide tables no longer
  hide their buttons; short explanations in Review; pairing in three steps; a button opens the voices folder.
- A clearer page while setup runs.
- Workflow tab: a big number and an arrow under every gauge show the order; "Review" is no longer shown as done while lines
  are still rendering.
- **Clearer Render tab:** numbered steps with explanations, **Try 10** for a first test, required and optional fields, green
  ticks for what is ready, rare options folded away, and one sentence that says what "Start rendering" will do.
- Fixed: Ctrl+C in the coordinator or worker window took up to a minute.
- Fixed: **Pause** and **Stop** of a running re-check could not be clicked.
- The Workflow step "Acting directions" is no longer shown as done when nothing was directed: it shows an open bypass.
- The Voices list reminds you to use only voices you have the right or permission to use.
- **Security:**
  - Pairing works both ways: the coordinator proves that it knows the code. **Update the coordinator before you pair a
    new worker**; existing pairings keep working.
  - A silent or noisy device on the network cannot block the coordinator or fill its memory.
  - The watcher shows only checked values from workers and cannot be embedded in another web page.
  - Profiles can only use files inside their own folder. If yours has absolute paths, copy the clips into the profile.
  - Updates and `--rollback` leave files you put into the Voice Crucible folder alone.
  - `crucible diagnose` also hides IPv6 and MAC addresses and the names of your other computers.
  - filelock 4.3.0.
  - The Chatterbox and Qwen models are loaded at a pinned version, like Breeze, so a changed model repository cannot reach your PC.
- Licences: the GPL-3.0 text for the Seed-VC bridge is included, and the licence list is complete.
- Docs: Ollama on another PC (firewall limited to your PCs), removing API keys, what the update check proves,
  ElevenLabs data and licence, and corrections in many guides.

## 0.2.0b1 – 2026-12-10

Tested on Windows 11 with an NVIDIA RTX 40 series card: the new watcher (all tabs, the Workflow pipeline at several
window sizes), the phone status view on the local network, ElevenLabs with a free account (key check, credits,
designed/set voice with its sample, one rendered line). A full ElevenLabs render is untested. Workers on 0.1.0b10
update themselves; the ElevenLabs engine runs only on workers that have the key.

- **New watcher layout:** a header with the essentials (progress, time left, workers, problems, ElevenLabs credits,
  Pause) and tabs in workflow order – Workflow, Overview, Render, Review (Problems and Finished side by side),
  Voices, System. Desktop first, one column on small screens. The old page stays at `/classic` for now.
- **Workflow tab:** the whole way from the game's text to voices in the game as an alchemist's brewery – gauges,
  pipes that fill and bubble up to where the work is, steam over the working step, and at the end the logo's
  cannon that fires when the pack is ready. Click a step to jump to its place.
- **Phone status view (read-only, off by default):** `[coordinator] status_view = true` serves a small page on port
  5133 for a phone on the local network – progress and whether something needs attention, no texts, no controls,
  only with the access key in its link (shown in the watcher, System tab).
- A new job after a finished one counts from zero (progress, finished/failed lines, the workflow), like Reset.
- Logo and icons (README, watcher tab icon and header).
- **ElevenLabs engine (cloud, paid – experimental, untested with a real account):** Eleven v3 with audio tags made
  from the acting directions. Key only from `ELEVENLABS_API_KEY` on the worker (workers without it never take these
  lines); checks the characters left before every batch and stops instead of going over (optional
  `ELEVENLABS_MAX_CHARACTERS` per worker run). `crucible elevenlabs usage | design | create | set` makes and sets the
  characters' voices (Voice Design from a description, no recording leaves your PC). Guide: docs/ELEVENLABS.md.
- **Consent before the game's text leaves your network** (cloud voice engines and an online AI director), the same
  wording on the command line and in the watcher: the text goes to a third party, and sending it needs the
  permission of the text's owner. Nothing is sent without an explicit yes (`--yes` for scripts).

## 0.1.0b10 – 2026-11-27

Tested on Windows 11 with an NVIDIA RTX 40 (8 GB) and an RTX 50 (16 GB) series card against LethalFantasy beta 1.0.3:
a full default pack (~6,370 lines, Chatterbox, two PCs), the whole game directed by a local `qwen3:14b`, Breeze on the
16 GB card. **Update the workers too** – most fixes below run on the worker. The cloud director is untested.

**New**
- **AI director with a local model** (`crucible direct`): Ollama or any OpenAI-compatible API (cloud: untested; key
  only from an environment variable, asks before game text leaves your network). Scenes are sent in parts of 8 lines,
  long scenes with only the nearby lines; random alternatives of a scene are marked as separate moments, not one
  conversation. `--render` renders the directed scenes while the rest is still being directed; the worker on the
  directing PC waits and joins in afterwards (the model is unloaded). `--notes` adds the translators' notes.
  Directions now include an **energy** (1–5) and a **pace**, used by every engine. Guide: docs/DIRECTOR.md.
- **Breeze TTS 2 engine** (optional component in `setup.cmd`, 12 GB+ GPU; model and generated audio are licensed for
  non-commercial use only): a clean voice cloned from a reference clip that reads a fixed text, acted from the long
  written direction. `crucible reference` makes those reference clips with Chatterbox. Workers with too little VRAM
  never get Breeze lines. Short lines (up to 5 words) get a short instruction with the strength spelled out and a
  short reference – with the long ones Breeze spoke parts of them aloud. The instruction asks to keep the
  reference's accent.
- Watcher: **Directing** progress, **GPU temperature** and thermal slowdown per worker, **line IDs** (`#1234`) in
  Finished lines and Problems (searchable, also in the logs), **search** in Problems (all problems, not only the
  newest), a scrolling Problems list, **Cut after here** in the take editor.
- Guides: **docs/WATCHER.md** (every panel and button, the whole workflow as a chart) and docs/DIRECTOR.md; docs/GPU.md
  has measured times for a whole pack per engine.

**Better takes**
- Chatterbox retakes: lines of 3+ words are spoken as "Okay... <line>" and the "Okay" is cut off; one- and two-word
  lines are spoken twice and the second time is cut off ("Squish! Squish!"); short one-word lines are stretched
  ("Heeey!"). Breeze and Qwen retakes stay plain (a primed Breeze retake lost its acting).
- Written-out sighs and gasps at the start of a line are acted ("Sigh…" → a sigh), "ok" is read as "okay".
- Lines that are not spoken in the game are no longer voiced: reward notices, the affection title words, minigame
  buttons and the player's requests in it, the player's choices in the nightgown event.

**Checks**
- Strong emotions (shouting, strain, tears) have their own looser limits (`intense_*` in `[checks]`); an engine can set
  its own limits per line (Breeze: voice match 0.72).
- The speech recogniser gets only the names of the line as a spelling hint – with all names it wrote a well spoken
  name as the other twin's.
- A left-over "Okay" of a retake fails; "Jeez" = "Geez"; quote marks around a word no longer count as a different word.

**Fixes**
- Redo always renders a new take (after a failed re-check it gave the same take again).
- Time left: shown as "estimating…" until the first lines are done; the clock starts with the first batch.
- Redo window: the exaggeration / cfg_weight sliders are shown only for Chatterbox lines (others showed a made-up 0.5).
- The bundled `lethalfantasy` profile also has the Breeze reference clips and their texts.

## 0.1.0b9 – 2026-11-22

Tested on Windows 11 with an NVIDIA RTX 40 series card (coordinator, watcher, worker and re-check on one PC), against
LethalFantasy beta 1.0.3 and its existing voice pack. Workers on 0.1.0b8 update themselves (worker.cmd restarts them).

- **Edit a take** (Trim… in Finished lines and Problems): the whole waveform, ▶ from any point, **Cut before here** (a bad
  sound at the start; a short silence and a fade-in are put back) and **Insert pause here** (0.25–1 s – a dramatic pause
  between sentences, or a longer start). The version before each change is kept as .bak – Restore old brings it back.
- **Redo… with your own settings for one round** – the Redo window (Finished lines and Problems) has sliders for
  exaggeration and cfg_weight and a **spoken text** field (any text, e.g. "Sooo tiny" for "So tiny"; ↺ original
  puts the game's text back), prefilled with the line's values; they are used for this Redo only, afterwards the
  line has its own settings again. The line's own text (from the game's export) is never changed; the words check
  listens for the text spoken this round, and counts drawn-out words as the word ("Sooo" = "so"). The hover text shows the line's expression, settings and the lines around it.
- **Takes per line** can be set in the Render panel (1–10, used right away, remembered).
- **After a Redo: compare and choose** – Finished lines shows ▶ new and ▶ old; **Keep new** deletes the earlier
  version (asks twice), **Restore old** brings it back (the new take becomes the .bak – nothing is lost).
- Watcher Progress: **Reset** – finished and failed lines, runtime and speed count from zero again (for a new piece
  of work); nothing is deleted, waiting lines keep waiting. Kept in the coordinator.
- Problems: **Retry these** renders only the failed lines shown there (not those hidden with Clear list); the Render
  panel's "Retry failed lines" now says that it retries all of them.
- Watcher: **Clear list** for Finished lines and Problems (only hides what is listed now – nothing is deleted; a
  line that fails again comes back), **Show all** brings everything back. Remembered in the browser.
- **Re-check voice files without rendering** – `crucible recheck` / Render panel "Re-check voices": today's checks on
  the finished lines, or with `--from <folder>` ("Check files from") on any voice pack, e.g. the one in the game.
  That folder is only read: its files are copied into the voice pack folder (a different file there is kept as
  `.bak.ogg`) and checked there. Lines that fail go to Problems (listen, Accept, Redo, Skip). First run on the old pack in the game found
  "Get him, Lena" heard as "Kittlin, Lena".
  Re-checking the same folder again keeps the lines you rendered, accepted or edited in Voice Crucible since – your
  version is checked, the folder's older file does not come back.
  The watcher shows its progress (checked / total, failed, time left), this computer's GPU (VRAM, load), and
  **Pause / Resume** and **Stop** (between two files; the problems found so far stay).
- **Stricter words check for short lines** (4 words or fewer): 90 % match instead of 75 %, so one added or missing
  word fails – heard: "Get up them, Lena" and "Duh, definitely" passed before.
- Finished lines: **Skip** also for a take that passed the checks but sounds wrong.
- Finished lines and Problems: **📁** shows the voice file's full path (hover) and opens it in Explorer (click).
- **Watcher: Finished lines** – listen to the lines that passed (newest first), search by key or text, see which take
  it was; **Redo** renders one line again with a new take (the current file is kept as `.bak.ogg`).
- Fix: "Render again" on a line that had passed rendered the very same take again (its take number did not move
  on); it now makes a new take.
- The voice-similarity reason shows 3 decimals ("0.720 < 0.72" was shown as "0.72 < 0.72").

## 0.1.0b8 – 2026-11-22

Tested on Windows 11 with an NVIDIA RTX 40 series card (coordinator, watcher and worker on one PC), against
LethalFantasy beta 1.0.3. Updating a remote worker to this version may need one manual start of `worker.cmd`
(see below).

- **Fix: a worker did not start again after updating itself** (seen 0.1.0b6 → 0.1.0b7): the update replaced
  `worker.cmd` while it was running, and Windows then read the rest of the file from the wrong place. The restart
  loop now runs from a temporary copy, and `crucible.cmd` ends on the same line as the program. Start workers
  with `worker.cmd` (not `crucible.cmd worker`) – only it restarts them. Updating to this version may need one
  manual start (the update runs with the old launchers).
- **Watcher: foldable panels** – click a heading to fold a panel to one line with a short summary (workers online,
  active profile, files per folder, the latest problem, ...); remembered in the browser.
- **Watcher: voice pack folder** – "Voice pack (written to)" can be changed in the Render panel (never inside the
  game's BepInEx folder, not while lines are rendering) and is remembered; `render|story|report --output <folder>`.
  The input is now called "Game lines (read from)" so it is not mistaken for a target.
- **Watcher help:** a "?" on every panel explains it (hover) and opens the matching guide on GitHub; Help, FAQ and
  Troubleshooting links at the top.
- **Watcher: Replace… on the bundled profile** makes your own copy first (updates replace the bundled one) and puts
  your clip there; "Show voices for" filters the Voices panel by engine; dark dropdown lists.
- Fix: after an update the watcher page could be newer than the running coordinator (buttons answered "not found",
  fields showed "undefined"); the coordinator now serves the page it started with.
- **Fix: good takes with a respelled name were rejected** – the words check compared the name's short form
  ('sel') with what Whisper heard ('selena'), so "Seleena added." scored 50 %. Short clips (under 2 s) get a
  slightly lower voice-similarity limit (0.72 instead of 0.80): their voice print is unsteady.
- **Watcher: what the export holds** – under "Game lines" the watcher shows the number of texts, dialogue lines
  per speaker and type, and the expressions (emotions) found (hover for each one's count).
- **Fix: "Retry failed lines" rendered exactly the same takes again** (the take number, and with it the seed,
  started at 1 again). A retried line now continues with new takes (take 4, 5, ...).
- **Fix: "Render again" (`--all`) did nothing for lines already in the queue** – they were skipped as "already
  queued". They are now queued once more with their new text and settings (after a pronunciation or profile
  change), with new takes. The audiobook gets "only keys starting with" too (`story --only`).
- Chatterbox: one- and two-word lines ("Mm-hmm", "Definitely") are rendered with calmer settings (exaggeration at
  most 0.5, cfg_weight at least 0.5) – strong emotion settings turned them into noise.
- Interjections the engines read as letters are spelled out: "Mhm" -> "Mm-hmm", "Hm" -> "Hmm", "Uhhuh" ->
  "Uh-huh" (heard: a Twin's "Mhm" came out as noise).
- **Problems: ▶ play** the take of a line that failed a check (the best take so far, or the one exported).
  **Accept** marks it done by hand when the take is fine (it becomes the line's voice file and is not rendered
  again).
  **Skip** leaves a line that cannot be spoken well (e.g. a hum) without a voice: the game shows it silently, the
  audiobook join leaves the part out; an exported take is renamed to `.skipped.ogg`. "Render again" brings it back.
  Optional: put your own `voices\skip_sound.wav` (or .ogg/.mp3/.flac) into the profile – e.g. crickets – and
  skipped lines play it instead of silence. The bundled profile has a 1-second silent placeholder; replace it with
  a sound whose licence allows your use.
- **Lines without words** (a hum, a laugh, a sound: "Mm-hmm", "Hehehe~", "Ahh!"): each retry stretches the sound
  ("Mm-hmm" -> "Mmm-hmmm..." -> "Mmmm-hmmmm...", heard: the quick one came out as noise, the long one sounded
  human); the speech-quality score is not used for them (it rates every hum as poor) and the voice-similarity limit
  is 0.50 (good hums measured 0.52-0.62, noise 0.43).
  If the sound did not work, the last take says a short phrase with the same meaning, from the profile's new
  `sound_fallbacks.json` (editable): "Mm-hmm" -> "Yes.", "Hmm?" -> "Yes?", "Hmm..." -> "I wonder...", "Hehe" ->
  "That is funny!", "Ahhh" with a happy expression -> "Feels good..."; pain or shock gets no phrase. The subtitle
  never changes.
- Interjection spellings and other English-only text rules are used for English packs only.
- **Diagnose button** in the watcher (Output panel): collects the bug report facts of this computer (personal data
  removed), shows them and downloads them as `voicecrucible-diagnose.txt`.

Tested on Windows 11 with NVIDIA RTX 40 and RTX 50 series cards (a remote worker updated itself from 0.1.0b5
to 0.1.0b6 via the watcher), against LethalFantasy beta 1.0.3.

- **Cancel render:** a button in the watcher (and `crucible render --cancel`) removes the waiting and rendering
  lines; workers stop their current batch, finished voice files are kept.
- **An unfinished render no longer starts by itself:** when the coordinator starts with lines left from an earlier
  render, rendering is paused and the watcher asks: Resume or Cancel render.
- Fix: "Setup needed" was shown after every new version, even when no package changed (the check looked at
  Voice Crucible's own version in uv.lock).

## 0.1.0b6 – 2026-11-22

Tested on Windows 11 with an NVIDIA RTX 40 series card (coordinator, watcher and worker on one PC), against
LethalFantasy beta 1.0.3. Stop / Shutdown of remote workers were not tested with this version yet.

- **Watcher as the main window:** a **Render** panel (line export folder with *Browse…*, engine, "only keys
  starting with", line limit, render again, texts file for other languages) with *Check (dry run)*, *Start
  rendering*, *Retry failed lines*, *Report* and the audiobook buttons; the command's output is shown live and the
  last form values are remembered. **Start worker on this PC** (pairs this computer automatically the first time,
  opens the worker in its own window). **Voices** panel: listen to every character's reference clip and replace it
  from a file (own profiles; the bundled one is protected). Every button runs the same `crucible.cmd` command – the
  command line stays fully usable. Remote workers are still started on their own PC (no background service).
- **Profiles panel:** every installed profile (version, characters, missing voices); **Use** switches the active
  profile without editing voicecrucible.toml or restarting (remembered for the next start); **Make my own copy**;
  **Import profile…** (a profile pack zip, backup of an older version first); **Open folder** for editing the files.
  New: `crucible render|story --profile <name>` uses another profile for one run.
- Security: the watcher refuses requests with a foreign `Host` header (DNS rebinding).
- **"Setup needed" in the watcher:** setup remembers which package list it installed; when a new version needs
  packages that are not installed yet (e.g. after unzipping it by hand), the watcher shows a banner with **Run setup**
  – it closes this computer's worker and the coordinator (setup replaces files they use) and opens setup in its own
  window; when setup is done it starts the coordinator again and the page reloads by itself. A worker started
  with missing packages says so too.
- Watcher Progress: runtime of the render (kept across coordinator restarts) and the speed of all workers together
  (lines/min).
- Watcher: while a worker loads a model it shows "loading the model…" and the growing size of the model folder
  (the first time the model is downloaded, several GB) instead of "0 / 16 lines".
- Faster first model download: `hf_xet` (Hugging Face's downloader) is installed with Chatterbox and Qwen – it was
  skipped on Windows because of a platform-name check in huggingface-hub. Run `setup.cmd` again to get it.
- **Watcher:** Pause/Resume rendering; per worker Stop (standby), Resume and Shutdown – each asks first and is only
  offered to workers that support it; "Unpair" moved to the pairing panel; current batch per worker (engine,
  lines done, current line); Output panel (pack folder, files per character, report, logs); says whether a
  worker is older or newer than the coordinator; for an offline worker it says why (e.g. "missing component –
  run setup.cmd on that PC", "shut down from the watcher", or "no contact since 20:39").
- **Memory Orb audiobook (story mode):** `crucible story --lines <export>` renders the pages (narrator, the
  Twins' coloured lines in their own voices), `--join` builds `voices/<language>/STORY/<page>.ogg`. The default
  profile has a narrator voice.
- **Your edits are not overwritten:** joining audiobook pages keeps a page file that already exists (`--all` /
  "Render again" replaces it); rendering a line again keeps the previous file. The old file is kept as
  `<name>.bak.ogg` in both cases. Voice Crucible never writes into the game: an `output_dir` or `work_dir` inside
  the game's `BepInEx` folder is refused, so the voices the plugin uses can only be replaced by copying them yourself.
- Fix: writing long OGG files crashed the program (libsndfile) – written in blocks now.
- Fix: a worker restarted after "Shutdown" works again right away.
- Security: Pillow 13 (all critical Dependabot warnings), diffusers 0.38; Seed-VC installs fewer packages
  (no gradio, fastapi, starlette, modelscope, ...) and uses transformers 4.57.3. Remaining warnings are
  explained in docs/SECURITY.md.
- Docs: the plugin's line export is in `<game>\BepInEx\LFTTS-export\` from plugin 0.5.1 on (was
  `BepInEx\LethalFantasyTTS\`) and is written when the first dialogue line appears, not at the main menu.
- Window titles for the launchers ("Voice Crucible - worker", ...); `.cmd` files always with Windows line ends.

## 0.1.0b5 – 2026-11-21

Tested on Windows 11 with NVIDIA RTX 40 and RTX 50 series cards (incl. a worker updating itself from b1 to b4
via the watcher), against LethalFantasy beta 1.0.3.

- **Fix: running `setup.cmd` again could remove installed components** (PyTorch, Chatterbox, ...) if it did
  not run to the end. Its first step no longer removes anything.
- After an update, packages that the new version needs for your installed components are added automatically.
- A worker with a missing component gives its job back without using up the lines' attempts, stops and says
  "run setup.cmd".
- `crucible.cmd render --retry-failed` queues lines that failed for good again.

## 0.1.0b4 – 2026-11-21

(0.1.0b3 was tagged but never released; its changes are part of this version.)

Tested on Windows 11 with NVIDIA RTX 40 and RTX 50 series cards, against LethalFantasy beta 1.0.3.

- **Bundled default profile `lethalfantasy`:** the voices and settings of the LethalFantasy TTS demo
  (Chatterbox reference voices, emotion table, expressions, pronunciation; no acting director). Rendering
  works right after setup. Program updates refresh it; your own profiles are never touched.
- `crucible profile new <name> --from lethalfantasy` makes an editable copy; without `--from` it starts
  empty from the template.
- **Extending a pack:** `render` skips lines that already have a voice file, so after a game update only the
  new lines are rendered (`--all` renders everything again).
- **Lines that fail every check still get a file:** the best take (highest audio quality) is exported and
  marked in `report.tsv` as "failed – best take used", like the original voice pack pipeline.
- **Updates keep your changes to the bundled profiles:** if `profiles\lethalfantasy\` or `template\` was
  edited, it is saved to `profiles\<name>.backup-<date>\` before the update replaces it.
- FAQ: where the lines come from (your game's export) and what Weblate is used for.

## 0.1.0b2 – 2026-11-21

Tested on Windows 11 with NVIDIA RTX 40 and RTX 50 series cards, against LethalFantasy beta 1.0.3.

- **Profiles: make your own from the template** – `crucible profile new lethalfantasy`, then
  `render --dry-run` adds the game's speakers (voice pack folders from `plugin_folders.json`: AKIPO, RED,
  BLUE) and tells you where each reference clip goes. No profile pack download is needed
  (see docs/PROFILES.md).
- Without a `voicecrucible.toml`, the `work`, `output` and `logs` folders are always created in the Voice
  Crucible folder (0.1.0b1 created them in the folder the command was started from).
- README: how-it-works diagram, link to the LethalFantasy TTS plugin, support section; the Memory Orb
  audiobook is not part of Voice Crucible (yet).
- Update check: GitHub tags (`v0.1.0-beta.2`) are compared with the program version (`0.1.0b2`) correctly.
  In 0.1.0b1 `crucible update` offers the same version again and then refuses it (harmless).
- Workers asked to update while already on the latest version report "up to date" instead of an error.

## 0.1.0b1 – 2026-11-21 (first beta)

Tested on Windows 11 with NVIDIA RTX 40 and RTX 50 series cards, against LethalFantasy beta 1.0.3.

- Coordinator + any number of workers on the local network: pairing code, TLS with pinned certificate,
  discovery (DHCP-safe), leases (lines of a lost worker go back to the queue), watcher web page.
- Engines: Chatterbox (default packs), Qwen3-TTS, Qwen3-TTS + Seed-VC (acting packs; Seed-VC runs as a
  separate GPL program).
- Quality checks on every take: words (Whisper), voice match (resemblyzer), audio quality (UTMOS), pitch;
  failed lines are rendered again.
- LethalFantasy profile: reads the plugin's line export, he/she/they variants, never voices player choices or
  narration, new speakers added automatically, any pack language.
- Optional AI director (any OpenAI-compatible API, local or cloud) writing an editable `directions.json`.
- Setup: everything inside the install folder, download list with sources/licenses/sizes shown first, GPU and
  drive checks, `INSTALLED.txt`; `crucible diagnose` for bug reports; signed manual updates with rollback;
  optional update requests from the watcher (workers update themselves, coordinator last).
