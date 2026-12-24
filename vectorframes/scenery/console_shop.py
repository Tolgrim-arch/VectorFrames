"""A small console repair shop on a corner, with a flat above: the place in which the look was approved. Own design."""

from __future__ import annotations

import math

from vectorframes.colour import mix, shadow
from vectorframes.places import Light, Place

WOOD, WOOD2, PLASTER, TILE = "#c98a5e", "#b87750", "#f3dfbb", "#aebfd0"
TEAL, CORAL, CREAM, BUTTER, LEAF, DARK = "#6fb3a6", "#e0705a", "#fbf0d8", "#efc46c", "#8fb35c", "#4b4a63"
PAD = [(-.55, .95), (-.3, 1), (-.2, .8), (.2, .8), (.3, 1), (.55, .95), (.8, .7), (.95, .1), (1, -.6), (.9, -1), (.7, -1.05), (.5, -.75), (.3, -.35), (-.3, -.35), (-.5, -.75), (-.7, -1.05), (-.9, -1), (-1, -.6), (-.95, .1), (-.8, .7)]
XL, XR, Z = -5.35, -0.45, 7.0                                                   # the front of the house


def console_shop(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=1165, eye=1.55, turn=-15, lens=1.16, focus=(-2.9, 2.6, Z))
    p.spots = {"pavement": (-1.75, 4.95), "door": (-1.35, 6.0), "machine": (-4.0, 5.2)}
    r = p.r
    vary = lambda c, k=0.25: mix(c, r.choice(("#ffffff", "#e79a62", "#7c8fb8")), r.uniform(0.03, k))

    # ground: road, kerb, pavement
    p.add((p.lay(-16, 0.6, 14, 4.55, -0.12), "#d9cbbd"), marks=[*[(p.lay(-9 + i * 1.9, 3.05, -7.9 + i * 1.9, 3.2, -0.12), "#f6ecd6") for i in range(9)], *p.dabs(70, -5, 4, 1.6, 4.4, "#d9cbbd", -0.12)], casts=False)
    slabs = [(p.lay(-9 + i * 0.92, 4.7, -9 + i * 0.92 + 0.90, 5.82, 0), vary("#eedcc0", 0.16)) for i in range(20)] + [(p.lay(-9.4 + i * 0.92, 5.85, -9.4 + i * 0.92 + 0.90, 7.0, 0), vary("#eedcc0", 0.16)) for i in range(20)]
    p.add((p.lay(-16, 4.55, 14, 16, 0), "#d9c3a4"), marks=[(p.lay(-16, 4.55, 14, 4.7, 0), "#f7ead0"), *slabs, *p.dabs(30, -6, 3, 4.8, 6.9, "#eedcc0")], casts=False)
    p.add((p.front(-16, -0.12, 14, 0, 4.55), "#c9b193"), casts=False)

    # behind: trees and a neighbour
    p.crown(1.4, 2.6, 15, 6.4, 5.6, ("#6f9f78", "#8dba74", "#b9d27a"), 3, takes=False, casts=False)
    p.crown(4.6, 2.6, 14, 4.6, 4.6, ("#6f9f78", "#8dba74", "#b9d27a"), 8, takes=False, casts=False)
    p.box(0.55, 0, 10.2, 3.6, 3.1, 3, "#dcb9a0", side="#dcb9a0", top="#c8a58f", marks=[(p.front(1.0, 1.3, 1.75, 2.3, 10.2), "#7f97b4"), (p.front(1.05, 1.35, 1.35, 2.25, 10.2), "#a9c3d6")])
    p.box(0.4, 3.1, 10.0, 3.9, 0.22, 3.4, "#b98a78")
    p.box(0.1, 0, 8.9, 3.6, 1.05, 0.14, "#e9d5b2", marks=[(p.front(0.1, 0.9, 3.7, 1.05, 8.9), "#d2b48c")])
    p.crown(1.7, 1.25, 8.8, 1.9, 0.9, ("#5f9069", "#86b266", "#b4cf72"), 5, lumps=8)

    # the body of the house
    side = [(XR, 0, Z), (XR, 0, Z + 4.2), (XR, 5.75, Z + 4.2), (XR, 8.0, Z + 2.1), (XR, 5.75, Z)]
    p.add((side, "#f0d9b2"), marks=[([(XR, 0, Z), (XR, 0, Z + 4.2), (XR, 0.7, Z + 4.2), (XR, 0.7, Z)], WOOD2)])
    boards = [(p.wobble(p.front(XL, 0.1 + i * 0.2, XR, 0.1 + i * 0.2 + 0.018, Z)), shadow(WOOD, 0.45)) for i in range(14)]
    tone = [(p.wobble(p.front(a := r.uniform(XL, XR), 0.12 + (k := r.randrange(14)) * 0.2, a + r.uniform(0.3, 1.1), 0.12 + k * 0.2 + 0.17, Z)), vary(WOOD, 0.3)) for _ in range(40)]
    patch = [(p.wobble(p.front(a := r.uniform(XL, XR), b := r.uniform(3.1, 5.2), a + r.uniform(0.15, 0.7), b + r.uniform(0.05, 0.16), Z), 0.03), vary(PLASTER, 0.22)) for _ in range(26)]
    p.add((p.front(XL, 0, XR, 5.75, Z), PLASTER), marks=[*patch, (p.front(XL, 0, XR, 2.92, Z), WOOD), *tone, *boards, (p.front(XL, 0, XR, 0.14, Z), "#8d7a78")])
    p.box(XL, 2.92, Z - 0.05, XR - XL, 0.16, 0.05, "#a4654a")
    for x in (XL, XR - 0.16):
        p.box(x, 0, Z - 0.05, 0.16, 5.75, 0.05, "#a4654a")

    def tv(x, y, w, screen, body="#d8c9b0"):
        h = w * 0.78
        q = [(p.front(x, y, x + w, y + h, Z), body), (p.front(x + w * .1, y + h * .16, x + w * .74, y + h * .88, Z), screen), (p.front(x + w * .82, y + h * .6, x + w * .92, y + h * .72, Z), CORAL), (p.front(x + w * .82, y + h * .36, x + w * .92, y + h * .48, Z), DARK)]
        return q + [(p.front(x + w * .2 + i * w * .11, y + h * .32 + abs(i - 2) * h * .09, x + w * .28 + i * w * .11, y + h * .44 + abs(i - 2) * h * .09, Z), CREAM) for i in range(5)]

    shelf = [(p.front(-4.95, 1.02, -2.35, 1.09, Z), WOOD2), (p.front(-4.95, 0.62, -2.35, 1.02, Z), "#4e6687"), *tv(-4.75, 1.09, 0.62, TEAL), *tv(-3.95, 1.09, 0.74, "#e58a6a", "#8f8aa6"), (p.front(-3.02, 1.09, -2.55, 1.2, Z), CREAM), (p.front(-2.95, 1.2, -2.62, 1.27, Z), "#c9bba8"),
             (p.front(-4.95, 1.78, -2.35, 1.83, Z), WOOD2), *[(p.front(-4.85 + i * 0.13, 1.83, -4.85 + i * 0.13 + 0.10, 2.1 - (i % 3) * 0.03, Z), (CORAL, BUTTER, TEAL, CREAM, "#8f8aa6")[i * 7 % 5]) for i in range(18)]]
    open_ = 0 if p.light.name == "dawn" else 1                                  # at dawn the shop is closed and only the flat is awake
    p.window(-4.95, 0.62, -2.35, 2.25, Z, 3, 1, CREAM, "#54708f", shelf, on=open_)
    p.window(-1.85, 0.12, -0.8, 2.25, Z, 2, 3, TEAL, "#54708f", on=open_)
    p.box(-1.42, 0.98, Z - 0.09, 0.05, 0.26, 0.04, BUTTER)
    p.box(-2.1, 0, Z - 0.42, 1.55, 0.1, 0.42, "#cdb596")
    p.window(-4.75, 3.62, -3.35, 4.75, Z, 4, 2, "#a4654a", "#5a7698", on=0)
    p.window(-2.3, 3.62, -1.05, 4.75, Z, 2, 2, "#a4654a", "#5a7698", [(p.front(-2.3, 3.62, -1.95, 4.75, Z), "#f3c9a6"), (p.front(-1.4, 3.62, -1.05, 4.75, Z), "#f3c9a6")])
    for x in (-2.78, -1.0):                                                    # shutters
        p.box(x, 3.56, Z - 0.05, 0.44, 1.25, 0.045, TEAL, marks=[(p.front(x + 0.05, 3.66 + i * 0.13, x + 0.39, 3.70 + i * 0.13, Z - 0.05), shadow(TEAL, 0.5)) for i in range(9)])

    # balcony
    p.box(-4.95, 3.26, Z - 0.75, 1.8, 0.1, 0.75, WOOD2)
    for i in range(10):
        p.box(-4.95 + i * 0.194, 3.36, Z - 0.75, 0.055, 0.62, 0.05, BUTTER)
    for zz in (Z - 0.5, Z - 0.25):
        for x in (-4.95, -3.205):
            p.box(x, 3.36, zz, 0.055, 0.62, 0.05, BUTTER)
    p.box(-3.205, 3.95, Z - 0.75, 0.055, 0.07, 0.75, BUTTER)
    p.box(-4.98, 3.95, Z - 0.77, 1.86, 0.075, 0.08, BUTTER)
    p.leaves(-4.55, 3.62, Z - 0.79, 0.62, 0.42, 34, ("#5f9069", LEAF, "#bcd274"), (0.12, 0.2))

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
        (p.front(-2.30, 3.49, -2.06, 3.56, sz), DARK), (p.front(-2.215, 3.405, -2.145, 3.645, sz), DARK), *[([(cx + math.cos(k / 10 * math.tau) * 0.05, cy + math.sin(k / 10 * math.tau) * 0.05, sz) for k in range(10)], c) for cx, cy, c in ((-1.66, 3.57, CORAL), (-1.80, 3.48, TEAL))]])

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
    p.box(vx, 0, vz, 0.95, 1.86, 0.62, CORAL, side="#d5604e", top="#ee9a80", marks=[(p.front(vx + 0.09, 0.8, vx + 0.86, 1.74, vz), p.glow("#d7ecec", "#f2fbff")), *[(p.front(vx + 0.14 + i * 0.145, 0.86 + j * 0.3, vx + 0.23 + i * 0.145, 1.05 + j * 0.3, vz), p.glow(c := (TEAL, BUTTER, CREAM, CORAL, "#8f8aa6")[(i * 3 + j) % 5], c)) for i in range(5) for j in range(3)],
                                                                          (p.front(vx + 0.09, 0.2, vx + 0.6, 0.42, vz), "#7d3f44"), (p.front(vx + 0.68, 0.45, vx + 0.82, 0.68, vz), CREAM)])
    bx = -3.75
    for x in (bx + 0.1, bx + 1.25):
        p.box(x, 0, 5.95, 0.08, 0.4, 0.34, DARK)
    p.box(bx, 0.4, 5.9, 1.45, 0.07, 0.42, "#dba06c", top="#e9b783")
    p.box(bx + 0.2, 0.47, 5.98, 0.36, 0.2, 0.28, "#8f8aa6", top="#b3aec6", marks=[(p.front(bx + 0.24, 0.52, bx + 0.4, 0.55, 5.98), DARK), (p.front(bx + 0.46, 0.53, bx + 0.5, 0.57, 5.98), CORAL)])
    # pole
    px, pz = 0.42, 6.35
    p.box(px, 0, pz, 0.13, 8.6, 0.13, "#a99a96", side="#a99a96")
    p.box(px - 0.75, 6.35, pz - 0.03, 1.7, 0.12, 0.12, "#8c7f86")
    p.box(px - 0.06, 1.3, pz - 0.02, 0.29, 0.42, 0.2, BUTTER)
    for x, z, h, w, c in ((-0.42, 6.2, 0.34, 0.44, "#cf7f5c"), (0.12, 5.85, 0.26, 0.34, TEAL), (-0.1, 5.35, 0.22, 0.3, "#d99a6c")):
        p.pot(x, z, h, w, c)
    p.leaves(0.33, 0.62, 5.83, 0.5, 0.34, 9, (CORAL, "#f3a08c"), (0.07, 0.11))

    # what shines when it gets dark
    if open_:
        p.lamp(-3.65, 1.75, Z - 0.35, "#ffc67c", reach=4.2, power=0.95, aim=(0, -0.75, -1), shadows=False)       # the shop window, on the pavement
        p.lamp(-1.35, 2.3, Z - 0.3, "#ffd08a", reach=2.9, power=0.8, aim=(0, -1, -0.35), shadows=False)          # over the door
    p.lamp(vx + 0.5, 1.3, vz - 0.12, "#c5ecff", reach=2.6, power=0.8, aim=(0.25, -0.55, -1))                 # the machine of drinks
    ax, ay, az = -0.12, 4.62, 5.95                                             # a street lamp that leans out of the pole
    p.box(ax + 0.1, ay + 0.11, az + 0.12, px - ax, 0.045, 0.045, "#8c7f86")
    p.box(ax - 0.13, ay, az, 0.32, 0.1, 0.3, DARK, side="#5d5b78")
    p.box(ax - 0.09, ay - 0.04, az + 0.04, 0.24, 0.04, 0.22, p.glow("#e9e2cf", "#fff0c2"), casts=False)
    p.lamp(ax + 0.03, ay - 0.12, az + 0.15, "#ffcf87", reach=6.8, power=1.0, halo=1.15)

    # out of the picture: what throws the large shadows. Low suns need lower walls, or the whole house is in the shade
    low = {"dawn": 0.74, "noon": 1.25}.get(p.light.name, 1.0)
    p.add(([(-12, 0, 3.2), (-6.2, 0, 3.2), (-6.2, 5.0 * low, 3.2), (-8.2, 7.2 * low, 3.2), (-12, 7.6 * low, 3.2)], DARK), takes=False, seen=False)
    p.add(([(-6.2, 0, 1.2), (-6.2, 0, 3.2), (-6.2, 5.0 * low, 3.2), (-6.2, 5.0 * low, 1.2)], DARK), takes=False, seen=False)
    x, y, z = {"noon": (-0.2, 2.75, 1.7), "afternoon": (5.5, 2.1, 0.3)}.get(p.light.name, (-2.4, 2.75, 0.6))
    p.leaves(x, y, z, 3.0, 1.5, 100, (DARK,), (0.22, 0.4), takes=False, seen=False)          # a branch: dapples on the road
    if p.light.sun[0] < 0:                                                     # the sun comes from the other side: a tree there
        p.leaves(4.6, 3.6, 3.4, 3.4, 2.2, 150, (DARK,), (0.25, 0.45), takes=False, seen=False)
    for dx, far in ((-0.65, 0), (0.1, 0.3), (0.8, 0.1)):
        p.wire((0.5 + dx, 6.47, 6.35), (-8.5 + dx, 7.0 + far, 4.2))
        p.wire((0.5 + dx, 6.47, 6.35), (9.0 + dx, 7.2 + far, 6.9))
    return p
