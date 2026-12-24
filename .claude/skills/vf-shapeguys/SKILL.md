---
name: vf-shapeguys
description: Contains the ShapeGuys, ready to use - plain shapes and everyday things (carrot, bag, tree, pencil, book, phone, gift, coin, gamepad... 40 bodies, or your own outline or logo) that come alive with only eyes, pupils and brows, hardly ever a mouth, and sometimes two legs. 36 moods and 11 shapes of brow; they float, fly, hop, walk, dance, talk, look at each other and turn into another shape. Use whenever the user names the ShapeGuys or wants an object, a product, a logo or a shape to have personality, for an advert, to present something or to explain it. Do not draw eyes on an object by hand.
---

# ShapeGuys

A body, two eyes, two pupils, two brows. You give orders with a second; it blinks, breathes, glances around, leans when it speeds up and keeps its feet on the floor by itself.

```python
from vectorframes import Composition, Rect, Scene, ShapeGuy

D = 5
bag = ShapeGuy("bag", "bag", x=800, y=1500, size=400, hover=0)
carrot = ShapeGuy("carrot", "carrot", x=290, y=1500, size=560, legs=True)
carrot.enter("left", at=0, how="strut").look(bag, at=2.4).feel("in_love", at=2.7, sign=True).act("hops", at=3)
bag.look(carrot, at=2.2).feel("sceptical", at=3.3).act("no", at=3.6)
composition = Composition(scenes=[Scene("s", D, "#c9efe2", [Rect("floor", x=540, y=1650, w=1080, h=540, fill="#9bdcc7"), bag.element(D), carrot.element(D)])])
```
`element(D)` once, after the last order. In a video: `at=s.T("word")`, `s.duration`. See it: `python -m vectorframes preview file.py --count 16`; a GIF: `gif file.py`. All of it moving: `examples/shapeguys.py`.

**They are drawn like `vector-irasutoya`**: flat soft colours, a few lines in a darker tone, a grey contour on what is white, fine chalk. They live well beside its people, pets and things (`irasuto_props`), on pale pages, with its rounded `title()`. `finish=None` gives a clean edge, for other flat styles.

## The body: `ShapeGuy(id, body, x=, y=, size=)`
`y` is always the **floor under it**, also when it floats or flies. `size` is its height without the legs.
- **Shapes**: circle square triangle star hexagon diamond pill dome drop heart cloud flower burst bolt plus bean.
- **Things**: carrot bag tree pine pencil book mug phone bulb gift cactus document folder battery coin gamepad cartridge cursor rocket apple clock milk pizza mushroom. Spanish names work too ("zanahoria", "bolso").
- `color=` the main colour; `colors={"leaf": "#..."}` the others (an unknown name lists them).
- `legs=True` (or their length, 0.34 by default). Without legs it floats; `hover=0` rests on the floor.
- `eyes="white"` (default), `"tone"` (a tint of the body: one-colour drawings, elegant brands), `"square"` (robots, pixels, games). `count=1` a cyclops. `eye_size=`, `brows=False`.
- `brows="bushy"`: who it is (next section). Without it, the ones that suit the body.
- **The brows choose their colour**: the one by which the thing is known, 10 % darker and turned to a warm shade (a green cube, olive; a blue one, periwinkle; a white rocket with red fins, brick; what is almost black, lighter). Do not set it; only for a brand, `brow_color=`.
- `shadow=0` when there is no floor. `idle=0..1` how much it moves by itself.

**A thing that is not there** (a product, a logo, a letter): its outline, or its parts from back to front. Any size and position: it is scaled and stood on the floor.
```python
from vectorframes.shapeguys_bodies import Part, own
bottle = own([Part("M-20 -300H20V-220H-20Z", "cap"), Part("M-60 -220H60V0H-60Z"), Part("M-40 -30H40", "ink", line=6)], face=(0, -130, 24), color="#19b98a", cap="#ffffff")   # face: middle of the eyes, radius of one
ShapeGuy("b", bottle)
ShapeGuy("logo", drawing, box=(0, 0, 400, 400), face=(200, 180, 40))    # a finished element (load_svg, Picture, Group): box is what it covers
```
Paints: `"main"`, a name of yours, `"ink"` (the darker line of main), `"ink:cap"`, `"light"`. Colours of middle saturation; no gradients, no shadow on the body.
A part with `sway=0.5, pivot=(x, y)` hangs or grows from there and swings late: straps, leaves, antennas. If a thing will be asked for again, add it to `BODIES`.

## The brows: who it is
The mood says what it feels; the shape of the brows, what character it has. Two that share a scene should not share brows.

| `brows=` | Character | `brows=` | Character |
|---|---|---|---|
| `round` | friendly, says things as they are | `arched` | vain, dramatic, a diva |
| `thick` | square: stubborn, strong, of few words | `short` | innocent, everything is new |
| `thin` | fine, polite, a little distant | `wavy` | nervous, absent-minded, a genius |
| `bushy` | hairy: old, wise or grumpy | `split` | tough, has lived, cool |
| `pointed` | bold, a hero or a rogue | `joined` | rough and simple, one brow for two eyes |
| `angular` | sharp, cunning, always with a plan | | |

They also move in their own way: heavy ones hardly go, `short` and `arched` ones jump, the hair of `bushy` swings late. Choose against the body for a joke: a cloud with `thick`, a battery with `arched`. It keeps them if it becomes another thing.

## The feeling: `feel(mood, at=)`
neutral happy joyful laughing content relieved proud sly cool bored tired sleepy asleep sad crying pleading worried afraid surprised shocked angry furious annoyed suspicious sceptical curious thinking confused determined in_love starstruck dizzy hurt winking embarrassed disgusted

The whole body takes part: a sad one sinks, a furious one trembles, a happy one bounces. Pictures with their names: README.md, "ShapeGuys".
- `sign=True` adds what goes with it (sweat, tears, Zs, hearts, steam, "?"); or by name: sweat tears idea anger steam zzz hearts stars question exclaim sparkle dots notes. `.sign("idea", at=2, dur=1)` alone.
- Change a number: `feel("sad", open=0.4, brow=0.3)`. Pairs are (left, right) of the screen: `open=(1, 0.4)`. The numbers: `Mood` in `shapeguys_face.py`.
- `mouth="smile"` (grin flat frown oh laugh small): **only** when the moment cannot be told without it. Eyes and brows are the identity of these characters.

`look(where, at=)`: "left" "up-right" "camera"..., a point `(x, y)`, or **another ShapeGuy**, which is followed while it moves. The pupils jump first and the face comes after. While it travels it looks where it goes. `blink(at)`.

## The movement
| Order | What it does |
|---|---|
| `act(name, at=, side="right", amount=1)` | jump hops nod no spin startle shiver squash puff sigh stomp wiggle bow brows blow present. The blow falls on `at`; the preparation comes before |
| `enter(side, at=)`, `leave(side, at=)` | left right top bottom, or "pop" on the spot. `how=` a walk, "hop" or "fly". A negative `at`: it is already coming |
| `walk(x, at=, how=)` | with legs: walk strut sneak drag march run. How it walks says who it is |
| `hop(x, at=)` | in little jumps, for things without legs |
| `fly(x, y, at=, arc=, trail=True)` | through the air, or `path="M..."` |
| `dance(at, until, bpm=120)` | one beat to each side |
| `talk(at, until, mouth=False)` | it speaks with the body and the brows |
| `become("star", at=)` | turns into another shape; the face stays |

One journey at a time: a second one that begins before the first ends is an error that says when it ends.

**Sound**: `guy.sounds(sd, at=start_of_scene)` in sound_design.py places its steps, jumps, landings and flights, and a small wordless voice while it talks.

## Personality
- **One trait each**, visible in how it enters: the pencil marches, the bag never runs, the cloud arrives late. Two ShapeGuys with the same mood and the same walk are one.
- **Cause, then feeling**: it looks (0.15 s), its face changes, its body answers. `look` at 2.0, `feel` at 2.3, `act` at 2.4. All at once reads as a sticker.
- **Contrast**: calm before the fright, a proud one beside a scared one. Hold a mood at least 0.7 s.
- **To present something**: they look at the product, and the viewer looks where they look. `act("present", side=)` leans towards it. Then one look at "camera".
- The object is the character: a battery gets tired, a clock is impatient, a magnet falls in love. Use what the thing is.

## Mistakes
- Eyes on everything in the scene: the one that lives is the protagonist; what is around it stays still.
- Three signs at the same time. The brows already said it.
- Small ones: under 220 px the brows are not read on a phone.
- A body of the colour of the background, or a face over a busy part of the drawing: move `face`.
