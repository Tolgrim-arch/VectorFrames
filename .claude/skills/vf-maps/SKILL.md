---
name: vf-maps
description: Contains the animated globe and maps (Globo Terráqueo, Mapa Animado), ready to use, with real countries, borders and 5,000 cities by name. Six animations - Vuelo por el Globo (a plane flies around the Earth between two cities), Giro al Lugar (the globe spins, stops on a place and drops a pin), Zoom al País (the camera flies from the world to a country that lights up), Ruta con Paradas (a train, car or plane travels through several cities), Travesía en Barco (a ship sails around the coasts), Mapa de Datos (countries coloured by a figure). Use whenever the user names one of them, or asks for a map, a globe, a country, a city, a trip, a route, a distance or a comparison of countries ("utiliza Zoom al País para mostrar México", "que un avión vaya de Lima a Madrid"), in a video, a GIF or an animated SVG. Never draw a country by hand.
---

# Maps and globe

They exist, drawn and animated, with real outlines. You give a place by its name and a second.

| The user says | Class | What happens |
|---|---|---|
| **Vuelo por el Globo** | `Globe` | a plane goes from one city to another and the ball turns with it |
| **Giro al Lugar** | `Globe` | the ball spins fast, stops on a place, comes closer; a pin falls |
| **Zoom al País** | `WorldMap` | from a continent to one country, which lights up with its name |
| **Ruta con Paradas** | `WorldMap` | a vehicle draws a journey through several cities |
| **Travesía en Barco** | `WorldMap` | a ship sails around land, not across it |
| **Mapa de Datos** | `WorldMap` | each country takes a colour and shows its figure |
| **Globo Terráqueo**, globe | `Globe` | any of the orders below, on the ball |
| **Mapa Animado**, map | `WorldMap` | any of the orders below, flat |

Their pictures, with these names: README.md, "Maps and globe". If only the content was asked for: far or "somewhere in the world", the ball; one country, a journey or a comparison, the map. If the viewer understands the sentence without the place, no map.

## The six, ready to copy
A complete file. Change places, colours and seconds; keep only what you need:
```python
from vectorframes import Composition, Globe, Scene, WorldMap

D = 4.0
vuelo_por_el_globo = Globe("fly").route(["Santiago", "Tokio"], at=0.4, dur=2.6)
giro_al_lugar = Globe("spin", view="África", colors="night").fly("Japón", at=0.3, dur=1.9, zoom=2.4, laps=1).country("Japón", at=2.1).pin("Kioto", at=2.4)
zoom_al_pais = WorldMap("zoom", view="América").country("Chile", at=0.4, label=True).fly("Chile", at=1.2, dur=1.3)
ruta_con_paradas = WorldMap("trip", colors="paper").route(["Lisboa", "Madrid", "París", "Berlín"], at=0.3, dur=3.2, vehicle="train", how="curve", style="dashed")
travesia_en_barco = WorldMap("sail", colors="earth").route(["Cádiz, España", (-13, 30), (-17, 25), (-42, 17), "Santo Domingo"], at=0.3, dur=3, vehicle="ship", how="curve", style="dotted", pause=0)
mapa_de_datos = WorldMap("data", view="América del Sur", projection="equal").data({"Brasil": 8.5, "Argentina": 2.8, "Perú": 1.3}, at=0.4, step=0.3, label=True)

composition = Composition(scenes=[Scene("s", D, background="#101b33", elements=[zoom_al_pais.element(D)])])      # one of the six
```
`python -m vectorframes gif file.py` makes the GIF, `draw file.py` the animated SVG. In a video the same lines go in a scene of video.py, with `at=s.T("word")` and `s.duration`. With titles and finished: `examples/world.py`.

**Places** in Spanish or English, with or without accents: countries (also `"JP"`), cities, regions ("Europa", "Caribe", "Oriente Medio", "Pacífico"...), or `(longitude, latitude)`, longitude first. Two cities alike: `"Córdoba, España"`. A small town may be missing: give its coordinates, checked, and a `label`.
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
