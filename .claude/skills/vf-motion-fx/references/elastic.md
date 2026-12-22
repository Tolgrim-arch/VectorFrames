# Deformación Elástica: squash and stretch, flags, puppets and bones

`Deform("id", [children], *warps)` bends the outline of what it contains: shapes, letters, pictures and groups, with their animations inside. The warps are applied in order.
```python
from vectorframes import Deform, Puppet, Rig, keys
from vectorframes.deform import bend, jelly, squash, tilt, wave

slime = Deform("slime", drawing, squash(keys((0, 0), (0.5, 0.4, "in_out"), (0.65, -0.35, "out"), (1.0, 0)), "bottom"))
flag  = Deform("flag", stripes, wave(26, 420, 0.8, pin="left"))
sign  = Deform("sign", [panel], tilt(ry=keys((0, 70), (0.8, 0, "back_out"))))       # a flat thing that turns with perspective
```
`python -m vectorframes moves deform` gives them all: `bend wave squash lean taper twist bulge pull jelly shock melt tremble tilt cylinder ball`.
A place inside the drawing is a name ("bottom", "top left", "center") or a pair: fractions of its box (0 to 1), or px if they are larger.

## A jump, the exercise of every animator
Crouch (squash 0.35, 0.2 s) → stretch when it leaves (-0.35) → round at the top (0) → stretch when it falls (-0.25) → flat when it lands (0.4) → 2 or 3 smaller waves. The same keys, delayed 0.06 s and at a third, for what it lands on. `moves.hop` does it alone.

## Puppet: pins in a drawing
```python
cat = Puppet("cat", [drawing], pins={"feet_l": (-60, 0), "feet_r": (60, 0), "belly": (0, -160), "head": (0, -320)})
cat.pin("head", x=keys((0, 0), (0.5, 60, "in_out"), (1, 0, "in_out")), y=-310)
```
Pins hold what must not move as well as what does. For things without joints: a cat, a cloud, a logo that greets.

## Rig: bones
```python
arm = Rig("arm", [sleeve, hand], bones={"upper": ((0, 0), (0, 200)), "fore": ((0, 200), (0, 390), "upper")})
arm.reach(("upper", "fore"), x, y, bend=1)            # the hand goes to (x, y); the elbow solves itself. bend=-1: to the other side
arm.turn("upper", keys((0, 0), (0.5, -60, "smooth")))   # or each joint by hand
hand_x, hand_y = arm.at("fore", t)                     # to hang something from the hand
```
- Draw the limb **straight**, in one piece, along its bones. Each bone starts where its parent ends.
- Two arms next to a body: a `Rig` for each arm, or `skin={"arm_l": ["upper", "fore"]}` so that they do not pull the body.
- `stiff`: 2 rubber, 4 cloth, 8 cut paper.
- People: before making one, look at `Character` and `person`, which already have bones, faces and gait (`vf-illustration/references/toolkit.md`). `Rig` is for creatures, plants, cables, machines and logos.

## Life by layers
What is tied to something arrives later: `jelly(x=anim, lag=0.12)` with the same `Anim` that moves the group (antennae, a cape, a jelly); `lean(drag(anim, 0.0006))` when it brakes. Overlap: body, 0.06 s later the arms, 0.12 s later what hangs from them.

## Cost
Only what moves is stored, once per frame. A character: 100 to 400 KB for each second. A photograph is cut in tiles (`tiles=12`; more for strong bends). A whole landscape: no; deform one thing.
