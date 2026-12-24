"""A ramen shop inside, and a sushi bar outside and inside. Own design: their names are invented (ラーメンひので, "sunrise"; 寿司なみ, "wave")."""

from __future__ import annotations

from vectorframes.colour import mix
from vectorframes.places import Light, Place, ring
from vectorframes.scenery.noodle_stall import bowl
from vectorframes.scenery.shops import CLOUDS, branch, pavement
from vectorframes.scenery.temple import GREENS

WOOD, DARK, PALE, CREAM, PLASTER = "#c58a5c", "#80594e", "#e0bd8c", "#fbf0d8", "#f0ddb9"
CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, WHITE, STEEL = "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#f3f1ec", "#b9c3cf"


def night_street(p: Place, x: float, turn: float) -> None:
    """The street behind the window of a wall."""
    with p.at(x, 1.1, turn=turn):
        p.add((p.lay(-7, 0, 7, 9, -0.1), "#d9c9b2"), casts=False, takes=False)
        p.add((p.front(-7, -0.1, 7, 4.6, 6.5), "#e6c3a2"), marks=[(p.front(-6.4 + i * 1.5, 1.2, -5.6 + i * 1.5, 2.6, 6.5), p.glow("#7f9fb8", "#ffd48a", i % 2)) for i in range(9)], casts=False, takes=False)
        for u in (-2.0, 2.6):
            p.crown(u, 1.8, 4.0, 3.4, 2.6, GREENS, 5, takes=False, casts=False)


def waves(p: Place, a: float, b: float, y0: float, y1: float, z: float, color: str, ink: str, r: float = 0.13) -> list:
    """Marks: the old Japanese pattern of waves."""
    out: list = [(p.front(a, y0, b, y1, z), color)]
    rows, n = int((y1 - y0) / (r * 0.5)), int((b - a) / (r * 2)) + 1
    for j in reversed(range(rows)):
        for i in range(n + 1):
            x, y = a + i * r * 2 + (j % 2) * r - r * 0.5, y0 + j * r * 0.5
            if a + r <= x <= b - r and y + r <= y1:
                out += [(ring(x, y, z, q * r, 18)[:10], ink if k % 2 == 0 else color) for k, q in enumerate((0.98, 0.84, 0.62, 0.48, 0.26))]
    return out


def ramen_inside(light: str | Light = "night") -> Place:
    p = Place(light, horizon=850, eye=1.54, turn=2, lens=0.92, focus=(-0.2, 1.2, 3.6), seed=161, window="right")
    p.spots = {"cook": (-0.12, 3.5, 0.16), "customer": (1.28, 2.62), "door": (1.35, 3.6)}
    a, b, d, h = -2.1, 2.1, 4.8, 2.95
    wall = "#efd6a8"
    night_street(p, b, 90)
    tiles = p.wall_tiles(a, 0.9, 0.9, 1.72, d, 0.13, "#e9e2cf", 0.6)
    p.room(a, b, d, h, "boards", wall, "#b98a63", right=[(1.5, 0.95, 2.9, 2.2)], low=(0.95, "#a9604e"), marks=tiles, over=[(p.lay(a + i * 0.3, -1.4, a + i * 0.3 + 0.02, d, h), "#8f6248") for i in range(15)])
    p.pane(b - 0.02, 2.2, 1.4, 1.25, 3, 2, DARK, 0.06, False, y=0.95, turn=90)
    for z in (1.5, 3.1):
        p.box(a, h - 0.18, z, b - a, 0.18, 0.15, DARK)
    # the kitchen: the broth, the boiler of noodles, the bowls that wait, the hood
    p.cabinet(-1.1, d - 0.58, 1.9, 0.86, 0.56, STEEL, doors=4, top="#dfe7e6")
    p.stockpot(-1.62, d - 0.55, 0.25, 0.42, STEEL, 0.6, y=0.86)
    p.stockpot(-0.98, d - 0.52, 0.2, 0.36, "#c98f62", 0.5, y=0.86)
    p.noodle_boiler(0.22, d - 0.56, 0.68, 0.88)
    p.goods(-0.68, -0.18, 0.86, 0.22, d - 0.3, "bottles", (CORAL, "#6d5148", BUTTER, LEAF))
    p.box(-1.95, 1.72, d - 0.3, 2.55, 0.04, 0.3, DARK, top=PALE)
    p.goods(-1.9, 0.55, 1.76, 0.17, d - 0.2, "cups", (CORAL, CREAM, INDIGO, CORAL, BUTTER), gap=0.02)
    p.slips(("しょうゆ", "みそ", "しお", "とんこつ", "ぎょうざ", "ごはん", "たまご", "のり"), -1.9, 0.56, 1.99, d, 0.46, 0.21, "#fdf3d8")
    # the wall of the right: who buys the ticket, the calendar, the door with its curtain
    p.ticket_machine(1.62, d - 0.44, 0.62, 1.58)
    p.box(0.78, 1.42, d - 0.03, 0.46, 0.62, 0.03, CREAM, marks=[*bowl(1.01, 1.74, d - 0.03, 0.32, CORAL, BUTTER, DARK), (p.front(0.78, 1.96, 1.24, 2.04, d - 0.03), CORAL)])
    p.noren(1.42, d - 0.04, 1.2, 0.46, CORAL, "ひので", 3, on=0, y=2.12)
    # the counter in red and black, its stools, two bowls ready
    p.counter(-0.62, 2.72, 2.9, 1.02, 0.52, "#c9604e", top="#e6b98a", slats=0, foot=INK)
    p.add((p.front(-2.07, 0.24, 0.83, 0.3, 2.715), BUTTER), (p.front(-2.07, 0.76, 0.83, 0.82, 2.715), BUTTER), casts=False)
    p.add(*bowl(-0.62, 0.55, 2.71, 0.36, CREAM, BUTTER, "#80594e"), casts=False)
    p.box(-2.07, 1.02, 3.04, 2.9, 0.16, 0.2, "#c9604e", top="#e6b98a")
    p.ramen(-1.22, 2.76, 0.13, INDIGO, y=1.02)
    p.ramen(0.46, 2.76, 0.13, CORAL, y=1.02)
    for x in (-1.68, 0.12):
        p.drum(x, 1.02, 2.86, 0.045, 0.14, DARK, n=10)
        p.add(*(([(x - 0.02 + k * 0.012, 1.14, 2.86), (x - 0.013 + k * 0.012, 1.14, 2.86), (x - 0.02 + k * 0.022, 1.28, 2.87), (x - 0.028 + k * 0.022, 1.28, 2.87)], PALE) for k in range(4)), casts=False)
        p.drum(x + 0.13, 1.02, 2.88, 0.028, 0.12, (CORAL, "#6d5148")[x > 0], top=CREAM, n=10)
    for i, x in enumerate((-1.55, -0.85, -0.15, 0.55)):
        p.stool(x, 2.2, 0.62, 0.17, CORAL if i % 2 else INK, STEEL)
    # lanterns of paper over the counter
    for i, x in enumerate((-1.12, -0.6, -0.08, 0.44)):
        c = p.glow("#e98a6c", "#ff9d6c")
        p.box(x - 0.008, 2.52, 2.86, 0.016, h - 2.52, 0.016, INK, casts=False)
        p.drum(x, 2.12, 2.86, 0.09, 0.12, c, r2=0.15, n=14, bands=((0.0, 0.2, INK),))
        p.drum(x, 2.24, 2.86, 0.15, 0.16, c, n=14)
        p.drum(x, 2.40, 2.86, 0.15, 0.12, c, r2=0.09, n=14, bands=((0.8, 1.0, INK),))
        p.add(*p.write("ラーメン"[i], x, 2.21, 2.7, 0.19, p.glow(CREAM, "#fff0c8")), casts=False)
    p.lamp(-1.0, 2.2, 2.5, "#ffcf8f", reach=4.6, power=0.95 if p.light.lamps > 0.3 else 0.45, always=True)
    p.lamp(0.4, 2.2, 2.5, "#ffcf8f", reach=4.6, power=0.85 if p.light.lamps > 0.3 else 0.35, always=True, shadows=False)
    p.lamp(-0.7, 2.7, 4.0, "#ffe0ae", reach=4.0, power=0.85, aim=(0, -0.6, 0.5), shadows=False)
    p.lamp(1.5, 2.7, 3.4, "#ffd9a0", reach=3.6, power=0.7, shadows=False)
    return p


def sushi(light: str | Light = "afternoon") -> Place:
    Z = 7.4
    p = Place(light, horizon=1160, eye=1.55, turn=6, lens=1.16, focus=(0.7, 2.0, Z), seed=163)
    p.spots = {"pavement": (0.15, 5.2), "chef": (2.05, Z + 0.95, 0.3), "door": (-0.5, 6.4)}
    r = p.r
    pavement(p, 4.4, Z + 0.1, "#e4d8cb")
    p.building(-4.6, Z + 2.2, 4.0, 7.4, 4, "#d9c7b2", 3, 2, 0.5, awake=0.5)
    p.building(6.6, Z + 2.0, 4.0, 5.6, 4, "#c9cbd0", 2, 2, 0.5, awake=0.5)
    p.crown(-3.6, 4.6, 18, 9, 7, GREENS, 8, takes=False, casts=False, far=0.1)
    p.crown(7.6, 4.6, 18, 9, 7, GREENS, 12, takes=False, casts=False, far=0.1)
    cx, w, h = 0.85, 5.6, 3.35
    a, b = -w / 2, w / 2
    door, hatch = (-1.95, 0.1, -0.35, 2.3), (0.15, 1.0, 2.35, 2.3)
    dark = "#7a5a52"
    slats = [(p.front(a, 0, b, h, 0), "#f3e3c4"), *((p.wobble(p.front(u := r.uniform(a, b - 0.8), v := r.uniform(2.4, h - 0.2), u + r.uniform(0.3, 0.9), v + r.uniform(0.05, 0.14), 0), 0.02), "#eacfa4") for _ in range(12)), (p.front(a, 0, b, 0.95, 0), dark), *((p.front(a + 0.04 + i * 0.13, 0.12, a + 0.11 + i * 0.13, 0.95, 0), mix(dark, "#c58a5c", 0.22 if i % 2 else 0.32)) for i in range(int(w / 0.13))), (p.front(a, 0, b, 0.12, 0), "#a99f98")]
    with p.at(cx, Z):
        p.facade(0, 0, w, h, "#f3e3c4", (door, hatch), 2.4, 2.75, "#f0d6a4", marks=slats)
        for x in (a, -2.12, -0.33, 0.0, 2.37, b - 0.16):
            p.box(x, 0, -0.06, 0.16, h, 0.06, dark)
        p.box(a, 2.3, -0.07, w, 0.15, 0.07, dark)
        p.box(a, 0.95, -0.05, 0.7, 0.07, 0.05, dark)
        # inside, through the hatch: the wall of slips, the shelf, the bar with its fish
        with p.awake():
            p.slips(("まぐろ", "サーモン", "えび", "たまご", "いくら", "うに", "あなご", "いか"), -0.2, 2.6, 1.62, 2.38, 0.56, 0.2, "#fdf3d8")
            p.box(-0.3, 1.36, 2.1, 3.0, 0.04, 0.28, dark, top=PALE)
            p.goods(-0.2, 2.6, 1.4, 0.18, 2.22, "cups", (INDIGO, CREAM, TEAL, CORAL), gap=0.03)
            p.box(-1.9, 0.1, 1.9, 1.5, 0.95, 0.4, WOOD, top=PALE)
            p.vase(-1.15, 2.0, 0.34, INDIGO, "#e08fa3", y=1.05)
        p.box(0.1, 0.95, -0.34, 2.32, 0.08, 0.9, PALE, top=mix(PALE, "#ffffff", 0.4))
        p.fish_case(1.65, 0.12, 1.25, y=1.03)
        for i, (c, k) in enumerate(((CORAL, "tuna"), (INDIGO, "roll"), (BUTTER, "salmon"))):
            p.plate(0.36 + i * 0.27, -0.24, c, 0.11, k, y=1.03)
        # the door of lattice, half open, and its curtain of waves
        with p.at(-0.76, 0.03):
            p.shoji(0, 0, 0.8, 2.18, 5, 1, dark, 0.3, y=0.1)
        p.noren(-1.15, -0.12, 1.66, 0.62, INDIGO, "寿司", 2, on=0.3, y=1.72)
        p.noren(1.25, -0.12, 2.24, 0.36, INDIGO, "", 5, on=0.3, y=1.98)
        p.box(-2.1, 0, -0.42, 1.9, 0.1, 0.42, "#bdb2a8", top="#d9cfc4")
        # the roof of tiles, the great board of wood, the wall of upstairs
        p.tiles((a - 0.5, h - 0.35, -0.8), (b + 0.5, h - 0.35, -0.8), (b + 0.5, h + 0.45, 0.0), (a - 0.5, h + 0.45, 0.0), "#7f8fb0", 26, 4)
        p.box(a - 0.5, h - 0.47, -0.82, w + 1.0, 0.13, 0.08, dark)
        p.box(a, h, 0, w, 2.2, 3.0, "#f3e3c4", marks=[(p.wobble(p.front(u := r.uniform(a, b - 0.8), v := r.uniform(h + 0.6, h + 1.9), u + 0.7, v + 0.1, 0), 0.02), "#eacfa4") for _ in range(8)])
        for x in (a, -1.0, 0.85, b - 0.14):
            p.box(x, h + 0.4, -0.05, 0.14, 1.8, 0.05, dark)
        for x0, x1, on in ((-2.3, -1.25, 0), (1.25, 2.3, 1)):
            p.window(x0, h + 0.75, x1, h + 1.75, 0, 5, 1, dark, "#6f8ba8", on=on)
        p.tiles((a - 0.45, h + 2.1, -0.4), (b + 0.45, h + 2.1, -0.4), (b + 0.45, h + 3.3, 1.6), (a - 0.45, h + 3.3, 1.6), "#7f8fb0", 26, 5)
        p.box(a - 0.45, h + 1.98, -0.42, w + 0.9, 0.13, 0.08, dark)
        p.box(a - 0.4, h + 3.26, 1.5, w + 0.8, 0.22, 0.26, "#a9b4cc")
        p.sign(0, -0.5, 2.3, 0.72, "寿司なみ", "#a9704e", CREAM, 0.14, y=h + 0.62, border=dark)
    # at the door: lanterns, a banner, bamboo, the stones with water
    for x in (-1.45, 3.35):
        c = p.glow("#f3dcb0", "#ffdf9c")
        p.box(x - 0.01, 2.52, Z - 0.62, 0.02, 0.42, 0.02, INK, casts=False)
        for y, q, q2, hh, band in ((1.92, 0.12, 0.19, 0.12, ((0.0, 0.3, INK),)), (2.04, 0.19, 0.19, 0.32, ()), (2.36, 0.19, 0.12, 0.12, ((0.7, 1.0, INK),))):
            p.drum(x, y, Z - 0.62, q, hh, c, r2=q2, n=16, bands=band)
        p.add(*p.write("寿司", x, 2.4, Z - 0.82, 0.19, INK, down=True), casts=False)
    p.bamboo(-2.35, 7.0, 3.1, 5, 0.6)
    p.box(-2.75, 0, 6.85, 0.8, 0.3, 0.5, "#b9aea3", top="#8a7f70")
    p.flag(3.72, 6.3, "営業中", 2.1, 0.44, CORAL)
    p.easel(2.2, 6.35, "本日", 0.92, 0.54, cup=False, turn=-8)
    p.stone_lantern(-1.75, 6.5, 1.15, reach=3.4)
    p.drum(3.0, 0, 6.6, 0.24, 0.36, "#bdb2a8", top="#8fc3cb", n=16)
    p.wire((-9, 7.2, 6.2), (8.5, 7.0, 6.8), 0.5, 0.024)
    p.lamp(-1.0, 2.5, 6.2, "#ffc98a", reach=4.2, power=0.95, aim=(0.1, -0.8, -0.35))
    p.lamp(1.8, 2.5, 6.2, "#ffc98a", reach=4.4, power=0.9, aim=(0.0, -0.8, -0.35), shadows=False)
    p.lamp(2.2, 2.6, Z + 0.9, "#ffd9a0", reach=3.6, power=0.9 if p.light.lamps > 0.3 else 0.7, always=True, shadows=False)
    p.lamp(1.0, 3.6, 5.2, "#ffc98a", reach=5.0, power=0.75, aim=(0, -0.9, 0.2), shadows=False)
    branch(p)
    p.clouds = CLOUDS
    return p


def sushi_inside(light: str | Light = "noon") -> Place:
    p = Place(light, horizon=830, eye=1.68, turn=-2, lens=0.92, focus=(0, 1.2, 3.6), seed=165, window="left", awake=0.2)
    p.spots = {"chef": (0.3, 3.62, 0.18), "customer": (-1.12, 2.5), "far": (-1.25, 3.9)}
    a, b, d, h = -2.15, 2.1, 5.0, 2.95
    wall = "#f3e0b8"
    night_street(p, a, -90)
    p.room(a, b, d, h, "boards", wall, "#e0bd8c", left=[(1.7, 0.75, 3.6, 2.35)], low=(0.9, "#d9a878"), over=[(p.lay(a + i * 0.45, -1.4, a + i * 0.45 + 0.035, d, h), "#c08c62") for i in range(10)])
    p.pane(a + 0.02, 2.65, 1.9, 1.6, 6, 1, WOOD, 0.05, False, y=0.75, turn=-90)
    for z in (1.5, 3.2):
        p.box(a, h - 0.16, z, b - a, 0.16, 0.14, WOOD)
    # the wall behind: the panel of waves with the name, the slips, the shelves
    p.box(-0.62, 1.52, d - 0.05, 1.86, 0.92, 0.05, DARK, marks=waves(p, -0.58, 1.2, 1.56, 2.4, d - 0.05, INDIGO, "#c9dbe6"))
    p.add((ring(0.31, 1.98, d - 0.06, 0.34, 28), CREAM), casts=False)
    p.add(*p.write("寿司", 0.31, 2.26, d - 0.065, 0.27, INK, down=True), casts=False)
    p.slips(("まぐろ", "サーモン", "えび"), -1.62, -0.72, 1.62, d, 0.8, 0.25, "#fff4da")
    p.slips(("たまご", "いくら"), 1.34, 1.94, 1.62, d, 0.8, 0.25, "#fff4da")
    p.cabinet(0.5, d - 0.5, 3.1, 0.92, 0.48, WOOD, doors=6, top=PALE)
    p.goods(-0.95, 0.2, 0.92, 0.26, d - 0.3, "cups", (INDIGO, CREAM, TEAL, CREAM), gap=0.03)
    p.goods(0.85, 1.95, 0.92, 0.34, d - 0.3, "bottles", (LEAF, "#6d5148", INDIGO, CREAM), gap=0.03)
    # the bar of pale wood: in front the belt that never stops, behind it the case of fish
    p.counter(0.6, 2.62, 3.0, 0.98, 0.98, "#dba978", top="#f0d6ac", slats=0.1, foot=DARK)
    p.sushi_belt(0.6, 2.86, 2.98, 0.27, 0.07, 0.1, 0.31, STEEL, y=0.98)
    p.fish_case(1.35, 3.2, 1.3, 0.32, 0.27, y=1.02)
    p.fish_case(-0.52, 3.2, 0.66, 0.32, 0.27, y=1.02)
    for x, c in ((-0.35, INDIGO), (1.55, CORAL)):
        p.cup(x, 2.68, c, 0.04, 0.085, "#8fae62", True, y=0.98)
        p.drum(x + 0.16, 0.98, 2.72, 0.022, 0.1, "#6d5148", top=CORAL, n=10)
    for j in range(4):
        p.drum(1.88, 0.98 + j * 0.022, 2.74, 0.06, 0.02, CREAM, top=(CORAL, INDIGO, BUTTER, TEAL)[j], r2=0.095, n=16)
    for i, x in enumerate((-0.55, 0.2, 0.95, 1.7)):
        p.stool(x, 2.12, 0.62, 0.17, INDIGO if i % 2 else CREAM, WOOD)
    # on the left: a table by the window, a paper lamp, a plant of bamboo
    p.table(-1.62, 3.75, 0.72, 0.6, 0.7, WOOD, apron=False)
    p.cup(-1.75, 3.9, TEAL, 0.04, 0.08, steam=True, y=0.7)
    p.stool(-1.62, 3.35, 0.44, 0.17, INDIGO, WOOD)
    p.bamboo(-1.8, d - 0.35, 1.9, 4, 0.42)
    p.box(-2.05, 0, d - 0.42, 0.5, 0.3, 0.3, DARK)
    for i, x in enumerate((-0.55, 0.45, 1.45)):
        p.ceiling_lamp(x, 2.85, 0.19, 0.24, 0.5, "#f6e2b8", "#ffe2a4", y=h, light=False)
        p.lamp(x, 2.15, 2.85, "#ffd79c", reach=3.8, power=0.85 if p.light.lamps > 0.3 else 0.35, always=True, shadows=i == 1)
    p.lamp(0.3, 2.75, 4.0, "#ffe6bc", reach=4.2, power=0.9, aim=(0, -0.5, 0.6), shadows=False)
    return p
