# Maps and globe

A flat map (`WorldMap`) and a ball (`Globe`) with the real outlines of every country, 5,000 cities and a camera that travels. See them: `python -m vectorframes preview examples/world.py --count 18`.

**What they are for.** Where something happened, how far it is, who else has it. If the viewer does not need the place to understand the sentence, leave the map out. The ball: "somewhere in the world", far flights, the whole planet. The map: one country, its neighbours, a journey, a comparison.

```python
from vectorframes import Globe, WorldMap
g = Globe("g", r=430).route(["Santiago", "Tokio"], at=s.T("vuelo"), dur=2.4)                    # it turns with the plane, on its own
m = WorldMap("m", view="América").country("Chile", at=s.T("Chile"), label=True).fly("Chile", dur=1.3)
return [m.element(s.duration)]                                                                  # one element; the scene can go on top of it
```
**Places by name**, in Spanish or English, with or without accents: countries (also `"JP"`, `"JPN"`), cities, regions ("Europa", "Caribe", "Oriente Medio", "Mediterráneo", "Pacífico"...), or `(longitude, latitude)`, longitude first. Two cities alike: `"Córdoba, España"`. A small town may be missing: give its coordinates, checked, and a `label`.
**Without `view`, the first picture shows every place you name.** Without `at`, each order starts when the one before ends. An error says which place, when, and what to write.

## Orders (the same in both; they chain)
- `fly(place, at, dur=1.2, zoom=None)`: the camera goes to a country, a city, a region or a list of places. In the map `zoom` multiplies what fits (1.5 closer, 0.7 further); in the ball 1 is all of it and 3, three times closer.
- `country(who, at, fill=, label=False, lift=12, step=0)`: it lights up and rises. `who`: a country, a list, or a group ("Unión Europea", "América Latina", "Mercosur", "África"). `label=True` its name, or your text. `step=0.05` one after another. Too small to be seen: a ring marks it.
- `data({"Chile": 19.6, "Perú": 34.2}, at, step=0.06, label=True, colors=(low, high))`: a colour for each figure. Say the unit and the source on screen or in the voice.
- `pin(place, at, label=True, kind="pin"|"dot", side=None)`: `label="Aquí nació Nintendo"`, `False` for none.
- `route([a, b, c], at, dur, vehicle="plane", how="arc", style="solid"|"dashed"|"dotted")`: `dur` for the whole journey. `vehicle`: plane, ship, car, train, `None`, or your own element that looks to the right.
  `how`: `"arc"` bends upwards; `"great"` the true shortest way; `"line"`; `"curve"` one soft line through every stop. Points `(lon, lat)` in the list bend the way without a mark: a ship needs them to go around land.
  `labels=` your names, `""` for none. `follow=True`: the camera goes with it (the ball does it by itself when the end is on the other side).
- `clear(at)`: takes every mark away. Any mark has `until=`.
- Ball only: `spin(60, at, dur)` turns on its axis; `fly("Japón", laps=1)` turns fast and stops there.
- `from vectorframes.geo import km`: `km("Santiago", "Tokio")` gives 17,230, a figure for the script.

## Look
- `colors=`: `"earth"` (ball), `"day"` (map), `"night"`, `"paper"`, or the colours of the video: `{"like": "night", "ocean": "#0b1020", "land": "#...", "accent": "#..."}`; also border, route, label, ink (the letters of the label).
- Map: `x y w h r` for a window with round corners, `grid=True`, `finish="gouache"` or `"cutout"` on the land. `scale=1.2`: larger pins, labels and lines. Ball: `r`, `tilt=-12`, `halo=None`.
- `projection="equal"` shows true sizes: use it for data and for comparing countries. The usual one (Mercator) enlarges what is near the poles: Greenland is not as large as Africa.
- One accent. What is not the subject stays in the colour of the land.

## Traps
- Marks appear where the camera is at that moment: `fly` first, pin after, unless both fit in the picture.
- The camera makes one movement at a time. Leave 0.6 s of stillness after each: that is when the map is read.
- Three or four labels at once. A route with more stops: `labels=` only on the ends.
- Captions go over the lower third: put the place above it with `y=`, or with a `view` box that has more sea below.
- A moving camera writes the land frame by frame (1 to 1.5 MB per second; still, nothing): travel, stop, and do not `spin` a whole scene slowly behind a text.
- Borders in dispute follow what most of the world recognises (Crimea in Ukraine, Western Sahara and Kosovo apart). If the video is about one of them, say who claims what; `docs/data/world.py` explains the choice. They are today's borders: do not use them for another century.
