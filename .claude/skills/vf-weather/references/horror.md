# Fog for terror

`weather("fog", "night")` alone is a sweet night: blue, with a moon and lamps. Terror is that same fog with four changes, all with ready pieces. Finished and seen: `examples/horror.py` (a wood and a hospital). Copy its functions `scary` and `stranger`.

```python
from vectorframes.faults import fault
from vectorframes.shaders import Shader, grade, vignette

def scary(elements, corners=0.85):
    return [Shader("dread", elements, grade(brightness=-0.13, contrast=1.12, saturation=0.5, tint="#0d1f24", mix=0.14)), vignette("corners", strength=corners)]

fog = weather("fog", "night", strength=1.0)
wood = scenery("forest", fog.light).stand(stranger(2.2, 3.5), 0.75, 7.4, tall=2.0).stand(ana.feel("scared").pose("clasp"), -0.35, 4.3, tall=1.5)
dark = fault("blackout", at=1.6, sparks=())
scene = Scene("wood", D, background="#000000", elements=scary(dark.over(wood, D, Camera(z=keys((0, 0), (D, 0.5, "smooth"))), weather=fog)))
```

1. **Less colour, not only less light**: `scary` takes half of the colour away and blackens the corners. Titles go outside it, after, or they turn grey too. In a white room use `corners=0.55`: more draws a ring on the wall.
2. **The lamp fails** (`blackout`, with `sparks=()` outdoors): an ordinary second first, then the dark. On the word.
3. **Somebody is there**: a plain dark outline at `z` 7 to 8, between two banks of fog (they are at 5.6, 9 and 19 m). It comes in slowly, 0.6 s after the dark, and its eyes 1.3 s later. Nobody announces it, and it does not move. At 11 m it is hardly a ghost; nearer than 5.6 the fog does not cover it and it is a black doll.
4. **The camera walks slowly** towards it, 0.1 m per second. A quick one is an action film.

- **In a room** the weather stays outside. The fog of a corridor is `mist` (`vectorframes.weather_snow`): one bank at y 1500 and another at 1800 with the wind the other way, in `things=` of the blackout so that they go dark with the room.
- **Places**: seen and good with these numbers: `forest`, `old-street`, `temple`, `train-station`, `hospital-reception`, `school-corridor`.
- **Sound**: `fog.sound(...)` and `dark.sound(...)`; the silence after the switches is the fright. Do not fill it.
- **For what**: horror games, cancelled or abandoned games, urban legends, a leak that nobody explains. With real victims, only the fog, without the figure.
- No jump scare with flashes: a screen that blinks can hurt people with epilepsy.
