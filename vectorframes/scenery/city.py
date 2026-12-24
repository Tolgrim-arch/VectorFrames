"""The city: the great crossing under the screens, a narrow street of bars with the tower at its end, a quiet neighbourhood of houses and wires, and an old street with its pagoda. Own design: every sign is an invented shop."""

from __future__ import annotations

import math

from vectorframes.colour import mix, shadow
from vectorframes.places import Light, Place, ring
from vectorframes.scenery.temple import BLOSSOM, GREENS, ROOF, hall, paving, petals, trunk

WOOD, DARK, PALE, CREAM, PLASTER = "#c58a5c", "#80594e", "#e0bd8c", "#fbf0d8", "#f0ddb9"
CORAL, TEAL, BUTTER, INDIGO, LEAF, INK, LILAC, PINK = "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#8fb35c", "#4b4a63", "#9a86b8", "#e08fa3"
ROAD = "#a9a7b2"


def crossing(p: Place, z0: float, z1: float, a: float, b: float, y: float = 0.0, wide: float = 0.5, color: str = "#f6eedd") -> list:
    """The white stripes of a crossing that one walks away from the viewer: bars that lie from left to right."""
    n = int((z1 - z0) / (2 * wide))
    return [(p.wobble(p.lay(a, z0 + k * 2 * wide, b, z0 + k * 2 * wide + wide, y), 0.01), mix(color, "#cbb9a4", p.r.uniform(0.0, 0.2))) for k in range(n + 1)]


def shibuya(light: str | Light = "night") -> Place:
    p = Place(light, horizon=1130, eye=1.65, turn=-3, lens=0.92, focus=(0, 4, 14), seed=52)
    p.spots = {"crossing": (0.15, 4.8), "left": (-1.15, 5.6), "right": (1.35, 6.4)}
    r = p.r
    marks = crossing(p, 3.4, 13.4, -2.5, 2.9, wide=0.42)
    slant = lambda q: [(x * 0.82 + 6.0, y, 8.5 + (z - 8.5) * 0.55 + x * 0.5) for x, y, z in q]
    other = [(slant(q), c) for q, c in crossing(p, 1.0, 17.0, -7.5, -3.6, wide=0.42)]
    p.add((p.lay(-60, 2.4, 60, 15.0, 0), ROAD), marks=[*p.dabs(120, -8, 8, 2.6, 14, ROAD, k=0.16), *marks, *[(p.lay(-60, 14.0, -4.2, 14.2), CREAM), (p.lay(4.4, 14.0, 60, 14.2), CREAM)], *[f for f in other if all(-30 < v[0] < -3.2 or v[0] > 3.6 for v in f[0])]], casts=False)
    p.add((p.lay(-60, 0.2, 60, 2.4, 0.0), "#d9cbb9"), marks=[(p.lay(-60, 2.2, 60, 2.4), "#efe3cf"), *paving(p, -4, 4, 0.2, 2.2, 0.6, 0.6, "#d9cbb9"), (p.lay(-3, 1.75, 3.4, 2.05), "#e8bd5c")], casts=False)
    p.box(-60, 0, 15.0, 120, 0.12, 40, "#d3c5b4", top="#dccfbd", casts=False)

    # the far corner: a round tower of shops with the great screen, and streets that go away at its sides
    n, R, cx, cz, H = 14, 4.3, 0.3, 22.4, 17.5
    at = lambda k, q=R: (cx - math.cos(math.pi * k / n) * q, cz - math.sin(math.pi * k / n) * q)
    body = "#dfe3e0"
    for k in range(n):
        (x0, z0), (x1, z1) = at(k), at(k + 1)
        rows = []
        for j in range(9):
            y = 0.12 + 3.2 + j * 1.6
            c = p.glow("#7f9fb8", r.choice(("#ffd98c", "#ffe9b8", "#cfe6ee")), 1 if r.random() < 0.6 else 0)
            rows += [([(x0, y, z0), (x1, y, z1), (x1, y + 0.95, z1), (x0, y + 0.95, z0)], c), ([(x0, y + 0.95, z0), (x1, y + 0.95, z1), (x1, y + 1.02, z1), (x0, y + 1.02, z0)], CREAM)]
        shop = p.glow("#93b2c2", "#ffe0a0")
        p.add(([(x0, 0.12, z0), (x1, 0.12, z1), (x1, H, z1), (x0, H, z0)], body), marks=[*rows, ([(x0, 0.12, z0), (x1, 0.12, z1), (x1, 2.6, z1), (x0, 2.6, z0)], shop), ([(x0, 2.6, z0), (x1, 2.6, z1), (x1, 3.15, z1), (x0, 3.15, z0)], CORAL)])
    p.add(([(*at(k)[:1], H, at(k)[1]) for k in range(n + 1)], "#c9cdcb"))
    # the screen: a sun over a hill, that shines
    sz = cz - R - 0.37
    sx0, sx1, sy0, sy1 = cx - 2.35, cx + 2.35, 6.1, 12.4
    p.box(sx0 - 0.15, sy0 - 0.15, sz + 0.03, sx1 - sx0 + 0.3, sy1 - sy0 + 0.3, 0.5, INK)
    g = lambda c, k=0.3: p.glow(c, mix(c, "#fff3cf", k), 1)
    f = p.front(sx0, sy0, sx1, sy1, sz)
    p.add((f, g("#8ecbd8")), marks=[(ring(cx + 1.0, 9.6, sz, 0.8, 26), g("#ffe19a")), ([(sx0, sy0, sz), (sx1, sy0, sz), (sx1, 8.6, sz), (cx + 1.2, 9.3, sz), (cx - 0.3, 8.2, sz), (cx - 1.2, 9.0, sz), (sx0, 8.0, sz)], g("#e98f7a")), ([(sx0, sy0, sz), (sx1, sy0, sz), (sx1, 7.6, sz), (cx + 0.2, 7.2, sz), (sx0, 7.7, sz)], g("#6f6aa8")),
                                    *p.write("未来", cx - 0.6, 10.55, sz, 1.4, g(CREAM, 0.4), wide=2.7), *p.write("GAMES", cx, 6.4, sz, 0.75, g(CREAM, 0.4), wide=3.8)], casts=False)
    p.sign(cx, cz - R - 0.22, 3.6, 1.15, "SAKURA", PINK, y=13.6, border=CREAM)
    p.sign(cx, cz - R - 0.1, 3.2, 0.52, "カフェ・本・音楽", INDIGO, y=3.4)

    # blocks at both sides, with their towers of signs
    p.building(-7.4, 15.8, 6.4, 13.5, 8, "#e9cfae", 7, 5, 3.2, awake=0.6)
    p.building(8.2, 15.8, 6.6, 15.5, 8, "#d9d3cf", 8, 5, 3.2, awake=0.6)
    p.building(-6.3, 26, 4.6, 19, 7, "#c9d3d6", 11, 4, 3.0, far=0.12, casts=False)
    p.building(6.6, 27, 4.4, 17, 7, "#e3c6b2", 10, 4, 3.0, far=0.12, casts=False)
    p.building(-3.4, 40, 5.0, 21, 6, "#b9c6d3", 12, 4, far=0.28, casts=False, sides=False)
    p.building(4.2, 42, 5.0, 24, 6, "#cfc6d6", 13, 4, far=0.28, casts=False, sides=False)
    for x0, x1, words in ((-10.6, -4.2, (("ゲーム", CORAL), ("薬", LEAF))), (4.9, 11.5, (("靴", INDIGO), ("本", BUTTER)))):
        p.add((p.front(x0, 0.12, x1, 2.6, 15.76), p.glow("#8fb0c0", "#ffe3a8")), marks=[(p.front(x0 + i * 0.8, 0.12, x0 + i * 0.8 + 0.06, 2.6, 15.76), CREAM) for i in range(9)] + [(p.front(x0 + 0.3 + i * 0.8, 0.12, x0 + 0.62 + i * 0.8, 1.0 + (i * 7 % 4) * 0.2, 15.76), p.glow((CORAL, TEAL, BUTTER, LILAC)[i % 4], (CORAL, TEAL, BUTTER, LILAC)[i % 4])) for i in range(8)], casts=False)
        for k, (word, c) in enumerate(words):
            p.sign(x0 + 1.6 + k * 3.2, 15.6, 3.0, 0.7, word, c, y=2.65)
    # signs that stick out, one over another
    for x, z, t, items in ((-4.25, 15.3, -90, (("カラオケ", CORAL, 3.3), ("寿司", INDIGO, 6.2), ("占い", LILAC, 8.5), ("薬局", TEAL, 10.8))), (4.75, 15.3, 90, (("ラーメン", BUTTER, 3.3), ("映画館", TEAL, 6.2), ("居酒屋", CORAL, 9.0), ("本", PINK, 11.7)))):
        for word, c, y in items:
            tall = 0.68 * len(word) + 0.2
            p.sign(x + (0.55 if t < 0 else -0.55), z, 0.95, tall, word, c, INK if c == BUTTER else CREAM, 0.22, down=True, y=y, border=CREAM)
            p.box(x - 0.1 if t < 0 else x - 0.15, y + tall / 2, z + 0.1, 0.3, 0.06, 0.06, INK)
    # great boards on the walls of the sides
    for x, y, w, h, c, word in ((-7.6, 9.3, 3.8, 3.2, TEAL, "夏"), (8.4, 10.4, 4.0, 3.4, CORAL, "旅")):
        p.box(x - w / 2, y, 15.5, w, h, 0.25, CREAM, marks=[(p.front(x - w / 2 + 0.12, y + 0.12, x + w / 2 - 0.12, y + h - 0.12, 15.5), g(c, 0.22)), (ring(x + w * 0.2, y + h * 0.5, 15.5, h * 0.3, 24), g(BUTTER, 0.3)), *p.write(word, x - w * 0.2, y + h * 0.22, 15.5, h * 0.52, g(CREAM, 0.3))])

    # what moves: people who cross, two cars that wait
    crowd = ((-1.9, 9.6, CORAL, INK, True, "", 0.17), (-0.95, 11.0, TEAL, "#5f7fa8", False, BUTTER, 0.12), (0.9, 9.0, "#7f9fc9", INK, True, DARK, 0.17), (2.2, 10.6, BUTTER, "#8f6f62", False, "", 0.12), (-2.4, 12.2, CREAM, INDIGO, True, CORAL, 0.1), (1.6, 12.6, PINK, LILAC, True, "", 0.14), (0.2, 13.0, INK, "#6d7796", False, "", 0.12), (-0.4, 15.8, LEAF, INK, True, "", 0.05), (-3.4, 15.7, CORAL, INK, False, "", 0.04), (3.4, 15.7, TEAL, INK, False, INDIGO, 0.05), (2.6, 16.0, CREAM, INDIGO, True, "", 0.04))
    for k, (x, z, c, b, back, bag, st) in enumerate(crowd):
        p.person(x, z, 1.58 + (k * 5 % 4) * 0.05, c, b, ("#5b3a34", INK, "#8f5b45", "#c98f52")[k * 3 % 4], bag=bag, back=back, skirt=k % 3 == 2, step=st)
    p.taxi(-6.2, 11.6)
    p.taxi(7.6, 12.2, "#e9e4da", TEAL, sign=False)
    p.signal(-3.6, 14.9)
    p.signal(3.9, 14.9)
    p.street_lamp(-4.0, 15.4, 5.4, lit=False)
    p.street_lamp(4.5, 15.4, 5.4, lit=False, turn=180)

    p.lamp(cx, 8.4, sz - 0.4, "#ffc9a0", reach=13.5, power=0.9, aim=(0, -0.6, -0.8), shadows=False)
    p.lamp(-3.5, 5.5, 13.5, "#ff9f80", reach=9.0, power=0.85, aim=(0.2, -0.8, -0.6), shadows=False)
    p.lamp(3.9, 5.5, 13.5, "#ffd88a", reach=9.0, power=0.85, aim=(-0.2, -0.8, -0.6), shadows=False)
    p.lamp(0.4, 4.0, 3.4, "#ffd2a0", reach=7.4, power=1.0, aim=(0, -1, 0.35))
    # the tall houses behind us throw the great shadow
    low = {"dawn": 0.7, "noon": 1.5}.get(p.light.name, 1.0)
    s = 1 if p.light.sun[0] > 0 else -1
    p.add(([(-s * 11, 0, 1.0), (-s * 3.9, 0, 1.0), (-s * 3.9, 3.2 * low, 1.0), (-s * 5.2, 3.2 * low, 1.0), (-s * 5.2, 5.6 * low, 1.0), (-s * 11, 5.6 * low, 1.0)], INK), takes=False, seen=False)
    p.bough(-s * 2.2 * (0.6 if p.light.name == "noon" else 1), 3.5, 0.2, 2.6, 1.6)
    p.clouds = [([(420, 190, 80), (520, 140, 100), (640, 200, 84)], 250), ([(-40, 420, 80), (60, 370, 100), (170, 430, 76)], 490), ([(-250, 520, 90), (-150, 480, 120), (-40, 540, 80)], 580), ([(1290, 400, 130), (1420, 460, 150)], 560)]
    return p


def shopfront(p: Place, w: float, h: float, wall: str, word: str, color: str, kind: str, on: float = 1.0, floors: int = 1) -> None:
    """A narrow house with a shop below, around the origin of `p.at`: the front of a small bar or a shop, with rooms above."""
    a, b = -w / 2, w / 2
    base = 2.75
    marks = [*p.streaks(10, a, b, 0.1, h, 0, wall), (p.front(a, 0, b, 0.4, 0), shadow(wall, 0.35))]
    glass = p.glow("#6f8ba8", "#ffd48a", on)
    if kind == "bar":
        marks += [(p.front(a + 0.1, 0.0, b - 0.1, 2.3, 0), WOOD), *((p.front(a + 0.1 + i * 0.16, 0, a + 0.115 + i * 0.16, 2.3, 0), DARK) for i in range(int((w - 0.2) / 0.16))), (p.front(a + 0.35, 0.95, -0.15, 2.05, 0), DARK), (p.front(a + 0.4, 1.0, -0.2, 2.0, 0), glass), *((p.front(a + 0.4 + i * 0.2, 1.0, a + 0.43 + i * 0.2, 2.0, 0), DARK) for i in range(int((w / 2 - 0.6) / 0.2) + 1)), (p.front(0.1, 0.05, b - 0.3, 2.15, 0), DARK), (p.front(0.16, 0.1, b - 0.36, 2.1, 0), glass), *((p.front(0.16 + i * 0.17, 0.1, 0.18 + i * 0.17, 2.1, 0), DARK) for i in range(int((w / 2 - 0.5) / 0.17) + 1))]
    else:
        marks += [(p.front(a + 0.12, 0.3, b - 0.12, 2.3, 0), CREAM), (p.front(a + 0.18, 0.36, 0.1, 2.24, 0), glass), (p.front(0.18, 0.06, b - 0.18, 2.24, 0), glass), *((p.front(a + 0.3 + i * 0.26, 0.36, a + 0.5 + i * 0.26, 0.8 + (i * 5 % 3) * 0.18, 0), p.glow((CORAL, TEAL, BUTTER)[i % 3], mix((CORAL, TEAL, BUTTER)[i % 3], "#ffd58a", 0.3), on)) for i in range(int((w / 2) / 0.28)))]
    step = (h - base - 0.3) / max(1, floors)
    for j in range(floors):
        y = base + 0.45 + j * step
        for i in range(2):
            x0, x1 = a + w * (0.12 + i * 0.44), a + w * (0.44 + i * 0.44)
            up = 1 if p.r.random() < 0.6 else 0
            marks += [(p.front(x0 - 0.05, y - 0.05, x1 + 0.05, y + step * 0.6 + 0.05, 0), DARK if kind == "bar" else CREAM), (p.front(x0, y, x1, y + step * 0.6, 0), p.glow("#6f8ba8", "#ffd48a", up)), (p.front((x0 + x1) / 2 - 0.02, y, (x0 + x1) / 2 + 0.02, y + step * 0.6, 0), DARK if kind == "bar" else CREAM), ([(x0 + 0.1, y, 0), (x0 + 0.25, y, 0), (x0 + 0.5, y + step * 0.6, 0), (x0 + 0.35, y + step * 0.6, 0)], p.glow("#93acc2", "#ffe3b0", up))]
    p.box(a, 0, 0, w, h, 4.5, wall, side=shadow(wall, 0.08), top=shadow(wall, 0.2), marks=marks)
    if kind == "bar":
        p.tiles((a - 0.1, 2.42, -0.7), (b + 0.1, 2.42, -0.7), (b + 0.1, 2.8, 0), (a - 0.1, 2.8, 0), ROOF, int(w / 0.22), 3)
        p.box(a - 0.1, 2.34, -0.72, w + 0.2, 0.08, 0.05, DARK)
        p.noren((b - 0.2) / 2, -0.12, b - 0.25, 0.5, color, word[:3] if len(word) >= 2 else "", max(2, min(3, len(word))), y=1.62, on=on)
        p.lantern(a + 0.1, 2.3, -0.5, 0.19, 0.5, CORAL, INK, lamp=0, on=on)
        p.sign(0, -0.12, w * 0.8, 0.5, word, WOOD, CREAM, 0.1, lit=False, y=2.85)
    else:
        p.awning(0, 0, w, 0.7, 0.35, color, y=2.72)
        p.sign(0, -0.1, w * 0.9, 0.5, word, color, y=2.78, on=on)


def tokyo_street(light: str | Light = "night") -> Place:
    p = Place(light, horizon=1080, eye=1.6, turn=-1, lens=1.0, focus=(0, 2.4, 9), seed=61)
    p.spots = {"street": (0.2, 4.8), "bar": (-1.0, 6.0), "shop": (1.15, 6.6)}
    dawn = p.light.name == "dawn"
    on = 0 if dawn else 1
    p.add((p.lay(-30, 0.4, 30, 60), "#b9b0ae"), marks=[*paving(p, -2.2, 2.2, 0.5, 26, 0.8, 0.5, "#c4b9b2"), (p.lay(-2.32, 0.4, -2.2, 40), "#e7dcc9"), (p.lay(2.2, 0.4, 2.32, 40), "#e7dcc9")], casts=False)
    p.add(([(0.8 + math.cos(k * math.tau / 20) * 0.34, 0.003, 3.6 + math.sin(k * math.tau / 20) * 0.34) for k in range(20)], "#8f8a92"), marks=[(p.lay(0.5, 3.33 + i * 0.12, 1.1, 3.37 + i * 0.12, 0.003), "#6f6b78") for i in range(5)], casts=False)
    left = ((6.3, 3.0, 6.4, PLASTER, "居酒屋", CORAL, "bar", 1), (9.6, 3.2, 8.4, "#d9c3b4", "ゲーム", LILAC, "shop", 2), (13.0, 3.0, 6.8, "#e6cfa6", "焼き鳥", INDIGO, "bar", 1), (16.3, 3.2, 9.0, "#cfd6d3", "古本", TEAL, "shop", 2), (19.8, 3.2, 7.4, PLASTER, "そば", INDIGO, "bar", 1))
    right = ((6.9, 3.2, 7.8, "#dfd2c6", "レコード", TEAL, "shop", 2), (10.3, 3.0, 6.2, "#e9d2a8", "寿司", INDIGO, "bar", 1), (13.6, 3.2, 8.8, "#e2bfa6", "喫茶", CORAL, "shop", 2), (17.0, 3.0, 6.8, PLASTER, "天ぷら", CORAL, "bar", 1), (20.4, 3.2, 8.0, "#cfd6d3", "花", PINK, "shop", 2))
    for side, houses in ((-1, left), (1, right)):
        for z, w, h, wall, word, c, kind, fl in houses:
            with p.at(side * 2.75, z, turn=90 * side):
                shopfront(p, w, h, wall, word, c, kind, on, fl)
    # signs that stick out over the street
    for x, z, word, c, y in ((-2.2, 7.9, "居酒屋", CORAL, 3.4), (-2.25, 11.3, "ゲーム", LILAC, 3.9), (-2.2, 14.6, "焼鳥", BUTTER, 3.2), (-2.2, 18.1, "古本", TEAL, 4.0), (2.2, 5.6, "音楽", TEAL, 3.5), (2.2, 8.9, "寿司", INDIGO, 3.1), (2.25, 12.2, "喫茶店", CORAL, 3.7), (2.2, 15.5, "天丼", BUTTER, 3.3), (2.2, 18.8, "花屋", PINK, 3.8)):
        tall = 0.5 * len(word) + 0.18
        p.sign(x, z, 0.68, tall, word, c, INK if c == BUTTER else CREAM, 0.18, down=True, y=y, on=on, border=CREAM)
        p.box(min(x, x + 0.5 * (1 if x > 0 else -1)), y + tall * 0.7, z + 0.07, 0.6, 0.05, 0.05, INK)
    # the end: blocks, and the tower
    p.tower(1.4, 74, 34, 11.5)
    p.building(-5.4, 34, 6, 12, 5, "#cdbfc6", 7, 5, far=0.2, casts=False)
    p.building(6.8, 36, 6, 10, 5, "#d9cbb9", 6, 5, far=0.2, casts=False)
    p.crown(-1.2, 1.7, 33, 4.4, 3.4, GREENS, 4, takes=False, casts=False, far=0.12)
    p.crown(3.2, 1.6, 34, 4.0, 3.2, GREENS, 9, takes=False, casts=False, far=0.12)
    # poles and wires
    p.pole(-1.98, 9.0, 7.0)
    p.pole(1.98, 15.8, 7.0, box=False)
    for dx, y in ((-0.7, 6.7), (0.0, 6.85), (0.7, 6.7), (-0.3, 6.15), (0.4, 6.15)):
        p.wire((-1.98 + dx, y, 9.0), (1.98 + dx, y, 15.8), 0.35, 0.02)
        p.wire((-1.98 + dx, y, 9.0), (-3.4 + dx, y + 1.2, 1.0), 0.3, 0.02)
        p.wire((1.98 + dx, y, 15.8), (2.4 + dx, y, 30), 0.3, 0.02)
    for x, z in ((-0.7, 10.6), (0.75, 13.6)):
        p.lantern(x, 4.5, z, 0.24, 0.58, CORAL, INK, lamp=0, on=on)
        p.wire((-2.7, 4.75, z), (2.7, 4.75, z), 0.12, 0.018)
    # on the street
    with p.at(1.95, 5.2, turn=72):
        p.bicycle(0, 0, TEAL)
    with p.at(-2.0, 7.75, turn=-90):
        p.vending(0, 0, CORAL, 0.9, 1.8, lamp=False)
    for x, z, c in ((-1.95, 5.3, "#cf7f5c"), (-2.05, 5.75, TEAL), (1.95, 8.6, "#7f8fb0")):
        p.pot(x - 0.15, z, 0.34, 0.34, c)
    p.box(1.55, 0, 8.0, 0.42, 0.8, 0.12, WOOD, marks=[(p.front(1.6, 0.12, 1.92, 0.75, 8.0), "#4d6b62"), *p.write("本日", 1.76, 0.5, 8.0, 0.13, CREAM), (p.front(1.65, 0.36, 1.87, 0.39, 8.0), CREAM), (p.front(1.65, 0.26, 1.8, 0.29, 8.0), CREAM)])
    for x, z, c, b, back, bag, st in ((-0.75, 11.2, INK, "#6d7796", True, "", 0.1), (0.8, 12.6, CORAL, INK, False, "", 0.1), (-0.3, 15.5, TEAL, "#8f6f62", True, BUTTER, 0.1), (0.35, 18.5, CREAM, INDIGO, False, "", 0.08)):
        p.person(x, z, 1.66, c, b, ("#5b3a34", INK)[int(z) % 2], bag=bag, back=back, step=st)
    if on:
        p.lamp(-2.0, 2.2, 6.3, "#ffbf74", reach=5.0, power=1.0, aim=(0.7, -0.8, -0.2), shadows=False)
        p.lamp(2.0, 2.2, 6.9, "#ffd08a", reach=5.0, power=0.9, aim=(-0.7, -0.8, -0.2), shadows=False)
        p.lamp(-1.9, 2.4, 12.6, "#ffb878", reach=6.0, power=1.0, aim=(0.6, -0.7, -0.2), shadows=False)
        p.lamp(1.9, 2.4, 13.6, "#ffb878", reach=6.0, power=1.0, aim=(-0.6, -0.7, -0.2), shadows=False)
        p.lamp(0.0, 4.4, 5.4, "#ffc890", reach=5.6, power=0.75, aim=(0, -1, 0.1))
    else:
        p.lamp(-1.95, 1.3, 7.7, "#c5ecff", reach=3.0, power=0.8, aim=(1, -0.5, -0.4), shadows=False)
    x, y, z = {"noon": (-1.2, 3.4, 0.2), "afternoon": (4.0, 2.8, 0.8), "dawn": (-4.2, 2.2, 0.2)}.get(p.light.name, (-3.3, 3.3, -0.3))
    p.bough(x, y, z, 2.8, 1.7)
    p.clouds = [([(420, 260, 90), (540, 200, 116), (670, 270, 92)], 330), ([(60, 120, 50), (140, 96, 66), (230, 130, 48)], 160), ([(-250, 520, 90), (-150, 480, 120), (-40, 540, 80)], 580), ([(1290, 400, 130), (1420, 460, 150)], 560)]
    return p


def old_street(light: str | Light = "afternoon") -> Place:
    p = Place(light, horizon=1130, eye=1.6, turn=1, lens=1.0, focus=(0, 2.6, 10), seed=73)
    p.spots = {"street": (0.15, 4.9), "left": (-1.2, 6.0), "right": (1.25, 6.8)}
    r = p.r
    p.add((p.lay(-30, 0.4, 30, 26), "#b9ada3"), marks=[*paving(p, -2.0, 2.0, 0.5, 26, 0.9, 0.55, "#cbbfb2"), (p.lay(-2.3, 0.4, -2.05, 26), "#9a8f8a"), (p.lay(2.05, 0.4, 2.3, 26), "#9a8f8a")], casts=False)

    def house(z: float, w: float, h: float, wall: str, side: int, word: str = "") -> None:
        with p.at(side * 2.6, z, turn=90 * side):
            a, b = -w / 2, w / 2
            glass = p.glow("#e6d3ac", "#ffcf82", 1 if r.random() < 0.8 else 0)
            marks = [(p.front(a, 0, b, 0.5, 0), "#c9beb2"), (p.front(a, 0.5, b, 2.35, 0), WOOD), *((p.front(a + i * 0.13, 0.5, a + 0.045 + i * 0.13, 2.35, 0), DARK) for i in range(int(w / 0.13))), (p.front(a + w * 0.36, 0.05, a + w * 0.68, 2.1, 0), DARK), (p.front(a + w * 0.38, 0.1, a + w * 0.66, 2.05, 0), glass), *((p.front(a + w * 0.38 + k * w * 0.056, 0.1, a + w * 0.38 + k * w * 0.056 + 0.03, 2.05, 0), DARK) for k in range(1, 5)),
                     *p.streaks(10, a, b, 2.9, h, 0, wall)]
            up = p.glow("#7f93a8", "#ffd08a", 1 if r.random() < 0.5 else 0)
            marks += [(p.front(a + w * 0.18, 3.35, b - w * 0.18, h - 0.55, 0), DARK), (p.front(a + w * 0.2, 3.42, b - w * 0.2, h - 0.62, 0), up), *((p.front(a + w * 0.2 + k * 0.17, 3.42, a + w * 0.2 + k * 0.17 + 0.06, h - 0.62, 0), WOOD) for k in range(int(w * 0.6 / 0.17) + 1))]
            p.box(a, 0, 0, w, h, 4.2, wall, side=shadow(wall, 0.08), marks=marks)
            for y0, y1, z0, n in ((2.4, 2.95, -0.85, 3), (h - 0.1, h + 1.5, -0.75, 6)):
                p.tiles((a - 0.15, y0, z0), (b + 0.15, y0, z0), (b + 0.15, y1, 0.0 if n == 3 else 2.1), (a - 0.15, y1, 0.0 if n == 3 else 2.1), ROOF, int(w / 0.22), n)
                p.box(a - 0.15, y0 - 0.09, z0 - 0.02, w + 0.3, 0.1, 0.06, DARK)
            p.add(([(a, h, 0), (a, h + 1.4, 2.1), (a, h, 4.2)], wall))
            p.add(([(b, h, 0), (b, h + 1.4, 2.1), (b, h, 4.2)], wall))
            if word:
                p.noren(a + w * 0.52, -0.1, w * 0.34, 0.46, INDIGO if side < 0 else CORAL, word, len(word), y=1.6)

    for z, w, h, wall, side, word in ((6.2, 3.6, 4.9, PLASTER, -1, "茶"), (10.0, 3.6, 5.3, "#e2c9a0", -1, ""), (13.8, 3.6, 4.8, PLASTER, -1, "菓子"), (17.6, 3.6, 5.2, "#e2c9a0", -1, ""), (21.4, 3.6, 4.8, PLASTER, -1, ""), (6.8, 3.6, 5.2, "#e2c9a0", 1, "宿"), (10.6, 3.6, 4.8, PLASTER, 1, "そば"), (14.4, 3.6, 5.3, "#e2c9a0", 1, ""), (18.2, 3.6, 4.8, PLASTER, 1, ""), (22.0, 3.6, 5.2, "#e2c9a0", 1, "")):
        house(z, w, h, wall, side, word)
    # lanterns under the eaves
    for x, z in ((-1.85, 5.2), (-1.85, 8.4), (-1.85, 12.0), (-1.85, 15.8), (1.85, 5.6), (1.85, 8.8), (1.85, 12.6), (1.85, 16.4)):
        p.lantern(x, 2.32, z, 0.2, 0.52, CORAL, INK, lamp=0)
    # the pagoda at the end, over the roofs, and the woods
    with p.at(0.6, 36, turn=8):
        w, y = 5.6, 0.0
        for k in range(5):
            h = 3.4 if k == 0 else 1.9
            with p.at(0, (5.6 - w) / 2, y=y):
                hall(p, w, w, h, bays=3, doors=k == 0)
                p.pagoda_roof(0, 0, w, w, 0.95, 1.5, ROOF, y=h, lift=0.5, top=0.55 if k < 4 else 0.08, cols=18, rows=4)
            y += h + (0.9 if k < 4 else 1.15)
            w *= 0.89
        p.box(-0.09, y - 0.3, 2.7, 0.18, 4.0, 0.18, BUTTER)
        for j in range(8):
            p.drum(0, y + 0.4 + j * 0.33, 2.8, 0.42 - j * 0.035, 0.1, BUTTER, n=12)
    p.crown(-9, 4, 44, 16, 9, GREENS, 5, takes=False, casts=False, far=0.2)
    p.crown(10, 4, 44, 16, 9, GREENS, 9, takes=False, casts=False, far=0.2)
    p.crown(-3.6, 3.2, 28, 6, 4.4, BLOSSOM, 3, casts=False)
    p.crown(4.6, 2.8, 27, 5, 4.0, BLOSSOM, 7, casts=False)
    # a branch in blossom enters by the corner
    p.add(([(-3.6, 5.6, 5.4), (-1.0, 5.0, 5.4), (-0.95, 5.05, 5.4), (-3.6, 5.8, 5.4)], "#84605a"), casts=False)
    p.crown(-2.1, 5.35, 5.5, 2.4, 1.2, BLOSSOM, 12, lumps=11, casts=False)
    p.leaves(-1.6, 4.95, 5.3, 2.6, 1.0, 90, BLOSSOM, (0.09, 0.17), casts=False)
    trunk(p, 9, 30, 3, 0.4)
    for x, z in ((-1.75, 7.2), (1.75, 9.7), (-1.75, 11.0)):
        p.box(x - 0.17, 0, z, 0.34, 0.62, 0.34, "#a9a3a6", top="#c4bdbb", marks=[(p.front(x - 0.09, 0.4, x + 0.09, 0.54, z), p.glow(CREAM, "#ffdf9a"))])
    p.pot(1.5, 7.9, 0.42, 0.42, "#7f8fb0", 84)
    p.lamp(-1.7, 1.75, 5.2, "#ffb878", reach=4.6, power=1.0, aim=(0.7, -0.8, -0.2), shadows=False)
    p.lamp(1.7, 1.75, 5.6, "#ffb878", reach=4.6, power=0.9, aim=(-0.7, -0.8, -0.2))
    p.lamp(-1.6, 1.8, 10.4, "#ffb878", reach=5.0, power=1.0, aim=(0.7, -0.8, -0.2), shadows=False)
    p.lamp(1.6, 1.8, 12.6, "#ffb878", reach=5.0, power=1.0, aim=(-0.7, -0.8, -0.2), shadows=False)
    p.lamp(0.4, 5.0, 33.0, "#ffc98a", reach=12, power=0.9, aim=(0, 0.3, 1), shadows=False)
    petals(p, 90, -2, 2, 2.2, 12)
    x, y, z = {"noon": (-1.2, 3.4, 0.2), "afternoon": (4.0, 2.8, 0.8), "dawn": (-4.2, 2.2, 0.2)}.get(p.light.name, (-3.3, 3.3, -0.3))
    p.bough(x, y, z, 2.8, 1.7)
    p.clouds = [([(720, 260, 90), (840, 200, 116), (970, 270, 92)], 330), ([(560, 440, 40), (620, 420, 52), (690, 446, 40)], 470), ([(-250, 520, 90), (-150, 480, 120), (-40, 540, 80)], 580), ([(1290, 400, 130), (1420, 460, 150)], 560)]
    return p
