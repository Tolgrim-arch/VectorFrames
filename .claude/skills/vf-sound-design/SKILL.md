---
name: vf-sound-design
description: Use to design and mix sound effects for a VectorFrames video - choosing SFX presets per moment, aligning hits to cuts and words, reward ladders, stereo space, ambience, ducking under the voice, loudness, and how to verify the mix without listening.
---

# Sound design (immersive, rewarding, never tiring)

Tools: `vectorframes.sfx` (49 deterministic procedural presets, the SFX Studio engine) and
`vectorframes.sound.SoundDesign` (timeline + mix). Reference: `examples/pixelai/sound_design.py`.

## Why sound matters
Sound tells the brain when something happened. A hit that lands on the frame where the image changes
makes the edit feel intentional. Rising rewards (pitch ladders) create anticipation and a small "win"
each step, which is the dopamine loop of games and good ads. Space (stereo, ambience) makes it immersive.

## Preset map (by job)
| Moment | Presets |
|---|---|
| Cut / scene change | `whoosh`, `swish`, `sweep-up`, `sweep-down` (align="peak" on the cut) |
| Build to a reveal | `riser` (align="end" on the reveal word), `reverse` |
| Big reveal / logo / end card | `cinematic-hit`, `logo-reveal`, `stinger` |
| Element pops in | `pop`, `blip`, `tap`, `click` |
| Typing / UI | `tick`, `click`, `toggle`, `switch` |
| Positive result / check | `confirm`, `success`, `coin`, `pickup` |
| Big achievement | `achievement`, `level-up`, `unlock`, `power-up` |
| Problem / error | `error`, `glitch`, `retro-damage`, `cancel` |
| Impact / weight | `punch`, `hit`, `thud`, `crash`, `explosion`, `landing` |
| Magic / sparkle | `sparkle`, `magic-burst`, `cast`, `heal`, `teleport` |
| Movement | `jump`, `dash`, `bounce`, `slide`, `footstep` |
List all: `python -m vectorframes sfx list`. Audition one: `python -m vectorframes sfx render <id> -o x.wav`.

## API
```python
sd = SoundDesign(comp.duration, narration=voice_file, words=words, ambience=Ambience(level=0.05), duck_db=-6)
sd.transition(cut_t, direction=±1)              # whoosh peak on the cut, panned along the motion
sd.build_up(T("PixelAI"), length=0.8)           # riser ending on the reveal
sd.add(T("word"), "cinematic-hit", duck=False)  # hero hits are not ducked
sd.ladder([T("a"), T("b"), T("c")], "confirm", start=2)   # rising major-scale rewards
sd.add(t, "pop", pan=SoundDesign.pan_from_x(x))  # pan from the element's screen position
sd.export("mix.m4a")                             # limiter + loudnorm to -14 LUFS
```
Repeated presets are varied automatically (round-robin seed and pitch). Tweak a single cue with
`pitch=` (semitones), `length=`, `seed=`, `reverb=`.

## Mixing rules
- Voice first. Effects are ducked about 6 dB while the narrator speaks; hero moments use `duck=False`.
- Density: 1 cue per 1–2 s on average; up to 3 per second inside montages; leave silence before big hits.
- Do not stack more than 2 cues within 80 ms, unless they are designed layers (hit + sparkle).
- Pitch ladders for 3–5 consecutive rewards; reset the ladder for a new section.
- Pan follows motion: whoosh toward the direction of the transition; pops at the element's x.
- Ambience: `Ambience(level=0.04–0.07)`; darker (`brightness` 0.2–0.35) under tech or drama, brighter for upbeat.
- Final loudness -14 LUFS integrated, true peak ≤ -1 dBTP (export does it).

## Verify without listening
- `ffmpeg -i mix.m4a -af ebur128=peak=true -f null -` → I ≈ -14 LUFS, peak ≤ -1 dBTP.
- Spectrogram: `ffmpeg -i mix.m4a -lavfi showspectrumpic=s=1600x400:legend=1 spec.png`. Look at the image:
  transients should line up with the cuts and reveal words; no wall of noise over the voice band (300–3 kHz).
- Ask the user to listen at gate 3; adjust the cues they mention (gain, preset, timing).
