"""The desert: dunes with their giant cacti, and a straight road that goes to the horizon between poles. Made for `weather` (heat, sandstorm, tornado), good without it."""

from __future__ import annotations

import math
from collections.abc import Sequence

from vectorframes.colour import light, mix, shadow
from vectorframes.places import Glow, Place, whole

SAND, GREEN, STONE = "#ecc48c", "#6fa07c", "#cf8d6c"


def _dune(p: Place, x: float, z: float, w: float, h: float, color: str, far: float, peak: float = 0.5, y: float = -0.4) -> None:
    """A dune far away: a long back with the sun on it, a crest that goes down in an S, and its face in the shade."""
    way = 1 if p.light.sun[0] >= 0 else -1                                        # the side that looks away from the sun
    c = lambda u: h * (math.sin(math.pi * min(1.0, u / (2 * peak)) / 1.0) if u < peak else math.cos(math.pi / 2 * (u - peak) / (1 - peak)) ** 1.35)
    at = lambda u: x + way * w * (u - peak)
    n = 26
    top = [(at(i / n), y + max(0.0, c(i / n)), z) for i in range(n + 1)]
    crest = max(top, key=lambda q: q[1])
    # the crest comes towards us as a curve, and divides the light from the shade
    s = [(crest[0] + way * w * (0.02 * math.sin(k * 1.1) + 0.115 * math.sin(math.pi * k / 7) - 0.10 * (k / 7) ** 1.6), crest[1] - (crest[1] - y) * (k / 7) ** 0.9, z) for k in range(1, 8)]
    lee = [q for q in top if (q[0] - crest[0]) * way >= 0]
    face = [*sorted(lee, key=lambda q: q[0] * way), *reversed(s)]
    li = p.light
    fade = lambda c: Glow(mix(c, li.haze, far))
    p.add(([*top, (top[-1][0], y - 2, z), (top[0][0], y - 2, z)], fade(li.lit(color))), marks=[(face, fade(li.shaded(color)))], takes=False, casts=False)


def _cactus(p: Place, x: float, z: float, h: float, arms: Sequence[tuple[int, float, float, float]] = ((-1, 0.42, 0.42, 0.34), (1, 0.55, 0.36, 0.26)), color: str = GREEN, flower: bool = False) -> None:
    """A saguaro: ribs, a side in the shade, arms (side, height where it is born, how much it goes up, how far it goes out; fractions of h)."""
    r, lee = h * 0.085, 1 if p.light.sun[0] >= 0 else -1

    def limb(pts: list[tuple[float, float]], w: float) -> tuple[list, list, list]:
        """A tube with a round end along a line: outline, ribs and the side in the shade."""
        left, right, mid = [], [], []
        for i, (a, b) in enumerate(pts):
            q, s = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            d = math.dist(q, s)
            nx, ny = -(s[1] - q[1]) / d, (s[0] - q[0]) / d
            left.append((a + nx * w, b + ny * w))
            right.append((a - nx * w, b - ny * w))
            mid.append((a, b, nx, ny))
        a, b = pts[-1]
        q = math.atan2(b - pts[-2][1], a - pts[-2][0])
        cap = [(a + math.cos(q + t) * w, b + math.sin(q + t) * w) for t in (math.pi / 2 - math.pi * k / 10 for k in range(11))]
        body = [*left[:-1], *cap, *right[:-1][::-1]]
        strip = lambda u, v: [*((m[0] + m[2] * w * u, m[1] + m[3] * w * u) for m in mid), *((m[0] + m[2] * w * v, m[1] + m[3] * w * v) for m in reversed(mid))]
        # the normal of a limb that goes up looks to the left: the side in the shade is chosen on the screen
        dark = strip(-0.34 * lee, -1.02 * lee) if pts[-1][1] - pts[0][1] > abs(pts[-1][0] - pts[0][0]) * 0.4 else strip(-0.3, -1.0)
        return body, [strip(u - 0.045, u + 0.045) for u in (-0.55, -0.1, 0.38)], dark

    parts = [[(x, h * k / 8) for k in range(8)] + [(x, h - r)]]
    wide = [r]
    for side, born, up, out in arms:
        ox, oy, R = x + side * r * 0.4, h * born, h * 0.075
        ex = x + side * (r + h * out * 0.62)
        bend = [(ex - side * R + side * R * math.sin(a), oy + R - R * math.cos(a)) for a in (math.pi / 2 * k / 5 for k in range(6))]
        parts.append([(ox, oy), *bend, *((ex, oy + R + (h * up - R) * k / 4) for k in range(1, 5))])
        wide.append(r * 0.72)
    for k, (line, w) in enumerate(sorted(zip(parts, wide, strict=True), key=lambda q: q[1])):
        zz = z - 0.01 * k
        lay = lambda q, zz=zz: [(a, b, zz) for a, b in q]
        body, ribs, dark = limb(line, w)
        tone = mix(color, "#8fb87f", 0.18 * (k == len(parts) - 1))
        p.add((lay(body), tone), marks=[*((lay(q), light(tone, 0.24)) for q in ribs), (lay(dark), shadow(tone, 0.34)), *((lay(q), mix(shadow(tone, 0.34), tone, 0.35)) for q in ribs[2 if lee < 0 else 0:][:1])])
    if flower:
        for dx, dy in ((-0.05, 0.02), (0.06, 0.0), (0.0, 0.05)):
            p.add(([(x + dx + 0.075 * math.cos(math.tau * k / 9) * (1 if k % 2 else 0.72), h + dy + 0.06 * math.sin(math.tau * k / 9), z - 0.06) for k in range(9)], "#ee8a92"))


def _rock(p: Place, x: float, z: float, w: float, h: float, color: str = STONE, seed: int = 0) -> None:
    """A stone of three planes."""
    a, b, c, d, e = (x - w * 0.5, 0, z), (x - w * 0.4, h * 0.62, z), (x - w * 0.08, h, z), (x + w * 0.3, h * 0.78, z), (x + w * 0.5, 0, z)
    m, n = (x + w * 0.05, h * 0.52, z), (x + w * 0.1, 0, z)
    left = p.light.sun[0] >= 0
    p.add(([a, b, c, d, e], color), marks=[([m, d, e, n], shadow(color, 0.3 if left else 0.0)), ([a, b, m, n], shadow(color, 0.0 if left else 0.3)), ([b, c, d, m], light(color, 0.35))])


def _tuft(p: Place, x: float, z: float, h: float, color: str = "#b9a35c", n: int = 11) -> None:
    """Dry grass."""
    r = p.r
    p.add(*(([(x + dx - 0.012, 0, z), (x + dx + 0.012, 0, z), (x + dx * 2.6 + r.uniform(-0.05, 0.05), h * r.uniform(0.6, 1.05), z)], mix(color, r.choice(("#f3dd9a", "#8a7a4a")), r.uniform(0, 0.4))) for dx in (0.16 * (k / (n - 1) - 0.5) for k in range(n))))


def _skull(p: Place, x: float, z: float, s: float = 0.5) -> None:
    """The skull of a cow, half in the sand."""
    q = lambda pts: [(x + a * s, b * s, z) for a, b in pts]
    bone, ink = "#f7ecd4", "#6a5468"
    p.add((q([(-0.28, 0.5), (-0.55, 0.52), (-0.78, 0.66), (-0.86, 0.94), (-0.7, 0.76), (-0.5, 0.68), (-0.26, 0.7), (0.26, 0.7), (0.5, 0.68), (0.7, 0.76), (0.86, 0.94), (0.78, 0.66), (0.55, 0.52), (0.28, 0.5), (0.17, 0.2), (0.15, 0), (-0.15, 0), (-0.17, 0.2)]), bone),
          marks=[(q([(-0.86, 0.94), (-0.78, 0.66), (-0.62, 0.56), (-0.6, 0.71), (-0.7, 0.76)]), "#cdb795"), (q([(0.86, 0.94), (0.78, 0.66), (0.62, 0.56), (0.6, 0.71), (0.7, 0.76)]), "#cdb795"),
                 (q([(-0.2, 0.42), (-0.07, 0.38), (-0.09, 0.52), (-0.18, 0.54)]), ink), (q([(0.2, 0.42), (0.07, 0.38), (0.09, 0.52), (0.18, 0.54)]), ink), (q([(-0.09, 0.05), (-0.03, 0.05), (-0.04, 0.16)]), ink), (q([(0.09, 0.05), (0.03, 0.05), (0.04, 0.16)]), ink)])


def _fire(p: Place, x: float, z: float, s: float = 1.0) -> None:
    """A camp fire: stones and logs by day, flames when the lamps are on."""
    for k in range(9):
        q = math.tau * k / 9
        p.drum(x + 0.3 * s * math.cos(q), 0, z + 0.22 * s * math.sin(q), 0.075 * s, 0.09 * s, mix("#a58f86", "#d8c3ad", 0.12 * (k % 4)), r2=0.05 * s, n=6)
    for a, b, k in ((-0.26, 0.2, 0.0), (0.27, -0.16, 0.03)):
        p.add(([(x + a * s, 0.03, z - k), (x + a * s + 0.05, 0.0, z - k), (x + b * s + 0.05, 0.24 * s, z - k), (x + b * s, 0.27 * s, z - k)], "#8a5a40"))
    if p.light.lamps > 0.5:
        flame = lambda w, h, c, dz: ([(x + w * s * u, 0.07 + h * s * v, z - 0.06 - dz) for u, v in ((-0.7, 0), (-1, 0.24), (-0.72, 0.5), (-0.62, 0.78), (-0.3, 0.56), (0.05, 1), (0.3, 0.62), (0.62, 0.74), (0.72, 0.46), (1, 0.22), (0.7, 0))], Glow(c))
        for f in (flame(0.2, 0.62, "#ee7a48", 0), flame(0.14, 0.44, "#f9b552", 0.01), flame(0.075, 0.25, "#fff0b8", 0.02)):
            p.add(f, casts=False)
        p.lamp(x, 0.62 * s, z - 0.16, "#ffb765", reach=4.6, aim=(0, -0.6, 0.35), halo=0.9)


_cactus, _rock, _skull, _fire = whole("cactus", _cactus), whole("rock", _rock), whole("skull", _skull), whole("campfire", _fire)   # each one is a thing that can come off the ground


def _ripples(p: Place, n: int, x0: float, x1: float, z0: float, z1: float, color: str = SAND) -> list:
    """The waves that the wind leaves on the sand, close together far away."""
    r, out = p.r, []
    for i in range(n):
        x, z, L = r.uniform(x0, x1), z0 + (z1 - z0) * r.random() ** 1.7, r.uniform(0.7, 2.4)
        a, ph = 0.035 + 0.02 * z / 4, r.uniform(0, 6)
        line = [(x + L * k / 9, 0, z + a * math.sin(1.1 * k + ph)) for k in range(10)]
        thick = lambda k, z=z: (0.018 + 0.004 * z) * math.sin(math.pi * k / 9)
        out.append(([*((q[0], 0, q[2] - thick(k)) for k, q in enumerate(line)), *((q[0], 0, q[2] + thick(k)) for k, q in reversed(list(enumerate(line))))], mix(color, "#c98a52", r.uniform(0.2, 0.36)) if i % 3 else mix(color, "#fff2cf", 0.5)))
    return out


def _mesa(p: Place, x: float, z: float, w: float, h: float, far: float, color: str = "#d08a68") -> None:
    """A flat mountain, with its bands of earth."""
    li, k = p.light, 1 if p.light.sun[0] >= 0 else -1
    out = [(x - w * 0.62, 0, z), (x - w * 0.47, h * 0.42, z), (x - w * 0.42, h * 0.46, z), (x - w * 0.38, h * 0.96, z), (x - w * 0.1, h, z), (x + w * 0.2, h * 0.97, z), (x + w * 0.36, h * 0.93, z), (x + w * 0.4, h * 0.5, z), (x + w * 0.46, h * 0.44, z), (x + w * 0.64, 0, z)]
    fade = lambda c, on=True: Glow(mix(li.lit(c) if on else li.shaded(c), li.haze, far))
    dark = [(x + k * w * u, h * v, z) for u, v in ((0.12, 1.1), (0.7, 1.1), (0.8, 0), (0.2, 0), (0.16, 0.4), (0.1, 0.55), (0.17, 0.8))]
    p.add((out, fade(color)), marks=[(p.front(x - w, h * 0.68, x + w, h * 0.76, z), fade(light(color, 0.2))), (p.front(x - w, h * 0.5, x + w, h * 0.54, z), fade(shadow(color, 0.2))), (dark, fade(color, False))], takes=False, casts=False)


def desert(light: str = "morning") -> Place:
    """Dunes, saguaros and a skull on the sand."""
    p = Place(light, horizon=1165, eye=1.55, turn=-13, lens=1.16, focus=(-1.4, 1.5, 6.6), seed=17)
    p.spots = {"sand": (-1.9, 5.1), "cactus": (-0.35, 5.7), "far": (-3.9, 9.0)}
    p.add((p.lay(-60, 0.5, 60, 60), SAND), marks=[*_ripples(p, 110, -12, 7, 2.0, 22), *p.dabs(40, -8, 5, 2, 12, SAND, k=0.18)], casts=False)
    _mesa(p, -26, 62, 17, 10.5, 0.45)
    _mesa(p, 2, 64, 11, 7.2, 0.55, "#c98a72")
    for x, z, w, h, far, peak in ((-33, 58, 40, 9.0, 0.38, 0.55), (-1, 52, 44, 10.4, 0.28, 0.42), (-23, 41, 34, 6.6, 0.15, 0.5), (4.5, 30, 26, 5.0, 0.05, 0.46), (-11.5, 23, 15, 1.9, 0.0, 0.5)):
        _dune(p, x, z, w, h, mix(SAND, "#e0a368", 0.4 * (1 - far)), far, peak)
    _cactus(p, -8.6, 17.5, 3.6, ((1, 0.4, 0.4, 0.3),))
    _cactus(p, 1.2, 14.5, 3.0, ((-1, 0.45, 0.34, 0.3), (1, 0.34, 0.42, 0.28)))
    _cactus(p, 0.0, 7.0, 3.5, ((-1, 0.36, 0.44, 0.34), (1, 0.52, 0.32, 0.28)), flower=True)
    _cactus(p, -4.65, 8.3, 2.1, ((1, 0.42, 0.36, 0.32),))
    _rock(p, 1.0, 6.5, 1.1, 0.55)
    _rock(p, 0.4, 6.2, 0.5, 0.26, "#dba07c")
    _rock(p, -5.4, 7.8, 0.9, 0.42)
    _rock(p, -3.2, 13, 1.6, 0.7)
    _skull(p, 0.32, 4.7, 0.42)
    _fire(p, -0.62, 4.75)
    for x, z, h in ((0.05, 6.6, 0.36), (-3.1, 6.0, 0.3), (-4.3, 7.9, 0.4), (0.95, 5.2, 0.28), (-2.6, 10.5, 0.42), (-0.2, 3.5, 0.2)):
        _tuft(p, x, z, h)
    back = p.light.sun[0] < 0                                                      # out of the picture: a great cactus whose shadow crosses the sand
    x, z = (3.3, 0.7) if back else (-3.9, 0.9)
    p.add(([(x + a, b, z) for a, b in ((-0.2, 0), (0.2, 0), (0.2, 1.6), (0.55, 1.6), (0.75, 1.8), (0.75, 2.9), (0.5, 2.9), (0.5, 1.95), (0.2, 1.95), (0.2, 3.9), (0, 4.1), (-0.2, 3.9), (-0.2, 2.3), (-0.5, 2.3), (-0.5, 3.1), (-0.75, 3.1), (-0.75, 2.1), (-0.6, 1.95), (-0.2, 1.95))], GREEN), seen=False, takes=False)
    return p


def desert_road(light: str = "morning") -> Place:
    """A straight road through dry land, with its poles, up to the horizon."""
    p = Place(light, horizon=1165, eye=1.6, turn=-9, lens=1.16, focus=(-0.9, 1.4, 7), seed=29)
    p.spots = {"roadside": (-2.45, 5.2), "road": (-0.6, 7.0), "far": (-0.9, 12.0)}
    earth, road = "#e3ba86", "#8d8794"
    p.add((p.lay(-70, 0.5, 60, 70), earth), marks=[*_ripples(p, 60, -11, -2.6, 2.4, 20, earth), *_ripples(p, 50, 1.9, 9, 2.4, 20, earth), *p.dabs(60, -9, 8, 2, 16, earth, k=0.24)], casts=False)
    a, b = -1.95, 1.35
    p.add((p.lay(a - 0.35, 0.5, b + 0.35, 70, 0.012), "#d2a878"), casts=False)
    p.add((p.lay(a, 0.5, b, 70, 0.02), road), marks=[*p.dabs(50, a, b - 0.4, 1.5, 16, road, 0.02, 0.16), *((p.lay(x, 0.5, x + 0.09, 70, 0.02), "#f6ecd6") for x in (a + 0.12, b - 0.21)), *((p.lay(-0.36, z, -0.24, z + 1.3, 0.02), "#f2c55c") for z in (1.6 + 2.9 * k for k in range(16)))], casts=False)
    _mesa(p, -22, 66, 15, 9.0, 0.4)
    _mesa(p, -5.5, 68, 8, 6.2, 0.55, "#c98a72")
    _mesa(p, 9, 64, 16, 7.6, 0.45)
    for k in range(9):                                                             # poles, smaller and smaller: they say how far it goes
        z = 7.2 + 5.6 * k
        with p.at(3.05, z):
            p.box(-0.07, 0, -0.07, 0.14, 5.2, 0.14, "#a9785a", side="#8f6350", casts=k < 3)
            p.box(-0.75, 4.55, -0.05, 1.5, 0.12, 0.1, "#a9785a", casts=k < 3)
            for x in (-0.65, 0.58):
                p.box(x, 4.67, -0.03, 0.07, 0.14, 0.06, "#fbf0d8", casts=False)
        for x in (-0.62, 0.62):
            p.wire((3.05 + x, 4.8, z - 5.6 if k else 1.2), (3.05 + x, 4.8, z), 0.45, 0.03)
    _cactus(p, -4.7, 8.6, 3.1, ((-1, 0.4, 0.4, 0.32), (1, 0.54, 0.32, 0.3)))
    _cactus(p, -8.4, 17, 3.3, ((1, 0.42, 0.4, 0.3),))
    _cactus(p, 5.6, 19, 3.2)
    _rock(p, -3.75, 7.7, 1.0, 0.5)
    _rock(p, -6.4, 12, 1.7, 0.8)
    _rock(p, 2.35, 5.7, 0.7, 0.34, "#dba07c")
    for x, z, h in ((-2.55, 6.6, 0.32), (-3.3, 5.4, 0.36), (-5.6, 9, 0.4), (1.95, 6.4, 0.34), (2.2, 9.5, 0.42), (-2.7, 10, 0.4), (1.9, 4.2, 0.26)):
        _tuft(p, x, z, h)
    with p.at(-3.25, 8.2):                                                         # a sign of the road: careful
        p.box(-0.04, 0, -0.04, 0.08, 1.5, 0.08, "#8c7f86")
        p.add(([(0, 1.28, -0.06), (0.5, 1.78, -0.06), (0, 2.28, -0.06), (-0.5, 1.78, -0.06)], "#efb94f"), marks=[([(-0.035, 1.68, -0.06), (0.035, 1.68, -0.06), (0.065, 2.04, -0.06), (-0.065, 2.04, -0.06)], "#4b4a63"), (p.front(-0.045, 1.52, 0.045, 1.61, -0.06), "#4b4a63")])
    p.street_lamp(-2.75, 9.4, h=4.4, reach=6.6, turn=180)                          # the only lamp of the road
    x, z = (4.6, 1.5) if p.light.sun[0] < 0 else (-5.4, 1.2)
    p.bough(x, 3.0, z, 3.2, 1.8)
    return p
