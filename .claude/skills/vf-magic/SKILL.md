---
name: vf-magic
description: Contains energy and magic (Energía y Magia), ready to use over any lit 3D place or flat scene of a video - portals that open, bring somebody out, drink a word or lead to the next scene (portal mágico), auras of power, calm or darkness around a character (aura de poder, aura oscura), glowing particles (partículas brillantes, luciérnagas, destellos), things made of light or turned into it, a flying spell, speed lines of a manga (líneas de velocidad, hipervelocidad) - and transitions between two places (portal, whip, wave of light), each lighting the place and with its sound. Use whenever the user names one of them, somebody arrives, leaves, gets stronger or travels, something new is revealed or something is lost, or the change of scene has to be an event. Never draw portals, auras, sparkles or speed lines by hand.
---

# Energy and magic

It exists: the drawing, its movement, the light that it throws on the floor and on people, its depth in the place and its sound. You say what happens and when.

| The user says | Call | What is seen |
|---|---|---|
| **portal** | `m.portal((x, z), at=)` | a spark, a slit, a door of 2.4 m with a whirl or another world inside |
| **aura de poder** | `m.aura("power", on=ana)` | flames that run up the body, a ring on the floor, stones that rise, small bolts |
| **aura de calma**, halo | `m.aura("calm", on=ana)` | a still light with rays and points that go up |
| **aura oscura** | `m.aura("dark", on=ana)` | slow black flames with a violet edge |
| **partículas brillantes**, luciérnagas | `m.motes("float")`; `"rise"`, `"fall"`, `"swirl"` | lights at three distances; `swirl` turns around a character |
| **líneas de velocidad** | `m.lines("focus")`; `"warp"`, `"run"`, `"fall"` | shock towards something; we travel; somebody runs; somebody falls |

## Ready to copy
```python
from vectorframes import Composition, Scene, Text
from vectorframes.irasuto import Irasuto
from vectorframes.magic import magic
from vectorframes.scenery import scenery

D = 4.6
ana = Irasuto("ana", hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk").feel("excited").pose("cheer")
m = magic("violet")                                                             # 1. one energy, one colour
m.portal((0.75, 6.6), at=0.5, until=3.5).bring(ana, (-0.45, 4.4), at=1.5)       # 2. what happens: metres (x, z), seconds of the scene
m.motes("float")
composition = Composition(scenes=[Scene("s", D, background="#000000", elements=[*m.over(scenery("forest", "night"), D), Text("t", text="Llegó", x=540, y=300, size=120, fill="#ffffff")])])   # 3. over()
```
- **A lit place**: `*m.over(place, dur, camera)` gives all the elements, the place too. Characters: `place.stand(ana, x, z, tall)` before, then `on=ana`. Things of the place pass in front of the magic if they are nearer.
- **A flat scene**: `*m.around(dur, background, house, hero)`, with positions in px: `m.portal((x, y))` is its foot, `m.aura("power", on=hero)`, or `on=(x, y), h=600`. Put the landscape in one `Group`, first: the door stands in front of it and behind the rest.
- **Sound**, in sound_design.py: `m.sound(design, s.start, s.duration)`: doors, landings, auras, lines. `gain=` moves all of it.
- **With weather**: `m.over(place, dur, camera, weather=storm)`, the place built with `storm.light`.
- **See it** as in the video: `python -m vectorframes preview file.py --real --at 1.1 2.0`.

## What you choose
- `magic(color)`: `violet` (arcane), `blue`, `green`, `gold`, `red`, `pink`, `dark`, their names in Spanish, or one `"#38c0ff"` of a brand. Auras have their own colour unless `color=` says another.
- `at`, `until`: **on the word** (`s.T("apareció")`). `at=None`: it was already there. A door needs 0.6 s to open; nobody crosses it in its first 0.3 s.
- **What a portal does.** `.bring(who, to, at)` somebody jumps out and lands 0.75 s later; do not `stand` it. `.send(who, of, at)` jumps in. `.take(word, at)` drinks a word, logo or card; `.give(card, at)` brings one. What it takes or gives is not added to the scene again. Each returns the magic, to go on.
- **What is inside**: `inside=elements` (a loop, a photograph, a drawing) or `inside=scenery(...)`; nothing: a whirl. `size=1.3` for a car.
- `m.aura(..., w=900)` for what is wider than a person; `strength=` 0.6 to 1.5.
- `m.lines(..., on=ana)`: they point to somebody and leave them free. With a door that leads `to` the next scene they go around the door by themselves. Half a second to 1.2 s is enough.

## From one place to the next
```python
nxt = [scenery("desert", "afternoon").element("dunes", 3.0), title]             # the elements of the NEXT scene, kept in a variable
m.portal((0.55, 6.2), at=0.7, to=nxt)                                           # the door shows it, comes to us, and is the whole picture at the end
Scene("one", 5, elements=m.over(place, 5)), Scene("two", 3.0, elements=nxt)     # and the next scene begins there: no cut is seen

passage("speed", now, nxt, D, color="violet")                                   # a whip among speed lines (0.55 s): energy, a joke, "meanwhile"
passage("sparkle", now, nxt, D, color="gold")                                   # a wave of light (1.1 s): a memory, a good change, a season
```
`from vectorframes.magic import passage`. `now` and `nxt` are lists of elements, `D` how long the present scene lasts. Sound: `design.track(end - 0.55, lambda: whip(0.55))`, `chimes(1.1)`, in `vectorframes.magic_sound`.
One portal of this kind in a video, two passages at most: the rest are cuts.

## The pieces alone
In `vectorframes.energy`, elements for any scene: `conjure(logo, at=1.7)` something is made of light and is whole at that second; `banish(logo, at=2)` it becomes light and the air takes it (a game that closes, an offer that ends); `comet(id, "M...", at, dur)` a spell that flies along a path;
`burst(id, at, x=, y=)` one flash of stars; `portal`, `aura` (returns what goes behind and what goes in front), `motes`, `speed_lines(id, kind, x=, y=, clear=)`.

## When to use it
- It has to be what the story says: a portal is "and then it arrived in Europe"; an aura of power is a repository that passes 100 thousand stars; a dark one, the company of the controversy; `banish`, a cancelled game; `warp`, "eleven times faster".
- One idea in each scene. Portal + aura + lines + glitter together say nothing.
- Points of light are the only ones that can stay under a whole paragraph: `n=40`, and they give air to a quiet place.

## Traps
- White or gold lines over a pale sky disappear: they already have a dark edge; keep it (`dark=""` removes it). Letters go on a plate.
- Do not write the same id in `now` and `nxt`: one page has both. The copies inside a door or a passage are renamed by themselves.
- The door is behind who comes out of it: its z is greater. If it is refused, put it farther.
- A place that is seen twice at once (door, passage) costs twice the render during that second only.
- Lines flow and lights breathe; nothing blinks. Do not add flashes: a screen that blinks can hurt people with epilepsy.
- Judge the second of the crossing in consecutive frames: `preview file.py --real --from 4.2 --to 5 --count 8`.
- You cannot listen: do not say that it sounds good; levels are measured.

Finished, with everything: `examples/magic.py`.
