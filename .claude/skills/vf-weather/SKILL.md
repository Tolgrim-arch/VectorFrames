---
name: vf-weather
description: Contains the weather (Efectos Climáticos), ready to use over any lit 3D place, room or flat scene of a video - rain (lluvia), a storm with bolts and thunder (tormenta, rayos), a tornado that tears words off, a day of heat (calor), a sandstorm (tormenta de arena), snow (nieve), a blizzard (ventisca), fog (niebla), cherry petals (pétalos), autumn leaves (otoño), an aurora, a rainbow (arcoíris), a flood where things float (inundación) - each with its own light at every hour, what it does to the floor, and sound. Use whenever the user names one of them, when a scene happens outdoors with weather or in a desert, or when a story needs a mood that weather gives (a crisis as a storm, a leak of data as a flood, a frozen project as snow, terror as fog at night). Never draw rain, snow, water, bolts or clouds by hand.
---

# The weather

It exists: the light, the sky, what falls, what it does to the floor, and what it sounds like. You say which weather and at what hour.

| The user says | `kind` | What is seen | What is heard |
|---|---|---|---|
| **lluvia**, día de lluvia | `"rain"` | three depths of rain, drops that burst, puddles, grey sky, lamps on | rain |
| **tormenta**, truenos, rayos | `"storm"` | heavy rain, a deck of clouds, bolts that light everything | rain, wind, a thunder for each bolt |
| **tornado** | `"tornado"` | a funnel that turns and walks, dust, things that fly around it | a deep roar |
| **día caluroso**, calor | `"heat"` | a great sun, bleached colours, air that boils | cicadas; crickets at night |
| **tormenta de arena** | `"sandstorm"` | sand along the ground and in the air, a wall of dust behind | wind with sand |
| **nieve**, **ventisca** | `"snow"`, `"blizzard"` | roofs, trees and floor turn white, footprints; wind that hides the distance | a hush; a howl |
| **niebla** | `"fog"` | banks of fog between the houses | low wind |
| **pétalos**, **otoño** | `"petals"`, `"autumn"` | trees change, petals or leaves in the air and on the floor | a breeze; dry leaves |
| **aurora**, **arcoíris** | `"aurora"`, `"rainbow"` | light in the sky | a shimmer; birds |
| **inundación** | `"flood"` | water that rises and reflects the place; characters are wet, things float | water, a splash |

The last five rows: read `references/nature.md` for what each one takes and understands (`level=`, `gusts=`, `cover=`...).

The desert is a place: `scenery("desert", ...)` and `scenery("desert-road", ...)`, in any weather, also without one.

## Ready to copy
```python
from vectorframes import Composition, Scene, Text
from vectorframes.irasuto import Irasuto
from vectorframes.scenery import scenery
from vectorframes.weather import weather

D = 4.0
ana = Irasuto("ana", hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk").feel("worried")
storm = weather("storm", "afternoon", strikes=(1.2, 3.0))                    # 1. the weather, with the hour and the seconds of its bolts
stall = scenery("noodle-stall", storm.light).stand(ana, "guest", tall=1.5)   # 2. the place, built with THE LIGHT OF THE WEATHER
composition = Composition(scenes=[Scene("s", D, background="#000000", elements=[*storm.over(stall, D), Text("t", text="Se cayó", x=540, y=300, size=120)])])   # 3. over()
```
- **A lit place**: `*w.over(place, dur, camera)` gives all the elements, the place too. In a room or a train the weather stays outside its windows, and the lamps are on.
- **A flat scene**: `*w.around(dur, hills, house, hero, floor=1500)`. The sky goes behind your things and the weather in front. `floor`: the y where the ground begins to be wet.
- **Sound**, in sound_design.py: `w.sound(design, s.start, s.duration)`. Rain, wind and one thunder for each bolt, 0.16 s after it; in a room it is heard through the walls. `gain=` moves all of it. The voice pushes it down by itself.
- **See it** without a video: `python -m vectorframes place noodle-stall --weather storm --moment tarde --at 1.23` (1.2 is the bolt).

## What you choose
- `weather(kind, when, strength=, wind=, strikes=, seed=)`. `when`: dawn, morning, noon, afternoon, night, or in Spanish. `strength`: 0.25 light, 0.6 normal, 1 all of it. `wind`: negative blows to the left; for rain 0.16 is a breeze and 0.5 a gale.
- `strikes=(1.2, 4.1)`: seconds inside the scene, **on the word** (`s.T("cayó")`), at least 1 s apart. The code refuses closer ones: a screen that blinks can hurt people with epilepsy. One or two bolts in a scene; the third does not surprise anybody.
- **The tornado takes things**: `weather("tornado", "tarde").take(word, at=1.5, dur=2.4)`. The word trembles, is torn off, goes around the funnel and disappears in the cloud. Do not add it to the scene again. What moves by itself goes first in a `Group` that stands still.
- `over(..., water=0)`: no puddles. They look for floor under the open sky; a covered place has none.

## The pieces alone
In `vectorframes.weather`: `rain(id, strength=, wind=, at=, until=, depths=("far", "mid"))` (`at` and `until`: it begins, it stops), `splashes(id, floor=(1380, 1900))` or `line=((x, y), (x, y))` on a roof or an umbrella,
`glass_rain(id, w, h)` drops that run down a window or the lens, `storm_clouds(id, depth=)`, `lightning(id, at, top=(x, y), hit=(x, y))`, `Flash((1.2,)).value(t)` for a light of your own.
In `vectorframes.weather_dry`: `Tornado(id, x, y, height=)` with `.take(...)` and `.element(dur)`, `sun(id, x, y, r)`, `heat_waves`, `mirage(id, x, y)` false water on a road, `sandstorm(id, strength=)`, `tumbleweed(id, at, dur, y=)`.
In `vectorframes.weather_sound`: `rain_bed(dur)`, `wind_bed(dur, roar=, sand=)`, `heat_bed(dur, night=)`, `thunder(near=)`, for `design.track(t, lambda: thunder())`.

## When to use it
- It has to mean something: the storm arrives **with** the bad news, the sun after it. Weather in every scene is wallpaper.
- It is also a picture of an idea: layoffs that a tornado takes one by one, a price that evaporates, a company in a desert, a leak that is rain inside an office.
- Contrast works: the same place with the same camera, clear and then under the storm. Cut on the bolt.
- With a voice over it: `strength` 0.6 or less, and the sound does the rest.

## Traps
- `scenery(name, "night")` and then `storm.over(...)`: refused, because sun and shadow would be those of a clear day. Give it `storm.light`.
- Letters over rain or sand need a plate or a dark, thick outline. The sky of the storm lights up: white letters disappear for a tenth of a second.
- Judge the bolt at its second (`--at`), and one frame between bolts too.
- The tornado and the sun take the upper half: titles go below them, or are taken by the tornado.
- The camera may walk as in any place; the bolts, clouds and funnel follow its turn.
- Do not put two weathers in one scene. For a change, cut or dissolve between two scenes of the same place.
- You cannot listen: do not say that it sounds good. `design.export` works, and levels are measured (rain about -27 LUFS, thunder -11 at its peak).

**Terror**, suspense, an abandoned place: the fog at night with less light and colour, a lamp that fails and somebody who was not there. Read `references/horror.md`.

Finished, one scene for each: `examples/weather.py` and `examples/nature.py`.
