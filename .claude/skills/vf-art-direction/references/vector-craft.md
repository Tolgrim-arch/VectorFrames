# Drawing well with VectorFrames

**What exists.** `Rect, Ellipse, Path, Text, Group`; solid colours and `Gradient`; `blur`; `Group(clip=shape)`; strokes that draw themselves (`Path(draw=...)`); `opacity`. `pixel_art` and `Actor` in `vectorframes.shapes` / `vectorframes.actor`.
People with poses, morphing between two outlines, isometric solids and exploded views, dimension lines, phones, windows, terminals, pixel-art landscapes, split text, halftone and hatching: `vf-video-build/references/kit.md`.
```python
sky   = Rect("sky", x=540, y=960, w=3240, h=1920, fill=Gradient(("#0c1a2e", "#5a86a8"), angle=90))
glow  = Ellipse("glow", x=760, y=420, rx=420, fill=Gradient(((0, "#ffe9c4", 0.9), (1, "#ffe9c4", 0)), radial=True))
haze  = Rect("haze", x=540, y=1180, w=1400, h=160, fill="#cfe0ea", opacity=0.35, blur=60)
beam  = Path("beam", d="M900 200Q600 700 200 1300", fill=None, stroke="#ffe9c4", stroke_width=10, draw=keys((0, 0), (1.4, 1, "smooth")))
porthole = Group("porthole", x=540, y=900, clip=Ellipse("hole", rx=300), children=[...])
```
**Before you draw a person, a place, an object or a diagram, read `vf-illustration`**: outlines, light on shapes, characters with faces, perspective, trees, charts, particles, and real SVG logos (`load_svg`).

**Real pictures:** `Picture` shows a screenshot, a photograph or the output of a program from `assets/`, and `sprite` shows pixel art. Use them as evidence, for the thing itself, on a screen or on paper; never as wallpaper, and only with a right to use them.

**What does not exist:** animated clips, blend modes. Solve it with swaps on a cut, or moving the content inside a still clip. If the idea truly needs one of them, add it to the engine; do not fake it badly.

**Making flat shapes look designed**
- *Silhouette first.* Fill it black: still recognisable? Adjust the outline before adding any detail.
- *Curves with intention.* Mix straight and curved sides; avoid perfect circles and equal radii everywhere. Few points, long curves (`C`), and let opposite sides differ.
- *Big, medium, small.* Every object needs the three sizes of shape, in uneven proportion.
- *One light.* Choose its direction and give each volume a light side and a shadow side as shapes, not as gradients. Cast shadows anchor things to the ground.
- *Colour shift in shadow* (hue moves, not only darker).
- *Texture with purpose.* Repeated marks: hatching, grain of dots, paper fibres, scan lines, generated in a loop with a fixed `random.Random(seed)`, subtle, and only on the material that has it.
- *Edges.* One treatment per world: all sharp, all slightly rounded, or all lines. Mixing reads as clip art.
- *Detail where the eye goes*, almost none elsewhere.

**Depth recipe.** Far plane: low contrast, near the background colour, optional blur 8–20. Middle: the subject, full contrast. Near: a big dark cropped shape at one edge, blur 10–30.

**Build pieces, not frames.** `def disc(id, r): return Group(...)` in look.py, drawn around its own origin, with parameters for the states that the story needs (`disc(id, r, cracked=False)`). Styleframes, boards and final scenes call the same functions.

**Practicalities.** Draw backgrounds and floors about 3× wider than the frame, so that camera moves never show an edge. Ids are unique within a scene: derive them from the function's `id` argument. y grows downwards. Shapes are drawn around (0, 0), which is also their pivot. `python -m vectorframes look <slug>` after each
change: judge what you see, not what the code says.
