---
name: vf-spectacle
description: Contains the great events (Efectos Espectaculares), ready to use over any lit 3D place, room or flat scene - a meteorite that falls behind the horizon, on a spot or on a word (meteorito, asteroide), a tsunami that grows and covers the picture or floods the place (tsunami, maremoto, ola gigante), a volcano that bursts (volcán, erupción, lava), an eclipse of the sun or a red moon (eclipse, luna roja) and zero gravity, in which furniture, cars and people float and fall (gravedad cero, ingravidez) - each with its change of light, shaken camera and sound. Use whenever the user names one of them, when the first seconds of a video need a hook that nobody scrolls past, or when a story needs its picture (a launch that hits a market, a wave of layoffs, a scandal that bursts, a service that goes dark, prices without weight). Never draw them by hand.
---

# The great events

Made for the first seconds. Each one is a whole scene: what is seen before, the blow at the second `at`, and what is left. The light of the place changes while you look, things tremble or fly, and it sounds.

| The user says | `kind` | What is seen | `at` is |
|---|---|---|---|
| **meteorito**, asteroide | `"meteor"` | a stone on fire crosses the sky with its smoke; flash, explosion, a wave that shakes everything, a burning sky | the blow |
| **tsunami**, ola gigante | `"tsunami"` | a wall of water grows behind the houses, runs through the place, covers the lens; under water | it reaches the place |
| **volcán**, erupción | `"volcano"` | a mountain with snow that smokes; it bursts: lava, stones on fire, a cloud with lightning that eats the sky, ash | it bursts |
| **eclipse**, luna roja | `"eclipse"` | the moon eats the sun, a diamond, the crown, stars and lamps; at `"night"`, a red moon | all is dark |
| **gravedad cero** | `"zero-gravity"` | chairs, screens, cars and people rise and turn with their shadows; with `until`, all falls | weight ends |

## Ready to copy
```python
from vectorframes import Composition, Scene, Text
from vectorframes.irasuto import Irasuto
from vectorframes.scenery import scenery
from vectorframes.spectacle import spectacle

D = 4.4
ana = Irasuto("ana", hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk").feel("surprised")
rock = spectacle("meteor", "morning", at=1.5)                                   # 1. the event, with the hour and the second of the blow
town = scenery("quiet-street", rock.light).stand(ana, "street", tall=1.5)       # 2. the place, built with THE LIGHT OF THE EVENT
composition = Composition(scenes=[Scene("s", D, background="#000000", elements=[*rock.over(town, D), Text("t", text="Se acabó", x=540, y=1140, size=120)])])   # 3. over()
```
- **A lit place**: `*e.over(place, dur, camera)`: all the elements, the place too. In a room, what happens in the sky is seen through its windows.
- **A flat scene**: `*e.around(dur, hills, house, hero, floor=1500)`. The event goes behind your things, its light over them. In zero gravity you say what floats: `*e.around(dur, ground, e.lift(hero), floor=1500)`.
- **Sound**, in sound_design.py: `e.sound(design, s.start, s.duration)`: what comes is heard before, and the blow falls on its frame. `gain=` moves all of it.
- **See it** without a video: `python -m vectorframes place quiet-street --event meteorito --moment tarde --at 1.8` (its default `at`: meteor 1.6, tsunami 2.4, volcano 1.6, eclipse 1.8, zero gravity 0.8).

## What you choose
- `spectacle(kind, when, at=, seed=, ...)`. `when`: dawn, morning, noon, afternoon, night, or in Spanish. `at`: **on the word** (`s.T("cayó")`). In a hook, 1.2 to 1.8: something must already be moving at 0.3 s, and it is.
- **meteor**: `where=None` behind the horizon; `where="street"` (a spot of the place) or `(x, z)` in metres, with its crater; `size=`, `side=-1` from the left, `shower=0` alone. `.smash(word)`: it falls on an element of yours and breaks it; do not add it to the scene again.
- **tsunami**: `swallow=True` covers the picture: `e.covered` is the second at which there is only water; cut there and the next scene comes out of it. `swallow=False`: it goes by and leaves `depth=0.6` metres of water with things afloat (in a room, always unless you ask). `breaks=False`: it only comes, a threat.
- **volcano**: `x=` where its crater is; `lava=False` only ash; `sleeps=True` smokes and trembles, and does not burst: good before the news, and the same place bursts in a later scene.
- **eclipse**: `last=2.0` the sun comes back (at least 1 s of dark: a blink can hurt people with epilepsy); `x=`, `y=`, `size=` of the sun.
- **zero-gravity**: `until=3.6` everything falls, with a thud each; `only=("chair",)` names of furniture; `people=False`. `e.lift(word)` makes an element of yours float too; `e.letters("Gratis", y=400)` a word whose letters float one by one.

## The pieces alone
- `spectacle.dissolve(a, b, k, dur)`: one place under two lights, the day that becomes night while you look; `spectacle.relit(place, light)` builds the second one.
- `place.let(piece, at, reach=)`: any thing of a lit place moves and turns, with its shadow; `place.pieces` is the list (name, sheets). `with place.thing("cart"):` makes one of what you build yourself.
- `spectacle.shaken(camera, force)`, `spectacle.rattle(place, force)`: an earthquake as strong as `force(t)`, 0 to 1.
- `meteor.fireball(id, r, angle)`, `volcano.ashfall(id)`, `tsunami.wall(id, w, y, tall)`, `spectacle_sound`: `boom(size=)`, `incoming(dur)`, `rumble(dur, force)`, `surge`, `under_water`, `toll`, `thud`, for `design.track(t, lambda: boom())`.

## When to use it
- **One in a video.** The first is a hook, the second is noise. Its best place is second 0; the other one is the turn of the story.
- It is the picture of the sentence, not a decoration: a studio that closes is an eclipse, not a volcano. Say to yourself "X is a ... because ..."; if the sentence needs two commas, use another thing.
- With real victims (a disaster, a war, layoffs with names), no spectacle: it makes a joke of them.
- After the blow, leave 1.5 to 2 s: the cloud that grows and the light that stays are the best part. Then cut.
- The voice says its word **on** `at` or just after it; not over the blow.

## Traps
- `scenery(name, "night")` and then `e.over(...)`: refused. Give it `e.light`.
- The sky needs room: choose a place with sky in the picture (`quiet-street`, `desert`, `coast`, `tokyo-street`). In a room without a window in front, only the light, the shake and the sound are left. Zero gravity is the opposite: it needs things, `gamer-room`, `classroom`, `tokyo-street`.
- The upper half belongs to the event: titles go near y 1100 (lower, the apps cover them) or on a plate. The flash of the meteor hides white letters for 0.3 s.
- The camera moves little: it already shakes. No strong zoom on the blow.
- Do not put a weather and an event in one scene; a storm before the wave is another scene of the same place.
- Judge three frames: before (`at - 0.3`), the blow (`at + 0.1`) and after (`at + 1.5`).
- You cannot listen: do not say that it sounds good. Levels are measured.

Finished, one scene for each: `examples/spectacle.py`.
