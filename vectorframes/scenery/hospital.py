"""A hospital: outside, the reception with its corridor, an operating theatre and the room where a doctor talks with somebody. Own design: さくら総合病院 is "Sakura general hospital"."""

from __future__ import annotations

from vectorframes.colour import shadow
from vectorframes.place_rooms import square_tiles
from vectorframes.places import Light, Place, ring
from vectorframes.scenery.shops import CLOUDS, branch, pavement
from vectorframes.scenery.temple import BLOSSOM, GREENS

WOOD, CREAM, CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, LILAC, WHITE, STEEL, PINK = "#cf9d70", "#fbf0d8", "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#9a86b8", "#f3f1ec", "#b9c3cf", "#e6a0ac"


def cross(p: Place, x: float, y: float, z: float, r: float, color: str) -> list:
    return [(p.front(x - r * 0.32, y - r, x + r * 0.32, y + r, z), color), (p.front(x - r, y - r * 0.32, x + r, y + r * 0.32, z), color)]


def hospital(light: str | Light = "morning") -> Place:
    Z = 11.0
    p = Place(light, horizon=1180, eye=1.6, turn=-3, lens=1.16, focus=(-0.6, 3.6, Z), seed=121)
    p.spots = {"pavement": (-0.1, 5.0), "door": (-0.9, 8.4), "ambulance": (1.3, 6.4)}
    pavement(p, 4.2, 6.6, "#e4d9cc")
    p.add((p.lay(-20, 6.6, 20, 11, 0.003), "#bdb7bb"), marks=[*p.dabs(50, -6, 5, 6.7, 10.6, "#bdb7bb", 0.003, 0.18), (p.lay(-20, 6.6, 20, 6.72, 0.003), "#f3ead8")], casts=False)
    p.crown(-9.5, 5.0, 24, 9, 8, GREENS, 4, takes=False, casts=False, far=0.12)
    p.building(8.8, 19, 6, 11, 5, "#d9cbb9", 5, 4, far=0.12, casts=False)
    cream = "#f2e8d5"
    # the tall body with its wing, and the entrance under a canopy
    p.building(-1.9, Z + 3.9, 7.4, 14.2, 7, cream, 6, 5, 3.5, awake=0.75, glass="#7f9fb8")
    p.building(4.4, Z + 1.4, 6.2, 7.9, 6, "#e6d3bd", 3, 4, 0.5, awake=0.7, glass="#7f9fb8")
    with p.at(-1.7, Z):
        w = 7.4
        holes = ((-3.3, 0.4, -1.25, 2.7), (-1.0, 0.05, 1.0, 2.7), (1.25, 0.4, 3.3, 2.7))
        p.facade(0, 0, w, 3.6, cream, holes, 3.8, 2.95, "#f3ecdd", "#e3ddd0", d=4.5, marks=[(p.front(-w / 2, 0, w / 2, 0.4, 0), "#cdb9a4")])
        with p.awake():
            p.counter(-1.9, 2.4, 2.4, 1.0, 0.5, WOOD, WHITE)
            p.box(-3.0, 2.3, 3.6, 2.2, 0.36, 0.05, TEAL, marks=p.write("受付", -1.9, 2.37, 3.6, 0.22, CREAM))
            for x in (1.7, 2.6):
                p.bench(x, 2.0, 0.85, TEAL)
            p.plant(3.1, 2.6, 1.2, 0.36, CREAM)
            p.frame(0.4, 3.75, 0.9, 0.7, "flower", y=1.3)
        for q in (holes[0], holes[2]):
            p.pane((q[0] + q[2]) / 2, 0, q[2] - q[0], q[3] - q[1], 2, 1, "#a9b9bf", 0.06, y=q[1])
        p.pane(0, 0, 2.0, 2.65, 2, 1, "#8fa1ad", 0.07, y=0.05)
        p.box(-2.2, 2.98, -2.3, 4.4, 0.3, 2.3, WHITE, side="#e6e0d2", top="#ffffff", marks=[(p.front(-2.2, 2.98, 2.2, 3.05, -2.3), TEAL)])
        for x in (-2.0, 1.86):
            p.box(x, 0, -2.2, 0.16, 2.98, 0.16, WHITE)
        for x in (-1.0, 0.8):
            p.box(x, 2.94, -1.5, 0.5, 0.05, 0.3, p.glow(CREAM, "#fff6dc"), casts=False)
        p.box(-1.9, 3.3, -2.15, 3.8, 0.62, 0.1, p.glow(TEAL, "#7fcab8"), marks=[*p.write("さくら総合病院", 0.24, 3.44, -2.15, 0.36, p.glow(CREAM, "#fffaf0"), wide=2.9), (ring(-1.52, 3.61, -2.15, 0.22, 22), p.glow(CREAM, "#fffaf0")), *cross(p, -1.52, 3.61, -2.15, 0.14, p.glow(TEAL, "#4f9f8e"))])
    # the sign on the roof
    p.box(-3.0, 14.2, Z + 4.3, 2.2, 2.0, 0.3, p.glow(TEAL, "#7fcab8"), marks=[(p.front(-2.9, 14.3, -0.9, 16.1, Z + 4.3), p.glow("#7fbfb2", "#8fd6c4")), *cross(p, -1.9, 15.2, Z + 4.3, 0.66, p.glow(CREAM, "#fffaf0"))])
    # an ambulance, a tree in blossom, benches and hedges
    p.ambulance(2.15, 8.3)
    p.add(([(-3.95, 0, 7.6), (-3.65, 0, 7.6), (-3.72, 2.4, 7.6), (-3.9, 2.4, 7.6)], "#84605a"))
    p.crown(-3.8, 3.2, 7.6, 2.8, 2.3, BLOSSOM, 6, lumps=11)
    p.hedge(-4.2, 8.6, 2.6, 0.6, 0.5)
    p.bench(-2.1, 6.9, 1.4, WOOD, turn=-12)
    p.street_lamp(-2.95, 6.3, 3.8, 5.0, 0.9)
    p.lamp(-1.7, 2.85, Z - 1.2, "#fff0cc", reach=5.0, power=1.0, aim=(0, -0.85, -0.35), shadows=False)
    p.lamp(1.9, 3.6, 6.2, "#ffd9a0", reach=5.0, power=0.8, aim=(0.1, -0.8, 0.45), shadows=False)
    p.lamp(0.2, 3.8, 4.2, "#ffd9a0", reach=4.8, power=0.7, aim=(0, -1, 0.3), shadows=False)
    branch(p)
    p.clouds = CLOUDS
    return p


def door(p: Place, x: float, z: float, turn: float, color: str = "#8fb8ae", plate: str = "", w: float = 1.0, h: float = 2.1) -> None:
    """A sliding door of a hospital on a wall, with its small window, its bar and its plate."""
    with p.at(x, z, turn=turn):
        marks = [(p.front(-w / 2 + 0.06, 0, w / 2 - 0.06, h - 0.06, -0.03), color), (p.front(-w * 0.2, h * 0.52, w * 0.12, h * 0.84, -0.03), p.glow("#cfe3e4", "#fff0c8")), (p.front(w * 0.27, h * 0.36, w * 0.32, h * 0.6, -0.03), WHITE), (p.front(-w / 2 + 0.06, 0, w / 2 - 0.06, 0.16, -0.03), shadow(color, 0.2))]
        p.box(-w / 2, 0, -0.03, w, h, 0.03, WHITE, marks=marks)
        if plate:
            p.box(-0.3, h + 0.08, -0.05, 0.6, 0.2, 0.05, INDIGO, marks=p.write(plate, 0, h + 0.115, -0.05, 0.13, CREAM, wide=0.52))


def hospital_reception(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=840, eye=1.52, turn=-8, lens=0.92, focus=(0, 1.2, 4), seed=123, window="right", awake=0.72)
    p.spots = {"corridor": (0.3, 2.95), "reception": (-1.18, 3.75, 0.14), "bench": (1.25, 4.4)}
    a, b, d, h = -2.5, 1.9, 13.5, 2.85
    with p.at(b, 1.2, turn=90):
        p.add((p.lay(-14, 0, 6, 12, -0.1), "#a9bf7c"), casts=False, takes=False)
        for i in range(5):
            p.crown(-10 + i * 3.2, 2.0, 4.6 + i % 2, 3.4, 3.0, BLOSSOM if i % 2 else GREENS, 5 + i, takes=False, casts=False)
    wall, mint = "#f4eddc", "#a9cdbf"
    guide = [(p.lay(0.05 + i * 0.1, 0.4, 0.12 + i * 0.1, d), c) for i, c in enumerate((CORAL, BUTTER, TEAL))]
    windows = [(1.4, 0.95, 3.2, 2.3), (4.4, 0.95, 6.2, 2.3), (9.2, 0.95, 10.8, 2.3)]
    p.room(a, b, d, h, [*square_tiles(p, a, b, 0.4, d, 0.6, ("#e9e1d2", "#e2dacb")), *guide], wall, "#efe9dc", right=windows, low=(0.9, mint), over=[(p.lay(a, z, b, z + 0.02, h), "#d6d0c2") for z in range(1, 13)])
    for z0, _, z1, _ in windows:
        p.pane(b - 0.02, (z0 + z1) / 2, z1 - z0, 1.35, 2, 1, "#a9b9bf", 0.06, False, y=0.95, turn=90)
    # the reception on the left: its counter, who receives, the shelves of files, the sign
    p.counter(-1.55, 2.95, 1.75, 1.05, 0.5, WOOD, WHITE)
    p.box(-2.5, 0, 5.0, 1.75, h, 0.12, wall, marks=[(p.front(-2.5, 0, -0.75, 0.9, 5.0), mint)])
    p.shelf(-1.72, 4.66, 1.35, 1.85, 0.32, 5, "#e3d3ba", ("books", "books", "boxes"))
    p.box(-1.95, 2.12, 2.98, 1.2, 0.42, 0.08, p.glow(TEAL, "#7fcab8"), marks=[*p.write("受付", -1.2, 2.2, 2.98, 0.27, p.glow(CREAM, "#fffaf0")), (ring(-1.72, 2.33, 2.98, 0.15, 20), CREAM), *cross(p, -1.72, 2.33, 2.98, 0.095, TEAL)])
    for x in (-1.85, -0.87):
        p.box(x, 2.54, 3.0, 0.02, h - 2.54, 0.02, STEEL, casts=False)
    p.screen(-1.85, 3.12, 0.44, 0.28, "off", y=1.05)
    p.vase(-0.88, 3.1, 0.22, CREAM, PINK, y=1.05)
    p.box(-1.32, 1.05, 3.05, 0.26, 0.17, 0.02, CREAM, marks=[(p.front(-1.29, 1.08, -1.09, 1.11, 3.05), TEAL), (p.front(-1.29, 1.14, -1.13, 1.17, 3.05), INK)])
    # the corridor: doors with their names, a rail, benches, signs that hang
    for i, (z, name) in enumerate(((6.6, "内科"), (9.0, "外科"), (11.4, "小児科"))):
        door(p, a + 0.02, z, -90, ("#8fb8ae", "#e3b48f", "#9fb3d0")[i], name)
    for z0, z1 in ((5.2, 6.0), (7.2, 8.4), (9.6, 10.8)):
        p.box(a + 0.02, 0.86, z0, 0.07, 0.06, z1 - z0, WOOD)
    p.bench(1.5, 4.55, 1.6, TEAL, turn=90)
    p.bench(1.5, 7.4, 1.6, CORAL, turn=90)
    p.plant(1.55, 5.75, 1.15, 0.34, CREAM)
    p.box(-0.72, 2.3, 6.0, 2.3, 0.34, 0.06, INDIGO, marks=[*p.write("検査室", 0.08, 2.37, 6.0, 0.2, CREAM, wide=0.8), *p.write("手術室", 1.1, 2.37, 6.0, 0.2, CREAM, wide=0.8), ([(-0.6, 2.47, 6.0), (-0.42, 2.57, 6.0), (-0.42, 2.5, 6.0), (-0.32, 2.5, 6.0), (-0.32, 2.44, 6.0), (-0.42, 2.44, 6.0), (-0.42, 2.37, 6.0)], BUTTER)])
    for x in (-0.6, 1.45):
        p.box(x, 2.64, 6.02, 0.02, h - 2.64, 0.02, STEEL, casts=False)
    # at the end: the doors of the theatre
    for x in (-0.72, 0.12):
        p.box(x - 0.4, 0, d - 0.05, 0.8, 2.15, 0.05, "#9fc4ba", marks=[(ring(x, 1.5, d - 0.05, 0.16, 20), WHITE), (ring(x, 1.5, d - 0.05, 0.12, 20), p.glow("#cfe3e4", "#fff0c8"))])
    p.sign(-0.3, d - 0.08, 1.1, 0.3, "手術室", CORAL, y=2.3)
    p.clock(-1.02, 4.98, 0.17, y=2.35)
    for z in (2.2, 4.4, 7.0, 9.8):
        p.tube(-0.3, z, 1.5, y=h, light=False)
    p.lamp(-0.1, h - 0.14, 2.6, "#fff6e4", reach=5.0, power=0.8, always=True)
    p.lamp(-0.1, h - 0.14, 5.6, "#fff6e4", reach=5.4, power=0.6, always=True, shadows=False)
    p.lamp(-0.1, h - 0.14, 9.6, "#fff6e4", reach=5.8, power=0.6, always=True, shadows=False)
    p.lamp(-1.55, 2.05, 3.3, "#ffe6b8", reach=2.6, power=0.7, shadows=False)
    return p


def surgery(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=850, eye=1.52, turn=-2, lens=0.92, focus=(0, 1.2, 3.7), seed=125, window="left", awake=0.55)
    p.spots = {"surgeon": (-0.35, 4.05, 0.12), "assistant": (0.62, 4.05, 0.12), "door": (1.25, 2.8)}
    a, b, d, h = -2.2, 2.2, 5.2, 3.0
    with p.at(a, 1.4, turn=-90):
        p.crown(1.2, 2.4, 4.6, 4.6, 2.6, GREENS, 5, takes=False, casts=False)
    green = "#9cc7ba"
    tiles = p.wall_tiles(a, b, 0.0, 1.9, d, 0.3, green, 0.6)
    p.room(a, b, d, h, "tiles", "#e3ede6", "#e3e8e2", left=[(1.6, 1.55, 3.6, 2.35)], side="#c5dcd2", marks=[*tiles, (p.front(a, 1.9, b, 1.95, d), WHITE)])
    p.pane(a + 0.02, 2.6, 2.0, 0.8, 3, 1, "#a9b9bf", 0.05, False, y=1.55, turn=-90)
    # at the back: the doors with round windows, a cabinet of glass, a lit plate
    for x in (0.98, 1.72):
        p.box(x - 0.355, 0, d - 0.06, 0.71, 2.15, 0.06, "#8db5c0", marks=[(ring(x, 1.52, d - 0.06, 0.15, 20), WHITE), (ring(x, 1.52, d - 0.06, 0.11, 20), p.glow("#dcebe9", "#fff0c8")), (p.front(x - 0.355, 0.2, x + 0.355, 0.42, d - 0.06), STEEL), (p.front(x + (0.27 if x < 1.3 else -0.31), 0.95, x + (0.31 if x < 1.3 else -0.27), 1.2, d - 0.06), WHITE)])
    p.sign(1.35, d - 0.12, 0.95, 0.27, "手術中", CORAL, y=2.28)
    p.shelf(-1.5, d - 0.4, 1.15, 2.0, 0.38, 5, "#d6dfe0", ("boxes", "bottles", "boxes", "jars", "bottles"), colors=(WHITE, "#8fc0b6", "#a9c6e0", CREAM, "#e3b48f"))
    p.xray(-0.42, d - 0.06, 0.62, 0.74, y=1.28)
    p.xray(0.28, d - 0.06, 0.46, 0.6, "hand", y=1.36)
    p.clock(-0.05, d - 0.02, 0.17, y=2.42)
    # the table under its lamp, and the machines around it
    p.operating_table(0.05, 3.1, 2.1, 0.62, 0.9)
    p.surgical_lamp(0.08, 3.25, 0.42, 0.72, 0.2, y=h)
    p.monitor_cart(-1.55, 3.55, "heart", 1.5, turn=-14)
    p.iv_stand(-1.02, 3.72, y=0)
    p.trolley(1.42, 3.25, 0.62, 0.84, 0.4)
    p.monitor_cart(1.75, 4.15, "code", 1.3, turn=12)
    p.stool(-1.35, 2.75, 0.5, 0.17, TEAL, STEEL)
    p.tube(-0.7, 2.3, 1.4, y=h, reach=5.0, day=0.6, power=0.7)
    p.tube(0.9, 4.4, 1.5, y=h, reach=4.4, day=0.5, power=0.6)
    return p


def consultation(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=850, eye=1.48, turn=2, lens=0.92, focus=(0, 1.1, 3.6), seed=127, window="right", awake=0.35)
    p.spots = {"doctor": (-0.95, 3.75, 0.1), "patient": (0.55, 3.1), "door": (1.2, 2.75)}
    a, b, d, h = -2.0, 2.1, 4.8, 2.75
    with p.at(b, 1.4, turn=90):
        p.add((p.lay(-7, 0, 5, 9, -0.1), "#a9bf7c"), casts=False, takes=False)
        p.crown(-2.4, 2.0, 4.0, 3.6, 2.8, BLOSSOM, 5, takes=False, casts=False)
        p.crown(1.0, 1.8, 4.6, 3.6, 2.8, GREENS, 8, takes=False, casts=False)
    wall, peach = "#f6ead2", "#e9c3a4"
    p.room(a, b, d, h, "boards", wall, "#efe4cf", right=[(1.8, 0.95, 3.6, 2.2)], low=(0.9, peach))
    p.pane(b - 0.02, 2.7, 1.8, 1.25, 2, 1, CREAM, 0.06, False, y=0.95, turn=90)
    p.curtain(b - 0.1, 1.68, 0.42, 1.5, "#a9cdbf", 4, y=0.85, turn=90)
    # the desk of the doctor on the left, with the screen, the plate on its box of light
    p.desk(-1.15, 2.85, 1.5, 0.66, 0.74, WOOD)
    p.screen(-1.45, 3.2, 0.46, 0.3, "work", y=0.74, turn=-12)
    p.desk_lamp(-0.62, 3.2, CORAL, 1.8, y=0.74)
    with p.at(-1.0, 2.95, turn=5, y=0.743):
        p.add((p.lay(-0.15, 0, 0.15, 0.21), "#fffdf6"), marks=[(p.lay(-0.11, 0.04 + k * 0.04, 0.05 + 0.02 * (k % 3), 0.05 + k * 0.04), "#9aa3b8") for k in range(4)], casts=False)
    p.cup(-0.74, 3.0, TEAL, 0.04, 0.08, y=0.74)
    p.xray(-1.38, d - 0.06, 0.62, 0.76, y=1.3)
    p.shelf(-0.55, d - 0.3, 0.78, 1.15, 0.3, 3, "#dcb98f", ("books", "books", "boxes"))
    p.vase(-0.72, d - 0.16, 0.24, "#7f9fc9", PINK, y=1.15)
    p.frame(-0.5, d - 0.02, 0.5, 0.62, "hill", y=1.62)
    # on the right: the bed behind its curtain, the letters for the eyes, the scale
    p.bed(1.28, 3.05, 0.78, 1.7, "#cfd8d8", "#9cc7ba", WHITE, 0.56)
    p.box(0.02, 2.42, 3.0, 0.03, 0.03, 1.75, STEEL)
    p.curtain(0.42, 4.42, 0.8, 1.9, "#a9cdbf", 7, y=0.5)
    p.frame(1.3, d - 0.02, 0.5, 0.78, "eye", y=1.45)
    p.stool(0.35, 3.0, 0.45, 0.18, TEAL, STEEL)
    p.plant(-0.15, 4.35, 0.95, 0.3, CREAM)
    p.clock(1.3, d - 0.02, 0.13, y=2.45)
    p.tube(0.0, 2.6, 1.6, y=h, reach=5.0, day=0.5, power=0.85)
    p.lamp(0.2, 0.9, 3.0, "#ffe6b8", reach=2.4, power=0.4, aim=(0, 1, 0.3), shadows=False)
    return p
