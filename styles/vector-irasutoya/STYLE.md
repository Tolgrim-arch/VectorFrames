---
name: vector-irasutoya
aliases: irasutoya, irasuto, vector irasuto, irasutoya animado
description: Friendly Japanese stock drawings, in vector and moving. Wide heads with dot eyes and big coral cheeks, striped hair, no black outlines, clear soft colours on white or pale pages. For explaining anything with warmth and a straight face.
---

# Style: vector-irasutoya

What the user means by "usa el estilo vector-irasutoya". It follows the visual language of Irasutoya, the free drawings by Takashi Mifune that all Japan uses, with our own vector drawings. What follows is decided. The story, the staging and the visual idea are still yours, and different in every video.

## What never changes
- **People, and animals who behave like people.** `person()` in look.py: a wide head about a third of the height, a dome on top and a broad chin, a small straight body, chubby hands. Pets, a robot, a grandfather: everybody has the same kind face.
- **One face for all.** (The rule of other styles, that no two share a face, does not apply here.) Two black dots set wide, a tiny nose, thin brown brows, a thin crimson mouth. An open mouth is one flat crimson shape. One lash for women. Large diffuse coral cheeks, always. People differ in hair, clothes, extras, age and skin, never in the features.
- **No black outlines.** Shapes are told by colour. Inside, only a few lines in a darker tone of the same colour, where an arm crosses the body or cloth folds. White things have a grey contour.
- **Hair is one colour with soft vertical stripes**, cut in a few sharp locks. Ears go over it.
- **Fists and closed hands** may have two or three short finger lines in the darker skin tone; an open hand is a flat silhouette. The poses already do it.
- **Clean edges, light paper texture** on people (finish `felt`). Objects are flat, without texture or shadow.
- **Clear, friendly colours** of middle saturation on white or on one pale tone. Never dark, neon or gradients. A night is lilac and navy.
- **Feelings are told with small signs**: a drop of sweat, sparkles, hearts, the red mark of anger, gloom lines, zzz. `feel("angry")` brings its sign.
- **Rounded letters** (M PLUS Rounded 1c, installed by `python -m vectorframes setup`): `title()` with a white or cream halo, bubbles with a grey contour.

## Animals on four legs
`pet()` in look.py: real dogs, cats, rabbits and foxes, beside the animals who stand like people (`person(kind="cat")`). Use the first for pets, wildlife and gags where the animal does not know it is funny; the second when the animal has a job or an opinion. Do not mix both for the same animal in one video.
- 19 breeds, in `images/pets.jpg`. Dogs: shiba retriever corgi dachshund poodle husky dalmatian. Cats: tabby grey black white calico siamese tuxedo. Rabbits: bunny hare lop dutch. Fox: red_fox. `coat="#..."` and any other colour of the breed can change; `young=True` is a puppy. `extras`: collar bell bow scarf glasses crown cap beanie. `carry=ball("b", 60)` puts a thing in its mouth.
- With the `size` of a person it has its real scale next to them. Alone on the screen: size 2 to 3.
- **Each species moves in its own way**, and its feet do not slide: `.walk(800)` walks, trots or gallops with the speed (`run=True`, or `gait="trot"`), a rabbit hops, a crouching cat stalks. `.walk(until=end, speed=600)` runs on the spot for a background that goes back. If the next place is behind, it turns round by itself.
- Postures, until the next one: `.stand .sit .lie .sleep .bow .crouch .beg .sniff` (at=). Acts: `.paw .push .wag .shake .scratch .wash .dig` (at, until), `.jump(at, to=, height=, up=, twist=)`, `.pounce(to, at)`. All in `images/pet_moves.jpg`. `up=` lands that many px higher: on a desk, on a sofa.
- `.feel` moves also the ears and the tail. In `.gaze(1, 0)`, 1 is ahead of the animal.
- Read the body: a dog that wants to play bows, a cat that is happy lifts its tail, a rabbit that is happy jumps with a twist, all of them lower the ears when afraid.
- A new breed is a row of `BREEDS` and a new species a row of `BODIES` in `vectorframes/irasuto_pets.py`.

## The humour of it
The drawing is sincere. It shows a very specific, even absurd or sad situation with the same calm sweetness as a birthday. That contrast is what makes it funny: a developer who deploys on a Friday, drawn as if for a school leaflet. So:
- Draw the exact situation, not a symbol of it. One situation per drawing, which is understood in a second without text.
- No irony in the drawing, no winks at the viewer. The voice may be ironic.
- Expressions stay ordinary and mild. Keep `scared`, `crying` and `furious` for the one moment that earns them.

## What each video decides
- **The visual idea**, from its topic (`vf-art-direction`).
- **The cast**: two or three, with a role that is seen in the clothes: lab coat, suit, hoodie, cap. A company can be a person in a suit or a building with a sign.
- **The place**: `stage()` (a pale page with a floor), `room()`, `town()`, both with `night=True`, or only `page()`. Most drawings of this kind need no background: use a place only when it says something.
- **The accent colours**, two or three per scene, over a pale page.
- Real logos stay exact, on an object: a screen, a sign, a parcel (`load_svg`, `screen=`).

## Staging in 1080 x 1920
- Two people standing: size 1.4 to 1.5, feet at `FLOOR`, x near 330 and 760. One alone: size 1.8 to 2. Someone who tells or suffers: size 2.6, behind a `desk()` or cut at the waist. An arm that points or presents to a side needs 220 px of air at size 1.
- Title above y 420, captions at y 1640. Leave white around things: a crowded page stops being this style.
- Draw behind a desk: the person first, then `desk()`, then `laptop(back=True)`.

## How it moves
- Like a paper drawing that came alive: a gesture changes, a head tilts, a sign pops up. Then it holds, so that the drawing is read. Change `.feel` and `.pose` on the same word.
- They walk, run, sit, jump and dance (`.walk(700)`, `.sit(at=3).stand(at=5)`, `.jump`, `.dance`). Legs are short, so steps are many and small.
- Things pop in with `scale=pop_in(t)`. The paper texture does not tremble.
- A cut to a new drawing is as good as a transition: each scene is another sheet.

## Our own drawings only
- Never download, trace or embed an original illustration, and do not copy a known one figure by figure. Do not write "Irasutoya" in the video as if it were official or by its author.
- If the user wants to add original images themselves: his terms allow up to 20 in one work, thumbnail included, also in a monetised video; more is paid. They cannot be used to attack a person or a company, which matters for videos about controversies. Terms: https://www.irasutoya.com/p/terms.html (read in December 2026, check them again).
- In a controversy, draw the facts and the people affected, never a caricature of a real person.

## Wrong for this style
Black contours, big anime eyes, drawn teeth or tongues in every mouth, long thin limbs, shaded or painterly skin, dark backgrounds, a different face shape for each person, twenty icons floating, a person mixed with one of Vecinos.

## Pieces
```python
ana = person("ana", 330, hair="bob", top="sweater", top_color="#e8808a", bottom="skirt")
leo = person("leo", 760, hair="short", top="suit", extras=("glasses",), turn=-0.5)
ana.feel("neutral").feel("surprised", at=s.T("bug")).pose("cheeks", at=s.T("bug"))
```
- `kind`: person cat dog rabbit bear fox robot. `age`: adult child elder baby. `woman=True` follows from most long hair.
- `hair`: short neat spiky boyish bob long hime ponytail twintails bun wolf curly quiff buzz bald none. `fringe`: parted straight zigzag swept side open lock.
- `top`: sweater tee shirt suit jacket hoodie coat dress none. `bottom`: trousers shorts skirt none. Every garment has its `_color`; `accent` is the tie or the inside.
- `extras`: glasses moustache beard cap beanie headphones bow earrings scarf backpack crown tie.
- `.pose(name)`: rest wave point point_up explain present think hips shrug cheer banzai stop phone offer thumb despair clasp cheeks crossed type guts peace double_peace hold punch cover. `held=laptop("l", 200)` puts a thing in the hands of `hold` and `offer`. `reach(x, y, "fist")` makes a new pose.
- `.feel(name)`: the 35 names are in `images/expressions.jpg`; also `.gaze(x, y)` and `.talk(start, end)`, as in `Painted`.
- Things for animals: ball yarn bone carrot bowl cup.
- Things: laptop monitor phone server gamepad console sheet folder parcel coin bill magnifier bulb trophy lock clock bug fire desk chair bench plant tree building cloud sun flower. All take `id, w`, and rest on their base at x, y. Screens take `screen=[elements]`.
- `title`, `bubble(kind="speech" | "thought" | "shout", tail=(x, y))`, `sparkles`, `petals`.
- A thing that is missing: draw it with the same rules (flat colour, rounded corners, one darker line of its own hue), two or three tones at most.

Look at `images/` before drawing. Complete scenes in `examples/gifs/`: `irasutoya_bug.py`, `_repo.py`, `_juego.py`, `_fiesta.py`; with animals on four legs, `_pelota.py`, `_gato.py`, `_conejo.py`, `_carrera.py`.
