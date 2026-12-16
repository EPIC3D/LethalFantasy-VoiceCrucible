# Security


## Updates (`crucible update`)

The updater's code is MIT and public on purpose: its safety comes from the signature, not from secrecy.

- **Started by you only.** No background checks. The coordinator never sends code. It can ask workers to update
  (watcher: **Update workers**); a worker does so only if `allow_update_requests = true` is set on it (default:
  `false`), downloads the release itself from GitHub and verifies the signature.
- **HTTPS + Ed25519 signature.** Every release zip is signed with the maintainer's private key. The public
  key is built into the version you already have, so a new download is checked against a key the attacker
  cannot change. The private key is never in the repository and is stored encrypted with a passphrase.
- **What an attacker cannot do:**
  - take over the GitHub account or the download and ship a modified zip → signature invalid, refused;
  - change the network traffic (man-in-the-middle) → HTTPS, and the signature would fail anyway;
  - serve an *older* signed release with known bugs ("downgrade") → the version inside the signed zip must
    be newer than the installed one;
  - write outside the install folder or over your data with a crafted zip → paths are checked; `runtime\`,
    `work\`, `output\`, `logs\`, settings and reference voices are never overwritten.
- **What it cannot protect against:** someone who can already change files on your computer, or a fork /
  copy of Voice Crucible downloaded from somewhere else (it has its own key – only trust this repository).
- **If the signing key were ever lost or leaked**, a release note on GitHub says so and the next version
  has to be downloaded by hand once (it carries the new public key). Until then your old installation would still
  accept a release signed with the leaked key: after such a notice do **not** run `crucible update` (and do not use
  **Update workers**) – download the new version by hand on every PC.
- `crucible update --rollback` returns to the previous version.

## Network

- **Workers** open no port. They connect out to the one coordinator they are paired with, over TLS, and only
  talk to the certificate they pinned at pairing.
- **Coordinator**: TCP 5130 (worker API, TLS) and UDP 5131 (answers "where is the coordinator?" with its ID,
  port and certificate fingerprint – nothing secret). Both accept local-network addresses only. The watcher
  (5132) listens on `127.0.0.1` only – it cannot be reached from other computers.
- **Phone status view** (TCP 5133, off by default, `[coordinator] status_view`): a read-only page for the local
  network – progress numbers only, no game texts, no controls. It is plain HTTP with an access key in the link, so
  anyone who has the link (or can read the network traffic) can see the progress. It answers local
  network addresses only; still allow it for private networks only and never forward the port to the internet. If the link leaks, stop
  the coordinator, delete `work\coordinator\status_key.txt` and start it again – that makes a new link.
- **Pairing**: a one-time 10-character code, valid 10 minutes, burnt after 5 wrong tries. The worker proves it
  knows the code with an HMAC bound to the certificate it sees, so a man-in-the-middle cannot reuse it
  quickly. The coordinator proves the same in its answer: a worker refuses a computer that accepts just any code.
  (A new worker therefore needs an updated coordinator to pair; existing pairings keep working.) Tokens are stored as SHA-256 hashes on the coordinator.
- **Limits**: the encrypted connection has to be set up within 10 seconds, the number of connections is limited, and
  larger requests are only read from paired workers – a silent or noisy device cannot stop the render.
- **The watcher page** shows only checked values from workers, loads nothing from the internet, and cannot be shown
  inside another web page.
- **Profiles from others**: only files inside the profile's own folder are used; a pack that points elsewhere is
  refused before anything is written.
- **What workers may do**: fetch jobs, fetch reference voices by checksum, send audio. The coordinator builds
  every output path itself; a worker cannot write files on the coordinator outside the output folder.

## Data

- No telemetry, no accounts, no personal data. `crucible diagnose` removes IP and MAC addresses, the names of
  your computers and user and keys from what it writes. It includes recent log lines: read it before you post it.
- Game text leaves your network only in two cases, and Voice Crucible asks first in both: an **online AI director**
  (`crucible direct` with a cloud API, see [DIRECTOR.md](DIRECTOR.md)) gets the scenes you direct; the **ElevenLabs**
  engine gets every line rendered with it, and voices you design or create are kept in your ElevenLabs account (see
  [ELEVENLABS.md](ELEVENLABS.md)). API keys are read from an environment variable,
  never written to files or logs, never sent to workers.

## Known dependency warnings (GitHub Dependabot)

Every dependency is pinned and checked with `pip-audit` before a release. Updated in 0.1.0b6: Pillow 13
(all critical warnings), diffusers 0.38, and Seed-VC no longer installs packages it does not use (gradio,
fastapi, starlette, uvicorn, modelscope, funasr, hydra, tensorboard). Updated in 0.2.0b2: filelock 4.3. What remains cannot be updated yet
because another component requires the old version:

| Package | Why it stays | Why it does not affect Voice Crucible |
|---|---|---|
| transformers 4.57.3 (also in Breeze) | Qwen3-TTS (`qwen-tts`), which Breeze uses too, requires exactly this version | The issues need a manipulated model repository, the `Trainer`, model conversion scripts or saving a model. Voice Crucible does not train, convert or save models. Chatterbox, Qwen and Breeze models are loaded at a pinned version, so a later change in their repositories does not reach your computer. **Remaining risk:** Seed-VC loads its models from their official repositories without a pinned version. |
| torch 2.9.1 (Breeze only) | Breeze TTS 2 requires exactly this version | The warning is about crafted checkpoint files (`.pth`). The Breeze model is pinned and has only `safetensors` files. |
| accelerate 1.12.0 | no fixed version exists yet | Path traversal when loading an untrusted checkpoint; same as above. |
| setuptools 81 | PyTorch 2.11 requires < 82 | Only used while installing packages; Voice Crucible installs only the pinned packages from `uv.lock`. |
| protobuf 3.19.6 (Seed-VC only) | Seed-VC's audio codec library requires < 3.20 | Affects parsing untrusted protobuf / JSON data; Seed-VC only reads its own model files. |
| torch 2.11.0 | the newest PyTorch build for CUDA 12.8 that all engines run on | Memory corruption in `torch.jit.script` with a crafted script; Voice Crucible never compiles scripts from outside. |
| orjson 3.13.0 (Seed-VC only) | no fixed version exists yet | Problems with crafted JSON; Seed-VC gets no JSON from outside. |
| gradio, starlette, fastapi | **not installed** (exception: the optional Breeze engine installs fastapi and starlette in its own folder, for its server on this computer only) | They are listed in `uv.lock` because Chatterbox names gradio (its demo web page) as a dependency, but the project excludes them (`sys_platform == 'never'` in `pyproject.toml`), so they are never installed on any computer. Dependabot reads the lock file without these markers. |

These will be updated as soon as the components that pin them allow it.

## Reporting a vulnerability

Please open a GitHub issue without exploit details and ask for a private contact, or use GitHub's private
vulnerability reporting if it is enabled for the repository.
