"""A station with its train, and the train from inside: stopped with its doors open, and running with the country behind the windows. Own design: no line and no company of anybody."""

from __future__ import annotations

from vectorframes.colour import mix, shadow
from vectorframes.place_rooms import pieces
from vectorframes.place_streets import hoop
from vectorframes.places import Glow, Light, Place

WOOD, DARK, PALE, CREAM, WHITE = "#c58a5c", "#80594e", "#e0bd8c", "#fbf0d8", "#f1ece0"
CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, STEEL = "#e0705a", "#5fa899", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#b9c3cf"
GREENS = ("#6f9f78", "#8dba74", "#b9d27a")


def board(p: Place, w: float = 1.7, h: float = 0.62, arrow: int = 1) -> None:
    """The name of the station, around the origin of `p.at`: 桜野, with its reading and the direction."""
    f = lambda a, b, c, d, k: (p.front(a, b, c, d, 0), k)
    p.box(-w / 2, 0, 0, w, h, 0.09, Glow("#fdf6e6"), side=INK, marks=[f(-w / 2, 0.12, w / 2, 0.21, TEAL), f(-w / 2 * 0.12, 0.12, w / 2 * 0.12, 0.21, CORAL), *p.write("桜野", 0, 0.3, 0, 0.27, INK), *p.write("Sakurano", 0, 0.035, 0, 0.075, INK), *p.write("→" if arrow > 0 else "←", arrow * w * 0.4, 0.33, 0, 0.12, TEAL)])


def side_of_train(p: Place, n: float, open_at: float, body: str = "#efe6d2", band: str = CORAL) -> None:
    """The flank of a train n metres long, drawn from x 0 to n around the origin of `p.at`: windows, doors, and one pair of doors open at `open_at` with the inside behind."""
    h, door = 2.75, 1.3
    doors = [open_at + 4.4 * k for k in range(-8, 9) if 0.2 < open_at + 4.4 * k < n - 1.6]
    hole = (open_at, 0.0, open_at + door, 1.95)
    marks = [(p.front(0, 0.62, n, 0.8, 0), band), (p.front(0, 0.84, n, 0.88, 0), BUTTER), (p.front(0, 2.32, n, 2.4, 0), band), (p.front(0, -0.3, n, 0.0, 0), shadow(body, 0.4))]
    warm = lambda c, k="#ffe3a4": p.glow(c, k)
    for x in doors:
        if x != open_at:
            marks += [(p.front(x, 0, x + door, 1.95, 0), mix(body, STEEL, 0.4)), (p.front(x + door / 2 - 0.012, 0, x + door / 2 + 0.012, 1.95, 0), INK)]
            for a in (x + 0.12, x + door / 2 + 0.1):
                marks += [(p.front(a, 0.95, a + 0.42, 1.78, 0), INK), (p.front(a + 0.03, 0.98, a + 0.39, 1.75, 0), warm("#86a9bd")), ([(a + 0.08, 0.98, 0), (a + 0.18, 0.98, 0), (a + 0.32, 1.75, 0), (a + 0.22, 1.75, 0)], warm("#b9d6de", "#fff1c8"))]
        for k in range(2):                                                     # windows between this door and the next
            a = x + door + 0.35 + k * 1.24
            marks += [(p.front(a, 0.98, a + 1.12, 1.9, 0), INK), (p.front(a + 0.05, 1.03, a + 1.07, 1.85, 0), warm("#86a9bd")), ([(a + 0.18, 1.03, 0), (a + 0.42, 1.03, 0), (a + 0.78, 1.85, 0), (a + 0.54, 1.85, 0)], warm("#b9d6de", "#fff1c8")),
                      *[(p.front(a + 0.12 + i * 0.32, 1.03, a + 0.34 + i * 0.32, 1.2 + (i % 2) * 0.05, 0), warm("#5d7b94", "#e3a25e")) for i in range(3)]]
    p.add(*((p.front(*q, 0), body) for q in pieces(0, -0.3, n, h, [hole])), marks=marks, out=(0, 0, -1))
    p.add((p.front(0, -1.1, n, -0.3, 0.25), INK), casts=False)
    p.add(([(0, h, 0), (n, h, 0), (n, h + 0.32, 0.5), (0, h + 0.32, 0.5)], "#c3c7c9"))
    p.add((p.lay(0, 0.5, n, 2.4, h + 0.32), "#d5d6d2"))
    p.add(([(0, -1, 0), (0, -1, 2.8), (0, h, 2.8), (0, h + 0.32, 2.3), (0, h + 0.32, 0.5), (0, h, 0)], shadow(body, 0.1)))
    p.add(([(n, -1, 0), (n, -1, 2.8), (n, h, 2.8), (n, h + 0.32, 2.3), (n, h + 0.32, 0.5), (n, h, 0)], shadow(body, 0.1)))
    for k in range(int(n / 5)):
        p.box(1.2 + k * 5, h + 0.32, 0.9, 2.4, 0.22, 1.1, "#b8bdc2", top="#d3d6d6")
    # what is seen inside through the open doors
    a, b = open_at - 1.5, open_at + door + 1.5
    glow = lambda c, k=0.35: p.glow(c, mix(c, "#ffd58a", k))
    p.add((p.lay(a, 0.02, b, 2.7), glow("#c9b8a2")), casts=False)
    p.add((p.front(a, 0, b, 2.3, 2.7), glow("#efe3c8")), marks=[(p.front(open_at - 0.9, 0.95, open_at + door + 0.9, 1.85, 2.7), p.glow("#a9d0e2", "#3c4b86")), (p.front(a, 0.0, b, 0.5, 2.7), glow(TEAL))], casts=False)
    p.box(open_at - 1.3, 0.0, 2.15, door + 2.6, 0.46, 0.5, glow(TEAL), top=glow("#7fc2b2"), casts=False)
    p.add((p.lay(a, 0.02, b, 2.7, 2.3), glow("#f6efdc")), casts=False)
    for x in (open_at + 0.12, open_at + door - 0.15):
        p.box(x, 0, 0.35, 0.03, 2.3, 0.03, STEEL, casts=False)
    for x in (hole[0] - 0.03, hole[2]):
        p.box(x, 0, -0.012, 0.03, 1.98, 0.02, INK, casts=False)
    p.box(open_at - 0.1, 2.02, -0.02, door + 0.2, 0.05, 0.03, INK, casts=False)


def train_station(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=1080, eye=1.55, turn=-3, lens=1.0, focus=(0.6, 1.8, 7), seed=14)
    p.spots = {"platform": (-0.25, 4.7), "door": (0.7, 6.3), "bench": (-1.55, 5.6)}
    r = p.r
    vary = lambda c, k=0.2: mix(c, r.choice(("#ffffff", "#e79a62", "#7c8fb8")), r.uniform(0.03, k))
    stone, edge = "#dccbb4", 1.42                                               # the train stands at `edge`
    slabs = [(p.wobble(p.lay(-6 + i * 0.9, z, -6 + i * 0.9 + 0.885, z + 0.885), 0.006), vary(stone, 0.14)) for i in range(9) for z in (0.4 + 0.9 * j for j in range(27))]
    yellow = [(p.lay(0.62, 0.4 + 0.42 * j, 1.0, 0.4 + 0.42 * j + 0.4), vary("#ecc05e", 0.12)) for j in range(60)] + [(p.lay(0.68 + i * 0.085, 0.45 + 0.105 * j, 0.71 + i * 0.085, 0.49 + 0.105 * j), "#d9a748") for i in range(4) for j in range(90)]
    p.add((p.lay(-14, 0.4, edge - 0.12, 26), shadow(stone, 0.2)), marks=[*slabs, *yellow, (p.lay(1.2, 0.4, edge - 0.12, 26), WHITE), *p.dabs(40, -3, 0.6, 2, 9, stone)], casts=False)
    p.add((p.lay(edge - 0.12, 0.4, 12, 40, -1.1), "#b3a596"), casts=False)
    p.add((p.lay(-40, 26, 40, 70, -0.6), "#a9bf7c"), casts=False, takes=False)

    # far: hills, trees, the houses of the town
    p.add(([(-22, -1, 60), (-15, 5.5, 60), (-8, 3.4, 60), (-1, 8.6, 60), (7, 4.2, 60), (15, 6.6, 60), (26, -1, 60)], "#8fb39a"), casts=False, takes=False, far=0.45)
    for x, z, w, h, c in ((-1.6, 33, 4.4, 4.2, "#ecd2b4"), (2.4, 36, 4.0, 5.4, "#e2bfa6"), (-5.6, 36, 3.6, 5.0, "#d9d3c4")):
        p.building(x, z, w, h, 3, c, 2, 3, far=0.22, casts=False)
    p.crown(-3.6, 2.2, 31, 4, 4, GREENS, 3, takes=False, casts=False, far=0.12)
    p.crown(0.6, 1.8, 30, 3, 3.2, GREENS, 9, takes=False, casts=False, far=0.12)
    p.crown(5.5, 3.2, 32, 6, 6, GREENS, 6, takes=False, casts=False, far=0.12)

    with p.at(edge, 25.0, turn=90):
        side_of_train(p, 23.6, 25.0 - 6.9)
    # the wires over it, on their gates
    for z in (9.5, 17.0, 24.5):
        p.box(3.9, -1, z, 0.16, 6.2, 0.16, "#9aa4ad")
        p.box(0.4, 4.9, z, 3.6, 0.1, 0.1, "#9aa4ad")
        p.box(1.9, 4.45, z, 0.05, 0.45, 0.05, INK)
    for x, y in ((1.9, 4.42), (1.95, 4.9), (3.1, 5.3)):
        p.add(([(x, y, 0.8), (x, y, 26), (x, y + 0.025, 26), (x, y + 0.025, 0.8)], "#6d7796"), casts=False, takes=False)

    # the canopy: posts, beams and a roof of sheet iron, over the part of the left
    ra, rb, rh, rz = -5.2, -0.1, 3.45, 5.4
    p.add(([(ra, rh, rz), (rb, rh + 0.34, rz), (rb, rh + 0.34, 25), (ra, rh, 25)], "#e9dcc2"), marks=[([(x, rh + (x - ra) / (rb - ra) * 0.34, rz), (x + 0.04, rh + (x + 0.04 - ra) / (rb - ra) * 0.34, rz), (x + 0.04, rh + (x + 0.04 - ra) / (rb - ra) * 0.34, 25), (x, rh + (x - ra) / (rb - ra) * 0.34, 25)], "#cdb994") for x in (ra + 0.4 * i for i in range(13))])
    p.add(([(ra, rh + 0.12, rz - 0.15), (rb + 0.1, rh + 0.46, rz - 0.15), (rb + 0.1, rh + 0.46, 25), (ra, rh + 0.12, 25)], TEAL))
    p.add(([(ra, rh, rz - 0.15), (rb + 0.1, rh + 0.34, rz - 0.15), (rb + 0.1, rh + 0.5, rz - 0.15), (ra, rh + 0.16, rz - 0.15)], shadow(TEAL, 0.15)))
    p.add(([(rb + 0.1, rh + 0.34, rz - 0.15), (rb + 0.1, rh + 0.34, 25), (rb + 0.1, rh + 0.5, 25), (rb + 0.1, rh + 0.5, rz - 0.15)], TEAL))
    for z in (6.4, 10.4, 14.4, 18.4, 22.4):
        x = -2.15
        p.box(x, 0, z, 0.2, rh + 0.15, 0.2, TEAL, side=shadow(TEAL, 0.12), marks=[(p.front(x, 0, x + 0.2, 0.55, z), CREAM), (p.front(x, 0.55, x + 0.2, 0.6, z), INK)])
        p.add(([(ra + 0.4, rh - 0.12, z + 0.05), (rb, rh + 0.22, z + 0.05), (rb, rh + 0.34, z + 0.05), (ra + 0.4, rh, z + 0.05)], shadow(TEAL, 0.2)))
        for s in (-1, 1):
            p.add(([(x + 0.1 + s * 0.08, rh - 0.75, z + 0.1), (x + 0.1 + s * 0.16, rh - 0.75, z + 0.1), (x + 0.1 + s * 0.95, rh + 0.05, z + 0.1), (x + 0.1 + s * 0.8, rh + 0.05, z + 0.1)], TEAL))
    # what hangs from it: the name of the station, a clock
    for x in (-1.75, -0.45):
        p.box(x, 3.22, 7.0, 0.03, 0.4, 0.03, INK)
    with p.at(-1.1, 7.0, y=2.6):
        board(p, 1.62)
    p.box(-0.62, 2.75, 10.9, 0.06, 0.95, 0.06, INK)
    p.box(-0.86, 2.35, 10.86, 0.54, 0.54, 0.14, INK)
    p.clock(-0.59, 10.84, 0.24, y=2.62)
    # on the platform: a bench, a machine of drinks, plants, a kiosk behind
    p.bench(-1.5, 7.4, 1.5, "#dba06c")
    with p.at(-2.9, 6.9, turn=-28):
        p.vending(0, 0, TEAL)
        p.vending(-1.02, 0, CORAL, lamp=False)
        p.bin(0.75, 0.1, INDIGO)
    for z in (9.4, 9.9):
        p.pot(-2.75, z, 0.4, 0.4, "#cf7f5c")
    p.box(-4.8, 0, 12.0, 2.4, 2.7, 3.0, "#f0dcb6", side="#f0dcb6", marks=[(p.front(-4.8, 0, -2.4, 0.8, 12.0), WOOD), (p.front(-4.5, 1.0, -2.7, 2.1, 12.0), p.glow("#6f8ba8", "#ffd68c")), (p.front(-4.5, 1.5, -2.7, 1.54, 12.0), CREAM)])
    p.sign(-3.6, 11.85, 1.9, 0.5, "お茶", INDIGO, y=2.2)
    for z in (8.4, 13.0):
        p.tube(-1.0, z, 1.1, light=False, y=rh + 0.16)
    p.lamp(-0.9, rh - 0.05, 7.6, "#ffe2ac", reach=5.4, power=1.0)
    p.lamp(-1.2, rh - 0.05, 5.6, "#ffdca0", reach=5.0, power=0.9)
    p.lamp(edge - 0.05, 1.75, 6.25, "#ffd89a", reach=3.6, power=0.95, aim=(-1, -0.75, -0.2), shadows=False)     # the open doors, on the platform
    p.lamp(-2.6, 1.3, 6.6, "#c5ecff", reach=2.6, power=0.7, aim=(0.4, -0.5, -1))
    # out of the picture: a tree that throws dapples on the platform
    x, y, z = {"noon": (-1.4, 3.4, 0.4), "afternoon": (3.6, 3.6, 1.6), "dawn": (-4.2, 2.2, -0.6)}.get(p.light.name, (-3.6, 3.2, -0.6))
    p.bough(x, y, z, 3.4, 2.0)
    p.clouds = [([(150, 250, 90), (270, 190, 120), (400, 260, 100), (520, 290, 70)], 320), ([(840, 470, 90), (960, 400, 130), (1090, 470, 110)], 560), ([(-250, 520, 90), (-150, 480, 120), (-40, 540, 80)], 580), ([(1290, 400, 130), (1420, 460, 150)], 560)]
    return p


def carriage(light: str | Light, moving: bool) -> Place:
    p = Place(light, horizon=790, eye=1.5, turn=14, lens=0.92, focus=(0.9, 1.3, 3.3), seed=22, window="back")
    p.spots = {"door": (-0.02, 2.35), "aisle": (1.15, 2.2)}
    a, b, d, h = -2.6, 8.2, 3.35, 2.42
    wall, seat = "#f0e4cc", TEAL
    night = p.light.name == "night"
    doors = [0.0, 4.6]                                                          # the middle of each pair of doors
    wins = [(1.0, 0.98, 1.85, 1.84), (1.95, 0.98, 3.6, 1.84), (5.6, 0.98, 6.5, 1.84), (6.6, 0.98, 7.6, 1.84), (-2.5, 0.98, -1.0, 1.84)]
    holes = [(x - 0.62, 0.0, x + 0.62, 1.98) for x in doors]
    scene(p, d, moving)

    lines = [(p.lay(a, z, b, z + 0.02, h), "#d9ccb2") for z in (0.7, 1.4, 2.1, 2.8)]
    floor = [*((p.lay(a + i * 0.6, -1.4, a + i * 0.6 + 0.585, d), mix("#dccdb4", p.r.choice(("#ffffff", "#9aa0ae")), p.r.uniform(0.02, 0.14))) for i in range(19)), (p.lay(a, 0.95, b, 1.05), "#ecc05e")]
    floor += [(p.lay(x - 0.62, d - 0.42, x + 0.62, d - 0.04), "#ecc05e") for x in doors]
    p.room(a, b, d, h, floor, wall, "#f3ecda", back=[*wins, *holes], over=lines, low=(0.42, shadow(wall, 0.2)))
    for x0, y0, x1, y1 in wins:
        p.sash((x0 + x1) / 2, d - 0.02, x1 - x0, y1 - y0, 1, 1, "#d8cfc0", thick=0.045, sill=False, y=y0)
        p.box(x0 - 0.02, y1 - 0.02, d - 0.05, x1 - x0 + 0.04, 0.1, 0.05, "#d8cfc0")
    # the doors: shut when it runs, drawn aside when it stands
    for x in doors:
        for s in (-1, 1):
            m = x + s * (0.31 if moving else 0.86)
            q = pieces(m - 0.33, 0.0, m + 0.33, 2.02, [(m - 0.2, 0.86, m + 0.2, 1.8)])
            z = d + (0.03 if moving else 0.05)
            p.add(*((p.front(*k, z), "#cfd5d6") for k in q), marks=[(p.front(m - 0.23, 0.83, m + 0.23, 1.83, z), INK), *([(p.front(m - s * 0.31 - 0.012, 0, m - s * 0.31 + 0.012, 2, z), INK)] if moving else [])])
        for e in (x - 0.7, x + 0.62):
            p.box(e, 0, d - 0.05, 0.08, 2.05, 0.06, "#d8cfc0")
        p.box(x - 0.66, -0.06, d - 0.03, 1.32, 0.09, 0.2, STEEL)
        p.box(x - 0.78, 1.98, d - 0.14, 1.56, 0.3, 0.14, "#e2d8c4", marks=[(p.front(x - 0.42, 2.03, x + 0.42, 2.23, d - 0.14), INK), *p.write("つぎは 桜野" if moving else "桜野", x, 2.07, d - 0.14, 0.13, Glow("#ffd58a"), wide=0.76)])
    # benches along the wall, with rails, racks and posters over them
    for x0, x1 in ((0.84, 3.76), (5.44, 7.9), (-2.6, -0.84)):
        p.box(x0, 0.1, d - 0.42, x1 - x0, 0.3, 0.42, shadow(seat, 0.15), marks=[(p.front(x0 + 0.1 + i * 0.2, 0.16, x0 + 0.18 + i * 0.2, 0.2, d - 0.42), INK) for i in range(int((x1 - x0) / 0.2) - 1)])
        p.box(x0, 0.4, d - 0.5, x1 - x0, 0.09, 0.44, seat, top=mix(seat, "#ffffff", 0.16))
        n = round((x1 - x0) / 0.48)
        p.box(x0, 0.49, d - 0.12, x1 - x0, 0.4, 0.1, seat, top=mix(seat, "#ffffff", 0.2), marks=[(p.front(x0 + (x1 - x0) * i / n - 0.008, 0.49, x0 + (x1 - x0) * i / n + 0.008, 0.89, d - 0.12), shadow(seat, 0.25)) for i in range(1, n)])
        for x in (x0, x1 - 0.04):
            if -1 < x < 7:
                p.box(x, 0.1, d - 0.5, 0.04, 0.75, 0.48, "#dccfb8", top="#efe4cc")
                p.box(x + 0.005, 0.85, d - 0.48, 0.03, h - 0.85, 0.03, STEEL)
        p.box(x0, 1.98, d - 0.36, x1 - x0, 0.025, 0.36, STEEL)
        for k in range(int((x1 - x0) / 0.72)):
            f = x0 + 0.12 + k * 0.72
            c = p.r.choice((CORAL, BUTTER, INDIGO, LEAF, "#d98a9a"))
            p.add((p.front(f, 2.06, f + 0.6, 2.36, d - 0.02), CREAM), marks=[(p.front(f + 0.02, 2.08, f + 0.58, 2.34, d - 0.02), c), (p.front(f + 0.06, 2.12, f + 0.24, 2.3, d - 0.02), mix(c, "#ffffff", 0.55)), *p.write(p.r.choice(("旅行", "温泉", "祭", "桜", "映画", "新茶")), f + 0.41, 2.16, d - 0.02, 0.13, CREAM, wide=0.28)], casts=False)
    # straps that hang from their bar
    for z in (d - 0.62,):
        p.box(a, 2.02, z, b - a, 0.03, 0.03, STEEL)
        for i in range(20):
            x = a + 0.3 + i * 0.4
            if any(abs(x - m) < 0.62 for m in doors):
                continue
            t = 0.02 * (i % 3 - 1)
            p.add(([(x - 0.012, 2.04, z), (x + 0.012, 2.04, z), (x + t + 0.012, 1.8, z), (x + t - 0.012, 1.8, z)], CREAM))
            p.add(*hoop(x + t, 1.74, z, 0.066, 0.022, INDIGO))
    # posters that hang from the ceiling, and the light
    for x, t, c in ((-1.25, "旅行", CORAL), (1.42, "花火", INDIGO), (3.6, "温泉", LEAF)):
        with p.at(x, 2.02, turn=-38):
            p.add((p.front(-0.3, h - 0.42, 0.3, h - 0.02, 0), CREAM), marks=[(p.front(-0.28, h - 0.4, 0.28, h - 0.04, 0), c), *p.write(t, 0, h - 0.29, 0, 0.17, CREAM)], casts=False)
    for x in (-0.6, 1.6, 3.8, 6.0):
        p.box(x - 1.0, h - 0.03, 1.95, 2.0, 0.03, 0.14, Glow("#fffaf0"), casts=False)
    lit = night or p.light.lamps > 0.3
    p.lamp(0.4, h - 0.08, 2.0, "#ffedc8" if lit else "#fff6ea", reach=4.6, power=0.95 if lit else 0.4, always=True)
    p.lamp(3.6, h - 0.08, 2.0, "#ffedc8" if lit else "#fff6ea", reach=4.6, power=0.95 if lit else 0.4, always=True)
    p.lamp(1.2, 0.9, 2.0, "#ffedc8" if lit else "#fff6ea", reach=3.6, power=0.85 if lit else 0.3, aim=(0, 1, 0), shadows=False, always=True)
    if not moving:
        p.lamp(0.0, 1.9, d + 0.5, "#ffe2ac", reach=3.0, power=0.7, aim=(0, -1, -0.5), shadows=False)
    # what somebody left on the seat
    p.box(2.75, 0.49, d - 0.42, 0.34, 0.26, 0.2, CORAL, side=shadow(CORAL, 0.12), top=mix(CORAL, "#ffffff", 0.2), marks=[(p.front(2.8, 0.55, 3.04, 0.66, d - 0.42), CREAM)])
    # the end of the carriage
    with p.at(b, d - 1.45, turn=90):
        p.add((p.front(-0.4, 0, 0.4, 1.95, -0.02), "#cfd5d6"), marks=[(p.front(-0.24, 0.9, 0.24, 1.75, -0.02), INK), (p.front(-0.21, 0.93, 0.21, 1.72, -0.02), p.glow("#a9c9d6", "#ffe6b0"))], casts=False)
    return p


def scene(p: Place, d: float, moving: bool) -> None:
    """What is seen through the windows: the station, or the country that goes by."""
    kw = {"takes": False}
    if not moving:
        stone = "#dccbb4"
        p.add((p.lay(-9, d + 0.1, 16, d + 4.6, -0.02), stone), marks=[(p.lay(-9, d + 0.55, 16, d + 0.9, -0.02), "#ecc05e"), *((p.lay(-9 + i * 0.9, d + 0.1, -9 + i * 0.9 + 0.02, d + 4.6, -0.02), shadow(stone, 0.2)) for i in range(28))], casts=False)
        p.add((p.front(-9, 0, 16, 1.1, d + 4.6), "#f0dcb6"), marks=[(p.front(-9, 0, 16, 0.5, d + 4.6), WOOD)], casts=False)
        p.crown(-1.5, 2.2, d + 7, 4.5, 3.4, GREENS, 4, casts=False, **kw)
        p.crown(4.2, 2.4, d + 8, 5.0, 3.6, GREENS, 7, casts=False, **kw)
        p.crown(9.5, 2.2, d + 8, 5.0, 3.6, GREENS, 12, casts=False, **kw)
        for x in (-3.4, 1.0, 5.4, 9.8):
            p.box(x, 0, d + 3.0, 0.18, 3.4, 0.18, TEAL, casts=False)
        p.box(-9, 2.75, d + 1.9, 25, 0.16, 3.0, "#c9b48e", casts=False)
        with p.at(2.75, d + 2.6, y=1.36):
            board(p, 1.5, 0.6)
        for x in (2.2, 3.3):
            p.box(x, 0, d + 2.64, 0.05, 1.4, 0.05, INK, casts=False)
        p.bench(-0.55, d + 3.5, 1.4)
        p.vending(5.1, d + 3.4, CORAL, lamp=False)
        p.vending(6.6, d + 3.4, TEAL, lamp=False)
        return
    far = lambda pts, c, k: p.add((pts, c), casts=False, takes=False, far=k)
    p.add((p.lay(-60, 7, 120, 78, -1.6), "#a3bd78"), casts=False, takes=False)
    far([(-40, -1.6, 78), (-22, 9, 78), (-6, 5, 78), (8, 14, 78), (17, 17.5, 78), (27, 13, 78), (42, 6, 78), (62, 11, 78), (90, 4, 78), (110, -1.6, 78)], "#86a8b8", 0.4)
    far([(11.6, 15.3, 77.8), (17, 17.5, 77.8), (22.5, 14.9, 77.8), (19.4, 15.0, 77.8), (17.4, 14.2, 77.8), (15.0, 15.1, 77.8)], "#f3f1ec", 0.2)

    def every(loop: float, lo: float, hi: float) -> list[float]:
        return [k * loop for k in range(int(lo // loop) - 1, int(hi // loop) + 2)]

    with p.moving(-2.2, 48):                                                    # hills with woods
        for x in every(48, -30, 80):
            for k, (u, w, h) in enumerate(((0, 13, 5.5), (12, 15, 6.5), (25, 12, 5), (36, 14, 6))):
                p.crown(x + u, 0.4, 50 + k % 2, w, h, ("#7fae8c", "#93bd84", "#b5cf86"), 20 + k, takes=False, far=0.22)
    with p.moving(-4.6, 36):                                                    # a village between rice fields
        for x in every(36, -18, 50):
            for k, (u, w, h, c, t) in enumerate(((1, 3.6, 2.2, "#f0d9b2", "#c97a5e"), (6.4, 3.0, 2.6, "#e7e0cf", "#7f8fb0"), (15.5, 4.2, 2.3, "#ecc9ac", "#8a6a66"), (22, 3.0, 2.5, "#f3e6c8", "#c97a5e"), (28.5, 3.4, 2.2, "#dfe3dc", "#7f8fb0"))):
                a, z = x + u, 24 + k % 2 * 2.5
                p.box(a, -1.6, z, w, h, 2.5, c, side=shadow(c, 0.12), marks=[(p.front(a + 0.5 + i * 1.1, -0.6, a + 1.1 + i * 1.1, 0.2, z), p.glow("#7d95ab", "#ffd284", 1 if (i + k) % 3 else 0)) for i in range(int(w / 1.2))], takes=False)
                p.add(([(a - 0.4, h - 1.7, z - 0.3), (a + w + 0.4, h - 1.7, z - 0.3), (a + w - 0.4, h - 0.5, z + 1.2), (a + 0.4, h - 0.5, z + 1.2)], t), takes=False)
            for k, u in enumerate((4.9, 10.5, 13.2, 20.6, 26.4, 33.5)):
                p.crown(x + u, -0.2, 22.5 + k % 3, 2.6, 2.8, GREENS, 40 + k, takes=False)
    with p.moving(-6.0, 24):                                                    # fields, with their rows
        for x in every(24, -12, 34):
            for k, c in enumerate(("#c3cf7f", "#a9c46c", "#d9cd86", "#b4cd84")):
                p.add((p.lay(x + k * 6 + 0.15, 11.5, x + k * 6 + 5.85, 20.5, -1.55), c), marks=[(p.lay(x + k * 6 + 0.15, z, x + k * 6 + 5.85, z + 0.25, -1.55), shadow(c, 0.12)) for z in (12.4, 13.6, 14.9, 16.4, 18.2)], takes=False)
    with p.moving(-7.5, 16):                                                    # what is beside the rails
        for x in every(16, -8, 22):
            p.box(x + 3, -1.6, 7.6, 0.17, 8.0, 0.17, "#a99a96", takes=False)
            p.box(x + 2.2, 3.3, 7.55, 1.8, 0.1, 0.1, "#8c7f86", takes=False)
            for k, u in enumerate((0.4, 5.2, 8.0, 12.6)):
                p.crown(x + u, -1.0, 8.4, 2.6, 1.5, ("#5f9069", "#86b266", "#b4cf72"), 60 + k, lumps=7, takes=False)
    for y in (3.5, 3.9):
        p.add(([(-30, y, 7.6), (50, y, 7.6), (50, y + 0.03, 7.6), (-30, y + 0.03, 7.6)], "#6d7796"), casts=False, takes=False)


def train_inside(light: str | Light = "morning") -> Place:
    return carriage(light, False)


def moving_train(light: str | Light = "morning") -> Place:
    return carriage(light, True)
