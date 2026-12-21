# VectorFrames

Deterministic **vector motion graphics** for ads and vertical short-form video (TikTok, Instagram Reels,
YouTube Shorts). Scenes are written in Python with VectorFrames' own vector element system and compiled to a
**HyperFrames** project that renders to MP4. The narration drives everything: word-level timings place cuts,
captions, reveals and procedural sound effects on the exact word.

![demo](examples/spot_demo.gif)

Built to be operated by AI coding agents; the production workflow and its skills live in
[`AGENTS.md`](AGENTS.md) and [`.claude/skills/`](.claude/skills). `python -m vectorframes status` tells any agent where
a project is and what to do next.

## What is VectorFrames?
VectorFrames is a **video studio that AI agents can run**. You ask for a video in one sentence, for example
*"Make a vertical short in Spanish about this repository"*. An agent then does the whole production: research,
script, storyboard, animation, captions, sound design and the final MP4. The one thing you do is give the video
its voice: you record the narration with the voice generator you already pay for (for example Gemini) and hand
over the audio file.

### Why it exists
VectorFrames began inside **VectorAI-Tools**, a tool for improving vector illustrations. Video work kept growing
there until it no longer fit, so it became its own project with one goal: **short-form videos and ads good
enough to compete on TikTok, Reels and Shorts**, made by agents and not by hand in After Effects.

### How a video is made
1. **Request** — you describe the video you want and give the source (a repository, a story, a trending topic).
2. **Script** — the agent researches the source and writes a script under 60 seconds: a hook in the first
   seconds, a story with a question that stays open until the end, and one honest call to action.
   *You approve it or ask for changes.*
3. **Voice** — you paste the script into your voice generator and send back the audio, or ask for a synthetic
   voice (`edge-tts`, free, needs internet).
4. **Intake** — VectorFrames checks the recording (length, loudness, clipping, silence) and finds the exact
   moment each word is spoken.
5. **Storyboard** — the agent plans every scene on those real word times: colours, fonts, camera moves,
   transitions, captions and sound cues. *You approve it or ask for changes.*
6. **Build** — the agent animates the scenes and designs the sound: whooshes that hit on each cut, risers that
   end on reveals, rewards that rise in pitch, an ambient bed, and the voice always in front.
   *You review the scenes before the final render.*
7. **Render** — HyperFrames renders the 1080×1920 MP4, ready to upload.

### What makes it different
- **The voice drives the edit.** Cuts, captions, reveals and sound effects land on the exact word being said.
- **Stories are checked by the tool.** Every project must state who wants what, what is in the way and which question
  keeps the viewer watching. `check` flags slow hooks, lists, flat scenes, engagement bait and repeated formulas, and
  `render` stops while a story decision is missing.
- **The storyboard runs.** The document you approve sets the cuts, camera, transitions, character acting and sound.
- **Its own sound engine.** Effects are synthesized on the spot from 49 presets, so there are no sample
  libraries or licences to deal with, and no two repeats sound identical.
- **Deterministic and offline.** The same project always renders the same video. Nothing is downloaded at
  render time, and no cloud AI API is needed.
- **Agent-first.** Every step is a command or a Python file, documented in skills that teach the agent the
  craft: scriptwriting, storyboarding, animation and sound design.

## Principles
- **Python is the single source of truth.** Every animated property is evaluated in Python and baked per frame
  (on the global frame grid). The browser runtime only applies values. No GSAP, no CDN, so the preview and the
  HyperFrames render match by construction (measured below).
- **Stdlib-only core** (`dependencies = []`), offline and deterministic. Optional extras: `preview`
  (resvg + Pillow), `asr` (faster-whisper), `media` (ffmpeg), `voice` (edge-tts).
- Default look: lineless flat vector art.

## Features
| Area | What you get |
|---|---|
| Vector elements | `Rect`, `Ellipse`, `Path`, `Text`, `Group` (nesting/parenting); `pixel_art`, `iso_box`, `camera`, `flash` |
| Animation (After Effects style) | keyframes with cubic-bezier eases (`snappy`, `punch`, `smooth`, `anticipate`, `back_out`, ...), `wiggle`, `loop` (cycle/pingpong), `pop_in`, `stagger` |
| Composition | scenes with local time, global overlays (captions, logos), audio track, HyperFrames compiler |
| Audio | conversion between wav/mp3/m4a/aac/ogg/opus/flac, -14 LUFS normalization, intake checks |
| Word timing | one timestamp per word, spelled as the script: Whisper (local model) or an offline forced aligner |
| Kinetic captions | emphasis from the script, 1–3 word pages, hero words, karaoke; presets `bold_pop`, `clean`, `neon` |
| Procedural SFX | Python port of the SFX Studio DSP engine with its 49 presets, sample-exact with the original |
| Sound design | peak-aligned whooshes, risers ending on reveals, rising reward ladders, round-robin variation, panning, ambience, voice ducking |
| Workflow | `doctor` and `status` guides, `new` project scaffold, `intake` audio check, `review` per-scene sheets, `lint`, `render` |

## Install
```bash
python3 -m vectorframes setup            # from the clone, Python >= 3.10: creates .venv and installs everything below
. .venv/bin/activate                     # Windows: .venv\Scripts\activate
python -m vectorframes doctor            # what is still missing; Node >= 22 is yours to install (HyperFrames lint/render)
python -m vectorframes models install    # optional: Whisper small (~460 MB) from this repo's release, SHA-256 checked
```
`setup` needs no administrator rights. It installs the Python packages, `ffmpeg` (inside the `imageio-ffmpeg` wheel),
`ffprobe` (pinned build from the npm registry, SHA-512 checked) and `edge-tts`. The binaries stay out of git because
each platform needs its own, about 80 MB each. If the system already has ffmpeg or ffprobe, that one is used.

The model download needs access to this private repository (`gh auth login` or `GITHUB_TOKEN`). Without the model,
`intake` uses the offline aligner. HyperFrames runs with its telemetry off.

## Commands
```bash
python -m vectorframes doctor                     # what this machine is missing
python -m vectorframes new my-video --request "video about <repo>" --language es   # projects/my-video/
python -m vectorframes status my-video            # finished stages, next command, skill to read (no name: all projects)
python -m vectorframes check my-video             # story checks on script.md and storyboard.md
python -m vectorframes animatic my-video          # placeholder video from the storyboard (before art or voice)
python -m vectorframes voice my-video             # optional synthetic narration with edge-tts (online)
python -m vectorframes intake my-video            # check the delivered voice-over, write words.json
python -m vectorframes preview my-video           # contact sheet PNG (Python renderer)
python -m vectorframes review my-video            # one PNG sheet per scene, for approval
python -m vectorframes build my-video             # projects/my-video/build/index.html (HyperFrames project)
python -m vectorframes lint my-video              # npx hyperframes lint
python -m vectorframes render my-video            # projects/my-video/build/video.mp4, checked with ffprobe
python -m vectorframes convert voice.wav voice.m4a --normalize [--start S --duration D]
python -m vectorframes transcribe voice.m4a --script script.txt -o words.json --srt words.srt
python -m vectorframes sfx list | sfx render cinematic-hit --pitch -2 --seed 5 -o hit.wav
python -m vectorframes models install | list | verify
```
`my-video` can also be the folder. `preview`, `review`, `build`, `lint` and `render` also accept any Python file that
defines `composition` (output in `./build`). `-o` changes the output folder.

## Examples
- `examples/spot_demo.py` — 6 s brand spot (shapes, bezier pops, staggered text, wiggle).
- `examples/pixelai/` — 45 s narrated spot for PixelAI-Tools: 6 scenes cut on narration words, `neon`
  captions, and `sound_design.py` with 37 SFX cues tied to words and cuts (`mix.m4a`). `storyboard.md`
  documents the scenes; `review/` holds the per-scene sheets.

## Word timing
- **Whisper (recommended)**: recognized words are matched to the script (exact spelling; unmatched words are
  interpolated). The model runs locally and never downloads on its own (`local_files_only`).
- **Offline aligner** (no model, Python + ffmpeg only): silences are matched to the script's punctuation and
  pauses, then a Viterbi over Spanish phone classes (vowel, sibilant, stop, nasal/liquid) places every word.
- `--backend auto` uses Whisper when its model is installed, otherwise the offline aligner.

## Offline Whisper model
The model is stored as an asset of this repository's `models-v1` release, not in git:
1. Once: *Actions → Publish models → Run workflow* (downloads the pinned revision, verifies SHA-256, publishes).
2. Per machine: `python -m vectorframes models install` (uses `gh` or `GITHUB_TOKEN`), then everything works offline.
   `VECTORFRAMES_MODELS` changes the folder (default `~/.cache/vectorframes/models`).

## Benchmarks (details in [`benchmarks/`](benchmarks/README.md))
| What | Result |
|---|---|
| Offline aligner vs Whisper, real narration (125 words) | median 60 ms, 74 % ≤ 100 ms, 88 % ≤ 200 ms |
| Offline aligner, synthetic speech (espeak-ng) | median 38–72 ms, p90 92–152 ms |
| SFX engine vs original TypeScript engine (49 presets) | max abs error 5·10⁻⁶ (float32 rounding) |
| Python preview vs HyperFrames MP4 | mean MAE 0.009–0.010, max 0.013 |
| Example mix loudness | -14.0 LUFS integrated |

## Repository rules
- **No video files in git** (`*.mp4`, `*.mov`, `*.webm` are ignored): the repository is not video storage.
- Tests: `pytest`; lint: `ruff check .`. Development history: [`docs/DEVELOPMENT_LOG.md`](docs/DEVELOPMENT_LOG.md);
  next steps: [`docs/ROADMAP.md`](docs/ROADMAP.md).

## License
Private repository; no license granted. Bundled model weights (release asset) are MIT (OpenAI Whisper,
converted by Systran). The SFX presets and DSP design come from the author's SFX Studio project.
