"""A Japanese noodle stall under a blossoming tree, at the foot of the steps of a shrine. Own design: drawings instead of letters on the cloths and signs."""

from __future__ import annotations

import math

from vectorframes.colour import mix, shadow
from vectorframes.places import Light, Place

WOOD, DARKWOOD, PALE, PLASTER, STONE = "#c58a5c", "#8a5a48", "#e6bd8a", "#f2dfbd", "#d6cabb"
INDIGO, CORAL, CREAM, BUTTER, TEAL, INK = "#4c6a9c", "#df6552", "#fbf0d8", "#efc06a", "#6fae9f", "#474665"
SLATE, VERMILION = "#8093b4", "#dd6a4a"
BLOSSOM = ("#d88a9c", "#efb0b8", "#fbd6d2")
A, B, Z = 0.0, 3.0, 5.7                                                        # the stall: its left, its right and the front of its counter


def _ring(x: float, y: float, z: float, r: float, n: int = 22, sy: float = 1.0, start: float = 0.0, turn: float = 1.0) -> list:
    return [(x + math.cos(math.tau * (start + turn * k / n)) * r, y + math.sin(math.tau * (start + turn * k / n)) * r * sy, z) for k in range(n)]


def bowl(x: float, y: float, z: float, w: float, body: str, soup: str, stick: str, noodle: str | None = None) -> list:
    """The sign of the house: a bowl from the side, with noodles, half an egg and two sticks."""
    half = [(x + math.cos(math.pi + math.pi * k / 14) * w / 2, y + math.sin(math.pi + math.pi * k / 14) * w * 0.40, z) for k in range(15)]
    out = [([(x + w * a, y + w * b, z), (x + w * (a + 0.035), y + w * b, z), (x + w * (a + 0.33), y + w * (b + 0.42), z), (x + w * (a + 0.28), y + w * (b + 0.42), z)], stick) for a, b in ((0.02, 0.05), (0.13, 0.03))]
    out += [(_ring(x - w * 0.12, y + w * 0.02, z, w * 0.17), noodle or soup), (_ring(x + w * 0.09, y + w * 0.02, z, w * 0.13), noodle or soup), (_ring(x + w * 0.27, y + w * 0.01, z, w * 0.12), CREAM), (_ring(x + w * 0.27, y + w * 0.01, z, w * 0.06), BUTTER)]
    return [*out, (half, body), ([(x - w * 0.18, y - w * 0.45, z), (x + w * 0.18, y - w * 0.45, z), (x + w * 0.18, y - w * 0.36, z), (x - w * 0.18, y - w * 0.36, z)], body), ([(x - w * 0.54, y - w * 0.02, z), (x + w * 0.54, y - w * 0.02, z), (x + w * 0.54, y + w * 0.045, z), (x - w * 0.54, y + w * 0.045, z)], body)]


def noodle_stall(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=1165, eye=1.55, turn=14, lens=1.16, focus=(1.5, 1.8, Z), seed=12)
    p.spots = {"guest": (-0.35, 4.75), "cook": (1.95, 6.3, 0.34), "steps": (3.7, 7.6)}
    r = p.r
    vary = lambda c, k=0.25: mix(c, r.choice(("#ffffff", "#e79a62", "#7c8fb8")), r.uniform(0.03, k))
    dawn = p.light.name == "dawn"

    # ground: large slabs of stone, in rows that do not match
    slabs, z = [], 1.2
    while z < 9.0:
        d, x = r.uniform(0.62, 0.9), -7 + r.uniform(0, 0.8)
        while x < 9:
            w = r.uniform(0.8, 1.5)
            slabs.append((p.wobble(p.lay(x, z, x + w - 0.03, z + d - 0.03), 0.012), vary(STONE, 0.17)))
            x += w
        z += d
    p.add((p.lay(-14, 0.4, 16, 18), shadow(STONE, 0.25)), marks=[*slabs, *p.dabs(60, -3, 6, 2.0, 8.5, STONE)], casts=False)

    # behind, on the left: a house of two floors
    hx, hz = 1.55, 9.6
    boards = [(p.front(-6 + i * 0.36, 0, -6 + i * 0.36 + 0.03, 2.9, hz), shadow(WOOD, 0.5)) for i in range(22)]
    p.add((p.front(-6, 0, hx, 6.5, hz), PLASTER), marks=[*[(p.wobble(p.front(a := r.uniform(-4, hx), b := r.uniform(3.6, 5.8), a + r.uniform(0.2, 0.8), b + r.uniform(0.05, 0.18), hz), 0.03), vary(PLASTER, 0.2)) for _ in range(24)], (p.front(-6, 0, hx, 2.95, hz), shadow(WOOD, 0.18)), *boards])
    p.add(([(hx, 0, hz), (hx, 0, hz + 4), (hx, 6.5, hz + 4), (hx, 6.5, hz)], shadow(PLASTER, 0.12)))
    for x in (-3.0, -0.72, hx - 0.14):
        p.box(x, 3.3, hz - 0.05, 0.14, 3.15, 0.05, DARKWOOD)
    p.box(-6, 4.95, hz - 0.045, hx + 6, 0.1, 0.045, DARKWOOD)
    p.window(-2.45, 3.75, -1.1, 4.85, hz, 4, 3, DARKWOOD, "#61789c", on=0)
    p.window(-0.32, 3.75, 1.08, 4.85, hz, 4, 3, DARKWOOD, "#61789c", [(p.front(0.42, 3.75, 0.74, 4.35, hz), "#5e7f6b")])
    p.window(-2.6, 0.9, -1.0, 2.35, hz, 5, 2, DARKWOOD, "#61789c", on=0 if dawn else 1)
    p.tiles((-6.2, 2.95, hz - 0.95), (hx + 0.25, 2.95, hz - 0.95), (hx + 0.25, 3.5, hz), (-6.2, 3.5, hz), SLATE, 24, 3)      # the lower eave
    p.box(-6.2, 2.86, hz - 0.97, hx + 6.45, 0.1, 0.06, DARKWOOD)
    p.tiles((-6.3, 5.95, hz - 0.8), (hx + 0.5, 5.95, hz - 0.8), (hx + 0.5, 7.9, hz + 2), (-6.3, 7.9, hz + 2), SLATE, 22, 7)
    p.box(-6.3, 5.84, hz - 0.82, hx + 6.8, 0.12, 0.06, DARKWOOD)
    p.box(-6.3, 7.86, hz + 1.9, hx + 6.8, 0.22, 0.26, mix(SLATE, "#ffffff", 0.3))

    # behind, on the right: steps that go up to a shrine
    s0, s1, n = 2.25, 5.5, 11
    p.box(s1, 0, 9.2, 6, 2.55, 6, "#bdb3a8", top="#8fb068", marks=[(p.wobble(p.front(s1 + (i % 7) * 0.8 - (i // 7 % 2) * 0.4, (i // 7) * 0.5, s1 + (i % 7) * 0.8 + 0.76 - (i // 7 % 2) * 0.4, (i // 7) * 0.5 + 0.46, 9.2), 0.02), vary("#c4baae", 0.2)) for i in range(35)])
    p.box(hx + 0.1, 0, 9.4, s0 - hx - 0.1, 2.55, 6, "#bdb3a8", top="#8fb068")
    for i in range(n):
        p.box(s0, 0, 9.3 + i * 0.32, s1 - s0, 0.22 * (i + 1), 0.32, "#cfc4b6", top="#e3d9c9", casts=i > n - 3)
    p.add((p.lay(-2, 12.8, 14, 24, 2.42), "#a9bf7c"), casts=False)
    p.add(([(0.5, 2.4, 14.6), (9, 2.4, 14.6), (9, 5.0, 14.6), (5.6, 5.0, 14.6), (4.5, 4.75, 14.6), (2.2, 4.6, 14.6), (0.5, 4.3, 14.6)], "#9dbb78"), casts=False)
    tx, tz, ty = 3.35, 14.2, 4.55                                               # the gate, on the hill
    for x in (tx - 1.15, tx + 1.0):
        p.box(x, ty, tz, 0.19, 2.6, 0.19, VERMILION, side=shadow(VERMILION, 0.2))
        p.box(x - 0.03, ty, tz - 0.03, 0.25, 0.3, 0.25, INK)
    p.box(tx - 1.5, ty + 2.02, tz + 0.04, 3.1, 0.15, 0.13, VERMILION)
    p.box(tx - 0.07, ty + 2.17, tz + 0.03, 0.2, 0.34, 0.12, VERMILION)
    p.add(([(tx - 1.85, ty + 2.62, tz - 0.03), (tx - 0.9, ty + 2.5, tz - 0.03), (tx + 0.95, ty + 2.5, tz - 0.03), (tx + 1.95, ty + 2.62, tz - 0.03), (tx + 2.0, ty + 2.86, tz - 0.03), (tx + 0.95, ty + 2.72, tz - 0.03), (tx - 0.9, ty + 2.72, tz - 0.03), (tx - 1.92, ty + 2.86, tz - 0.03)], VERMILION),
          marks=[([(tx - 1.95, ty + 2.77, tz - 0.03), (tx - 0.9, ty + 2.64, tz - 0.03), (tx + 0.95, ty + 2.64, tz - 0.03), (tx + 2.05, ty + 2.77, tz - 0.03), (tx + 2.05, ty + 2.95, tz - 0.03), (tx - 1.95, ty + 2.95, tz - 0.03)], INK)])
    p.crown(1.9, 5.2, 20, 7.5, 5.5, ("#6b9b80", "#8db878", "#b6cf80"), 5, takes=False, casts=False, far=0.25)
    p.crown(7.0, 5.3, 19, 8.0, 6.0, ("#6b9b80", "#8db878", "#b6cf80"), 9, takes=False, casts=False, far=0.2)

    # a tree in blossom on the wall of the right, over the steps
    bx, bz = 6.75, 10.6
    p.add(([(bx - 0.3, 2.4, bz), (bx + 0.3, 2.4, bz), (bx + 0.16, 4.0, bz), (bx + 0.85, 5.6, bz), (bx + 0.6, 5.7, bz), (bx, 4.7, bz), (bx - 1.0, 5.9, bz), (bx - 1.15, 5.75, bz), (bx - 0.2, 4.1, bz)], "#84605a"))
    p.crown(bx - 0.3, 6.6, bz + 0.3, 6.6, 4.3, BLOSSOM, 21, lumps=13, casts=False)
    p.crown(bx - 1.3, 5.9, bz - 0.4, 4.4, 2.5, BLOSSOM, 4, lumps=10)
    p.leaves(bx - 1.4, 5.3, bz - 0.5, 4.6, 2.0, 110, BLOSSOM, (0.12, 0.24), casts=False)
    p.leaves(bx - 0.5, 7.6, bz - 0.1, 5.6, 2.6, 90, BLOSSOM[1:], (0.14, 0.26), casts=False)

    # a lantern of stone at the foot of the steps
    lx, lz = 4.55, 8.7
    for w, y, h, c in ((0.5, 0, 0.16, "#b9aea3"), (0.2, 0.16, 0.62, "#c9beb2"), (0.42, 0.78, 0.1, "#b9aea3"), (0.32, 0.88, 0.3, "#c9beb2"), (0.62, 1.18, 0.1, "#a89d95"), (0.34, 1.28, 0.12, "#a89d95")):
        p.box(lx - w / 2, y, lz - w / 2, w, h, w, c, marks=[(p.front(lx - 0.09, 0.93, lx + 0.09, 1.12, lz - w / 2), p.glow(INK, "#ffdf9a"))] if y == 0.88 else ())

    # ------------------------------------------------------------------ the stall
    back = Z + 1.45
    crockery = []
    for j, y in enumerate((1.42, 1.86)):
        crockery.append((p.front(A + 0.15, y - 0.05, B - 0.15, y, back), PALE))
        for i in range(10):
            x = A + 0.28 + i * 0.27
            shape = [(x, y, back), (x + 0.13, y, back), (x + 0.18, y + 0.13, back), (x - 0.05, y + 0.13, back)] if (i + j) % 3 else p.front(x + 0.02, y, x + 0.14, y + 0.27, back)
            crockery.append((shape, (CREAM, CORAL, TEAL, BUTTER, "#8f8aa6")[(i * 3 + j * 2) % 5]))
    p.add((p.front(A, 0.0, B, 2.5, back), DARKWOOD), marks=[*[(p.front(A + i * 0.25, 0, A + i * 0.25 + 0.02, 2.5, back), shadow(DARKWOOD, 0.5)) for i in range(12)], *crockery])
    for x in (A, B - 0.09):
        p.box(x, 0, back - 0.09, 0.09, 2.6, 0.09, WOOD)
        p.box(x, 0, Z - 0.02, 0.09, 2.6, 0.09, WOOD)
        p.box(x + 0.02, 1.0, Z, 0.05, 0.07, 1.4, WOOD)
    # the counter: boards, the sign of the house, and a wide top
    planks = [(p.front(A + 0.09 + i * 0.176, 0.1, A + 0.09 + i * 0.176 + 0.166, 0.98, Z), vary(WOOD, 0.22)) for i in range(16)]
    p.box(A + 0.02, 0.06, Z, B - A - 0.04, 0.94, 0.4, shadow(WOOD, 0.4), side=shadow(WOOD, 0.15), marks=[*planks, (p.front(A, 0.06, B, 0.16, Z), DARKWOOD), (p.front(A, 0.88, B, 0.98, Z), DARKWOOD)])
    p.box(A - 0.12, 1.0, Z - 0.26, B - A + 0.24, 0.07, 0.72, PALE, side=shadow(PALE, 0.15), top=mix(PALE, "#ffffff", 0.18))
    # behind it: the pot of the broth and its steam
    p.box(A + 0.25, 0.0, Z + 0.75, 1.1, 1.02, 0.55, "#8d8ba0", top="#a9a8ba")
    p.drum(A + 0.8, 1.02, Z + 1.0, 0.30, 0.38, "#a4abc2", top="#f1d9a8", n=14, bands=((0.0, 0.12, "#7f86a3"), (0.70, 0.76, "#7f86a3"), (0.84, 1.0, "#eef0f2")))
    p.box(A + 0.92, 1.3, Z + 0.9, 0.03, 0.42, 0.03, PALE)
    for k, (dx, h, w) in enumerate(((-0.12, 0.62, 0.05), (0.03, 0.8, 0.06), (0.17, 0.55, 0.045))):
        line = [(A + 0.8 + dx + math.sin(u * 5.2 + k * 1.7) * 0.055, 1.46 + h * u, Z + 0.98) for u in (i / 12 for i in range(13))]
        p.add(([*line, *[(x + w * math.sin(math.pi * i / 12) + 0.002, y, z) for i, (x, y, z) in reversed(list(enumerate(line)))]], p.glow("#f6f1e8", "#ffeccb")), casts=False, takes=False)
    # on the counter
    top = 1.07
    for x, c in ((A + 1.35, CORAL), (A + 2.45, INDIGO)):
        p.drum(x, top, Z - 0.08, 0.075, 0.03, c, n=10)
        p.drum(x, top + 0.03, Z - 0.08, 0.075, 0.1, c, top="#e9b765", r2=0.155, n=14, bands=((0.55, 0.75, CREAM),))
        p.drum(x + 0.05, top + 0.132, Z - 0.09, 0.05, 0.008, CREAM, n=10, casts=False)
        p.drum(x - 0.05, top + 0.132, Z - 0.06, 0.055, 0.006, "#8fb35c", n=8, casts=False)
    p.drum(A + 0.32, top, Z - 0.02, 0.05, 0.14, TEAL, top=INK, n=10)
    for k, (dx, dz) in enumerate(((-0.02, 0), (0.015, 0.01), (0.03, -0.01))):
        p.box(A + 0.31 + dx, top + 0.1, Z - 0.02 + dz, 0.012, 0.17 + k * 0.015, 0.012, BUTTER)
    p.drum(A + 0.52, top, Z + 0.02, 0.042, 0.17, "#7d3f44", top=CREAM, r2=0.03, n=10)
    p.drum(A + 0.64, top, Z + 0.0, 0.035, 0.12, BUTTER, top=CORAL, n=10)
    p.drum(B - 0.28, top, Z + 0.05, 0.10, 0.05, CREAM, n=12)
    for k in range(4):
        p.drum(B - 0.28, top + 0.05 + k * 0.035, Z + 0.05, 0.11, 0.035, CREAM if k % 2 else "#e2cfae", n=12)

    # the roof, and the cloths under it
    e0, e1, front, ridge = A - 0.42, B + 0.42, Z - 0.62, Z + 0.72
    lo, hi = 2.56, 3.28
    p.add(([(A, 2.5, Z), (A, 2.5, back), (A, hi - 0.1, ridge)], WOOD))
    p.add(([(B, 2.5, Z), (B, 2.5, back), (B, hi - 0.1, ridge)], WOOD))
    p.tiles((e0, lo, front), (e1, lo, front), (e1, hi, ridge), (e0, hi, ridge), TEAL, 19, 4, light=mix(TEAL, "#ffffff", 0.42))
    p.add(([(e0, lo, back + 0.6), (e1, lo, back + 0.6), (e1, hi, ridge), (e0, hi, ridge)], TEAL))
    p.box(e0, lo - 0.1, front - 0.01, e1 - e0, 0.11, 0.05, DARKWOOD)
    p.box(e0 + 0.04, hi - 0.03, ridge - 0.08, e1 - e0 - 0.08, 0.13, 0.16, mix(TEAL, INK, 0.35))
    cz = Z - 0.3
    p.box(A - 0.1, 2.36, cz - 0.015, B - A + 0.2, 0.03, 0.03, PALE)
    n, w = 6, (B - A - 0.1) / 6
    on = 0 if dawn else 1                                                      # at dawn the cook has only lit the stove
    for i in range(n):
        a, y0, sway = A + 0.05 + i * w, 1.84 + 0.02 * (i % 2), 0.02 * math.sin(i * 2.1)
        z = cz - 0.02 - 0.012 * (i % 2)
        c = INDIGO if i % 5 else CORAL
        shape = [(a + 0.012, 2.4, z), (a + w - 0.012, 2.4, z), (a + w - 0.02 + sway, y0, z), (a + w * 0.5 + sway, y0 - 0.02, z), (a + 0.02 + sway, y0, z)]
        art = [([(x, y, z) for x, y, _ in q], k) for q, k in bowl((A + B) / 2, 2.12, z, 0.62, CREAM, BUTTER, CREAM, "#f3d79a")] if i in (2, 3) else [(_ring(a + w / 2, 2.12, z, 0.135), CREAM), (_ring(a + w / 2, 2.12, z, 0.085), c), (_ring(a + w / 2, 2.12, z, 0.04), CREAM)] if i in (0, 5) else [
            ([(a + w / 2 + math.cos(math.pi * k / 10) * q, 2.03 + dy + math.sin(math.pi * k / 10) * q * 0.8, z) for k in range(11)], CREAM if j % 2 == 0 else c) for dy in (0.0, 0.13) for j, q in enumerate((0.15, 0.115, 0.08, 0.045))]
        warm = lambda k: p.glow(k, "#5a82c4" if k == INDIGO else mix(k, "#ffb765", 0.2), on)      # the light of the stall comes through the cloth
        p.add((shape, warm(c)), marks=[*((q, warm(k)) for q, k in art), ([(a, 2.36, z), (a + w, 2.36, z), (a + w, 2.4, z), (a, 2.4, z)], warm(mix(c, INK, 0.35)))])
    p.lantern(A - 0.2, 2.42, front + 0.12, 0.19, 0.52, CORAL, INK, lamp=0.75, reach=3.0, on=on)
    p.lantern(B + 0.2, 2.42, front + 0.12, 0.19, 0.52, CORAL, INK, lamp=0.75, reach=3.0, on=on)
    p.lamp(A + 1.5, 2.3, Z + 0.4, "#ffcf8a", reach=4.2, power=1.0, aim=(0, -0.8, -0.6))
    p.lamp(A + 1.5, 1.95, Z + 0.12, "#ffd596", reach=3.4, power=1.25, aim=(0, -0.3, 1), shadows=False)      # the shelves and the pot
    if on:
        p.lamp(A + 1.5, 1.9, Z - 0.42, "#ffcf8a", reach=4.8, power=0.95, aim=(0, -1, -0.7))                  # what comes out under the cloths, on the stools and the stones
    p.lamp(lx, 1.02, lz - 0.32, "#ffd08a", reach=2.4, power=0.7, aim=(0, -0.5, -1), shadows=False)

    # stools, a board with the dish of the day, a crate, bamboo in a pot
    for x, z in ((0.62, 4.98), (1.5, 5.06), (2.38, 4.96)):
        for dx, dz in ((-0.1, -0.1), (0.1, -0.1), (-0.1, 0.1), (0.1, 0.1)):
            p.box(x + dx - 0.018, 0, z + dz - 0.018, 0.036, 0.5, 0.036, DARKWOOD)
        p.drum(x, 0.5, z, 0.18, 0.085, CORAL, top=mix(CORAL, "#ffffff", 0.2), n=14)
    q = lambda u, v: (3.42 + 0.62 * u, 0.98 * v, 5.0 + 0.22 * v)
    p.add(([q(0, 0), q(1, 0), q(1, 1), q(0, 1)], DARKWOOD), marks=[([q(0.08, 0.14), q(0.92, 0.14), q(0.92, 0.94), q(0.08, 0.94)], "#4d6b62"),
        *[([q(0.5 + (x - 0.5) * 0.95, 0.66 + (y - 0.5) * 0.62) for x, y, _ in f], c) for f, c in bowl(0.5, 0.5, 0, 0.62, CORAL, BUTTER, CREAM, "#f3d79a")], *[([q(0.2, y), q(b, y), q(b, y + 0.03), q(0.2, y + 0.03)], CREAM) for y, b in ((0.32, 0.78), (0.24, 0.6))]])
    p.add(([q(0, 0)[:2] + (5.5,), q(1, 0)[:2] + (5.5,), q(1, 1), q(0, 1)], DARKWOOD))
    p.box(-0.95, 0, 6.2, 0.62, 0.36, 0.42, PALE, side=shadow(PALE, 0.2), marks=[(p.front(-0.95, 0.10, -0.33, 0.13, 6.2), DARKWOOD), (p.front(-0.95, 0.23, -0.33, 0.26, 6.2), DARKWOOD)])
    p.leaves(-0.64, 0.52, 6.35, 0.62, 0.36, 46, ("#5f9069", "#8fb35c", "#c3d67c"), (0.16, 0.28))
    p.pot(-1.62, 6.7, 0.42, 0.42, "#7f8fb0", 84, ("#4f8568", "#7fae62", "#a9c96c"))

    # a wire with small lanterns, from the house to a pole
    qx, qz = 4.35, 7.4
    p.box(qx, 0, qz, 0.12, 6.4, 0.12, "#a0918f")
    p.box(qx - 0.4, 5.7, qz - 0.02, 0.9, 0.09, 0.09, "#857a82")
    a, b, sag = (-1.6, 5.35, hz - 0.85), (qx, 5.35, qz), 0.75
    p.wire(a, b, sag, 0.022, "#5d6386")
    p.wire((-5.2, 5.9, hz - 0.85), a, 0.25, 0.022, "#5d6386")                     # it goes on, for a camera that turns
    for i in range(1, 7):
        k = i / 7
        x, y, z = (a[c] + (b[c] - a[c]) * k - (4 * sag * k * (1 - k) if c == 1 else 0) for c in range(3))
        p.lantern(x, y - 0.12, z, 0.12, 0.27, (CORAL, CREAM, BUTTER)[i % 3], INK, lamp=0, on=on)

    # out of the picture: a wall and branches in blossom throw the large shadows
    low = {"dawn": 0.62, "noon": 1.3}.get(p.light.name, 1.0)
    if p.light.sun[0] > 0:
        p.add(([(-9, 0, 2.4), (-3.2, 0, 2.4), (-3.2, 3.6 * low, 2.4), (-4.4, 4.7 * low, 2.4), (-9, 4.7 * low, 2.4)], INK), takes=False, seen=False)
    x, y, z = {"noon": (1.6, 3.6, 0.2), "afternoon": (6.6, 2.6, 0.9)}.get(p.light.name, (-1.6, 3.1, -0.4))
    p.bough(x, y, z, 3.4, 1.9)
    if p.light.sun[0] < 0:
        p.bough(7.6, 4.2, 4.6, 3.2, 2.4)
    # petals on the ground
    petals = [([(x + math.cos(t + k * math.tau / 4) * (0.035 if k % 2 else 0.055), 0.004, z + math.sin(t + k * math.tau / 4) * (0.035 if k % 2 else 0.055)) for k in range(4)], r.choice(BLOSSOM[1:])) for x, z, t in ((r.uniform(-2, 5.5), r.uniform(2.3, 8.6), r.uniform(0, 6)) for _ in range(90))]
    p.add(*petals, casts=False)
    p.clouds = [([(150, 330, 95), (270, 260, 130), (400, 330, 105), (520, 360, 70)], 390), ([(860, 120, 70), (960, 85, 90), (1050, 130, 66)], 170), ([(-250, 520, 90), (-150, 480, 120), (-40, 540, 80)], 580), ([(1290, 400, 130), (1420, 460, 150)], 560)]
    return p
