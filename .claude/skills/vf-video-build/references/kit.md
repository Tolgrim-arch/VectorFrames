# Kit: people, timelines, split text, solids, devices, pixel art, textures

**Before writing keyframes: `python -m vectorframes moves`** lists the ready movements, shaders, deformations, 3D camera, strokes and tricks (skill `vf-motion-fx`). Characters with a face, perspective, trees, charts, particles, light on shapes and real SVG logos are in `vf-illustration/references/toolkit.md`. Places with sun, shadow and night, for a character to stand in: skill `vf-places`. The giant hand that grabs people, words and cards: skill `vf-giant-props`, with the giant pencil, eraser, magnet and magnifying glass. Shapes and things that live with eyes and brows: skill `vf-shapeguys`. Dates, histories and periods, a line of time: skill `vf-timelines`. Maps, routes and the globe: skill `vf-maps`.

All of these return normal elements or `Anim`s: they can be moved, clipped, grouped and used in look.py. See them together: `python -m vectorframes preview examples/kit.py --count 16`.

## `vectorframes.people`
Jointed figures in profile, without features. Do not build a human figure from scratch. See all the poses and heads: `python -m vectorframes preview examples/people.py --at 0.5 --width 800`.
```python
who = person("ana", [(0, "sit"), (t - 0.3, "sit"), (t, pose("point", head=-10), "out")], x=540, y=1400, size=1.6, color=INK, head="hood", anchor="hip")
them = person("leo", walk(0, 0.9), x=keys((0, 150), (0.9, 150 + 2 * 165 * 1.6, "linear")), y=1400, size=1.6, color=INK, anchor="ground")
```
- About 400 px tall standing with `size=1`, facing right (`flip=True`: left). `anchor`: `"foot"` planted (default) · `"ground"` to walk · `"hip"` = the seat, for chairs and ledges. `far=` colour of the far limbs, `build=` width, `held=` an element in the hand.
- Poses: `stand walk_a walk_b run sit type slump sit_floor hug_knees ledge lean_back crouch reach point push cheer clap head_in_hands phone`. `pose("sit", arm=120)` changes angles: each says where the bone points, clockwise from up (90 forward, 180 down). Heads: `round profile hood bun long cap`.
- From above: `chair_above(id, color)` and `person_above(id, color, dark, x, y, seed=i)`. Light the floor under them in tiles: a ring around a head is read as an eye.
- Vary height, head, colour and tilt in a group; seven equal figures are a pattern, not people.

## `vectorframes.motion`
```python
tl = Timeline(ease=look.EASE)                        # local time of the scene
tl.to(card, 0.5, y=900)                              # property=value, from the value it has now; one Timeline per property
tl.to(shadow, 0.5, at="<0.08", opacity=0.4)          # at: seconds | "<0.1" previous start | ">-0.1" previous end | "+=0.3" / "-=0.2" end of all
tl.label("lee", s.T("léelo")).to(clause, 0.3, at="lee-=0.2", scale=1.1, ease=spring(0.2))
tl.set(stamp, at="lee", opacity=1).wait(0.8)         # set = from one frame to the next
```
- `spread(n, t0, total, origin="start"|"end"|"center"|"edges"|"random"|index, ease="linear", seed=1)` → n start times within `total`.
- `follow(anim, delay, gain=1, rest=None)`, `drag(anim, amount)` (value in proportion to the speed), `on_twos(anim, fps=12)`, `snapped(anim, step)`: an `Anim` made from another.
- `SplitText(id, text="a\nb", by="char"|"word"|"line", size=, weight=, family=, fill=, align="start", width=None, mask=False, x=, y=)`: `.parts` are the pieces, each with its pivot in its centre; y is the centre of the first line; `width` wraps.
- `rise(split, t0, total=0.35, dur=0.5, origin=, leave=None)` (needs `mask=True`) · `typed(split, t0, cps=18)` (needs `by="char"`).
- `counter(id, start, end, t0, dur, form=lambda v: f"{v:.1f} %", x=, y=, size=, family="JetBrains Mono", fill=)`.
- `fit_size(text, width, weight=, family=)` → largest size that fits · `wrap(text, width, size)` → lines.
- Extra eases (`vectorframes.easing`): `spring(bounce)`, `steps(n)`, and the names `sine_in_out expo_in expo_out expo_in_out circ_out spring`.

## Morphing
`Path("p", d=A, to=B, morph=keys((1, 0), (1.6, 1, "smooth")), fill=...)`. Closed outlines are aligned on their own; pieces without a partner grow from the centre. `morph` can go there and back. Not together with `draw`.

## Shapes that bend
`Path("p", d=Outline(lambda t: "M..."), fill=...)`: the outline is computed at every frame, for limbs, ropes and cloth. Always the same commands, only other numbers. `from vectorframes import Outline`. For one shape that becomes another, morph.

## `vectorframes.callouts`
```python
callout("rc", "GLÓBULO ROJO", at=lambda t: (300 + 40 * t, 900), to=(700, 1200), start=t0, end=t0 + 2, note="lleva el oxígeno")   # dot, line and card: it follows the thing
balloon("b", "¡Yo lo tapo!", at=(420, 800), start=t1, end=t1 + 1.5)              # the tail goes to `at`; to=(x, y) puts it beside the head. For a person: leo.say("...", at=1, to=ana), and the place comes alone
```
In any scene, in px. **In a video that explains, every new thing gets its name on the word that mentions it**, and what it does in four words. `card_size(text, note)` to place it.

### How a balloon looks
`style=` in `ana.say`, `balloon` and `v.say`; in a video on the beat, `v.balloons = "comic"` for all of them. **One style for a whole video**, unless the change means something. If the user names one ("globos de cómic"), that one.
- `papel`, the default, chosen by the user (2026-12-26; do not change its look without asking): cream with a brown pencil line, and the name of who speaks on a label of their colour. Any subject.
- `nombre`: white, sober, with the name on a plate; when paper does not go with the look of the video.
- `ficha` (a card with a bar of their colour, words to the left) and `sobrio` (dark blue): business, investment, law, data. Also with the name.
- `suave`: white, round, soft shadow; goes with everything.
- `color`: filled with a colour that each one wears, never the same for two of a scene; for conversations.
- `comic`: yellow, thick ink, capitals; news and humour. `manga`: white oval of pen; drama and disputes.
- `juego`: the dialogue box of a videogame, that types, with the name. **Only for videogames told with humour or nostalgia**: with money, work or a grave subject it takes seriousness away (the user said so).
- **The name** is the id (`person("laura")` is Laura) or what was asked of the cast (`cast("jefe")` is Jefe). Ids such as `boss` or `doc` show none: `ana.say(..., name="La empresa")`, or once for a video on the beat, `v.called = {"boss": "La empresa"}`.
- `classic`: the plain one of before. All of them in motion: `BALLOONS=ficha python -m vectorframes gif examples/gifs/irasutoya_globos.py`. A new one is a row of `LOOKS` in `vectorframes/balloons.py`.

## `vectorframes.repo_pieces`
`repo_card(id, repo, at, says=, chips=[...])` (repo.json of `python -m vectorframes repo`), `belt(id, [("GUION", t), ...], stages)` (one thing that each machine changes: any process in steps), `count_up(id, to, start, end)`, `chip(id, text, at)`, `editor(id, cuts, broken=)`. How to use them: `vf-repo-short`.

## `vectorframes.news_pieces`
`front_page(id, lines, at, date=, source=)`, `stamp(id, "confirmed", at)`, `calendar(id, [("2026-06-16", t), ...])` (pages that fly from date to date), `balance(id, left, right, [(t, -1), ...])` (scales), `goal(id, to, needed, start, end, label=)`, `verdict(id, text, "unknown", at)`. How to use them: `vf-news-short`.

## `vectorframes.technical`
```python
iso  = Iso(540, 1100, scale=4)                       # x down-right, y down-left, z up, in units
base = iso.box("base", 0, 0, 0, 120, 80, 10, "#c9c2b4", r=8)
chip = iso.box("chip", 30, 20, 10, 40, 40, 6, "#2f4858")
chip.y = keys((1, 0), (1.8, iso.lift(60), "smooth")) # rises 60 units
name = leader("n", iso.at(50, 40, 16), (300, 700), "La caché", t=2.0)
return [base, chip, name]                            # back to front, bottom to top: there is no depth sorting
```
- `iso.box(id, x, y, z, w, d, h, color, r=0)`, `.cylinder(id, x, y, z, r, h, color)`, `.prism(id, plan, z, h, color)` (convex plan); `.on(id, d, face="floor"|"x"|"y", at=)` lays a drawing on a plane; `.wire(id, [(x, y, z), ...], stroke=)`; `.at(x, y, z)` → point; `.lift(dz)`, `.slide(dx, dy)` → px.
  Colours in `#rrggbb`. `Iso(azimuth=45, elevation=30, light=200)` changes the view and the light. What is drawn on a part must be moved with it: put both in a `Group`.
- `dimension(id, a, b, "90 mm", off=60, t=None, plate=None)`: `off` negative = other side; with `t` it draws itself. `leader(id, point, elbow, "name", t=None)`.
- `phone(id, w, screen=[...], x=, y=)` and `screen_size(w)`: the content has (0, 0) in the top left corner of the glass. `window(id, w, h, title=, content=[...])`.
- `terminal(id, ["$ rg TODO", ("dim", "src/main.rs"), ("ok", "1 match")], times=[...], title=, w=960)`: `$ ` lines are typed; kinds `ok error dim`, or yours in `colors`. Type is as large as the longest line allows and it refuses unreadable ones: trim the output, do not invent it.
- `shade(color, k)`: lighter (k > 0) or darker.

## `vectorframes.pixelscape`
`pixelscape(id, "mountains"|"city"|"forest"|"sea"|"space"|"cave", palette="dusk"|"night"|"morning"|"mint"|"ember"|"mono"|{"sky": (top, ..., horizon), "ink": , "light": }, seed=1, px=8, pan=None, horizon=0.5, planes=3, sun=True)`. Origin: top left of the frame.
`pan=drift(4)` moves the near plane 4 art pixels per second; for long scenes raise `reach` (default 80, art pixels available). Sprites on top: `pixel_art(id, rows, palette, px)` with the same `px`, positions through `snapped(anim, px)`.
Use your palette, not a named one, unless it already says what you want. The lower third is quiet for captions.

## `vectorframes.textures`
`halftone(id, w, h, spacing=22, tone=lambda u, v: v, fill=)` · `hatch(id, w, h, spacing=16, angle=45, wobble=0, clip=shape)` · `grain(id, w, h, n=900, opacity=0.12)` · `misprint(id, lambda id, color: element, inks=(...), shift=(7, -5))`. All centred on their origin, still, and with a fixed seed. One texture per material; `halftone` below 12 px of spacing shimmers after compression.

## `--dither`
The tool Filtro Dithering: the video that you already have, in big pixels, with one palette and its missing tones woven in a Bayer pattern. `render <slug> --dither` leaves `build/video_dither.mp4` next to the clean one; deliver the dithered one.
`render <slug> --dither 20` uses 20 colours (default 32: fewer show more pattern). Any MP4 or image, also an old one: `python -m vectorframes dither <file> --colors 24 --pixel 4 --palette #1b1238 #e8433f ...`.
- One pixel is 3x3 of the video: strokes under 9 px and text under 60 px break. Raise them before, and look at three frames of the result at full size.
- It changes only the look. For a video whose every action falls on the music, the whole format is another: the style pixelbeat (`python -m vectorframes styles pixelbeat`).

## Not possible yet
Animated clips (video inside the video), and particles or liquids that collide with things. Blend modes, soft masks, light, a camera that turns in 3D, letters that bend, bones: they exist, in `vf-motion-fx`.
