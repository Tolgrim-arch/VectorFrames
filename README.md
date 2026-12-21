# VectorFrames

Deterministic **vector motion graphics** for ads and vertical short-form video (TikTok, Instagram Reels,
YouTube Shorts). Scenes are written in Python with VectorFrames' own vector element system and compiled to a
**HyperFrames** project that renders to MP4. The narration drives everything: word-level timings place cuts,
captions, reveals and procedural sound effects on the exact word.

![demo](examples/spot_demo.gif)

Built to be operated by AI coding agents; the production workflow and its skills live in
[`AGENTS.md`](AGENTS.md) and [`.claude/skills/`](.claude/skills).

## Principles
- **Python is the single source of truth.** Every animated property is evaluated in Python and baked per frame
  (on the global frame grid). The browser runtime only applies values. No GSAP, no CDN, so the preview and the
  HyperFrames render match by construction (measured below).
- **Stdlib-only core** (`dependencies = []`), offline and deterministic. Optional extras: `preview`
  (resvg + Pillow), `asr` (faster-whisper).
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
| Workflow | `new` project scaffold, `intake` audio check, `review` per-scene sheets, `lint`, `render` |

## Install
```bash
pip install -e ".[preview,asr,dev]"      # Python >= 3.10, ffmpeg; Node >= 22 for HyperFrames lint/render
gh auth login                            # private repo: needed to download the speech model
python -m vectorframes models install    # Whisper small (~460 MB) from this repo's release, SHA-256 checked
```

## Commands
```bash
python -m vectorframes new my-video --request "video about <repo>" --language es   # projects/my-video/
python -m vectorframes intake projects/my-video          # check the delivered voice-over, write words.json
python -m vectorframes preview video.py -o build         # contact sheet PNG (Python renderer)
python -m vectorframes review  video.py                  # one PNG sheet per scene, for approval
python -m vectorframes build   video.py -o build         # build/index.html (HyperFrames project)
python -m vectorframes lint    video.py -o build         # npx hyperframes lint
python -m vectorframes render  video.py -o build         # build/video.mp4
python -m vectorframes convert voice.wav voice.m4a --normalize [--start S --duration D]
python -m vectorframes transcribe voice.m4a --script script.txt -o words.json --srt words.srt
python -m vectorframes sfx list | sfx render cinematic-hit --pitch -2 --seed 5 -o hit.wav
python -m vectorframes models install | list | verify
```
A video script is a Python file that defines `composition`.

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
