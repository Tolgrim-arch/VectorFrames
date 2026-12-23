# Shaders: light, lens and surface

```python
from vectorframes import Shader
from vectorframes.shaders import Blend, Matte, Shine, bloom, chroma, echo, flicker, glitch, neon, vignette

sign = Shader("sign", [tube, word], neon("#ff4fd8", power=flicker(0.2)), x=540, y=700)    # effects in order, each over the previous one
logo = Shine("logo", [mark], at=1.2)
scene elements: [wall, sign, Blend("light", [other_sign], "screen"), vignette("vig")]
```
Every effect with its arguments: `python -m vectorframes moves shaders`. Numbers can be `Anim`s: `bloom(keys((0, 0), (0.6, 1.6, "out"), (1.4, 0.4)))`.

| For | Effects |
|---|---|
| Light | `bloom glow neon relief`, `flicker` (its power), `Shine`, `leak`, `vignette` |
| A lens, speed | `focus chroma motion_blur zoom_blur echo` |
| A signal that fails | `glitch vhs scanlines film` |
| Matter | `water heat goo dissolve` |
| Volume | `extrude shadow outline relief` |
| Colour | `grade duotone posterize` |
| Combining | `Matte` (only seen where another thing is), `Blend` ("screen" for light, "multiply" for ink), `delayed` (a copy that arrives later) |
| Time | `retimed` (a copy that is frozen, slower or backwards, a character too), `stepped` (held drawings, as paper moved by hand) |
| Only lines | `contour` |

## Recipes
- **A still, or slow motion**: `retimed(dog, lambda t: 0.4)`, `retimed(dog, lambda t: t / 4)`. Eight drawings per second: `stepped(dog, 8)`.
- **Line art, or a tube of anything**: `Shader("s", [dog], contour("#ffffff", 7), neon("#ff5fb0"))`. Without `neon`, a sketch.
- **Neon sign**: dark wall, `neon(power=flicker(0.2))`, a radial gradient behind with the same `flicker` as opacity, and a second colour inside a `Blend(..., "screen")`: two lights that touch add up; without it one covers the other in grey.
- **Blow**: `chroma(keys((0, 0), (t, 0), (t + 0.02, 18), (t + 0.35, 0, "out")))` over the whole group, `flash`, `cam.shake`.
- **Picture inside letters**: `Matte("m", [picture], Text(...))`; the picture and the letters can both move.
- **Soft reveal**: `Matte("m", [drawing], Rect(..., x=keys(...), blur=40))`.
- **Sticker**: `Shader("s", [cat], outline("#ffffff", 14), shadow(0, 16, 12))`.
- **Memory**: `grade(saturation=0.2)`, `film(0.25)`, `vignette`, and one `leak`.
- **Speed**: `motion_blur(x=anim)` with the same `Anim` that moves the thing, or `animate(..., blur=0.6)`; trails with character: `echo`.
- **Out of the lamp**: `bloom` on what shines and nothing on the rest; that contrast is the light.

## Rules
- **Group what goes together** and use one `Shader`: the browser computes each one over its whole area, in every frame.
- Effects see only their children, with their real edges. The background is not affected.
- `glitch` on small things: `amount` a quarter of their width.
- `goo` for simple shapes, never for text.
- Text under 60 px with `chroma`, `water` or `glitch` is not read: put them on the title and leave the caption clean.
- `finish=` (gouache, chalk, paper...) is the surface of a whole style; do not put it under a `Shader` with `relief` or `water`.
