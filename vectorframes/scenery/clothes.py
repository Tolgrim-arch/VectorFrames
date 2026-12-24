"""A shop of clothes, outside and inside. Own design: its name is invented (こもれび, "the light between the leaves")."""

from __future__ import annotations

from vectorframes.colour import mix, shadow
from vectorframes.places import Light, Place, ring
from vectorframes.scenery.shops import CLOUDS, branch, pavement
from vectorframes.scenery.temple import GREENS

WOOD, DARK, PALE, CREAM = "#c98f62", "#80594e", "#e0bd8c", "#fbf0d8"
CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, PINK = "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#e08fa3"


def clothes_shop(light: str | Light = "morning") -> Place:
    Z = 7.3
    p = Place(light, horizon=1160, eye=1.55, turn=-5, lens=1.16, focus=(-0.7, 2.1, Z), seed=171)
    p.spots = {"pavement": (0.45, 5.1), "door": (0.55, 6.5), "window": (-1.6, 5.9)}
    r = p.r
    pavement(p, 4.4, Z + 0.1, "#ecdccb")
    p.building(-6.7, Z + 1.0, 4.4, 8.4, 4, "#d9b9a2", 3, 2, 0.6, awake=0.5)
    p.building(5.0, Z + 0.9, 4.4, 6.2, 4, "#c9d0cf", 2, 2, 0.6, awake=0.5)
    p.crown(5.6, 5.0, 19, 9, 7, GREENS, 4, takes=False, casts=False, far=0.1)
    cx, w, h = -0.75, 5.4, 6.0
    a, b = -w / 2, w / 2
    paint, wall = "#5f9a92", "#f2dcc4"
    show, door = (-2.35, 0.5, 0.65, 2.65), (1.0, 0.08, 2.1, 2.45)
    front = [(p.front(a, 0, b, 3.05, 0), paint), *((p.front(x0, y0, x1, y1, 0), mix(paint, "#ffffff", 0.13)) for x0, y0, x1, y1 in ((-2.3, 0.14, -0.9, 0.42), (-0.8, 0.14, 0.6, 0.42), (2.25, 0.2, 2.58, 2.8))), (p.front(a, 0, b, 0.1, 0), shadow(paint, 0.35)), *((p.wobble(p.front(u := r.uniform(a, b - 0.8), v := r.uniform(3.6, 5.8), u + 0.7, v + 0.1, 0), 0.02), mix(wall, "#d99a7c", 0.2)) for _ in range(14))]
    with p.at(cx, Z):
        p.facade(0, 0, w, h, wall, (show, door), 2.5, 2.85, "#f6e2c6", "#d6a87c", marks=front)
        with p.awake():
            p.box(-2.4, 0.08, 0.02, 3.1, 0.42, 0.95, CREAM, top="#fff8ea")                     # the stage of the window
            p.mannequin(-1.85, 0.42, 1.72, "coat", CORAL, "trousers", INDIGO, hat=INK, scarf=BUTTER, y=0.5)
            p.mannequin(-0.95, 0.5, 1.66, "dress", TEAL, "", y=0.5)
            p.mannequin(0.05, 0.4, 1.7, "shirt", CREAM, "skirt", PINK, scarf=INDIGO, y=0.5)
            p.handbag(-1.4, 0.24, 0.26, BUTTER, y=0.5)
            p.shoes(-0.48, 0.24, CORAL, y=0.5)
            p.plant(0.48, 0.6, 0.6, 0.2, TEAL, y=0.5)
            p.rail(-1.2, 2.1, 1.9, 1.75, "coat dress shirt")
            p.shelf(0.35, 2.2, 0.9, 2.2, 0.28, 5, PALE, ("bags", "boxes"))
            p.rail(1.6, 1.95, 1.0, 1.55, "dress tee")
        for x, y in ((-1.7, 2.2), (-0.85, 2.3), (0.0, 2.2)):
            p.box(x - 0.008, y + 0.2, 0.6, 0.016, 0.4, 0.016, INK, casts=False)
            p.drum(x, y, 0.6, 0.12, 0.2, p.glow(BUTTER, "#ffe3a0"), r2=0.05, n=12)
        p.lamp(-0.85, 2.7, 0.4, "#ffdca6", reach=4.2, power=0.95 if p.light.lamps > 0.3 else 0.8, always=True, shadows=False)
        p.pane(-0.85, 0, 3.0, 2.15, 1, 1, CREAM, 0.08, y=0.5)
        p.pane(1.55, 0, 1.1, 2.37, 1, 1, CREAM, 0.12, y=0.08)
        p.box(1.14, 1.0, -0.1, 0.04, 0.42, 0.05, BUTTER)
        p.box(1.36, 1.42, -0.03, 0.46, 0.2, 0.02, CREAM, marks=p.write("OPEN", 1.59, 1.47, -0.03, 0.11, CORAL, wide=0.38))
        p.box(0.85, 0, -0.42, 1.4, 0.08, 0.42, "#cdb596", top="#e6d2b4")
        # the awning, the name, the sign in the shape of a hanger
        p.box(a, 3.02, -0.1, w, 0.14, 0.1, CREAM)
        p.awning(-0.85, 0, 3.4, 0.9, 0.4, CORAL, y=2.98)
        p.awning(1.6, 0, 1.4, 0.9, 0.4, CORAL, y=2.98)
        p.sign(-0.35, -0.16, 3.5, 0.68, "こもれび", "#4f877f", CREAM, 0.12, y=3.3, border=CREAM)
        p.box(2.2, 4.06, -0.86, 0.05, 0.05, 0.86, INK)
        p.round_sign(2.22, -0.92, 0.4, CREAM, kind="", y=3.62)
        k = 3.6
        p.add(([(1.93, k - 0.14, -0.93), (2.51, k - 0.14, -0.93), (2.24, k + 0.1, -0.93), (2.2, k + 0.1, -0.93)], CORAL), ([(2.06, k - 0.095, -0.93), (2.38, k - 0.095, -0.93), (2.22, k + 0.05, -0.93)], CREAM), ([(2.205, k + 0.08, -0.93), (2.235, k + 0.08, -0.93), (2.235, k + 0.2, -0.93), (2.29, k + 0.2, -0.93), (2.29, k + 0.23, -0.93), (2.205, k + 0.23, -0.93)], CORAL), casts=False)
        for x, up in ((-1.55, 1), (0.95, 0)):
            p.window(x - 0.62, 4.5, x + 0.62, 5.6, 0, 2, 2, CREAM, "#6f8ba8", [(p.front(x - 0.62, 4.5, x - 0.3, 5.6, 0), "#f3c9b0"), (p.front(x + 0.3, 4.5, x + 0.62, 5.6, 0), "#f3c9b0")], on=up)
            p.box(x - 0.7, 4.3, -0.26, 1.4, 0.18, 0.26, CREAM)
            p.leaves(x, 4.56, -0.22, 1.3, 0.34, 46, ("#5f9069", LEAF, "#bcd274", PINK, CREAM), (0.07, 0.13))
        p.box(a - 0.15, h, -0.25, w + 0.3, 0.22, 0.3, CREAM)
    # on the pavement: a rail with what is on sale, pots, a bench
    p.rail(-2.75, 6.1, 1.0, 1.25, "tee shirt", color=DARK, turn=8)
    p.box(-3.05, 1.34, 6.24, 0.62, 0.3, 0.03, BUTTER, marks=p.write("SALE", -2.74, 1.41, 6.24, 0.16, INK, wide=0.5))
    p.pot(1.75, 6.9, 0.7, 0.5, CREAM, 80)
    p.pot(-3.75, 6.9, 0.62, 0.44, CORAL, 70)
    p.easel(1.5, 6.0, "冬の服", 0.95, 0.56, cup=False, turn=-10)
    p.lamp(-2.4, 2.6, 6.2, "#ffcf98", reach=4.4, power=0.95, aim=(0.1, -0.8, -0.35))
    p.lamp(0.6, 2.6, 6.2, "#ffcf98", reach=4.2, power=0.95, aim=(0.0, -0.8, -0.35), shadows=False)
    p.lamp(0.2, 3.6, 5.2, "#ffcf98", reach=5.0, power=0.75, aim=(0, -0.9, 0.2), shadows=False)
    branch(p)
    p.clouds = CLOUDS
    return p


def clothes_inside(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=850, eye=1.52, turn=2, lens=0.92, focus=(0, 1.2, 4), seed=173, window="left", awake=0.45)
    p.spots = {"floor": (-0.22, 2.6), "fitting": (1.2, 4.1), "till": (-0.85, 4.75, 0.12)}
    a, b, d, h = -2.35, 2.25, 5.5, 3.0
    wall = "#f6e6d0"
    with p.at(a, 1.0, turn=-90):
        p.add((p.lay(-7, 0, 7, 9, -0.1), "#d9c9b2"), casts=False, takes=False)
        p.add((p.front(-7, -0.1, 7, 4.6, 6.5), "#dcc0aa"), marks=[(p.front(-6.4 + i * 1.5, 1.2, -5.6 + i * 1.5, 2.6, 6.5), p.glow("#7f9fb8", "#ffd48a", i % 2)) for i in range(9)], casts=False, takes=False)
        p.crown(2.2, 1.7, 4.0, 3.6, 2.8, GREENS, 5, takes=False, casts=False)
    p.room(a, b, d, h, "boards", wall, "#f0e4d2", left=[(1.5, 0.35, 3.6, 2.55)], side="#cfe0d6", over=[(p.lay(a, z, b, z + 0.05, h), "#d9cbb8") for z in (1.6, 3.2, 4.8)])
    p.pane(a + 0.02, 2.55, 2.1, 2.2, 3, 1, CREAM, 0.06, False, y=0.35, turn=-90)
    # the wall behind: fitting rooms on the right, the till and the name on the left
    p.box(a, 0, d - 0.04, 2.6, h, 0.04, TEAL, marks=p.streaks(9, a, a + 2.6, 0.2, h, d - 0.04, TEAL))
    p.neon(-1.1, d - 0.06, "こもれび", 0.34, "#ffe0a4", 1.8, y=2.2)
    p.box(-2.0, 1.74, d - 0.3, 1.9, 0.04, 0.26, WOOD, top=PALE)
    for i, c in enumerate((CORAL, BUTTER, PINK, INDIGO)):
        p.handbag(-1.75 + i * 0.46, d - 0.22, 0.27, c, y=1.78)
    p.counter(-1.15, 3.95, 1.55, 0.98, 0.55, WOOD)
    p.register(-0.72, 4.05, CREAM, y=0.98)
    p.folded(-1.86, -1.05, 0.98, 4.08, 0.3, 3)
    p.fitting_room(0.98, d - 0.92, 0.88, 2.15, CORAL)
    p.fitting_room(1.92, d - 0.92, 0.84, 2.15, CORAL)
    p.box(0.95, 2.36, d - 0.98, 1.0, 0.26, 0.05, CREAM, marks=p.write("試着室", 1.45, 2.41, d - 0.98, 0.17, INK, wide=0.8))
    # on the wall of the right: rails and shelves; in the middle a round carpet with a table
    with p.at(b - 0.02, 3.3, turn=90):
        p.box(-1.1, 1.78, -0.34, 2.2, 0.04, 0.34, WOOD, top=PALE)
        p.folded(-1.05, 1.05, 1.82, -0.32, 0.28, 4)
        for x in (-1.08, 1.04):
            p.box(x, 1.72, -0.3, 0.03, 0.06, 0.3, INK)
        p.rail(0, -0.42, 2.1, 1.5, "coat dress shirt", posts=False)
    p.rail(-1.42, 3.05, 1.2, 1.42, "dress skirt tee", color=INK, turn=-32)
    p.mannequin(0.42, 4.1, 1.68, "coat", BUTTER, "trousers", INDIGO, scarf=CORAL)
    p.add((([(1.0 + x, 0.008, 3.0 + z) for x, z, _ in ring(0, 0, 0, 0.95, 32)]), "#e9b8a4"), marks=[([(1.0 + x, 0.008, 3.0 + z) for x, z, _ in ring(0, 0, 0, 0.82, 32)], "#f3d3bf")], casts=False)
    p.table(1.18, 2.95, 0.95, 0.6, 0.62, WOOD)
    p.folded(0.76, 1.6, 0.62, 3.1, 0.3, 4)
    p.shoes(0.98, 2.99, CORAL, y=0.62)
    p.shoes(1.4, 2.99, TEAL, y=0.62)
    p.plant(-2.0, d - 0.55, 1.1, 0.34, CREAM)
    for i, (x, z) in enumerate(((-0.9, 2.7), (0.75, 2.7), (-0.1, 4.3))):
        p.ceiling_lamp(x, z, 0.24, 0.16, 0.42, color=CORAL if i % 2 else INK, night="#ffe3aa", y=h, light=False)
        p.lamp(x, h - 0.62, z, "#ffe2b0", reach=4.4, power=0.85 if p.light.lamps > 0.3 else 0.35, always=True, shadows=i == 1)
    p.lamp(-1.0, 2.7, 4.6, "#ffe6bc", reach=3.8, power=0.8, aim=(0, -0.5, 0.6), shadows=False)
    p.lamp(1.4, 2.7, 3.9, "#ffe6bc", reach=3.8, power=0.8, aim=(0, -0.5, 0.6), shadows=False)
    return p
