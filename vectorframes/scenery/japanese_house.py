"""The rooms of a Japanese house: dining room, kitchen, bedroom, bathroom and entrance. Own design."""

from __future__ import annotations

import math

from vectorframes.colour import mix, shadow
from vectorframes.places import Light, Place

WOOD, DARK, PALE, PLASTER, CREAM = "#b97f55", "#80594e", "#e0bd8c", "#ecdcb8", "#fbf0d8"
CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, WHITE_ = "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#f3f1ec"


def garden(p: Place, x: float, z0: float, z1: float) -> None:
    """What is seen through a window of the left: a fence, a hedge, a tree."""
    with p.at(x, z0, turn=-90):
        w = z1 - z0
        p.add((p.lay(-3, 0, w + 3, 5, -0.25), "#a9bf7c"), casts=False, takes=False)
        p.add((p.front(-3, -0.25, w + 5, 1.45, 3.2), "#c99a68"), marks=[(p.front(-3 + i * 0.2, -0.25, -3 + i * 0.2 + 0.02, 1.45, 3.2), "#9c6f55") for i in range(60)], casts=False, takes=False)
        p.crown(w * 0.35, 2.7, 3.6, 3.4, 2.2, seed=5, takes=False, casts=False)
        p.crown(w + 2.0, 2.2, 3.4, 2.6, 1.9, seed=11, takes=False, casts=False)
        p.leaves(w * 0.6, 0.25, 2.6, w + 3, 0.9, 130, size=(0.1, 0.22), takes=False, casts=False)


def dining_room(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=860, eye=1.42, turn=-4, lens=0.92, focus=(0, 0.9, 3.4), seed=3, window="left")
    p.spots = {"table": (-0.62, 3.75), "door": (0.85, 3.8), "window": (-1.3, 3.0)}
    a, b, d, h = -1.95, 1.95, 4.3, 2.95
    beams = [(p.lay(a + i * 0.39, -1.4, a + i * 0.39 + 0.025, d, h), shadow("#d3ab7c", 0.3)) for i in range(11)]
    garden(p, a, 0.4, 3.9)
    p.room(a, b, d, h, "tatami", PLASTER, "#d3ab7c", left=[(0.2, 0.0, 3.75, 2.0)], over=beams)
    for z in (0.6, 1.85, 3.1):                                                  # beams across the ceiling
        p.box(a, h - 0.12, z, b - a, 0.12, 0.12, DARK)
    # the frame of the room: posts and the long rail at the height of the doors
    for x in (a, b - 0.1):
        p.box(x, 0, d - 0.1, 0.1, h, 0.1, DARK)
    p.box(a, 2.0, d - 0.07, b - a, 0.09, 0.07, DARK, top=WOOD)
    p.box(b - 0.06, 2.0, -1, 0.06, 0.09, d + 1, DARK)
    p.box(a, 2.0, -1, 0.06, 0.09, d + 1, DARK)
    # carved screen over the doors
    p.add((p.front(-0.55, 2.2, 1.75, 2.72, d - 0.02), WOOD), marks=[(p.front(-0.5 + i * 0.075, 2.25, -0.5 + i * 0.075 + 0.045, 2.67, d - 0.02), DARK) for i in range(30)])
    # the open side to the garden: two sliding screens pushed aside, and the edge of the floor
    p.shoji(a + 0.03, 1.5, 0.7, 2.0, 3, 6, turn=-90, foot=0.4)
    p.shoji(a + 0.03, 3.42, 0.66, 2.0, 3, 6, turn=-90, foot=0.4)
    p.box(a - 0.75, -0.06, 0.6, 0.8, 0.06, 3.4, PALE)
    # at the back: sliding doors of painted paper, and the alcove with its scroll
    for i, x in enumerate((0.03, 1.16)):
        dots = [([(x + r0 + math.cos(k * 0.6) * q, y + math.sin(k * 0.6) * q, d - 0.03) for k in range(11)], c) for r0, y, q, c in ((-0.25, 0.62, 0.2, "#d9b98a"), (0.12, 0.5, 0.27, "#cfa876"), (0.36, 0.8, 0.13, "#e0c79c"))]
        p.add((p.front(x - 0.56, 0, x + 0.56, 1.99, d - 0.03), "#f4e6c6"), marks=[*dots, *[(p.front(x + s * 0.56 - 0.02, 0, x + s * 0.56 + 0.02, 2, d - 0.03), DARK) for s in (-1, 1)], (p.front(x - 0.56, 0, x + 0.56, 0.05, d - 0.03), DARK), (p.front(x - 0.56, 1.95, x + 0.56, 2, d - 0.03), DARK),
                                                                                                                      ([(x + (0.42 if i == 0 else -0.42) + math.cos(k * 0.5) * 0.045, 0.95 + math.sin(k * 0.5) * 0.045, d - 0.03) for k in range(13)], DARK)])
    p.add((p.front(a + 0.1, 0, -0.62, 1.99, d - 0.02), "#cfae84"))
    p.box(a + 0.1, 0, d - 0.42, 1.23, 0.13, 0.4, WOOD, top=mix(WOOD, "#ffffff", 0.25))
    p.box(-0.68, 0, d - 0.42, 0.1, 2.0, 0.1, DARK)
    sx = -1.28
    p.add((p.front(sx - 0.23, 0.72, sx + 0.23, 1.86, d - 0.05), "#7f9a8c"), marks=[(p.front(sx - 0.18, 0.86, sx + 0.18, 1.74, d - 0.05), CREAM), *p.write("和", sx, 1.32, d - 0.05, 0.32, INK), *p.write("心", sx, 0.96, d - 0.05, 0.32, INK)])
    p.box(sx - 0.26, 0.69, d - 0.07, 0.52, 0.035, 0.035, DARK)
    p.vase(sx + 0.36, d - 0.24, 0.22, INDIGO, "#ee9a86", y=0.13)
    p.drum(sx - 0.32, 0.13, d - 0.24, 0.05, 0.16, "#d98a6a", r2=0.09, top=INK)
    # the low table, laid for tea
    with p.at(0.05, -0.35):
        p.table(0.12, 2.75, 1.35, 0.85, 0.34, "#a5684a", leg=0.09)
        p.box(-0.02, 0.34, 3.0, 0.42, 0.018, 0.28, DARK, top="#a4745c")
        p.drum(0.18, 0.358, 3.14, 0.075, 0.1, TEAL, top=mix(TEAL, "#ffffff", 0.3), r2=0.085)
        p.drum(0.18, 0.458, 3.14, 0.02, 0.025, INK)
        p.box(0.26, 0.4, 3.13, 0.07, 0.03, 0.03, TEAL)
        for x, z, c in ((-0.32, 2.95, CREAM), (0.56, 2.92, CREAM), (-0.22, 3.4, "#d6e2dc")):
            p.cup(x, z, c, drink="#a9bd6c", y=0.34)
        p.drum(0.53, 0.34, 3.36, 0.09, 0.045, CORAL, r2=0.14, top="#f0c27a")
        for x, y in ((0.49, 0.4), (0.56, 0.4), (0.53, 0.45)):
            p.drum(x, y - 0.02, 3.35, 0.035, 0.05, "#f2a25c", r2=0.03, n=10)
        p.cushion(-0.95, 2.95, color=INDIGO)
        p.cushion(1.18, 2.9, color=CORAL)
        p.cushion(0.12, 3.75, color=INDIGO)
    # the chest of the right, with what a family leaves on it
    p.cabinet(b - 0.42, 3.05, 1.2, 0.72, 0.4, WOOD, doors=2, drawers=1, turn=90)
    p.paper_lamp(b - 0.22, 3.45, 0.11, 0.36, y=0.72)
    p.frame(b - 0.18, 2.85, 0.26, 0.2, "hill", y=0.73, turn=78)
    p.frame(b - 0.02, 2.0, 0.5, 0.62, "wave", y=1.2, turn=90)
    p.ceiling_lamp(0.12, 2.75, 0.32, 0.2, 0.62, y=h, reach=5.2)
    return p


def kitchen(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=840, eye=1.5, turn=5, lens=0.92, focus=(0, 1.1, 3.4), seed=8, window="left")
    p.spots = {"floor": (0.42, 2.7), "stove": (-0.2, 3.05), "door": (1.3, 3.3)}
    a, b, d, h = -1.85, 1.95, 4.1, 2.75
    wall, wood, green = "#f4e6c8", "#c98f62", "#7fae9d"
    garden(p, a, 0.8, 3.6)
    tiles = p.wall_tiles(a, 0.95, 0.88, 1.5, d, 0.16, "#dcebe6")
    p.room(a, b, d, h, "boards", wall, "#e6cfa6", left=[(1.35, 1.0, 3.0, 2.15)], low=(0.85, "#d9b483"), marks=tiles, over=[(p.lay(a + i * 0.45, -1.4, a + i * 0.45 + 0.02, d, h), "#c9a878") for i in range(10)])
    for z in (1.1, 2.7):
        p.box(a, h - 0.1, z, b - a, 0.1, 0.11, wood)
    p.sash(a + 0.04, 2.17, 1.65, 1.15, 3, 2, wood, y=1.0, turn=-90)
    # the counter along the back: sink, cooker, drawers
    p.cabinet(-1.32, d - 0.6, 1.05, 0.86, 0.6, green, doors=2, top=PALE)
    p.add((p.lay(-1.62, d - 0.5, -1.02, d - 0.14, 0.863), "#a9bcc6"), marks=[(p.lay(-1.56, d - 0.45, -1.08, d - 0.19, 0.863), "#8ba3b1")], casts=False)
    p.box(-1.335, 0.86, d - 0.12, 0.03, 0.26, 0.03, "#b9c3cf")
    p.box(-1.335, 1.1, d - 0.32, 0.03, 0.03, 0.22, "#b9c3cf")
    p.stove(-0.46, d - 0.6)
    p.steam(-0.6, d - 0.42, 0.42, 0.035, y=1.04)
    p.cabinet(0.36, d - 0.6, 0.98, 0.86, 0.6, green, doors=2, drawers=1, top=PALE)
    p.box(0.04, 0.86, d - 0.45, 0.4, 0.025, 0.26, PALE, top="#edcfa0")            # a board with what is being cut
    for i, c in enumerate(("#8fb35c", "#8fb35c", "#e98f5a", "#e98f5a", "#e98f5a")):
        p.drum(0.11 + i * 0.065, 0.885, d - 0.3, 0.028, 0.03, c, top=mix(c, "#ffffff", 0.4), n=10)
    p.drum(0.62, 0.86, d - 0.3, 0.14, 0.17, "#e9e4d8", top="#ffffff", r2=0.15, n=16, bands=((0.7, 0.78, CORAL),))       # the rice cooker
    p.drum(0.62, 1.03, d - 0.3, 0.13, 0.04, "#dcd5c6", r2=0.05, n=14)
    # shelves and a hood over it
    p.box(-0.8, 1.72, d - 0.42, 0.68, 0.16, 0.42, "#dcd5c6", side="#c9c2b6")
    p.box(-0.6, 1.88, d - 0.3, 0.28, 0.9, 0.28, "#d3ccbf")
    p.box(-0.02, 1.62, d - 0.24, 0.92, 0.035, 0.24, wood, top=PALE)
    p.goods(0.02, 0.86, 1.655, 0.24, d - 0.14, "jars", (CORAL, BUTTER, "#8fb35c", CREAM, "#b98a78"))
    p.box(-0.02, 1.98, d - 0.24, 0.92, 0.035, 0.24, wood, top=PALE)
    p.goods(0.02, 0.86, 2.015, 0.3, d - 0.14, "cups", (TEAL, CREAM, "#7f9fc9", CORAL), gap=0.03)
    for i, (n, c) in enumerate(((0.26, INK), (0.2, "#9c6f55"), (0.24, "#b9c3cf"))):       # what hangs from the shelf
        x = 0.14 + i * 0.2
        p.box(x - 0.008, 1.62 - n, d - 0.1, 0.016, n, 0.012, c, casts=False)
        p.add(([(x + math.cos(k * 0.52) * 0.05, 1.6 - n + math.sin(k * 0.52) * 0.055, d - 0.1) for k in range(12)], c), casts=False)
    p.box(-1.72, 1.72, d - 0.34, 0.86, 0.72, 0.34, green, side=shadow(green, 0.12), marks=[(p.front(-1.69 + i * 0.41, 1.75, -1.31 + i * 0.41, 2.41, d - 0.34), mix(green, "#ffffff", 0.16 + 0.05 * i)) for i in range(2)] + [(p.front(x, 1.8, x + 0.02, 1.93, d - 0.34), INK) for x in (-1.36, -1.23)])
    p.add(([(-0.98, 1.72, d - 0.08), (-0.9, 1.72, d - 0.08), (-0.9, 1.4, d - 0.08), (-0.98, 1.42, d - 0.08)], CORAL), casts=False)
    p.fridge(1.33, d - 0.64, 0.72, 1.82)
    p.crate(1.24, d - 0.5, 0.42, 0.26, 0.34, "#c99a68", "米", y=1.82)
    # the table where breakfast is taken
    p.table(1.02, 1.95, 1.15, 0.72, 0.72, wood)
    p.chair(0.72, 2.75, wood, CORAL, turn=8)
    p.chair(1.34, 2.72, wood, TEAL, turn=-6)
    for x, z, c in ((0.72, 2.32, CREAM), (1.28, 2.36, CREAM)):
        p.drum(x, 0.72, z, 0.045, 0.02, c, n=10)
        p.drum(x, 0.74, z, 0.05, 0.055, c, r2=0.085, top="#fffaf0", n=14, bands=((0.6, 0.8, INDIGO),))
        p.drum(x + 0.21, 0.72, z - 0.02, 0.045, 0.055, "#a5564a", r2=0.07, top="#c98a5e", n=14)
        p.drum(x + 0.1, 0.72, z - 0.19, 0.09, 0.012, "#d6e2dc", r2=0.12, n=16)
        p.add(([(x + 0.03, 0.735, z - 0.2), (x + 0.1, 0.735, z - 0.23), (x + 0.18, 0.735, z - 0.2), (x + 0.21, 0.735, z - 0.17), (x + 0.1, 0.735, z - 0.15)], "#ee9a7a"), casts=False)
    p.drum(1.0, 0.72, 2.16, 0.05, 0.13, INDIGO, r2=0.04, n=12, top=CREAM)
    p.frame(b - 0.02, 1.7, 0.6, 0.45, "flower", y=1.35, turn=90)
    p.clock(1.33, d - 0.02, y=2.42)
    p.ceiling_lamp(0.75, 2.35, 0.24, 0.2, 0.6, color=CORAL, night="#ffc890", y=h, reach=5.2)
    p.plant(-1.5, 2.55, 0.75, 0.28)
    return p


def bedroom(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=840, eye=1.5, turn=-5, lens=0.92, focus=(0, 1.0, 3.4), seed=5, window="left")
    p.spots = {"floor": (-0.95, 2.6), "desk": (-0.9, 3.15), "bed": (0.05, 2.9)}
    a, b, d, h = -1.95, 1.75, 4.2, 2.7
    wood, wall = "#c98f62", "#f2dcc0"
    garden(p, a, 0.8, 3.6)
    p.room(a, b, d, h, "boards", wall, "#eedfc4", left=[(1.0, 0.85, 2.75, 2.15)], over=[(p.lay(a, -1.4 + j * 0.9, b, -1.38 + j * 0.9, h), "#d8c4a2") for j in range(7)])
    p.box(a, 0, d - 0.03, b - a, 0.09, 0.03, wood)
    p.box(a, h - 0.07, d - 0.05, b - a, 0.07, 0.05, wood)
    p.sash(a + 0.04, 1.87, 1.75, 1.3, 2, 2, wood, y=0.85, turn=-90)
    p.curtain(a + 0.12, 1.02, 0.42, 1.55, "#8fb3c9", 4, 0.85, y=0.72, turn=-90)
    p.curtain(a + 0.12, 2.74, 0.42, 1.55, "#8fb3c9", 4, 0.85, y=0.72, turn=-90)
    p.box(a + 0.08, 2.27, 0.7, 0.03, 0.03, 2.4, DARK)
    # the bed with its head on the back wall
    p.add((p.lay(-1.05, 1.75, 1.45, 3.6, 0.012), "#e9c9a0"), marks=[(p.lay(-1.0, 1.8, 1.4, 3.55, 0.012), "#f3e2c4"), *((p.lay(-0.95 + i * 0.2, 1.85, -0.87 + i * 0.2, 1.95, 0.012), CORAL) for i in range(12))], casts=False)
    p.bed(0.92, 2.2, 1.25, 1.98, wood, "#6f96c4")
    # a shelf with books over the head, and pictures
    p.box(0.3, 1.52, d - 0.22, 1.25, 0.035, 0.22, wood, top=PALE)
    p.goods(0.36, 1.05, 1.555, 0.26, d - 0.12, "books")
    p.drum(1.2, 1.555, d - 0.12, 0.05, 0.1, CREAM, r2=0.07, top="#6b5148", n=10)
    p.leaves(1.2, 1.76, d - 0.13, 0.26, 0.26, 26, size=(0.05, 0.1))
    p.frame(0.55, d - 0.01, 0.42, 0.34, "hill", y=2.0)
    p.frame(1.12, d - 0.01, 0.3, 0.4, "flower", y=1.98)
    # the desk by the window
    p.desk(-1.13, d - 0.68, 1.35, 0.62, 0.73, wood)
    p.screen(-1.2, d - 0.32, 0.56, 0.34, "code", 0.13, y=0.73)
    p.box(-1.42, 0.73, d - 0.58, 0.42, 0.02, 0.14, "#e9e4d8", marks=(), top="#c9d2d6")
    p.desk_lamp(-1.68, d - 0.38, y=0.73)
    p.cup(-0.82, d - 0.48, CORAL, y=0.73)
    p.goods(-0.86, -0.52, 0.73, 0.24, d - 0.15, "books")
    with p.at(-1.05, d - 0.78, turn=170):
        p.chair(0, 0, wood, BUTTER)
    p.box(-1.7, 1.72, d - 0.22, 1.05, 0.035, 0.22, wood, top=PALE)
    p.goods(-1.66, -1.15, 1.755, 0.3, d - 0.12, "books")
    p.goods(-1.05, -0.7, 1.755, 0.2, d - 0.12, "boxes")
    # the night table and the wardrobe of the right
    p.cabinet(0.06, d - 0.45, 0.4, 0.48, 0.42, wood, doors=0, drawers=2)
    p.paper_lamp(0.06, d - 0.36, 0.1, 0.28, y=0.48)
    p.ceiling_lamp(-0.1, 2.5, 0.3, 0.14, 0.32, y=h, reach=5.0)
    for x, z, t in ((-0.55, 1.9, 20), (-0.36, 1.86, 8)):                            # slippers
        with p.at(x, z, turn=t):
            p.box(-0.05, 0.012, 0, 0.1, 0.03, 0.24, CORAL, top="#ea8a72")
            p.box(-0.055, 0.03, 0.1, 0.11, 0.05, 0.13, "#d9604c")
    return p


def bathroom(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=820, eye=1.5, turn=-3, lens=0.9, focus=(0, 1.0, 3.0), seed=9, window="left")
    p.spots = {"basin": (0.72, 2.45), "floor": (-0.3, 2.2)}
    a, b, d, h = -1.6, 1.55, 3.5, 2.55
    wood, tile = "#c98f62", "#d3e6e2"
    garden(p, a, 0.8, 3.2)
    upper = p.wall_tiles(a, b, 0.0, 1.75, d, 0.2, tile)
    band = [(p.front(a + i * 0.2, 1.75, a + i * 0.2 + 0.19, 1.83, d), TEAL if i % 2 else INDIGO) for i in range(17)]
    p.room(a, b, d, h, "tiles", "#f6ead0", "#eedfc4", left=[(1.75, 1.35, 2.95, 2.15)], marks=[*upper, *band], side="#eee3cc", over=[(p.lay(a + i * 0.35, -1.4, a + i * 0.35 + 0.015, d, h), "#d8c4a2") for i in range(9)])
    p.add(([(a + 0.004, 0, -1), (a + 0.004, 0, d), (a + 0.004, 1.3, d), (a + 0.004, 1.3, -1)], tile), marks=p.on_side(p.wall_tiles(-1, d, 0, 1.3, 0, 0.2, tile), a + 0.004), casts=False)
    p.add(([(b - 0.004, 0, -1), (b - 0.004, 0, d), (b - 0.004, 1.75, d), (b - 0.004, 1.75, -1)], tile), marks=p.on_side(p.wall_tiles(-1, d, 0, 1.75, 0, 0.2, tile), b - 0.004), casts=False)
    p.sash(a + 0.04, 2.35, 1.2, 0.8, 2, 1, wood, y=1.35, turn=-90)
    # the bath of cypress in the corner of the left, with the shower over it
    p.tub(-0.86, d - 0.85, 1.42, 0.82, 0.6, "#dcb483", "#9fd6d8", face="#d3a26c")
    p.steam(-0.95, d - 0.45, 0.55, 0.045, 4, y=0.6)
    p.shower(-0.75, d - 0.01, 2.0)
    p.box(-0.13, 0, d - 0.9, 0.03, 1.95, 0.9, "#c3dfe0", casts=False, side="#cfe6e6")            # a pane of glass
    p.drum(-1.36, 0.6, d - 0.12, 0.05, 0.1, BUTTER, top=CREAM, n=10)
    p.drum(-0.36, 0.0, d - 1.2, 0.13, 0.2, "#d3a26c", top="#e6c08c", r2=0.15, n=14, bands=((0.3, 0.38, INK), (0.75, 0.83, INK)))       # a wooden bucket, a stool
    p.table(-0.85, d - 1.38, 0.36, 0.22, 0.26, "#d3a26c", leg=0.04, thick=0.03)
    # the toilet, with its paper
    p.toilet(0.36, d - 0.7)
    p.box(0.68, 0.72, d - 0.13, 0.17, 0.02, 0.13, wood)
    p.drum(0.765, 0.6, d - 0.08, 0.055, 0.1, "#ffffff", n=12)
    p.frame(0.36, d - 0.005, 0.32, 0.3, "wave", y=1.3)
    # the basin under its mirror, on the wall of the right
    p.basin(b - 0.46, 2.35, 0.78, 0.84, 0.44, WHITE_, wood, turn=90)
    p.mirror(b - 0.01, 2.35, 0.66, 0.82, wood, y=1.12, turn=90)
    p.drum(b - 0.12, 0.84, 2.08, 0.035, 0.09, CORAL, top=INK, n=10)
    p.drum(b - 0.12, 0.84, 2.62, 0.03, 0.14, TEAL, top=CREAM, n=10)
    p.add((p.lay(-0.15, 1.65, 0.85, 2.25, 0.012), "#e9b9a0"), marks=[(p.lay(-0.1 + i * 0.16, 1.7, -0.02 + i * 0.16, 2.2, 0.012), "#f5dcc6") for i in range(6)], casts=False)
    p.box(1.0, 1.35, d - 0.06, 0.48, 0.025, 0.03, wood)
    p.add((p.front(1.05, 0.72, 1.4, 1.36, d - 0.07), "#e98f7a"), marks=[(p.front(1.05, 0.8, 1.4, 0.84, d - 0.07), CREAM), (p.front(1.05, 0.88, 1.4, 0.9, d - 0.07), CREAM)])
    p.plant(1.27, d - 0.42, 0.62, 0.24)
    p.ceiling_lamp(0.05, 2.1, 0.2, 0.2, 0.2, y=h, reach=5.0)
    return p


def entrance(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=840, eye=1.5, turn=4, lens=0.92, focus=(0, 1.1, 3.4), seed=6, window="right")
    p.spots = {"step": (0.55, 2.9), "door": (-0.45, 3.55)}
    a, b, d, h = -1.7, 1.8, 4.4, 2.75
    p.room(a, b, d, h, "tiles", PLASTER, "#d3ab7c", right=[(1.1, 0.95, 2.6, 2.1)], back=[(-1.25, 0.0, 0.55, 2.62)], over=[(p.lay(a + i * 0.35, -1.4, a + i * 0.35 + 0.025, d, h), "#b98f64") for i in range(11)])
    # outside, through the door: the path, a hedge, the street
    p.add((p.lay(-5, d, 5, d + 9, -0.03), "#cdbfae"), marks=[(p.wobble(p.lay(-1.1 + (i % 2) * 0.12, d + 0.3 + i * 0.75, 0.3 + (i % 2) * 0.12, d + 0.9 + i * 0.75, -0.03)), "#e3d8c8") for i in range(6)], casts=False)
    p.box(-3.6, 0, d + 3.6, 2.4, 1.3, 0.2, "#e9d5b2", top=CREAM, casts=False)
    p.box(0.6, 0, d + 3.6, 2.4, 1.3, 0.2, "#e9d5b2", top=CREAM, casts=False)
    p.crown(-1.75, 0.55, d + 2.5, 1.5, 1.3, seed=4, casts=False)
    p.crown(1.3, 0.55, d + 2.3, 1.3, 1.3, seed=8, casts=False)
    p.leaves(-1.6, 0.6, d + 2.4, 1.5, 1.3, 90, size=(0.12, 0.24), casts=False)
    p.leaves(1.15, 0.6, d + 2.2, 1.3, 1.3, 90, size=(0.12, 0.24), casts=False)
    p.crown(-1.2, 3.0, d + 9, 5.5, 4.2, seed=3, takes=False, casts=False)
    with p.at(b, 1.0, turn=90):
        p.crown(-0.8, 2.3, 3, 4.5, 3.0, seed=5, takes=False, casts=False)
    p.sash(b - 0.04, 1.85, 1.5, 1.15, 4, 1, DARK, y=0.95, turn=90)
    # the sliding door, half open
    p.box(-1.32, 0, d - 0.06, 0.09, 2.7, 0.1, DARK)
    p.box(0.53, 0, d - 0.06, 0.09, 2.7, 0.1, DARK)
    p.box(-1.32, 2.0, d - 0.06, 1.94, 0.09, 0.1, DARK)
    p.box(-1.32, 2.62, d - 0.06, 1.94, 0.1, 0.1, DARK)
    p.shoji(-0.35, d, 1.76, 0.52, 9, 1, DARK, y=2.09)
    p.shoji(0.1, d - 0.03, 0.9, 2.0, 5, 1, DARK, foot=0.55)
    p.noren(-0.75, d - 0.12, 0.95, 0.5, INDIGO, "", 2, y=1.5)
    # the step of wood where the house begins, and the shoes left under it
    p.box(-1.7, 0, -1.4, 0.95, 0.24, d + 1.4, WOOD, side=DARK, top="#d49b6a", marks=())
    p.add(*((p.lay(-1.7 + i * 0.19, -1.4, -1.7 + i * 0.19 + 0.18, d, 0.243), mix("#cf9666", "#f3cf9c" if i % 2 else "#a7705a", 0.18)) for i in range(5)), casts=False)
    p.box(-1.7, 0.24, d - 0.5, 0.42, 0.95, 0.5, WOOD, top=PALE, marks=[(p.front(-1.67, 0.3, -1.31, 1.12, d - 0.5), "#d6a274")])
    p.vase(-1.5, d - 0.26, 0.34, CORAL, "#f3c9cc", y=1.19)
    for x, z, t, c in ((-0.52, 2.45, 80, CORAL), (-0.5, 2.66, 84, CORAL), (-0.45, 3.15, 95, INK), (-0.43, 3.4, 92, INK), (-0.5, 1.75, 88, INDIGO), (-0.49, 1.95, 82, INDIGO)):
        with p.at(x, z, turn=t):
            p.box(-0.05, 0, 0, 0.1, 0.045, 0.27, CREAM)
            p.box(-0.05, 0.045, 0.02, 0.1, 0.05, 0.24, c, top=mix(c, "#ffffff", 0.2))
            p.box(-0.05, 0.095, 0.15, 0.1, 0.04, 0.1, c, top=INK)
    # the cupboard of the shoes, and the umbrellas
    p.cabinet(b - 0.42, 3.3, 1.5, 0.95, 0.4, WOOD, doors=3, turn=90)
    p.drum(b - 0.2, 0.95, 3.75, 0.09, 0.02, INDIGO, r2=0.13, n=14)
    p.plant(b - 0.22, 2.75, 0.5, 0.2, y=0.95)
    p.box(b - 0.3, 0.95, 3.2, 0.14, 0.2, 0.12, CREAM, marks=[(p.front(b - 0.28, 0.98, b - 0.18, 1.12, 3.2), "#9cc9d8")])
    p.drum(1.02, 0, 4.1, 0.13, 0.48, TEAL, top=INK, r2=0.15, n=14, bands=((0.86, 1, CREAM),))
    for x, t, c in ((0.97, -0.08, CORAL), (1.04, 0.05, INDIGO), (1.09, 0.12, BUTTER)):
        p.add(([(x - 0.012, 0.3, 4.08), (x + 0.012, 0.3, 4.08), (x + t + 0.045, 0.86, 4.08), (x + t - 0.045, 0.86, 4.08)], c))
        p.add((p.front(x + t - 0.01, 0.86, x + t + 0.01, 1.0, 4.08), DARK))
    p.frame(1.18, d - 0.01, 0.44, 0.56, "hill", y=1.35)
    on = p.light.lamps > 0.3
    p.lantern(0.05, h - 0.12, 2.7, 0.2, 0.42, CREAM, INK, lamp=0)
    p.lamp(0.05, h - 0.62, 2.7, "#ffd9a0" if on else "#fff3e4", reach=4.6, power=0.95 if on else 0.5, always=True)
    p.lamp(0.05, h - 0.5, 2.7, "#ffd9a0", reach=2.6, power=0.6, aim=(0, 1, 0), shadows=False)
    return p
