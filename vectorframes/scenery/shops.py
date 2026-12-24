"""A café and a convenience store, outside and inside. Own design: their names are invented (喫茶ひだまり, "a place in the sun"; ひまわりマート, "sunflower mart")."""

from __future__ import annotations

from vectorframes.colour import mix, shadow
from vectorframes.places import Light, Place, cup_mark, flower
from vectorframes.scenery.temple import GREENS

WOOD, DARK, PALE, CREAM, PLASTER = "#c58a5c", "#80594e", "#e0bd8c", "#fbf0d8", "#f0ddb9"
CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, LILAC, PINK, WHITE = "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#9a86b8", "#e08fa3", "#f3f1ec"
CLOUDS = [([(640, 330, 110), (790, 250, 140), (950, 340, 110)], 420), ([(80, 520, 80), (190, 470, 100), (300, 530, 76)], 590), ([(-250, 420, 90), (-150, 380, 120), (-40, 440, 80)], 480), ([(1290, 500, 130), (1420, 560, 150)], 660)]


def pavement(p: Place, kerb: float, to: float, slab: str = "#eedcc0", road: str = "#cfc3ba", tactile: bool = False) -> None:
    """The ground of any shop seen from the other side of a quiet street: the road, its white line, the kerb and the slabs up to z `to`."""
    r = p.r
    vary = lambda c, k: mix(c, r.choice(("#ffffff", "#e79a62", "#7c8fb8")), r.uniform(0.03, k))
    p.add((p.lay(-20, 0.4, 20, kerb, -0.12), road), marks=[(p.lay(-20, kerb - 0.62, 20, kerb - 0.5, -0.12), "#f6ecd6"), *p.dabs(70, -5, 5, 1.6, kerb - 0.1, road, -0.12, 0.2)], casts=False)
    p.add((p.front(-20, -0.12, 20, 0, kerb), "#c9b193"), casts=False)
    slabs, z, row = [], kerb + 0.16, 0
    while z < to:
        slabs += [(p.lay(-8 + i * 0.9 + (row % 2) * 0.45, z, -8 + i * 0.9 + (row % 2) * 0.45 + 0.88, min(to, z + 0.78)), vary(slab, 0.16)) for i in range(19)]
        z, row = z + 0.8, row + 1
    if tactile:
        slabs += [(p.lay(-20, kerb + 0.75, 20, kerb + 1.05), "#e8bd5c")]
    p.add((p.lay(-20, kerb, 20, 22), shadow(slab, 0.16)), marks=[(p.lay(-20, kerb, 20, kerb + 0.15), "#f7ead0"), *slabs], casts=False)


def branch(p: Place, near: float = 0.0) -> None:
    """The branch out of the picture, that throws its shadow on the ground at every moment."""
    x, y, z = {"noon": (-1.4, 3.4, 0.6), "afternoon": (4.4, 2.8, 1.0), "dawn": (-4.6, 2.2, 0.6)}.get(p.light.name, (-3.6, 3.3, 0.0))
    p.bough(x, y, z + near, 2.8, 1.7)


def cafe(light: str | Light = "morning") -> Place:
    Z = 7.2
    p = Place(light, horizon=1165, eye=1.55, turn=-9, lens=1.16, focus=(-1.2, 2.2, Z), seed=81)
    p.spots = {"pavement": (-0.2, 5.0), "barista": (-2.3, Z + 0.7, 0.26), "door": (0.6, 6.4), "table": (1.35, 5.6)}
    r = p.r
    on = 1
    pavement(p, 4.4, Z + 0.1)
    # behind: a neighbour and trees
    p.building(3.7, Z + 1.6, 3.2, 5.2, 4, "#e2c0a4", 2, 2, 0.4, awake=0.5)
    p.building(-7.2, Z + 0.8, 3.6, 7.6, 4, "#d6cfc6", 3, 2, 0.6, awake=0.5)
    p.crown(4.6, 3.6, 17, 8, 6, GREENS, 4, takes=False, casts=False, far=0.1)
    p.crown(-6.5, 5.0, 19, 9, 7, GREENS, 8, takes=False, casts=False, far=0.1)
    # the house: wood below, plaster above; the hatch on the left, the door, a small window
    cx, w, h = -1.35, 5.4, 6.1
    hatch, door, small = (-2.2, 1.0, 0.45, 2.3), (0.85, 0.06, 1.8, 2.3), (2.0, 0.9, 2.5, 2.3)
    a, b = -w / 2, w / 2
    planks = [(p.front(a, 0, b, 2.95, 0), WOOD), *((p.wobble(p.front(u := r.uniform(a, b - 0.6), 0.12 + (k := r.randrange(14)) * 0.2, u + r.uniform(0.4, 1.3), 0.12 + k * 0.2 + 0.17, 0)), mix(WOOD, r.choice(("#f3cf9c", "#8f5b45", "#d49b6a")), r.uniform(0.08, 0.4))) for _ in range(46)), *((p.front(a, 0.1 + i * 0.2, b, 0.115 + i * 0.2, 0), shadow(WOOD, 0.45)) for i in range(15)), (p.front(a, 0, b, 0.14, 0), "#8d7a78")]
    with p.at(cx, Z):
        p.facade(0, 0, w, h, PLASTER, (hatch, door, small), 2.3, 2.75, "#e9c795", marks=planks)
        p.box(a, 2.95, -0.06, w, 0.16, 0.06, DARK)
        for x in (a, b - 0.15):
            p.box(x, 0, -0.05, 0.15, h, 0.05, DARK)
        p.tiles((a - 0.35, h - 0.1, -0.7), (b + 0.35, h - 0.1, -0.7), (b + 0.35, h + 1.5, 2.2), (a - 0.35, h + 1.5, 2.2), "#8a6f86", 20, 6)
        p.box(a - 0.35, h - 0.2, -0.72, w + 0.7, 0.12, 0.07, DARK)
        # inside: shelves of cups, the machine, a board, and a lamp over who serves
        with p.awake():
            p.box(-2.4, 0, 1.75, 3.1, 0.92, 0.5, shadow(WOOD, 0.25), top=PALE)
            p.coffee_machine(0.02, 1.72, 0.72, TEAL, y=0.92)
            p.grinder(-0.52, 1.8, y=0.92)
            for y, kind in ((1.62, "jars"), (2.08, "cups")):
                p.box(-2.45, y, 2.02, 1.5, 0.035, 0.24, DARK, top=PALE)
                p.goods(-2.4, -0.98, y + 0.035, 0.34, 2.1, kind, (CORAL, TEAL, BUTTER, CREAM, "#7f9fc9"), gap=0.03)
            p.menu(-0.05, 2.26, 1.2, 0.72, "メニュー", (("コーヒー", "400"), ("カフェラテ", "480"), ("ココア", "450")), y=1.68)
            p.shelf(2.2, 1.9, 0.8, 2.3, 0.32, 5, WOOD, ("books", "cups", "books"))
        p.lamp(-0.9, 2.6, 0.75, "#ffd9a0", reach=4.4, power=0.95 if p.light.lamps > 0.3 else 0.8, always=True)
        # the hatch: its frame, a wide counter with cakes, and a lifted shutter of wood
        p.box(-2.32, 0.94, -0.42, 2.9, 0.07, 0.55, PALE, top=mix(PALE, "#ffffff", 0.4))
        for x in (-2.2, -0.85, 0.4):
            p.box(x, 0.66, -0.36, 0.07, 0.28, 0.32, DARK)
        p.sash(-0.875, -0.03, 2.75, 1.36, 1, 1, DARK, 0.09, 0.12, False, y=0.97)
        p.showcase(-0.02, -0.34, 0.86, 0.42, 0.34, WOOD, 1, ("slice tart crown roll",), base=0.05, y=1.01)
        for i, c in enumerate((CREAM, CORAL)):
            p.drum(-2.02 + i * 0.17, 1.01, -0.22, 0.045, 0.14, c, top=INK, r2=0.058, n=12, bands=((0.3, 0.65, "#a5704f"),))
        p.vase(-1.62, -0.24, 0.2, INDIGO, BUTTER, y=1.01)
        # the door
        p.pane(1.325, 0, 0.95, 2.24, 1, 2, TEAL, 0.1, y=0.06)
        p.box(0.96, 1.0, -0.1, 0.04, 0.3, 0.05, BUTTER)
        p.box(1.12, 1.45, -0.03, 0.42, 0.2, 0.02, CREAM, marks=p.write("営業中", 1.33, 1.5, -0.03, 0.11, CORAL, wide=0.36))
        p.pane(2.25, 0, 0.5, 1.4, 1, 2, DARK, 0.06, y=0.9)
        p.box(0.7, 0, -0.4, 1.25, 0.1, 0.4, "#cdb596", top="#e6d2b4")
        # the awning, the sign, the round sign that sticks out
        p.awning(-0.87, 0, 3.1, 0.95, 0.42, CORAL, y=2.92)
        p.sign(-0.3, -0.16, 3.7, 0.62, "喫茶ひだまり", DARK, CREAM, 0.12, y=3.2, on=on)
        p.box(1.98, 3.72, -0.75, 0.04, 0.04, 0.75, INK)
        p.round_sign(2.0, -0.86, 0.42, CORAL, y=3.3)
        # upstairs: two windows with flowers
        for x, up in ((-1.45, 0), (0.95, 1)):
            p.window(x - 0.62, 4.15, x + 0.62, 5.35, 0, 2, 2, DARK, "#6f8ba8", [(p.front(x - 0.62, 4.15, x - 0.3, 5.35, 0), "#f0d2b0"), (p.front(x + 0.3, 4.15, x + 0.62, 5.35, 0), "#f0d2b0")], on=up)
            p.box(x - 0.66, 3.96, -0.24, 1.32, 0.17, 0.24, DARK)
            p.leaves(x, 4.22, -0.2, 1.25, 0.34, 46, ("#5f9069", LEAF, "#bcd274", CORAL, PINK), (0.07, 0.13))
    # on the pavement
    p.easel(-0.75, 6.05, "本日の珈琲", 0.95, 0.56, turn=9)
    p.table(1.5, 5.9, 0.7, 0.6, 0.72, WOOD, apron=False)
    p.stool(0.98, 5.95, 0.45, 0.17, TEAL)
    p.stool(2.05, 5.75, 0.45, 0.17, TEAL)
    p.cup(1.42, 6.1, CREAM, 0.05, 0.08, steam=True, y=0.72)
    p.parasol(1.72, 6.45, 1.05, 2.45, BUTTER)
    p.pot(-4.0, 6.75, 0.62, 0.5, "#cf7f5c", 80)
    p.pot(-3.45, 6.8, 0.42, 0.36, TEAL)
    p.pot(0.95, 6.85, 0.5, 0.36, "#7f8fb0")
    with p.at(-3.3, 5.55, turn=-8):
        p.bicycle(0, 0, TEAL)
    p.wire((-9, 7.4, 6.2), (6.5, 6.7, 6.8), 0.5, 0.024)
    p.wire((-9, 7.9, 6.3), (6.5, 7.3, 6.9), 0.5, 0.024)
    p.lamp(-2.2, 2.7, 6.1, "#ffc98a", reach=4.4, power=1.0, aim=(0.1, -0.8, -0.35))
    p.lamp(-0.2, 2.6, 6.2, "#ffc98a", reach=4.0, power=0.9, aim=(0.1, -0.8, -0.35), shadows=False)
    p.lamp(1.2, 3.4, 5.4, "#ffc98a", reach=4.8, power=0.8, aim=(-0.1, -0.9, 0.1), shadows=False)
    branch(p)
    p.clouds = CLOUDS
    return p


def cafe_inside(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=850, eye=1.52, turn=3, lens=0.92, focus=(-0.3, 1.2, 3.6), seed=83, window="right")
    p.spots = {"barista": (-0.22, 3.42, 0.14), "customer": (1.12, 2.75)}
    a, b, d, h = -2.0, 2.1, 4.7, 3.0
    wall, green = "#f1dcb4", "#6f9a86"
    with p.at(b, 1.1, turn=90):                                                  # the street behind the window
        p.add((p.lay(-7, 0, 5, 9, -0.1), "#d9c9b2"), casts=False, takes=False)
        p.add((p.front(-7, -0.1, 5, 4.6, 6.5), "#e6c3a2"), marks=[(p.front(-6.4 + i * 1.5, 1.2, -5.6 + i * 1.5, 2.6, 6.5), p.glow("#7f9fb8", "#ffd48a", i % 2)) for i in range(7)], casts=False, takes=False)
        p.crown(-2.0, 1.8, 4.0, 3.4, 2.6, GREENS, 5, takes=False, casts=False)
    tiles = p.wall_tiles(a, 0.95, 0.95, 1.7, d, 0.15, "#dfe9df", 0.6)
    p.room(a, b, d, h, "boards", wall, "#caa27a", right=[(1.5, 0.8, 3.7, 2.4)], low=(0.95, green), marks=tiles, over=[(p.lay(a + i * 0.4, -1.4, a + i * 0.4 + 0.02, d, h), "#a9795a") for i in range(11)])
    p.pane(b - 0.02, 2.6, 2.2, 1.6, 3, 1, DARK, 0.07, False, y=0.8, turn=90)
    for z in (1.6, 3.2):
        p.box(a, h - 0.16, z, b - a, 0.16, 0.14, DARK)
    # behind the counter: the bench with the machine, shelves, the boards with what there is
    p.cabinet(-0.55, d - 0.52, 2.9, 0.94, 0.52, green, doors=5, top=PALE)
    p.coffee_machine(0.18, d - 0.5, 0.8, CORAL, 0.48, y=0.94)
    p.grinder(-0.42, d - 0.42, y=0.94)
    p.grinder(-0.66, d - 0.42, TEAL, 0.44, y=0.94)
    p.goods(-1.9, -0.85, 0.94, 0.3, d - 0.3, "jars", ("#a5704f", BUTTER, "#8a5f4c", CREAM), gap=0.03)
    for y, kind in ((1.78, "cups"), (2.14, "bags")):
        p.box(-1.95, y, d - 0.26, 1.15, 0.04, 0.26, DARK, top=PALE)
        p.goods(-1.9, -0.85, y + 0.04, 0.28, d - 0.16, kind, (CORAL, TEAL, CREAM, BUTTER, "#a5704f"), gap=0.02)
    p.menu(0.0, d - 0.04, 1.35, 0.86, "メニュー", (("コーヒー", "400"), ("カフェラテ", "480"), ("抹茶ラテ", "520"), ("ケーキ", "450")), y=1.8)
    p.round_sign(1.35, d - 0.1, 0.36, CORAL, y=2.05)
    p.shelf(1.52, d - 0.3, 0.9, 1.3, 0.3, 3, WOOD, ("books", "bags", "books"))
    p.plant(1.5, d - 0.22, 0.42, 0.2, TEAL, y=1.3)
    # the counter, with its cakes and the till
    p.counter(-0.72, 2.5, 2.5, 1.0, 0.6, WOOD)
    p.showcase(-1.3, 2.52, 1.1, 0.44, 0.42, DARK, 1, ("slice tart crown roll", "roll crown slice tart"), base=0.05, y=1.0)
    p.register(0.3, 2.6, CREAM, y=1.0)
    for i, c in enumerate((CREAM, CORAL, CREAM)):
        p.drum(-0.66 + i * 0.12, 1.0, 2.72 + 0.05 * (i % 2), 0.042, 0.13, c, top="#7a5145", r2=0.054, n=12, bands=((0.3, 0.65, "#a5704f"),))
    p.add(*cup_mark(-0.72, 0.6, 2.485, 0.42, CREAM), casts=False)
    # a table by the window
    p.table(1.68, 3.35, 0.56, 0.56, 0.72, WOOD, apron=False)
    p.chair(1.62, 3.98, DARK, CORAL)
    p.cup(1.62, 3.55, CREAM, 0.05, 0.08, steam=True, y=0.72)
    p.stool(1.75, 2.75, 0.45, 0.17, CORAL, DARK)
    p.ceiling_lamp(-1.15, 2.85, 0.2, 0.2, 0.36, color=CORAL, night="#ffc890", y=h, reach=4.8, day=0.45)
    p.ceiling_lamp(0.1, 2.85, 0.2, 0.2, 0.36, color=CORAL, night="#ffc890", y=h, reach=4.8, day=0.3, light=False)
    p.lamp(0.1, 2.0, 2.85, "#ffd9a0", reach=3.6, power=0.8, aim=(0.1, -0.8, 0.35), shadows=False)
    p.lamp(1.3, 2.7, 2.6, "#ffd9a0", reach=4.4, power=0.8, shadows=False)
    return p


def convenience_store(light: str | Light = "night") -> Place:
    Z = 8.0
    p = Place(light, horizon=1130, eye=1.55, turn=8, lens=1.16, focus=(1.0, 1.9, Z), seed=91)
    p.spots = {"pavement": (0.5, 5.2), "door": (1.2, 7.0), "bins": (2.7, 6.3), "clerk": (3.2, Z + 1.5)}
    pavement(p, 4.2, Z + 0.1, "#dcd3c9", "#bdb5b6", tactile=True)
    # behind: flats with their stairs of windows, trees, wires
    p.building(-3.8, 15, 6.6, 12.5, 6, "#e6cdb0", 5, 4, 0.5, awake=0.5, far=0.05)
    p.building(3.8, 18, 6.0, 9.5, 6, "#d2cdd2", 4, 4, 0.5, awake=0.5, far=0.1, casts=False)
    p.building(9.4, 15, 5.0, 14, 6, "#dcb9a0", 6, 3, 0.5, awake=0.5, far=0.08, casts=False)
    p.crown(0.4, 4.6, 16, 5, 4.4, GREENS, 6, takes=False, casts=False, far=0.05)
    cx, w, h = 1.1, 8.4, 3.9
    a, b = -w / 2, w / 2
    left, door, right = (a + 0.35, 0.4, -0.95, 2.6), (-0.8, 0.05, 0.95, 2.6), (1.1, 0.4, b - 0.35, 2.6)
    with p.at(cx, Z):
        p.facade(0, 0, w, h, "#ece6da", (left, door, right), 4.2, 2.8, "#f3ecdd", "#e6e2d8", d=6, marks=[(p.front(a, 0, b, 0.4, 0), "#b7aeb2")])
        # inside: racks by the glass, shelves, the wall of drinks and the till
        with p.awake():
            p.shelf(-2.6, 0.35, 2.7, 1.15, 0.3, 3, "#e4e2da", ("books", "boxes", "books"), sides=False)
            p.gondola(-2.4, 1.9, 3.0, 1.5, 0.4, 4, ("bags", "boxes", "cups", "bags"), title="お菓子")
            p.cooler(-1.6, 3.55, 4.6, 2.2, 0.6, 5, title="飲み物")
            p.counter(2.4, 1.1, 2.7, 1.0, 0.5, "#e9e2d2", WHITE, 0)
            p.steamer(1.5, 1.2, y=1.0)
            p.register(2.4, 1.2, y=1.0)
            p.shelf(2.5, 3.4, 2.6, 2.1, 0.34, 4, "#e4e2da", ("boxes", "bottles", "boxes"))
        p.tube(-1.6, 1.4, 1.6, y=2.78, reach=5.2, day=0.75, power=0.95)
        p.tube(2.0, 1.2, 1.6, y=2.78, reach=5.0, day=0.7, power=0.95)
        for q, cols in ((left, 3), (right, 3)):
            p.pane((q[0] + q[2]) / 2, 0, q[2] - q[0], q[3] - q[1], cols, 1, "#c3cdd0", 0.06, y=q[1])
        p.pane(0.075, 0, 1.75, 2.55, 2, 1, "#8fa1ad", 0.07, y=0.05)
        for x in (-0.22, 0.37):                                                  # the doors that open by themselves
            p.box(x - 0.13, 1.15, -0.02, 0.26, 0.3, 0.02, CREAM, marks=[*flower(x, 1.3, -0.02, 0.11, BUTTER, "#a5704f")])
        for i, (x, word, c) in enumerate(((-3.55, "新発売", CORAL), (-2.6, "お弁当", LEAF), (3.5, "半額", CORAL))):
            p.box(x - 0.34, 1.75, -0.02, 0.68, 0.62, 0.02, CREAM, marks=[(p.front(x - 0.3, 1.79, x + 0.3, 2.06, -0.02), (BUTTER, "#a9d3a8", "#f0b79a")[i]), *p.write(word, x, 2.14, -0.02, 0.17, c, wide=0.58)])
        # the great band with its three colours and the name
        p.box(a - 0.15, 2.72, -0.55, w + 0.3, 1.08, 0.55, p.glow(CREAM, "#fff3d2"), side=p.glow(CREAM, "#fff3d2"), top="#d9d3c6", marks=[(p.front(a - 0.15, 2.72, b + 0.15, 2.9, -0.55), p.glow(TEAL, "#86d3c0")), (p.front(a - 0.15, 2.94, b + 0.15, 3.0, -0.55), p.glow(CORAL, "#f58f74")), (p.front(a - 0.15, 3.68, b + 0.15, 3.8, -0.55), p.glow(TEAL, "#86d3c0")),
             *flower(-1.9, 3.34, -0.55, 0.3, p.glow(BUTTER, "#ffcf62"), "#a5704f"), *p.write("ひまわりマート", 0.2, 3.13, -0.55, 0.42, p.glow("#4a8f86", "#3f9486"), wide=3.6), *p.write("24", 2.62, 3.13, -0.55, 0.42, p.glow(CORAL, "#e8684c"))])
        p.box(a, h, 0.8, w, 0.12, 5, "#cfc9c0")
        for x in (-2.6, 1.9):
            p.box(x, h + 0.1, 2.4, 1.0, 0.6, 0.8, "#d3d3d0", top="#e6e6e2")
    # on the pavement: bins, flags, a machine, the tall sign
    for i, (c, word) in enumerate(((TEAL, "カン"), (CORAL, "ビン"), ("#7f9fc9", "紙"))):
        p.bin(2.75 + i * 0.46, 7.3, c, 0.82, 0.42, word)
    p.flag(-1.35, 6.9, "おでん", 2.1, 0.46, CORAL)
    p.flag(-2.0, 7.0, "コーヒー", 2.1, 0.46, "#a5704f")
    p.vending(-2.9, 7.2, INDIGO, lamp=False)
    p.basket(0.0, 7.5, 0.4, CORAL, 4)
    with p.at(-1.75, 5.9, turn=6):
        p.bicycle(0, 0, CORAL)
    p.pole(-3.3, 6.4, 7.4)
    for y in (6.6, 7.0):
        p.wire((-3.3, y, 6.4), (9, y + 0.7, 9.5), 0.5, 0.024)
        p.wire((-3.3, y, 6.4), (-9, y + 0.5, 5.5), 0.5, 0.024)
    p.lamp(0.4, 2.5, 7.2, "#fff0cc", reach=5.4, power=1.0, aim=(0, -0.75, -0.6), shadows=False)
    p.lamp(3.0, 2.5, 7.2, "#fff0cc", reach=5.0, power=0.9, aim=(0, -0.75, -0.6), shadows=False)
    p.lamp(0.4, 3.8, 4.3, "#ffd9a0", reach=4.8, power=0.7, aim=(0, -1, 0.3))
    branch(p)
    p.clouds = CLOUDS
    return p


def convenience_inside(light: str | Light = "night") -> Place:
    p = Place(light, horizon=850, eye=1.55, turn=-2, lens=0.92, focus=(0, 1.2, 4), seed=93, window="left", awake=0.8)
    p.spots = {"aisle": (-0.42, 2.75), "clerk": (1.05, 4.0, 0.22), "drinks": (-0.75, 4.3)}
    a, b, d, h = -2.3, 2.4, 5.6, 2.85
    with p.at(a, 1.0, turn=-90):                                                 # the street behind the glass
        p.add((p.lay(-4, 0, 9, 12, -0.1), "#c9bfb8"), casts=False, takes=False)
        p.add((p.front(-4, -0.1, 9, 8, 8.5), "#e2c3a4"), marks=[(p.front(-3.4 + i * 1.5, 1.0 + j * 2, -2.5 + i * 1.5, 2.2 + j * 2, 8.5), p.glow("#7f9fb8", "#ffd48a", (i + j) % 2)) for i in range(8) for j in range(3)], casts=False, takes=False)
        p.crown(3.2, 1.6, 5.5, 3.4, 2.6, GREENS, 5, takes=False, casts=False)
    p.room(a, b, d, h, "tiles", "#f1ebdd", "#ece7db", left=[(1.0, 0.5, 3.0, 2.4)], over=[(p.lay(a, z, b, z + 0.02, h), "#d6d0c2") for z in (1.2, 2.4, 3.6, 4.8)] + [(p.lay(x, -1.4, x + 0.02, d, h), "#d6d0c2") for x in (-1.2, 0, 1.2)],
           marks=[(p.front(a, 2.3, b, 2.42, d), TEAL), (p.front(a, 2.46, b, 2.5, d), CORAL)])
    p.pane(a + 0.02, 2.0, 2.0, 1.9, 2, 1, "#c3cdd0", 0.06, False, y=0.5, turn=-90)
    p.shelf(a + 0.32, 2.0, 1.9, 0.95, 0.3, 2, "#e4e2da", ("books", "books"), sides=False, turn=-90)
    # the wall of drinks, and the long shelf of the left
    p.cooler(-1.1, d - 0.62, 2.4, 2.25, 0.6, 3, title="飲み物")
    p.gondola(a + 0.42, 4.05, 1.7, 1.6, 0.4, 4, ("bags", "boxes", "bags", "cups"), title="お菓子", turn=-90)
    # behind the till: shelves up to the ceiling and the boards with pictures
    p.shelf(1.32, d - 0.36, 2.1, 1.95, 0.34, 4, "#e4e2da", ("boxes", "boxes", "bottles", "boxes"))
    p.box(0.22, 2.05, 4.75, 2.1, 0.55, 0.05, p.glow(CREAM, "#fff3d2"), marks=[(p.front(0.22, 2.05, 2.32, 2.13, 4.75), TEAL), *flower(0.5, 2.36, 4.75, 0.17, BUTTER, "#a5704f"), *p.write("ひまわりマート", 1.48, 2.24, 4.75, 0.24, "#4a8f86", wide=1.5)])
    for x in (0.4, 2.1):
        p.box(x, 2.6, 4.77, 0.02, h - 2.6, 0.02, INK, casts=False)
    # the counter with the till, the hot case, and what one buys at the last moment
    p.counter(1.32, 3.0, 2.1, 0.98, 0.62, "#ece6da", WHITE, 0, foot=INK)
    p.add((p.front(0.27, 0.62, 2.37, 0.72, 2.998), TEAL), (p.front(0.27, 0.54, 2.37, 0.58, 2.998), CORAL), casts=False)
    p.steamer(1.98, 3.12, 0.5, 0.62, y=0.98)
    p.register(1.5, 3.14, y=0.98)
    p.showcase(0.56, 3.1, 0.5, 0.36, 0.34, "#c3cdd0", 1, ("roll bun crown", "sandwich roll"), base=0.04, y=0.98)
    p.gondola(1.0, 2.62, 1.2, 0.82, 0.32, 3, ("bags", "boxes", "boxes"))
    p.basket(-0.05, 3.5, 0.4, CORAL, 5)
    p.tube(-0.9, 2.4, 1.5, y=h, reach=5.4, day=0.8, power=1.0)
    p.tube(1.2, 2.2, 1.5, y=h, reach=5.4, day=0.7, power=1.0)
    p.tube(-0.9, 4.3, 1.5, y=h, light=False)
    p.tube(1.2, 4.2, 1.5, y=h, reach=3.6, day=0.5, power=0.7)
    return p
