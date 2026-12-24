"""The place of the study: a small console repair shop on a hot afternoon, measured in metres. All three techniques draw this same place."""

from __future__ import annotations

import math
import random

from sunlight import Place

from vectorframes import Rect
from vectorframes.colour import mix, shadow
from vectorframes.elements import Element, Group, Path
from vectorframes.irasuto import Irasuto
from vectorframes.space import Space

W, H = 1080, 1920
SUN = (0.62, -0.52, 0.80)
WOOD, WOOD2, PLASTER, TILE = "#c98a5e", "#b87750", "#f3dfbb", "#aebfd0"
TEAL, CORAL, CREAM, BUTTER, LEAF, DARK = "#6fb3a6", "#e0705a", "#fbf0d8", "#efc46c", "#8fb35c", "#4b4a63"
PAD = [(-.55, .95), (-.3, 1), (-.2, .8), (.2, .8), (.3, 1), (.55, .95), (.8, .7), (.95, .1), (1, -.6), (.9, -1), (.7, -1.05), (.5, -.75), (.3, -.35), (-.3, -.35), (-.5, -.75), (-.7, -1.05), (-.9, -1), (-1, -.6), (-.95, .1), (-.8, .7)]
XL, XR, Z = -5.35, -0.45, 7.0                                                   # the front of the house


def space() -> Space:
    return Space(W, H, horizon=1165, eye=1.55, turn=-15, lens=1.16)


def girl(tag: str = "") -> Irasuto:
    who = Irasuto(f"mia{tag}", x=0, y=0, size=1, hair="ponytail", top="tee", top_color="#f2b84f", bottom="shorts", bottom_color="#5a77a8", hair_color="#5b3a34", extras=("backpack",), shadow=False, finish="soft_chalk" if not tag else None)
    return who.feel("happy").pose("wave")


def build(sun=SUN, rim: float = 16) -> Place:
    r = random.Random(7)
    p = Place(space(), sun, rim=rim)
    front = lambda a, b, c, d, z=Z: [(a, b, z), (c, b, z), (c, d, z), (a, d, z)]
    lay = lambda a, g, b, i, y=0.0: [(a, y, g), (b, y, g), (b, y, i), (a, y, i)]
    wob = lambda q, k=0.012: [(x + r.uniform(-k, k), y + r.uniform(-k, k), z) for x, y, z in q]
    vary = lambda c, k=0.25: mix(c, r.choice(("#ffffff", "#e79a62", "#7c8fb8")), r.uniform(0.03, k))

    def leaves(cx, cy, z, w, h, n, colors, size=(0.1, 0.2), up=True, **kw):
        """A mass of pointed leaves, painted in two or three tones."""
        out = []
        for i in range(n):
            a, q = r.uniform(0, math.tau), math.sqrt(r.random())
            x, y, L = cx + math.cos(a) * q * w / 2, cy + math.sin(a) * q * h / 2, r.uniform(*size)
            t = math.atan2(y - cy + (h * 0.5 if up else 0), x - cx) + r.uniform(-0.7, 0.7)
            u, v = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
            out.append(([(x + u[0] * L * k + v[0] * L * m, y + u[1] * L * k + v[1] * L * m, z) for k, m in ((-0.5, 0), (-0.05, 0.27), (0.5, 0), (-0.05, -0.27))], colors[min(len(colors) - 1, int(i / n * len(colors)))]))
        p.add(*out, **kw)

    def crown(cx, cy, z, w, h, colors, seed, lumps=9, **kw):
        """A tree far away: ragged masses, from dark to light, the light ones towards the sun."""
        q = random.Random(seed)
        out = []
        for k, c in enumerate(colors):
            for _ in range(lumps - k * 2):
                s, a = 1 - k * 0.24, q.uniform(0, math.tau)
                x, y = cx + math.cos(a) * w * 0.32 * s - k * w * 0.07, cy + math.sin(a) * h * 0.3 * s + k * h * 0.08
                R = w * q.uniform(0.15, 0.25) * (1 - k * 0.2)
                out.append(([(x + math.cos(math.tau * i / 26) * R * q.uniform(0.86, 1.14), y + math.sin(math.tau * i / 26) * R * 0.8 * q.uniform(0.86, 1.14), z) for i in range(26)], c))
        p.add(*out, **kw)

    # ground: road, kerb, pavement
    dabs = lambda n, a, b, g, i, c, y=0.0, k=0.25: [(wob(lay(x := r.uniform(a, b), zz := r.uniform(g, i), x + r.uniform(0.12, 0.6), zz + r.uniform(0.015, 0.05), y), 0.0), vary(c, k)) for _ in range(n)]
    p.add((lay(-16, 0.6, 14, 4.55, -0.12), "#d9cbbd"), marks=[*[(lay(-9 + i * 1.9, 3.05, -7.9 + i * 1.9, 3.2, -0.12), "#f6ecd6") for i in range(9)], *dabs(70, -5, 4, 1.6, 4.4, "#d9cbbd", -0.12)], casts=False)
    slabs = [(lay(-9 + i * 0.92, 4.7, -9 + i * 0.92 + 0.90, 5.82, 0), vary("#eedcc0", 0.16)) for i in range(20)] + [(lay(-9.4 + i * 0.92, 5.85, -9.4 + i * 0.92 + 0.90, 7.0, 0), vary("#eedcc0", 0.16)) for i in range(20)]
    p.add((lay(-16, 4.55, 14, 16, 0), "#d9c3a4"), marks=[(lay(-16, 4.55, 14, 4.7, 0), "#f7ead0"), *slabs, *dabs(30, -6, 3, 4.8, 6.9, "#eedcc0")], casts=False)
    p.add((front(-16, -0.12, 14, 0, 4.55), "#c9b193"), casts=False)

    # behind: trees and a neighbour
    crown(1.4, 2.6, 15, 6.4, 5.6, ("#6f9f78", "#8dba74", "#b9d27a"), 3, takes=False, casts=False)
    crown(4.6, 2.6, 14, 4.6, 4.6, ("#6f9f78", "#8dba74", "#b9d27a"), 8, takes=False, casts=False)
    p.box(0.55, 0, 10.2, 3.6, 3.1, 3, "#dcb9a0", side="#dcb9a0", top="#c8a58f", marks=[(front(1.0, 1.3, 1.75, 2.3, 10.2), "#7f97b4"), (front(1.05, 1.35, 1.35, 2.25, 10.2), "#a9c3d6")])
    p.box(0.4, 3.1, 10.0, 3.9, 0.22, 3.4, "#b98a78")
    p.box(0.1, 0, 8.9, 3.6, 1.05, 0.14, "#e9d5b2", marks=[(front(0.1, 0.9, 3.7, 1.05, 8.9), "#d2b48c")])
    crown(1.7, 1.25, 8.8, 1.9, 0.9, ("#5f9069", "#86b266", "#b4cf72"), 5, lumps=8)

    # the body of the house
    side = [(XR, 0, Z), (XR, 0, Z + 4.2), (XR, 5.75, Z + 4.2), (XR, 8.0, Z + 2.1), (XR, 5.75, Z)]
    p.add((side, "#f0d9b2"), marks=[([(XR, 0, Z), (XR, 0, Z + 4.2), (XR, 0.7, Z + 4.2), (XR, 0.7, Z)], WOOD2)])
    boards = [(wob(front(XL, 0.1 + i * 0.2, XR, 0.1 + i * 0.2 + 0.018)), shadow(WOOD, 0.45)) for i in range(14)]
    tone = [(wob(front(a := r.uniform(XL, XR), 0.12 + (k := r.randrange(14)) * 0.2, a + r.uniform(0.3, 1.1), 0.12 + k * 0.2 + 0.17)), vary(WOOD, 0.3)) for _ in range(40)]
    patch = [(wob(front(a := r.uniform(XL, XR), b := r.uniform(3.1, 5.2), a + r.uniform(0.15, 0.7), b + r.uniform(0.05, 0.16)), 0.03), vary(PLASTER, 0.22)) for _ in range(26)]
    p.add((front(XL, 0, XR, 5.75), PLASTER), marks=[*patch, (front(XL, 0, XR, 2.92), WOOD), *tone, *boards, (front(XL, 0, XR, 0.14), "#8d7a78")])
    p.box(XL, 2.92, Z - 0.05, XR - XL, 0.16, 0.05, "#a4654a")
    for x in (XL, XR - 0.16):
        p.box(x, 0, Z - 0.05, 0.16, 5.75, 0.05, "#a4654a")

    def window(a, b, c, d, cols, rows, frame, glass="#5f7ea0", stuff=()):
        gl = [(front(a, b, c, d), glass), (wob([(a + 0.1, b, Z), (a + 0.42, b, Z), (a + 0.42 + (d - b) * 0.55, d, Z), (a + 0.1 + (d - b) * 0.55, d, Z)]), mix(glass, "#e8f3f2", 0.4)), (wob([(c - 0.55, b, Z), (c - 0.42, b, Z), (c - 0.42 + (d - b) * 0.55, d, Z), (c - 0.55 + (d - b) * 0.55, d, Z)]), mix(glass, "#e8f3f2", 0.4)), *stuff]
        p.add((front(a, b, c, d, Z - 0.004), glass), marks=[([(x, y, Z - 0.004) for x, y, _ in q], k) for q, k in gl], casts=False)
        t = 0.055
        for i in range(cols + 1):
            x = a + (c - a) * i / cols
            p.box(x - t / 2, b, Z - 0.05, t, d - b, 0.045, frame)
        for j in range(rows + 1):
            y = b + (d - b) * j / rows
            p.box(a - t / 2, y - t / 2, Z - 0.055, c - a + t, t, 0.05, frame)

    def tv(x, y, w, screen, body="#d8c9b0"):
        h = w * 0.78
        q = [(front(x, y, x + w, y + h), body), (front(x + w * .1, y + h * .16, x + w * .74, y + h * .88), screen), (front(x + w * .82, y + h * .6, x + w * .92, y + h * .72), CORAL), (front(x + w * .82, y + h * .36, x + w * .92, y + h * .48), DARK)]
        return q + [(front(x + w * .2 + i * w * .11, y + h * .32 + abs(i - 2) * h * .09, x + w * .28 + i * w * .11, y + h * .44 + abs(i - 2) * h * .09), CREAM) for i in range(5)]

    shelf = [(front(-4.95, 1.02, -2.35, 1.09), WOOD2), (front(-4.95, 0.62, -2.35, 1.02), "#4e6687"), *tv(-4.75, 1.09, 0.62, TEAL), *tv(-3.95, 1.09, 0.74, "#e58a6a", "#8f8aa6"), (front(-3.02, 1.09, -2.55, 1.2), CREAM), (front(-2.95, 1.2, -2.62, 1.27), "#c9bba8"),
             (front(-4.95, 1.78, -2.35, 1.83), WOOD2), *[(front(-4.85 + i * 0.13, 1.83, -4.85 + i * 0.13 + 0.10, 2.1 - (i % 3) * 0.03), (CORAL, BUTTER, TEAL, CREAM, "#8f8aa6")[i * 7 % 5]) for i in range(18)]]
    window(-4.95, 0.62, -2.35, 2.25, 3, 1, CREAM, "#54708f", shelf)
    window(-1.85, 0.12, -0.8, 2.25, 2, 3, TEAL, "#54708f")
    p.box(-1.42, 0.98, Z - 0.09, 0.05, 0.26, 0.04, BUTTER)
    p.box(-2.1, 0, Z - 0.42, 1.55, 0.1, 0.42, "#cdb596")
    window(-4.75, 3.62, -3.35, 4.75, 4, 2, "#a4654a", "#5a7698")
    window(-2.3, 3.62, -1.05, 4.75, 2, 2, "#a4654a", "#5a7698", [(front(-2.3, 3.62, -1.95, 4.75), "#f3c9a6"), (front(-1.4, 3.62, -1.05, 4.75), "#f3c9a6")])
    for x in (-2.78, -1.0):                                                    # shutters
        p.box(x, 3.56, Z - 0.05, 0.44, 1.25, 0.045, TEAL, marks=[(front(x + 0.05, 3.66 + i * 0.13, x + 0.39, 3.70 + i * 0.13, Z - 0.05), shadow(TEAL, 0.5)) for i in range(9)])

    # balcony
    p.box(-4.95, 3.26, Z - 0.75, 1.8, 0.1, 0.75, WOOD2)
    for i in range(10):
        p.box(-4.95 + i * 0.194, 3.36, Z - 0.75, 0.055, 0.62, 0.05, BUTTER)
    for zz in (Z - 0.5, Z - 0.25):
        for x in (-4.95, -3.205):
            p.box(x, 3.36, zz, 0.055, 0.62, 0.05, BUTTER)
    p.box(-3.205, 3.95, Z - 0.75, 0.055, 0.07, 0.75, BUTTER)
    p.box(-4.98, 3.95, Z - 0.77, 1.86, 0.075, 0.08, BUTTER)
    leaves(-4.55, 3.62, Z - 0.79, 0.62, 0.42, 34, ("#5f9069", LEAF, "#bcd274"), (0.12, 0.2))

    # awning with stripes and a scalloped hem
    n, a0, a1 = 15, -5.2, -0.62
    y1, y0, zz = 2.86, 2.42, Z - 0.85
    st = (a1 - a0) / n
    p.add(([(a0, y0, zz), (a1, y0, zz), (a1, y1, Z), (a0, y1, Z)], CREAM), marks=[([(a0 + i * st, y0, zz), (a0 + (i + 1) * st, y0, zz), (a0 + (i + 1) * st, y1, Z), (a0 + i * st, y1, Z)], TEAL) for i in range(0, n, 2)])
    hem = [([(a0 + i * st, y0, zz), *[(a0 + (i + 0.5 - 0.5 * math.cos(math.pi * k / 8)) * st, y0 - 0.13 - 0.09 * math.sin(math.pi * k / 8), zz) for k in range(9)], (a0 + (i + 1) * st, y0, zz)], TEAL if i % 2 == 0 else CREAM) for i in range(n)]
    p.add(*hem)

    # sign that sticks out: a pad
    sz = Z - 0.62
    for x in (-2.45, -1.52):
        p.box(x, 3.8, sz + 0.1, 0.04, 0.12, 0.6, DARK)
    p.box(-2.62, 3.12, sz, 1.32, 0.78, 0.1, CORAL, side="#b9544a", marks=[
        ([(-1.96 + u * 0.50, 3.50 + v * 0.27, sz) for u, v in PAD], CREAM),
        (front(-2.30, 3.49, -2.06, 3.56, sz), DARK), (front(-2.215, 3.405, -2.145, 3.645, sz), DARK), *[([(cx + math.cos(k / 10 * math.tau) * 0.05, cy + math.sin(k / 10 * math.tau) * 0.05, sz) for k in range(10)], c) for cx, cy, c in ((-1.66, 3.57, CORAL), (-1.80, 3.48, TEAL))]])

    # roof: it hangs over the front, with ribs
    ez, ey, ry, rz = Z - 0.5, 5.3, 8.2, Z + 2.1
    rx0, rx1 = XL - 0.4, XR + 0.4
    on = lambda x, k: (x, ey + (ry - ey) * k, ez + (rz - ez) * k)
    p.add(([on(rx0, 0), on(rx1, 0), on(rx1, 1), on(rx0, 1)], TILE), marks=[
        *[([on(x := rx0 + i * 0.41 + 0.05, k := j / 9), on(x + 0.3, k), on(x + 0.3, k + 0.022), on(x + 0.15, k + 0.008), on(x, k + 0.022)], mix(TILE, "#ffffff", 0.45)) for i in range(15) for j in range(10) if r.random() < 0.8],
        *[([on(x := rx0 + r.randrange(15) * 0.41, k := r.randrange(9) / 9), on(x + 0.4, k), on(x + 0.4, k + 0.11), on(x, k + 0.11)], vary(TILE, 0.4)) for _ in range(26)], *[([on(rx0 + i * 0.41 - 0.03, 0), on(rx0 + i * 0.41 + 0.05, 0), on(rx0 + i * 0.41 + 0.05, 1), on(rx0 + i * 0.41 - 0.03, 1)], "#dfe6ea") for i in range(16)]])
    p.box(rx0, ey - 0.13, ez - 0.02, rx1 - rx0, 0.14, 0.06, "#8d7a78")
    p.box(rx0 + 0.1, ry - 0.04, rz - 0.12, rx1 - rx0 - 0.2, 0.2, 0.24, "#c9d4dc")

    # things on the pavement
    vx, vz = -5.15, 5.75                                                       # machine of drinks
    p.box(vx, 0, vz, 0.95, 1.86, 0.62, CORAL, side="#d5604e", top="#ee9a80", marks=[(front(vx + 0.09, 0.8, vx + 0.86, 1.74, vz), "#d7ecec"), *[(front(vx + 0.14 + i * 0.145, 0.86 + j * 0.3, vx + 0.23 + i * 0.145, 1.05 + j * 0.3, vz), (TEAL, BUTTER, CREAM, CORAL, "#8f8aa6")[(i * 3 + j) % 5]) for i in range(5) for j in range(3)],
                                                                          (front(vx + 0.09, 0.2, vx + 0.6, 0.42, vz), "#7d3f44"), (front(vx + 0.68, 0.45, vx + 0.82, 0.68, vz), CREAM)])
    bx = -3.75
    for x in (bx + 0.1, bx + 1.25):
        p.box(x, 0, 5.95, 0.08, 0.4, 0.34, DARK)
    p.box(bx, 0.4, 5.9, 1.45, 0.07, 0.42, "#dba06c", top="#e9b783")
    p.box(bx + 0.2, 0.47, 5.98, 0.36, 0.2, 0.28, "#8f8aa6", top="#b3aec6", marks=[(front(bx + 0.24, 0.52, bx + 0.4, 0.55, 5.98), DARK), (front(bx + 0.46, 0.53, bx + 0.5, 0.57, 5.98), CORAL)])
    # pole, behind the plants: the vector painter goes from far to near in the order of this file
    px, pz = 0.42, 6.35
    p.box(px, 0, pz, 0.13, 8.6, 0.13, "#a99a96", side="#a99a96")
    p.box(px - 0.75, 6.35, pz - 0.03, 1.7, 0.12, 0.12, "#8c7f86")
    p.box(px - 0.06, 1.3, pz - 0.02, 0.29, 0.42, 0.2, BUTTER)
    for x, z, h, w, c in ((-0.42, 6.2, 0.34, 0.44, "#cf7f5c"), (0.12, 5.85, 0.26, 0.34, TEAL), (-0.1, 5.35, 0.22, 0.3, "#d99a6c")):
        p.add(([(x, 0, z), (x + w, 0, z), (x + w * 1.14, h, z), (x - w * 0.14, h, z)], c), marks=[(front(x - w, h * 0.8, x + 2 * w, h, z), mix(c, "#ffffff", 0.25))])
        leaves(x + w / 2, h + w * 1.0, z - 0.01, w * 2.1, w * 2.2, 60, ("#5f9069", LEAF, LEAF, "#c3d67c"), (w * 0.38, w * 0.62))
    leaves(0.33, 0.62, 5.83, 0.5, 0.34, 9, (CORAL, "#f3a08c"), (0.07, 0.11))

    # a block on the left, out of the picture, whose shadow crosses the house
    p.add(([(-12, 0, 3.2), (-6.2, 0, 3.2), (-6.2, 5.0, 3.2), (-8.2, 7.2, 3.2), (-12, 7.6, 3.2)], DARK), takes=False)
    p.add(([(-6.2, 0, 1.2), (-6.2, 0, 3.2), (-6.2, 5.0, 3.2), (-6.2, 5.0, 1.2)], DARK), takes=False)
    leaves(-2.4, 2.75, 0.6, 3.0, 1.5, 100, (DARK,), (0.22, 0.4), takes=False)       # a branch out of the picture: dapples on the road
    for dx, far in ((-0.65, 0), (0.1, 0.3), (0.8, 0.1)):                      # wires: ribbons that sag in the upright plane of their two ends
        for ends, sag in ((((0.5 + dx, 6.47, 6.35), (-8.5 + dx, 7.0 + far, 4.2)), 0.5), (((0.5 + dx, 6.47, 6.35), (9.0 + dx, 7.2 + far, 6.9)), 0.5)):
            line = [tuple(ends[0][c] + (ends[1][c] - ends[0][c]) * k / 16 - (4 * sag * k / 16 * (1 - k / 16) if c == 1 else 0) for c in range(3)) for k in range(17)]
            p.add((line + [(x, y + 0.028, z) for x, y, z in reversed(line)], "#6d7796"), casts=False, takes=False)
    return p


def stand(p: Place, x: float = -1.75, z: float = 4.95, tall: float = 1.5, throws: bool = True) -> tuple[float, float, float]:
    """Put the girl on the pavement. Returns her place on the screen: x, y, size."""
    sx, sy, m = p.space.at(x, z)
    size = m * tall / 660
    w = 660 * 0.7                                                              # px of the drawing covered by her sheet, both ways the same metres per px
    k, half = tall / 660, 660 * 0.7 * tall / 660 / 2
    s = p.add(([(x - half, 0, z), (x + half, 0, z), (x + half, tall, z), (x - half, tall, z)], "#000"), casts=throws, takes=False)
    s.figure, s.size = lambda tag: girl(tag).element(1), (w, w * tall / (2 * half))
    assert abs(w * k - 2 * half) < 1e-9
    return sx, sy, size


def sky(more: float = 0) -> list[Element]:
    """more: px of extra sky at each side, for a camera that turns."""
    r = random.Random(4)
    out: list[Element] = [Rect("sky", x=W / 2, y=H / 2, w=W + 80 + 2 * more, h=H + 80, fill="#7fb9d8")]
    for n in range(26):                                                        # strokes of a wide brush
        y, x, w = r.uniform(0, 1000), r.uniform(-100, W), r.uniform(160, 520)
        out.append(Path(f"sk{n}", d=f"M{x:.0f} {y:.0f}l{w:.0f} {r.uniform(-14, 14):.0f}l{r.uniform(-30, 30):.0f} {r.uniform(24, 70):.0f}l{-w:.0f} {r.uniform(-14, 14):.0f}Z", fill=r.choice(("#8bc2dc", "#78b2d4", "#93c8dc")), opacity=0.6))
    def cloud(id, lumps, base):
        ring = lambda dx, dy, k: "".join("M" + "L".join(f"{x + dx + math.cos(math.tau * i / 30) * R * k * r.uniform(0.93, 1.05):.0f} {min(base, y + dy + math.sin(math.tau * i / 30) * R * k * 0.86 * r.uniform(0.93, 1.05)):.0f}" for i in range(30)) + "Z" for x, y, R in lumps)
        out.extend([Path(f"{id}a", d=ring(0, 0, 1), fill="#fdf6e6"), Path(f"{id}b", d=ring(34, 46, 0.8), fill="#c5dbe6")])
    cloud("c1", [(880, 520, 130), (1010, 400, 170), (1090, 560, 190), (780, 640, 120), (960, 660, 170), (1000, 860, 230)], 1100)
    cloud("c2", [(120, 150, 70), (210, 120, 90), (310, 165, 66)], 200)
    if more:
        cloud("c3", [(-250, 420, 90), (-150, 380, 120), (-40, 440, 80)], 480)
        cloud("c4", [(1290, 700, 160), (1420, 780, 190), (1240, 850, 170)], 1100)
    return out


def painted(*els: Element) -> Group:
    """The whole place goes through one small crayon: one filter for everything, and none for the character."""
    from vectorframes.finish import Finish
    return Group("place", children=list(els), finish=Finish("crayon"))
