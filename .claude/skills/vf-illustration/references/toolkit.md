# Drawing functions

All return elements (`id` first; most accept `x, y, rotation, scale_x, scale_y, opacity`) or path data (`d`). `sun`: where the light comes from, -125 above left, -55 above right.

## `vectorframes.drawing`
```python
body = curve([(0, -90), (60, -40), (48, 70, "corner"), (-48, 70, "corner"), (-60, -40)])    # smooth through every point; "corner" makes an edge
g = solid("jar", body, "#c4553d", sun=-125, shade=0.25, lit=0.1, rim=5, inside=[Rect("band", y=20, w=200, h=18, fill="#f5efe2")])
```
- Outlines: `curve(points, closed=True)` · `soft(points, r)` polygon with rounded corners (a point may bring its own radius) · `symmetric(right_half)` vases, heads, bottles · `tube(points, widths, ends="round"|"point"|"flat")` limbs, tails, branches, strokes of variable width · `blob(rx, ry, seed=, wobble=)` · `leaf(length, width, bend)` also flames, feathers, petals.
- `place(d, x, y, rotation, sx, sy)`, `mirror(d)`, `bounds(d)`. Several `d` can be added into one `Path`. A hole: `Path(d=outer + inner, rule="evenodd")`.
- Light: `solid` (planes that follow the outline; `inside` = pattern that cannot leave it) · `contact(id, w)` under what touches the floor · `cast(id, d, ground, sun, length)` · `glow(id, r, color, strength=)` · `gleam(id, d)` hard bands of glass or metal.

## `vectorframes.colour`
`shadow(c, 0.5)`, `light(c, 0.5)` move the hue as well · `mix(a, b, k)` · `haze(c, air, 0..1)` distance · `ramp(c, n)` · `palette(base, "near"|"opposite"|"split"|"triad", dark=False)` → field, field2, ink, main, second, accent, grey. `colours((0, "#a"), (2, "#b", "smooth"))` as `fill` or `stroke` changes over time.

## `vectorframes.character`: people from the front, with a face
```python
ana = Character("ana", x=540, y=1500, size=1.5, hair="bob", hair_color="#3a2230", top="coat", top_color="#e0a030", extras=("scarf",), turn=0.4)
ana.feel("neutral").feel("worried", at=1.2).gaze(0.8, 0.2, at=1.0).pose("explain", at=1.4).talk(1.5, 3.0)
ana.element(seconds)
```
- (x, y) is the floor between the feet; 660 px tall at size 1. `finish=` gives the whole figure a handmade surface. Blinks and breath are included. `held=` an element in the right hand (with `offer`, `phone`).
- hair: short bob long bun curly spiky side tail none. top: tee sweater hoodie coat suit shirt dress. extras: glasses beard moustache cap headphones freckles earrings scarf mole. Also `skin bottom_color accent build legs head_size sun seed`, and `body` and `face`, below.
- feel: neutral happy joyful laugh sad crying worried scared angry furious (red as a tomato, steam) annoyed disgusted surprised curious confused thinking sceptic serious determined proud arrogant flirty embarrassed blushing flustered (red as a tomato) tired asleep dizzy knocked_out blerp (tongue out).
  Keywords adjust it: `feel("sad", mouth="wavy", look=(0, 1))`. Also `eyes=` open happy asleep tight cross spiral, or a pair `("open", "tight")`; `flush=0..1` and `tint=` colour the skin; `fx=` tears sweat zzz question steam stars.
- pose: rest wave point point_up explain present think hips shrug cheer stop phone offer thumb despair, or your own `((upper, fore, "hand"), (upper, fore, "hand"))` in degrees: 0 down, 90 outwards, 180 up, negative across the body.
- `hand(id, "relaxed"|"open"|"fist"|"point"|"thumb"|"hold", color, size)` alone, for close-ups. Always one flat silhouette without drawn fingers. Whole bodies in profile, sitting, walking or running: `vectorframes.people`. Things with a face: `ShapeGuy`, skill `vf-shapeguys` (`Actor` is the older, simpler one).

## `vectorframes.bighand`: a giant hand that handles what is on screen
`BigHand("h", arm="top right").grab(card, at=1).move(540, 700).release(fall="back").leave()`: skill `vf-giant-props`. Pencil, eraser, magnet and magnifying glass for that hand, or alone (`BigPencil`, `BigEraser`, `BigMagnet`, `BigLens`): the same skill.

## `vectorframes.places`: lit 3D places
`scenery("noodle-stall", "night").stand(ana, "guest", tall=1.5).element("stall", D)`: ready places in five moments of the day, and your own in metres with `Place`. Skill `vf-places`; do not paint light and shadow on a setting by hand.

## `vectorframes.world`: maps and a globe
`Globe("g").route(["Santiago", "Tokio"], at=1)`, `WorldMap("m").country("Chile", label=True).fly("Chile")`: real outlines, places by name. Skill `vf-maps`; never draw a country by hand.

## `vectorframes.painted`: the second style of people, painted by hand
`leo = Painted("leo", hair="bowl", top="coat", top_color="#a8553f", bottom="wide", shoes="boots", extras=("scarf",), stance="wide")`, then `feel`, `gaze`, `pose`, `talk`, `element` as in `Character`. Big head and eyes, thin limbs, muted colours, planes of shade, ragged brush edges; 700 px tall at size 1.
- hair (the cut and what is behind): short bob long bun ponytail low_ponytail pigtails pigtails_ball pigtails_pointed pigtails_long braid braid_shoulder braids spiky bowl curly blunt shag parted quiff crew none; `tips=` colours the ends, `accent` the ties.
- They move over the floor, and their feet do not slide (x, `at` and `until` in seconds; the arms swing while the pose is "rest"):
  - `.walk(800, at=0.4)` to x=800, `run=True` to run; `.walk(until=s.duration, speed=300)` on the spot, for a background that goes back 300 px/s;
  - `.sit(at=2, height=260, side=1)` on a seat 260 px above the floor, knees to the right (`at=0`: already seated), `.stand(at=4)`. With skirts, dresses or coats, seat them behind a table;
  - `.jump(at=1, height=130, times=2)` and `.dance(at=0, until=4, beat=0.5)`. One after another, not at once. Complete examples: `examples/gifs/`.
- fringe (the front, combines with any hair but none; without it, the cut keeps its own): messy pointed middle curtain straight hime uneven swept wisps cover_left cover_right cover back. Left and right of the screen. The `cover` ones hide eyes, so the mouth and the pose have to carry the feeling.
- top: shirt tee sweater hoodie jacket coat dress. bottom: trousers wide shorts skirt. shoes: flats boots sneakers. stance: easy still wide. extras: glasses beret beanie headphones scarf belt backpack beard freckles mole earrings bow headband. `held=`; `finish=` another one, or `None` for clean edges.
- `soften(color)` brings a colour of the setting to the same paint.

## `vectorframes.irasuto`: the third style, friendly stock drawings
`ana = Irasuto("ana", hair="bob", top="sweater", bottom="skirt")` or `Irasuto("michi", kind="cat")`, then `feel`, `pose`, `walk`, `sit`... as in `Painted`. Dogs, cats, rabbits, foxes, cows, pigs and horses, with their gaits: `Pet("toby", "shiba").walk(800).sit(at=4)`, in `vectorframes.irasuto_pets`. Birds that fly, glide, land, peck and swim: `Bird("paz", "white_pigeon", size=3).fly(900, 600, at=1, until=3)`, in `vectorframes.irasuto_birds`. Things, places, titles and bubbles are in `vectorframes.irasuto_props`. All the options: `python -m vectorframes styles vector-irasutoya`.

## `vectorframes.faces`: who each person is, in `Character` and `Painted`
`Painted("rosa", body="woman_big", face=Face(eyes="almond", iris="#6b3f2a", lashes="upper", lid="#a0584a", brows="arched", nose="button", mouth="full", lips="#a83c3c", skull="wide"))`
- body: `man_` or `woman_` + slim, average, strong (man) or curvy (woman), big; `"man"` or `"woman"` picks one; or your own `Body(shoulder, chest, waist, hip, arm=, leg=, neck=, bust=, curve=, ...)`; `curve` 0 straight, 1 hourglass with round legs (adults only).
- eyes: round small oval joined (two globes that touch) almond sharp cat droopy half angular ringed (contour all around) dot. `eye_size` 0.8 to 1.2, `spacing` px.
- iris_style: ring soft split bar slit flat, soft_white and split_white (white pupil, adorable), pupil (no iris), blank. Colours: `iris iris_ring pupil white`.
- lashes: none flick upper lower both wing long; `lash_color`; `liner` 0 to 2 = thickness of the contour; `lid` = colour of the eyelid (without it, the skin darker and warmer), `"none"`: nothing above the open eye.
- brows: soft thin arched round straight thick wedge bushy short, `brow_color`. nose: triangle pointed line upturned button wide aquiline plane nostrils none.
- mouth: line brush small broad, and with painted lips, only for women: lips full pout (a man gets the line that matches); `lips` = colour. skull: oval round square long heart wide. `blush` 0 to 1, `blush_style`: none soft circles dots lines band, `blush_color`.
- What you leave out (also skin and hair) is chosen from the id: same id, same person in all scenes. Say at least `body`. `draw`, `look`, `boards` and `critique` warn when two people look alike, or when one changes between scenes.

## `finish=`: handmade surface on a chosen element
Any element or group accepts it; put other pieces in a `Group`: `Rect(..., finish="cutout")`, `Group("g", children=[tree("oak")], finish="gouache")`. It sticks to the object and moves with it.
- `gouache` ragged dry brush and patches of paint · `cutout` paper cut with scissors · `chalk` grainy and dusty · `crayon` small wax crayon for a whole place, the characters apart · `soft_chalk` the same as chalk, fine and subtle, for characters · `handmade` it trembles, redrawn 3 times per second.
- `from vectorframes.finish import Finish`: `Finish("gouache", edge=5, scale=20, bristle=2, grain=0.3, speck=2, wash=0.5, boil=3, seed=2)`; `speck` = px between grains. `edge` = px that the outline wanders; lower it when small features break.
- Sizes are in the element's units: a figure at size 2 has a finish twice as coarse (in vector-irasutoya, the same at any size).

## `vectorframes.space`: perspective in metres
`sp = Space(horizon=900, eye=1.6, turn=0, lens=1, light="left")`; `x, y, m = sp.at(x, z)` gives a point of the floor and px per metre: a person is `Character(x=x, y=y, size=m * 1.68 / 660)`.
`sp.room(id, w, h, d, wall, floor)` · `sp.opening(id, plane, u, v, w, h, inside, frame, bars=(2, 1))` windows, posters, with `plane=lambda u, v: (u, v, depth)` · `sp.box(id, x, z, w, h, d, color, y=0)` · `sp.building(id, x, z, w, h, d, color, floors=, cols=, roof="flat"|"gable", shop=, lit=0.3)` · `sp.floor(id, x0, x1, z0, z1, color)` · `sp.tiles(...)` · `sp.face(id, points3d, color)` · `sp.outline(points3d)`.
Draw from far to near, or `stack((distance, element), ...)`.

## `vectorframes.nature`
`tree(id, "round"|"tall"|"pine"|"palm"|"bare", height, color, seed=, sway=1)` · `bush(id, w, flowers=)` · `rock(id, w, moss=)` · `grass(id, w, h)` · `cloud(id, w, shade=)` · `ridge(id, color, kind="hills"|"mountains"|"trees", height=, seed=, y=)` · `water(id, w, h, color)`. They stand on (0, 0).

## `vectorframes.charts`
`at=` second in which it grows, `None` finished. `bars(id, {"name": value}, focus=)` · `line(id, [(x, y)], marks={x: "what happened"})` · `share(id, 0.37, label=)` · `gauge(id, 0.7)` · `pictogram(id, 3, 10, make)` · `graph(id, {"API": (x, y)}, [("App", "API", "label")])` with traffic · `git_tree(id, [("a", 0), ("b", 1, ["a"], "branch")])`. Lengths are always proportional to the data and start at zero.

## `vectorframes.chronology`
`Chronology("t", [Event("1972", "Odyssey", art=el), ...], form="road"|"tape"|"path"|"depth"|"lanes").play(at=[...]).whole(at=8)`: dates, histories, waits and periods. Skill `vf-timelines`.

## `vectorframes.particles`
`confetti sparks dust ring` need the second of their cause (`at`); `rays` behind something, `drift(id, w, h, fall=90)` snow, embers (negative), dust in the light.

## `vectorframes.svgfile`: real SVG files
`logo = load_svg("logo", "assets/logo.svg", w=400, x=540, y=800)` → `.parts`, `.part("name")`, `.named("name")`, `.recolour(all="#fff")`. Paths, groups, `use`, styles, gradients and clips are read; filters, masks and images are refused by name.
A real logo or interface is loaded, never drawn from memory: save the official file in the project's folder and note where it came from in research.md. `save_svg(composition, path)` writes one.
