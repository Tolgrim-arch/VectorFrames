# Snow, blizzard, fog, petals, autumn, aurora, rainbow, flood

The same three steps as the rain: `w = weather(kind, when)`, the place built with `w.light`, `*w.over(place, dur, camera)`. Or `*w.around(dur, *things, floor=1500)` over a flat scene, and `w.sound(design, start, dur)`.

| `kind` | What it does to the world | Only it understands | What it takes with `.take(el, at=)` |
|---|---|---|---|
| `"snow"` nieve | roofs, branches and floor are white with a thick edge, heaps at the sides, footprints of who stands there | `cover=` 0 to 1 (0: it falls and does not settle) | blows it away |
| `"blizzard"` ventisca | the same, and white wind that hides the distance | `cover=` | blows it away |
| `"fog"` niebla | banks at three depths, between the houses; far things disappear | | closes over it; `back=3.0` returns it |
| `"petals"` pétalos | trees in bloom, petals on the floor. Any light will do | `gusts=(1.5,)`, `bloom=False` | blows it away among petals |
| `"autumn"` otoño | green turns gold, orange and red; leaves in drifts | `gusts=(1.5,)` | blows it away among leaves |
| `"aurora"` | curtains of light over the stars. **Only at night** (by itself) | | nothing: it is light |
| `"rainbow"` arcoíris | an arch behind what is built, puddles, glints. **Never at night** | `at=0.5` it is drawn from that second | nothing |
| `"flood"` inundación | water with the place reflected in it, rings, foam, light rain; whoever stands there is wet up to it. It also enters rooms | `level=` metres, a number or an `Anim`; `color=`; `murky=` 0 to 1 | it falls in, splashes and floats; `x=` where it ends, `size=0.8` |

```python
w = weather("flood", "noon", level=keys((0, 0.1), (3.2, 0.5, "smooth"))).take(word, at=s.T("filtró"), x=640, size=0.8)      # word: a Group that stands still; do not add it again
servers = scenery("server-room", w.light).stand(ana, "rack", tall=1.4).afloat(duck("d"), 0.3, 2.45, 0.27)                    # afloat(element, x, z, metres tall)
scene.add(*w.over(servers, s.duration))
```

## What they mean in a story
Flood: a leak of data, debt that rises, too many notices. Snow: a project frozen, a hiring freeze. Blizzard: nobody sees where they go. Fog: what a company does not say, and `back=` when it is known. Autumn: a game that loses its players. Petals: a farewell, or a beginning. Aurora: wonder. Rainbow: after the storm, in the next scene.

## The pieces alone
- `vectorframes.seasons`, on any place before it is painted: `snowed(place, k)`, `autumn(place)`, `bloom(place)`, `fallen(place, "leaves", 170)`, `footprints(place)`, `misted(place, k)`.
- `vectorframes.weather_snow`: `snow(id)`, `snow_cap(id, w, x=, y=, at=)` snow that grows on a sign (y: its upper edge), `frost(id, at=)` ice from the corners of the picture, `mist(id, y=)`.
- `vectorframes.weather_leaves`: `flurry(id, kind="cherry"|"maple"|"ginkgo"|"oval"|"autumn")`, `whirl(id, x=, y=, at=, front=)` leaves around a figure (one with `front=False` behind it, one with `front=True` before it), `blown(el, at)`.
- `vectorframes.weather_sky`: `aurora(id)`, `rainbow(id, x, y, r, at=)`, `glitter(id)`.
- `vectorframes.weather_flood`: `tide(id, level)` for flat scenes, `dropped(el, at, surface)`, and what floats: `duck`, `crate`, `paper_boat`, `lifebuoy`.
- Water without a weather: `place.flood(0.4)` and `place.afloat(el, x, z, tall)`, in any place and light.

## Traps
- Water at `level` 1.0 covers who is 1.5 m tall up to the face. Look at the last second: 0.5 leaves hands and face dry.
- A word that floats hides what is behind it: send it with `x=`, away from the character, and put the duck nearer the camera (small z).
- `autumn` and `snow` change the place itself: build a new one for each scene.
- In a room snow, leaves and fog stay outside its windows; only the flood comes in.
- White letters disappear in snow, a blizzard and fog: a plate or a dark outline.

Finished, one scene for each: `examples/nature.py`.
