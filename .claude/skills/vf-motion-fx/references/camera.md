# Cámara 3D

A camera that travels between flat things standing in space. The plane `z = 0` is the screen: what is there is where you put it, in the coordinates of the frame. `z` grows away from the viewer. Everything stays vector and sharp.

```python
from vectorframes import Camera3D, Scene, Text, keys

cam = Camera3D("cam", lens=950, fog=("#141033", 1100, 5200))                 # lens 700 exaggerates, 1300 natural, 3000 flat
cam.floor("grid", 1500, "#c65bff", field="#1d1547")                          # the fastest way to feel that it moves
cam.layer("sky", *sky, z=2600)                                               # children in the coordinates of the frame
cam.layer("title", Text("t", text="GODOT", size=260), x=540, y=700, z=300)    # children around (0, 0)
repo = cam.card("repo", front=[...], back=[...], w=620, h=820, x=540, y=900, z=900, ry=keys((2, 0), (2.6, 180, "smooth")))
cam.box("dice", 280, 280, 280, "#f2c14e", {"front": [...], "right": [...]}, x=900, y=1300, z=700, ry=keys((0, 0), (4, 540, "linear")))
cam.letters("deep", "3D", 620, 150, "#ffffff", "#ff4f8b", x=540, y=820, z=2300)
cam.to(0, 1.5, z=1250, ry=-16, rx=-6).whip(1.5, 0.5, ry=34).shake(2.0, 0.7).to(2.6, 1.2, look=repo)
scene = Scene("fly", 4.5, background="#141033", elements=[cam.element(4.5)])
```
Arguments of each piece: `python -m vectorframes moves camera`. In a square or horizontal frame: `Camera3D(width=, height=)`.

## Recipes
- **Parallax** (the discreet 3D, for any scene): sky at `z=2500`, hills at 1200, the subject at 0, leaves out of focus at -350; `cam.to(0, D, x=120, z=160, ease="linear")`. Without rotation it costs nothing. What is far must be drawn larger: at `z` its size is divided by `1 + z / lens`.
- **Dive** through things: towers or cards every 400 px of `z`, `to(0, 2, z=3000, ease="in_out")`; what the camera passes disappears by itself.
- **Carousel**: `cam.ring("cards", [[...], [...]], 860, z=860, turn=keys((0, 0), (0.5, 60, (0.7, 0, 0.1, 1)), ...))`; each step is `360 / n` degrees and the card in front rests at least 0.8 s.
- **Two faces**: a card whose `ry` goes from 0 to 180: before / after, question / answer.
- **Vertigo**: `cam.to(1, 1.2, lens=420)` with a subject at `z = 0`: it keeps its size and the background runs away. For "something is wrong".
- **Focus that travels**: `cam.sharp(0, title)` and later `cam.sharp(1.5, repo)`: what is not at that distance is blurred.
- **Music video**: `cam.beat(beats, 0.05)`, a `whip` every four beats.
- **Hand held**: `cam.handheld(0.6)` for a documentary tone.

## Rules
- The camera turns around what it looks at. Up to 35 degrees of `ry` text is read; more only while it travels.
- Two movements of the same axis cannot overlap (it says so); different axes can.
- A movement, a rest: `to` 1.2 s, still 0.8 s. Whips go to a thing that is read at once.
- `letters` are for up to 60 degrees to each side; `box` for all the way round.
- `shutter=0.5` adds motion blur by speed; the render is slower. Use it in one scene.
- Things that cross each other (a card through a floor) are not cut: one is in front of the other by its centre.
- For a room or a street in one-point perspective with people inside: `Space` (`vf-illustration/references/toolkit.md`). For solids seen from above that come apart: `Iso`.
