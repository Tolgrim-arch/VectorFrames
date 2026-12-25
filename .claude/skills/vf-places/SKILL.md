---
name: vf-places
description: Contains the lit 3D places (Escenarios 3D) with the approved look of the channel, ready to use - shops, stalls, the rooms of a Japanese house and more (tienda de consolas, puesto de fideos, cocina, dormitorio...), each at dawn, morning, noon, afternoon and night - and how to build new ones exactly as beautiful, with the same shaders, sky-blue multiplied shadows, thin red-orange edge and clean crayon finish. Use whenever a video, a picture or an animation needs a background, a set, a place, a street, a shop, a room or scenery in flat warm art ("un escenario", "un fondo", "de noche", "al atardecer", "haz un puesto de..."), when a character has to stand in a world with real light and shadow, or when a place must change its hour. Never paint a new light, shadow or grain by hand.
---

# Lit places: 3D with a clean finish

The user approved this look after rejecting others. It is already in the code: **you write geometry and colours, and the look comes by itself.** Do not write another shader, shadow, gradient or texture for a place.

## A ready place
`python -m vectorframes place` lists them with their names in Spanish and their spots; `docs/PLACES.md` shows them.
- **Casa japonesa**: `dining-room`, `kitchen`, `bedroom`, `bathroom`, `entrance`
- **Tren**: `train-station`, `train` (stopped), `moving-train` (the country goes by by itself)
- **Templo y festival**: `temple`, `temple-bridge`, `festival`
- **Escuela**: `school`, `classroom` (spots `front`, `aisle`), `school-corridor`
- **Videojuegos y tecnología**: `gamer-room`, `studio-office`, `server-room`
- **Calles**: `shibuya`, `tokyo-street`, `old-street`, `quiet-street`, `park`
- **Tiendas y puestos**: `cafe`, `cafe-inside` (spot `barista`), `convenience-store`, `convenience-inside` (spot `clerk`), `clothes-shop`, `clothes-inside`, `console-shop`
- **Comida**: `noodle-stall`, `ramen-inside` (spot `cook`), `sushi`, `sushi-inside` (spot `chef`; its belt turns by itself)
- **Bosque**: `forest`, `forest-inside`, `forest-river`, `campfire`
- **Mar**: `coast`, `fishing-harbour`
- **Fábrica**: `factory`, `factory-inside` (its belts run by themselves)
- **Noticias**: `news-set` (spots `anchor`, `left anchor`, `right anchor`)
- **Laboratorio**: `laboratory`, `lab-inside`
- **Hospital**: `hospital`, `hospital-reception`, `surgery`, `consultation`
- **Desierto**: `desert`, `desert-road`
- **Policía**: `police-station`, `police-inside`
- **Bomberos**: `fire-station`, `fire-inside`

```python
from vectorframes import Composition, Scene
from vectorframes.animation import keys
from vectorframes.irasuto import Irasuto
from vectorframes.places import Camera
from vectorframes.scenery import scenery

D = 4.0
ana = Irasuto("ana", hair="ponytail", top="tee", top_color="#f2b84f", finish="soft_chalk").feel("happy").pose("wave")
stall = scenery("noodle-stall", "night")                          # dawn morning noon afternoon night, or amanecer mañana mediodía tarde noche
stall.stand(ana, "guest", tall=1.5)                               # or stand(ana, x, z, tall): metres
walk = Camera(x=keys((0, -.6), (D, -.05, "smooth")), turn=keys((0, -4), (D, 0, "smooth")))
composition = Composition(scenes=[Scene("s", D, background="#000000", elements=[stall.element("stall", D, walk)])])
```
`python -m vectorframes place noodle-stall` paints its five moments in one sheet. The same lines go in a scene of video.py, with `s.duration`. **Rain, a storm, a tornado, heat, sand, snow, fog, petals, autumn, an aurora, a rainbow, a flood** over any of them, with their light: skill `vf-weather`, or `place noodle-stall --weather storm`. **A glitch, a blue screen, a blackout with sparks, a world in pixels** over any of them: skill `vf-faults`, or `--fault blackout --at 1.9`. **Confetti, fireworks, coins, banknotes** in it: skill `vf-celebration`. To pass from one hour to another, cut or dissolve between two scenes of the same place with the same camera.

## The five moments are the norm
**Every ready-made place exists at dawn, morning, noon, afternoon and night**: the user asked for it. One function `place(light)` builds them all; `p.light.name` says which one it is, for the few things that change:
- **Dawn**: pink and lilac, long shadows. Shops closed (`on=0`), one window lit.
- **Morning**: the approved light. Its numbers are not touched.
- **Noon**: clear, high sun, short shadows.
- **Afternoon**: orange, long violet shadows, and the sun comes **from the other side**: what throws shadows from out of the picture has to move there.
- **Night**: blue, stars, lamps on. It is the lamps that make it beautiful: two to four sources, each with a reason.

## A new place
Copy `examples/place_starter.py` (a bus stop in 50 lines) and keep its order. `references/building.md` has every piece and its arguments: read it before writing.
1. **Say what makes the place that place**, in 3 to 5 things (the stall: cloths, lanterns, stools, steam, counter). They go large, in the middle third. Look at real ones first; the design is your own, without logos or names of others.
2. **Three depths**: ground; the subject at 5 to 7 m; two or three simple things behind (house, wall, trees) and sky above. In vertical, the sky fills the upper third and is calm: titles go there.
3. **Seen at an angle**: `turn` from 12 to 18 degrees, eye at 1.55, `horizon=1165`, `lens=1.16`. A front without a turn is a stage.
4. **Colours**: one warm family for the most, one accent (coral `#e0705a`), its opposite (teal `#6fb3a6`), cream, and a dark `#4b4a63` in place of black. Vivid, never saturated: no channel at 0 or 255. Paint things as in daylight; the moment does the rest.
5. **Nothing is one flat colour, and nothing is noisy**: boards, slabs and tiles that differ a little (`mix(c, ..., .05 to .25)`), `wobble` in their corners. That is the richness; the finish adds only a fine crayon.
6. **A large shadow that enters from outside**: `p.bough(...)`, or a wall with `seen=False`. An empty floor is the usual fault, and this is its cure.
7. **Night**: `p.lamp` just under each thing that shines, `p.window(on=)`, `p.lantern`. Six lamps at most.
8. `p.spots`: two or three places where somebody can stand, the first where a guest looks best. Leave a floor free there.
9. Look, correct, and look again: below.
10. If it will be used again, move it to `vectorframes/scenery/`, with a row in `SCENERY` and in `GROUPS`, its picture (`python docs/images/tools.py escenarios-3d my-place`, which also writes `docs/PLACES.md`) and its name in the list above. If it serves one video, it stays in that project.

## A room
`Place(light, horizon=840, eye=1.5, turn=-5, lens=.92, window="left")`, then `p.room(a, b, depth, height, floor, wall, ceiling, left=[holes])`. `kitchen` in `scenery/japanese_house.py` is the one to copy.
- Small: 3.8 m wide, 4.2 deep, 2.7 high. In a vertical picture a larger one is all floor and ceiling. People stand at z 2.6 or more.
- `window=` makes the sun of every hour enter by that side, and its shade warm. The holes of the wall draw the patch of sun on the floor: put them at z 1 to 3, and keep that floor empty.
- Furniture is one line each: `p.fridge(x, z)`, `p.table(...)`, `p.shelf(...)`, `p.bed(...)`. On a side wall, `turn=90` (right wall) or `turn=-90` (left wall). The list is in `references/building.md`.
- A lamp of the ceiling (`p.ceiling_lamp`, `p.tube`) also by day: it gives the soft shadow at the foot of things.

## Look at it
```
python -m vectorframes place my_place.py                          # the five, with somebody standing on the first spot
python -m vectorframes place my_place.py --moment tarde           # one, large: open it, always
python -m vectorframes place my_place.py --turn 10 --slide .5     # what the camera will discover at the sides
```
It is the 3D of the video itself, in seconds. Put it next to `docs/images/tools/escenarios-3d-console-shop.jpg` and ask:
- Would they pass for two pages of one book? If not, which thing is off: colour too strong, too few tones, no large shadow, objects too small?
- Is there sun **and** shadow on the subject? All in shade is grey, all in sun is flat. Move the thing out of the picture, not the sun.
- Is the subject known at the size of a stamp?
- Night: is there one warm centre, and can the faces be read?
- Does anything float, cross, or end in the air when the camera turns?
- Is the afternoon as good as the morning? It is the one that gets forgotten.
Two or three rounds are normal.

## The look, fixed in `places.py` and `places_gl.js`
- **One sun.** Every shadow is computed from it, on floors, walls, steps and tables.
- **Shadow**: multiplies by sky blue `#aecaf2`, then a coat of opaque `#6fa6dc` at 18 %. Never black or grey.
- **Its edge**: a thin line that fades from red orange `#f0946c` to the blue, with a breath of peach `#ffe3cb` outside. Thin: a wide one reads as dirt.
- **Characters** have no shadow inside, take the light of the place as a whole, and **throw their own silhouette**. The oval patch under the feet was rejected.
- **Finish**: flat colour, outlines that tremble under 2 px, a fine grain without direction. It is `Finish("crayon")`, stuck to the place and not to the glass of the camera.
- **Rejected by the user, do not bring back**: large waves in the edges, slanted wax or brush marks over everything, visible textures, gradients on objects, black outlines, ambient occlusion, gloss.
Changing it: both painters together (the vector one in `places.py`, the 3D one in `places_gl.js`), then the five moments of every ready place again, and only if the user asks.

## Traps
- `video.py` paints in 3D; `boards`, SVG files and `preview` use the vector painter: the same picture, but slow (8 s a frame, 25 at night). **`preview <file or slug> --real` paints as the video does** (4 s a frame): use it for any scene with a place.
- Things that are alive in the air of a place: weather in `vf-weather`, portals, auras and lights in `vf-magic`.
- A render costs 2 to 4 s per frame here without a graphics card, only while the camera or somebody moves. A camera that rests costs nothing: move, then stop.
- Look at the first and the last frame of the camera: whoever stands near the edge gets cut (`--turn`, `--slide`).
- Small movements: `x` up to 0.6 m, `turn` up to 10 degrees, `zoom` up to 1.3. A place is a set: beyond that there is nothing built.
- Do not put a `finish`, a filter or a `Shadow` on the element or on its characters' floor: it already has them.
- One place per scene. For two at once, two scenes.
- Titles go over it as normal elements of the scene. The sky at noon and in the morning is light: dark letters or a plate; check contrast.
