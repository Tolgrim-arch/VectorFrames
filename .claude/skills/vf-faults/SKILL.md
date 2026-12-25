---
name: vf-faults
description: Contains the digital failures (Fallos Digitales), ready to use over any lit 3D place, room or flat scene of a video - a glitch that tears the picture and leaves things without texture, in wires or floating (glitch, bug, error gráfico), a blue screen that takes the sky and every monitor (pantalla azul, pantallazo azul, crash), a blackout with sparks that bounce and light the street (apagón, corte de luz, chispas, cortocircuito), a world that comes apart in pixel cubes, is built of them or turns into another place (mundo en píxeles, desintegración) - each with its sound. Use whenever the user names one of them, or a story has a hack, a bug, a broken launch, servers that go down, a game that closes or a crash. Never draw them by hand.
---

# The failures

They exist: the light, the things, the sky, the characters and the sound fail together. You say which one and at what second.

| The user says | `kind` | What is seen | What is heard |
|---|---|---|---|
| **glitch**, fallo gráfico, bug | `"glitch"` | the picture tears; things lose their texture (magenta chequers), turn into wires, float, leave a trail. They stay so | a signal that breaks |
| **pantalla azul**, crash | `"bluescreen"` | two hiccups, everything freezes, the sky is the blue screen and each monitor and sign has the sad face; then it covers all | a sound that hangs, two low notes |
| **apagón**, chispas | `"blackout"` | lamps blink and go off from far to near, more stars come out, sparks jump, bounce and light walls | switches, machines that stop, short circuits |
| **mundo en píxeles** | `"pixels"` | a mosaic, then cubes with the colours of the scene that the wind takes; an empty level is left | hundreds of notes of an old console |

## Ready to copy
```python
from vectorframes import Composition, Scene
from vectorframes.faults import fault
from vectorframes.irasuto import Irasuto
from vectorframes.scenery import scenery

D = 4.5
ana = Irasuto("ana", hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk").feel("worried")
street = scenery("tokyo-street", "night").stand(ana, "street", tall=1.5)          # 1. the place as always: before the failure it is an ordinary one
crash = fault("bluescreen", at=1.4, text="El juego dejó de funcionar")             # 2. the failure, with its second: on the word, s.T("cayó")
composition = Composition(scenes=[Scene("s", D, background="#000000", elements=crash.over(street, D))])   # 3. over()
```
- **A lit place**: `f.over(place, dur, camera, things=[title], weather=storm)`. `things`: what fails with the place. What you add to the scene after it (a caption) does not fail.
- **Under a weather**: `storm = weather("storm", "night", strikes=(1.0,))`, the place with `storm.light`, and `fault("blackout", at=1.05).over(place, dur, weather=storm)`: the bolt takes the light away.
- **A flat scene**: `f.around(dur, background, hero, title, floor=1500)`: your things are the world.
- **Sound**, in sound_design.py: `f.sound(design, s.start, s.duration)`, with the same object or one made with the same numbers. `gain=` moves all of it.
- **See it** without a video: `python -m vectorframes place tokyo-street --fault blackout --moment noche --at 1.9` (it fails at 1.0). A project: `python -m vectorframes preview <slug> --real --at 1.1 1.6 2.4`.

## What you choose
- `fault("glitch", at=(0.9, 2.5), dur=0.55, stays=True, strength=0.8)`: each burst breaks more things; at least 1 s apart. `stays=False`: the world recovers.
- `fault("bluescreen", at=1.4, full=1.5, text=, code=, percent=12, label="completado")`: `full` is how long after the freeze it covers all; `None` leaves the blue world, for a voice that goes on. The words are yours and in the language of the video.
- `fault("blackout", at=1.0, back=3.7, sparks=, bursts=)`: `back` turns the light on again. `sparks=(x, y, z)` in metres of the place (px in a flat scene) if the lamp chosen by itself is not the one; `()` for none.
- `fault("pixels", at=0.8, dur=2.2, wind=(0.8, -0.6), cell=45, keep=True, into=[...], way="out")`: `keep=False` takes the characters too. `into=[scenery("server-room", "night").element("next", D)]`: what is behind, so it is a change of scene. `way="in"`: the world is built, whole at `at + dur`.
- All: `seed=` for other things broken, other sparks.

## The pieces alone
`vectorframes.faults`: `sad_face(id, size)`, `redrawn(id, children, at)` painted band by band, `corrupt(id, on)` blocks of wrong memory, `tear(force)` for a `Shader`.
`vectorframes.faults_power`: `sparks(id, at, x=, y=, floor=)` for a cable, a blow or a welder in any scene, `arc(id, at, a, b)` electricity between two points.
`vectorframes.faults_sound`: `burst`, `hang`, `verdict`, `clunk`, `falls`, `zap`, `crumble`, for `design.track(t, lambda: zap())`.

## When to use it
- It is the picture of a fact: the game that was launched broken loses its textures; a studio that closes goes dark lamp by lamp; a service that ends comes apart. One in a video, two at most.
- On the word, and with an ordinary second before: nobody sees that a world breaks if it was never whole.
- The character has to notice: change `feel` and `pose` at the same second. In the blue screen everybody freezes, that is the joke.

## Traps
- The blackout needs lamps: `night`, or a room. By day only the sparks are seen.
- Before the failure, no extra effect: the hiccups, blinks and clicks are already in it.
- Room for it: glitch 0.6 s, blue screen 3 s, blackout 2 s, pixels `dur` + 1.3 s after `at`.
- The empty level has no floor to throw a shadow on: do not keep the shot long, or give it `into`.
- A place with a failure is painted several times and costs 2 to 4 s per frame while it changes. Do not put two in one scene.
- Bursts and sparks have a least distance between them, because a screen that blinks can hurt people with epilepsy. Do not add flashes of your own on top.
- You cannot listen: do not say that it sounds good.

Finished, one scene for each: `examples/faults.py`.
