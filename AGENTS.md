# AGENTS.md

VectorFrames turns a request ("make a vertical Spanish short about <repo>") into a finished MP4:
script → user-recorded voice-over → storyboard → Python composition + procedural sound → HyperFrames render.

## Production workflow (start here)
Load the skills in [`.claude/skills/`](.claude/skills) (Claude Code discovers them automatically; other agents
read the files directly):

| Stage | Skill |
|---|---|
| Whole pipeline and the four approval gates | `vf-video-workflow` |
| Script (hook, retention, CTA, voice direction) | `vf-scriptwriting` |
| Storyboard (style bible, scenes on real word times, camera, transitions, sound) | `vf-storyboarding` |
| Building the composition (API, craft checklist, render) | `vf-video-build` |
| Sound design (SFX presets, alignment, ladders, ducking, verification) | `vf-sound-design` |

The user records the narration themselves (for example with their Gemini subscription). Never synthesize
the voice. The four gates are: script approval, storyboard approval, scene review, and render delivery.

## Engineering rules
- Keep the core stdlib-only and deterministic. All animation is evaluated in Python and baked per frame on the
  global frame grid; the JS runtime only applies values.
- HTML contract (tested):
  - a `window.__timelines[id]` adapter;
  - no `data-layer`;
  - no template-literal selectors;
  - no CSS `transform-origin`;
  - no external scripts.
- Element ids must be unique per scene (the compiler prefixes them with `s{i}_` per scene and `ov_` for overlays).
- No network at render or transcription time. Whisper only loads local models (`models install`).
- **Never commit video files.** Generated media goes to `build/` (ignored).
- Before delivering:
  1. run `pytest` and `ruff check .`;
  2. run `vectorframes review` and look at the PNGs;
  3. run `lint` and `render`, then check the output with `ffprobe`.
- Report measured facts (lint result, duration, LUFS, parity MAE, intake warnings); never invent quality scores.
- All repository text (code, docs, skills, commits) is in English. On-screen text and narration use the
  video's language.
