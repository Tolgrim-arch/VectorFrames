# AGENTS.md

VectorFrames turns a request ("make a vertical Spanish short about <repo>") into a finished MP4:
script → user-recorded voice-over → storyboard → Python composition + procedural sound → HyperFrames render.

## Start here (any agent, any session)
```bash
python3 -m vectorframes setup              # new machine: .venv with every package, ffmpeg, ffprobe and edge-tts (not Node)
python -m vectorframes doctor              # what this machine is missing and how to install it (works before installing)
python -m vectorframes status              # every project: finished stages, the next command, the skill to read
python -m vectorframes new <slug> --request "<what the user asked for>" --language es
```
`status <slug>` reads the project's files, so it also tells you how to continue work another agent left. It cannot
know what the user approved: stop at each GATE it names. If `python` does not exist, use `python3`.

## Production workflow
The skills are in [`.claude/skills/`](.claude/skills). Claude Code loads them by itself; Codex and Antigravity find
them through the pointers in `.agents/skills/`; any other agent reads the files:

| Stage | Skill |
|---|---|
| Whole pipeline and the four approval gates | `vf-video-workflow` |
| Script (hook, retention, CTA, voice direction) | `vf-scriptwriting` |
| Storyboard (style bible, scenes on real word times, camera, transitions, sound) | `vf-storyboarding` |
| Building the composition (API, craft checklist, render) | `vf-video-build` |
| Sound design (SFX presets, alignment, ladders, ducking, verification) | `vf-sound-design` |

The user records the narration themselves (for example with their Gemini subscription). Synthesize it with
`vectorframes voice <slug>` (edge-tts, online) only when the user asks for that, and only after gate 1.
The four gates are: script approval, storyboard approval, scene review, and render delivery.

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
- ffmpeg and ffprobe are found with `vectorframes.tools`, never called by bare name; no binaries in git.
- No network at render or transcription time. Whisper only loads local models (`models install`).
- **Never commit video files.** Generated media goes to `build/` (ignored).
- Before delivering:
  1. run `pytest` and `ruff check .`;
  2. run `vectorframes review <slug>` and look at the PNGs;
  3. run `lint <slug>` and `render <slug>` (it checks the MP4 with `ffprobe` and prints the result).
- Errors a user can fix end in one `error:` line that says what to do next; `VECTORFRAMES_DEBUG=1` shows the traceback.
- Edit skills only in `.claude/skills/`. If you change a skill's `name` or `description`, copy the frontmatter to its
  pointer in `.agents/skills/` (tested).
- Report measured facts (lint result, duration, LUFS, parity MAE, intake warnings); never invent quality scores.
- All repository text (code, docs, skills, commits) is in English. On-screen text and narration use the
  video's language.
