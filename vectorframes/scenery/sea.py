"""The coast and a harbour of fishermen. Own design: the names of the boats are invented."""

from __future__ import annotations

import math

from vectorframes.colour import mix, shadow
from vectorframes.places import Light, Place
from vectorframes.scenery.temple import GREENS

CREAM, CORAL, TEAL, BUTTER, INDIGO, INK, WHITE = "#fbf0d8", "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#4b4a63", "#f3f1ec"
SEA, SHALLOW, DEEP, SAND = "#6fb4c8", "#9ad4d0", "#5795b8", "#f0dcae"
CLOUDS = [([(690, 420, 110), (840, 340, 145), (1000, 430, 112)], 512), ([(120, 640, 70), (230, 596, 92), (340, 648, 70)], 706), ([(-250, 520, 90), (-150, 480, 120), (-40, 540, 80)], 580), ([(1290, 600, 130), (1420, 640, 150)], 740)]


def _cos(turns: float) -> float:
    return math.cos(math.tau * turns)


def _sin(turns: float) -> float:
    return math.sin(math.tau * turns)


def _circle(n: int = 20) -> list[tuple[float, float]]:
    return [(_cos(k / n), _sin(k / n)) for k in range(n)]


def boughs(p: Place) -> None:
    x, y, z = {"noon": (-1.2, 3.4, 0.2), "afternoon": (4.0, 2.8, 0.8), "dawn": (-4.2, 2.2, 0.2)}.get(p.light.name, (-3.3, 3.3, -0.3))
    p.bough(x, y, z, 2.8, 1.7)


def ocean(p: Place, near: float, y: float) -> None:
    """The sea up to the horizon: clearer near the land, and its glints, that pass slowly."""
    p.add((p.lay(-900, near, 900, 1600, y), SEA), marks=[(p.lay(-900, 60, 900, 1600, y), mix(SEA, DEEP, 0.5)), (p.lay(-900, 170, 900, 1600, y), DEEP), *(([(x, y, z), (x + w * 0.5, y, z - d), (x + w, y, z), (x + w * 0.5, y, z + d)], mix(SEA, c, 0.35)) for x, z, w, d, c in ((p.r.uniform(-40, 30), z, p.r.uniform(4, 14) * z / 40, z * 0.012, p.r.choice((DEEP, SHALLOW, "#ffffff"))) for z in (near + 4 + 90 * p.r.random() ** 2 for _ in range(46))))], casts=False)
    p.glints(60, -16, 16, near + 5, near + 34, y + 0.01, SEA, 0.16, (0.5, 1.5), 0.05)
    p.glints(34, -60, 60, near + 36, near + 130, y + 0.02, SEA, 0.35, (1.2, 3.0), 0.09)


def island(p: Place, x: float, z: float, w: float, h: float, color: str = "#8fb59a", far: float = 0.15, y: float = -1.0) -> None:
    top = [(x - w / 2 + w * k / 12, y + h * (0.12 + 0.88 * max(0.0, 1 - abs(2 * k / 12 - 0.85) ** 1.7)) * p.r.uniform(0.86, 1.08), z) for k in range(13)]
    p.add(([(x - w / 2, y, z), *top, (x + w / 2, y, z)], color), marks=[([(a, b * 0.55 + y * 0.45, c) for a, b, c in top[2:-1]] + [(a, b, c) for a, b, c in reversed(top[2:-1])], mix(color, "#ffffff", 0.14)), ([(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + h * 0.06, z), (x - w / 2, y + h * 0.06, z)], "#d9c9a8")], casts=False, takes=False, far=far)


def coast(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=1010, eye=1.8, turn=0, lens=1.0, focus=(0, 1.2, 10), seed=211)
    p.spots = {"sand": (0.1, 5.1), "pier": (1.35, 8.6, 0.3), "boat": (-1.2, 7.0)}
    r = p.r
    ocean(p, 9.0, -0.62)
    island(p, -52, 330, 90, 24, "#8fb0b8", 0.3)
    island(p, 74, 260, 60, 16, "#8fb5a8", 0.22)
    # the beach goes down to the water; its line, with foam in two rows
    edge = [(-14, 10.4), (-9, 10.9), (-6, 11.6), (-4, 11.9), (-2.4, 11.5), (-0.8, 11.9), (1, 12.5), (3, 12.3), (5, 11.6), (8, 11.9), (14, 11.0)]
    p.add(([(x, -0.6, z + 1.7) for x, z in edge] + [(14, -0.6, 8.5), (-14, -0.6, 8.5)], SHALLOW), casts=False)
    slope = lambda z: 0.0 if z < 8.0 else -0.55 * (z - 8.0) / 4.4
    p.add((p.lay(-40, 0.3, 40, 8.0), SAND), marks=[*p.dabs(170, -6, 6, 1.6, 7.9, SAND, 0.0, 0.2), *(([(x, 0, z), (x + w * 0.5, 0, z - d), (x + w, 0, z), (x + w * 0.5, 0, z + d)], mix(SAND, c, 0.3)) for x, z, w, d, c in ((r.uniform(-6, 5), r.uniform(2, 7.6), r.uniform(1, 3), r.uniform(0.06, 0.2), r.choice(("#ffffff", "#e0b47e"))) for _ in range(22)))], casts=False)
    p.add(([(-40, 0, 8.0), (40, 0, 8.0), (40, slope(11), 11.0), *((x, slope(z), z) for x, z in reversed(edge)), (-40, slope(10.4), 10.4)], mix(SAND, "#c99a72", 0.18)), marks=[([*((x, slope(z), z) for x, z in edge), *((x, slope(z - 0.9), z - 0.9) for x, z in reversed(edge))], mix(SAND, "#a9826a", 0.42))], casts=False)
    p.foam([(x, z + 0.12) for x, z in edge], -0.56, 0.3)
    p.foam([(x + 0.5, z + 2.3) for x, z in edge], -0.58, 0.16, rows=1)
    # on the right, the cape with its lighthouse; the rocks
    p.add(([(5.2, -0.7, 25), (5.8, 0.5, 25), (6.6, 1.7, 25), (8.0, 2.5, 25), (10.5, 2.9, 25), (15, 3.2, 25), (24, 4.2, 25), (24, -0.7, 25)], "#b9a99b"), marks=[([(6.3, 1.45, 25), (6.6, 1.7, 25), (8.0, 2.5, 25), (10.5, 2.9, 25), (15, 3.2, 25), (24, 4.2, 25), (24, 3.0, 25), (15, 2.4, 25), (12, 2.45, 25), (9.6, 1.95, 25), (8.2, 1.9, 25)], "#93b86c"), *(([(x, y, 25), (x + 0.5, y + 0.1, 25), (x + 0.3, y - 0.7, 25), (x - 0.1, y - 0.6, 25)], shadow("#b9a99b", 0.14)) for x, y in ((6.6, 0.9), (7.6, 1.5), (8.4, 0.7), (9.4, 1.3), (10.4, 0.8), (11.6, 1.6)))], casts=False)
    p.lighthouse(8.9, 25.4, 7.6, 1.0, y=2.3)
    for x, z, w, h in ((5.3, 23, 1.6, 0.9), (4.4, 21.8, 1.0, 0.5), (6.3, 22, 1.4, 0.8)):
        p.rock(x, z, w, h, "#a59aa3", y=-0.66)
    for x, z, w, h in ((-5.2, 14.0, 1.8, 1.2), (-6.6, 15.2, 2.4, 1.9), (-4.2, 15.6, 1.1, 0.6)):
        p.rock(x, z, w, h, "#a59aa3", y=-0.64)
    # a jetty goes into the sea, with its lamps; a boat with a sail far away
    p.pier(1.7, 8.0, 1.5, 11.0, 1.0, y=0.3)
    p.box(0.95, 0, 7.62, 1.5, 0.15, 0.4, "#b98a66", top="#d9b48c")
    for z, side in ((9.8, -1), (13.4, 1), (17.0, -1)):
        x = 1.7 + side * 0.75
        p.box(x - 0.05, 0.3, z, 0.1, 2.0, 0.1, "#8a6a60")
        p.box(x - 0.16, 2.02, z - 0.11, 0.32, 0.05, 0.32, INK)
        p.box(x - 0.11, 2.07, z - 0.06, 0.22, 0.26, 0.22, p.glow("#f3e2b4", "#ffe09a"))
        p.box(x - 0.17, 2.33, z - 0.12, 0.34, 0.06, 0.34, INK)
    with p.at(-7.0, 48, y=-0.8):
        p.add(([(-2.0, 0.7, 0), (2.0, 0.7, 0), (1.5, 0, 0), (-1.5, 0, 0)], CORAL), ([(-0.1, 0.9, 0), (-0.1, 6.0, 0), (-2.1, 1.1, 0)], CREAM), ([(0.15, 0.9, 0), (0.15, 5.4, 0), (1.9, 1.1, 0)], WHITE), casts=False)
    # on the sand: a small boat, a parasol with its cloth, a ball, shells, the grass of the dunes
    p.rowboat(-2.35, 8.0, TEAL, 2.5, turn=10)
    p.parasol(-1.72, 6.35, 1.1, 2.2, CORAL)
    p.add((p.lay(-2.6, 5.5, -1.3, 6.3, 0.008), "#8fc1d6"), marks=[(p.lay(-2.6 + 0.26 * k, 5.5, -2.47 + 0.26 * k, 6.3, 0.008), CREAM) for k in range(5)], casts=False)
    p.box(-1.55, 0, 6.0, 0.34, 0.26, 0.24, "#d9a878", top="#f0d2a4")
    p.add(([(-0.86 + 0.17 * c, 0.17 + 0.17 * s, 6.1) for c, s in _circle()], CREAM), marks=[([(-0.86 + 0.17 * c * q, 0.17 + 0.17 * s, 6.1) for c, s in _circle()], c2) for q, c2 in ((0.72, CORAL), (0.4, CREAM), (0.14, BUTTER))])
    for x, z, c in ((0.75, 4.3, CORAL), (-0.7, 3.9, BUTTER)):
        p.add(([(x + (0.1 if k % 2 else 0.042) * _cos(k / 10), 0.012, z + (0.1 if k % 2 else 0.042) * _sin(k / 10)) for k in range(10)], c), casts=False)
    for x, z in ((-0.15, 3.5), (1.25, 4.9), (0.5, 6.4), (-0.4, 5.3)):
        p.add(([(x - 0.05, 0.01, z), (x, 0.01, z - 0.03), (x + 0.05, 0.01, z), (x, 0.01, z + 0.05)], WHITE), casts=False)
    for x, z in ((2.35, 4.7), (2.75, 5.6), (-2.6, 4.7), (3.3, 6.6), (-3.4, 6.7), (2.05, 3.7), (-1.8, 3.7)):
        p.tuft(x, z, 0.8, 0.62, 15, ("#7fa86a", "#a9c06c", "#d3cf86"))
    for k in range(4):                                                          # the old fence of the dune
        p.box(2.25 + k * 0.62, 0, 6.9 - k * 0.14, 0.09, 0.8 + 0.1 * (k % 2), 0.09, "#b9977a")
    p.wire((2.3, 0.7, 6.88), (4.2, 0.72, 6.5), 0.08, 0.03, "#d9c4a0")
    for x, y, z, s, w in ((-1.2, 5.4, 16, 0.55, 0.6), (0.6, 6.5, 20, 0.6, 0.2), (3.4, 5.2, 18, 0.5, 0.8), (2.0, 8.4, 26, 0.7, 0.4)):
        p.gull(x, z, s, w, y=y)
    p.lamp(0.95, 2.1, 9.6, "#ffd58c", reach=5.0, power=1.0, aim=(-0.1, -0.95, -0.15))
    p.lamp(2.4, 2.1, 13.2, "#ffd58c", reach=5.0, power=1.0, shadows=False)
    p.lamp(0.95, 2.1, 16.8, "#ffd58c", reach=5.0, power=1.0, shadows=False)
    p.lamp(0.1, 3.6, 4.6, "#ffd9a0", reach=5.2, power=0.6, aim=(0, -1, 0.2), shadows=False)
    boughs(p)
    p.clouds = CLOUDS
    return p


def fishing_harbour(light: str | Light = "dawn") -> Place:
    p = Place(light, horizon=1040, eye=1.7, turn=-4, lens=1.02, focus=(0, 1.4, 9), seed=213)
    p.spots = {"quay": (-0.25, 5.0), "boats": (0.55, 7.6), "market": (-1.6, 6.9)}
    r = p.r
    y = -0.75
    ocean(p, 2.0, y)
    # the quay: a long wall of stone that goes away on the left; the water is on the right
    stone, k0 = "#d6cabb", 1.25
    p.add((p.lay(-30, 0.3, k0, 21), stone), marks=[*((p.wobble(p.lay(-8 + i * 1.3 + (j % 2) * 0.6, 0.4 + j * 0.95, -8 + i * 1.3 + (j % 2) * 0.6 + 1.26, 0.4 + j * 0.95 + 0.91), 0.01), mix(stone, r.choice(("#ffffff", "#e2a57c", "#8f9cb8")), r.uniform(0.04, 0.2))) for j in range(21) for i in range(7)), (p.lay(k0 - 0.32, 0.3, k0, 21), "#efc46c"), *((p.lay(k0 - 0.32, 0.3 + j * 0.9, k0, 0.72 + j * 0.9), INK) for j in range(23))], casts=False)
    p.add(([(k0, y, 0.3), (k0, 0, 0.3), (k0, 0, 21), (k0, y, 21)], "#a99f98"), casts=False)
    p.add((p.front(-30, y, k0, 0, 21), "#a99f98"), casts=False)
    for z in (4.6, 8.2, 11.8):
        p.bollard(k0 - 0.62, z)
        for v in (-0.12, -0.42):                                                # old tyres on the wall
            p.box(k0, v - 0.2, z + 1.2, 0.12, 0.36, 0.5, INK)
    # the hill with the houses of the village, the breakwater and its light
    island(p, -40, 120, 100, 26, "#8fb58a", 0.12, y)
    p.crown(-13, 2.2, 33, 12, 7, GREENS, 4, takes=False, casts=False, far=0.06)
    for i, (x, z, h, c, q) in enumerate(((-10.6, 29, 3.4, "#f0dcc0", "#b9775f"), (-6.9, 31, 3.8, "#dfe3dc", "#8093b4"), (-3.4, 30, 3.2, "#eec9ae", "#7f8f86"), (-8.8, 36, 3.6, "#f3e3c6", "#8093b4"), (-5.0, 37, 3.6, "#dfe0e6", "#b9775f"), (-1.4, 35, 3.2, "#f0dcc0", "#8a7f9c"))):
        p.house(x, z, 3.2, h, 3, c, q, 0.3, (i % 2, 1, (i + 1) % 2), balcony=False, over=0.25, y=0.2 + (z - 29) * 0.42)
    p.add((p.front(-14, y, 2.2, 0.35, 27.6), "#b9ada2"), casts=False)
    p.add((p.front(3.4, y, 40, 0.55, 40), "#c4b8ac"), marks=[(p.front(3.4, 0.3, 40, 0.55, 40), "#ddd2c4")], casts=False)
    p.lighthouse(4.6, 39.6, 6.0, 0.8, band=CORAL, y=0.5)
    # the boats, one behind the other, tied to the quay
    for x, z, name, c, below, trim, t in ((3.0, 7.4, "なみ丸", WHITE, INDIGO, CORAL, 74), (3.1, 13.6, "ひかり", "#f3e3c0", TEAL, BUTTER, 78), (3.2, 19.6, "はる丸", WHITE, CORAL, INDIGO, 78)):
        p.fishing_boat(x, z, name, c, below, trim, turn=t, y=y + 0.12)
    for z0, z1 in ((4.75, 5.6), (8.35, 9.0), (11.95, 12.2)):
        p.wire((k0 - 0.46, 0.34, z0), (2.35, 0.42, z1), 0.16, 0.03, CREAM)
    # the market on the left: its roof over the boxes of fish, lamps, a scale, the sign
    post = "#8fa3ad"
    for k in range(4):
        z = 6.4 + k * 2.4
        for x in (-4.6, -2.1):
            p.box(x - 0.07, 0, z, 0.14, 2.75, 0.14, post)
    p.box(-4.75, 2.72, 6.2, 2.8, 0.12, 7.8, "#e9dcc6")
    p.add(([(-1.75, 2.8, 5.9), (-1.75, 2.8, 14.2), (-3.3, 3.75, 14.2), (-3.3, 3.75, 5.9)], "#6fa3b3"), marks=[([(-1.75, 2.8, 5.9 + k * 0.42), (-1.75, 2.8, 5.98 + k * 0.42), (-3.3, 3.75, 5.98 + k * 0.42), (-3.3, 3.75, 5.9 + k * 0.42)], "#8fbdc9") for k in range(20)])
    p.add(([(-4.9, 2.8, 5.9), (-1.75, 2.8, 5.9), (-3.3, 3.75, 5.9)], "#f0e2c8"), marks=[([(-4.6, 2.86, 5.9), (-2.05, 2.86, 5.9), (-3.3, 3.6, 5.9)], "#e3cfa8")])
    p.sign(-2.42, 5.82, 1.25, 0.46, "魚市場", INDIGO, CREAM, 0.08, y=2.42)
    p.add(([(-4.7, 0, 6.3), (-4.7, 2.75, 6.3), (-4.7, 2.75, 14), (-4.7, 0, 14)], "#e9d6b4"), marks=[([(-4.7, 0, 6.3), (-4.7, 1.0, 6.3), (-4.7, 1.0, 14), (-4.7, 0, 14)], "#8fb3b8")])
    p.add((p.front(-4.7, 0, -2.1, 2.75, 14), "#e9d6b4"), marks=[(p.front(-4.7, 0, -2.1, 1.0, 14), "#8fb3b8")])
    for j, z in enumerate((6.7, 8.4, 10.1, 11.8)):
        p.table(-2.75, z, 1.15, 0.95, 0.62, "#a9b9c0", apron=False)
        for i, x in enumerate((-3.02, -2.44)):
            p.fish_crate(x, z + 0.12, 0.54, 0.5, 0.17, (("#8fc1d6", CORAL), (BUTTER, TEAL))[j % 2][i], (("#a9b9cc", "#e98f7a", "#8fa6c4"), ("#e98f7a", "#f0b48c", "#e98f7a"))[(i + j) % 2], y=0.63)
    for z in (7.4, 10.0, 12.6):
        p.box(-2.9, 2.35, z, 0.016, 0.36, 0.016, INK, casts=False)
        p.drum(-2.9, 2.2, z, 0.13, 0.16, p.glow("#f3e2b4", "#ffe6a8"), r2=0.05, n=12)
    # nets that dry, floats, boxes, a cat that waits
    p.net(-1.55, 13.4, 2.2, 1.35)
    p.buoys(-1.95, 6.35, 3, 1.75)
    p.fish_crate(-0.95, 6.4, 0.66, 0.46, 0.22, CORAL)
    p.fish_crate(-1.7, 5.5, 0.66, 0.46, 0.22, "#8fc1d6")
    p.fish_crate(-1.66, 5.55, 0.6, 0.42, 0.2, BUTTER, ("#e98f7a", "#f0b48c", "#e98f7a"), y=0.22)
    p.cat(0.55, 6.1, "#8f8a96")
    p.barrel(-2.3, 5.0, TEAL, 0.72, 0.26)
    p.drum(-0.55, 0, 9.3, 0.3, 0.12, "#d9c4a0", r2=0.28, n=16, bands=((0.3, 0.4, "#b99a78"), (0.7, 0.8, "#b99a78")))
    p.drum(-0.55, 0.12, 9.3, 0.24, 0.1, "#d9c4a0", r2=0.22, n=16, bands=((0.3, 0.4, "#b99a78"),))
    for x, h, z, s, w in ((0.4, 4.6, 15, 0.5, 0.6), (1.9, 5.8, 20, 0.6, 0.2), (-0.9, 6.3, 22, 0.6, 0.8)):
        p.gull(x, z, s, w, y=h)
    with p.at(k0 - 0.62, 8.35, y=0.42):                                          # and one that rests
        p.add(([(-0.17, 0.1, 0), (0.0, 0.02, 0), (0.2, 0.12, 0), (0.05, 0.22, 0), (-0.1, 0.22, 0)], WHITE), ([(-0.02, 0.1, 0), (0.24, 0.13, 0), (0.05, 0.2, 0)], "#a9b4c0"), ([(-0.18, 0.2, 0), (-0.08, 0.16, 0), (-0.06, 0.29, 0), (-0.16, 0.31, 0)], WHITE), ([(-0.18, 0.27, 0), (-0.25, 0.24, 0), (-0.17, 0.23, 0)], BUTTER), casts=False)
    p.street_lamp(0.2, 11.0, 4.4, reach=6.4, power=1.0)
    p.lamp(-2.3, 2.3, 7.2, "#ffdf9c", reach=5.0, power=1.0, aim=(0.35, -0.9, -0.2))
    p.lamp(-2.4, 2.3, 10.6, "#ffdf9c", reach=5.0, power=1.0, aim=(0.35, -0.9, 0), shadows=False)
    p.lamp(2.0, 2.6, 7.0, "#ffe6a8", reach=4.6, power=0.9, aim=(0.1, -0.95, 0), shadows=False)
    p.lamp(0.0, 3.6, 4.4, "#ffd9a0", reach=5.2, power=0.65, aim=(0, -1, 0.2), shadows=False)
    boughs(p)
    p.clouds = CLOUDS
    return p
