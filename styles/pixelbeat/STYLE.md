---
name: pixelbeat
aliases: pulso, dithering, pixel dithering, dithering pixelado, pixelado dithering, pixelado con dithering, dither, dithered, pulse, pixel sincronizado, satisfying pixel
format: pulse
description: Dithered pixels tied to the music. A machine, a body or a mechanism in big pixels (270x480), few colours per material and dark outlines, where EVERY action falls on the beat and is heard. No voice; it loops. For how things work, repositories, games, counts and processes.
---

# Style: pixelbeat

What the user means by "the style pixelbeat" (first called "dithering", then "Pulso"; both still work) or "pixelado, sincronizado con la música": videos in which nothing happens without its sound and nothing sounds without being seen. They asked for it
with six references that they called "extremely satisfying". It has no voice, so it is a format of its own: `new` leaves a project with `beats.md` in place of script and storyboard, and the skill is `vf-pulse`.

The user approved `projects/disco-duro/` as exactly what they wanted, picture, sound and music (December 2026): it is the reference of this style, to match or beat.

## What never changes
- **The music is the clock.** The length is a whole number of bars. Actions start on beats, halves or quarters of a beat; cameras ARRIVE on the beat. The list of events moves the picture and writes the sound, so they cannot drift.
- **Every action is heard, and the sound says what it is**: a latch clacks, a weight thumps, a current zaps, a reward rises a note. In the key of the song.
- **Big pixels, drawn as pixels, always of the same size**: 4 of the video each (270x480), and three quarters of each surface dithered. The user compared 3, 4, 5 and 6 on the same video and fixed 4 for good: at 3 the dithering was not noticed on a phone,
  at 6 it was too much. It is the default of `Pulse`; do not write another. You draw with the numbers of 360x640 and the letters keep pixels of 3, so that they are read. Never a blur, a gradient or a line thinner than one of its pixels.
- **Dithering lives between two tones of the same material**, never over everything. Each material has a ramp of 3 to 6 colours; the pattern is only the step from one to the next.
- **A dark outline of one pixel** around each piece, and a thinner accent inside. The outline is a deep tone of the background, not black.
- **The thing fills the screen** and turns, opens or beats all the time. The rest is quiet and dark (or quiet and light).
- **One light for each hit**: a glow, a ring or sparks at the point of the action, gone in a tenth of a second.
- **The writing is short**: a plate with a question or a claim of two to five words, names of the parts with a thin line, one figure that changes. It opens on a beat and stays until it can be read twice.
- **The last frame leads into the first.** People see it two or three times without noticing where it began.

## What each video decides
The subject and its real numbers, the tempo (from the machine, if it turns), the style of the song, the palette, whether it is a solid machine, a cut-open body or a character with a face, and the surprise.
Do not reuse the palette of `look.py` as it is if the topic has colours of its own.

## Pieces
`look.py`: `MATERIALS` (steel, gold, copper, flesh, bone, glass...), `SKIES`, `THEME` for the signs and `LINE`. From `vectorframes.pulse`: solids with a camera, soft bodies with light, faces, plates, labels, counters, sparks, waves.
**Máquinas** (gears, chains, engines, pistons, electric motors, with their real movement) and **Cortes y Rayos X** (cuts, layers that open one per beat, X-rays with a glass shell and the inside cut in half) are ready: `references/machines.md` of the skill, `examples/machines.py`.
A finished video to read before writing one: `projects/disco-duro/` (its `beats.md` and `video.py`). A second one, with an engine, a clutch, a chain, shavings and a clear body: `projects/motosierra/`.

## Mixed with another style
"Mezcla pixelbeat con vector-irasutoya": `new` writes both in brief.md and leaves a video.py of `@v.scene`: sharp 1080x1920 scenes drawn with the other style, on the same clock, events and song, and windows of pixels with `s.pixels(id, draw)`.
Give each look a reason to be there: in `projects/siete-estilos/` seven looks are seven answers to one question and one character crosses all of them. How: `python -m vectorframes read vf-pulse api`.

## With a voice, or over another style
This format has no narration. If the user wants a voice too, make a normal video (`new` without this style, `- Tools: Filtro Dithering`) and finish it with `render <slug> --dither`: the look, without the tie to the music.
Say which of the two you chose. The same filter works on any MP4 or image: `python -m vectorframes dither <file>`.

## Mistakes seen while making it
- A flash of white on beat 0 hides the cover: the first frame is what the feed shows. Open with the thing and its question already there.
- Polished discs and flat faces went to one flat white: give them `brushed()`, or less `shine`.
- A letter D read as an O and an H as an N when their corners were rounded: that is why the alphabet in `letters.py` is drawn by hand.
- The machine closed the loop and the question did not: it appeared from nothing in the first frame. A sign may cross the loop.
- Two tags that arrive on the same beat are read by nobody.
- One view of a machine had its bar on the wrong side: a machine is not symmetrical, so find out which side is seen before building it, and turn everything (chain, rotation) with it.
