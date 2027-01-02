---
name: vf-reportage
description: Narrated news, lists or stories told with evidence on a dark desk, words that the voice writes, things made of pixels, figures in lights, searches, marks on faces, a recap wall, cut on a given song.
---

# Edición Reportaje: the picture is the evidence

For a voice that tells something that happened: a controversy, a launch, a case, a list with figures. The look is that of who investigates: a dark room that breathes, and things that appear, are marked and pile up. It is one more family of `vf-kinetic` (read it first: joins, sound, rhythm); facts and fairness come from `vf-news-short` and `vf-research`.

**What it is made of** (measured in a reference: `docs/research/REPORTAGE.md`): a picture idea for each phrase of 1 to 3 s; no captions, because each word is part of the layout and comes in focus when it is said; a dark frame between two full of colour; squares as the matter of everything.

**Only the text?** It needs none of this: `CAPTIONS = "dynamic"` in look.py (a new project has it), or `dynamic_text(composition, words)` in a film of one file, writes the whole voice by itself. `spoken` is for a phrase that you want to direct by hand; without `words` it also works in a film without a voice: `spoken("t", "se *acabó*", since=0.4)`.

## 1. The seconds first
With a song that leads and a test voice, write the phrases on the accents of the song and each one falls there:
```
python -m vectorframes song music.wav                                     # accents: put the phrase that matters on a # or ^
python -m vectorframes voice lines.txt --test --rate=+14% -o voice.wav    # lines.txt: `4.7 | what is said`, one line for each phrase
```
It says which phrase does not fit, and leaves voice.json: every word with its second. With a recording of the user, `intake` leaves words.json, and `heard_words` reads both.
`marks` are the seconds in which a scene begins: 0.05 to 0.1 s before its first word.

## 2. Ready to copy
```python
from vectorframes.reportage import dotted, heard_words, hud, night, pixels, search, spoken, target, recap
words = heard_words("voice.json")
say = lambda id, k, text, **kw: spoken(id, text, words, marks[k], start=marks[k], **kw)           # k: the scene

s1 = Scene("live", 2.9, "#0c0820", [
    night("n"), pixels("p", [screen], 0.02, box=(70, 680, 1010, 1480)), hud("h", ["21 DIC 2026"], at=(128, 1560)),
    say("t", 1, "Abrió en *directo* / la página de un juego", y=500),                             # "/" new row, *accent*, ^twice as large
    target("g", 540, 1010, 330, 330, 1.4, "STREAMER")])
s2 = Scene("figure", 3, "#0c0820", [night("n2"), dotted("d", 20, 0.3), say("t2", 2, "veinte=20 minutos", y=1040)])      # says "veinte", writes 20; "de=" writes nothing
```
Sound: `python -m vectorframes song music.wav --over film.py --voice voice.wav -o mix.m4a`: the voice leads, the song goes under it, and every strike is heard. Complete film of 16 scenes: `examples/reportage.py`.

## 3. The pieces
| Piece | For |
|---|---|
| `spoken(id, text, words, since, start=)` | what the voice says, as the layout. Times are never written by hand |
| `pixels(id, [things], at, leave=, box=)` | anything is assembled from squares and comes apart into them |
| `dotted(id, 790, at, unit="%")` | the figure of the story, in lights, running up to its value. A text too |
| `peaks(id, at)` | attention or anger that climbs: a drawing, **not data** (data: `charts.line`) |
| `search(id, "what was asked", at, up=(second, y))` | somebody types and is heard; then the box goes up and the answer takes its place |
| `target(id, x, y, w, h, at, "NAME")` | corners that find a face or a proof and follow it, with its tag |
| `hud(id, [notes], at=)` | small life at the edges, and the **true** source and date |
| `icons(id, drawing, waves=[...])` | a wallpaper of one thing that jumps in a ring on a word: a crowd, letters, keys |
| `riffle(id, pages, at)` | pictures under a thumb before the title lands: the first half second |
| `fan(id, cards, at)` | proofs, options or chapters, as a hand of cards |
| `wires(id, at, beats=)` | the pause: "mientras tanto" |
| `recap(id, [(scene, second), ...], at, dim=(second, share))` | a wall with what has been seen, and over it the question. Once, before the end |
| `night(id)` | the dark room, behind all of it |
| `join(..., "pixels:x,y")` | the scene comes apart from the thing that causes the change |

New sounds of `Hit`: `key`, `data`, `shutter`, and `riser` (ends on its second: once or twice, before the largest blow).

## 4. How to direct it
1. **One proof for each phrase.** Ask "what would I put on the table to show this?": the question to the chat is a face and a chat; 20 minutes is a figure; "no answer" is a letter that falls and a 0. Not a picture of the noun.
2. **Dark, then full.** Two scenes on `night` and then one that fills the frame with a colour (the name, the turn, the reply). All dark is a slide show; all full is noise.
3. **The word that turns the story is scenery** (`word` of `vf-lyrics`, 300 px or more), and the rest goes in `spoken` at 70 to 110. One or two accents in a phrase.
4. **People act, things prove.** A character (`vf-characters`) changes feeling on the word that affects them, large and cut by the frame. A public figure: a flat caricature that is recognised by hair, clothes and what they always carry, doing only what they did in public; who has no known face, the unknown character (`vf-characters` says how to make both).
5. **Both sides with the same size and the same care**: what one says in cards with "X dice:", what the other says with its source.
6. **The end compares or asks**: `recap`, the question, and one picture with both sides.
7. Of the twelve principles: gather before a launch (the rocket sinks 0.2 s), overshoot in what lands, the tag later than the frame, the gaze before the hand. `perform` and `groove` do it (`vf-elastic`).

## 5. Check it
`dissect film.py` (holes), `preview film.py --count 40` (two things on top of each other: text and hair, notes and cards), `render film.py --scenes one`, `render film.py --parts`, and `dissect out.mp4 --against reference.mp4`.
A film of people under an open shutter takes 2 to 5 minutes a scene on 4 processors. In the background, start it with `HYPERFRAMES_RENDER_DETACHED=1 setsid nohup ... &`: without it, the render stops when its shell ends. What is painted is kept.
If the reference is a screen filmed with a phone, `dissect reference.mp4 --screen x,y,x,y,x,y,x,y` straightens it first (four corners, clockwise): without it, the still room hides the movement.

## Traps
- `box` of `pixels` is in the coordinates of the children, and what is outside disappears.
- `spoken` looks for the first time that the phrase is said from `since`: for a second phrase of the scene, pass the second from which it is said.
- The quick preview (resvg) may cut a group inside another with `clip` under `punch_in`; the browser paints it well. Look at that scene with `render --scenes` before correcting anything.
- `recap` takes the scenes **before** `join`, and each snapshot is a picture: twelve at most.
- Notes of `hud` are small: what must be read goes in `spoken`.
- A test voice and a song of somebody else are for tests: say at delivery what has to change to publish it.
