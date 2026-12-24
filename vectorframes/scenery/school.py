"""A Japanese school: from its gate, a classroom and the corridor. Own design: さくら小学校 is "Sakura primary school"."""

from __future__ import annotations

from vectorframes.colour import mix, shadow
from vectorframes.places import Light, Place, ring
from vectorframes.scenery.shops import CLOUDS, branch
from vectorframes.scenery.temple import BLOSSOM, GREENS, paving, petals, trunk

WOOD, DARK, PALE, CREAM = "#c98f62", "#80594e", "#e0bd8c", "#fbf0d8"
CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, PINK, WHITE, STEEL = "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#e08fa3", "#f3f1ec", "#b9c3cf"


def school(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=1130, eye=1.55, turn=-2, lens=1.08, focus=(-0.4, 3.2, 14), seed=151)
    p.spots = {"gate": (0.35, 5.0), "yard": (-0.9, 8.6), "left": (-1.0, 5.9)}
    sand = "#e6d3ae"
    p.add((p.lay(-30, 0.4, 30, 60), sand), marks=[*p.dabs(120, -8, 8, 7.4, 17, sand, 0.0, 0.22), (p.lay(-30, 0.4, 30, 6.9), "#cfc6c2"), *paving(p, -5, 5, 2.4, 6.7, 0.9, 0.6, "#dcd2c6"), *paving(p, -1.5, 1.7, 6.9, 18, 0.8, 0.6, "#eadfca")], casts=False)
    p.crown(-13, 5, 36, 12, 10, GREENS, 3, takes=False, casts=False, far=0.15)
    p.crown(13, 5, 36, 12, 10, GREENS, 7, takes=False, casts=False, far=0.15)
    # the building: two wings of windows and the body of the clock in the middle
    cream, roof = "#f3e4c6", "#8a7f9c"
    Z = 19.0
    p.building(-7.4, Z + 1.0, 11.0, 9.6, 6, cream, 3, 7, 0.4, awake=0.35, glass="#7f9fb8", roof=roof)
    p.building(7.8, Z + 1.0, 11.0, 9.6, 6, cream, 3, 7, 0.4, awake=0.35, glass="#7f9fb8", roof=roof)
    for x in (-7.4, 7.8):
        p.box(x - 5.6, 9.6, Z + 0.8, 11.2, 0.3, 6.4, "#cdbda4")
    with p.at(0.1, Z):
        holes = ((-1.5, 0.35, 1.5, 3.0),)
        marks = []
        for j in range(2):
            for x in (-1.15, 1.15):
                y = 4.1 + j * 2.4
                on = (j + (x > 0)) % 2
                marks += [(p.front(x - 0.86, y - 0.07, x + 0.86, y + 1.42, 0), WHITE), (p.front(x - 0.79, y, x + 0.79, y + 1.35, 0), p.glow("#7f9fb8", "#ffd98c", on)), ([(x - 0.6, y, 0), (x - 0.3, y, 0), (x + 0.1, y + 1.35, 0), (x - 0.2, y + 1.35, 0)], p.glow("#a9c3d3", "#ffe9b8", on)), (p.front(x - 0.03, y, x + 0.03, y + 1.35, 0), WHITE)]
        p.facade(0, 0, 5.2, 11.6, "#f7ecd4", holes, 3.0, 3.2, "#efdcb6", "#c99a6c", marks=marks, d=6)
        with p.awake():
            p.shoe_lockers(-0.95, 1.8, 1.1, 1.5)
            p.shoe_lockers(0.95, 1.8, 1.1, 1.5)
        p.pane(0, 0, 3.0, 2.65, 4, 1, "#8fa1ad", 0.08, y=0.35)
        for k in range(3):
            p.box(-2.1, 0, -1.3 + k * 0.36, 4.2, 0.115 * (k + 1), 0.36, "#d3c7b8", top="#e9dfd0")
        p.box(-2.5, 3.1, -1.5, 5.0, 0.3, 1.5, roof, top=mix(roof, "#ffffff", 0.2))
        for x in (-2.2, 2.0):
            p.box(x, 0.3, -1.3, 0.2, 2.8, 0.2, CREAM)
        p.add(([(-2.9, 11.6, -0.2), (2.9, 11.6, -0.2), (0, 13.6, -0.2)], "#f7ecd4"), marks=[([(-2.9, 11.6, -0.2), (2.9, 11.6, -0.2), (2.4, 11.95, -0.2), (-2.4, 11.95, -0.2)], "#e3d0ac")])
        for s in (-1, 1):
            p.add(([(0, 13.85, -0.5), (0, 13.85, 6), (s * 3.2, 11.5, 6), (s * 3.2, 11.5, -0.5)], roof))
            p.add(([(0, 13.85, -0.5), (s * 3.2, 11.5, -0.5), (s * 3.2, 11.3, -0.5), (0, 13.62, -0.5)], shadow(roof, 0.15)))
        p.clock(0, -0.08, 0.86, y=10.2)
    # the wall and its gate, with the name; trees in blossom at both sides
    wall = "#d9c7ae"
    for x0, x1 in ((-14, -2.2), (2.4, 14)):
        p.box(x0, 0, 7.2, x1 - x0, 1.05, 0.25, wall, top="#eadcc6", marks=[(p.front(x0, 0, x1, 0.16, 7.2), shadow(wall, 0.2))])
    for x in (-2.2, 2.4):
        p.box(x - 0.3, 0, 6.95, 0.6, 2.05, 0.6, "#c98f72", side=shadow("#c98f72", 0.12), marks=[(p.front(x - 0.3, 0.17 * k, x + 0.3, 0.17 * k + 0.012, 6.95), "#a9705a") for k in range(1, 12)])
        p.box(x - 0.36, 2.05, 6.89, 0.72, 0.14, 0.72, CREAM)
        p.drum(x, 2.19, 7.25, 0.14, 0.26, p.glow(CREAM, "#ffe3a8"), r2=0.17, n=12)
    p.box(-2.36, 0.62, 6.9, 0.32, 1.3, 0.05, CREAM, marks=p.write("さくら小学校", -2.2, 1.88, 6.9, 0.2, INK, down=True, wide=1.2))
    p.box(1.5, 0, 7.3, 0.6, 1.1, 0.06, "#6d8fa3", marks=[(p.front(1.5 + 0.12 * k, 0.1, 1.55 + 0.12 * k, 1.0, 7.3), "#a9c0cc") for k in range(1, 5)])
    for x, z, s in ((-4.3, 9.2, 3), (4.7, 9.6, 6), (-6.4, 13.4, 9), (6.9, 13.8, 12)):
        trunk(p, x, z, 3.2, 0.4, lean=0.2 * (1 if x < 0 else -1))
        p.crown(x, 4.4, z + 0.1, 4.6, 3.2, BLOSSOM, s, lumps=12, casts=False)
        p.crown(x * 0.93, 3.9, z - 0.3, 3.4, 2.1, BLOSSOM, s + 30, lumps=10)
        p.leaves(x * 0.92, 3.5, z - 0.4, 3.8, 1.8, 90, BLOSSOM, (0.11, 0.22), casts=False)
    for x, z, c, below, back, bag, sk in ((-0.55, 11.6, WHITE, INDIGO, True, CORAL, False), (0.15, 11.9, WHITE, INDIGO, True, "#6d5148", True), (1.0, 14.2, CREAM, INDIGO, True, CORAL, True), (-1.0, 15.4, WHITE, INK, True, INDIGO, False)):
        p.person(x, z, 1.32, c, below, ("#5b3a34", INK)[int(z) % 2], bag=bag, back=back, skirt=sk)
    petals(p, 90, -3, 3, 3.0, 12)
    p.lamp(-1.9, 2.4, 6.6, "#ffd9a0", reach=4.4, power=0.9, aim=(0.4, -0.85, -0.3), shadows=False)
    p.lamp(2.2, 2.4, 6.6, "#ffd9a0", reach=4.4, power=0.9, aim=(-0.4, -0.85, -0.3), shadows=False)
    p.lamp(0.1, 2.9, Z - 1.4, "#ffe0a8", reach=6.5, power=1.0, aim=(0, -0.8, -0.6), shadows=False)
    p.lamp(0.3, 4.0, 4.0, "#ffd9a0", reach=5.0, power=0.7, aim=(0, -1, 0.3), shadows=False)
    branch(p)
    p.clouds = CLOUDS
    return p


def yard(p: Place, x: float, w: float = 9) -> None:
    """What is seen from the first floor of a school, through the windows of the left: the tops of the cherry trees."""
    with p.at(x, 0, turn=-90):
        p.add((p.lay(-3, 0.5, w + 6, 40, -3.2), "#e6d3ae"), casts=False, takes=False)
        p.building(4, 34, 14, 6, 3, "#dfd3c6", 4, 7, awake=0.4, sides=False, casts=False, far=0.2, y=-3.2)
        for i in range(int(w / 2.2) + 2):
            p.crown(-1 + i * 2.7, 0.15 + (i % 2) * 0.35, 5.2 + i % 2, 3.4, 2.4, BLOSSOM if i % 3 else GREENS, 4 + i, takes=False, casts=False)


def classroom(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=850, eye=1.55, turn=-2, lens=0.92, focus=(0, 1.2, 4.5), seed=153, window="left", awake=0.3)
    p.spots = {"front": (-0.05, 4.75, 0.14), "aisle": (0.1, 2.75), "board": (1.15, 5.45, 0.14)}
    a, b, d, h = -2.95, 2.85, 6.6, 3.0
    yard(p, a)
    wall = "#f3e6cb"
    windows = [(1.4, 0.95, 3.1, 2.45), (3.5, 0.95, 5.2, 2.45)]
    p.room(a, b, d, h, "boards", wall, "#eee6d6", left=windows, low=(0.92, "#d3a878"), over=[(p.lay(a, z, b, z + 0.02, h), "#d8cdb8") for z in (1, 2, 3, 4, 5, 6)] + [(p.lay(x, -1.4, x + 0.02, d, h), "#d8cdb8") for x in (-2, -1, 0, 1, 2)])
    for z0, _, z1, _ in windows:
        p.pane(a + 0.02, (z0 + z1) / 2, z1 - z0, 1.5, 2, 2, "#a9b9bf", 0.05, False, y=0.95, turn=-90)
    p.curtain(a + 0.12, 3.3, 0.36, 1.75, CREAM, 4, y=0.85, turn=-90)
    p.curtain(a + 0.12, 5.4, 0.36, 1.75, CREAM, 4, y=0.85, turn=-90)
    # the platform, the board, the desk of who teaches
    p.box(a, 0, 4.55, b - a, 0.14, d - 4.55, "#c98f62", top="#dba774")
    p.blackboard(-0.1, d - 0.06, 4.1, 1.25, ("おはよう", "漢字 火水木"), "十二月", y=1.05)
    p.box(1.35, 0.14, 4.95, 0.95, 0.76, 0.5, WOOD, side=shadow(WOOD, 0.12), top=PALE, marks=[(p.front(1.41, 0.22, 2.24, 0.84, 4.95), mix(WOOD, "#ffffff", 0.16))])
    p.vase(2.1, 5.15, 0.24, INDIGO, PINK, y=0.9)
    p.goods(1.45, 1.85, 0.9, 0.24, 5.2, "books")
    p.clock(-0.1, d - 0.03, 0.17, y=2.62)
    p.box(-1.2, 2.45, d - 0.02, 0.5, 0.36, 0.02, CREAM, marks=p.write("夢", -0.95, 2.51, d - 0.02, 0.26, INK))
    p.box(0.5, 2.45, d - 0.02, 0.5, 0.36, 0.02, CREAM, marks=p.write("友", 0.75, 2.51, d - 0.02, 0.26, INK))
    # on the wall of the right: the sliding door and what the children painted
    with p.at(b - 0.02, 5.0, turn=90):
        p.box(-0.5, 0.14, -0.03, 1.0, 1.95, 0.03, PALE, marks=[(p.front(-0.36, 1.05, 0.36, 1.9, -0.03), p.glow("#cfe0e0", "#fff0c8")), (p.front(-0.42, 0.75, -0.36, 1.05, -0.03), INK)])
    with p.at(b - 0.02, 3.2, turn=90):
        p.box(-1.0, 1.15, -0.02, 2.0, 1.1, 0.02, "#c99a68", marks=[f for i in range(6) for f in picture(p, -0.92 + (i % 3) * 0.62, 1.22 + (i // 3) * 0.5, i)])
        p.box(-1.0, 0, -0.36, 2.0, 0.85, 0.36, "#d9ac78", top=PALE, marks=[(p.front(-0.96 + i * 0.4, 0.08 + j * 0.38, -0.6 + i * 0.4, 0.42 + j * 0.38, -0.36), shadow("#d9ac78", 0.4)) for i in range(5) for j in range(2)] + [(p.front(-0.9 + i * 0.4, 0.08 + j * 0.38, -0.66 + i * 0.4, 0.3 + j * 0.38, -0.36), (CORAL, INK, INDIGO)[(i + j) % 3]) for i in range(5) for j in range(2) if (i * 3 + j) % 4])
    # the desks of the pupils, in rows that look at the board
    for j, z in enumerate((2.55, 3.55)):
        for i, x in enumerate((-1.85, -0.92, 0.95, 1.85)):
            p.school_desk(x, z, stuff=(i * 2 + j) % 3)
    p.tube(-1.2, 2.6, 1.5, y=h, reach=5.0, day=0.4, power=0.8)
    p.tube(1.2, 2.6, 1.5, y=h, reach=5.0, day=0.35, power=0.7)
    p.tube(-1.2, 4.6, 1.5, y=h, light=False)
    p.tube(1.2, 4.6, 1.5, y=h, light=False)
    p.lamp(0, 2.7, 5.0, "#fff4de", reach=4.2, power=0.8, aim=(0, -0.6, 0.6), shadows=False)
    return p


def picture(p: Place, x: float, y: float, i: int) -> list:
    """Marks: a drawing by a child."""
    w, h = 0.52, 0.42
    f = lambda a, b, c, d, k: (p.front(x + a * w, y + b * h, x + c * w, y + d * h, -0.02), k)
    out = [f(0, 0, 1, 1, "#fdf8ea"), f(0.06, 0.06, 0.94, 0.94, ("#a9d3e6", "#f7dc96", "#f3c3b0", "#bfe0c4", "#cfc3e6", "#a9d3e6")[i])]
    if i % 3 == 0:
        return [*out, f(0.06, 0.06, 0.94, 0.3, LEAF), f(0.3, 0.25, 0.65, 0.55, CORAL), ([(x + 0.25 * w, y + 0.55 * h, -0.02), (x + 0.7 * w, y + 0.55 * h, -0.02), (x + 0.475 * w, y + 0.8 * h, -0.02)], DARK), (ring(x + 0.82 * w, y + 0.78 * h, -0.02, 0.04, 12), BUTTER)]
    if i % 3 == 1:
        return [*out, (ring(x + 0.5 * w, y + 0.52 * h, -0.02, 0.1, 16), "#e98f5a"), (ring(x + 0.45 * w, y + 0.57 * h, -0.02, 0.012, 8), INK), (ring(x + 0.57 * w, y + 0.57 * h, -0.02, 0.012, 8), INK), *(([(x + (0.5 + s * 0.15) * w, y + 0.68 * h, -0.02), (x + (0.5 + s * 0.2) * w, y + 0.88 * h, -0.02), (x + (0.5 + s * 0.05) * w, y + 0.75 * h, -0.02)], "#e98f5a") for s in (-1, 1))]
    return [*out, f(0.47, 0.1, 0.52, 0.5, "#5f9069"), *((ring(x + 0.5 * w + dx, y + 0.62 * h + dy, -0.02, 0.045, 12), PINK) for dx, dy in ((-0.05, 0), (0.05, 0), (0, 0.05), (0, -0.05))), (ring(x + 0.5 * w, y + 0.62 * h, -0.02, 0.028, 10), BUTTER)]


def school_corridor(light: str | Light = "afternoon") -> Place:
    p = Place(light, horizon=840, eye=1.55, turn=2, lens=0.92, focus=(0, 1.2, 5), seed=155, window="left", awake=0.25)
    p.spots = {"corridor": (0.1, 2.95), "window": (-0.95, 4.2), "door": (1.05, 4.6)}
    a, b, d, h = -1.75, 1.85, 15.0, 2.9
    yard(p, a, 16)
    wall = "#f3e6cb"
    windows = [(1.3 + k * 2.3, 0.95, 3.0 + k * 2.3, 2.4) for k in range(6)]
    p.room(a, b, d, h, "boards", wall, "#eee6d6", left=windows, low=(0.92, "#d3a878"), over=[(p.lay(a, z, b, z + 0.02, h), "#d8cdb8") for z in range(1, 15)])
    for z0, _, z1, _ in windows:
        p.pane(a + 0.02, (z0 + z1) / 2, z1 - z0, 1.45, 2, 2, "#a9b9bf", 0.05, False, y=0.95, turn=-90)
    # the classrooms: sliding doors, high windows, the plate of each one
    for k in range(3):
        z = 4.6 + k * 4.0
        with p.at(b - 0.02, z, turn=90):
            for x in (-0.46, 0.46):
                p.box(x - 0.45, 0, -0.03 - 0.02 * (x > 0), 0.9, 2.05, 0.03, PALE, side=shadow(PALE, 0.15), marks=[(p.front(x - 0.33, 1.05, x + 0.33, 1.92, -0.03 - 0.02 * (x > 0)), p.glow("#cfe0e0", "#fff0c8", k % 2)), (p.front(x - 0.02, 1.05, x + 0.02, 1.92, -0.03 - 0.02 * (x > 0)), PALE), (p.front(x + (0.34 if x < 0 else -0.38), 0.8, x + (0.38 if x < 0 else -0.34), 1.0, -0.03 - 0.02 * (x > 0)), INK)])
            p.box(-1.0, 2.05, -0.06, 2.0, 0.08, 0.06, WOOD)
        p.box(b - 0.62, 2.28, z - 0.9, 0.58, 0.24, 0.05, CREAM, marks=[(p.front(b - 0.62, 2.28, b - 0.04, 2.32, z - 0.9), CORAL), *p.write(("一年一組", "一年二組", "一年三組")[k], b - 0.33, 2.36, z - 0.9, 0.12, INK, wide=0.5)])
    # between them: what was painted, a tap to drink, umbrellas
    with p.at(b - 0.02, 2.75, turn=90):
        p.box(-0.62, 1.1, -0.02, 1.24, 1.05, 0.02, "#c99a68", marks=[f for i in range(4) for f in picture(p, -0.56 + (i % 2) * 0.6, 1.16 + (i // 2) * 0.49, i)])
    with p.at(b - 0.02, 6.7, turn=90):
        p.box(-0.8, 0.55, -0.45, 1.6, 0.3, 0.45, WHITE, side="#e3ded2", top="#cfe0e0")
        p.box(-0.7, 0, -0.35, 1.4, 0.55, 0.35, "#a9cdbf")
        for x in (-0.5, 0, 0.5):
            p.box(x - 0.015, 0.95, -0.2, 0.03, 0.12, 0.2, STEEL)
    p.shoe_lockers(a + 0.4, 9.2, 1.6, 0.85, 0.34, rows=3, turn=-90)
    for x, z, c, back, sk in ((-0.35, 10.6, WHITE, True, True), (0.25, 11.0, WHITE, True, False)):
        p.person(x, z, 1.35, c, INDIGO, ("#5b3a34", INK)[sk], back=back, skirt=sk, bag=CORAL if sk else INDIGO)
    # at the end: a double door with its light
    p.box(-0.75, 0, d - 0.05, 1.6, 2.15, 0.05, "#8fb3b0", marks=[(p.front(-0.65 + k * 0.78, 0.9, -0.03 + k * 0.78, 2.0, d - 0.05), p.glow("#cfe0e0", "#fff0c8")) for k in range(2)] + [(p.front(0.04, 0, 0.06, 2.15, d - 0.05), INK)])
    p.box(-0.35, 2.3, d - 0.06, 0.8, 0.28, 0.05, p.glow(LEAF, "#a9e08c"), marks=p.write("出口", 0.05, 2.35, d - 0.06, 0.18, CREAM))
    for z in (2.4, 5.0, 7.6, 10.4):
        p.tube(0, z, 1.3, y=h, light=False)
    p.lamp(0, h - 0.14, 2.8, "#fff4de", reach=4.8, power=0.8)
    p.lamp(0, h - 0.14, 5.8, "#fff4de", reach=5.2, power=0.7, shadows=False)
    p.lamp(0, h - 0.14, 10.0, "#fff4de", reach=6.0, power=0.7, shadows=False)
    return p
