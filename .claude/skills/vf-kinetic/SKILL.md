---
name: vf-kinetic
description: Fast, addictive shorts where every frame moves and every strike is heard, living backgrounds, giant type, blurred joins, sound from the picture. Use for dynamic, energetic, kinetic videos.
---

# Edición Cinética: something happens in every frame

**This is the door to motion graphics.** Five skills share one engine, and their pieces mix in one film:
| What leads | Read | Begins with |
|---|---|---|
| a voice, a list, figures, news with energy | this one | `new`: video.py and sound_design.py already have `join`, `shutter` and `score` |
| a character, a logo or a thing with temper | this one, then `vf-elastic` | the same |
| a song that exists, and nobody narrates | `vf-lyrics` alone | `song song.mp3 --film film.py`: a film that already moves on it |
| a voice that tells a case, a controversy or news with proofs | this one, then `vf-reportage` | `voice lines.txt --test`, and `examples/reportage.py` |
| a product, an offer, a brand, without a voice | `vf-promo` alone | a copy of `examples/promo.py`, with its own song |
Names and arguments of all of it: `python -m vectorframes moves kinetic`, `moves elastic`, `moves lyric`.

For videos that must hook by pure movement: lists, curiosities, games, repositories, news with energy. Not for grief, terror that waits, or a slow explanation: there, `vf-motion-design` rules and stillness is worth more.

**What it is made of** (measured in a reference that works: `docs/research/KINETIC.md`): a strike every 0.9 s, never more than 0.3 s at rest, 98 % of the frames moving, and only one strike in seven is a clean cut. The energy is *inside* and *between* the scenes, not in cutting more.

## Ready to copy
```python
from vectorframes import Composition, Scene
from vectorframes.dynamic_text import dynamic_text
from vectorframes.kinetic import backdrop, balloon, flip, join, letters, odometer, punch_in, type_wall

a = Scene("hook", 1.6, background="#ffd22e", elements=[backdrop("b", "burst"), balloon("t", "TETRIS", 0.05, color="#2745ff")])
b = Scene("figure", 2.4, background="#16c95a", elements=[backdrop("c", "dots"), odometer("n", "35 MILLONES", 0.3, size=150)])
c = Scene("word", 1.5, background="#2745ff", elements=[type_wall("w", "¿SEGURO?", 0.2, focus="#ffd22e")])
flip(b, (1.4, "#ff4b3a"))                         # 1. the whole colour changes on a word
punch_in(b, (0.9, 1.35, 540, 700), (1.4, 1))      # 2. the camera jumps to the figure and back
composition = Composition(scenes=join([a, b, c], "whip:left", "zoom"), shutter=0.8)     # 3. joins, and the blur of a real camera
dynamic_text(composition, words)                  # 4. the words of the voice, by themselves. at={"hook": None} where a scene writes what is said; small captions: caption_elements(words, "kinetic")
```
Sound, in sound_design.py: `from vectorframes.kinetic_sound import score` and `score(design, composition)`. Every piece knows when it strikes and how that sounds: **do not write those cues by hand**.

**In a project with a storyboard** all this is already written (`new` with "dinámico", "motion graphics"...; or `tools edicion-cinetica --project <slug>` before you touch video.py). Transitions are `cut` in storyboard.md; `flip` and `punch_in` on `composition.scenes[i]` go before `join`.

The order is always `flip`, `punch_in`, `join`. No length changes: words stay on their words. Complete film of 12 scenes: `examples/kinetic.py`.

## The pieces
| Piece | For | Sounds as |
|---|---|---|
| `backdrop(id, "burst" / "dots" / "grid" / "waves" / "stripes")` | the place of every scene: it is never a flat colour. Change the kind when the scene changes | nothing |
| `letters(id, text, at, by="arc" / "drop" / "spin" / "stretch" / "rush", leave=)` | a name or a title | by its arrival |
| `type_wall(id, word, at)` | THE word, filling the frame. Once or twice in a video | slam |
| `balloon(id, text, at)` | a short word with joy; up to 8 letters | pops |
| `odometer(id, "4.523", at, dur=)` | any figure | ticks, knock at the end |
| `mosaic(id, beats=[0.1, 0.8, 1.5])` | a list, a system, an effect with no picture of its own | clack on each beat |
| `punch_in(scene, (second, size, x, y), ..., (second, 1))` | a second and third strike in a scene without drawing more | soft rush |
| `flip(scene, (second, colour))` | a turn in what is said: but, no, suddenly | clack |
| `join(scenes, ...)`: `whip:left/right/up/down`, `push`, `zoom:x,y`, `flood:x,y`, `wipe`, `goo:left/right/up/down`, `pixels:x,y`, `cut` | every change of scene. `zoom` and `flood` begin in the thing that causes them | whoosh, rush |

Anything else moves with `animate(...)` of `vf-motion-fx`, **and its blow is heard alone** (`drop` a thump, `pop` a pop). `heard(animate(...), Hit(0.4, "slam"))` replaces that sound; `animate(..., sound=False)` is silence. Kinds: whoosh, rush, thump, slam, tick, clack, pop, roll, glass, boing, key, data, shutter, riser. Characters, morphing and letters with a body: `vf-elastic`.

## How to build it
1. **One idea per phrase**: a scene of 1.5 to 4 s for each. Write next to each scene its strikes: the entrance, the word that matters, the turn. If a scene has 1.5 s without one, give it a `punch_in`, a `flip` or something that enters **on a word**.
2. **Three layers move, one leads.** Behind, the `backdrop`, slow. In the middle, the hero or the word: the fast one. Alive, the mascot or a figure that blinks and nods (`headbop(bpm=)` of the song). Two fast things at once cancel each other.
3. **Hand over the eye.** What leaves tells where to look: it goes out to the left, the next enters from the right. Consecutive whips change direction; the same join is not used twice in a row.
4. **Arrive fast, brake long**: 0.1 to 0.15 s of flight, 0.3 to 0.5 s of settling. Exits take half of an entrance. Cut in the fastest frame (`join` does).
5. **Flat, saturated colour**, another one in each scene; one dark one for the serious part. Type at weight 900 and 150 px or more. One family.
6. **A character that stays** (a `ShapeGuy`, a piece with eyes) ties together places that change all the time.
7. **The reading wins**: a title is whole and quiet for 0.5 s at least, while the background goes on. Captions stay sharp always, in one place.

## Sound: each one means something
- A sound exists because something is seen to strike. Weight decides: small = `tick`, `pop`; a card = `thump`; the turn of the story = `slam`, two or three in a video.
- The voice is alone in the centre. Whooshes are wide and low, clicks short and dry. `score(..., level=0.8)` lowers them all together.
- Music changes where the story does (`Score(mood, [(0, 2), (6.1, 3), (13.3, 1)])`), and falls before the largest blow.
- Under a slow voice nothing works: a take between 165 and 190 words a minute, without silences longer than 0.25 s except the one you choose.

## Check it, with numbers
```
python -m vectorframes dissect my-video                       # seconds, before any render: where nothing strikes or the picture stops
python -m vectorframes preview my-video --count 40 --real     # the blur and the filters as the browser paints them
python -m vectorframes dissect out/video.mp4 --sheet frames.jpg --fps 6
python -m vectorframes dissect out/video.mp4 --against reference.mp4
```
| Measure | Target | If it fails |
|---|---|---|
| a strike every | 0.7 to 1.2 s | look at `strikes at`: where there is a hole, a `punch_in` or an entrance on a word |
| longest rest | under 0.3 s | that scene has no `backdrop`, or an exit leaves it empty |
| strikes that are heard | well over what chance gives | a movement without `Hit`, or the music covers it |
| loudness | -14 LUFS, peak under -1 | `design.export` already does it |

Then look at the sheet at 6 frames a second: two things on top of each other, a word outside the frame, a frame nobody can read. Numbers say that it is alive, not that it is good. You have not heard it: do not say that it sounds good.

## Traps
- `shutter` costs time: about 10 s of render for each second of video. Use `--quality draft` while you work, and `shutter=0` to look at positions.
- Blur needs speed: a slow thing with `shutter=0.9` looks the same. What jumps (a cut, something that appears) is not smeared, on purpose.
- The last 0.2 s of a scene and its first 0.15 s belong to the join: start what matters after that.
- No flashes: never more than three changes of the whole colour in one second (epilepsy). `flip` and `mosaic` count.
- Two joins need scenes longer than `dur` (0.5 s). For a faster list, `cut` or one scene with `letters(leave=)`.
- `punch_in` cuts what is wide: with size 1.35, a word of more than 800 px loses its first letter. 1.15 when a title is on the screen, 1.5 to go to one thing; and come back with `(second, 1)`.
- Everything loud is nothing loud: before the largest strike leave 0.3 s in which only the background moves.
