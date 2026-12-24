"""A fire station and a factory of toys, outside and inside. Own design: their names are invented (さくら消防署, "Sakura fire station"; ひまわり工場, "sunflower factory")."""

from __future__ import annotations

from vectorframes.colour import mix, shadow
from vectorframes.place_town import cog
from vectorframes.places import Light, Place, ring
from vectorframes.scenery.shops import CLOUDS, branch, pavement
from vectorframes.scenery.temple import GREENS

WOOD, DARK, PALE, CREAM = "#c98f62", "#80594e", "#e0bd8c", "#fbf0d8"
RED, CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, WHITE, STEEL = "#d4543f", "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#f3f1ec", "#b9c3cf"


def glass(p: Place, x0: float, y0: float, x1: float, y1: float, on: float, cols: int = 2, rows: int = 1, frame: str = WHITE, z: float = 0.0) -> list:
    """Marks: a window with its gleam and its bars."""
    q, w, h = (x1 - x0) / 6, x1 - x0, y1 - y0
    out = [(p.front(x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, z), frame), (p.front(x0, y0, x1, y1, z), p.glow("#7f98b0", "#ffd98c", on)), ([(x0 + q, y0, z), (x0 + 2.2 * q, y0, z), (x0 + 4 * q, y1, z), (x0 + 2.8 * q, y1, z)], p.glow("#a9bfd0", "#ffe6b0", on))]
    return [*out, *((p.front(x0 + w * k / cols - 0.022, y0, x0 + w * k / cols + 0.022, y1, z), frame) for k in range(1, cols)), *((p.front(x0, y0 + h * k / rows - 0.022, x1, y0 + h * k / rows + 0.022, z), frame) for k in range(1, rows))]


def fire_station(light: str | Light = "morning") -> Place:
    Z = 9.6
    p = Place(light, horizon=1150, eye=1.55, turn=3, lens=1.12, focus=(0.4, 2.6, Z), seed=191)
    p.spots = {"pavement": (-0.85, 5.1), "engine": (-1.15, 7.4), "door": (3.0, 8.4)}
    pavement(p, 4.2, Z + 0.1, "#dcd3ca")
    p.building(-7.6, Z + 3, 4.4, 9, 5, "#d6c3b0", 4, 3, 0.5, awake=0.5, casts=False)
    p.building(8.6, Z + 3, 4.4, 8, 5, "#cdd0d3", 4, 3, 0.5, awake=0.5, casts=False)
    p.crown(-4.8, 4.0, 19, 6, 6, GREENS, 4, takes=False, casts=False)
    cx, w, h = 0.55, 7.8, 6.9
    a, b = -w / 2, w / 2
    wall, base = "#f0e2cc", "#c9705c"
    left, right, door = (-3.55, 0.02, -0.75, 3.35), (-0.35, 0.02, 2.45, 3.35), (2.8, 0.1, 3.62, 2.35)
    marks = [(p.front(a, 0, b, 3.75, 0), base), *((p.front(a, 0.25 * k, b, 0.25 * k + 0.014, 0), shadow(base, 0.18)) for k in range(1, 15)), (p.front(a, 3.68, b, 3.8, 0), CREAM)]
    for i in range(5):
        x = a + 0.45 + i * 1.46
        marks += glass(p, x, 4.85, x + 1.08, 6.1, (1, 0, 1, 1, 0)[i])
    with p.at(cx, Z):
        p.facade(0, 0, w, h, wall, (left, right, door), 4.4, 3.9, "#ead9bd", "#c9bfb4", d=6, marks=marks)
        with p.awake():
            p.fire_coats(-3.0, 3.8, 2)
            p.fire_engine(1.05, 0.7, "消防", 3.4)
            p.hose(-1.75, 4.34, 0.34, y=1.5)
            p.hose(-1.75, 4.34, 0.34, y=2.4)
            p.fire_pole(-2.0, 1.9, 3.9, 0.42)
        for q in (left, right):                                                  # the great doors, rolled up
            p.box(q[0] - 0.09, 0, -0.08, 0.12, 3.44, 0.1, CREAM)
            p.box(q[2] - 0.03, 0, -0.08, 0.12, 3.44, 0.1, CREAM)
            p.box(q[0] - 0.09, 2.98, -0.1, q[2] - q[0] + 0.18, 0.46, 0.14, "#dfe3e2", marks=[(p.front(q[0], 3.02 + 0.13 * k, q[2], 3.04 + 0.13 * k, -0.1), "#aeb9bf") for k in range(3)])
        for q, n in ((left, "1"), (right, "2")):
            p.add((ring((q[0] + q[2]) / 2, 3.21, -0.12, 0.19, 20), CREAM), *p.write(n, (q[0] + q[2]) / 2, 3.1, -0.125, 0.22, RED), casts=False)
        p.pane(3.21, 0, 0.82, 2.25, 1, 2, WHITE, 0.07, y=0.1)
        p.sign(-0.55, -0.16, 4.3, 0.7, "さくら消防署", RED, CREAM, 0.12, y=3.88, border=CREAM)
        p.drum(3.21, 2.62, -0.24, 0.14, 0.28, p.glow(CORAL, "#ff7a63"), n=14, bands=((0, 0.1, INK), (0.9, 1, INK)))
        p.box(a - 0.1, h, -0.12, w + 0.2, 0.22, 6, CREAM)
        # the tower where the hoses are dried, with its bell
        with p.at(2.55, 0.5):
            t = 9.2
            p.box(-1.1, h, 0, 2.2, t - h - 1.5, 2.2, base, side=shadow(base, 0.12), marks=[*((p.front(-1.1, h + 0.25 * k, 1.1, h + 0.25 * k + 0.014, 0), shadow(base, 0.18)) for k in range(1, 4))])
            p.box(-1.2, t - 1.5, -0.1, 2.4, 0.16, 2.4, CREAM)
            for x in (-1.05, 0.85):
                for z in (0.05, 1.95):
                    p.box(x, t - 1.34, z, 0.2, 1.3, 0.2, CREAM)
            p.drum(0, t - 0.86, 0.6, 0.46, 0.55, BUTTER, r2=0.22, n=16)
            p.box(-1.2, t - 0.1, -0.1, 2.4, 0.16, 2.4, CREAM)
            for s in (((-1.35, -0.25), (1.35, -0.25)), ((-1.35, -0.25), (-1.35, 2.45)), ((1.35, -0.25), (1.35, 2.45))):
                p.add(([(s[0][0], t, s[0][1]), (s[1][0], t, s[1][1]), (0, t + 1.3, 1.1)], "#7f8fb0"))
    # the yard: yellow lines, the hydrant, cones, a bench
    p.add((p.lay(-1.95, 5.6, 3.3, Z, 0.006), "#d3cac2"), marks=[(p.lay(x, 5.6, x + 0.1, Z, 0.006), BUTTER) for x in (-1.95, 0.45, 3.1)], casts=False)
    p.hydrant(-2.35, 5.9)
    p.cone(2.15, 5.7)
    p.cone(-1.75, 6.6)
    p.pot(3.35, 7.4, 0.6, 0.46, TEAL)
    p.flag(-3.0, 8.2, "火の用心", 2.2, 0.46, RED)
    p.lamp(cx - 1.6, 3.3, Z - 0.9, "#ffe0ae", reach=5.0, power=1.0, aim=(0, -0.8, -0.3), shadows=False)
    p.lamp(cx + 1.2, 3.3, Z - 0.9, "#ffe0ae", reach=5.0, power=1.0, aim=(0, -0.8, -0.3), shadows=False)
    p.lamp(0.0, 3.8, 4.4, "#ffd9a0", reach=5.0, power=0.7, aim=(0, -1, 0.3))
    p.lamp(cx, 5.6, Z - 1.2, "#ffc98a", reach=4.4, power=0.6, aim=(0, -0.3, 1), shadows=False)
    branch(p)
    p.clouds = CLOUDS
    return p


def fire_inside(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=850, eye=1.58, turn=-1, lens=0.92, focus=(0, 1.4, 5), seed=193, window="left", awake=0.45)
    p.spots = {"floor": (-0.62, 3.1), "engine": (-0.75, 4.7), "lockers": (-2.0, 5.6)}
    a, b, d, h = -3.5, 3.4, 9.0, 4.2
    with p.at(a, 1.0, turn=-90):
        p.crown(1.0, 1.8, 4.0, 4.6, 3.6, GREENS, 5, takes=False, casts=False)
        p.crown(5.4, 2.2, 5.0, 4.6, 3.6, GREENS, 8, takes=False, casts=False)
    slab = "#cfc6ba"
    floor = [(p.lay(a, 0.4, b, d), slab), *p.dabs(60, a, b, 1.6, d - 0.4, slab, 0.0, 0.12), *((p.lay(x, 0.4, x + 0.1, d), BUTTER) for x in (-0.55, 2.5)), *((p.lay(a, z, b, z + 0.025), shadow(slab, 0.15)) for z in (2.4, 4.4, 6.4))]
    p.room(a, b, d, h, floor, "#f0e2c8", "#ddd3c2", left=[(2.6, 1.7, 4.4, 3.3), (5.0, 1.7, 6.8, 3.3)], low=(1.15, "#c9705c"), over=[(p.lay(a, z, b, z + 0.16, h), "#b9a898") for z in (1.2, 3.0, 4.8, 6.6)])
    for z in (3.5, 5.9):
        p.pane(a + 0.02, z, 1.8, 1.6, 3, 2, INK, 0.05, False, y=1.7, turn=-90)
    # the engine, that waits; the pole; the coats in their lockers
    p.fire_engine(1.02, 5.3, "消防", 3.2, turn=8)
    p.fire_pole(-1.05, 6.1, h, 0.5)
    p.fire_coats(-2.35, d - 0.5, 4, 0.52)
    p.box(-3.35, 2.36, d - 0.04, 2.1, 0.44, 0.04, RED, marks=p.write("出動準備", -2.3, 2.45, d - 0.04, 0.26, CREAM, wide=1.8))
    p.clock(-2.3, d - 0.04, 0.27, y=3.3)
    p.hose(-0.6, d - 0.06, 0.34, y=1.55)
    p.hose(-0.6, d - 0.06, 0.34, y=2.45)
    p.drum(1.55, 3.55, d - 0.3, 0.26, 0.1, RED, n=20)
    p.box(0.1, 2.95, d - 0.04, 2.9, 0.62, 0.04, CREAM, marks=[(p.front(0.16, 3.01, 2.94, 3.51, d - 0.04), RED), *p.write("火の用心", 1.55, 3.09, d - 0.04, 0.34, CREAM, wide=2.4)])
    # on the wall of the left: a bench, barrels and boxes
    p.bench(-2.9, 4.6, 1.5, WOOD, turn=-90)
    p.barrel(-2.8, 3.35, RED, 0.7, 0.24)
    p.hydrant(-1.55, 3.9)
    p.crate(-2.05, 4.4, 0.6, 0.42, 0.45, label="119")
    p.cone(2.3, 4.5)
    p.add(([(-0.98 + x, 0.006, 6.6 + z) for x, z, _ in ring(0, 0, 0, 0.95, 28)], BUTTER), marks=[([(-0.98 + x, 0.006, 6.6 + z) for x, z, _ in ring(0, 0, 0, 0.85, 28)], slab)], casts=False)
    for x, z in ((-1.5, 3.2), (1.5, 3.2), (-1.5, 6.4), (1.5, 6.4)):
        p.tube(x, z, 1.5, y=h, light=False)
    p.lamp(-1.3, h - 0.3, 3.2, "#fff2da", reach=6.0, power=0.85 if p.light.lamps > 0.3 else 0.4, always=True)
    p.lamp(1.4, h - 0.3, 3.0, "#fff2da", reach=6.0, power=0.8 if p.light.lamps > 0.3 else 0.35, always=True, shadows=False)
    p.lamp(-1.6, h - 0.4, 6.6, "#fff2da", reach=6.0, power=0.85, aim=(0, -0.6, 0.6), shadows=False)
    p.lamp(1.4, h - 0.3, 7.6, "#ffe9c4", reach=5.0, power=0.8, aim=(0, -0.4, 0.8), shadows=False)
    return p


def factory(light: str | Light = "morning") -> Place:
    Z = 12.0
    p = Place(light, horizon=1140, eye=1.6, turn=-2, lens=1.08, focus=(0, 3.0, Z), seed=195)
    p.spots = {"yard": (0.3, 5.3), "door": (0.7, 9.6), "gate": (-1.35, 6.2)}
    r = p.r
    pavement(p, 3.6, 5.0, "#dccfc2")
    ground = "#d3c6b8"
    p.add((p.lay(-30, 4.6, 30, 60, 0.004), ground), marks=[*p.dabs(110, -7, 7, 4.9, 15, ground, 0.004, 0.2), (p.lay(-0.95, 4.6, -0.83, Z, 0.004), BUTTER), (p.lay(2.05, 4.6, 2.17, Z, 0.004), BUTTER)], casts=False)
    p.crown(-13, 4, 40, 16, 8, GREENS, 4, takes=False, casts=False, far=0.15)
    p.crown(13, 4, 40, 16, 8, GREENS, 9, takes=False, casts=False, far=0.15)
    brick, roof = "#cf8468", "#7f93ad"
    # the hall with its roof like a saw, and the chimneys behind it
    p.chimney(-3.6, Z + 6, 13.5, 0.62)
    p.chimney(-1.7, Z + 7, 11.8, 0.55, "#d3967c")
    cx, w, h = 0.2, 11.4, 5.2
    a, b = -w / 2, w / 2
    door = (-1.05, 0.02, 1.95, 3.3)
    marks = [*((p.wobble(p.front(u := a + r.randrange(int(w / 0.36)) * 0.36, v := r.randrange(26) * 0.2, min(b, u + 0.34), v + 0.18, 0), 0.006), mix(brick, r.choice(("#f3c09a", "#a35f50", "#e9a886")), r.uniform(0.15, 0.4))) for _ in range(190)), (p.front(a, 0, b, 0.4, 0), "#a9a09c"), (p.front(a, 3.95, b, 4.08, 0), CREAM)]
    for x0, on in ((-5.2, 1), (-3.2, 0), (2.5, 1), (4.2, 1)):
        marks += glass(p, x0, 1.2, x0 + 1.4, 3.3, on, 3, 4, CREAM)
    with p.at(cx, Z):
        p.facade(0, 0, w, h, brick, (door,), 4.6, 4.0, "#ead3ae", "#c9b59c", marks=marks, d=8)
        with p.awake():
            p.conveyor(0.9, 2.3, 5.0, speed=0.25)
            p.robot_arm(-0.35, 3.1, "#eda04c", 2.0)
            p.robot_arm(1.6, 3.1, "#eda04c", 2.0, side=-1)
            p.gears(0.2, 4.55, 0.5, y=2.7)
        p.box(door[0] - 0.12, 0, -0.1, 0.14, 3.42, 0.12, CREAM)
        p.box(door[2] - 0.02, 0, -0.1, 0.14, 3.42, 0.12, CREAM)
        p.box(door[0] - 0.12, 2.92, -0.14, door[2] - door[0] + 0.24, 0.52, 0.18, "#dfe3e2", marks=[(p.front(door[0], 2.97 + 0.14 * k, door[2], 2.99 + 0.14 * k, -0.14), "#aeb9bf") for k in range(3)])
        n = 4                                                                    # the saw of the roof: each tooth with its window
        for i in range(n):
            x0, x1 = a + w * i / n, a + w * (i + 1) / n
            tooth = [(x0, h, 0), (x1, h, 0), (x0 + 0.35, h + 1.75, 0)]
            p.add((tooth, mix(brick, "#ffffff", 0.06)), marks=[([(x0 + 0.42, h + 0.25, 0), (x0 + 1.9, h + 0.25, 0), (x0 + 0.6, h + 1.3, 0)], CREAM), ([(x0 + 0.5, h + 0.31, 0), (x0 + 1.72, h + 0.31, 0), (x0 + 0.64, h + 1.18, 0)], p.glow("#7f98b0", "#ffd98c", i % 2))])
            p.add(([(x1 + 0.05, h - 0.02, -0.25), (x1 + 0.05, h - 0.02, 8), (x0 + 0.33, h + 1.85, 8), (x0 + 0.33, h + 1.85, -0.25)], roof))
            p.add(([(x1 + 0.05, h - 0.02, -0.25), (x0 + 0.33, h + 1.85, -0.25), (x0 + 0.33, h + 1.68, -0.25), (x1 - 0.25, h - 0.02, -0.25)], mix(roof, "#ffffff", 0.3)))
        p.box(a - 0.1, h - 0.14, -0.2, w + 0.2, 0.16, 0.2, CREAM)
        p.sign(0.45, -0.24, 4.6, 0.8, "ひまわり工場", TEAL, CREAM, 0.14, y=4.18, border=CREAM)
        p.add(*cog(-2.55, 4.58, -0.26, 0.52, BUTTER, 11), casts=False)
    # the yard: the tanks with their pipe, barrels, boxes, the forklift, the fence
    p.silo(4.3, 9.0, 5.2, 0.85)
    p.silo(6.2, 9.6, 4.4, 0.85, band=TEAL)
    p.box(2.4, 4.0, 10.2, 2.0, 0.2, 0.2, STEEL)
    p.box(2.4, 4.0, 10.2, 0.2, 0.2, 1.8, STEEL)
    for x, z, c in ((-3.3, 9.2, TEAL), (-2.7, 9.0, CORAL), (-3.05, 8.5, BUTTER)):
        p.barrel(x, z, c)
    for x, y, z, s in ((-4.4, 0, 9.6, 0.8), (-4.35, 0.62, 9.65, 0.66), (2.75, 0, 9.4, 0.8), (3.5, 0, 9.3, 0.7), (3.0, 0.62, 9.45, 0.66)):
        p.crate(x, z, s, s * 0.76, s * 0.8, y=y)
    p.forklift(-1.75, 8.0)
    for s in (-1, 1):
        for i in range(5):
            x = s * (2.35 + i * 1.3) + 0.3
            p.railing(x + s * 0.65, 5.3, 1.3, 1.15, "#8fa1ad", 0.16, 2)
    p.hedge(3.5, 5.7, 2.4, 0.7, 0.5)
    p.hedge(-3.6, 5.7, 2.4, 0.7, 0.5)
    p.street_lamp(3.0, 7.6, 4.4, reach=6.4, power=1.0)
    p.lamp(0.6, 3.5, Z - 1.0, "#ffe0ae", reach=6.0, power=1.0, aim=(0, -0.8, -0.3), shadows=False)
    p.lamp(-2.8, 3.6, 8.6, "#ffd9a0", reach=5.4, power=0.8, aim=(0, -0.9, 0.3), shadows=False)
    p.lamp(0.2, 3.8, 4.4, "#ffd9a0", reach=5.0, power=0.7, aim=(0, -1, 0.3), shadows=False)
    p.lamp(0.6, 5.4, Z - 1.6, "#ffd9a0", reach=5.0, power=0.6, aim=(0, -0.1, 1), shadows=False)
    branch(p)
    p.clouds = CLOUDS
    return p


def factory_inside(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=850, eye=1.62, turn=2, lens=0.92, focus=(0, 1.4, 5), seed=197, window="left", awake=0.35)
    p.spots = {"floor": (0.55, 2.75), "belt": (-0.2, 5.0), "panel": (1.95, 4.7)}
    a, b, d, h = -4.0, 4.2, 10.5, 5.0
    with p.at(a, 1.0, turn=-90):
        p.crown(2.0, 2.4, 6.0, 5.6, 4.4, GREENS, 5, takes=False, casts=False)
        p.crown(7.4, 2.6, 6.0, 5.6, 4.4, GREENS, 8, takes=False, casts=False)
    slab, wall = "#cdbfae", "#efd6b0"
    floor = [(p.lay(a, 0.4, b, d), slab), *p.dabs(80, a, b, 1.6, d - 0.4, slab, 0.0, 0.14), *((p.lay(-0.55 + s, 0.4, -0.45 + s, d), BUTTER) for s in (0.0, 2.1)), *((p.lay(a, z, b, z + 0.025), shadow(slab, 0.15)) for z in (2.6, 4.8, 7.0))]
    p.room(a, b, d, h, floor, wall, "#d9c4a6", left=[(2.4 + k * 2.5, 1.9, 4.3 + k * 2.5, 4.2) for k in range(3)], low=(1.2, "#6f9a96"), over=[(p.lay(a, z, b, z + 0.18, h), "#a98f7c") for z in (1.2, 3.2, 5.2, 7.2, 9.2)])
    for k in range(3):
        p.pane(a + 0.02, 3.35 + k * 2.5, 1.9, 2.3, 4, 4, INK, 0.05, False, y=1.9, turn=-90)
    # at the end: the great wheels, the tanks, the pipes, the gallery
    p.gears(-1.0, d - 0.12, 0.85, y=2.7)
    p.silo(-3.0, d - 2.2, 3.9, 0.75, band=CORAL, legs=0.6)
    p.silo(2.85, d - 2.2, 3.9, 0.75, band=BUTTER, legs=0.6)
    p.box(-2.3, 3.5, d - 1.5, 4.5, 0.18, 0.18, TEAL)
    p.box(0.75, 3.5, d - 1.5, 0.18, 0.18, 1.5, TEAL)
    for x in (-2.0, 1.8):
        p.drum(x, 3.48, d - 1.41, 0.17, 0.22, BUTTER, n=12)
    p.box(1.25, 1.5, d - 0.05, 1.1, 0.75, 0.05, CREAM, marks=[(p.front(1.3, 1.95, 2.3, 2.2, d - 0.05), LEAF), *p.write("安全第一", 1.8, 2.0, d - 0.05, 0.16, CREAM, wide=0.86), *((p.front(1.4, 1.83 - 0.11 * k, 2.2 - 0.1 * k, 1.87 - 0.11 * k, d - 0.05), INK) for k in range(3))])
    # the machine out of which the boxes come, the two belts and the arms that work
    with p.at(-3.0, 6.4):
        p.box(-0.95, 0, 0, 1.6, 2.3, 1.5, TEAL, side=shadow(TEAL, 0.12), top=mix(TEAL, "#ffffff", 0.3), marks=[(p.front(-0.85, 1.55, 0.55, 2.15, 0), INK), *cog(-0.5, 1.85, 0, 0.24, BUTTER, 9), *cog(-0.05, 1.8, 0, 0.18, CORAL, 8), (p.front(0.2, 1.65, 0.48, 2.05, 0), p.glow("#8fd3c4", "#8fd3c4")), (p.front(-0.95, 0, 0.65, 0.12, 0), INK)])
        p.drum(0.05, 2.3, 0.6, 0.2, 0.7, STEEL, n=12, bands=((0.75, 0.85, CORAL),))
        p.steam(0.05, 0.6, 0.7, 0.07, 3, y=3.05)
    p.conveyor(0.6, 6.7, 6.6, 0.7, 0.86, 0.3, 0.8, ("robot", "robot", "", "robot", "open"))
    p.robot_arm(-0.7, 7.5, "#eda04c", 2.3)
    p.robot_arm(1.9, 7.5, "#eda04c", 2.3, side=-1)
    p.conveyor(-2.35, 4.15, 3.2, 0.62, 0.8, 0.25, 0.72, ("box", "box", "can", "box"))
    p.control_panel(2.0, 5.0, 1.2, 1.02, turn=14)
    p.barrel(-3.25, 5.4, CORAL)
    for x, y, z, s in ((2.55, 0, 3.75, 0.74), (2.6, 0.57, 3.8, 0.6), (3.1, 0, 5.9, 0.8), (3.15, 0.61, 5.95, 0.66)):
        p.crate(x, z, s, s * 0.76, s * 0.8, y=y)
    for x, z in ((-1.7, 3.6), (1.4, 3.6), (-0.2, 6.2)):
        p.ceiling_lamp(x, z, 0.36, 0.26, 0.9, TEAL, "#ffe3aa", y=h, light=False)
        p.lamp(x, h - 1.25, z, "#ffe2b0", reach=5.4, power=0.9 if p.light.lamps > 0.3 else 0.35, always=True, shadows=x > 1)
    p.lamp(-1.0, 4.2, 8.6, "#ffdca6", reach=5.4, power=0.85, aim=(0, -0.5, 0.6), shadows=False)
    p.lamp(2.0, 4.2, 8.0, "#ffdca6", reach=5.4, power=0.8, aim=(0, -0.5, 0.6), shadows=False)
    return p
