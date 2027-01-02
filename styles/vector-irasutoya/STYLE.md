---
name: vector-irasutoya
aliases: irasutoya, irasuto, vector irasuto, irasutoya animado
description: Friendly Japanese stock drawings, in vector and moving. Wide heads with dot eyes and big coral cheeks, striped hair, no black outlines, clear soft colours on white or pale pages. For explaining anything with warmth and a straight face.
---

# Style: vector-irasutoya

It follows the visual language of Irasutoya, the free drawings by Takashi Mifune that all Japan uses, with our own vector drawings. What follows is decided; the story, the staging and the visual idea are yours.

## What never changes
- **People, and animals who behave like people.** `person()` in look.py: a big head, about a third of the height, a simple body, chubby hands.
- **One language, no two alike.** Small eyes set wide, flat, without a white glint (only `dazzled`, `moved`, `pleading`... shine), a tiny nose, brown brows, a thin crimson mouth (open, one flat shape), large diffuse coral cheeks. Strong feelings have thick black brows. Within it every person has their own body, head, eyes and age: read the skill `vf-characters` before drawing any.
- **No black outlines.** Inside a shape, only a few lines in a darker tone of its colour, where an arm crosses the body or cloth folds. White things have a grey contour.
- **Hair is one colour with soft vertical stripes**, in a few sharp locks. The ears are behind the head: never over the cheeks.
- **Hands are flat silhouettes**, without lines for the fingers inside. Whole, never under a sleeve or cut by the clothes. The contour stays where a hand crosses the body, the face or a thing.
- **A fine chalk edge** on every person, pet, bird and their signs (finish `soft_chalk`, already on). Each one has a grain of their own, of the same width on the screen at any `size`, that moves with them. Leave it on; never put a finish on a whole scene. More or less: `finish=Finish("soft_chalk", edge=1)`; `"felt"` has a clean edge. Objects are flat, without texture or shadow.
- **Clear, friendly colours** of middle saturation on white or on one pale tone. Never dark, neon or gradients. A night is lilac and navy.
- **Feelings are told with small signs**: a drop of sweat, sparkles, hearts, the red mark of anger, a blue forehead, zzz. `feel("angry")` brings its sign.
- **Rounded letters** (M PLUS Rounded 1c, from `setup`): `title()` with a white or cream halo, bubbles with a grey contour.

## Animals on four legs
`pet()` in look.py: real dogs, cats, rabbits, foxes, cows, pigs and horses, beside the animals who stand like people (`person(kind="cat")`). The first for pets and wildlife; the second when the animal has a job or an opinion.
- 26 breeds, in `images/pets.jpg` and `images/farm.jpg`. Dogs: shiba retriever corgi dachshund poodle husky dalmatian. Cats: tabby grey black white calico siamese tuxedo. Rabbits: bunny hare lop dutch. Fox: red_fox. Cows: holstein jersey. Pigs: pig black_pig. Horses: bay palomino white_horse. `coat="#..."` and any other colour of the breed can change; `young=True` is a puppy. `extras`: collar bell bow scarf glasses crown cap beanie. `carry=ball("b", 60)` puts a thing in its mouth.
- At the `size` of a person it has its real scale. Alone, `.fit(W, H)` before it walks.
- **Each species moves in its own way**, and its feet do not slide: `.walk(800)` walks, trots or gallops with the speed (`run=True`, or `gait="trot"`), a rabbit hops, a crouching cat stalks. `.walk(until=end, speed=600)` runs on the spot for a background that goes back. If the next place is behind, it turns round by itself.
- Postures, until the next one: `.stand .sit .lie .sleep .bow .crouch .beg .sniff` (at=). Acts: `.paw .push .wag .shake .scratch .wash .dig` (at, until), `.jump(at, to=, height=, up=, twist=)`, `.pounce(to, at)`. All in `images/pet_moves.jpg`. Cows and horses also `.graze`, a horse `.rear` and paws the ground (`.paw`); what a species does not do raises an error that lists what it does. `up=` lands that many px higher: on a desk, on a sofa.
- `.feel` moves also the ears and the tail. In `.gaze(1, 0)`, 1 is ahead of the animal.
- A new breed is a row of `BREEDS` (`BIRDS`), a new species one of `BODIES` (`FRAMES`), in `vectorframes/irasuto_pets.py` and `_birds.py`.

## Birds
`bird()` in look.py, 19 breeds in `images/birds.jpg`: pigeon white_pigeon crow seagull eagle golden_eagle falcon hawk sparrow hen brown_hen rooster white_rooster chick duck mallard brown_duck goose grey_goose. Movements in `images/bird_moves.jpg`.
- The real scale is small: at `size` 1, beside a person, a sparrow is 60 px tall, a pigeon 110, a goose 230, an eagle 260. As main characters, `.fit(W, H)`.
- (x, y) is under its feet, also in the air: an eagle at size 1.4 that flies in the middle of the sky needs y about 200 px lower than where its body has to be seen.
- `.fly(x, y, at, until)` takes off, flies and lands there: on the floor, a fence, a roof. `perch=True` on a branch or a wire (no shadow). `land=False` to leave the frame. `bird(..., air=True)` enters flying. `.fly(until=end)` beats on the spot, for a sky that goes back.
- `.glide(x, y, ...)` with still wings, `.dive(x, y, ...)` and then `.fly` or `.glide` to go up. Eagles, hawks and gulls beat for a while and glide for another by themselves.
- On the floor: `.walk(x)` (a pigeon and a hen move the head, a duck and a goose waddle, a sparrow hops), `.hop`, `.peck`, `.preen`, `.call` (crows, caws, quacks), `.flap`, `.sit`, `.sleep`, `.look_back`.
- Ducks, geese and gulls: `.swim(x)`, `.dabble(at)`; `y` is the surface of the water; `pond(y=...)` paints it.
- `carry=envelope("e", 130, y=38)` in the beak, in px of the scene. `extras`: scarf bow crown cap. Feelings open the beak and move the brow; anger and fear are read better with `.flap` and `.call`.
- Snakes: `look.snake`, skill `vf-body`. A thing that lives: `vf-shapeguys`.

## The humour of it
The drawing is sincere. It shows a very specific, even absurd or sad situation with the same calm sweetness as a birthday. That contrast is the joke, like a deploy on a Friday in a school leaflet:
- Draw the exact situation, not a symbol of it. One situation per drawing, which is understood in a second without text.
- No irony or winks in the drawing. The voice may be ironic.
- Expressions stay ordinary and mild. Keep `scared`, `crying`, `enraged` and `sinister` for the one moment that earns them.

## What each video decides
- **The visual idea**, from its topic (`vf-art-direction`).
- **The cast**: two or three whose role is seen in the body, the head and the clothes: `cast("jefe")`, `cast("abuela")`... (`images/roles.jpg`). A company can be a person in a suit or a building with a sign.
- **The place**: `stage()` (a pale page with a floor), `room()`, `town()`, both with `night=True`, `field()` (a farm; `farm=False`, only grass), `pond()`, or only `page()`. Often, none.
- **The accent colours**, two or three per scene, over a pale page.
- Real logos stay exact, on an object: a screen, a sign, a parcel (`load_svg`, `screen=`).

## Staging in 1080 x 1920
- Two people standing: size 1.4 to 1.5, feet at `FLOOR`, x near 330 and 760. One alone: size 1.8 to 2. Someone who tells or suffers: 2.6, behind a `desk()`. An arm that points or presents to a side needs 220 px of air at size 1.
- Title from y 300 to 420; with a voice, its words go there by themselves: no title; what matters above y 1250.
- Draw behind a desk: the person first, then `desk()`, then `laptop(back=True)`.

## How it moves
- Like a paper drawing that came alive: a gesture changes, a sign pops up. Then it holds. Change `.feel` and `.pose` on the same word.
- Gestures of who talks or feels come alone. To explain: `card = ana.present(card, at=2)`: `vf-characters`, part 4.
- `.walk(700)`, `.sit(at=3)`, `.jump`, `.dance`.
- Things pop in with `scale=pop_in(t)`. The chalk does not tremble.

## Our own drawings only
- Never download, trace, embed or copy an original illustration. Do not write "Irasutoya" in the video as if it were official or by its author.
- If the user adds original images: up to 20 in one work, also monetised; more is paid; never to attack a person or a company. Check https://www.irasutoya.com/p/terms.html.
- In a controversy, draw the facts and the people affected, never a caricature of a real person.

## Wrong for this style
Black contours, big anime eyes, drawn teeth or tongues in every mouth, long thin limbs, shaded skin, dark backgrounds, the same body and head for all, icons floating, a person mixed with one of Vecinos.

## Pieces
```python
ana = person("ana", 330, hair="bob", top="sweater", top_color="#e8808a", bottom="skirt")
leo = person("leo", 760, hair="short", top="suit", extras=("glasses",)).facing(ana)
ana.feel("neutral").feel("surprised", at=s.T("bug")).pose("cheeks", at=s.T("bug"))
```
- `kind`: person cat dog rabbit bear fox robot. `cast("Makima", x)` and 21 roles; `figure age face eyes brows nose marks mood`: `vf-characters`. Say `woman=`.
- `hair`: 40 cuts, in `images/hair.jpg`. Each is a `fringe`, a `back`, `locks` (none short blunt long) and a `dome` that combine freely (`images/hair_pieces.jpg`): `hair="bob", fringe="wispy", back="braids"`.
- `top`: sweater tee polo shirt suit jacket hoodie coat dress tank onesie none. `bottom`: trousers shorts skirt none. Every garment has its `_color`; `accent` is the tie or the inside.
- `extras`: glasses moustache beard cap beanie headphones bow earrings scarf backpack crown tie (with `shirt`, an office one) messy (loose hairs) sunglasses apron.
- `.pose(name)`: 50 with the whole body (`images/poses.jpg`): `cheer` jumps, `shy` shrinks, `point` leans. Behind a desk, `acting=0.2`. `ana.reach(x, y, "fist")` makes a new one.
- **`.talk(1, 3, to=leo)`** turns both; `.facing(leo)`, `"perfil"`, `"back"`, with `at=` (`images/turns.jpg`). Who talk look at each other.
- **To hold a thing**: `.hold(cup("c", 90), at=, until=)`. The things in `images/holds.jpg` know how they are taken. `hand="left"`, `to=` chest side mouth up ahead down, or (x, y). For a thing of your own, `grip=`: wrap handle grip card pinch pen hang tray; both hands, edge sheet pad; `by=(u, v)` is where it is taken.
- **To eat**: `.eat(ramen("bowl"))`, also `rice soup onigiri burger` or a `cup` (`images/food.jpg`): it brings the arm, the chopsticks, the food, the mouth and the table; never draw them apart. A loop lasts a whole number of bites (`every=3.2`). Two at one table: `leo.eat(rice("b2"), beside=ana)`.
- **Framing**: `.fit(W, H)`, said last, places and sizes them with the head whole; `shot=` full table waist bust face. `x, y = ana.anchor("mouth")` follows a part of the body; `finish=ana.grain()` gives a thing her chalk.
- `.feel(name)`: 62 names in `images/expressions.jpg`; strongest: flushed, sombre, sinister, enraged, panicked. Add to any of them what is in `images/details.jpg`: `feel("sad", shade=1, fx=("ellipsis", "chill"))`. Pairs: stern ponder, smug chin, queasy cover_mouth, sheepish scratch_head, wink like, delighted invite. Also `.gaze(x, y)` and `.talk(start, end)`, like `Painted`.
- Things for animals: ball yarn bone carrot bowl cup barn fence hay egg branch envelope.
- A drink (`images/drinks.jpg`): `can` with your brand (it turns and opens), `vending`, `soap`, `burst`, `ice`; whole: `projects/fizzpop`.
- Things: laptop monitor phone server gamepad console sheet folder parcel coin bill magnifier bulb trophy lock clock bug fire desk chair bench plant tree building cloud sun flower; for a hand, mic pen book bag flag cane bottle swaddle. All take `id, w`, base at x, y. Screens take `screen=[elements]`.
- `title`, `bubble(kind="speech" | "thought" | "shout", tail=(x, y))`, `sparkles`, `petals`.

Scenes in `examples/gifs/`: `irasutoya_bug.py`, `_gestos.py`, `_repo.py`, `_juego.py`, `_fiesta.py`, `_makima.py`, `_objetos.py`, `_ramen.py`, `_jefe.py`, `_familia.py`, `_explica.py`; with pets, `_pelota.py`, `_gato.py`, `_conejo.py`, `_carrera.py`, `_granja.py`; with birds, `_palomas.py`, `_aguila.py`, `_estanque.py`.
