# Lit places: vector or 3D?

December 2026. The user wants flat, warm places, vivid but not saturated, with shadows that are an opaque sky blue multiplied at low opacity and an edge that fades to red orange. The question was whether to draw them as vectors or
in 3D with shaders. One own scene (a console repair shop) was drawn in three ways with the same colours, the same character and the same brush: `examples/backgrounds/`.

![Plain 2D front, real 3D, vector from geometry](../images/backgrounds/techniques.jpg)

| | A. Plain 2D (`flat.py`) | B. Real 3D, WebGL (`solid.py`) | C. Vector from geometry (`study.py`) |
|---|---|---|---|
| Shadows | placed by hand, right for one arrangement | exact | exact, and equal to those of B |
| Depth | a front, like a stage | full | full |
| Camera | slides and zooms | goes round things, shadows and hidden sides follow | slides and zooms over a plate; a turn needs every frame drawn again |
| One still, 1080x1920, this machine without GPU | about 1.6 s | 0.6 to 0.7 s | about 2 s (once, if it is kept as a plate) |
| Works with the rest of the engine | yes | another renderer: WebGL inside the page, not yet tried in a HyperFrames render | yes: SVG, resvg preview, `draw`, finishes, props |

B and C differ by 2.4 % on average (mean absolute difference at a quarter of the size, mostly grain and wobble). **The look does not come from the technique. It comes from one sun, the colour of the shadow and the brush.**
Two independent calculations of the shadows agree, so either can check the other.

## Decision
**Describe a place once, in metres, as flat sheets with a colour. Paint it as vector (C) by default. Paint the same description in 3D (B) only for the shots where the camera goes round something.**
A is still right for title cards and diagrams.

## The recipe that worked
- Sun from a front corner, low enough for its shadows to cross two or three objects. Something out of the picture (the house next door, a branch) throws the large ones: that is what gives the references their drama.
- Shadow = multiply `#aecaf2`, then a coat of opaque `#6fa6dc` at 18 %. Multiplying alone turns cream walls grey; the coat makes them blue.
- Edge = ember `#f0946c` right at the border, blue from about 10 px inwards, a breath of peach outside. 16 px on walls, half on the floor, a third for the shadow of a character. On thin bars there is no edge: they would turn all orange.
- The four pictures of the user have no measurable warm band at their shadows. It is the user's own addition, read here as the edge of the shadows and not of the objects.
- The whole place goes through one dry brush (`Finish("gouache")` on a group). The character stays out of it and keeps its chalk. The rule "never a finish on a whole scene" keeps holding for scenes with characters and text inside the group.
- Measured (`python -m vectorframes reference`): the pictures of the user have a mean saturation of .31 to .46 and shadows that multiply by `#5a718f` to `#7596cc`; the study has .25 and lighter shadows, as asked ("low opacity"). There is room for more colour.
- Characters have no shadow inside. Outside there are three choices: their own silhouette thrown by the sun, only a patch under the feet, or nothing.

![Thrown, contact, none](../images/backgrounds/character_shadow.jpg)

## Plan
1. `vectorframes/places.py`: `Place`, the light and the edge out of `sunlight.py`, with moments of the day (noon, late afternoon, night with lamps) as one word.
2. Pieces in metres: house, shop, street, room, desk, tree, pots, pole and wires, machines. Every piece brings its shadow because it is geometry.
3. Characters and props of vector-irasutoya stand in a place with `place.stand(ana, x, z)`: size, shadow and what passes in front are solved. Today each copy that throws a shadow makes `draw` warn about "the same person"; the copies must not count.
4. The plate: what does not move is painted once and kept as a PNG, so that a still camera costs nothing per frame. Moving shadows go on top.
5. A place in the storyboard and in vf-illustration, with a page of its own, and a first set of five for the videos of the channel: shop, room of a player, office of a studio, street at night, server room.
6. Last, and only if a video asks for it: the 3D painter inside HyperFrames for turning shots.
