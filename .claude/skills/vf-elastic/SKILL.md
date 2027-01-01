---
name: vf-elastic
description: Movement of rubber with personality, anticipation, squash, overshoot, rubber-hose limbs, morphing, bouncy letters, whole characters. Use when it must feel elastic, expressive, alive, never robotic.
---

# Movimiento Elástico: things with weight and temper

For whatever travels, hangs, changes shape or speaks with its body: a text, a photograph, a logo, a square, a character. It fixes **how** things move, never how they look: colours, line, type and style stay those of look.py.

You give the place and **the second of the blow** (`at`, on the word). Anticipation, arc, stretch, squash, overshoot and trembling come by themselves, and so does the sound.

## Ready to copy
```python
from vectorframes import Composition, Scene
from vectorframes.elastic import Pose, Shifter, Stop, bouncy_text, carried, perform, tail, toon
from vectorframes.kinetic import join

logo = perform(my_logo, Stop(0, 540, -200), Stop(0.5, 540, 900), Stop(1.6, 800, 600, arc=300), feel="jolly")      # any element, drawn around (0, 0)
ribbon = tail("rb", carried(logo, 0, 60), length=240, color="#ff5a3c")                                            # hangs from it and arrives late
guy = toon("guy", Stop(0, 540, 1290), Stop(1.2, 300, 1290, arc=260), squirm=[(2.0, 3.2)], color="#7a5cff")        # a whole character; (x, y) is its floor
idea = Shifter("idea", Pose(0, "circle", 540, 700, 300, "#ffc928"), Pose(1.2, "star", 540, 620, 480), Pose(2.4, "circle", 540, 900, 3000))   # becomes the next background
title = bouncy_text("t", "COSQUILLAS", 0.8, by="domino", y=430, leave=2.2)
composition = Composition(scenes=join([scene_a, scene_b], "goo:left"), shutter=0.6)
```
Sound: `score(design, composition)` of `vf-kinetic`. With recordings of your own: `heard(guy, Hit(2.0, "giggle"))` and `score(..., files={"giggle": "giggle.mp3"})`.

Complete film, ten scenes and no fade in any of them: `examples/elastic.py`.

## The pieces
| Piece | For |
|---|---|
| `perform(e, *Stop(at, x, y, arc=, dur=, turn=, size=), feel=, lag=)` | any element that travels. `lag=0.1` on a copy: what accompanies it |
| `carried(logo, dx, dy)` | the place of something performed, for what goes with it |
| `springy(animation, freq, damp)` | makes late and elastic **any** animation that exists: a look, a hand, an axis, a size |
| `hose(id, a, b, length=, end=)` | an arm, a leg, a cable: bends without an elbow and lengthens when it does not reach. a and b can move |
| `tail(id, root, angle=, curl=, tip=)` | hair, tail, antenna, ribbon: each part repeats the one before, later |
| `glove(id, wiggle=, point=)` | a hand that tickles or points; alone, or at the `end` of a hose |
| `eyes(id, look=, blinks=, happy=, wide=)` | attention: what something looks at is what the viewer looks at |
| `toon(id, *stops, shape=, left=, right=, squirm=, mouth=, front=)` | body, face, arms and legs, all with their own delay. `.body` is its middle. `front=` puts on it a screen, folds, glasses |
| `Shifter(id, *Pose(at, shape, x, y, size, color, turn))` | one shape that becomes others. `shape`: circle, square, bar, triangle, star, burst, flower, heart, drop, bean, cloud, bolt, or the `d` of a path in one piece. `.rider()` for its face |
| `bouncy_text(id, text, at, by=, leave=)` | `jump`, `hop` (something jumps on each letter), `accordion`, `domino`, `yank`, `grow` |
| `join(scenes, "goo:up" / "goo:down" / "goo:left" / "goo:right")` | the next scene enters as a thick liquid |

`feel`: **jolly** (default), **rubber** (old cartoon), **jelly** (goes on trembling), **heavy** (takes time, nothing moves it), **nervous**, **lazy**, **crisp** (a logo, a figure, a serious subject). One per character, always the same: that is its personality. Your own: `Feel(gather=, soft=, over=, wobble=, calm=, pace=)`, from 0 (a machine) to 1 (a lot).

Already in `vf-motion-fx`, not repeated here: entrances and accents for one thing (`moves`), `jelly`, `bend`, `Puppet`, `Rig`. In `vf-kinetic`: backgrounds, `punch_in`, `flip`.

## A laugh
```python
guy = heard(toon("guy", Stop(0, 540, 1280), squirm=[(0.1, 1.8)], happy=[(0.1, 1.8)], mouth=1), Hit(0.1, "giggle", gain=1.5))      # heard, Hit: vectorframes.kinetic
```
`squirm` does the picture: the body twists from side to side and shakes faster than it twists, the feet stamp in turns, the arms are thrown about, the mouth opens. `happy` closes the eyes in an arc. Add `bouncy_text("j", "JAJAJA", 0.3, by="jump", feel="jelly")` and, if somebody tickles, a `hose` with `glove(wiggle=1)` at the side.
The voice of the laugh is **not** made by VectorFrames: it is a recording (a sound-effects generator such as ElevenLabs, or your own), given with `score(..., files={"giggle": "giggle.mp3"})`. Keep it outside the repository and check its licence. Without one, use `Hit(0.1, "boing")`.

## Which principle, which function
| Principle | Where it is |
|---|---|
| Squash and stretch | `perform`, `toon`, `bouncy_text`: along the velocity in flight, against the floor in the blow |
| Anticipation | `perform`, `Shifter`, and the exit of `bouncy_text`. More: `Feel(gather=0.8)` |
| Overshoot, settle | all of them; for any other animation, `springy` |
| Follow through, overlapping | `tail`, `hose(loose=)`, `lag=`, the face and the arms of `toon`, the points of `Shifter` |
| Secondary motion | a `tail`, the eyes, `springy` on what it carries |
| Weight | `feel`, and the feet of `toon`, which leave the floor last |
| Morphing, chained transitions | `Shifter` with a last `Pose` of 3000 or more: it is the background of what follows |
| Micro movement | `Shifter`, `toon` and `tail` breathe alone; for the rest, `breathe()` of `moves` |

## How to direct it
1. **An intention first.** Write in three words what the thing wants in the scene (hides, shows off, is afraid). Choose `feel` and `look` from that, not from what is free.
2. **Look, prepare, act, react.** The eyes go first (0.1 to 0.2 s), then the body gathers, moves, and something else answers: who is beside it, the text, the colour (`flip`).
3. **One exaggerates, the others accompany.** The hero with `rubber`; the title with `jolly`; the small things late.
4. **Contrast of rhythm.** After three quick blows, one second in which only the eyes move. An even rhythm is robotic even with perfect curves.
5. **Nothing appears: it arrives from somewhere.** From outside, from inside another thing, from a shape that changes. Opacity is for light, not for entrances.
6. **The next scene is born from this one**: the same character in the same place, a `Shifter` that grows, or `zoom:x,y` and `goo` from the side where the movement goes.
7. **The title stays whole** for 0.5 s at least. Movement goes around the reading.

## Check it
`dissect <film.py or project>` names, before rendering, the seconds in which nothing happens. `preview --count 32` over one scene shows the poses: each should be understood in silhouette. Then the numbers of `dissect` in `vf-kinetic`. Look at the blows: the hero must be flattest on the frame of the word.

## Traps
- A hand in front of a face hides the joke: stop it at the side of the body, 250 px from its centre. A `glove` reaches 1.3 times its `size` from the wrist.
- Two flights need 0.35 s between them, or there is no time to travel: it is refused with the seconds.
- `toon`: with captions, its floor at y 1290 and the captions at y 1440 (`caption_elements(words, "kinetic", y=1440)`).
- A `turn` of a `Pose` adds to the ones before: undo it with its negative before a cloud or a heart.
- After a `flip`, a coloured `backdrop` keeps its old colour: use white at 0.24.
- `hose`: `bow` chooses the side of the elbow. If the arm crosses the body, change its sign.
- Serious subjects: `crisp` or `heavy`, and no eyes. Elastic is not the same as comic.
- A photograph in `perform` deforms whole. Faces of real people: `feel="crisp"`.
