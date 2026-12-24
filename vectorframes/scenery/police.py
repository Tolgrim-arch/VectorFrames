"""A police station, outside and inside. Own design: さくら警察署 is "Sakura police station"."""

from __future__ import annotations

from vectorframes.colour import shadow
from vectorframes.places import Light, Place, star
from vectorframes.scenery.shops import CLOUDS, branch, pavement
from vectorframes.scenery.temple import GREENS

WOOD, DARK, CREAM, CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, WHITE, STEEL = "#c58a5c", "#80594e", "#fbf0d8", "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#f3f1ec", "#b9c3cf"


def police_station(light: str | Light = "morning") -> Place:
    Z = 9.0
    p = Place(light, horizon=1150, eye=1.55, turn=-4, lens=1.16, focus=(-1.0, 2.6, Z), seed=131)
    p.spots = {"pavement": (-0.55, 5.0), "door": (-1.05, 7.5), "guard": (-2.35, 7.7)}
    pavement(p, 4.2, Z + 0.1, "#ddd6cd", tactile=False)
    p.building(-9.4, Z + 3, 5.0, 11, 5, "#dcc3ad", 5, 3, 0.5, awake=0.5, casts=False)
    p.building(5.8, Z + 3.4, 5.4, 9, 5, "#d3cfd0", 4, 3, 0.5, awake=0.5, casts=False)
    p.crown(3.2, 4.0, 17, 6, 6, GREENS, 4, takes=False, casts=False)
    cx, w, h = -1.2, 7.2, 7.0
    a, b = -w / 2, w / 2
    wall, base = "#e6ddd0", "#9aa6b4"
    left, door, right = (a + 0.5, 0.95, -1.35, 2.5), (-0.95, 0.12, 0.95, 2.6), (1.35, 0.95, b - 0.5, 2.5)
    rows = []
    for j in range(2):
        y = 3.75 + j * 1.6
        rows.append((p.front(a, y - 0.22, b, y - 0.12, 0), shadow(wall, 0.25)))
        for i in range(5):
            if (i, j) == (2, 1):
                continue                                                          # the star goes there
            x0 = a + 0.42 + i * 1.32
            on = (1, 0, 1, 1, 0, 0, 1, 1, 0, 1)[i + 5 * j]
            rows += [(p.front(x0 - 0.05, y - 0.05, x0 + 1.05, y + 1.05, 0), WHITE), (p.front(x0, y, x0 + 1.0, y + 1.0, 0), p.glow("#7f98b0", "#ffd98c", on)), ([(x0 + 0.12, y, 0), (x0 + 0.34, y, 0), (x0 + 0.66, y + 1.0, 0), (x0 + 0.44, y + 1.0, 0)], p.glow("#a9bfd0", "#ffe6b0", on)), (p.front(x0 + 0.48, y, x0 + 0.52, y + 1.0, 0), WHITE)]
    with p.at(cx, Z):
        p.facade(0, 0, w, h, wall, (left, door, right), 3.4, 2.8, "#e9e2d0", "#cfc6b8", d=5, marks=[(p.front(a, 0, b, 0.95, 0), base), *((p.front(a, 0.3 * k, b, 0.3 * k + 0.015, 0), shadow(base, 0.25)) for k in range(1, 4)), *rows])
        with p.awake():
            p.counter(0.2, 1.7, 3.0, 1.0, 0.5, WOOD, WHITE)
            p.whiteboard(-2.2, 3.3, 1.4, 0.9, "case", y=1.2)
            p.frame(2.3, 3.3, 1.2, 0.9, "map", y=1.2)
            p.lockers(-2.4, 2.8, 3)
            p.box(-0.9, 2.1, 3.3, 1.9, 0.36, 0.05, INDIGO, marks=p.write("受付", 0.05, 2.17, 3.3, 0.22, CREAM))
        for q in (left, right):
            p.pane((q[0] + q[2]) / 2, 0, q[2] - q[0], q[3] - q[1], 2, 1, WHITE, 0.06, y=q[1], sill=True)
        p.pane(0, 0, 1.9, 2.48, 2, 1, "#6d7f8d", 0.07, y=0.12)
        for k in range(2):
            p.box(-1.7 + 0.25 * k, 0, -0.95 + 0.42 * k, 3.4 - 0.5 * k, 0.06 * (k + 1), 0.95 - 0.42 * k, "#cfc6bb", top="#e3dbcf")
        # the canopy, the name, the star, the red lamp of every station
        p.box(-1.9, 2.78, -1.2, 3.8, 0.24, 1.2, INDIGO, side=shadow(INDIGO, 0.12), top="#6f88b8")
        p.sign(0.0, -1.1, 3.0, 0.56, "さくら警察署", INDIGO, CREAM, 0.1, y=3.04, border=CREAM)
        p.add((star(0, 5.95, -0.08, 0.62), p.glow(BUTTER, "#ffd070")), marks=[(star(0, 5.95, -0.08, 0.36), p.glow("#f7dc96", "#ffe9ae"))])
        p.drum(-1.45, 2.42, -0.75, 0.13, 0.26, p.glow(CORAL, "#ff7a63"), n=14, bands=((0, 0.1, INK), (0.9, 1, INK)))
        p.drum(1.45, 2.42, -0.75, 0.13, 0.26, p.glow(CORAL, "#ff7a63"), n=14, bands=((0, 0.1, INK), (0.9, 1, INK)))
        p.box(a - 0.1, h, -0.1, w + 0.2, 0.2, 5, "#cfc6b8")
        p.box(1.7, h + 0.2, 1.2, 0.07, 2.6, 0.07, STEEL)
        for y in (1.2, 1.7, 2.2):
            p.box(1.3, h + 0.2 + y, 1.2, 0.86, 0.05, 0.05, STEEL)
    # the board of notices, the patrol car, a bicycle, cones, hedges
    with p.at(-3.95, 7.6):
        for x in (-0.55, 0.5):
            p.box(x, 0, 0, 0.06, 1.75, 0.06, STEEL)
        p.box(-0.62, 0.85, -0.03, 1.24, 0.95, 0.06, STEEL, marks=[(p.front(-0.57, 0.9, 0.57, 1.75, -0.03), "#7f9f8a"), (p.front(-0.5, 1.1, -0.12, 1.65, -0.03), CREAM), (p.front(-0.44, 1.25, -0.18, 1.5, -0.03), "#a9c6e0"), (p.front(0.0, 1.0, 0.48, 1.6, -0.03), "#f7e3b0"), *p.write("交通安全", 0.24, 1.44, -0.03, 0.1, CORAL, wide=0.42), *((p.front(0.06, 1.32 - 0.08 * k, 0.4 - 0.05 * k, 1.35 - 0.08 * k, -0.03), INK) for k in range(3))])
    p.patrol_car(1.35, 6.9)
    p.cone(-2.1, 6.1)
    p.cone(1.5, 5.8)
    p.bicycle(-3.35, 6.35, WHITE)
    for x in (-4.0, 1.35):
        p.hedge(x, Z - 0.6, 1.8, 0.6, 0.42)
    p.lamp(cx, 2.65, Z - 0.9, "#ffe6b8", reach=5.0, power=1.0, aim=(0, -0.8, -0.5), shadows=False)
    p.lamp(1.4, 3.6, 5.6, "#ffd9a0", reach=5.0, power=0.85, aim=(0, -0.9, 0.35), shadows=False)
    p.lamp(-2.8, 2.6, 7.4, "#ff9a80", reach=3.0, power=0.6, aim=(0, -0.8, -0.5), shadows=False)
    p.lamp(0.0, 3.8, 4.0, "#ffd9a0", reach=4.8, power=0.6, aim=(0, -1, 0.3))
    branch(p)
    p.clouds = CLOUDS
    return p


def police_inside(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=850, eye=1.52, turn=-5, lens=0.92, focus=(0, 1.2, 3.8), seed=133, window="left", awake=0.5)
    p.spots = {"officer": (-0.62, 3.75, 0.14), "visitor": (1.0, 2.85), "board": (0.35, 4.6)}
    a, b, d, h = -2.2, 2.3, 5.4, 2.9
    with p.at(a, 1.2, turn=-90):
        p.add((p.lay(-3, 0, 8, 12, -0.1), "#c9bfb8"), casts=False, takes=False)
        p.add((p.front(-3, -0.1, 8, 7, 8.5), "#e2c3a4"), marks=[(p.front(-2.4 + i * 1.5, 1.0 + j * 2, -1.5 + i * 1.5, 2.2 + j * 2, 8.5), p.glow("#7f9fb8", "#ffd48a", (i + j) % 2)) for i in range(7) for j in range(3)], casts=False, takes=False)
        p.crown(3.4, 1.8, 5.0, 3.4, 2.8, GREENS, 5, takes=False, casts=False)
    blue = "#8ba0bd"
    p.room(a, b, d, h, "tiles", "#ece3cf", "#e3ddce", left=[(1.5, 1.0, 3.5, 2.35)], low=(1.0, blue), over=[(p.lay(a, z, b, z + 0.02, h), "#cfc8b8") for z in (1.2, 2.4, 3.6, 4.8)])
    p.pane(a + 0.02, 2.5, 2.0, 1.35, 2, 1, WHITE, 0.06, False, y=1.0, turn=-90)
    # at the back: the city, the case with its red thread, the cell
    p.frame(-1.45, d - 0.02, 1.15, 0.9, "map", y=1.3)
    p.whiteboard(0.05, d - 0.05, 1.5, 1.0, "case", y=1.2)
    p.lockers(-1.5, d - 0.44, 3, 1.05, 0.42, "#8fa3b3")
    p.goods(-2.02, -1.0, 1.05, 0.22, d - 0.25, "boxes", ("#d9b283", "#c99a68", CREAM))
    p.add((p.front(1.05, 0, b, 2.35, d - 0.01), "#6d7796"), casts=False)
    p.bars(1.68, d - 0.12, 1.25, 2.3)
    p.box(1.0, 2.33, d - 0.16, 1.3, 0.12, 0.16, blue)
    p.sign(1.66, d - 0.16, 0.9, 0.24, "留置場", INK, y=2.5, lit=False, d=0.05)
    # desks where they write, with their screens and lamps
    p.desk(-1.3, 4.1, 1.35, 0.6, 0.74, WOOD)
    p.screen(-1.55, 4.3, 0.5, 0.32, "map", y=0.74)
    p.desk_lamp(-0.86, 4.3, TEAL, 1.6, y=0.74)
    p.crate(-1.05, 4.2, 0.26, 0.2, 0.2, "#d9b283", "証拠", y=0.74)
    # the counter where one speaks with them
    p.counter(-0.75, 2.55, 2.6, 1.04, 0.5, "#8fa3bd", "#e0bd8c", 0, INK)
    p.add((p.front(-2.05, 0.14, 0.55, 0.2, 2.548), CREAM), casts=False)
    p.add((star(-0.75, 0.56, 2.547, 0.27), BUTTER), marks=[(star(-0.75, 0.56, 2.547, 0.15), "#f7dc96")], casts=False)
    p.box(-1.62, 1.04, 2.68, 0.52, 0.2, 0.03, INDIGO, marks=p.write("受付", -1.36, 1.08, 2.68, 0.13, CREAM))
    with p.at(0.1, 2.62, turn=-5, y=1.043):
        p.add((p.lay(-0.15, 0, 0.15, 0.21), "#fffdf6"), marks=[(p.lay(-0.11, 0.04 + k * 0.04, 0.05 + 0.02 * (k % 3), 0.05 + k * 0.04), "#9aa3b8") for k in range(4)], casts=False)
    p.box(-1.12, 1.04, 2.74, 0.22, 0.07, 0.17, INK, top="#6d6c80", marks=[(p.front(-1.09, 1.055, -0.93, 1.09, 2.74), STEEL)])
    p.box(-1.13, 1.11, 2.79, 0.24, 0.045, 0.06, INK)
    # a bench for who waits, a plant, a fan of notices
    p.bench(1.92, 3.3, 1.4, TEAL, turn=90)
    p.plant(1.85, 4.45, 1.0, 0.32, CREAM)
    p.frame(b - 0.02, 2.55, 0.46, 0.62, "notes", y=1.45, turn=90)
    p.frame(b - 0.02, 3.3, 0.6, 0.46, "hill", y=1.55, turn=90)
    p.clock(-0.78, d - 0.02, 0.16, y=2.45)
    p.tube(-0.8, 2.4, 1.5, y=h, reach=4.8, day=0.5, power=0.8)
    p.tube(0.9, 3.8, 1.5, y=h, reach=4.8, day=0.45, power=0.75)
    p.tube(-0.8, 4.4, 1.5, y=h, light=False)
    return p
