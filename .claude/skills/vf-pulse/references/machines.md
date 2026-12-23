# Machines and X-rays, ready to use

Do not draw a gear, an engine, a chain or a motor: they are in `vectorframes.pulse.machines`, with their real movement. Do not draw the inside of a thing twice: `cut`, `Layers` and X-rays open what is already drawn.
All of it at work, to copy from: `examples/machines.py`.

## Machines
`mesh(turns)` is the machine after so many turns of the piece that drives it. Take them from one `Spin`, and what is seen is what is heard:
```python
from vectorframes.pulse.machines import Chain, ElectricMotor, Engine, GearTrain, Planetary, Rack, Ram, bearing, bolt, piston, rod, wheel
engine = Engine(4)
crank = Spin(ck, 60, [(0, 1)])                                       # on screen, a turn per second: at 120 bpm, 2 beats
v.on("fire", engine.fires(crank, 16, 24), "bang", seconds=True)      # its explosions between beats 16 and 24
c.solids(engine.mesh(crank.turns(t), "x>0"), Camera((0, 5, 0), 1.0, 0.16, 13))     # in line: look from the side and cut "x>0"
```
| Name | What it is | What sounds |
|---|---|---|
| `GearTrain([12, 24, (36, 12), 24], angles=[62, 128, 40], mark=True)` | gears that push one another; a pair is two gears on one shaft (a gearbox). `ratios`, `centres`, `contact(i)`, `turns(i, t)` | `spin.hits(train.teeth_per_turn)` |
| `Planetary(sun, planet, planets)` | sun, planets and ring: drills, automatic cars. `ratio`, `arm(turns)`, `planet_at` | `teeth_per_turn` |
| `Rack(teeth, bar)` | a gear and a bar that slides: steering, gates. `travel(turns)` | `teeth_per_turn` |
| `Chain([(x, y, teeth), ...], kind="roller")` | chain and sprockets, also `"saw"` and `"belt"`; (x, y, teeth, -1) is a tensioner outside. `at(s, turns)` to hang something on link s | `teeth_per_turn` |
| `Engine(n, layout="inline", strokes=4)` | n = 1 to 6 in line, `"v"` 2, 6, 8, `"boxer"` 2, 4, 6; `strokes=2` for saws and scooters. Valves, cams, sparks, and gas coloured by its moment. `stroke_of(i, turns)` with `STROKES["es"]`, `spark(i)`, `height(i, turns)` | `fires(spin, beat, beat)` |
| `Ram(bore, stroke)` | hydraulic piston: `mesh(0..1, "z>0")` shows its oil. `tip(out)` is the eye that pushes | when it arrives |
| `ElectricMotor(coils)` | 3, 6, 9 or 12 coils that light in turns and pull the magnets | `spin.hits(motor.steps)` |
| `wheel`, `piston`, `rod`, `bearing`, `bolt`, `battery` | loose parts; a battery in half shows its rolled sheets | |

- `parts(turns)` (engine, motor, planetary) gives a dict from outside to inside, to colour, hide, cut or open one of them.
- Paints: `block=`, `paints=`, `case=`... accept those of look.py.
- **The loop**: the turns of the whole video must be a multiple of `period` (4-stroke engine: 2; a train of gears: see `train.period`). Choose teeth that divide one another and it stays small.
- At real speed nothing is seen: slow it down with the steps of the `Spin`, and use `v.motor(spin, per_turn)` for its voice.
- Only a belt, a conveyor or a track without teeth: `Belt` and `copies` (api.md) are enough.

## Cuts
`mesh.cut("z>0")` takes away what is in front and shows solid material with the lines of a technical drawing. `cut("x>0", "z>0")` takes only the corner where both are true. Any closed piece can be cut, also pieces that cross.
- It moves: `case.cut(f"z>{track(b, [(8, 5.0), (10, 0.0)])}")`. Slices of a scanner are the same with a step per beat.
- Cut first and then turn or move: the cut goes with the piece. Cut only the shells, and leave whole what is inside: `join([case.cut("z>0"), rotor])`.
- `paint=` gives one colour to every cut face; `hatch=False` removes the lines. `c.lit_section(colour, amount)` lights its edge after `solids`.

## Layers, one per beat
```python
from vectorframes.pulse.xray import Layer, Layers
p = motor.parts(0)
body = Layers(v, [Layer("TAPA", p["cover"], "lift", by=(-3, -7, 4), at=(3, -1, 2), to=(236, 482)), Layer("CARCASA", p["case"], cut="x>1"),
                  Layer("BOBINAS", lambda t: join([p["stator"], motor.windings(spin.turns(t))]), "stay"), Layer("IMANES", lambda t: motor.rotor(spin.turns(t)), "stay")],
              beats=[8, 10, 12, 14], close=28, camera=camera)
c.solids(body.mesh(t), camera(t)); body.light(c, t)                    # in the drawing
```
- Ways: `cut` (a cut enters), `lift` (straight out along z and then aside), `clear` (turns into the shell of an X-ray), `stay` (only its name and its sound: the heart). Each one ARRIVES on its beat and has its own sound (`sound=` changes it).
- `at` and `to` give it a label. `close=` puts it together again, for the loop; `until=` is where the scene ends if there is another after it.
- One layer every 2 beats at least: one per beat is a hit, but nobody reads its name. Leave the most surprising one for the end.

## X-rays
The shell becomes a dark glass with a bright edge; what is inside stays solid, in its colours, and `cut` opens it in half too. Give the outside and the inside apart, and these draw all of the thing (instead of `solids`):
```python
from vectorframes.pulse.xray import lens, see, sweep
see(c, shell, inside, cam, amount=track(b, [(8, 0), (9, 1)]), cut=f"z>{track(b, [(11, 4.0), (12, 0.0)])}", whole=shaft)
sweep(c, shell, inside, cam, track(b, [(8, 0), (9, 0.3), (10, 0.6), (11, 1)], over=0.6), top=0, bottom=640)     # a scanner that goes down by hits
lens(c, shell, inside, cam, x, y, 60, cut="z>0")                                                                # a round window; move x and y with `track`
```
- First the shell turns to glass, some beats later the parts are cut (`"snip"`), and then the camera goes near: three discoveries, not one. At work: `part_drill` of the example.
- The inside must be worth it: parts with something in them (`ElectricMotor`, `Planetary`, `bearing`, `battery`), in different colours. A plain box in half is a plain rectangle.
- `whole=` is what the cut respects: shafts, bolts and wires.
- The background goes dark (`SKY`, "deep"): the glass is almost invisible, and over a light sky it does not read.
- In your own `solids`: `veil(mesh)`, or `Paint(..., veil=1)`. In `Layers`, the way `clear` does it. `Paint(ghost=)` is another thing: real glass or a plastic case, lighter.
- A film of a hospital, in which brightness is thickness: `c.radiograph(mesh, cam)`, with `Paint(..., dense=)` 0.1 for flesh and 1 for bone.

## A machine that is missing
Add it to `vectorframes/pulse/machines.py` with `mesh(turns)`, `period` and what sounds, and a test in `tests/test_machines.py` that measures its movement. The next video will need it.
