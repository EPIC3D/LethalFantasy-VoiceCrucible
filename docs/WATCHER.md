# The watcher – step by step

The watcher is the small web page of Voice Crucible (`watcher.cmd`, <http://127.0.0.1:5132>). It shows the render,
starts every task with a button, and is where you listen to the voices and fix the ones that came out wrong. It only
works on the computer where `coordinator.cmd` runs. Every button runs the same `crucible.cmd` command you could type
yourself.

New here? Start on the **Workflow** tab: it shows the whole way as a pipeline – click a step to go to its place.

<p align="center"><img src="images/watcher_workflow.png" alt="The Workflow tab: eight steps joined by pipes, the logo's cannon at the end" width="460"></p>

*The Workflow tab: done steps have a full gauge and full pipes, the step that needs you glows, and the cannon at
the end fires when the pack is ready (here: everything is done). Click the cannon then: it opens the folder with your voices.*

**The page:** a header that is always visible (progress, time left, workers online, problems, ElevenLabs credits,
Pause/Resume) and tabs in workflow order:

| Tab | What is there |
|---|---|
| **Workflow** | the steps from the game's text to voices in the game, each with where it is now; the pipes fill up to where the work is, and the logo's cannon fires when the pack is ready |
| **Overview** | progress, directing, ElevenLabs credits, an unfinished render; the workers |
| **Render** | the render form and its buttons (dry run, start, retry, report, re-check, audiobook) |
| **Review** | Problems and Finished lines side by side, with the take editor |
| **Voices** | profiles and the characters' reference voices |
| **System** | pairing, the phone status view link, output and diagnose |

**Sounds (off by default):** the loudspeaker in the header switches them on – a cannon shot and a chime when a render is
finished, a questioning chime when some lines need you, hissing steam when the last worker goes offline during a render.
Your browser makes them itself; there are no sound files. They play only while the page is open; after a reload, click
once on the page. They wait while you listen to a voice.

The sections below describe each panel. The previous one-page layout is still at <http://127.0.0.1:5132/classic>.

**Phone status view (read-only):** set `status_view = true` in `[coordinator]` of voicecrucible.toml and restart the
coordinator; the System tab then shows a link for a phone on the same network. It shows only progress and whether
something needs attention – no texts and no controls – and works only with the key in that link. Allow Python on
private networks when Windows Firewall asks.

## The whole workflow

```mermaid
flowchart TD
    A[1. Install<br/>setup.cmd] --> B[2. Export the game's lines<br/>plugin: ExportLines = true,<br/>play until the first dialogue line]
    B --> C{3. Voices}
    C -- already added --> D
    C -- none yet --> C2[Voices: Add… one clip<br/>per character<br/>see VOICES.md]
    C2 --> D
    D{4. Acting directions?<br/>optional}
    D -- no --> F
    D -- yes --> E[crucible direct<br/>local or cloud AI, once<br/>see DIRECTOR.md]
    E --> F[5. Start the workers<br/>this PC: Start worker on this PC<br/>other PCs: pair once, then worker.cmd]
    F --> G[6. Render<br/>Check dry run, then Start rendering]
    G --> H[7. Review<br/>Problems and Finished lines:<br/>listen, Accept, Redo, Trim, Skip]
    H --> I{All fine?}
    I -- no --> H
    I -- yes --> J[8. Copy output\voices\ into the game<br/>BepInEx\plugins\LethalFantasyTTS\voices\]
```

You can pause at any step and close the windows; the queue remembers where it was. Next time start
`coordinator.cmd`, open the watcher and press **Resume**.

## The panels, top to bottom

### Progress

- The bar and numbers: finished, rendering, waiting and failed lines, time left, runtime and speed of all workers.
  "estimating…" means the first lines are still being rendered.
- **Reset** counts from zero again (for a new piece of work). Nothing is deleted. This also happens by itself when
  the coordinator starts and no lines are waiting; open problems stay in the Review tab.
- **Directing** (only while `crucible direct` runs): how many scenes and lines the AI director has done and its time
  left. The worker on the directing PC waits ("standby – directing on this PC") and starts when directing is done.
- **Unfinished render**: shown when the coordinator starts with lines still waiting from last time. It waits for you:
  **Resume** goes on, **Cancel render** drops the waiting lines (finished voices stay).

### Workers

One row per computer that renders: state, current batch, GPU, VRAM, load and temperature (orange/red when the card
gets hot or slows itself down), lines done and failed, speed, version.

- **Pause rendering / Resume** – workers finish their current batch, then wait. Use it before you close anything.
- **Stop** (per worker) – that worker hands its unfinished lines back and waits for new work. It stays connected.
- **Shutdown** (per worker) – the worker program on that PC closes. To use it again, start `worker.cmd` there.
- **Start worker on this PC** – starts a worker here (pairs it with this coordinator automatically).
- **Update workers** – asks workers that allow it to update themselves from GitHub (signature-checked). Update the
  workers first, this coordinator last.

### Pairing

Another computer joins once with a code: press **New pairing code**, run `pair.cmd` on the other PC and type the code
(valid once, for 10 minutes). **Unpair** removes a computer for good. Details: [WORKERS.md](WORKERS.md).

### Profiles and Voices

A profile holds the characters, their reference voices, the emotion table and how names are pronounced. The bundled
`lethalfantasy` profile is replaced by updates – press **Make my own copy** before you change anything.
**Voices** lists each character's reference clip per engine: ▶ listens, **Add…** puts in the first clip, **Replace…** swaps it for another one
(5–30 s of clean speech, 10–25 s works best). The list follows the engine chosen on the Render tab; "Show voices for"
shows another one. Details: [VOICES.md](VOICES.md).

### Render

1. **Game lines (read from)** – the plugin's export folder, `<game>\BepInEx\LFTTS-export`. Only read.
2. **Voice pack (written to)** – where the voices go (default: `output\`). Voice Crucible never writes into the game.
3. **Engine** – Chatterbox (default, 8 GB cards), Breeze TTS 2 (best acting, 12 GB+), Qwen + Seed-VC, ElevenLabs
   (cloud, paid, experimental – asks for your consent before anything is sent; see [ELEVENLABS.md](ELEVENLABS.md)).
4. **How many lines** – **Try 10** for a first test, **All** (0) for everything that has no voice file yet.
   *More options:* **Only these lines** (how the key starts, e.g. `AKIPO_DIALOGUE_EVENT_HUG`), **Takes per line** (tries
   before a line counts as failed), **Render again** (also lines that already have a file), **Other language**.
5. **Check (dry run)** shows what would be rendered – nothing is queued. Then **Start rendering**. It warns you first if
   a character has no voice for the chosen engine (its lines would be skipped); with no voice at all it does not start
   and says what to add.

Other buttons: **Retry failed lines** (all of them), **Report** (writes `report.tsv` with every problem line and its engine),
**Re-check voices** (today's checks on existing files, no rendering – failures go to Problems), **Audiobook** (the
Memory Orb pages). A running task shows its progress with **Pause** and **Stop**.

### Output

Where the voice pack is and how many files each character has. **Diagnose (for a bug report)…** collects technical
facts for a GitHub issue (IP addresses, computer and user names and keys are removed – read it before posting).

### Finished lines

The lines that passed, newest first. Every line has an **ID** (`#1234`) – use it to find a line again or to report it.
Search by ID, key or text. Hover the key to see the expression, settings and neighbouring keys.

- ▶ plays the voice; 📁 shows the file in Explorer.
- **Redo…** renders the line again with a new take (the old file is kept as `.bak.ogg`). For Chatterbox lines you can
  change exaggeration and cfg_weight for this one round; for every engine you can change the **spoken text** (e.g.
  `Stooomp!` for `Stomp!`) – the subtitle in the game never changes.
- After a Redo: **▶ new / ▶ old**, then **Keep new** or **Restore old**.
- **Trim…** opens the take editor (below).
- **Skip** leaves a line without a voice (e.g. it cannot be spoken well).

### Problems

Lines that failed a check. "will retry" lines are rendered again by themselves; "failed" lines used up their takes –
the best take is in the pack and listed in `report.tsv`. The reason says what was wrong, e.g.
`words: first word missing – heard: "…"`, `similarity: other voice (0.58 < 0.72)`, `pitch: pitch too high`.

The checks are strict on purpose; a good take sometimes fails (a name spelled differently by the speech recogniser,
a laugh before the line). Listen first, then:

- **Accept** – the take is fine: use it and mark the line done.
- **Redo…** – a new take (optionally with other settings or spoken text).
- **Trim…** – cut a noise off the start or the end, or insert a pause.
- **Skip** – no voice for this line.
- **Retry these** renders the failed lines shown in the list again; **Clear list** hides them (nothing is deleted).

The search box finds problems by ID, key, text or reason (`similarity`, `first word`, …).

### Edit the take (Trim…)

The whole waveform; the yellow line is the point, the green tick where the speech is thought to start.
Listen with **▶ from here**, then:

- **Cut before here** – removes a click, breath or mumble before the line (a short silence and a fade-in are added).
- **Cut after here** – removes an extra word or noise at the end (a fade-out and a short silence are added).
- **Insert pause here** – 0.25–1 s of silence, e.g. a dramatic pause between sentences.

Each change keeps the version before it as `.bak` – **Restore old** brings it back.

## Reviewing a whole pack

```mermaid
flowchart LR
    R[Render done] --> P[Problems:<br/>listen to each]
    P -->|good| AC[Accept]
    P -->|noise at start or end| TR[Trim…]
    P -->|wrong words or voice| RD[Redo… / Retry these]
    P -->|cannot be spoken| SK[Skip]
    RD --> P
    AC & TR & SK --> F[Finished lines:<br/>spot-check by search]
    F --> RC[Optional: Re-check voices<br/>after a check update]
    RC --> P
```
