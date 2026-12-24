"""The woods: seen from their edge, inside, with a river, and at night by the fire. Own design."""

from __future__ import annotations

import itertools
import math

from vectorframes.colour import mix, shadow
from vectorframes.place_nature import PINE, WOODS
from vectorframes.places import Light, Place
from vectorframes.scenery.shops import CLOUDS

CREAM, CORAL, TEAL, INK, PINK, LILAC = "#fbf0d8", "#e0705a", "#6fb3a6", "#4b4a63", "#e6a0b0", "#a48fc4"
GRASS, EARTH, WATER = "#9dbd6c", "#dcbc8c", "#83c0c9"
FAR = ("#7fae94", "#a3c795", "#c6dca4")


def ground(p: Place, color: str = GRASS, to: float = 60, n: int = 240) -> None:
    p.add((p.lay(-60, 0.3, 60, to), color), marks=[*p.dabs(n, -9, 9, 1.3, 26, color, 0.0, 0.3), *(([(x, 0.0, z), (x + w * 0.5, 0.0, z - d), (x + w, 0.0, z), (x + w * 0.5, 0.0, z + d)], mix(color, c, 0.22)) for x, z, w, d, c in ((p.r.uniform(-9, 7), p.r.uniform(2, 24), p.r.uniform(1.2, 3.6), p.r.uniform(0.1, 0.35), p.r.choice(("#5f9069", "#e9dc8c", "#ffffff"))) for _ in range(40)))], casts=False)


def path(p: Place, line: list[tuple[float, float, float]], color: str = EARTH, y: float = 0.006) -> None:
    """A way of earth: points (x, z, half its width), from near to far."""
    left, right = [], []
    for a, b in itertools.pairwise(line):
        for k in range(5):
            u = k / 5
            x, z, w = (a[i] + (b[i] - a[i]) * (u * u * (3 - 2 * u) if i == 0 else u) for i in range(3))
            left.append((x - w + p.r.uniform(-0.05, 0.05), y, z))
            right.append((x + w + p.r.uniform(-0.05, 0.05), y, z))
    marks = [(p.wobble(p.lay(x - w * 0.8 + (q := p.r.random()) * w * 1.4, z, x - w * 0.8 + q * w * 1.4 + p.r.uniform(0.1, 0.4), z + 0.045, y), 0.02), mix(color, p.r.choice(("#ffffff", "#a9765a", "#8fa06a")), p.r.uniform(0.15, 0.4))) for x, z, w in line for _ in range(12)]
    p.add((left + right[::-1], color), marks=marks, casts=False)


def shade(p: Place, more: bool = False) -> None:
    """The branches out of the picture, whose shadow falls on the ground at every moment."""
    x, y, z = {"noon": (-1.2, 3.4, 0.2), "afternoon": (4.0, 2.8, 0.8), "dawn": (-4.2, 2.2, 0.2)}.get(p.light.name, (-3.3, 3.3, -0.3))
    p.bough(x, y, z, 2.8, 1.7)
    if more:
        p.bough(x * 0.9 - 0.8, y + 0.5, z + 3.4, 3.0, 1.9)


def undergrowth(p: Place, places: list[tuple[float, float, str]]) -> None:
    for x, z, kind in places:
        if kind == "fern":
            p.fern(x, z, 1.1, 0.75)
        elif kind == "rock":
            p.rock(x, z, 0.95, 0.55, moss=True)
        elif kind == "shroom":
            p.mushrooms(x, z, 0.24)
        else:
            p.tuft(x, z, 0.62, 0.4, flower={"grass": "", "pink": PINK, "white": CREAM, "blue": LILAC, "coral": CORAL}[kind])


def forest(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=1080, eye=1.6, turn=0, lens=1.05, focus=(0, 2.2, 9), seed=201)
    p.spots = {"path": (0.2, 4.9), "sign": (-0.75, 5.9), "far": (0.35, 9.0)}
    ground(p)
    path(p, [(0.25, 0.4, 1.1), (0.1, 4.5, 0.95), (0.4, 8, 0.72), (1.3, 12, 0.62), (0.4, 17, 0.55), (-0.4, 23, 0.5)])
    # mountains, and the wood in rows, paler the farther
    p.add(([(-70, 0, 110), (70, 0, 110), (70, 20.3, 110), (46, 39.1, 110), (30, 27.6, 110), (12, 52.2, 110), (3, 40.6, 110), (-12, 63.8, 110), (-30, 36.2, 110), (-44, 47.9, 110), (-70, 23.2, 110)], "#93aec4"), marks=[([(-12, 63.8, 110), (-17, 52.9, 110), (-13, 49.3, 110), (-9.5, 53.6, 110), (-6.5, 50.0, 110), (-6.2, 54.5, 110)], "#eef0f0"), ([(12, 52.2, 110), (8.4, 47.1, 110), (11.4, 44.9, 110), (14.5, 46.7, 110), (15.2, 47.3, 110)], "#eef0f0")], casts=False, takes=False, far=0.25)
    p.add(([(-70, 0, 80), (70, 0, 80), (70, 10, 80), (40, 14, 80), (16, 9.5, 80), (-10, 13.5, 80), (-36, 10, 80), (-70, 13, 80)], "#8db59a"), casts=False, takes=False, far=0.2)
    for i in range(17):
        p.pine(-26 + i * 3.2 + (i % 3) * 0.6, 44 + (i % 2) * 3, 11 + (i * 5 % 4), 5.4, FAR, 5, takes=False, casts=False, far=0.12)
    for i in range(13):
        x = -17 + i * 2.8 + (i % 2) * 0.5
        if abs(x + 0.4) > 1.4:
            p.pine(x, 28 + (i % 3) * 1.4, 9.5 + (i * 7 % 4) * 0.8, 4.4, ("#5f9580", "#83b388", "#a9cc8c"), 5, takes=False, casts=False)
    for x, z, h, w in ((-5.6, 18, 9.4, 4.4), (4.6, 17.5, 9.0, 4.2), (-3.4, 21.5, 9.6, 4.2), (6.8, 20, 10, 4.6), (2.9, 22.5, 8.4, 3.8), (-7.6, 14.5, 9.0, 4.2)):
        p.pine(x, z, h, w)
    for x, z, h, w in ((-4.3, 11.2, 8.6, 4.1), (4.9, 11.6, 8.8, 4.2), (-6.4, 9.8, 8.2, 4.0), (3.3, 14.2, 6.0, 3.1)):
        p.pine(x, z, h, w)
    # at the mouth of the path: the sign with its lantern, a fence, rocks and flowers
    p.signpost(-1.75, 6.9, ("森の小道", "川"), 1.8, lamp=True)
    for x0, z0, n in ((-5.4, 8.1, 3), (2.4, 8.3, 3)):
        for k in range(n + 1):
            p.box(x0 + k * 1.0 - 0.06, 0, z0, 0.12, 0.82, 0.12, "#b98a66", top="#e0bd8c")
        for y in (0.34, 0.62):
            p.box(x0 - 0.15, y, z0 + 0.02, n * 1.0 + 0.3, 0.09, 0.07, "#c99a72", top="#e6c79a")
    p.stump(1.75, 6.6, 0.4, 0.26)
    p.mushrooms(2.25, 6.4, 0.24)
    undergrowth(p, [(-2.5, 6.2, "rock"), (2.75, 7.4, "rock"), (-1.35, 4.9, "white"), (-2.1, 5.2, "grass"), (1.75, 4.8, "pink"), (2.35, 5.4, "grass"), (-1.05, 8.2, "blue"), (1.6, 8.6, "white"), (-3.2, 7.2, "fern"), (3.4, 6.6, "fern"), (-1.0, 11.5, "grass"), (2.6, 11.2, "pink"), (-1.8, 3.4, "pink"), (1.85, 3.3, "white")])
    p.fireflies(16, -3.2, 3.4, 5.5, 11)
    p.lamp(-1.95, 1.75, 6.3, "#ffd58c", reach=4.4, power=1.0, aim=(0.35, -0.9, -0.2))
    p.lamp(0.3, 3.4, 4.6, "#ffd9a0", reach=4.6, power=0.55, aim=(0, -1, 0.2), shadows=False)
    p.lamp(0.6, 3.0, 9.5, "#ffd9a0", reach=5.0, power=0.5, aim=(0, -1, 0.2), shadows=False)
    shade(p)
    p.clouds = CLOUDS
    return p


def canopy(p: Place, low: float = 5.0, z: float = 7.0) -> None:
    """The leaves over the head that close the top of the picture."""
    for x, y, q, w, h, s in ((-3.6, low + 2.4, z, 6.4, 4.4, 3), (3.8, low + 2.2, z + 0.4, 6.4, 4.6, 7), (0.2, low + 3.6, z + 1.0, 6.6, 3.6, 11)):
        p.crown(x, y, q, w, h, WOODS, s, lumps=13, casts=False, takes=False)
    p.leaves(-2.4, low + 1.0, z - 0.4, 4.4, 1.7, 110, WOODS, (0.14, 0.28), up=False, casts=False)
    p.leaves(2.7, low + 0.9, z - 0.4, 4.2, 1.7, 110, WOODS, (0.14, 0.28), up=False, casts=False)


def depth(p: Place, z: float = 13.0, y: float = 0.0) -> None:
    """The wood that goes away: rows of thin trunks over masses of green, each one paler and nearer the colour of the air."""
    for k, (q, tone, far) in enumerate(((34, ("#a9cbb0", "#c0dab4", "#dcebc0"), 0.3), (26, ("#8fbb9c", "#aacd9c", "#cbe0a8"), 0.18), (19, ("#6fa588", "#93bf80", "#b9d58a"), 0.06))):
        for i in range(5):
            p.crown(-q * 0.62 + i * q * 0.31, y + q * 0.26, q + 1, q * 0.44, q * 0.5, tone, 40 + k * 7 + i, lumps=10, takes=False, casts=False, far=far)
        for i in range(9):
            x = -q * 0.56 + i * q * 0.14 + p.r.uniform(-0.6, 0.6)
            w = p.r.uniform(0.35, 0.6)
            p.add(([(x - w, y, q), (x + w, y, q), (x + w * 0.55, y + 2, q), (x + w * 0.5, y + 32, q), (x - w * 0.5, y + 32, q), (x - w * 0.55, y + 2, q)], mix("#8d7468", tone[1], 0.5 - k * 0.16)), takes=False, casts=False, far=far)
        for i in range(8):
            p.crown(-q * 0.56 + i * q * 0.16, y + 0.45, q - 0.6, q * 0.16, 1.5, tone, 70 + k * 9 + i, lumps=7, takes=False, casts=False, far=far)


def forest_inside(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=1060, eye=1.6, turn=0, lens=1.0, focus=(0, 1.8, 8), seed=203)
    p.spots = {"path": (0.1, 4.7), "log": (1.25, 6.0), "far": (-0.5, 9.5)}
    ground(p, "#8fb168")
    path(p, [(0.0, 0.4, 1.05), (0.15, 4, 0.9), (-0.45, 8, 0.68), (0.5, 12.5, 0.55), (-0.1, 18, 0.5)], "#cfae82")
    depth(p)
    for x, z, w, h in ((-5.2, 15.5, 0.9, 12), (4.2, 15.0, 0.95, 12), (-2.9, 12.4, 0.8, 11), (2.5, 12.0, 0.7, 11), (-5.4, 9.8, 1.0, 11), (5.2, 9.6, 1.05, 11), (-3.0, 7.4, 0.95, 10), (3.05, 7.9, 0.9, 10)):
        p.big_tree(x, z, h, w)
    canopy(p)
    # a trunk that fell, with moss and mushrooms; ferns, stones, flowers
    with p.at(1.95, 6.7, turn=-10):
        p.log(0, 0, 1.9, 0.26)
        p.leaves(0.1, 0.52, 0.16, 1.4, 0.14, 40, ("#6f9f58", "#93b968", "#b9cf78"), (0.06, 0.13))
        p.mushrooms(-0.5, -0.1, 0.22, CORAL)
    undergrowth(p, [(-1.75, 6.5, "fern"), (-2.35, 5.4, "fern"), (2.6, 5.5, "fern"), (-1.55, 9.2, "fern"), (1.55, 9.6, "fern"), (3.6, 7.0, "fern"), (-1.35, 5.1, "white"), (1.35, 4.6, "blue"), (-1.7, 4.1, "grass"), (1.95, 4.0, "white"), (-2.0, 7.9, "rock"), (1.1, 11.0, "rock"), (-1.35, 11.8, "blue"), (2.1, 8.6, "white"), (-1.45, 3.2, "blue"), (1.7, 3.1, "grass")])
    p.mushrooms(-1.2, 6.0, 0.24)
    p.signpost(-1.35, 7.6, ("小川",), 1.45, lamp=True)
    p.fireflies(26, -3.2, 3.2, 5, 12, 0.4, 3.2)
    p.lamp(-1.55, 1.5, 7.0, "#ffd58c", reach=4.4, power=1.0, aim=(0.3, -0.9, -0.2))
    p.lamp(0.2, 3.2, 4.2, "#ffd9a0", reach=4.6, power=0.55, aim=(0, -1, 0.2), shadows=False)
    p.lamp(0.6, 3.2, 10.5, "#cfe6b0", reach=5.6, power=0.55, aim=(0, -1, 0.2), shadows=False)
    shade(p, True)
    p.clouds = []
    return p


def forest_river(light: str | Light = "noon") -> Place:
    p = Place(light, horizon=1030, eye=1.75, turn=0, lens=1.0, focus=(0, 1.4, 8), seed=205)
    p.spots = {"bank": (-1.15, 4.7), "stone": (0.85, 7.05, 0.02), "bridge": (0.1, 11.0, 0.62)}
    ground(p, "#97b86a")
    depth(p, y=0.4)
    # the river: it comes from the end, gets wide and goes out by the right
    left = [(1.5, 1.0), (0.75, 2.2), (0.0, 3.2), (-0.45, 4.2), (-0.6, 5.4), (-0.35, 7.4), (-1.25, 9.4), (-1.35, 11.5), (-0.65, 14.0), (-0.9, 17.0), (-0.3, 24.0)]
    right = [(9.0, 1.0), (6.6, 3.4), (3.6, 5.4), (2.7, 7.4), (1.9, 9.4), (1.6, 11.5), (1.35, 14.0), (0.5, 17.0), (0.25, 24.0)]
    edge = lambda q, k: [(x + k * (1 if i % 2 else 0.4), z) for i, (x, z) in enumerate(q)]
    # the hole of the river: its bed, its banks of stones, and the water
    p.add(([(x, 0.006, z) for x, z in edge(left, -0.28)] + [(x, 0.006, z) for x, z in reversed(edge(right, 0.28))], "#c9b48c"), casts=False)
    p.add(([(x, 0.008, z) for x, z in left] + [(x, 0.008, z) for x, z in reversed(right)], WATER), marks=[*(([(x, 0.008, z), (x + w * 0.5, 0.008, z - 0.05), (x + w, 0.008, z), (x + w * 0.5, 0.008, z + 0.05)], mix(WATER, c, k)) for x, z, w, c, k in ((p.r.uniform(-1.2, 5), p.r.uniform(1.4, 20), p.r.uniform(0.5, 1.7), p.r.choice(("#4f8fa8", "#5fa39a", "#ffffff")), p.r.uniform(0.15, 0.4)) for _ in range(90)))], casts=False)
    for x, z, w in ((0.72, 2.55, 0.5), (0.2, 2.95, 0.62), (-0.4, 3.5, 0.5), (-0.95, 5.6, 0.62), (-0.75, 7.5, 0.55), (-1.6, 9.5, 0.7), (-1.6, 11.8, 0.7), (3.95, 5.5, 0.75), (3.0, 7.5, 0.7), (2.2, 9.6, 0.7), (1.95, 11.8, 0.7), (1.65, 14.2, 0.7), (-1.0, 14.2, 0.7), (-0.5, 4.5, 0.36), (3.3, 6.6, 0.42)):
        p.rock(x, z, w, w * 0.55, ("#a9a6ad", "#b9b1ab", "#9aa3ad")[int(z * 3) % 3], moss=int(z * 2) % 3 == 0)
    # the water that runs over the stones, for ever
    p.glints(26, 0.0, 1.9, 5.0, 8.4, 0.014, WATER, 0.0)
    r = p.r
    for k in range(9):
        z, x, w = 3.4 + k * 0.62, r.uniform(0.2, 1.2) + (0.6 if k < 3 else 0), r.uniform(0.35, 0.8)
        with p.moving(0.32 + 0.03 * (k % 3), 0.9, (0.5, 0.0, -1.0) if k < 4 else (0.25, 0.0, -1.0)):
            p.add(([(x, 0.018, z), (x + w * 0.5, 0.018, z - 0.05), (x + w, 0.018, z), (x + w * 0.5, 0.018, z + 0.03)], "#eef8f6"))
    for x, z, w in ((0.35, 5.15, 0.6), (0.85, 7.1, 0.8), (1.75, 6.2, 0.62), (0.1, 8.7, 0.6), (2.6, 5.0, 0.7), (1.35, 3.9, 0.66)):
        p.drum(x, 0.0, z + 0.3, w / 2, 0.08, "#a9a6ad", top="#d3cfcc", r2=w * 0.42, n=11)
    # a little bridge of wood
    with p.at(0.1, 10.6):
        for z in (0.0, 0.95):
            p.box(-2.1, 0.42, z, 4.2, 0.14, 0.12, "#a9705a")
        for k in range(20):
            p.box(-2.1 + k * 0.21, 0.56, 0.0, 0.2, 0.06, 1.1, mix("#cf9a6c", r.choice(("#f3cf9c", "#8f5b45")), r.uniform(0.05, 0.3)))
        for z in (0.0, 1.02):
            for x in (-2.0, -0.7, 0.6, 1.9):
                p.box(x, 0.56, z, 0.1, 0.85, 0.08, "#b97f5c")
            p.box(-2.1, 1.3, z, 4.2, 0.09, 0.09, "#c98f68", top="#e6bd8c")
        for x in (-2.35, 2.0):
            p.box(x, 0, -0.1, 0.45, 0.5, 1.3, "#a9a1a0")
    for x, z, w, h in ((-5.0, 14.8, 0.9, 12), (4.6, 14.6, 0.95, 12), (-3.6, 11.6, 0.85, 11), (4.1, 11.0, 0.8, 11), (-3.35, 7.6, 1.0, 10), (5.0, 8.4, 0.95, 10)):
        p.big_tree(x, z, h, w)
    canopy(p, 5.2, 8.0)
    undergrowth(p, [(-2.2, 6.4, "fern"), (-2.6, 5.0, "fern"), (-2.0, 8.7, "fern"), (3.7, 9.3, "fern"), (-1.55, 5.5, "white"), (-1.75, 4.1, "blue"), (-0.85, 3.2, "white"), (-1.5, 3.0, "grass"), (0.05, 2.5, "pink"), (-0.45, 2.5, "grass"), (4.2, 7.0, "white"), (2.6, 10.6, "pink"), (-2.35, 10.4, "pink")])
    p.leaves(3.9, 0.35, 6.2, 1.6, 0.8, 60, WOODS, (0.12, 0.24))
    p.box(-1.95, 0, 6.6, 0.1, 1.5, 0.1, "#a9705a")
    p.lantern(-1.62, 1.42, 6.6, 0.15, 0.4, "#f3dcb0", INK, lamp=0)
    p.box(-1.95, 1.42, 6.62, 0.4, 0.05, 0.05, "#a9705a")
    p.fireflies(26, -3.0, 3.4, 5, 12, 0.3, 2.8)
    p.lamp(-1.5, 1.6, 6.3, "#ffd58c", reach=4.6, power=1.0, aim=(0.35, -0.9, -0.2))
    p.lamp(1.2, 3.4, 6.6, "#d9ecc4", reach=5.0, power=0.55, aim=(0, -1, 0.1), shadows=False)
    p.lamp(0.1, 3.2, 10.0, "#ffd9a0", reach=4.6, power=0.7, aim=(0, -1, 0.3), shadows=False)
    shade(p, True)
    p.clouds = []
    return p


def campfire(light: str | Light = "night") -> Place:
    p = Place(light, horizon=1040, eye=1.55, turn=0, lens=1.05, focus=(0, 1.2, 7), seed=207)
    p.spots = {"fire": (-0.95, 5.9), "log": (1.35, 6.5), "tent": (-1.7, 7.7)}
    ground(p, "#8aa968")
    p.add(([(0.1 + math.cos(math.tau * k / 40) * 2.7 * p.r.uniform(0.94, 1.06), 0.005, 6.5 + math.sin(math.tau * k / 40) * 1.75 * p.r.uniform(0.94, 1.06)) for k in range(40)], "#cfae82"), marks=p.dabs(40, -1.8, 2.0, 5.2, 7.8, "#cfae82", 0.005, 0.25), casts=False)
    p.add(([(-70, 0, 90), (70, 0, 90), (70, 12, 90), (34, 21, 90), (14, 13, 90), (-8, 26, 90), (-28, 15, 90), (-48, 22, 90), (-70, 12, 90)], "#93aec4"), casts=False, takes=False, far=0.2)
    for i in range(15):
        p.pine(-21 + i * 3.0 + (i % 3) * 0.5, 34 + (i % 2) * 3, 11 + (i * 5 % 4), 5.0, FAR, 5, takes=False, casts=False, far=0.1)
    for i in range(12):
        p.pine(-14 + i * 2.6 + (i % 2) * 0.5, 21 + (i % 3) * 1.2, 9 + (i * 7 % 4) * 0.8, 4.2, ("#5f9580", "#83b388", "#a9cc8c"), 5, takes=False, casts=False)
    for x, z, h, w in ((-5.0, 12.5, 9.6, 4.4), (4.9, 12.0, 9.2, 4.2), (3.0, 15, 8.8, 4.0), (-2.6, 15.6, 8.6, 4.0), (-5.6, 9.0, 8.8, 4.2), (5.2, 8.8, 8.6, 4.0)):
        p.pine(x, z, h, w, PINE)
    p.tent(-1.85, 8.6, 2.7, 1.8, 2.4, turn=-16)
    p.campfire(0.42, 6.15, 0.46, 0.92)
    p.log(1.95, 6.55, 1.5, 0.2, turn=28)
    p.log(0.35, 8.0, 1.6, 0.2, turn=-3)
    p.stump(-0.72, 7.25, 0.4, 0.24)
    p.cup(-0.72, 7.4, CORAL, 0.05, 0.09, steam=True, y=0.4)
    # the pot over the fire, on its three legs
    for x in (-0.28, 1.12):
        p.add(([(x - 0.02, 0, 6.6), (x + 0.02, 0, 6.6), (0.44, 1.62, 6.62), (0.4, 1.62, 6.62)], "#80594e"))
    p.box(0.412, 1.24, 6.6, 0.016, 0.36, 0.016, INK, casts=False)
    p.drum(0.42, 1.0, 6.62, 0.13, 0.2, INK, top="#e2a35a", r2=0.16, n=16)
    p.steam(0.42, 6.62, 0.4, 0.04, 3, y=1.24)
    # wood ready for the night, a pack, a guitar against the stump
    for x, y in ((2.45, 0.0), (2.67, 0.0), (2.89, 0.0), (2.56, 0.19), (2.78, 0.19), (2.67, 0.38)):
        p.drum(x, y, 8.1, 0.11, 0.2, "#a9765a", top="#e3bd8c", n=10)
    p.box(-1.05, 0, 8.25, 0.42, 0.52, 0.26, TEAL, top="#a9d3c4", marks=[(p.front(-0.98, 0.08, -0.7, 0.26, 8.25), shadow(TEAL, 0.18)), (p.front(-1.05, 0.36, -0.63, 0.4, 8.25), CREAM)])
    undergrowth(p, [(-2.2, 5.5, "white"), (2.5, 5.0, "grass"), (-2.6, 6.6, "fern"), (3.0, 6.9, "fern"), (-1.55, 4.5, "grass"), (1.75, 4.6, "pink"), (2.9, 9.4, "rock"), (-3.6, 7.6, "rock"), (1.5, 9.6, "blue"), (-1.7, 3.5, "pink"), (1.9, 3.4, "white"), (-0.6, 2.9, "grass"), (1.05, 2.8, "blue"), (0.35, 4.1, "grass")])
    p.fireflies(14, -3.2, 3.4, 7.5, 12, 0.8, 3.0)
    dark = p.light.lamps > 0.3
    p.lamp(0.42, 1.75, 6.3, "#ff9d4f", reach=7.0, power=1.1 if dark else 0.42, always=True)
    p.lamp(0.42, 0.9, 5.9, "#ffac5c", reach=6.5, power=0.95 if dark else 0.0, aim=(0, 0.12, 1), shadows=False)
    p.lamp(0.42, 0.95, 7.0, "#ff9d4f", reach=6.0, power=0.8 if dark else 0.0, aim=(0, -0.2, -1), shadows=False)
    p.lamp(-1.6, 1.2, 8.0, "#ffd58c", reach=2.6, power=0.8, shadows=False)
    if dark:                                                                             # by the fire no branch crosses the ground: only a pine out of the picture, behind
        side = 1 if p.light.sun[0] > 0 else -1
        p.pine(side * 3.4, 2.2, 5.2, 2.6, PINE, takes=False, seen=False)
    else:
        shade(p)
    p.clouds = CLOUDS
    return p
