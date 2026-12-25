---
name: vf-illustration
description: Use whenever something has to be drawn well - an SVG, an illustration, a character, animal, object, landscape, interior, building, logo or diagram, still or animated - on its own or inside a VectorFrames video. How to construct it from shapes, light and value, which ready pieces exist (characters with faces, perspective, trees, charts, particles, real SVG logos), and how to judge and correct the drawing. Produces an .svg and .png, or pieces for look.py.
---

# Illustration

A drawing is good when its silhouette is recognised, its values separate, its light is one, and its detail is where the story is. Decoration does not repair any of the four.

If the user names a style ("estilo Vecinos", "vector-irasutoya"), read it first: `python -m vectorframes styles <name>`.

## Asked only for a picture or an animated SVG
No video project is needed. `python -m vectorframes gif --help` prints a complete file to begin from. Write one and draw it:
```python
from vectorframes.svgfile import illustration          # illustration(*elements, width=1080, height=1350, background=, duration=)
composition = illustration(sky, tree("oak", x=300, y=1100), ana, duration=4)     # a person is drawn for `duration`; ana.element(4) is the same
```
```
python -m vectorframes gif picture.py                   # an animated GIF and _moments.png, that you open; it says if the loop jumps, if a head is cut or if it is heavy
python -m vectorframes draw picture.py --of ana         # picture.svg (animated if anything moves), picture.png, picture_study.png
```
`--at 2` chooses the moment of the PNG, `--still` a motionless SVG, `--transparent` no background. The animated SVG plays in any browser and inside `<img>`, without scripts. Text in an SVG uses the fonts of whoever opens it.
Complete examples: `examples/illustrations/valley.py` (landscape), `night_shift.py` (interior with one light), `night_market.py` (painted people, handmade finish on some things), `neighbours.py` (eight bodies, eight faces) and, moving, `examples/gifs/irasutoya_ramen.py` (somebody who eats).
In a video, the same functions go in look.py, and `look` and `boards` render them.

## The order of a drawing
1. **What it says**, in one sentence with a verb. "She finds out that the server was hers", not "a girl and a server". Whatever does not serve the sentence is left out or goes quiet.
2. **Reference in words.** Before drawing a real thing, list the 3 to 5 traits that make it that thing and no other (a heron: S neck, dagger beak, legs longer than the body). Exaggerate those; simplify the rest.
3. **Three values first.** Assign light, middle and dark to background, setting and subject, before any hue. The subject sits on the greatest contrast.
4. **Big shapes**: 60 % one dominant mass, 30 % secondary, 10 % small. Never three equal sizes, never everything centred and symmetrical.
5. **Silhouette** of each important thing: arms away from the body, gaps between parts, one side straight and the other curved.
6. **Light**: one `sun` angle for the whole picture. Then contact shadows; then, only where it matters, rim or gleam.
7. **Detail** in the place where the eye must go. A tenth of the surface holds most of it.
8. **Look at it and correct it** (below). The first version is a draft, always.

## References
Read the tool list always; the rest when the drawing has it.
- `references/toolkit.md`: every function, with its arguments.
- `references/figures.md`: people, faces, hands, animals.
- `references/places-and-things.md`: nature, buildings, interiors, vehicles, machines, food, effects.
- `references/light-and-colour.md`: palettes, shadow, materials, atmosphere, night.
- `references/moving.md`: animating a drawing so that it lives.
- Giant hands, and a giant pencil, eraser, magnet and magnifying glass: another skill, `vf-giant-props`.
- **Backgrounds and places with real light** (a shop, a street, a stall, at any hour), with a character in them: another skill, `vf-places`. Look there before drawing a setting.
- Maps, countries, journeys and a globe: another skill, `vf-maps`.
- Ready movement, 3D camera, shaders, bones and deformation, lines by hand, tricks: another skill, `vf-motion-fx`.
- Shapes and things with eyes and brows, that float or walk (a carrot, a bag, a product, a logo): another skill, `vf-shapeguys`.
- Lines of time, histories in dates, periods: another skill, `vf-timelines`.

## Judge it: open `_study.png`
- **Grey**: does the subject separate from what is behind it? If not, change values, not hues.
- **Squint**: is there one centre? Two equal blots compete: make one smaller, or quieter.
- **Phone thumbnail**: is it understood at 120 px? If not, it is too far away or has too many things.
- **Silhouette**: would a stranger name it? If not, change the outline or the pose; inner detail does not count.
- **Moments**: is every one of them a good picture, with nothing cut, crossed or floating?
Name the worst defect, correct it, draw again. Two or three rounds are normal; stop when the remaining defects would not be noticed by someone who has not made it.

## What gives a machine away
Circles on sticks for trees and heads on sausages. The same radius on every corner. A black or grey shadow. Gradients in place of planes. Things floating without contact. Limbs that end in balls. Every eye looking at the camera. Icons for ideas (bulb, gear, rocket, robot for AI, shield): draw
the thing that happens instead. Perfect symmetry. Equal spacing between trees, windows lit in a pattern, clouds of one size. Stars and sparkles because the space was empty.
If a ready piece is what everybody will see, change it: another build, another seed, a prop, a pose of your own. Two characters differ in outline, not only in colour.
