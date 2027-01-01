---
name: vf-lyrics
description: Videos cut and sung on a song that exists (lyric video, AMV, kinetic poster), words bent to fill the frame on each beat, neon silhouettes, split worlds, impact flashes. Use when a song leads.
---

# Letra Viva: the word is a body that hears the song

For a video whose time is given by a song or a speech that already exists: lyric videos, edits, a trailer, a list of names. With a voice that explains, use `vf-kinetic`; for a song made here, `vf-pulse`.

**What it is made of** (measured in a reference: `docs/research/LYRICS.md`): a strike a second, 18 of 27 are clean cuts on a syllable, one picture language for each phrase, and a word in every shot that is scenery and not caption.

## 1. Know the song, without hearing it
```
python -m vectorframes song song.mp3 --film film.py           # beats, accents with their strength, passages; and a film that already moves on them
python -m vectorframes dissect reference.mp4 --strikes s.jpg  # if there is a reference: six frames of each strike. Open it before imitating anything
```
`film.py` has CUTS on the strong accents, BEATS, one word for each scene and `c = Cuts(CUTS, BEATS)`: `c.long(k)` lasts scene k, `c.on(k)` are its beats, `c.at(k, 12.4)` a second of the song. Correct CUTS, write the words with the second of each syllable, and replace the scenes one by one. Times come from the accents or from the user: you cannot hear the words.
**Rights**: the words of a song and its recording belong to somebody. Write words of your own over its rhythm, unless the user has the licence; keep the audio out of the repository; say at delivery that the film cannot be published with that music without permission.

## 2. Ready to copy
```python
from vectorframes.elastic import groove
from vectorframes.kinetic import backdrop, handheld, join
from vectorframes.lyric import doodles, flash, hours, split, word
from vectorframes.shaders import Blend, Shader, flat, glow

body = Shader("who", [ana.element(2)], flat("#000000"))                                         # only the outline tells who it is
s = Scene("wall", 2, "#f0123c", [
    backdrop("b", "burst"), word("w", "CAFÉ", 0, y=800, w=1000, h=880, shape="waist", beats=[0.4, 0.8], leave=1.3),     # behind the person
    groove(body, [0, 0.4, 0.8], x=540, y=2200),                                                   # the body hears the song
    Blend("x", [word("no", [(0.9, "HIE"), (1.1, "LO")], y=830, h=600, by="burst")], "difference")])  # over the person: it turns over every colour
handheld(s, kicks=[0.4, 0.8])                                                                    # the camera never rests, and jumps on the beat
composition = Composition(scenes=join([s, ...], "cut"), shutter=0.5)
```
Sound: `python -m vectorframes song song.m4a --over film.py -o mix.m4a` (`over_song` in Python): the song, which gives way at each large blow, and every strike over it. `--level` raises the strikes; a dense song asks for 0.85.
Complete film, 15 scenes: `examples/lyrics.py`.

## 3. The pieces
| Piece | For |
|---|---|
| `word(id, text or [(second, syllable)], at, w=, h=, shape=, by=)` | THE word: its letters fill the box. `shape`: flat wedge wedge_left belly waist arch flag stairs. `by`: over (too large, shrinks), slab (a sheet that opens from the left), burst, rise, drop, cut |
| the same with `w=None, h=90, lit="#ffee22"` | a line that is read and sung: it grows from its middle, the sung syllable in colour |
| `rough=0.05, boil=7` | cut with scissors and redrawn 7 times a second; with `fill` dark and `stroke` bright, a sign of neon |
| `Blend(id, [word(...)], "difference")` | a second word over the first and over the person, always legible |
| `flat(color, rim=)` in a `Shader`, then `glow` | a person as a neon shape. `grin`-like lines over it give a face (see the example) |
| `groove(e, beats, x=, y=)` | any body dances: sinks on its feet on each beat and leans to the other side |
| `flash(id, at, [the same elements], colors)` | two drawn frames at THE strike. Once, twice at most |
| `split(id, left, right, at=)` | the same person in two worlds, with a border that can move |
| `hours(id, [(0, "day"), (1, "dusk"), (1.8, "night")], y=, h=)` | waiting: the sky jumps on the beat and people do not |
| `doodles(id, n)` | scribbles around who floats |
| `backdrop(..., "squares" / "torn" / "beam")` | a dark room, paper cut anew, a column of light |
| `handheld(scene, kicks=, push=)` | no scene is still while a word is read |

## 4. How to direct it
1. **One language for each phrase**: white paper, neon, red poster, landscape with black bars, two worlds... A new phrase, another language; the same one returns once, so that the film has a rhyme.
2. **The word has a place**: behind the person (they cover a letter and the word is still understood), over them in `difference`, at their feet, from top to bottom. Never the same place in two shots that follow.
3. **Cut on the syllable**, not near it. In a shot, each new syllable pushes the others (`word` does it) or changes the whole word; `leave` 0.11 s before the next.
4. **A body for each beat**: `groove` at 0.6 to 1.4, more in shapes than in faces. Poses change on the accents (`.pose("point", at=)`).
5. **Contrast**: after a red scene with four words, a white one with a line and a body that rolls. The strongest picture goes to the strongest accent, with a `flash` before it.
6. **A story of three lines** holds it together: who, what they want, what goes wrong; the last shot answers the first.

## 5. Check it
`python -m vectorframes render film.py --scenes wall,strike` paints two scenes with their sound in a minute; `render film.py --parts` the whole film, and later only what has changed. `dissect film.py` says before that where nothing strikes. Then `dissect film.mp4 --against reference.mp4` and `safe film.mp4`.
| Measure | Target |
|---|---|
| frames that move | over 95 % |
| longest rest | under 0.3 s |
| strikes | the number of accents that you chose to show |

## Traps
- A word of five letters or more behind one person loses its middle: put it higher, or the person lower (feet under the frame).
- `word` has `x=540` by default: inside a `Group` that moves, say `x=0`.
- Syllables go with `w=` fixed: the box does not change, the letters get thinner. With `w=None` the line grows to both sides: leave room.
- `difference` with white turns over everything; with a colour, black stays of that colour.
- Filters, blends and `shutter` together take a lot of memory: always `--parts`.
- Names and lines to be read: y between 288 and 1248. A wall of letters may go outside, what it says must not depend on it.
- No more than three changes of the whole colour in a second.
