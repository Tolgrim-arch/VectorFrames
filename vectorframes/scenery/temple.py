"""A temple with its pagoda, a red bridge that leads to the gates of a shrine, and the fair of a festival at its foot. Own design."""

from __future__ import annotations

import math

from vectorframes.colour import mix, shadow
from vectorframes.places import Light, Place, ring

WOOD, DARK, PALE, CREAM, STONE = "#c58a5c", "#80594e", "#e0bd8c", "#fbf0d8", "#d3c7b8"
CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, RED = "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#d8604a"
ROOF = "#7486a8"
BLOSSOM = ("#d88a9c", "#efb0b8", "#fbd6d2")
GREENS = ("#6f9f78", "#8dba74", "#b9d27a")
MAPLE = ("#c9603f", "#e58a4a", "#f2b562")


def paving(p: Place, a: float, b: float, g: float, i: float, w: float = 0.95, d: float = 0.62, color: str = STONE, y: float = 0.0) -> list:
    """Slabs of stone in rows that do not match."""
    r, out, z = p.r, [], g
    while z < i:
        x, deep = a - r.uniform(0, w), d * r.uniform(0.85, 1.2)
        while x < b:
            n = w * r.uniform(0.8, 1.35)
            if x + n > a:
                out.append((p.wobble(p.lay(max(a, x), z, min(b, x + n - 0.025), min(i, z + deep - 0.025), y), 0.008), mix(color, r.choice(("#ffffff", "#e79a62", "#7c8fb8")), r.uniform(0.03, 0.17))))
            x += n
        z += deep
    return out


def petals(p: Place, n: int, a: float, b: float, g: float, i: float, y: float = 0.004, colors: tuple[str, ...] = BLOSSOM[1:]) -> None:
    r = p.r
    p.add(*(([(x + math.cos(t + k * math.tau / 4) * (0.035 if k % 2 else 0.055), y, z + math.sin(t + k * math.tau / 4) * (0.035 if k % 2 else 0.055)) for k in range(4)], r.choice(colors)) for x, z, t in ((r.uniform(a, b), r.uniform(g, i), r.uniform(0, 6)) for _ in range(n))), casts=False)


def trunk(p: Place, x: float, z: float, h: float, w: float, color: str = "#84605a", y: float = 0.0, lean: float = 0.0) -> None:
    p.add(([(x - w / 2, y, z), (x + w / 2, y, z), (x + w * 0.3 + lean, y + h * 0.5, z), (x + w * 1.5 + lean, y + h, z), (x + w * 1.1 + lean, y + h * 1.02, z), (x + lean, y + h * 0.7, z), (x - w * 1.2 + lean, y + h * 1.05, z), (x - w * 1.5 + lean, y + h, z), (x - w * 0.28 + lean, y + h * 0.5, z)], color))


def hall(p: Place, w: float, d: float, h: float, wall: str = CREAM, post: str = RED, bays: int = 5, base: float = 0.0, doors: bool = True) -> None:
    """The body of a temple around the origin of `p.at`: red posts, white walls, doors of lattice in the middle, and a rail."""
    marks, step = [], w / bays
    for i in range(bays):
        a, b = -w / 2 + i * step + 0.12, -w / 2 + (i + 1) * step - 0.12
        middle = abs(i - (bays - 1) / 2) < (1.1 if bays > 3 else 0.6)
        if middle and doors:
            marks += [(p.front(a, base, b, base + h * 0.72, 0), DARK), *((p.front(a + 0.06 + (b - a - 0.12) * k / 2, base + 0.3, a + 0.02 + (b - a - 0.12) * (k + 1) / 2, base + h * 0.68, 0), p.glow("#e9d9b4", "#ffd48a")) for k in range(2))]
            marks += [(p.front(a + 0.06 + (b - a - 0.12) * k / 8, base + 0.3, a + 0.085 + (b - a - 0.12) * k / 8, base + h * 0.68, 0), DARK) for k in range(1, 8)] + [(p.front(a, base + 0.3 + k * 0.28, b, base + 0.325 + k * 0.28, 0), DARK) for k in range(1, int(h * 0.38 / 0.28) + 1)]
        else:
            marks += [(p.front(a + 0.15, base + h * 0.3, b - 0.15, base + h * 0.66, 0), "#5f8f86"), *((p.front(a + 0.15 + k * 0.1, base + h * 0.3, a + 0.19 + k * 0.1, base + h * 0.66, 0), "#8fbcae") for k in range(1, int((b - a - 0.3) / 0.1)))]
    marks += [(p.front(-w / 2, base + h * 0.74, w / 2, base + h * 0.79, 0), post), (p.front(-w / 2, base + h * 0.9, w / 2, base + h, 0), post), (p.front(-w / 2, base + 0.12, w / 2, base + 0.2, 0), post)]
    p.box(-w / 2, base, 0, w, h, d, wall, side=shadow(wall, 0.08), marks=marks)
    for i in range(bays + 1):
        x = -w / 2 + i * step
        p.box(x - 0.09, base, -0.1, 0.18, h, 0.12, post, side=shadow(post, 0.15))
        p.box(x - 0.24, base + h - 0.16, -0.24, 0.48, 0.13, 0.3, mix(post, BUTTER, 0.25))


def temple(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=1130, eye=1.6, turn=3, lens=1.0, focus=(0.0, 3.0, 12), seed=31)
    p.spots = {"path": (0.1, 4.9), "steps": (-1.6, 8.3), "lantern": (0.85, 5.8)}
    r = p.r
    gravel = "#ddd0b8"
    p.add((p.lay(-30, 0.4, 30, 60), gravel), marks=[*paving(p, -2.6, 0.7, 0.5, 10.8), (p.lay(-2.78, 0.4, -2.6, 10.8), shadow(STONE, 0.2)), (p.lay(0.7, 0.4, 0.88, 10.8), shadow(STONE, 0.2)), *p.dabs(110, -7, 6, 1.5, 11, gravel)], casts=False)
    p.crown(-9.5, 4.5, 30, 14, 9, GREENS, 5, takes=False, casts=False, far=0.2)
    p.crown(5.5, 4.0, 29, 14, 9, GREENS, 9, takes=False, casts=False, far=0.2)
    p.crown(14.0, 5.0, 31, 12, 10, GREENS, 14, takes=False, casts=False, far=0.2)

    # the hall, on its terrace with steps
    cx, cz, up = -1.6, 14.2, 1.05
    p.box(cx - 5.2, 0, cz - 2.4, 10.4, up, 8, "#cfc4b6", top="#e3d9c9", side="#bfb4a7", marks=[(p.wobble(p.front(cx - 5.2 + (i % 13) * 0.82 - (i // 13 % 2) * 0.4, (i // 13) * 0.36, cx - 5.2 + (i % 13) * 0.82 + 0.79 - (i // 13 % 2) * 0.4, (i // 13) * 0.36 + 0.33, cz - 2.4), 0.012), mix("#cfc4b6", r.choice(("#ffffff", "#a59a94")), r.uniform(0.05, 0.25))) for i in range(39)])
    for k in range(6):
        p.box(cx - 1.6, 0, cz - 2.4 - 0.3 * (6 - k), 3.2, up * (k + 1) / 6.5, 0.3, "#d8cdbf", top="#eee4d3", side="#c4b9ab")
    for x in (cx - 1.85, cx + 1.6):
        p.add(([(x, 0, cz - 4.3), (x + 0.25, 0, cz - 4.3), (x + 0.25, up + 0.12, cz - 2.4), (x, up + 0.12, cz - 2.4)], "#e6dccb"))
    for x0, x1 in ((cx - 5.1, cx - 1.9), (cx + 1.9, cx + 5.1)):
        with p.at((x0 + x1) / 2, cz - 2.3, y=up):
            p.railing(0, 0, x1 - x0, 0.62, RED, 0.8, 2, 0.08)
    with p.at(cx, cz - 0.2, y=up):
        hall(p, 7.6, 5.0, 3.0)
        p.pagoda_roof(0, 0, 7.6, 5.0, 1.0, 1.35, ROOF, y=3.0, lift=0.42, top=0.62, cols=26, rows=5)
        p.box(-4.0, 3.9, 0.55, 8.0, 1.05, 3.9, CREAM, marks=[(p.front(-4.0, 3.9 + 0.7, 4.0, 4.0 + 0.95, 0.55), RED), *((p.front(-4.0 + i * 1.0, 3.9, -3.9 + i * 1.0, 5, 0.55), RED) for i in range(9))])
        p.pagoda_roof(0, 0.55, 8.0, 3.9, 2.1, 1.5, ROOF, y=4.95, lift=0.55, top=0.5, cols=28, rows=8)
        p.box(-2.55, 7.0, 2.2, 5.1, 0.32, 0.5, mix(ROOF, "#ffffff", 0.3))
        for x in (-2.75, 2.45):
            p.box(x, 6.95, 2.15, 0.3, 0.72, 0.6, mix(ROOF, INK, 0.3), top=BUTTER)
        # the bell rope, the box for coins, the name
        p.box(-0.75, 2.1, -0.45, 1.5, 0.62, 0.1, INK, marks=[(p.front(-0.69, 2.16, 0.69, 2.66, -0.45), "#5c5676"), *p.write("桜野寺", 0, 2.25, -0.45, 0.36, BUTTER, wide=1.2)])
        p.box(-0.75, 0, -1.5, 1.5, 0.55, 0.6, WOOD, top=DARK, marks=[(p.front(-0.75 + 0.15 * i, 0, -0.74 + 0.15 * i, 0.55, -1.5), DARK) for i in range(10)])
        for x in (-2.35, 2.35):
            p.lantern(x, 2.6, -0.75, 0.3, 0.8, CORAL, INK, lamp=0.9 if x < 0 else 0, reach=4.6)

    # the pagoda, behind on the right
    with p.at(7.6, 25.0, turn=12):
        w, y = 4.2, 0.0
        for k in range(5):
            h = 2.3 if k == 0 else 1.55
            with p.at(0, (4.2 - w) / 2, y=y):
                hall(p, w, w, h, bays=3, doors=k == 0)
                p.pagoda_roof(0, 0, w, w, 0.75, 1.15, ROOF, y=h, lift=0.36, top=0.55 if k < 4 else 0.08, cols=16, rows=4)
            y += h + (0.72 if k < 4 else 0.9)
            w *= 0.88
        p.box(-0.07, y - 0.2, 2.03, 0.14, 2.7, 0.14, BUTTER)
        for j in range(6):
            p.drum(0, y + 0.35 + j * 0.27, 2.1, 0.3 - j * 0.03, 0.08, BUTTER, n=12)

    # lanterns of stone along the path, a tree in blossom, an incense burner
    p.stone_lantern(1.45, 6.6, 1.65)
    p.stone_lantern(-3.35, 6.6, 1.65, lit=False)
    p.stone_lantern(1.45, 9.6, 1.65, lit=False)
    p.stone_lantern(-3.35, 9.6, 1.65, lit=False)
    trunk(p, -5.0, 9.4, 3.4, 0.42)
    p.crown(-5.1, 4.7, 9.5, 4.8, 3.2, BLOSSOM, 21, lumps=12, casts=False)
    p.crown(-4.6, 4.1, 9.1, 3.2, 2.1, BLOSSOM, 4, lumps=9)
    p.leaves(-4.4, 3.6, 9.0, 3.6, 1.6, 90, BLOSSOM, (0.12, 0.22), casts=False)
    p.crown(5.2, 2.0, 17.0, 4.2, 3.0, BLOSSOM, 8, lumps=10)
    p.crown(9.5, 2.4, 18.0, 5.0, 3.8, GREENS, 9, lumps=10)
    for x, z, w in ((4.0, 9.6, 1.9), (-5.2, 8.4, 2.4)):
        p.crown(x, 0.35, z, w, 0.9, ("#5f9069", "#86b266", "#b4cf72"), 5, lumps=8)
    p.drum(-1.2, 0, 9.0, 0.32, 0.18, "#8b8fa0", n=14)
    p.drum(-1.2, 0.18, 9.0, 0.3, 0.5, "#9aa0b2", top="#e9dcc0", r2=0.48, n=16, bands=((0.85, 1.0, "#7f8398"),))
    p.steam(-1.2, 8.9, 1.3, 0.09, y=0.72)
    p.flag(2.55, 7.6, "桜まつり", 2.0, 0.5, "#e98f8a")

    p.lamp(cx, up + 2.4, cz - 1.0, "#ffcf8a", reach=6.0, power=1.0, aim=(0, -0.8, -0.6))
    p.lamp(7.4, 2.2, 23.0, "#ffcf8a", reach=6.0, power=0.9, aim=(0, 0.2, 1), shadows=False)
    petals(p, 110, -4, 3.5, 2.2, 10)
    x, y, z = {"noon": (-2.0, 3.8, 0.2), "afternoon": (3.6, 2.6, 1.0), "dawn": (-4.2, 2.2, 0.0)}.get(p.light.name, (-3.7, 3.4, 0.0))
    p.bough(x, y, z, 3.6, 2.1)
    p.clouds = [([(150, 230, 95), (270, 160, 130), (400, 230, 105), (520, 260, 70)], 290), ([(-40, 520, 80), (60, 470, 100), (170, 530, 76)], 590), ([(-250, 520, 90), (-150, 480, 120), (-40, 540, 80)], 580), ([(1290, 400, 130), (1420, 460, 150)], 560)]
    return p


def temple_bridge(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=1010, eye=1.75, turn=3, lens=1.0, focus=(0, 1.6, 8), seed=17)
    rise = 0.95                                                                 # the bridge goes up to the middle and down again
    z0, z1, w = 2.6, 12.4, 1.45

    def deck(z: float) -> float:
        u = (z - z0) / (z1 - z0)
        return rise * 4 * u * (1 - u) if 0 < u < 1 else 0.0

    p.spots = {"bridge": (0.35, 5.6, round(deck(5.6), 2)), "rail": (-0.75, 6.6, round(deck(6.6), 2)), "front": (0.1, 3.4, round(deck(3.4), 2))}
    r = p.r
    # the water, the banks
    water = "#8cc3cb"
    glints = [(p.wobble(p.lay(x := r.uniform(-9, 9), z := r.uniform(3, 12), x + r.uniform(0.5, 1.8), z + 0.05, -1.0), 0.01), mix(water, r.choice(("#ffffff", "#ffffff", "#4f86a8", BLOSSOM[1])), r.uniform(0.2, 0.55))) for _ in range(120)]
    p.add((p.lay(-30, 2.9, 30, 12.2, -1.0), water), marks=glints, casts=False)
    p.add((p.lay(-30, 0.2, 30, 2.9, 0), "#d9c9ae"), marks=[*paving(p, -1.5, 1.5, 0.3, 2.62), *p.dabs(30, -5, 5, 0.6, 2.8, "#d9c9ae")], casts=False)
    p.add((p.lay(-30, 12.2, 30, 60, 0), "#b3c088"), marks=[*paving(p, -1.7, 1.7, 12.3, 34), *p.dabs(80, -9, 9, 12.4, 22, "#b3c088")], casts=False)
    p.add((p.front(-30, -1.0, 30, 0, 12.2), "#b9ad9e"), marks=[(p.wobble(p.front(-14 + (i % 28) + (i // 28) * 0.5, -1 + (i // 28) * 0.5, -13.06 + (i % 28) + (i // 28) * 0.5, -0.54 + (i // 28) * 0.5, 12.2), 0.02), mix("#c4b8a8", r.choice(("#ffffff", "#8f8a90")), r.uniform(0.05, 0.25))) for i in range(56)])
    for k in range(9):
        x, z = r.uniform(-6, 6), r.choice((3.05, 11.9))
        p.crown(x if abs(x) > 2 else x + 4, -0.82, z, 0.9, 0.55, ("#8d8a92", "#aaa4a4", "#c9c0b8"), 30 + k, lumps=6)

    # the bridge: boards that follow its bow, two rails with their posts
    n = 44
    for k in range(n):
        a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        c = mix("#cf9a6c", r.choice(("#f3cf9c", "#8f5b45", "#d49b6a", "#a7705a")), r.uniform(0.08, 0.36))
        p.add(([(-w, deck(a), a), (w, deck(a), a), (w, deck(b), b - 0.015), (-w, deck(b), b - 0.015)], c))
        for x in (-w, w):
            p.add(([(x, deck(a) - 0.24, a), (x, deck(b) - 0.24, b), (x, deck(b) + 0.03, b), (x, deck(a) + 0.03, a)], shadow(RED, 0.1)))
    p.add(*(([(-w, deck(a) - 0.05, a), (w, deck(a) - 0.05, a), (w, deck(b) - 0.05, b), (-w, deck(b) - 0.05, b)], DARK) for a, b in ((z0 + (z1 - z0) * k / 12, z0 + (z1 - z0) * (k + 1) / 12) for k in range(12))), casts=False)
    m = 24
    for x in (-w, w):
        for lo, hi, t in ((0.86, 0.98, 0.07), (0.48, 0.56, 0.045), (0.14, 0.2, 0.045)):
            for k in range(m):
                a, b = z0 + (z1 - z0) * k / m, z0 + (z1 - z0) * (k + 1) / m
                ya, yb = deck(a), deck(b)
                for xx in (x - t, x + t):
                    p.add(([(xx, ya + lo, a), (xx, yb + lo, b), (xx, yb + hi, b), (xx, ya + hi, a)], RED))
                p.add(([(x - t, ya + hi, a), (x + t, ya + hi, a), (x + t, yb + hi, b), (x - t, yb + hi, b)], mix(RED, "#ffffff", 0.22)))
        for k in range(8):
            z = z0 + 0.1 + (z1 - z0 - 0.2) * k / 7
            y, t = deck(z), 0.1 if k in (0, 7) else 0.075
            tall = 1.35 if k in (0, 7) else 1.08
            p.box(x - t, y - 0.3, z - t, 2 * t, tall + 0.3, 2 * t, RED, side=shadow(RED, 0.14))
            p.drum(x, y + tall, z, t * 1.05, 0.07, INK, r2=t * 1.35, n=10)
            p.drum(x, y + tall + 0.07, z, t * 1.35, 0.2, INK, r2=0.01, n=10)

    # the gates: a large one, and a path of them that goes up into the wood
    for k in range(9):
        z = 13.6 + k * 1.75
        with p.at(0, z, y=0.0 if k < 2 else (k - 1) * 0.16):
            p.torii(0, 0, 3.9 if k == 0 else 3.0, 4.6 if k == 0 else 3.5, plate="桜野" if k == 0 else "")
        if k >= 1:
            p.box(-1.6, 0, z + 0.6, 3.2, k * 0.16, 1.75, "#cfc4b6", top="#e0d5c4")
    p.stone_lantern(-2.75, 13.0, 1.6)
    p.stone_lantern(2.75, 13.0, 1.6)
    # the wood: dark behind, trees in blossom at the sides and over the head
    for x, z, w_, h, s in ((-6, 32, 15, 13, 3), (6, 33, 16, 14, 8), (0, 36, 14, 12, 12), (-14, 30, 12, 12, 15), (14, 30, 12, 12, 18)):
        p.crown(x, 5, z, w_, h, ("#5d8a72", "#7dab74", "#a5c57c"), s, takes=False, casts=False, far=0.12)
    for x, z, s in ((-4.7, 15.2, 1), (4.9, 15.8, 2), (-5.8, 20, 5), (5.9, 21, 6)):
        trunk(p, x, z, 4.0, 0.5, lean=0.4 * (1 if x < 0 else -1))
        p.crown(x * 0.96, 5.4, z + 0.1, 6.0, 4.2, BLOSSOM, s, lumps=12, casts=False)
        p.crown(x * 0.82, 4.8, z - 0.4, 4.2, 2.6, BLOSSOM, s + 30, lumps=10)
        p.leaves(x * 0.8, 4.3, z - 0.5, 4.8, 2.4, 120, BLOSSOM, (0.14, 0.28), casts=False)
    for x in (-1, 1):                                                           # branches that enter by the corners
        p.add(([(x * 4.4, 4.9, 6.2), (x * 1.5, 4.35, 6.2), (x * 1.5, 4.4, 6.2), (x * 4.4, 5.1, 6.2)], "#84605a"), casts=False)
        p.crown(x * 3.1, 4.95, 6.3, 2.5, 1.35, BLOSSOM, 11 + x, lumps=11, casts=False)
        p.leaves(x * 2.6, 4.45, 6.1, 2.6, 1.15, 90, BLOSSOM, (0.09, 0.18), casts=False)
    for x in (-2.6, 2.7, 4.2, -4.4):
        p.crown(x, 0.25, 12.9, 1.5, 0.8, ("#5f9069", "#86b266", "#b4cf72"), int(x * 10), lumps=8)
    petals(p, 60, -1.4, 1.4, 0.6, 2.5)
    for _ in range(4):
        z = r.uniform(3, 9)
        petals(p, 7, -1.3, 1.3, z, z + 0.2, deck(z + 0.1) + 0.012)
    petals(p, 90, -7, 7, 3.2, 12, -0.995)
    p.lamp(0.3, 4.0, 4.6, "#ffcf9a", reach=7.0, power=0.8, aim=(0, -0.75, 0.65), shadows=False)
    p.lamp(-0.0, 3.2, 13.2, "#ffc98a", reach=5.6, power=0.9, aim=(0, -0.8, -0.6), shadows=False)
    p.lamp(0, 3.4, 17.0, "#ffb878", reach=6.0, power=1.0, aim=(0, -0.6, 0.6), shadows=False)
    x, y, z = {"noon": (-1.2, 3.6, 0.4), "afternoon": (4.2, 3.2, 1.0), "dawn": (-4.2, 2.6, 0.4)}.get(p.light.name, (-3.4, 3.7, -0.4))
    p.bough(x, y, z, 3.2, 1.9)
    p.clouds = [([(420, 180, 80), (520, 130, 100), (640, 190, 84)], 240), ([(-40, 520, 80), (60, 470, 100), (170, 530, 76)], 590), ([(-250, 520, 90), (-150, 480, 120), (-40, 540, 80)], 580), ([(1290, 400, 130), (1420, 460, 150)], 560)]
    return p


def booth(p: Place, w: float, color: str, word: str, stuff: str, other: str = CREAM, on: float = 1.0) -> None:
    """A stall of a fair around the origin of `p.at`: a counter full of things, a striped canvas with its word, posts."""
    r = p.r
    deep, top = 1.5, 2.15
    warm = lambda c: p.glow(c, mix(c, "#ffd58a", 0.28), on)
    for x in (-w / 2, w / 2 - 0.06):
        for z in (0.0, deep - 0.06):
            p.box(x, 0, z, 0.06, 2.75, 0.06, PALE)
    cloth = [(p.front(-w / 2 + i * w / 7, 0.05, -w / 2 + (i + 1) * w / 7, 0.85, 0.05), color) for i in range(0, 7, 2)]
    p.box(-w / 2 + 0.03, 0.05, 0.05, w - 0.06, 0.8, 0.8, other, marks=cloth, side=other)
    p.box(-w / 2 - 0.05, 0.85, -0.06, w + 0.1, 0.05, 0.95, PALE, top="#efd6ac")
    back = p.glow("#e9d2a8", "#f3bd74", on)
    p.add((p.front(-w / 2, 0.0, w / 2, 2.6, deep), back), casts=False)
    for y in (1.35, 1.85):
        p.box(-w / 2 + 0.1, y, deep - 0.22, w - 0.2, 0.03, 0.2, WOOD)
    if stuff == "masks":
        for j in range(2):
            for i in range(6):
                x, y, c = -w / 2 + 0.28 + i * (w - 0.56) / 5, 1.55 + j * 0.42, warm((CREAM, CORAL, BUTTER, "#7f9fc9", LEAF, "#d98a9a")[(i * 5 + j * 3) % 6])
                z = deep - 0.24
                ears = [([(x + s * 0.13, y + 0.05, z), (x + s * 0.11, y + 0.24, z), (x + s * 0.02, y + 0.13, z)], c) for s in (-1, 1)] if i % 2 == 0 else []
                p.add(*ears, (ring(x, y, z, 0.15, 18, 0.95), c), marks=[(ring(x - 0.055, y + 0.02, z, 0.022, 10), INK), (ring(x + 0.055, y + 0.02, z, 0.022, 10), INK), (ring(x, y - 0.05, z, 0.03, 10, 0.6), CORAL if c != CORAL else CREAM), (ring(x - 0.1, y - 0.03, z, 0.022, 10), "#f3b0a4"), (ring(x + 0.1, y - 0.03, z, 0.022, 10), "#f3b0a4")], casts=False)
    elif stuff == "fish":
        p.box(-w / 2 + 0.2, 0.9, 0.05, w - 0.4, 0.16, 0.66, "#7fb8d8", top="#a9dbe6")
        for _ in range(16):
            x, z, a = r.uniform(-w / 2 + 0.35, w / 2 - 0.35), r.uniform(0.15, 0.6), r.uniform(0, 6)
            c = r.choice((CORAL, CORAL, "#f0935c", CREAM, INK))
            q = lambda u, v, x=x, z=z, a=a: (x + (u * math.cos(a) - v * math.sin(a)), 1.063, z + (u * math.sin(a) + v * math.cos(a)))
            p.add(([q(0.07, 0), q(0.02, 0.028), q(-0.04, 0.012), q(-0.085, 0.04), q(-0.085, -0.04), q(-0.04, -0.012), q(0.02, -0.028)], c), casts=False)
        p.goods(-w / 2 + 0.2, w / 2 - 0.2, 1.38, 0.34, deep - 0.12, "bags", ("#a9dbe6", "#c5e6ea", "#9ccfe0"), on=on)
        p.goods(-w / 2 + 0.2, w / 2 - 0.2, 1.88, 0.3, deep - 0.12, "bags", (CORAL, BUTTER, "#d98a9a", TEAL), on=on)
    elif stuff == "sweets":
        for i in range(7):
            x = -w / 2 + 0.25 + i * (w - 0.5) / 6
            p.box(x - 0.008, 0.9, 0.22, 0.016, 0.24, 0.016, PALE)
            p.drum(x, 1.08, 0.23, 0.05, 0.13, (CORAL, "#c9546a")[i % 2], r2=0.06, n=10, top="#f3a08c")
        for i in range(4):
            p.crown(-w / 2 + 0.35 + i * (w - 0.7) / 3, 1.72, deep - 0.3, 0.46, 0.5, tuple(map(warm, (("#e9a3b4", "#f7c9d3", "#fde6ea"), ("#a9cfe0", "#cfe6ee", "#eef7f8"))[i % 2])), i + 3, lumps=8)
    else:
        p.box(-w / 2 + 0.25, 0.9, 0.1, w * 0.5, 0.09, 0.55, INK, top="#6b6a7c")
        for i in range(5):
            for j in range(3):
                p.drum(-w / 2 + 0.4 + i * w * 0.09, 0.985, 0.2 + j * 0.16, 0.055, 0.05, "#d99a5c", top="#b8703f", r2=0.05, n=10, casts=False)
        p.steam(-w / 2 + 0.7, 0.3, 0.7, 0.06, y=1.05)
        p.goods(0.25, w / 2 - 0.1, 0.9, 0.3, 0.3, "bottles", (CORAL, BUTTER, "#7d3f44"), on=on)
        p.goods(-w / 2 + 0.2, w / 2 - 0.2, 1.38, 0.34, deep - 0.12, "boxes", on=on)
        p.goods(-w / 2 + 0.2, w / 2 - 0.2, 1.88, 0.3, deep - 0.12, "cups", (CORAL, CREAM, INDIGO), on=on)
    # the canvas: a slope, a wide band with the word, a hem
    y1 = 2.95
    p.add(([(-w / 2 - 0.15, top + 0.42, -0.55), (w / 2 + 0.15, top + 0.42, -0.55), (w / 2 + 0.15, y1, deep), (-w / 2 - 0.15, y1, deep)], other), marks=[([(x := -w / 2 - 0.15 + i * (w + 0.3) / 9, top + 0.42, -0.55), (x + (w + 0.3) / 9, top + 0.42, -0.55), (x + (w + 0.3) / 9, y1, deep), (x, y1, deep)], color) for i in range(0, 9, 2)])
    c, i_ = p.glow(color, mix(color, "#ffc878", 0.42), on), p.glow(CREAM, "#fff3cf", on)
    p.add((p.front(-w / 2 - 0.15, top - 0.08, w / 2 + 0.15, top + 0.42, -0.55), c), marks=[(p.front(-w / 2 - 0.15, top + 0.36, w / 2 + 0.15, top + 0.42, -0.55), i_), *p.write(word, 0, top + 0.02, -0.55, 0.36, i_, wide=w * 0.85)])
    k = 9
    st = (w + 0.3) / k
    p.add(*(([(-w / 2 - 0.15 + i * st, top - 0.08, -0.55), (-w / 2 - 0.15 + (i + 1) * st, top - 0.08, -0.55), (-w / 2 - 0.15 + (i + 0.85) * st, top - 0.2, -0.55), (-w / 2 - 0.15 + (i + 0.15) * st, top - 0.2, -0.55)], i_ if i % 2 else c) for i in range(k)))


def festival(light: str | Light = "night") -> Place:
    p = Place(light, horizon=1050, eye=1.6, turn=2, lens=1.04, focus=(0, 1.9, 8), seed=44)
    p.spots = {"street": (0.25, 4.8), "left": (-0.9, 5.7), "right": (1.15, 6.3)}
    dawn = p.light.name == "dawn"
    on = 0 if dawn else 1
    p.add((p.lay(-30, 0.4, 30, 60), "#cdbda6"), marks=[*paving(p, -2.3, 2.3, 0.5, 26, 1.0, 0.7), *p.dabs(60, -4, 4, 1.5, 12, "#cdbda6")], casts=False)
    stalls = [(-2.15, 7.0, 66, 2.7, CORAL, "たこ焼き", "grill"), (-2.35, 10.2, 70, 2.7, INDIGO, "お面", "masks"), (-2.4, 13.5, 78, 2.7, TEAL, "かき氷", "sweets"), (-2.4, 16.8, 84, 2.7, CORAL, "焼きそば", "grill"),
              (2.15, 6.3, -66, 2.7, TEAL, "金魚", "fish"), (2.35, 9.5, -70, 2.7, "#d9849a", "わたあめ", "sweets"), (2.4, 12.8, -78, 2.7, BUTTER, "だんご", "grill"), (2.4, 16.1, -84, 2.7, INDIGO, "お面", "masks")]
    for x, z, t, w, c, word, stuff in stalls:
        with p.at(x, z, turn=-t):
            booth(p, w, c, word, stuff, on=on)
    # at the end: steps, the gate and the roof of the shrine
    for k in range(7):
        p.box(-2.6, 0, 22 + k * 0.4, 5.2, 0.2 * (k + 1), 0.4, "#cfc4b6", top="#e3d9c9")
    p.box(-14, 0, 22.4, 11.4, 1.4, 8, "#b9ad9e", top="#8fb068")
    p.box(2.6, 0, 22.4, 11.4, 1.4, 8, "#b9ad9e", top="#8fb068")
    with p.at(0, 24.9, y=1.4):
        p.torii(0, 0, 4.4, 5.0, plate="桜野")
    with p.at(0, 31, y=1.4):
        hall(p, 7.4, 4, 2.6)
        p.pagoda_roof(0, 0, 7.4, 4, 2.4, 1.4, ROOF, y=2.6, lift=0.5, top=0.5, cols=22, rows=6)
    for x, z, w, h, s in ((-7.5, 27, 9, 9, 3), (7.8, 28, 9, 9, 8), (-13, 34, 14, 13, 12), (13, 34, 14, 13, 16)):
        p.crown(x, 5.2, z, w, h, GREENS, s, takes=False, casts=False, far=0.12)
    # lanterns: three wires across the street, and one along each side
    colors = (CORAL, "#f0a35c", CREAM)
    for j, z in enumerate((5.0, 7.8, 11.0, 14.6)):
        a, b, sag = (-3.2, 4.1, z), (3.2, 4.1, z), 0.5
        p.wire(a, b, sag, 0.02, "#5d6386")
        for i in range(1, 8):
            k = i / 8
            p.lantern(a[0] + (b[0] - a[0]) * k, 4.02 - 4 * sag * k * (1 - k), z, 0.17, 0.4, colors[(i + j) % 3], INK, lamp=0, on=on)
    for x in (-2.75, 2.75):
        for z in (5.0, 7.8, 11.0, 14.6):
            p.box(x * 1.17 - 0.05, 0, z, 0.1, 4.5, 0.1, PALE)
    p.flag(-1.35, 7.9, "夏まつり", 1.9, 0.42, INDIGO)
    p.bin(1.35, 7.6, TEAL, 0.7, 0.36)
    for x, z, c, b, hair, bag, k in ((-0.75, 11.5, INDIGO, "#7f8fc0", INK, "", False), (-0.25, 11.7, "#d98a9a", "#d98a9a", "#5b3a34", "", True), (0.8, 14.5, TEAL, INK, "#5b3a34", CORAL, False), (-0.6, 17.0, BUTTER, INDIGO, INK, "", False), (0.45, 18.5, CORAL, "#d98a9a", INK, "", True)):
        p.person(x, z, 1.62, c, b, hair, bag=bag, skirt=k, step=0.05)
    # light: the counters warm the street
    if on:
        for x, z, a in ((-1.9, 7.4, 1), (1.9, 6.6, -1), (-1.9, 11.4, 1), (1.9, 10.6, -1)):
            p.lamp(x, 2.0, z, "#ffbf74", reach=4.4, power=1.0, aim=(a * 0.7, -0.8, -0.1), shadows=z < 9)
        p.lamp(0, 3.7, 5.6, "#ffb670", reach=5.4, power=0.8, shadows=True)
    p.lamp(0, 5.0, 27.5, "#ffc98a", reach=7.0, power=1.0, aim=(0, -0.3, 1), shadows=False)
    x, y, z = {"noon": (-1.4, 3.4, 0.2), "afternoon": (4.4, 2.8, 0.8), "dawn": (-4.4, 2.2, 0.2)}.get(p.light.name, (-3.3, 3.3, -0.3))
    p.bough(x, y, z, 3.0, 1.8)
    p.clouds = [([(560, 230, 95), (690, 160, 120), (810, 230, 100)], 290), ([(60, 420, 60), (140, 390, 76), (230, 430, 56)], 460), ([(-250, 520, 90), (-150, 480, 120), (-40, 540, 80)], 580), ([(1290, 400, 130), (1420, 460, 150)], 560)]
    return p
