# API

**Elements** (`from vectorframes import ...`): all take `id, x, y, rotation, scale_x, scale_y, opacity` (number or `Anim`), `fill`, `stroke`, `stroke_width`, `blur`, `finish="gouache"|"cutout"|"chalk"|"handmade"` (handmade surface on that element only). They are drawn around (0, 0), which is their pivot. `.scale(v)` sets both axes.
- `Rect(id, w=, h=, r=, anchor="center"|"top_left"|"bottom")` · `Ellipse(id, rx=, ry=)`: their measures may be `Anim` too, e.g. a circle that wipes the page, `rx=keys((0, 0), (0.3, 1250, "out"))`
- `Path(id, d="M0 0L10 10", draw=1.0)`: `draw` (0–1, may be `Anim`) shows a fraction of the stroke. `to=` and `morph=` (0–1) turn it into another outline. `rule="evenodd"` leaves holes; `cap=`, `join=` for the ends and corners of strokes.
- `Text(id, text=, size=, weight=, family=, align="start"|"middle"|"end", letter_spacing=)`: one line, vertically centred on y.
- `Picture(id, src=HERE / "assets" / "app.png", w=900, crop=(x, y, w, h), pixelated=False)`: a real screenshot, photograph or result (PNG, JPEG, WebP), embedded. It has an extent, so it goes in a clip or a `screen=`. `sprite(id, file_or_rows, px=30, recolour={"#36d0c7": "#f0566a"})`: pixel art at its real size (30 x 20) as vector cells.
- `Group(id, children=[...], clip=None)`: children inherit its transform; `clip` is a still Rect, Ellipse or Path in the group's coordinates. `mask=el` shows them only where `el` is and `hole=el` removes them there; `el` may move or draw itself.
- `Gradient(("#a", "#b"), angle=90)` / `Gradient(((0, "#a", 1), (1, "#a", 0)), radial=True, center=(0.5, 0.5))` for `fill` or `stroke`. Stops: colour, or (position, colour, opacity).

**Animation**
- `keys((t, value), (t, value, ease), ...)`: the ease is the one used to arrive at that key. Before the first and after the last, the value holds.
- Eases: `linear hold in out in_out smooth snappy sine_in_out expo_in expo_out expo_in_out circ_out spring anticipate punch back_out elastic_out bounce_out`, a bezier `(x1, y1, x2, y2)`, or `spring(bounce)` / `steps(n)` from `vectorframes.easing`.
- `along(d, (t, 0), (t2, 1, ease))` → `x, y, rotation` on a path. `Layered(base, *anims)` adds several on one property. `loop(..., mode="cycle"|"pingpong")`, `wiggle(freq, amp, seed=)`, `pop_in(t)`, `stagger(n, t0, step)`.
- `vectorframes.shapes`: `visible(t0, t1)` (on/off opacity), `flash(id, w, h, at)`, `camera(id, w, h, children)`, `pixel_art(id, rows, palette, px)`, `iso_box(id, w, d, h, top=, left=, right=)`.

**Storyboard**
- `board = Storyboard.load(path, words)`; `@board.scene("name")`; `board.build(background=, captions=, caption_options=, text_style=)`.
- `s.T("phrase")`: local time when it starts being said, from the start of the scene. `s.duration`, `s.start`, `s.beat.get("picture")`.
- `s.perform(Actor(...))` applies the `Acting` cues, and `.element(s.duration)` returns the group.
- `Actor(id, x=, y=ground line, size=, color=, body=[elements drawn upwards from (0, 0)], face_y=)`.
- Camera and transitions scale and move everything that the function returns. On-screen `Text` and captions stay out of the camera.

**Styles** from look.py: `CAPTIONS`: `"dynamic"` (default: the words of the voice as the layout; `CAPTION_OPTIONS`: `accent color size family keywords big feel enter`, and `at={"scene": {"y": 640}, "scene that writes it by itself": None}`) or small captions, `"clean" | "kinetic" | "bold_pop" | "neon" | None` (`y size family weight color active plate uppercase karaoke`), `TEXT_STYLE` (`size weight family color x y align tilt plate radius width leading note note_size note_weight delay until enter="fade"|"cut"|"pop"`).
- On-screen text longer than `width` (860) is set in several lines; `y` is the centre of the first. For one scene: `s.text_style.update(y=520, note="Andrew Wilson", until=s.T("compartidos") + 0.6)`; `note` is where a smaller second level begins (a signature, a source); `x` and `y` may be an `Anim` when the text is on something that moves.

**Frequent mistakes**
- Two elements with the same id in a scene: derive ids from an argument.
- Animating opacity from 0 with one key: `keys((t, 0), (t + 0.3, 1))` already keeps 0 before t.
- `s.T` of a word not said in the scene: the error lists it. Use the script's spelling.
- Text wider than the frame: `from vectorframes.captions import measure; measure(text, size, weight, family)`.
- Changing look.py and not seeing it: run `boards` or `look` again; `status` knows when the images are old.
