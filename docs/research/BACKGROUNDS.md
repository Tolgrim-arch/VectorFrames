# Lit places: vector or 3D?

December 2026. The user wants flat, warm places, vivid but not saturated, with shadows that are an opaque sky blue multiplied at low opacity and an edge that fades to red orange. The question was whether to draw them as vectors or
in 3D with shaders. One own scene (a console repair shop) was drawn in three ways with the same colours, the same character and the same brush: `examples/backgrounds/`.

![Plain 2D front, real 3D, vector from geometry](../images/backgrounds/techniques.jpg)

| | A. Plain 2D (`flat.py`) | B. Real 3D, WebGL (`solid.py`) | C. Vector from geometry (`study.py`) |
|---|---|---|---|
| Shadows | placed by hand, right for one arrangement | exact | exact, and equal to those of B |
| Depth | a front, like a stage | full | full |
| Camera | slides and zooms | goes round things, shadows and hidden sides follow | slides and zooms over a plate; a turn needs every frame drawn again |
| What hides what | by the order of the file | solved for each pixel | by the order of the file: a pole passed in front of the plants |
| One still, 1080x1920, this machine without GPU | about 1.6 s | 0.6 to 0.7 s | about 2 s |
| In a video | yes | yes: 90 frames of a walking camera rendered by HyperFrames in 152 s, 1.7 s each (`clip.py`) | yes |
| Leaves the engine as | SVG, PNG | PNG, video | SVG, PNG |

With the same brush B and C are nearly the same picture. **The look does not come from the technique. It comes from one sun, the colour of the shadow and the brush.** Two independent calculations of the shadows agree, so either can check the other.

## Decision
**Describe a place once, in metres, as flat sheets with a colour: that is all the work, and it is the same for B and C. Paint it in 3D (B) in videos. Paint it as vector (C) when an SVG is asked for, or a still on a machine without a browser.**
The first round preferred C, because B had not been tried inside a video and its edges waved too much. The user liked both, accepts B if the handmade edge is small and subtle like a crayon, finds C a little faulty, and put A behind the two. Both objections to B are now solved.
Drawing A by hand is still right for title cards and diagrams.

## The recipe that worked
- Sun from a front corner, low enough for its shadows to cross two or three objects. Something out of the picture (the house next door, a branch) throws the large ones: that is what gives the references their drama.
- Shadow = multiply `#aecaf2`, then a coat of opaque `#6fa6dc` at 18 %. Multiplying alone turns cream walls grey; the coat makes them blue.
- Edge = ember `#f0946c` right at the border, blue from about 10 px inwards, a breath of peach outside. 16 px on walls, half on the floor, a third for the shadow of a character. In 3D a wide soft edge reads as dirt: it is as thin as in vector. On thin bars there is no edge: they would turn all orange.
- The four pictures of the user have no measurable warm band at their shadows. It is the user's own addition, read here as the edge of the shadows and not of the objects.
- The brush is a **small crayon**: the outline trembles under 2 px every 4 px, over a fine grain without direction. Waves of 5 px every 13 were rejected ("very large, not subtle at all"), and so were slanted wax marks over everything ("ugly"; the vector one is "subtle and clean"). The 3D painter now computes the same formula as the finish: change both together. In vector it is `Finish("crayon")` on one group with the whole place.
- In 3D the crayon travels with the front of the house. Fixed to the screen it looks like a dirty glass when the camera moves.
- The character stays out of that group and keeps its own chalk, which is of the same size.
- Measured (`python -m vectorframes reference`): the pictures of the user have a mean saturation of .31 to .46 and shadows that multiply by `#5a718f` to `#7596cc`; the study has .25 and lighter shadows, as asked ("low opacity"). There is room for more colour.
- Characters have no shadow inside, and **throw their own silhouette** on the place. The patch under the feet was discarded by the user.

![Thrown, contact, none](../images/backgrounds/character_shadow.jpg)

## What was built
- `vectorframes/places.py`: `Place`, `Light` and the five moments, `Camera`, the vector painter and `element()`, which is 3D in a video. `places_gl.js`: the 3D painter. `place_pieces.py`: the pieces in metres. `placeview.py` and `python -m vectorframes place`: the five moments of a place in seconds, painted by the browser.
- `vectorframes/scenery/`: the ready places. Console shop and noodle stall. **Each place exists in five moments, dawn, morning, noon, afternoon and night**: the user made it the norm.
- `place.stand(who, x, z)`: size, light, thrown shadow, what passes in front, and feet that stay on the ground while the camera walks.
- The skill `vf-places` says how to make others, and `examples/place_starter.py` is the smallest one.
- The new 3D painter was compared with the approved picture, pixel by pixel: mean difference 0.5 of 255.
Next places for the channel: room of a player, office of a studio, street at night, server room.

The files of the comparison (`examples/backgrounds/` in the table) were removed when this was built; they are in commit 1a4084c.
