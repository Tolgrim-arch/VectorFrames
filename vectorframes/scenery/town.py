"""A quiet neighbourhood and a park. Own design."""

from __future__ import annotations

from vectorframes.colour import mix
from vectorframes.places import Light, Place, ring
from vectorframes.scenery.shops import CLOUDS
from vectorframes.scenery.temple import BLOSSOM, GREENS, trunk

CREAM, PALE, WOOD, INK = "#fbf0d8", "#e0bd8c", "#c98f62", "#4b4a63"
CORAL, TEAL, BUTTER, INDIGO, LEAF = "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c"
ROOFS = ("#8093b4", "#b9775f", "#7f8f86", "#8a7f9c")


def quiet_street(light: str | Light = "afternoon") -> Place:
    p = Place(light, horizon=1110, eye=1.6, turn=0, lens=1.0, focus=(0, 2.4, 11), seed=181)
    p.spots = {"street": (0.1, 4.9), "left": (-1.15, 6.4), "far": (0.9, 9.0)}
    road, kerb = "#c4bcba", "#ddd2c4"
    p.add((p.lay(-40, 0.4, 40, 70, -0.06), "#a9bf7c"), casts=False)
    p.add((p.lay(-3.1, 0.4, 3.1, 60), road), marks=[*p.dabs(120, -3, 3, 1.6, 26, road, 0.0, 0.16), (p.lay(-2.02, 0.4, -1.9, 60), CREAM), (p.lay(1.9, 0.4, 2.02, 60), CREAM), *((p.lay(s * 2.65 - 0.45, 0.4 + i * 0.6, s * 2.65 + 0.45, 0.98 + i * 0.6), mix(kerb, p.r.choice(("#ffffff", "#c9a88c")), p.r.uniform(0.05, 0.3))) for s in (-1, 1) for i in range(60)), *((q, CREAM) for q in ([(-0.95, 0.0, 8.2), (0.95, 0.0, 8.2), (0.95, 0.0, 8.42), (-0.95, 0.0, 8.42)],))], casts=False)
    # the hill with its trees and the little town at the end
    p.add(([(-40, 0, 62), (40, 0, 62), (40, 5.5, 62), (16, 9, 62), (2, 7.2, 62), (-12, 10.5, 62), (-26, 8, 62), (-40, 9, 62)], "#93b48a"), casts=False, takes=False, far=0.2)
    for i in range(7):
        p.house(-10 + i * 3.5, 48 + (i % 3) * 4, 4.0, 4.0 + (i % 2) * 0.8, 3, ("#f0dcc0", "#dfe3dc", "#eec9ae")[i % 3], ROOFS[i % 4], balcony=False, over=0.25, y=3.4 + (i % 3) * 2.2)
    p.crown(-6, 2.6, 42, 9, 5, GREENS, 4, takes=False, casts=False, far=0.1)
    p.crown(6, 2.6, 42, 9, 5, GREENS, 9, takes=False, casts=False, far=0.1)
    # the houses, each one with its garden
    rows = ((-1, 6.6, 4.6, 5.0, "#f3e3c6", 0, 0.7, (1, 0, 1)), (-1, 12.6, 5.0, 5.3, "#dfe6dd", 1, 0.3, (1, 1, 0)), (-1, 18.8, 4.8, 4.9, "#f0cdb0", 2, 0.7, (0, 1, 1)), (-1, 25.0, 5.0, 5.2, "#f3e3c6", 3, 0.3, (1, 0, 0)), (-1, 31.4, 5.0, 5.0, "#dfe6dd", 0, 0.7, (1, 0, 1)),
            (1, 8.2, 5.0, 5.2, "#f0cdb0", 1, 0.3, (1, 1, 0)), (1, 14.6, 4.8, 5.0, "#f3e3c6", 0, 0.7, (0, 0, 1)), (1, 20.8, 5.0, 5.4, "#dfe0e6", 3, 0.3, (1, 0, 1)), (1, 27.0, 5.0, 5.0, "#f3e3c6", 2, 0.7, (1, 1, 0)), (1, 33.2, 5.0, 5.2, "#f0cdb0", 0, 0.3, (0, 0, 1)))
    for k, (side, z, w, h, wall, roof, door, lit) in enumerate(rows):
        p.house(side * 3.75, z, w, h, 4.6, wall, ROOFS[roof], door, lit, turn=90 * side)
        x = side * 2.95
        gap = 0.62 * w * (1 if (door > 0.5) == (side > 0) else -1) * 0.5
        if k % 3 == 1:
            p.hedge(x, z + gap * 0.5, w * 0.62, 1.05, 0.4, turn=90 * side)
        else:
            p.garden_wall(x, z + gap * 0.5, w * 0.66, 1.1, ("#cfc5ba", "#d9b9a0")[k % 2], turn=90 * side)
        p.leaves(side * 3.2, 1.3, z + gap * 0.9, 1.5, 0.9, 60, GREENS, (0.12, 0.24))
        t = z - w * 0.5 - 0.35
        if k not in (0, 5):
            trunk(p, side * 3.6, t, 2.0, 0.24, y=0)
            p.crown(side * 3.6, 2.9, t, 2.3, 1.9, BLOSSOM if k in (1, 7) else GREENS, 20 + k, lumps=9)
    # poles with their wires, the mirror of the corner, what is left at the doors
    for x, z in ((-2.6, 9.6), (-2.6, 21.8), (-2.6, 34.0)):
        p.pole(x, z, 7.4)
    for y in (6.9, 7.15, 6.3):
        for z0, z1 in ((-2.0, 9.6), (9.6, 21.8), (21.8, 34.0)):
            p.wire((-2.6 + (y - 6.7), y + 0.1 * (z0 < 0), z0 if z0 > 0 else 1.2), (-2.6 + (y - 6.7), y, z1), 0.35, 0.022)
    p.wire((-2.9, 6.9, 9.6), (4.7, 5.2, 8.2), 0.4, 0.02)
    p.street_mirror(2.35, 11.3)
    p.postbox(2.3, 6.2)
    p.pot(-2.6, 8.0, 0.5, 0.4, CORAL)
    p.pot(2.5, 7.6, 0.55, 0.44, INDIGO)
    p.cat(1.55, 5.75)
    with p.at(-1.35, 15.5):
        p.taxi(0, 0, "#8fc0c4", CREAM, sign=False, turn=-84)
    p.person(0.55, 14.2, 1.62, BUTTER, INDIGO, "#5b3a34", bag=CORAL)
    p.street_lamp(2.6, 13.4, 4.6, reach=6.0, power=1.0)
    p.street_lamp(2.6, 25.0, 4.6, reach=7.0, power=1.0)
    p.lamp(-2.6, 2.2, 6.0, "#ffd9a0", reach=4.6, power=0.85, aim=(0.6, -0.8, 0), shadows=False)
    p.lamp(2.6, 2.3, 7.0, "#ffd9a0", reach=4.6, power=0.85, aim=(-0.6, -0.8, 0), shadows=False)
    p.lamp(0.2, 4.4, 4.0, "#ffd9a0", reach=5.4, power=0.6, aim=(0, -1, 0.3), shadows=False)
    x, y, z = {"noon": (-1.2, 3.4, 0.2), "afternoon": (4.0, 2.8, 0.8), "dawn": (-4.2, 2.2, 0.2)}.get(p.light.name, (-3.3, 3.3, -0.3))
    p.bough(x, y, z, 2.8, 1.7)
    p.clouds = [([(700, 300, 96), (830, 230, 126), (970, 310, 100)], 380), ([(300, 520, 44), (370, 496, 58), (446, 524, 46)], 556), ([(-250, 520, 90), (-150, 480, 120), (-40, 540, 80)], 580), ([(1290, 400, 130), (1420, 460, 150)], 560)]
    return p


def park(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=1090, eye=1.62, turn=0, lens=1.05, focus=(0, 1.6, 9), seed=183)
    p.spots = {"path": (0.15, 4.9), "swing": (-1.55, 6.3), "bench": (1.7, 6.5)}
    r = p.r
    grass, sand = "#a3c26f", "#ecd6a6"
    p.add((p.lay(-60, 0.4, 60, 80), grass), marks=[*p.dabs(260, -9, 9, 1.4, 30, grass, 0.0, 0.3)], casts=False)
    # the path that turns, and the sand of the games
    path = [(-0.95, 0.4), (-0.95, 5.0), (-0.75, 8.0), (-0.1, 11.0), (1.4, 14.0), (4.2, 17.0), (9.0, 19.0), (9.0, 21.0), (3.4, 19.0), (0.2, 15.6), (-1.0, 14.6), (-9, 14.6), (-9, 13.4), (-1.9, 13.2), (-1.5, 11.4), (-1.35, 9.6)]
    right = [(1.15, 0.4), (1.15, 5.0), (1.3, 8.0), (1.9, 10.6), (3.2, 13.2), (5.4, 15.6), (9.0, 17.4)]
    edge = [*path[:5], *path[5:7], *reversed(right)]
    p.add(([(x, 0.004, z) for x, z in edge], sand), marks=[(p.wobble(p.lay(x, z, x + r.uniform(0.15, 0.45), z + 0.05, 0.004), 0.03), mix(sand, r.choice(("#ffffff", "#c99a68")), 0.35)) for x, z in ((r.uniform(-0.8, 1.0), r.uniform(1.5, 10)) for _ in range(60))], casts=False)
    p.add(([(-3.1 + x * 1.0, 0.003, 9.2 + z) for x, z, _ in ring(0, 0, 0, 2.1, 30, 1.0)], sand), marks=p.dabs(24, -4.6, -1.6, 7.6, 10.8, sand, 0.003, 0.2), casts=False)
    p.add(([(3.6 + x * 1.25, 0.003, 10.4 + z) for x, z, _ in ring(0, 0, 0, 1.7, 30, 1.0)], sand), casts=False)
    # behind: the pond with the fountain, the woods and the city over them
    for i, (x, h, c) in enumerate(((-13, 13, "#cfc9cf"), (-8.5, 17, "#dfcfc0"), (-4, 12, "#c3cbd6"), (5, 15, "#d6c9c0"), (9.5, 19, "#c3cbd6"), (14, 13, "#dfcfc0"))):
        p.building(x, 58 + i % 3, 3.8, h, 4, c, 7, 4, awake=0.6, sides=False, casts=False, far=0.24)
    for x, y, z, w, h, s in ((-13, 4.5, 40, 14, 9, 3), (0, 3.6, 44, 13, 7, 5), (13, 4.6, 40, 14, 9, 8), (-8.5, 3.6, 29, 8, 6, 12), (9.5, 3.8, 30, 9, 6.4, 15)):
        p.crown(x, y, z, w, h, GREENS, s, takes=False, casts=False, far=0.08)
    p.fountain(-0.6, 17.2, 1.7)
    for x, z, h, w, c, s in ((-5.6, 15.5, 2.6, 4.8, GREENS, 21), (5.2, 14.0, 2.6, 4.6, BLOSSOM, 24), (-4.4, 21, 2.8, 5.2, BLOSSOM, 27), (3.6, 22, 2.8, 5.0, GREENS, 29), (-5.2, 8.8, 3.0, 4.6, GREENS, 33)):
        trunk(p, x, z, h, 0.36, lean=0.15 * (1 if x < 0 else -1))
        p.crown(x, h + 1.4, z + 0.05, w, w * 0.78, c, s, lumps=12)
        p.leaves(x * 0.95, h + 0.7, z - 0.3, w * 0.9, w * 0.4, 70, c, (0.12, 0.24), casts=False)
    # the games: the swing and the horse on the left, the slide on the right
    p.swing(-2.75, 9.3, 2.5, 2.15, CORAL)
    p.spring_horse(-1.75, 7.35, "#c98f72")
    p.slide(2.85, 10.0, 1.55, BUTTER, TEAL)
    p.bench(2.35, 6.9, 1.4, "#cf8f62", turn=16)
    p.bin(1.45, 7.6, TEAL)
    p.street_lamp(-1.55, 6.9, 3.7, reach=6.0, power=1.0, turn=180)
    p.street_lamp(1.75, 11.8, 3.9, reach=6.0, power=1.0)
    p.box(-2.55, 0, 5.75, 0.07, 1.15, 0.07, WOOD)
    p.box(-1.85, 0, 5.75, 0.07, 1.15, 0.07, WOOD)
    p.box(-2.65, 0.62, 5.7, 0.98, 0.5, 0.06, WOOD, top=PALE, marks=p.write("公園", -2.16, 0.73, 5.7, 0.28, CREAM))
    # flowers and tufts near the viewer
    for x, z, w in ((-2.0, 4.6, 1.3), (2.2, 5.0, 1.4), (-3.0, 6.6, 1.2), (3.6, 7.6, 1.4)):
        p.leaves(x, 0.14, z, w, 0.3, 60, ("#6fa06a", "#93b968", "#c6d680"), (0.09, 0.18))
        p.leaves(x, 0.25, z - 0.02, w * 0.9, 0.2, 16, (CORAL, CREAM, "#f0b4c0", BUTTER), (0.06, 0.1), casts=False)
    for x, z, c, sk in ((0.35, 12.6, CORAL, True), (0.85, 12.9, INDIGO, False)):
        p.person(x, z, 1.6, c, "#5f7fa8", ("#5b3a34", INK)[sk], skirt=sk)
    p.lamp(0.6, 3.6, 4.8, "#ffd9a0", reach=5.2, power=0.75, aim=(0, -1, 0.2), shadows=False)
    p.lamp(2.6, 3.2, 8.0, "#ffd9a0", reach=5.0, power=0.8, aim=(0, -1, 0.1), shadows=False)
    p.lamp(-0.6, 2.4, 16.0, "#ffe2b0", reach=6.0, power=0.9, aim=(0, -0.7, 0.6), shadows=False)
    # a great branch over the viewer, in the corner
    p.add(([(-3.4, 5.5, 5.6), (-1.0, 4.95, 5.6), (-0.95, 5.0, 5.6), (-3.4, 5.7, 5.6)], "#84605a"), casts=False)
    p.crown(-2.1, 5.3, 5.7, 2.6, 1.3, GREENS, 12, lumps=11, casts=False)
    p.leaves(-1.6, 4.85, 5.5, 2.7, 1.0, 90, GREENS, (0.09, 0.18), casts=False)
    x, y, z = {"noon": (-1.2, 3.4, 0.2), "afternoon": (4.0, 2.8, 0.8), "dawn": (-4.2, 2.2, 0.2)}.get(p.light.name, (-3.3, 3.3, -0.3))
    p.bough(x, y, z, 2.8, 1.7)
    p.clouds = CLOUDS
    return p
