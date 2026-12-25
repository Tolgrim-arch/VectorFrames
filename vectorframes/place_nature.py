"""The things of the woods and of the sea: pines, great trees, rocks, ferns, a tent, a fire, water that runs, boats, a lighthouse. Pieces for a `Place` like those of place_streets.py (`p.pine(...)`, `p.campfire(...)`, `p.water(...)`)."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

from vectorframes.colour import mix, shadow
from vectorframes.place_rooms import BUTTER, CORAL, CREAM, INK, STEEL, TEAL, WHITE, light, method, piece
from vectorframes.place_streets import ring
from vectorframes.place_work import bar

if TYPE_CHECKING:
    from vectorframes.places import P3, Face, Place

PINE = ("#4f8070", "#6ba07a", "#93bd80")
WOODS = ("#5d8f74", "#86b56e", "#b6d078")
BARK, MOSS, ROCK, INDIGO = "#86655a", "#8fb35c", "#a9a6ad", "#4a679f"


# ----------------------------------------------------------------------------- the woods
@piece
def pine(self: Place, h: float = 6.0, w: float = 3.0, colors: Sequence[str] = PINE, tiers: int = 5, bark: str = BARK, **kw) -> None:
    """A fir: a trunk and floors of ragged branches, darker below each one."""
    r = self.r
    out: list[Face] = [([(-w * 0.045, 0, 0), (w * 0.045, 0, 0), (w * 0.03, h * 0.5, 0), (-w * 0.03, h * 0.5, 0)], bark)]
    for k in range(tiers):
        u = k / tiers
        y0, y1, q = h * (0.16 + 0.72 * u), h * (0.16 + 0.72 * u) + h * 0.34 * (1 - u * 0.35), w / 2 * (1 - u * 0.78)
        n = 7
        edge = [(-q + 2 * q * i / (2 * n), y0 + (h * 0.035 if i % 2 else -h * 0.012) + abs(i / n - 1) * h * 0.02 * -1 + r.uniform(-0.012, 0.012) * h, 0.0) for i in range(2 * n + 1)]
        top = (r.uniform(-0.02, 0.02) * w, min(h, y1), 0.0)
        out.append(([*edge, top], colors[0]))
        out.append(([*(tuple((a * 0.86 - w * 0.03 if c == 0 else a + h * 0.03 if c == 1 else a) for c, a in enumerate(e)) for e in edge[: n + 2]), (top[0], top[1] - h * 0.01, 0.0)], colors[1]))
        out.append(([*(tuple((a * 0.72 - w * 0.05 if c == 0 else a + h * 0.055 if c == 1 else a) for c, a in enumerate(e)) for e in edge[1: n - 1]), (top[0] - w * 0.01, top[1] - h * 0.05, 0.0)], colors[2]))
    self.add(*out, **{"of": "pine", **kw})


@piece
def big_tree(self: Place, h: float = 7.0, w: float = 0.8, color: str = BARK, moss: bool = True, roots: float = 1.0) -> None:
    """The trunk of a great tree of the woods, that goes out of the picture by the top, with its roots and its moss. Its leaves are for `crown`."""
    r = self.r
    left = [(-w * (0.5 + 1.0 * roots * (1 - v) ** 3 * (v < 1)) + r.uniform(-0.02, 0.02), v * h * 0.2) for v in (0, 0.3, 0.6, 1.0)] + [(-w * (0.5 - 0.12 * u) + r.uniform(-0.03, 0.03), h * (0.2 + 0.8 * u)) for u in (0.25, 0.5, 0.75, 1.0)]
    right = [(w * (0.5 + 0.8 * roots * (1 - v) ** 3) + r.uniform(-0.02, 0.02), v * h * 0.2) for v in (0, 0.3, 0.6, 1.0)] + [(w * (0.5 - 0.12 * u) + r.uniform(-0.03, 0.03), h * (0.2 + 0.8 * u)) for u in (0.25, 0.5, 0.75, 1.0)]
    marks: list[Face] = []
    for _ in range(int(h * 3)):                                                  # the grain of the bark
        x, y, L = r.uniform(-0.36, 0.36) * w, r.uniform(0.15, h * 0.95), r.uniform(0.25, 0.8)
        marks.append(([(x, y, 0), (x + 0.03, y + 0.02, 0), (x + 0.035 + r.uniform(-0.03, 0.03), y + L, 0), (x + 0.01, y + L, 0)], r.choice((shadow(color, 0.25), light(color, 0.16), light(color, 0.1)))))
    marks.append(([(x + w * 0.0, y, 0) for x, y in right] + [(x - w * 0.24, y, 0) for x, y in reversed(right)], shadow(color, 0.12)))
    if moss:
        marks += [([(-w * 1.6, 0, 0), (w * 1.6, 0, 0), *((w * (1.6 - 3.2 * k / 10), 0.16 + (0.12 if k % 2 else 0.0) + 0.2 * (k < 4), 0) for k in range(11))], MOSS)]
    self.add(([(x, y, 0.0) for x, y in left] + [(x, y, 0.0) for x, y in reversed(right)], color), marks=marks)


@piece
def rock(self: Place, w: float = 0.9, h: float = 0.55, color: str = ROCK, moss: bool = False) -> None:
    """A stone with its lit top."""
    r = self.r
    pts = [(math.cos(math.pi * k / 7) * w / 2 * r.uniform(0.92, 1.08), max(0.0, math.sin(math.pi * k / 7)) ** 0.75 * h * r.uniform(0.9, 1.06), 0.0) for k in range(8)]
    pts[0], pts[-1] = (w / 2, 0.0, 0.0), (-w / 2, 0.0, 0.0)
    m = [(x * 0.35 + r.uniform(-0.03, 0.03) * w, y * 0.62, 0.0) for x, y, _ in pts[1:-1]]
    self.add((pts, color), marks=[([*pts[1:-1], *reversed(m)], light(color, 0.35)), ([pts[0], pts[1], pts[2], m[1], (w * 0.2, 0, 0)], shadow(color, 0.12)), *([([*pts[2:-2], *((x, y - h * (0.16 if k % 2 else 0.28), z) for k, (x, y, z) in enumerate(reversed(pts[2:-2])))], MOSS)] if moss else [])])


@piece
def tuft(self: Place, w: float = 0.6, h: float = 0.4, n: int = 13, colors: Sequence[str] = WOODS, flower: str = "") -> None:
    """Blades of grass that open; flower: a colour for some at their tips."""
    r, out = self.r, []
    for i in range(n):
        u = (i + 0.5) / n * 2 - 1
        x, tx, t = u * w * 0.28, u * w * 0.55 + r.uniform(-0.04, 0.04), h * (1 - 0.45 * abs(u)) * r.uniform(0.75, 1.05)
        b = w * 0.045
        out.append(([(x - b, 0, 0), (x + b, 0, 0), ((x + tx) / 2 + b * 0.7, t * 0.6, 0), (tx, t, 0), ((x + tx) / 2 - b * 0.7, t * 0.6, 0)], colors[(i * 2) % len(colors)]))
        if flower and i % 3 == 1:
            out += [(ring(tx, t, 0, w * 0.075, 8), flower), (ring(tx, t, 0, w * 0.03, 6), BUTTER)]
    self.add(*out, of="leaf")


@piece
def fern(self: Place, w: float = 1.0, h: float = 0.7, n: int = 7, colors: Sequence[str] = ("#4f8a68", "#74a866", "#a3c66c")) -> None:
    """A fern: bows of small leaves that come out of one point."""
    out: list[Face] = []
    for i in range(n):
        u = (i + 0.5) / n * 2 - 1
        c = colors[i % len(colors)]
        top = h * (1.05 - 0.55 * abs(u))
        at = lambda t, u=u, top=top: (u * w * 0.5 * t ** 0.8, top * (1.7 * t - 0.95 * t * t))
        for k in range(1, 9):
            t = k / 9
            (x, y), (x2, y2) = at(t), at(t + 0.05)
            d = math.hypot(x2 - x, y2 - y) or 1
            nx, ny, L = -(y2 - y) / d, (x2 - x) / d, h * 0.2 * math.sin(math.pi * min(1.0, t + 0.12))
            for s in (-1, 1):
                tip = (x + nx * s * L + (x2 - x) / d * L * 0.6, y + ny * s * L + (y2 - y) / d * L * 0.6)
                out.append(([(x, y, 0), ((x + tip[0]) / 2 + (x2 - x) / d * 0.025, (y + tip[1]) / 2 + (y2 - y) / d * 0.025, 0), (tip[0], tip[1], 0), ((x + tip[0]) / 2 - (x2 - x) / d * 0.025, (y + tip[1]) / 2 - (y2 - y) / d * 0.025, 0)], c))
    self.add(*out, of="leaf")


@piece
def mushrooms(self: Place, h: float = 0.22, color: str = CORAL, n: int = 3) -> None:
    for i in range(n):
        x, s = (i - (n - 1) / 2) * h * 0.85, h * (1.0, 0.65, 0.8)[i % 3]
        cap = [(x + math.cos(math.pi * k / 10) * s * 0.52, s * 0.52 + math.sin(math.pi * k / 10) * s * 0.48, 0.0) for k in range(11)]
        self.add(([(x - s * 0.12, 0, 0), (x + s * 0.14, 0, 0), (x + s * 0.09, s * 0.6, 0), (x - s * 0.09, s * 0.6, 0)], CREAM), (cap, color), *((ring(x + u * s, s * v, 0, s * 0.07, 8), CREAM) for u, v in ((-0.22, 0.7), (0.05, 0.85), (0.27, 0.64))))


@piece
def log(self: Place, w: float = 1.4, r: float = 0.17, color: str = BARK, cut: str = "#e3bd8c") -> None:
    """A trunk that lies along x: a seat by the fire."""
    n = 12
    at = lambda k: (r - math.cos(math.tau * k / n) * r, r - math.sin(math.tau * k / n) * r)          # y, z
    for k in range(n):
        (y0, z0), (y1, z1) = at(k), at(k + 1)
        c = light(color, 0.18) if 4 <= k < 7 else shadow(color, 0.08 * (k % 2))
        self.add(([(-w / 2, y0, z0), (w / 2, y0, z0), (w / 2, y1, z1), (-w / 2, y1, z1)], c))
    for x in (-w / 2, w / 2):
        side = lambda q, x=x: [(x, r + math.cos(math.tau * k / 16) * r * q, r + math.sin(math.tau * k / 16) * r * q) for k in range(16)]
        self.add((side(1.0), cut), marks=[(side(0.7), shadow(cut, 0.14)), (side(0.6), cut), (side(0.3), shadow(cut, 0.14)), (side(0.2), cut)])


@piece
def stump(self: Place, h: float = 0.42, r: float = 0.24, color: str = BARK, cut: str = "#e3bd8c") -> None:
    self.drum(0, 0, r, r * 1.2, h, color, top=cut, r2=r, n=16, bands=((0.3, 0.34, shadow(color, 0.2)), (0.62, 0.66, shadow(color, 0.2))))
    self.add(*(([(math.cos(math.tau * k / 16) * r * q, h + 0.004, r + math.sin(math.tau * k / 16) * r * q) for k in range(16)], c) for q, c in ((0.72, shadow(cut, 0.14)), (0.6, cut), (0.34, shadow(cut, 0.14)), (0.22, cut))), casts=False)


@piece
def campfire(self: Place, r: float = 0.42, h: float = 0.75, lit: bool = True) -> None:
    """A fire in its ring of stones, with sparks that go up for ever. It gives no light by itself: put two `p.lamp(..., always=True)` over it."""
    from vectorframes.places import Glow

    flat = lambda q: [(math.cos(math.tau * k / 20) * q, 0.006, r + math.sin(math.tau * k / 20) * q) for k in range(20)]
    self.add((flat(r * 1.0), "#7d6a68"), marks=[(flat(r * 0.7), "#5b4d55")], casts=False)
    n = 11
    for k in sorted(range(n), key=lambda k: -math.sin(math.tau * k / n)):
        a = math.tau * k / n
        if math.sin(a) > -0.2:
            self.rock(math.cos(a) * r, r + math.sin(a) * r, r * 0.52, r * 0.32, "#a39fa8")
    for t in (-0.62, 0.0, 0.62):                                                 # the wood, like a tent
        self.add(bar((-t * r * 1.1, 0.03), (t * r * 0.55, h * 0.46), r + abs(t) * 0.05, 0.075, "#8a5f4c"), bar((t * r * 1.1, 0.03), (t * r * -0.4, h * 0.44), r + 0.03, 0.065, "#a06f55"))
    if lit:
        def flame(s: float, x: float, z: float, c: str, lean: float = 0.0) -> None:
            q = [(0, 0), (0.3, 0.06), (0.42, 0.26), (0.32, 0.46), (0.36, 0.62), (0.16, 0.56), (0.1, 0.78), (0.02, 1.0), (-0.12, 0.72), (-0.16, 0.5), (-0.32, 0.6), (-0.4, 0.3), (-0.28, 0.06)]
            self.add(([(x + (u + lean * v) * h * s * 0.92, 0.05 + v * h * s, z) for u, v in q], Glow(c)), casts=False)

        flame(1.12, 0.0, r - 0.02, "#e8693f", 0.06)
        flame(0.82, 0.02, r - 0.04, "#f59a45", -0.05)
        flame(0.54, -0.01, r - 0.06, "#ffd36a", 0.05)
        flame(0.28, 0.01, r - 0.08, "#fff3c4")
        for i in range(5):
            x, s = self.r.uniform(-0.3, 0.3), self.r.uniform(0.014, 0.026)
            with self.moving(0.45 + 0.09 * i, 1.7, (0.12 * (i - 2), 1.0, 0.0)):
                y = h * 0.8 + self.r.uniform(0, 0.4)
                self.add(([(x, y - s, r), (x + s, y, r), (x, y + s, r), (x - s, y, r)], Glow("#ffcf6a")))
    for k in sorted(range(n), key=lambda k: -math.sin(math.tau * k / n)):
        a = math.tau * k / n
        if math.sin(a) <= -0.2:
            self.rock(math.cos(a) * r, r + math.sin(a) * r, r * 0.56, r * 0.36, "#b3aeb5")


@piece
def tent(self: Place, w: float = 2.4, h: float = 1.55, d: float = 2.4, color: str = "#e9a24f", other: str = CREAM, lit: float = 1.0) -> None:
    """A tent with its door open towards the viewer; at night there is a light in it."""
    a, b = -w / 2, w / 2
    inside = self.glow(shadow(color, 0.42), "#ffdc94", lit)
    for s, x in ((-1, a), (1, b)):
        q = [(x, 0, 0), (0, h, 0), (0, h, d), (x, 0, d)]
        self.add((q, self.glow(color, mix(color, "#ffd98c", 0.4), lit * 0.8)), marks=[([(x, 0, d * u), (0, h, d * u), (0, h, d * u + 0.12), (x, 0, d * u + 0.12)], other) for u in (0.3, 0.68)])
        self.add(bar((x * 1.32, 0.0), (x * 0.92, h * 0.16), 0.0, 0.02, CREAM), casts=False)
        self.box(x * 1.32 - 0.02, 0, -0.02, 0.04, 0.12, 0.04, INK)
    self.add(([(a, 0, 0), (b, 0, 0), (0, h, 0)], self.glow(light(color, 0.12), mix(color, "#ffe0a0", 0.35), lit * 0.8)), marks=[([(a * 0.52, 0, 0), (b * 0.52, 0, 0), (0, h * 0.8, 0)], inside), ([(a * 0.52, 0, 0), (a * 0.36, 0, 0), (a * 0.08, h * 0.44, 0), (0, h * 0.8, 0)], other), ([(b * 0.52, 0, 0), (b * 0.36, 0, 0), (b * 0.08, h * 0.44, 0), (0, h * 0.8, 0)], other), ([(a * 0.34, 0, 0), (b * 0.34, 0, 0), (b * 0.26, 0.16, 0), (a * 0.26, 0.16, 0)], self.glow(TEAL, mix(TEAL, "#ffe0a0", 0.4), lit))])
    self.box(-0.025, h - 0.06, -0.08, 0.05, 0.12, d + 0.16, shadow(color, 0.2))


@piece
def signpost(self: Place, words: Sequence[str] = ("森", "川"), h: float = 1.7, color: str = "#c98f62", lamp: bool = False) -> None:
    """A post with arrows of wood: the first looks to the right, the second to the left. lamp: a small lantern hangs from it, that only shines."""
    self.box(-0.05, 0, 0, 0.1, h, 0.1, shadow(color, 0.25))
    for i, word in enumerate(words):
        s, y = (1, -1)[i % 2], h - 0.42 - i * 0.36
        q = [(-0.32 * s, y), (0.42 * s, y), (0.58 * s, y + 0.14), (0.42 * s, y + 0.28), (-0.32 * s, y + 0.28)]
        self.add(([(x, v, -0.03) for x, v in q], color), marks=[([(x, v, -0.03) for x, v in ((-0.32 * s, y), (0.42 * s, y), (0.44 * s, y + 0.03), (-0.32 * s, y + 0.03))], shadow(color, 0.2)), *self.write(word, 0.06 * s, y + 0.05, -0.03, 0.19, CREAM, wide=0.62)])
    if lamp:
        self.box(-0.62, h - 0.05, 0.02, 0.6, 0.05, 0.05, shadow(color, 0.25))
        self.box(-0.69, h - 0.44, -0.05, 0.18, 0.05, 0.18, INK)
        self.box(-0.675, h - 0.39, -0.035, 0.15, 0.22, 0.15, self.glow("#f3e2b4", "#ffe09a"))
        self.box(-0.7, h - 0.17, -0.06, 0.2, 0.05, 0.2, INK)


@method
def fireflies(self: Place, n: int, a: float, b: float, g: float, i: float, low: float = 0.4, high: float = 2.4, size: float = 0.022) -> None:
    """Small lights in the air when it is dark, that go up very slowly."""
    if self.light.lamps < 0.9:
        return
    from vectorframes.places import Glow

    r = self.r
    for k in range(n):
        x, y, z, s = r.uniform(a, b), r.uniform(low, high), r.uniform(g, i), size * r.uniform(0.7, 1.2)
        with self.moving(r.uniform(0.04, 0.1), 0.5, (r.uniform(-0.8, 0.8), 1.0, 0.0)):
            self.add((ring(x, y, z, s * 2.2, 10), Glow("#c9b87a")), (ring(x, y, z, s, 10), Glow("#fff0a8" if k % 3 else "#d9f7a4")))


# ----------------------------------------------------------------------------- water
@method
def glints(self: Place, n: int, a: float, b: float, g: float, i: float, y: float, water: str = "#8cc3cb", speed: float = 0.0, long: tuple[float, float] = (0.4, 1.4), thick: float = 0.045, tones: Sequence[str] = ("#ffffff", "#ffffff", "#4f86a8")) -> None:
    """Touches of light on water at height y. speed: they go to the right (or to the left, if negative), repeated so that nobody sees the seam."""
    r, out = self.r, []
    for _ in range(n):
        x, z = r.uniform(a, b), g + (i - g) * r.random() ** 1.4
        k = 1 + (z - g) * 0.06
        w = r.uniform(*long) * k
        out.append(([(x, y, z), (x + w * 0.5, y, z - thick * k * 0.5), (x + w, y, z), (x + w * 0.5, y, z + thick * k * 0.5)], mix(water, r.choice(tones), r.uniform(0.25, 0.6))))
    if not speed:
        self.add(*out, casts=False)
        return
    span = b - a
    with self.moving(speed, span):
        for k in (-1, 0, 1):
            self.add(*(([(x + k * span, v, z) for x, v, z in q], c) for q, c in out), casts=False)


@method
def foam(self: Place, line: Sequence[tuple[float, float]], y: float, w: float = 0.25, color: str = "#f7f4ea", rows: int = 2) -> None:
    """The white edge of the water along a line of (x, z), nearer the viewer the first."""
    for k in range(rows):
        q = [(x, z + k * w * 2.4 + self.r.uniform(-0.08, 0.08) * (1 + 3 * w)) for x, z in line]
        t = w * (1 - 0.35 * k)
        self.add(([(x, y + 0.004 + k * 0.001, z - t * (0.5 + 0.5 * (i % 2))) for i, (x, z) in enumerate(q)] + [(x, y + 0.004 + k * 0.001, z + t * 0.5) for x, z in reversed(q)], mix(color, "#8cc3cb", 0.28 * k)), casts=False)


# ----------------------------------------------------------------------------- the sea
@piece
def lighthouse(self: Place, h: float = 8.0, r: float = 1.1, color: str = "#f7efe0", band: str = CORAL, beam: bool = True) -> None:
    """A white lighthouse with its red bands; at night its lamp shines and throws two rays."""
    from vectorframes.places import Glow

    self.drum(0, 0, r, r * 1.35, h * 0.06, "#cfc6bb", n=24)
    self.drum(0, h * 0.06, r, r, h * 0.7, color, r2=r * 0.66, n=24, bands=((0.2, 0.38, band), (0.6, 0.78, band)))
    self.box(-0.22, h * 0.06, -0.1, 0.44, 0.9, 0.12, INK)
    for y in (0.36, 0.56):
        self.box(-0.13, h * y, r * 0.2, 0.26, 0.36, 0.1, self.glow("#6f8ba8", "#ffd58c"))
    self.drum(0, h * 0.76, r, r * 0.95, h * 0.025, INK, n=24)
    for k in range(9):
        a = math.pi * k / 8
        self.box(math.cos(a) * r * 0.9 - 0.02, h * 0.785, r - math.sin(a) * r * 0.9, 0.04, h * 0.055, 0.04, INK)
    self.drum(0, h * 0.785, r, r * 0.52, h * 0.1, self.glow("#a9cfdb", "#fff0b4"), n=18, bands=((0.0, 0.08, INK), (0.92, 1.0, INK)))
    self.drum(0, h * 0.885, r, r * 0.66, h * 0.09, band, r2=0.05, n=20)
    self.drum(0, h * 0.97, r, 0.05, h * 0.04, INK, n=8)
    if beam and self.light.lamps > 0.9:
        for s in (-1, 1):
            for k, c in ((1.0, "#4a5288"), (0.62, "#6a6d98")):
                self.add(([(0, h * 0.815, r + 0.1), (s * h * 2.2 * k, h * (0.835 + 0.17 * k), r + 0.1), (s * h * 2.2 * k, h * (0.835 - 0.1 * k), r + 0.1), (0, h * 0.855, r + 0.1)], Glow(c)), casts=False, takes=False)


@piece
def fishing_boat(self: Place, name: str = "なみ丸", color: str = WHITE, below: str = INDIGO, trim: str = CORAL) -> None:
    """A small boat of fishermen from the side, its bow to the left (5.4 m), with its cabin and its bulbs for the squid. y: the water."""
    hull = [(-2.9, 1.05), (-2.2, 0.72), (2.3, 0.62), (2.45, 0.0), (2.3, -0.3), (-1.9, -0.3), (-2.5, 0.4)]
    for z in (1.5, 0.0):
        self.add(([(x, y, z) for x, y in hull], color), marks=[] if z else [([(x, y, z) for x, y in ((-2.36, 0.24), (2.44, 0.12), (2.3, -0.3), (-1.9, -0.3))], below), ([(x, y, z) for x, y in ((-2.9, 1.05), (-2.2, 0.72), (2.3, 0.62), (2.32, 0.52), (-2.18, 0.61), (-2.82, 0.93))], trim), *self.write(name, -1.2, 0.3, 0.0, 0.24, INK), *((ring(x, 0.42, 0, 0.11, 12), INK) for x in (0.6, 1.3, 2.0))])
    self.add(([(-2.9, 1.05, 0.75), (-2.2, 0.68, 0.0), (2.3, 0.58, 0.0), (2.3, 0.58, 1.5), (-2.2, 0.68, 1.5)], "#d9b98c"))
    self.box(0.2, 0.6, 0.3, 1.35, 1.25, 0.9, color, side=shadow(color, 0.12), marks=[(self.front(0.3, 1.2, 0.72, 1.65, 0.3), self.glow("#6f8ba8", "#ffdc98")), (self.front(0.82, 1.2, 1.24, 1.65, 0.3), self.glow("#6f8ba8", "#ffdc98")), (self.front(0.2, 0.6, 1.55, 0.72, 0.3), trim)])
    self.box(0.05, 1.85, 0.2, 1.65, 0.09, 1.1, trim, top=light(trim, 0.2))
    self.box(0.85, 1.94, 0.7, 0.07, 1.5, 0.07, STEEL)
    self.box(-2.1, 0.7, 0.7, 0.07, 1.9, 0.07, STEEL)
    self.wire((-2.06, 2.55, 0.7), (0.88, 3.3, 0.7), 0.12, 0.02, INK)
    for k in range(6):
        x = -1.7 + k * 0.42
        y = 2.55 + (x + 2.06) / 2.94 * 0.75 - 4 * 0.12 * ((x + 2.06) / 2.94) * (1 - (x + 2.06) / 2.94)
        self.drum(x, y - 0.24, 0.73, 0.075, 0.2, self.glow("#e9e6d6", "#fff2b4"), r2=0.04, n=10)
    self.add(([(0.92, 3.42, 0.7), (1.5, 3.3, 0.7), (0.92, 3.1, 0.7)], trim), casts=False)
    for x in (-1.4, 1.95):
        self.box(x, 0.12, -0.12, 0.16, 0.34, 0.12, INK)


@piece
def rowboat(self: Place, color: str = TEAL, w: float = 2.4) -> None:
    """A small boat on the sand or on the water, from the side."""
    k = w / 2.4
    q = lambda *ps: [(x * k, y * k, 0.0) for x, y in ps]
    self.add(([(x, y, 0.7 * k) for x, y, _ in q((-1.25, 0.62), (1.2, 0.56), (0.95, 0.0), (-0.85, 0.0))], shadow(color, 0.3)))
    self.add((q((-1.3, 0.6), (-0.6, 0.47), (0.6, 0.45), (1.22, 0.54), (0.98, 0.0), (-0.85, 0.0)), color), marks=[(q((-1.3, 0.6), (-0.6, 0.47), (0.6, 0.45), (1.22, 0.54), (1.18, 0.44), (0.6, 0.35), (-0.6, 0.37), (-1.22, 0.48)), CREAM), (q((-1.05, 0.26), (1.1, 0.24), (1.08, 0.2), (-1.02, 0.22)), shadow(color, 0.2))])
    self.add(([(-0.9 * k, 0.5 * k, 0.3), (-0.86 * k, 0.56 * k, 0.3), (1.6 * k, 1.0 * k, 0.3), (1.62 * k, 0.94 * k, 0.3)], "#c98f62"), casts=False)


@piece
def gull(self: Place, s: float = 0.5, wings: float = 0.5) -> None:
    """A gull that flies; y: its height."""
    q = lambda *ps: [(x * s, y * s, 0.0) for x, y in ps]
    self.add((q((-0.3, 0), (0.0, -0.1), (0.34, 0.02), (0.06, 0.1)), WHITE), (q((-0.06, 0.06), (0.12, 0.05), (-0.35, 0.28 + wings * 0.3), (-0.95, 0.12 + wings * 0.45), (-0.4, 0.16 + wings * 0.2)), "#dfe4ea"), (q((-0.04, 0.06), (0.14, 0.05), (0.5, 0.3 + wings * 0.3), (1.0, 0.1 + wings * 0.5), (0.5, 0.18 + wings * 0.2)), WHITE), (q((0.84, 0.13 + wings * 0.42), (1.0, 0.1 + wings * 0.5), (0.72, 0.22 + wings * 0.4)), INK), (q((-0.3, 0.03), (-0.44, -0.02), (-0.3, -0.03)), BUTTER), casts=False)


@piece
def fish_crate(self: Place, w: float = 0.62, d: float = 0.42, h: float = 0.2, color: str = "#8fc1d6", fish: Sequence[str] = ("#a9b9cc", "#e98f7a", "#8fa6c4")) -> None:
    """A box of the market with fish on ice."""
    self.box(-w / 2, 0, 0, w, h, d, color, side=shadow(color, 0.12), top="#eaf4f5", marks=[(self.front(-w / 2 + 0.05, h * 0.3, w / 2 - 0.05, h * 0.42, 0), shadow(color, 0.18))])
    for i in range(3):
        z, c = 0.07 + i * d * 0.29, fish[i % len(fish)]
        y, s = h + 0.004, 1 if i % 2 else -1
        body = [(math.cos(math.tau * k / 14) * w * 0.3, y + 0.035 + math.sin(math.tau * k / 14) * 0.04, z) for k in range(14)]
        self.add((body, c), ([(s * w * 0.27, y + 0.035, z), (s * w * 0.42, y + 0.09, z), (s * w * 0.42, y - 0.005, z)], c), (ring(-s * w * 0.2, y + 0.045, z, 0.012, 8), INK), casts=False)


@piece
def buoys(self: Place, n: int = 3, h: float = 1.5, colors: Sequence[str] = (CORAL, BUTTER, TEAL)) -> None:
    """Floats that hang from a rope, on a wall or a rail; y: the ground, h: the height of the rope."""
    for i in range(n):
        x = (i - (n - 1) / 2) * 0.3
        self.box(x - 0.008, h - 0.35 - 0.12 * (i % 2), -0.03, 0.016, 0.36 + 0.12 * (i % 2), 0.016, CREAM, casts=False)
        y = h - 0.62 - 0.12 * (i % 2)
        self.add(([(x + math.cos(math.tau * k / 16) * 0.12, y + 0.12 + math.sin(math.tau * k / 16) * 0.16, -0.04) for k in range(16)], colors[i % len(colors)]), marks=[(self.front(x - 0.12, y + 0.09, x + 0.12, y + 0.15, -0.04), CREAM)])


@piece
def net(self: Place, w: float = 1.8, h: float = 1.3, color: str = "#6fa39a", floats: str = CORAL) -> None:
    """A net put to dry between two posts."""
    for x in (-w / 2, w / 2):
        self.box(x - 0.04, 0, 0, 0.08, h + 0.15, 0.08, "#a9795a")
    sag = lambda u, k: h - 0.08 - k * h * 0.72 - 4 * (0.1 + 0.06 * k) * u * (1 - u)
    out: list[Face] = []
    m, n = 16, 8
    pt = lambda i, j: (-w / 2 + w * i / m, sag(i / m, j / n), 0.02)
    for i in range(m):
        for j in range(n):
            a, b = (pt(i, j), pt(i + 1, j + 1)) if (i + j) % 2 else (pt(i + 1, j), pt(i, j + 1))
            out.append(bar(a[:2], b[:2], 0.02, 0.014, color))
    top: list[P3] = [pt(i, 0) for i in range(m + 1)]
    self.add(*out, (top + [(x, y + 0.03, z) for x, y, z in reversed(top)], shadow(color, 0.2)), *((ring(pt(i, 0)[0], pt(i, 0)[1] + 0.01, 0.0, 0.05, 10), floats) for i in range(1, m, 3)))


@piece
def bollard(self: Place, color: str = BUTTER) -> None:
    self.drum(0, 0, 0.16, 0.15, 0.32, color, n=14)
    self.drum(0, 0.32, 0.16, 0.2, 0.09, shadow(color, 0.12), top=light(color, 0.25), n=14)


@piece
def pier(self: Place, w: float = 1.5, d: float = 8.0, h: float = 0.9, color: str = "#c99a72") -> None:
    """A jetty of boards that goes away from the viewer; y: its boards, h: how long its legs are."""
    n = int(d / 0.24)
    for k in range(n):
        z = k * d / n
        self.add((self.lay(-w / 2, z, w / 2, z + d / n - 0.02, 0.0), mix(color, self.r.choice(("#f3cf9c", "#8f5b45", "#d9b48c")), self.r.uniform(0.08, 0.35))))
    self.add((self.front(-w / 2, -0.12, w / 2, 0.0, 0.0), shadow(color, 0.25)))
    for x in (-w / 2, w / 2):
        self.add(([(x, -0.14, 0), (x, 0, 0), (x, 0, d), (x, -0.14, d)], shadow(color, 0.2)))
        for k in range(int(d / 1.8) + 1):
            self.box(x - 0.08, -h, k * 1.8, 0.16, h + 0.42, 0.16, shadow(color, 0.18), top=light(color, 0.3))
