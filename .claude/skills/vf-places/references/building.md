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

## Somewhere else, turned, and signs
- `with p.at(x, z, turn=-90, y=0):` everything built inside has its own metres from that point. At 0 its front looks at us, at 90 to the left, at -90 to the right, at 180 away. For the facades of a street, a wall at the side, a chair askew.
- `p.write("寿司", x, y, z, size, color, down=False, wide=None)` gives **marks**: `p.box(..., marks=p.write(...))`. Latin, kana and the 2965 most common kanji in one bold letter. Only true words, checked: they will be read. A letter that is missing: add it to `MORE` in `docs/data/signs.py` and run it.
- `p.on_side(marks, x, z, mirror=False)`: the same drawing on a wall that goes away from us.

## A room and its furniture
`p.room(a, b, d, h, floor="boards", wall, ceiling, left=(), right=(), back=(), low=None, marks=(), over=())`: x from a to b, the back wall at z d. floor: `boards`, `tatami`, `tiles` or your own marks. Holes: `(z0, y0, z1, y1)` on the sides, `(x0, y0, x1, y1)` at the back. `low=(.85, color)`: a base along the walls. `marks` on the back wall (`p.wall_tiles(a, b, y0, y1, z, size, color)`), `over` on the ceiling.
Furniture: `p.name(x, z, ..., y=0, turn=0)`, with (x, z) the middle of its front and `y` what it stands on, or where it hangs from.
- **In holes and on walls**: `sash(w, h, cols, rows)` `shoji(w, h, cols, rows, foot=)` `curtain(w, h, color)` `noren(w, h, color, text, n)` `frame(w, h, kind)` with hill, wave, flower, notes, map, eye · `mirror(w, h)` `clock(r)` `sign(w, h, text, color, ink, down=, second=, border=)`.
- **Lamps**: `ceiling_lamp(r, h, drop)` counts as two of the six · `tube(w)` `paper_lamp(r, h)` `desk_lamp()`.
- **Furniture**: `table(w, d, h)` `chair()` `stool(h)` `cushion()` `shelf(w, h, d, rows, stuff=(...))` `cabinet(w, h, d, color, doors, drawers)` `desk(w)` `sofa(w)` `bed(w, d)`.
- **Kitchen and bath**: `fridge()` `stove()` `basin()` `toilet()` `shower(h)` `tub(w, d, h)` `washer()`.
- **Small things**: `screen(w, h, kind)` with work, code, news, heart, map, off · `cup()` `vase()` `plant(h, w)` `crate(w, h, d, color, label)` `steam()`, and `p.goods(x0, x1, y, h, z, kind)`, a row of boxes, bottles, books, cups, bags, cans, plates or jars.

## Streets, stations, temples
Same way: `p.name(x, z, ..., y=0, turn=0)`.
- `building(w, h, d, color, floors, cols, base, awake=, far=)`: a block whose windows light up at night; `base` metres are left free for a shop. Behind, `far=.2` and `casts=False`.
- `awning(w, deep, drop, color)` `pole(h)` `street_lamp(h)` `vending(color)` `bench(w)` `railing(w, h, color)` `bicycle()` `postbox()` `taxi()` `signal()` `bin()` `cone()` `flag(text, h, w, color)` `hedge(w, h, d)` `tower(h, w)`.
- `torii(w, h, plate=)` `stone_lantern(h)` `pagoda_roof(w, d, h, over, y=)`: a roof whose corners go up, over a body of w by d.
- `person(h, color, below, hair, back=, skirt=, step=)`: somebody flat for a crowd, from z 9 on. Near us, `stand` with a real character.
- A street is two rows of facades: `with p.at(side * 2.75, z, turn=90 * side): shopfront(p, ...)`. Stalls turned 66 degrees instead of 90 show their counter: see `festival`.

## A building one can look into, and its trade
- `facade(w, h, wall, holes=((x0, y0, x1, y1), ...), deep, tall)`: the front of a house with real holes and a lit room behind. Its furniture goes inside `with p.awake():`, which at night makes it shine, warm, without spending a lamp. Frame each hole with `pane(w, h, cols, rows, color, y=)`. Nothing of the building behind may cross the room: put `building` further away than `deep`. Read `cafe` in `scenery/shops.py`.
- `pavement(p, kerb, to)`, `branch(p)` and `CLOUDS`, also there, are the ground, the thrown branch and the sky of any front.
- **Shops**: `counter` `coffee_machine` `grinder` `register` `showcase` (cakes) `cooler` (drinks) `gondola` (shelves of a supermarket) `steamer` `basket` `menu` `easel` `parasol` `round_sign(r, color, kind=)`. Marks: `cup_mark`, `flower`, `star`, `bar` from `vectorframes.places`.
- **Laboratory**: `flask(h, color, kind)` `tube_rack` `microscope` `whiteboard(w, h, kind)` with science, case, plan · `tank`. **Hospital**: `operating_table` `surgical_lamp` `iv_stand` `trolley` `monitor_cart` `xray` `ambulance`. **Police**: `patrol_car` `bars` `lockers`. **Television**: `news_desk` `studio_camera` `spotlight` `truss`.
- **Food**: `ramen(r, color)` `stockpot` `noodle_boiler` `ticket_machine` `sushi(kind)` `plate(color, r, kind)` `sushi_belt(w, speed=)` `fish_case(w)` `bamboo(h)`; `p.slips(words, x0, x1, y, z)`, the names of the dishes on wood. **Clothes**: `rail(w, h, kinds)` `mannequin(h, top, color, below, other)` with coat, dress, shirt, tee, trousers, skirt · `fitting_room` `handbag` `shoes`; `p.folded(x0, x1, y, z)`.
- **Who plays**: `television(w, h, kind)` with hills, space, race, blocks (invented games; the same as marks: `p.game(x0, y0, x1, y1, z, kind)`) · `arcade(color, trim, kind, name)` `gaming_chair` (turn=200, its back to us) `computer` `console` `toys(x0, x1, h)` `beanbag` `neon(text, size)` `rack` (servers). **School**: `school_desk(stuff=)` `blackboard(w, h, lines, day)` `shoe_lockers`.
- **Firefighters**: `fire_engine(name, length)`, its nose to us · `fire_pole(h)` `fire_coats(n)` `hose` `hydrant`. **Factory**: `conveyor(w, load=)` with box, open, can, robot, "" · `robot_arm(side=)` `gears(r)` `control_panel` `silo` `chimney(h)` `barrel` `forklift` `toy_robot`.
- A shop, a hospital or an office is lit all day: `Place(..., window="left", awake=.5 to .8)`. A home does not have it.

## Houses, parks, woods, sea
- **A neighbourhood**: `house(w, h, d, wall, roof, door, lit)` `garden_wall` `street_mirror` `cat(color)`. **A park**: `swing` `slide` `spring_horse` `fountain(r)`.
- **Woods**: `pine(h, w, colors)` `big_tree(h, w)` (it goes out by the top; close the picture with crowns) `rock(w, h, moss=)` `tuft(w, h, flower=)` `fern` `mushrooms` `log(w, r)` `stump` `tent` `signpost(words, lamp=)`; `p.fireflies(n, x0, x1, z0, z1)`, only at night. `campfire(r, h)` shines but does not light: put `p.lamp(..., always=True)` over it. In `scenery/nature.py`: `ground`, `path` (points with their width), `depth` (three rows of wood, paler and paler) and `canopy`.
- **Water**: a `lay` with touches; `p.glints(n, x0, x1, z0, z1, y, water, speed)` are the lights that slide, `p.foam(points, y)` the edge on the sand. **Sea**: `lighthouse(h)` (its rays come with the night) `fishing_boat(name)` `rowboat` `gull` `fish_crate` `buoys` `net` `bollard` `pier(w, d)`; `ocean` and `island` in `scenery/sea.py`.
- A mountain or an island can be at 100 to 400 m: with `takes=False, casts=False, far=.2`.

## What moves by itself
`with p.moving(speed, loop):` everything built inside slides for ever at `speed` metres per second (negative: to the left) and begins again after `loop` metres. Repeat the drawing every `loop` metres and there is no seam. Near things fast, far things slow: `moving-train` has four layers. It throws no shadow. Give `element(..., dur)` as always; look at it with `--at 1.5`.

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
The five moments are enough for nearly everything, and `weather_light("storm", "night")` gives each of them under another sky (`vf-weather`). For a special one: `MOMENTS["night"].but(sky=("#39415f", "#7c88a6"), stars=0, lamps=1.0)` passed as the light.
Elements of your own inside the place: `place.element(id, dur, camera, behind=[...], within=[(26, [...])])`, over its sky and behind all of it, or behind what is nearer than 26 m. A room without sun by the window: `sun=(x, y, z)` in `Place` changes only its direction. A shadow stays blue or violet, never black.
