# vectorframes.pulse: what there is

```python
from vectorframes.project import project_look
from vectorframes.pulse import Camera, Clock, Pulse, Song, Spin, box, cylinder, gear, hud, join, slab, track
look = project_look(Path(__file__).parent); M = look.MATERIALS
ck = Clock(120, 16); song = Song(ck, "arcade", [(0, "kick hat bass"), (8, "all")]); v = Pulse(ck, song, theme=look.THEME, line=look.LINE)
...
pulse = v                                    # the name that the commands look for
```

## Events and signs (times in beats)
- `v.on(name, beats, sound="", step=, climb=, octave=2, gain=1, pan=0, length=, seconds=False)`. Without sound it is seen and not heard: only for what another sound covers.
- In the drawing, with `t` in seconds: `v.glow(name, t, fall=0.1)` 1 on the hit; `v.since`, `v.until`, `v.count`, `v.shake(name, t, pixels)`.
- `v.sign(a, b, ["¿QUÉ LO", "*MUEVE*?"], number=2, note="...", note_at=22)`: the plate; asterisks give the accent colour. Up to about 20 letters a line in `big`. A sign that starts at beat 0 is already open in the first frame, but then it appears from nothing when the video repeats: `v.sign(63, 64 + 7.75, ...)` opens before the end and stays through the loop.
- `v.name(a, b, "red")`: what is that? A dot, a line and the usual name of a piece of `Body` with what it does; it follows the piece and finds its place alone. Your own: `v.name(a, b, "germ:3", "SALMONELLA", note="...")`, or of a point: `v.name(a, b, (173, 400), "RODILLA", note="...", to=(250, 300))`.
- `v.tag(a, b, "MOTOR", at, to, note="lo mueve todo", side=)`: the same for a machine. `at` (the thing) and `to` (the label; in a video with scenes, its middle) are points or functions of `t`: `lambda t: cam(t).point(1, 2, 0)`.
- `v.shout(beat, "×2", (260, 300))`, `v.say(a, b, "¡Pero si lo pagué!", "leo")`: the id of who speaks in that scene (or of any element, or `"platelet:2"`). The balloon finds its place and its lines, off the faces, the headline and the cards; the tail follows the head and the mouth moves. Only over pixels without an id: a point `(x, y)`, with `to=` for the middle of the balloon. `v.balloons = "color"` is the look of all of them: nombre (the default, with their name: `v.called = {"boss": "La empresa"}`) ficha sobrio suave papel color comic manga juego (kit of `vf-video-build`).
- `bare=True` in `v.sign`: letters with a dark edge and no plate, for a picture that must be seen whole; a line all in asterisks is larger.
- Decorators: `@v.draw f(c, t)` the picture; `@v.over f(c, t)` counters on top; `@v.blur f(t) -> n` how many moments are mixed; `@v.sound f(track)`.
- Free area for text: x 8 to 352, y 52 to 500, and under y 330 only to x 306 (the buttons of the apps). `check` measures it.

## Time
`track(beat, [(0, a), (8, b)], over=1)`: numbers or tuples; it travels in the last `over` beats before each key and arrives on it. Others: `smooth(u)`, `out(u)`, `back(u)` (0 to 1), `step(turns, per_turn)` for what advances by clicks.

## Solids (x right, y up, z towards you; units are free)
Builders, centred, with their axis along z: `box(w, h, d, paint, round_=)`, `cylinder(r, depth, paint, bevel=, inner=, a0=, a1=)`, `ball`, `gear(teeth, r, depth, paint, hole=)`, `coil(r, length, turns, wire, paint)`,
`tube(points, r, paint)`, `lathe([(radius, z), ...], paint, a0=, a1=)` for bottles, wheels, or a cut that shows the inside, `slab(outline, depth, paint, round_=)` for any outline, `ring(outer, inner, depth, paint)`.
**What runs, curls or is cut**: `Belt(r1, r2, distance)` is the path of a chain, a conveyor or a track (`outline()` is the bar inside; wheel 1 at the origin, along the bottom towards wheel 2). `copies(mesh, belt.links(n, moved, every=2))` puts the links on it, fast;
`copies` takes any list of (x, y, angle, z). `ribbon(points, width, thick, paint)` is a shaving, a tape, a page; `ground(xs, ys, bottom, depth, paint)` a block with any profile on top. A saw, an engine and a clutch made with them: `projects/motosierra/video.py`.
Outlines: `circle`, `sector(r, inner, a0, a1)`, `rounded(w, h, r)`, `smooth_path(points)`, `gear_outline`.
- `mesh.turn("z", angle).move(x, y, z).scale(k)`, `join([...])`. `name=` gives a piece its own outline: use it for pieces that touch.
- `Paint(ramp, shine=0, ghost=0, glow=0, flat=0)`: 3 to 6 colours from shadow to light. `ghost=0.9` is clear: a case that shows its inside. `brushed(mesh)` puts the reflections of a polished disc.
- `Camera(target, yaw, pitch, zoom, roll, lens=900, centre=(180, 330))`: zoom is pixels per unit; pitch negative looks from below the front, as at a table seen from above; `cam.point(x, y, z)` says where a point falls on the canvas.
- `c.solids(mesh, cam)`. Build what does not change once, outside the function: only moving it is cheap.
- `mesh.cut("z>0")` opens any closed piece and shows it solid inside; `xray.see(c, shell, inside, cam)` turns the shell to glass. Gears that mesh, engines, motors: references/machines.md.

## Canvas (pixels of 360x640, y down)
**Size of the pixels: 4, chosen by the user for every pixelbeat video** (December 2026), with `mix=0.75` of dithering. It is the default: write `Pulse(...)` without `pixel` or `mix`, and change them only if the user asks
(3 finer, 5, 6 or 8 larger). You always draw
with the numbers of 360x640, and signs and letters stay at 3 so that they are read. A background drawn once starts from `v.blank()`, not from `Canvas()`. If you touch `c.px` or make a mask by hand, its size is `c.h` x `c.w` and one of its
pixels is `c.k` units: divide by `c.k`. A line thinner than `c.k` becomes one pixel; a frame of several lines is written in steps of `c.k` and starts at a multiple of it (`round(x / c.k) * c.k`), or one of its
lines is lost with some sizes. There is no 4.5: only sizes that divide 1080 and 1920 give equal pixels. When you change the size, look at the boards again.
`c.sky(ramp, centre=, radius=)`, `c.fill`, `c.rect`, `c.circle`, `c.disc`, `c.stroke(points, colour, width=, dash=, upto=)`, `c.glow(x, y, r, colour, amount)`, `c.flash(amount)`, `c.shift(dx, dy)`, `c.dim`.
- **Bodies and characters**: `c.shape(smooth_path(points), ramp, round_=14)` is a soft volume with light and dithering. Move its points with `v.glow` and it squashes on the beat. `hud.face(c, x, y, mood="wow", look=(1, 0), blink=)` makes somebody of anything.
- **Everything else of VectorFrames**: `c.vector([elements], t, colours=[...])` turns characters, charts, logos and pictures into dithered pixels. Give it `colours`, or they may change between frames.
- `hud`: `write`, `badge`, `counter`, `levels`, `gauge`, `chips` (steps of a process), `sparks`, `wave`, `balloon`, `plate`, `label`.

## Sharp scenes on the beat (another style, with pixels inside)
```python
@v.scene(0, 8, "#fdf0d8")                    # from beat 0 to 8, with its background; the scenes cover every beat, and there is no @v.draw
def opening(s):
    return [table, Group("dog", y=s.of(lambda b: 1400 - 80 * abs(math.sin(math.pi * b))), children=[dog]), s.pixels("tv", machine, w=540)]
```
Elements of VectorFrames at 1080x1920: characters, hands, shaders, deformations, finishes. `s.at(beat)` is the second of the scene (for `keys`, `at=`); `s.of(f)` an animation that is a function of the beat of the video; `Beat(f)` the same with the seconds
of the scene; `s.duration`, `s.start`. `s.pixels(id, draw, w=1080)` is a window: `draw(c, t)` is a drawing as always, with t in seconds of the video. `v.glow`, `v.count` and the rest also take seconds of the video: `t + s.start`.
Signs, names and balloons are sharp, over the scenes, in units of 360x640: divide the px of the scene by 3. `@v.overlay` goes above every scene. If a hand pushes something, take the contact from it: `hand.where(t)`. `dive(id, outside, inside, at, x=, y=)` goes into a point of a scene, where another picture opens, and `back=True` comes out. The inside of a body, cells and snakes: skill `vf-body`. Whole ones: `projects/siete-estilos/video.py`, and a commercial, `projects/fizzpop/video.py` (a camera that leaves a poster and closes the loop, a crowd that dances, 134 sounds).

## Speed
**A place of `scenery` or a page with texture that does not move goes in `still("bg", place.element("p", 4), zoom=1.6)`** (from `vectorframes.pulse`): painted once, not in each frame. Without it a film with two places was going to take an hour. `zoom`: how near the camera comes.
A frame with one machine takes 0.1 to 0.3 s; the render uses every core and writes `video_part.mp4` until it ends. 34 s took a few minutes on 4 cores. Sharp scenes full of finishes, neon or water take 1 to 5 s a frame: 38 s of them, under 7 minutes on 4 cores. Run `render` in the background with a limit of one hour; it says how much is left. Meanwhile nothing in the project may change: write its texts and notes before. Drawings that are held (`stepped`, `boil=8`) are drawn once. Try parts: `preview --beats`, or `v.render(out, start=, end=)` in Python.
**Gears, engines, motors, pistons, chains, cuts and X-rays already exist**: `references/machines.md`.
If a piece is missing, add it to `vectorframes/pulse/solid.py` and not to the video: the next one will need it.
