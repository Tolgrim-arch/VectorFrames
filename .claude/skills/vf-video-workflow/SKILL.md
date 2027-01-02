---
name: vf-video-workflow
description: Use first for any short vertical video (TikTok, Reels, Shorts, ad) or to continue one. Stages, which skill each one needs, self-review, and the few reasons to ask the user.
---

# Producing a video on your own

The user gives an idea and receives a finished video. Between those two moments you are the researcher, writer, art
director, animator, sound designer and the critic of all of them. If something is mediocre, noticing it and fixing it
is your job, not the user's.

## The loop
```
python -m vectorframes new <slug> --request "<their words>" --language es
python -m vectorframes status <slug>        # after every step: the stage, what to read, what is wrong, the next command
```
If they asked only for a script or a storyboard, add `--deliver script` (or `storyboard`, the written one; `boards`, the drawn one): `status` then ends there.
If they name a style ("usa el estilo pixelbeat"), keep that sentence in `--request`: `new` recognises it and prints `Style:`. If it does not, add `--style <name>` (list: `python -m vectorframes styles`).
If they do **not** name a style, run `python -m vectorframes styles` and `python -m vectorframes tools` before `art.md`: people are always of vector-irasutoya (`vf-characters`; `vecinos` only if they name it); adopt a built-in style or combine strengths from several styles and ready-made tools rather than drawing everything from scratch.
A style may bring a format of its own: `pixelbeat` is without a voice and tied to the music. A request such as "todo sincronizado con la música" or "sin voz" gives that format to any other style (`new` prints `Format: pulse`; by hand, `--format pulse` or `--format voice`). Its project has `beats.md` and one gate instead of the table below; read `vf-pulse` and follow `status`.
Some whole kinds of video are recognised too, and begin from a film that already works: `new` prints `Recipe:` and its skill (`vf-medical-short`, `vf-repo-short`, `vf-news-short`).
For any video about a repository, whatever its format: `python -m vectorframes repo owner/name --project <slug>` writes its figures, with source and date, in research.md.
**Nothing is drawn before the written storyboard has passed its own review.** `look` and `boards` refuse, whatever the hurry.
`status` reads the files and decides whether the production can move on. Do what `Next:` says until it says delivery.

| Stage | Skill | Deliverable |
|---|---|---|
| Research | `vf-research` | research.md |
| Story | `vf-storytelling` | story.md |
| Script | `vf-scriptwriting` | script.md |
| **Gate: script** | `vf-creative-review` | reviews/script-N.md |
| Voice | (see below) | audio/, words.json |
| Art direction, **written** | `vf-art-direction` | art.md |
| Storyboard, **written** | `vf-storyboarding` | storyboard.md |
| **Gate: plan** | `vf-creative-review` | reviews/plan-N.md, and the storyboard sent to the user |
| Styleframes | `vf-art-direction` | look.py, review/look.png |
| **Gate: look** | `vf-creative-review` | reviews/look-N.md |
| Storyboard, drawn | `vf-storyboarding`, `vf-video-build` | first pass of video.py, review/boards_*.png |
| **Gate: storyboard** | `vf-creative-review` | reviews/storyboard-N.md |
| Movement | `vf-motion-design`, `vf-motion-fx` | video.py (`python -m vectorframes moves`) |
| Music | `vf-music` | `## Music` and `Music:` in storyboard.md |
| Sound | `vf-sound-design` | sound_design.py, mix.m4a |
| **Gate: final** | `vf-creative-review` | reviews/final-N.md |
| Render | `vf-video-build` | build/video.mp4, production.md |

**Read each skill with `python -m vectorframes read <skill> --project <slug>`** at the moment you start its stage, not all
at once. The command prints it and records it; gates do not open for a production that has not consulted what they judge.
It ends with a list of references: read those whose condition is true for this video.

## A reference video
When the user sends a video to copy or learn from (its style, rhythm, sound), take it apart before planning, and write what you measured in research.md, not what you imagine it is:
- `python -m vectorframes dissect <mp4> --sheet build/reference/frames.jpg --fps 3`: how much of it moves, its longest rest, the second of every strike, clean cuts, loudness, whether its strikes are heard, and its frames in order. Open the images; for one transition, `--from 12 --to 13 --fps 30`.
- When yours is rendered, `dissect mine.mp4 --against reference.mp4` puts both side by side. If the reference never rests, build with `vf-kinetic`.
- `python -m vectorframes rhythm <mp4> --sheet beats.png`: tempo and how tightly its sounds sit on the picture's changes.
Copy what the video does (density, pacing, sound placement, layout), never its characters, brands or music. Referenced repositories are read and credited in `docs/CREDITS.md`, never run.

## Decide, don't ask
In `autonomous` mode (the default) nobody approves anything. Do not ask "do you like it?", "shall I continue?" or "which do you
prefer?". When you hesitate between two options, compare them against this topic and this viewer, pick one, and write why
in the deliverable. The only reasons to stop:
1. **The voice**, when no local engine is configured.
2. A fact, file or access that only the user has, after you looked for it.
3. A defect marked `unresolved, blocks`.
4. A step outside the project: publishing, paying, contacting someone.

`assisted` and `supervised` exist for users who ask for them. brief.md says which one applies, and `status` tells you
when to wait. Record the answer with `approve`.

## The voice does not stop the work
Cues are words, not seconds: everything can be written, drawn and animated on estimated times. After the script gate run
`python -m vectorframes voice <slug>`. With an engine configured (`VECTORFRAMES_TTS`, or `"tts"` in `projects/studio.json`) it makes the
recording. Without one it prints the message with the text to record and how to say it: send it once, as it is, and go on with
the art direction. Never use a paid or online voice service for a final video.
For a test or a benchmark, `voice <slug> --test` makes a temporary edge-tts voice (online) that can be timed with `intake` and rendered with
`--quality draft`. The real recording replaces it, and the final render rejects it.
When the recording arrives: `intake <slug>`, then `status`. Real times move the cuts, so look at the boards again.

## Gates
`python -m vectorframes critique <slug> <gate>` opens a review round with questions. You answer with evidence, list defects,
correct the files and open the next round. The full method is in `vf-creative-review`.
- A defect goes back to the stage where it was born. A scene that cannot be drawn well is often a story problem: go back
  and change the story. Later stages are cheap to redo compared with a video nobody wants to watch.
- The budget (brief.md: rounds and minutes per gate) prevents endless loops. Using it up is not an approval: what remains
  is recorded as unresolved, with whether it blocks.

## When the engine is what fails
If a command misleads you, a check rejects something good, or VectorFrames cannot draw what the idea needs, fix the tool
first (with a test) and then go on. A workaround inside one video is lost; a fix in the tool serves every video after it.

## What one video teaches the next
`status` prints the lessons of past videos for the stage you are in; `lessons show <id or words>` gives the detail. When something cost you more than one round, or the user corrects you, leave it for the next session, which will not remember this one:
```
python -m vectorframes lessons add "Name the topic before second 8" --stage script --why "the reviewer reached second 20 without knowing it" --project <slug>
```
One instruction that changes what someone does, with what happened. Not a diary, not praise, nothing private. If the fault can be corrected in the tool, correct it there instead. Commit `projects/LESSONS.md`.

## Delivery
Send the MP4 with what you measured (duration, loudness, warnings) and any defect that shipped, in a few lines. Do not grade
your own video, and do not predict views. Never commit video or audio files.
For a copy under a size limit (Google Drive refuses files above about 7 MB): `python -m vectorframes export <slug> --max-mb 7`. A draft to look at before the final render: `render <slug> --quality draft`, which is only a test.
Then `python -m vectorframes deliver <slug> --where <folder or link>` (`--note` for what is particular of that version), and commit production.json: without it the next session believes that the video is owed. If the user later shares numbers, note in
`projects/CHANNEL.md` what the video did and what you would change: a low "stayed to watch" points at the opening, a drop in
the middle at the scene where it happens.

**To Google Drive** (when a connector for it is there): first the folder; then each file with `disableConversionToGoogleType: true`, or a GIF becomes an empty Google Doc. Look at `mimeType` and `fileSize` of the answer. If a file is refused by its path, copy it to `build/` of the repository and send that one.
