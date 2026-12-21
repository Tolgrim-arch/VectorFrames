# Benchmarks

All numbers below were measured in the development container (Linux, 4 vCPU, Python 3.13, ffmpeg,
Chromium headless, HyperFrames 0.10.58). Re-run the scripts to reproduce them.

## 1. Word timing (`alignment/`)

### Offline aligner on synthetic speech — `python benchmarks/alignment/synthetic.py <text> [--rate N]`
Ground truth from espeak-ng (es-419). Two kinds of ground truth:
- *concat*: each word synthesized alone, then concatenated. Exact boundaries, but unnaturally clean.
- *continuous*: the whole text synthesized at once; boundary k = length of the synthesized prefix k. This has
  natural coarticulation, though prefix-final lengthening adds some noise to the truth.

| Text | Ground truth | Words | Median error | p90 | ≤ 100 ms |
|---|---|---|---|---|---|
| `alignment/sample_es.txt` | concat | 38 | 23 ms | 113 ms | 87 % |
| `alignment/sample_es.txt` | continuous | 38 | 72 ms | 152 ms | 66 % |
| `examples/pixelai/script.txt` | concat | 125 | 70 ms | 130 ms | 66 % |
| `examples/pixelai/script.txt` | continuous, 175 wpm | 125 | 48 ms | 133 ms | 78 % |
| `examples/pixelai/script.txt` | continuous, 230 wpm | 125 | 38 ms | 92 ms | 93 % |

### Offline aligner vs Whisper on a real recording — `python benchmarks/alignment/vs_whisper.py <audio> <script>`
Recording: `examples/pixelai/narration.m4a` (44.7 s, a commercial TTS voice). Reference: faster-whisper `small`
word starts matched to the script (118 of 125 words matched; Whisper itself is approximate, about ±50–100 ms).

| Median difference | p90 | ≤ 100 ms | ≤ 200 ms |
|---|---|---|---|
| 60 ms | 220 ms | 74 % | 88 % |

**Conclusion:** the offline aligner is good enough for captions. Use Whisper when visuals must land exactly on
a word, or when the voice may deviate from the script.

### History of the aligner (same synthetic tests)
| Version | concat median / p90 | continuous median / p90 |
|---|---|---|
| Energy valleys + syllable nuclei | 74 / 274 ms | – |
| Valley dynamic programming + letter-aware duration model | 50 / 101 ms | 94 / 277 ms |
| Phone-class HMM (Viterbi), no minimum duration | 80 / 189 ms | 54 / 222 ms (collapsed words on real audio) |
| Phone-class HMM with 3 sub-states per phone (current) | 70 / 122 ms | 48 / 133 ms |

## 2. Procedural SFX parity (`sfx_parity/`)
`export_reference.ts` renders every preset with the original TypeScript engine (SFX Studio `dspCore.ts`,
run through esbuild + Node). `compare.py` renders the same presets with `vectorframes.sfx` and compares
every 97th sample of both channels.

| Presets | Worst max abs error | Python render time (all 49) |
|---|---|---|
| 49 / 49 | 5.0·10⁻⁶ (float32 rounding of the reference) | 9.3 s |

Two JavaScript behaviours had to be reproduced exactly, both in the reverb seed:
1. `(seed * 2654435761) >>> 0` loses precision in float64.
2. `^` returns a *signed* int32, which `Math.abs` then changes.

`tests/sfx_reference.json` keeps 3 presets for the test suite.

## 3. Render parity (`render_parity/`)
`python benchmarks/render_parity/parity.py <video.py> <video.mp4> [n]` compares the Python preview (resvg)
with the HyperFrames MP4 at the same frame index (270×480, mean absolute error on a 0–1 scale).

| Composition | Frames | Mean MAE | Max MAE |
|---|---|---|---|
| `examples/spot_demo.py` | 6 | 0.0098 | 0.0110 |
| `examples/pixelai/spot.py` | 10 | 0.0088 | 0.0133 |

The remaining difference is antialiasing, font rasterization and H.264 compression. A bug found by this
benchmark: scenes that start between frames, which happens whenever cuts fall on word times, were baked on a
scene-local grid and could be one frame off. The bake now uses the global frame grid. Max MAE went from
0.031 to 0.013, and a regression test was added.

## 4. Mix loudness
`examples/pixelai/mix.m4a` (narration + 37 SFX + ambience): **-14.0 LUFS** integrated (ffmpeg ebur128),
which is the TikTok/Reels/Shorts target.
