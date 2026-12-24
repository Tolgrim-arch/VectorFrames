"""A laboratory, outside and inside. Own design: みらい研究所 is "institute of the future"."""

from __future__ import annotations

import math

from vectorframes.colour import mix, shadow
from vectorframes.places import Light, Place, ring
from vectorframes.scenery.shops import CLOUDS, branch, pavement
from vectorframes.scenery.temple import GREENS

WOOD, CREAM, CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, LILAC, WHITE, STEEL = "#c58a5c", "#fbf0d8", "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#9a86b8", "#f3f1ec", "#b9c3cf"


def atom(x: float, y: float, z: float, r: float, line: str, dots: str) -> list:
    """Marks: the sign of the house, three orbits around a nucleus."""
    out = []
    for k in range(3):
        a = math.pi * k / 3 + math.pi / 2
        at = lambda t, q, a=a: (x + r * q * (math.cos(t) * math.cos(a) - 0.36 * math.sin(t) * math.sin(a)), y + r * q * (math.cos(t) * math.sin(a) + 0.36 * math.sin(t) * math.cos(a)), z)
        n = 32
        out += [([at(math.tau * i / n, 1), at(math.tau * (i + 1) / n, 1), at(math.tau * (i + 1) / n, 0.88), at(math.tau * i / n, 0.88)], line) for i in range(n)]
        cx, cy, _ = at(0.7 + k * 2.1, 0.94)
        out.append((ring(cx, cy, z, r * 0.12, 14), dots))
    return [*out, (ring(x, y, z, r * 0.19, 18), dots)]


def laboratory(light: str | Light = "morning") -> Place:
    Z = 9.4
    p = Place(light, horizon=1150, eye=1.55, turn=6, lens=1.16, focus=(0.8, 2.6, Z), seed=111)
    p.spots = {"path": (0.2, 5.3), "door": (0.95, 7.6), "garden": (-1.8, 6.2)}
    pavement(p, 4.2, 5.4, "#dfd6cb")
    p.add((p.lay(-20, 5.4, 20, 26, 0.004), "#a5bd78"), marks=[*p.dabs(90, -6, 7, 5.5, 9.2, "#a5bd78", 0.004, 0.25), *((p.wobble(p.lay(-0.35 + i * 0.02, 5.45 + i * 0.66, 1.75 + i * 0.02, 6.05 + i * 0.66, 0.004), 0.01), mix("#e6dccb", ("#ffffff", "#e79a62", "#7c8fb8")[i % 3], 0.1)) for i in range(6))], casts=False)
    p.crown(-5.5, 4.4, 20, 9, 7, GREENS, 4, takes=False, casts=False, far=0.1)
    p.crown(7.5, 5.0, 21, 9, 8, GREENS, 9, takes=False, casts=False, far=0.1)
    # the body: glass below, a floor of long windows above, a dome on the roof
    cx, w, h = 0.9, 7.4, 5.7
    a, b = -w / 2, w / 2
    left, door, right = (a + 0.35, 0.35, -0.95, 2.6), (-0.75, 0.05, 0.75, 2.6), (0.95, 0.35, b - 0.35, 2.6)
    wall = "#ecebe4"
    glass = lambda x0, x1, on: [(p.front(x0, 3.85, x1, 5.0, 0), "#8fa1ad"), (p.front(x0 + 0.06, 3.91, x1 - 0.06, 4.94, 0), p.glow("#7f9fb8", "#ffe0a0", on))]
    with p.at(cx, Z):
        up = [f for i in range(5) for f in glass(a + 0.35 + i * 1.36, a + 1.61 + i * 1.36, (1, 0, 1, 1, 0)[i])]
        up += [([(x + 0.2, 3.91, 0), (x + 0.42, 3.91, 0), (x + 0.78, 4.94, 0), (x + 0.56, 4.94, 0)], p.glow("#a9c3d3", "#ffecc0", (1, 0, 1, 1, 0)[i])) for i, x in enumerate(a + 0.35 + i * 1.36 for i in range(5))]
        p.facade(0, 0, w, h, wall, (left, door, right), 3.6, 2.8, "#eef0ea", "#dfe3e0", d=6, marks=[(p.front(a, 0, b, 0.35, 0), "#a9b5b9"), *up])
        with p.awake():
            p.shelf(-2.4, 2.9, 2.2, 2.0, 0.4, 4, "#cfd8d8", ("jars", "bottles", "boxes", "jars"))
            p.cabinet(-2.3, 1.3, 2.2, 0.95, 0.6, "#8fb0b0", 4, top=WHITE)
            for i, (c, kind) in enumerate(((TEAL, "cone"), (CORAL, "ball"), (BUTTER, "cone"))):
                p.flask(-3.0 + i * 0.4, 1.5, 0.36, c, kind, y=0.95)
            p.microscope(-1.6, 1.45, y=0.95)
            p.whiteboard(2.3, 3.4, 2.0, 1.2, y=1.0)
            p.cabinet(2.4, 1.5, 2.0, 0.95, 0.6, "#8fb0b0", 4, top=WHITE)
            p.screen(2.0, 1.7, 0.6, 0.38, "code", y=0.95)
            p.tube_rack(2.9, 1.7, 7, y=0.95)
        p.tank(0.25, 2.6, 0.4, 2.1, lamp=False)
        for q in (left, right):
            p.pane((q[0] + q[2]) / 2, 0, q[2] - q[0], q[3] - q[1], 3, 1, "#8fa1ad", 0.06, y=q[1])
        p.pane(0, 0, 1.5, 2.55, 2, 1, "#6d7f8d", 0.07, y=0.05)
        # a canopy with the name, and the sign of the house
        p.box(a - 0.1, 2.85, -0.9, w + 0.2, 0.24, 0.9, TEAL, side=shadow(TEAL, 0.12), top=mix(TEAL, "#ffffff", 0.3))
        for x in (-1.5, 1.5):
            p.box(x - 0.06, 0, -0.8, 0.12, 2.85, 0.12, WHITE)
        p.sign(0.45, -0.12, 3.6, 0.58, "みらい研究所", INDIGO, CREAM, 0.1, y=3.16)
        p.add((ring(-2.3, 3.45, -0.14, 0.33, 28), p.glow(CREAM, "#fff3d2")), marks=atom(-2.3, 3.45, -0.14, 0.26, p.glow(INDIGO, "#4a679f"), p.glow(CORAL, "#e8684c")))
        p.box(a - 0.1, h, -0.1, w + 0.2, 0.18, 6, "#d6d8d2")
        dome(p, 1.7, 0.35, 1.5, h + 0.18)
        p.box(-2.6, h + 0.18, 0.7, 1.5, 0.7, 1.0, "#cfd5d5", top="#e6e9e6", marks=[(p.front(-2.5 + i * 0.2, h + 0.3, -2.4 + i * 0.2, h + 0.75, 0.7), "#a9b5b9") for i in range(7)])
        p.box(-0.55, h + 0.18, 0.9, 0.06, 2.0, 0.06, STEEL)
        for y, k in ((0.9, 0.5), (1.3, 0.4), (1.7, 0.28)):
            p.box(-0.52 - k, h + 0.18 + y, 0.9, 2 * k, 0.05, 0.05, STEEL)
    # the garden: hedges, a tree, a low sign, a bicycle
    p.hedge(-2.5, 8.3, 3.2, 0.7, 0.5)
    p.hedge(4.1, 8.3, 3.0, 0.7, 0.5)
    p.add(([(-3.35, 0, 7.6), (-3.1, 0, 7.6), (-3.18, 2.2, 7.6), (-3.3, 2.2, 7.6)], "#84605a"))
    p.crown(-3.2, 3.1, 7.6, 2.5, 2.3, ("#5f9069", "#86b266", "#b4cf72"), 6)
    p.box(2.15, 0, 6.35, 1.5, 0.75, 0.2, "#d9d3c6", top="#efeae0", marks=[*p.write("LAB", 2.9, 0.24, 6.35, 0.32, INDIGO)])
    p.leaves(2.9, 0.12, 6.28, 1.9, 0.3, 50, ("#5f9069", LEAF, "#bcd274", BUTTER, CORAL), (0.07, 0.13))
    p.street_lamp(-1.35, 6.9, 3.6, 4.6, 0.9)
    p.lamp(0.9, 2.7, 8.2, "#fff0cc", reach=5.0, power=1.0, aim=(0, -0.8, -0.5), shadows=False)
    p.lamp(3.3, 2.5, 8.8, "#ffe6b8", reach=3.8, power=0.8, aim=(0, -0.7, -0.6), shadows=False)
    p.lamp(0.5, 3.8, 4.4, "#ffd9a0", reach=4.8, power=0.7, aim=(0, -1, 0.3), shadows=False)
    branch(p)
    p.clouds = CLOUDS
    return p


def dome(p: Place, x: float, z: float, r: float, y: float, color: str = "#dfe3e0") -> None:
    """The dome of an observatory, with its slit open."""
    n, m = 16, 5
    at = lambda i, j: (x - math.cos(math.pi * i / n) * r * math.cos(math.pi / 2 * j / m), y + 0.3 + r * math.sin(math.pi / 2 * j / m), z + r - math.sin(math.pi * i / n) * r * math.cos(math.pi / 2 * j / m))
    for i in range(n):
        for j in range(m):
            slit = i in (8, 9) and j > 0
            q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
            p.add((q[:3] if j == m - 1 else q, p.glow("#5b6f86", "#ffe0a0") if slit else mix(color, "#8fa1ad", 0.12 * (i % 2))))
    p.drum(x, y, z + r, r * 1.04, 0.3, "#b9c3c6", n=20)


def lab_inside(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=850, eye=1.5, turn=-3, lens=0.92, focus=(0, 1.2, 3.8), seed=113, window="left", awake=0.62)
    p.spots = {"bench": (-0.25, 3.5, 0.16), "floor": (1.08, 2.85), "board": (0.35, 4.3)}
    a, b, d, h = -2.1, 2.2, 5.0, 2.9
    with p.at(a, 1.2, turn=-90):
        p.add((p.lay(-3, 0, 8, 12, -0.1), "#a9bf7c"), casts=False, takes=False)
        p.crown(0.8, 2.0, 5.0, 3.6, 3.0, GREENS, 5, takes=False, casts=False)
        p.crown(4.2, 1.8, 4.6, 3.6, 3.0, GREENS, 9, takes=False, casts=False)
    teal = "#8fb5b0"
    p.room(a, b, d, h, "tiles", "#eef0e8", "#e6e7df", left=[(1.5, 1.0, 3.9, 2.35)], low=(0.95, teal), over=[(p.lay(a, z, b, z + 0.02, h), "#cfd3cb") for z in (1.2, 2.4, 3.6)])
    p.pane(a + 0.02, 2.7, 2.4, 1.35, 3, 1, "#8fa1ad", 0.06, False, y=1.0, turn=-90)
    # at the back: the board, the shelves of jars, the tank where a plant grows
    p.whiteboard(0.3, d - 0.04, 1.5, 0.95, "science", y=1.25)
    p.cabinet(0.25, d - 0.5, 1.7, 0.92, 0.5, teal, 4, top=WHITE)
    for i, (c, kind, t) in enumerate(((CORAL, "ball", 0.28), (BUTTER, "beaker", 0.17), (LILAC, "cone", 0.24))):
        p.flask(-0.35 + i * 0.27, d - 0.3, t, c, kind, y=0.92)
    p.screen(0.75, d - 0.36, 0.5, 0.32, "code", y=0.92)
    p.shelf(-1.45, d - 0.34, 1.1, 2.15, 0.34, 5, "#cfd8d8", ("boxes", "jars", "bottles", "jars", "books"))
    p.tank(1.62, d - 1.0, 0.33, 2.05)
    p.shelf(b - 0.02 - 0.3, 2.95, 1.0, 1.9, 0.3, 5, "#cfd8d8", ("books", "boxes", "jars", "boxes"), turn=90)
    # the bench: what he or she is making
    p.cabinet(-0.72, 2.5, 2.5, 0.96, 0.62, teal, 4, 1, WHITE)
    y = 0.96
    p.microscope(-1.22, 2.66, CREAM, 0.44, y=y)
    for x, c, kind, t, z in ((-0.86, TEAL, "cone", 0.27, 2.72), (-0.66, CORAL, "beaker", 0.15, 2.62), (0.18, BUTTER, "ball", 0.25, 2.76), (0.39, LILAC, "beaker", 0.16, 2.64)):
        p.flask(x, z, t, c, kind, y=y)
    p.steam(-0.86, 2.72, 0.26, 0.022, y=y + 0.28)
    p.tube_rack(-1.62, 2.7, 6, y=y)
    with p.at(-0.12, 2.6, turn=6, y=y + 0.003):
        p.add((p.lay(-0.16, 0, 0.16, 0.22), "#fffdf6"), marks=[(p.lay(-0.12, 0.04 + k * 0.04, 0.05 + 0.02 * (k % 3), 0.05 + k * 0.04), "#9aa3b8") for k in range(4)], casts=False)
    p.stool(1.42, 3.1, 0.58, 0.17, CORAL, INK)
    p.frame(b - 0.02, 1.85, 0.5, 0.66, "notes", y=1.5, turn=90)
    p.clock(-0.78, d - 0.02, y=2.35)
    p.tube(-0.75, 2.5, 1.5, y=h, reach=4.8, day=0.6, power=0.85)
    p.tube(0.95, 3.6, 1.3, y=h, reach=4.4, day=0.45, power=0.7)
    return p
