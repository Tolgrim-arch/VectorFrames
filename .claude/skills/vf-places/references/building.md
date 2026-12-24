# Building a place: every piece

`p = Place(light, horizon=1165, eye=1.55, turn=-15, lens=1.16, focus=(x, y, z), seed=7)`. Metres: x to the right, y up, z away from the viewer. The street begins at z 1; the subject stands between 5 and 7. A door is 2.05 high, a counter 1.0, a stool 0.6, a table 0.75, a floor of a house 2.8.
`turn` positive looks to the right. `focus` is the point of the subject that the camera looks at. `p.r` is the only source of chance: the same seed, the same place.

## Shapes
- `p.box(x, y, z, w, h, d, color, side=None, top=None, marks=())`: (x, y, z) is the near lower left corner. Give `top` a little lighter and `side` a little darker. `marks` are painted on its front.
- `p.add((points, color), marks=[(points, color), ...])`: one flat sheet with any outline; several polygons in one plane make one sheet. Marks are paint: they take no space, throw no shadow, and are cut by the outline.
- `p.front(x0, y0, x1, y1, z)` a rectangle that faces us; `p.lay(x0, z0, x1, z1, y)` one on the floor; `p.wobble(points, .012)` the same drawn by hand.
- `p.drum(x, y, z, r, h, color, top, r2, n, bands)`: pots, stools, cups, bowls (`r2` larger than `r`). `bands=((.8, 1, "#..."),)`.
Options of any of them:
- `casts=False` for floors, backdrops and paint; `takes=False` for far things that need no light on them, with `far=.2` to fade them into the air.
- `seen=False`: nobody sees it, only its shadow.
- `shadow(color, .15 to .5)` and `mix(a, b, k)` from `vectorframes.colour` give the other tones of a material.

## Pieces
- `p.tiles(a, b, c, d, color, cols, rows)`: a roof between its low left, low right, high right and high left corners. Close it: a thin box along the low edge, and a triangle at the open end.
- `p.window(x0, y0, x1, y1, z, cols, rows, frame, glass, stuff, on)`: `stuff` is what is seen inside; `on=0`, nobody at home at night. Not all alike.
- `p.leaves(cx, cy, z, w, h, n, colors, size)`: hedges, plants, flowers, petals. `p.crown(cx, cy, z, w, h, colors, seed, lumps)`: trees from a distance. `p.pot(x, z, h, w, color)`.
- `p.wire(a, b, sag)`, `p.lantern(x, y, z, r, h, color, lamp=1, on=1)`, `p.dabs(n, x0, x1, z0, z1, color, y)`: short touches for a floor.
- `p.bough(cx, cy, z, w, h)`: the branch out of the picture. Where to put it, for the sun of each moment: from a spot of the floor `(fx, 0, fz)`, go back along the sun: `fx - sun_x / -sun_y * h`, `fz - sun_z / -sun_y * h`, with h the height (`p.light.sun`). In the morning, three metres high, that is 3.6 m to the left and 4.6 m nearer.
Read a whole place before the first of yours: `vectorframes/scenery/noodle_stall.py`.

## Light at night
- `p.glow(day, night, on)`: the colour of what shines, for a sign, a screen, a tube. It is either off or fully lit.
- `p.lamp(x, y, z, color="#ffd08a", reach=4, power=1, aim=(0, -1, 0), halo=0, always=False)`: it gives light. Put it 5 cm outside the thing that shines, on the side where it aims, or that thing will cover it. `reach` 3 to 5. `halo` .3 to .6 for a street lamp in the air; none inside a shop.
- `always=True` for a dark room by day. In a row of lanterns, two give light (`lamp=1`) and the rest only shine (`lamp=0`).
- Things that must be read at night (steam, a sign) are painted with `glow`, or they turn blue.

## Characters
- `p.stand(who, x, z, tall)` or `p.stand(who, "spot", tall=1.5)`: `Irasuto`, `Character` or any element with its origin between the feet and `height=` px high. An adult with a large head: 1.65 to 1.75; a child: 1.2 to 1.4; the first plane looks best from z 4.6 to 5.4.
- What is nearer covers them: a cook behind a counter needs `y=.3`, a step under the feet, or only the head is seen.
- They walk with `x=keys(...)`, `z=keys(...)`: the shadow goes with them. Use the finish `soft_chalk`, which has the same grain.
- `casts=False` for something that floats, like a hologram. `tint=False` for what shines by itself.

## Another light
The five moments are enough for nearly everything. For a special one: `MOMENTS["night"].but(name="storm", sky=("#39415f", "#7c88a6"), stars=0, lamps=1.0)` passed as the light. A room without sun by the window: `sun=(x, y, z)` in `Place` changes only its direction. A shadow stays blue or violet, never black.
