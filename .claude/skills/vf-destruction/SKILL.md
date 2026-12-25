---
name: vf-destruction
description: Contains destruction (Efectos de Destrucción), ready to use over any lit 3D place, room or flat scene of a video - explosion (explosión), fire (fuego, incendio), smoke (humo), falling debris (escombros, derrumbe), cracks on a floor or a wall (grietas) and an earthquake (terremoto) - with light that throws real shadows, a camera that trembles, buildings that lean, words that break into blocks or burn, and their sound. Use whenever the user names one of them, when something explodes, burns, collapses, cracks or shakes in a scene, or when a story needs that picture (a studio that closes, a company that falls, a scandal that explodes). Never draw fire, smoke or an explosion by hand.
---

# Destruction

It exists: what is seen, what it lights, what it breaks and how it sounds. You say what happens, at which second and where.

| The user says | Method | What is seen | What is heard |
|---|---|---|---|
| **explosión**, estalla | `.explosion(at, where, size=)` | a ball of fire eaten by smoke, dust, stones that bounce and stay, cracked and burnt floor | the blow, its rumble, each stone |
| **fuego**, incendio | `.fire(at, where, w=, h=, until=)` | flames, smoke, embers, light that flickers on walls and faces | fire that crackles |
| **humo** | `.smoke(at, where, w=, h=, until=)` | a column that the wind bends | nothing |
| **escombros**, derrumbe | `.debris(at, where, until=, n=)` | stones that fall from above | each blow, when it lands |
| **grietas** | `.cracks(at, where, reach=, wall=, hot=)` | cracks that run on the floor, or on a wall | stone that splits |
| **terremoto**, temblor | `.earthquake(at, dur, power=)` | the camera trembles, buildings lean, the floor cracks, grit falls | the ground, and what rattles |

## Ready to copy
```python
from vectorframes import Composition, Scene, Text
from vectorframes.destruction import Destruction
from vectorframes.irasuto import Irasuto
from vectorframes.scenery import scenery

D = 4.0
ana = Irasuto("ana", hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk").feel("happy").feel("panicked", at=1.05)
word = Text("w", text="Cerrado", x=540, y=300, size=150)
boom = Destruction().explosion(1.0).fire(1.4).breaks(word, 1.05)               # 1. what happens, and what it does to your things
street = scenery("tokyo-street", "night").stand(ana, "street", tall=1.5)       # 2. any place, at any hour, as always
composition = Composition(scenes=[Scene("s", D, background="#000000", elements=boom.over(street, D))])      # 3. over()
```
- **A lit place**: `boom.over(place, dur, camera)` gives all the elements, the place too. The characters go in it before. Everything stands on its floor: what is nearer passes in front.
- **A flat scene**: `boom.around(dur, sky, house, front=[hero], floor=1500)`. It happens between your things and those of `front`.
- **Under a weather**: `boom.over(place, dur, camera, sky=storm)`, with the place built with `storm.light`; flat: `boom.around(dur, *storm.around(dur, ...))`.
- **Sound**, in sound_design.py: `boom.sound(design, s.start, s.duration)`. `gain=` moves all of it. The voice pushes it down by itself.
- **See it** without a video: `python -m vectorframes place old-street --destruction explosion --at 1.3` (it happens at second 1; `--weather storm` too).

## What you choose
- **When**: seconds inside the scene, **on the word** (`s.T("cerró")`). `at=None` in `fire` and `smoke`: it was already burning.
- **Where**: in a lit place, a spot by its name (`"street"`) or `(x, z)` in metres; flat, `(x, y)` in px. Nothing: behind the characters, on the side that they leave free. A point that a wall hides is refused, with others that are seen.
- **How large**: explosion `size` 0.5 a computer, 1 a car, 2 a house. Fire and smoke in metres. Earthquake `power` 0.5 a tremor, 1 strong, 1.6 the end of the world.
- A position outside the picture or behind a wall is refused, with floor that is seen.
- `air=1.5`: an explosion in the air, without floor. `wall=(300, 700)`: the crack runs on the wall that is seen at that point of the picture. `hot="#ff7a2b"`: lava inside the crack.
- **Your things react**, and are not added to the scene again: `.breaks(el, at)` breaks a word, sign or logo into blocks that fall and stay (an explosion near that second throws them; alone, it crumbles); `.burns(el, at)` eats it with fire.
- **The day after**: `smoky_light("tarde")` is a red sky under smoke: `scenery("tokyo-street", smoky_light("tarde"))`.
- They chain: `Destruction().earthquake(0.5, 2).explosion(1.4).fire(1.6)`. Three things are a lot; one, on its word, is usually better.

## The pieces alone
330 px are a metre; the origin of each one is the floor under it.
- `vectorframes.blasts`: `explosion(id, at, size=)`, `fire(id, w=, h=)` or `fire(id, line=((x, y), (x, y)), h=)` along the top of anything, `smoke(id, h=, w=, wind=, hot=)`, `embers`. `colors=` for a fire of another colour.
- `vectorframes.rubble`: `debris(id, at, seen=flat_floor(x, y))`, `crack(id, at, x=, y=, reach=)` on a screen, a map or a face of paper, `broken(id, el, at, push=, floor=)`, `dust_fall`.
- `vectorframes.destruction_sound`: `blast(size=)`, `fire_bed(dur)`, `quake_bed(dur)`, `split()`, `rubble(hits, dur)`, for `design.track(t, lambda: blast())`.
- For effects of your own in a lit place: `place.amid(metres, [elements])` puts them between the characters, `place.lamp(..., always=True, level=Anim)` is a light that is born and dies, `place.add(..., born=1.2)` a sheet that appears.

## When to use it
- As a picture of what is told: layoffs as an earthquake, a scandal that explodes, money that burns, a studio whose sign falls to pieces. If nothing falls in the story, nothing explodes.
- **Not over real victims.** In news with dead or injured people do not draw the explosion or the fire: show the consequence, soberly.
- Before the blow, stillness: half a second in which nothing moves is worth more than a larger ball. Afterwards, let the dust settle: the smoke stays for 2.5 s, and it is the time of the voice.
- The character reacts: `.feel("panicked", at=1.05)`, a tenth after the blow. Somebody who smiles before a fire is a joke, or a mistake.

## Traps
- More than three explosions in one second are refused: the blinks can hurt people with epilepsy.
- Do not add to the scene again what `breaks` or `burns` took. What moves by itself goes first in a `Group` that stands still.
- The blocks of a word end on the floor before the characters: with the subtitles there, use `broken` with `stay=False`, or `.breaks(el, at, stay=False)`.
- A place paints six lamps; an explosion and a fire use two each. At night, in a place with many, some of its own go out: look at the frame before the blow.
- Judge it at its moments: the blow (`at + 0.05`), the ball (`+ 0.2`), the smoke (`+ 0.8`) and the end. One frame says nothing.
- You cannot listen: do not say that it sounds good. An explosion is about -17 LUFS, fire -27.

Finished, one scene for each: `examples/destruction.py`.
