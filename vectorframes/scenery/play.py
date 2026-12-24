"""The room of somebody who plays, the office of a studio that makes games, and a room of servers. Own design: every game, poster and name is invented."""

from __future__ import annotations

from vectorframes.colour import mix
from vectorframes.place_rooms import square_tiles
from vectorframes.places import Glow, Light, Place, star
from vectorframes.scenery.japanese_house import garden
from vectorframes.scenery.temple import GREENS

WOOD, DARK, PALE, CREAM = "#c58a5c", "#80594e", "#e0bd8c", "#fbf0d8"
CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, LILAC, PINK, WHITE, STEEL = "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#9a86b8", "#e08fa3", "#f3f1ec", "#b9c3cf"


def poster(p: Place, x: float, y: float, z: float, w: float, h: float, kind: str, word: str = "", turn: float = 0.0) -> None:
    """The poster of an invented game, on a wall."""
    with p.at(x, z, turn=turn, y=y):
        marks = [(q, str(c)) for q, c in p.game(-w / 2, 0, w / 2, h, 0, kind)]              # paper: it does not shine
        if word:
            marks += [(p.front(-w / 2, 0, w / 2, h * 0.2, 0), INK), *p.write(word, 0, h * 0.045, 0, h * 0.12, CREAM, wide=w * 0.86)]
        p.add((p.front(-w / 2, 0, w / 2, h, 0), CREAM), marks=marks)


def gamer_room(light: str | Light = "night") -> Place:
    p = Place(light, horizon=850, eye=1.48, turn=-2, lens=0.92, focus=(0, 1.1, 3.5), seed=141, window="left")
    p.spots = {"floor": (-0.72, 2.5), "desk": (-0.95, 3.3), "arcade": (0.42, 2.75)}
    a, b, d, h = -2.05, 2.05, 4.4, 2.7
    wall, wood = "#c3bbdc", "#a97b62"
    garden(p, a, 0.9, 3.4)
    p.room(a, b, d, h, "boards", wall, "#ddd6ea", left=[(1.05, 0.9, 2.6, 2.15)], side="#b7afd3", over=[(p.lay(a + 0.12, -1.4, a + 0.17, d, h), Glow("#e3b8f0")), (p.lay(b - 0.17, -1.4, b - 0.12, d, h), Glow("#e3b8f0")), (p.lay(a + 0.12, d - 0.17, b - 0.12, d - 0.12, h), Glow("#e3b8f0"))])
    p.box(a, 0, d - 0.03, b - a, 0.1, 0.03, "#8d84b0")
    p.sash(a + 0.04, 1.82, 1.55, 1.25, 2, 2, CREAM, y=0.9, turn=-90)
    p.curtain(a + 0.12, 1.02, 0.4, 1.5, INDIGO, 4, 0.85, y=0.76, turn=-90)
    p.curtain(a + 0.12, 2.64, 0.4, 1.5, INDIGO, 4, 0.85, y=0.76, turn=-90)
    # the desk: two screens, the tower that shines, a pad, a cup; the chair waits half turned
    p.desk(-0.45, d - 0.72, 2.0, 0.68, 0.74, wood)
    p.television(-0.66, d - 0.32, 0.92, 0.52, "hills", 0.09, y=0.74)
    p.television(0.22, d - 0.36, 0.56, 0.36, "blocks", 0.09, y=0.74, turn=14)
    p.box(-0.95, 0.74, d - 0.62, 0.52, 0.02, 0.15, INK, top="#6d6c88", marks=(), casts=False)
    p.add(*((p.lay(-0.93 + i * 0.05, d - 0.6 + j * 0.045, -0.89 + i * 0.05, d - 0.565 + j * 0.045, 0.762), Glow(("#f3a0b4", "#b49ad0", "#8fd3c4")[(i + j) % 3])) for i in range(10) for j in range(3)), casts=False)
    p.computer(-1.27, d - 0.55, y=0.74)
    p.cup(-0.3, d - 0.6, TEAL, y=0.74)
    p.box(0.18, 0.74, d - 0.62, 0.17, 0.035, 0.1, CREAM, top="#ffffff")
    p.gaming_chair(0.12, d - 1.05, CORAL, turn=212)
    # over the desk: the word of light, a shelf of toys, posters
    p.neon(-0.52, d - 0.02, "GAME", 0.3, PINK, y=2.02)
    p.box(-1.5, 1.66, d - 0.22, 1.95, 0.035, 0.22, wood, top=PALE)
    p.toys(-0.52, d - 0.12, -0.92, 0.9, 0.2, y=1.695)
    poster(p, 0.82, 1.5, d - 0.012, 0.46, 0.66, "race", "TURBO")
    # on the right: the shelf of games and consoles, and an arcade machine
    p.shelf(1.55, d - 0.34, 0.92, 1.9, 0.34, 5, wood, ("boxes", "books", "books", "", "boxes"))
    p.console(1.36, d - 0.3, CREAM, CORAL, y=1.29)
    p.console(1.74, d - 0.3, LILAC, BUTTER, y=1.29)
    p.toys(1.52, d - 0.2, -0.4, 0.4, 0.22, y=1.9)
    p.arcade(1.12, 3.3, INDIGO, CORAL, "space", "GALAXY", turn=26)
    # the floor: a carpet, a bean bag, a small console in use
    p.add((p.lay(-1.35, 1.95, 0.8, 3.15, 0.01), LILAC), marks=[(p.lay(-1.28, 2.02, 0.73, 3.08, 0.01), "#b3a3cf"), *(([(x + s[0], 0.01, 2.55 + s[1]) for s in star(0, 0, 0, 0.17)], BUTTER if i % 2 else PINK) for i, x in enumerate((-1.0, -0.28, 0.45)))], casts=False)
    p.beanbag(-1.42, 2.95, TEAL, 0.36)
    p.plant(-1.78, d - 0.5, 0.7, 0.24, CREAM)
    p.ceiling_lamp(0.0, 2.6, 0.28, 0.14, 0.3, y=h, reach=4.8, power=0.8)
    p.lamp(-0.5, 1.9, d - 0.35, "#f0a8c8", reach=3.0, power=0.75, aim=(0, -0.55, -0.8), shadows=False)
    p.lamp(1.2, 1.35, 2.75, "#9fc4f5", reach=2.4, power=0.7, aim=(-0.5, -0.5, -0.7), shadows=False)
    return p


def studio_office(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=850, eye=1.52, turn=3, lens=0.92, focus=(0, 1.2, 4), seed=143, window="left", awake=0.5)
    p.spots = {"floor": (0.35, 2.85), "board": (1.25, 4.3), "desk": (-0.95, 3.72, 0.1)}
    a, b, d, h = -2.7, 2.6, 6.0, 3.1
    brick, wood = "#d59a7c", "#cf9d70"
    with p.at(a, 1.0, turn=-90):                                                 # the city behind the glass
        for i in range(6):
            p.building(-3 + i * 2.6, 12 + (i * 5 % 3) * 2, 2.4, 6 + (i * 7 % 4) * 1.6, 2, ("#d9cbb9", "#b9c6d3", "#dcb9a0")[i % 3], 5, 3, awake=0.6, sides=False, casts=False, far=0.12, y=-3)
        p.crown(2.0, 0.6, 7.0, 6, 2.4, GREENS, 5, takes=False, casts=False)
    courses = [(p.front(a + i * 0.26 + (j % 2) * 0.13, j * 0.1, a + i * 0.26 + (j % 2) * 0.13 + 0.24, j * 0.1 + 0.085, d), mix(brick, p.r.choice(("#f3cf9c", "#a65f52", "#e9b594")), p.r.uniform(0.05, 0.35))) for j in range(31) for i in range(20)]
    p.room(a, b, d, h, "boards", brick, "#e6dccb", left=[(1.5, 0.7, 3.3, 2.6), (3.7, 0.7, 5.5, 2.6)], side="#efe2cc", marks=courses, over=[(p.lay(a, z, b, z + 0.12, h), "#cdbfa8") for z in (1.3, 2.9, 4.5)])
    for z in (2.4, 4.6):
        p.pane(a + 0.02, z, 1.8, 1.9, 3, 3, INK, 0.05, False, y=0.7, turn=-90)
    p.box(b - 0.55, h - 0.36, -1, 0.3, 0.26, 7, STEEL, side="#a9b5bf", casts=False)       # the pipe of the air
    # at the back: the name, the plan of the game, the shelf of prizes
    p.neon(-1.0, d - 0.03, "STUDIO", 0.36, "#f3c078", 1.9, y=2.3)
    poster(p, -1.75, 1.2, d - 0.02, 0.62, 0.86, "hills", "MIRAI")
    poster(p, -1.0, 1.2, d - 0.02, 0.62, 0.86, "space", "NOVA")
    poster(p, -0.25, 1.2, d - 0.02, 0.62, 0.86, "race", "TURBO")
    p.whiteboard(1.25, d - 0.06, 1.9, 1.15, "plan", y=1.05)
    p.cabinet(-1.0, d - 0.42, 2.3, 0.8, 0.4, wood, 4)
    p.toys(-1.0, d - 0.25, -1.0, 1.0, 0.24, y=0.8)
    # the desks, two and two, each one with what it does
    for x, z, one, two in ((-1.35, 3.0, "code", "game"), (-1.35, 4.35, "game", "work"), (1.45, 3.75, "code", "work")):
        p.table(x, z, 1.7, 0.68, 0.74, wood)
        for k, kind in ((-0.4, one), (0.38, two)):
            if kind == "game":
                p.television(x + k, z + 0.36, 0.62, 0.38, ("hills", "blocks")[int(z) % 2], 0.1, y=0.74)
            else:
                p.screen(x + k, z + 0.36, 0.6, 0.37, kind, 0.11, y=0.74)
            p.box(x + k - 0.17, 0.74, z + 0.1, 0.34, 0.018, 0.12, CREAM, top="#ffffff", casts=False)
        p.cup(x + 0.75, z + 0.15, (CORAL, TEAL, BUTTER)[int(z * 2) % 3], y=0.74)
    p.computer(-0.7, 3.12, y=0)
    p.gaming_chair(1.22, 3.3, TEAL, turn=200)
    p.beanbag(0.6, 4.7, CORAL, 0.4)
    p.plant(0.05, 5.35, 1.25, 0.38, CREAM)
    p.plant(-2.35, 5.4, 1.0, 0.34, TEAL)
    p.arcade(2.15, 4.95, LILAC, BUTTER, "blocks", "MIRAI", turn=24)
    for x, z in ((-1.35, 3.2), (1.0, 3.7), (0.45, 5.0)):
        p.ceiling_lamp(x, z, 0.26, 0.17, 0.5, color=INK, night="#ffe0a0", y=h, light=x < -1, reach=5.0, day=0.35)
    p.lamp(1.1, 2.4, 3.6, "#ffdda8", reach=4.6, power=0.8, aim=(0, -0.9, 0.2), shadows=False)
    p.lamp(-0.6, 2.6, 4.7, "#ffd9a0", reach=3.6, power=0.8, aim=(0, -0.4, 0.8), shadows=False)
    return p


def server_room(light: str | Light = "night") -> Place:
    p = Place(light, horizon=850, eye=1.52, turn=1, lens=0.92, focus=(0, 1.2, 5), seed=145, window="back", awake=0.45)
    p.spots = {"aisle": (0.12, 3.0), "rack": (-0.55, 4.2), "far": (0.3, 6.4)}
    a, b, d, h = -2.0, 2.0, 10.5, 2.9
    p.add((p.front(-14, -2, 14, 2.0, d + 16), "#a9bf9c"), casts=False, takes=False, far=0.2)
    for i in range(7):
        p.building(-9 + i * 3, d + 14 + i % 2 * 2, 2.6, 4.6 + (i * 5 % 4), 2, ("#c9d3d6", "#dccbbb", "#b9c6d3")[i % 3], 5, 3, awake=0.6, sides=False, casts=False, far=0.15, y=-1)
    floor = [*square_tiles(p, a, b, 0.4, d, 0.6, ("#c9d0dc", "#bfc7d5")), *((p.lay(s * 0.82 - 0.025, 0.4, s * 0.82 + 0.025, d), Glow("#9fe3dc")) for s in (-1, 1))]
    p.room(a, b, d, h, floor, "#b9c3d6", "#8f9ab5", back=[(-1.0, 1.35, 1.0, 2.35)], side="#a9b4ca", over=[(p.lay(a, z, b, z + 0.03, h), "#7f8aa6") for z in range(1, 10)])
    p.sash(0, d - 0.05, 2.0, 1.0, 3, 1, "#6d7796", 0.06, 0.08, False, y=1.35)
    # two walls of machines, with the trays of cables over them
    for side in (-1, 1):
        for k in range(9):
            p.rack(side * 1.0, 2.1 + k * 0.86, 2.1, 0.84, 0.9, ("#4b5270", "#525a7c")[k % 2], turn=90 * side)
        p.box(side * 1.35 - 0.22, 2.42, 0.6, 0.44, 0.07, 9.4, "#6d7796", side="#5f6a8c", casts=False)
        for j, c in enumerate((CORAL, TEAL, BUTTER, INDIGO)):
            p.box(side * 1.35 - 0.17 + j * 0.09, 2.49, 0.6, 0.06, 0.05, 9.4, c, casts=False)
    # a trolley with a laptop
    p.trolley(0.48, 5.0, 0.5, 0.84, 0.4, False)
    p.screen(0.48, 5.12, 0.4, 0.26, "code", 0.02, y=0.87)
    p.cone(-0.6, 5.9)
    for z in (2.4, 5.0, 7.6):
        p.tube(0, z, 1.1, y=h, light=False)
    p.lamp(0, h - 0.14, 2.7, "#eaf6ff", reach=4.8, power=0.75, always=True)
    p.lamp(0, h - 0.14, 5.4, "#eaf6ff", reach=4.8, power=0.6, always=True, shadows=False)
    p.lamp(0, h - 0.14, 8.2, "#eaf6ff", reach=4.8, power=0.6, always=True, shadows=False)
    p.lamp(-0.75, 0.35, 3.4, "#8fe3dc", reach=2.2, power=0.6, aim=(0.4, 0.5, 0.2), shadows=False)
    p.lamp(0.75, 0.35, 4.6, "#8fe3dc", reach=2.2, power=0.6, aim=(-0.4, 0.5, 0.2), shadows=False)
    return p
