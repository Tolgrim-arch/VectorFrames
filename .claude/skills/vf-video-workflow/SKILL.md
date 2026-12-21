---
name: vf-video-workflow
description: Use when the user asks for a short vertical video (TikTok, Reels, YouTube Shorts, ad, promo) made with VectorFrames, from a repository, a story, a trend or a controversy. Defines the end-to-end pipeline and its four approval gates; load the stage skills from here.
---

# VectorFrames video workflow

The user records the voice-over themselves (for example with the Gemini voice generator they pay for).
Don't synthesize the narration unless they ask for it (see gate 1). Everything else is yours, with four approval gates.

```
request -> research -> SCRIPT [gate 1] -> user records audio -> intake -> STORYBOARD [gate 2]
        -> build + sound design -> SCENE REVIEW [gate 3] -> render -> DELIVERY [gate 4]
```

## 0. Start the project
At any point, `python -m vectorframes status <slug>` prints the finished stages, the next command and the skill to read.
Use it first when you continue a project. It can't see approvals: stop at each gate until the user answers.
`python -m vectorframes new <slug> --request "<user request>" --language es`
That creates `projects/<slug>/`: brief.md, script.md, storyboard.md, video.py, sound_design.py, audio/, review/.
Read `projects/CHANNEL.md` (identity and past videos); if missing, draft it with the first script.
Fill `brief.md` from the request. Infer audience, goal and tone; ask only for facts you cannot find.

## 1. Research
Read the source (repository README, docs and code; article; thread). Collect 3–6 concrete, checkable facts,
one surprising angle, who it happens to, what is in the way,
and what the viewer gets out of it. If you find no conflict, keep looking: a list of features is not a story. Never invent features, numbers or quotes.

## 2. Script — skill `vf-scriptwriting` — GATE 1
Write `script.md`. Then send the user exactly this (in the user's language):

> This is the script I wrote. Do you approve it? If so, paste it into your voice generator (Gemini),
> export the audio and send it to me (or drop it in `projects/<slug>/audio/`). I will assume the audio
> quality is final and write the storyboard from it. If you don't approve it, tell me what to fix.

Before sending it, `python -m vectorframes check projects/<slug>` must report no errors.
Follow it with the copy-ready narration in one code block, then the **voice direction** block for the
generator (from the skill), and the two alternative hooks so the user can swap one in. Stop and wait.

If the user approves the script and asks for a synthetic voice instead, run
`python -m vectorframes voice projects/<slug>` (edge-tts, needs internet; `--voice`, `--rate=+10%`). It ignores
the voice direction and [pausa breve] marks, so offer it as a draft. Then go on with the intake.

## 3. Intake (no gate unless something is wrong)
When the audio arrives: `python -m vectorframes intake projects/<slug>`.
It checks duration, loudness, clipping, leading silence, and writes `words.json` (one timestamp per word,
spelled as the script). If Whisper is installed, it also reports words the voice skipped or added.
- Silence at the start, clipping, or more than 60 s: tell the user in one line and ask for a re-export, or
  trim it yourself with `vectorframes convert --start/--duration` if that is all it needs.
- Script deviations: words.json follows the script spelling; mention any real change of meaning.

## 4. Storyboard — skill `vf-storyboarding` — GATE 2
Write `storyboard.md` using the real word times from `words.json` (scene boundaries on words, not guesses).
`check` must report no errors; run `python -m vectorframes animatic projects/<slug>` and send its sheets with it.
Show it to the user and ask: "Do you want me to change anything?" Wait.

## 5. Build + sound — skills `vf-video-build` and `vf-sound-design`
Implement `video.py` from the storyboard, then `sound_design.py`, and run `python sound_design.py` (writes mix.m4a).
Self-review before showing anything (checklists in the skills).

## 6. Scene review — GATE 3
`python -m vectorframes review <slug>` writes one PNG sheet per scene into `review/`.
Send the sheets (and, if you can render, a draft: `render <slug> --quality draft`) with a short
list of what each scene does. Ask for feedback. Apply it with at most 3 iteration rounds per scene.

## 7. Render — GATE 4
`python -m vectorframes lint <slug>`, then `python -m vectorframes render <slug>` → `projects/<slug>/build/video.mp4`.
`render` stops if `check` has errors, the voice is not timed or a scene has no artwork. It then measures the MP4 (size,
duration, audio) and fails if it doesn't match. Deliver the MP4 with those facts.

## 8. Learning loop
After publishing, ask the user for the numbers they can see and record them in `projects/CHANNEL.md`:
- *Stayed to watch* or skip rate low → the hook failed: change the first frame and hook type next time.
- Average percentage viewed low → the story failed: find the second where the curve drops and name that scene.
- Watched to the end but few sends or comments → no sendable moment or no real question.
Compare with the channel's own earlier videos; platforms publish no official "good" threshold.
Change one main thing per video, and don't draw conclusions from a single one.

## Rules
- Never commit video files (`*.mp4`, `*.mov`, `*.webm`): the repository is not storage for videos.
  Commit the project sources, `words.json`, `storyboard.md`, review sheets and audio only if the user agrees.
- Everything deterministic: fixed seeds, no network at render time.
- Report facts (lint result, duration, LUFS, intake warnings); never invent quality scores.
