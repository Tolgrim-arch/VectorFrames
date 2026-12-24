"""What stands in a street, a station or the grounds of a temple: more methods of a `Place` (`p.building(...)`, `p.torii(...)`, `p.taxi(...)`), placed as the furniture of place_rooms.py: x and z, with `turn` and `y`.
Metres and colours of daylight; no light here. Names on signs are invented: no brand of anybody."""

from __future__ import annotations

import itertools
import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

from vectorframes.colour import mix, shadow
from vectorframes.place_rooms import BUTTER, CORAL, CREAM, DARK, INK, PALE, STEEL, TEAL, WHITE, WOOD, light, piece

if TYPE_CHECKING:
    from vectorframes.places import Face, Place

VERMILION, STONE, SLATE = "#dd6a4a", "#cbbfb2", "#7f8fb0"


def ring(x: float, y: float, z: float, r: float, n: int = 20, sy: float = 1.0) -> list:
    return [(x + math.cos(math.tau * k / n) * r, y + math.sin(math.tau * k / n) * r * sy, z) for k in range(n)]


def hoop(x: float, y: float, z: float, r: float, thick: float, color: str, n: int = 14) -> list[Face]:
    """A ring with its hole, as n pieces."""
    at = lambda k, q: (x + math.cos(math.tau * k / n) * q, y + math.sin(math.tau * k / n) * q, z)
    return [([at(k, r), at(k + 1, r), at(k + 1, r - thick), at(k, r - thick)], color) for k in range(n)]


def turned(p: Place, a: float, b: float, y0: float, y1: float, z0: float, z1: float, color: str, n: int = 6, **kw) -> None:
    """A beam along x whose section is a bow: the back of a roof, a pipe."""
    for k in range(n):
        u, v = math.pi * k / n, math.pi * (k + 1) / n
        at = lambda q: ((z0 + z1) / 2 - math.cos(q) * (z1 - z0) / 2, y0 + math.sin(q) * (y1 - y0))
        (g, e), (i, f) = at(u), at(v)
        p.add(([(a, e, g), (b, e, g), (b, f, i), (a, f, i)], light(color, 0.08 * k)), **kw)


@piece
def building(self: Place, w: float = 5.0, h: float = 9.0, d: float = 5.0, color: str = "#ecd8b6", floors: int = 3, cols: int = 3, base: float = 0.0, glass: str = "#6d88a8", frame: str = CREAM, awake: float = 0.55, roof: str | None = None, sides: bool = True, balcony: bool = False, casts: bool = True, far: float = 0.0) -> None:
    """A block of flats or offices, from x -w/2 to w/2: rows of windows over a base of `base` metres that is left free for a shop. awake: how many windows are lit at night. far: 0 to .5, into the haze."""
    r = self.r
    step = (h - base - 0.35) / floors

    def windows(width: float, n: int, x0: float) -> list[Face]:
        out, pitch = [], width / n
        for j in range(floors):
            y0, y1 = base + j * step + step * 0.28, base + j * step + step * 0.86
            out.append((self.front(x0, base + j * step, x0 + width, base + j * step + 0.07, 0), mix(color, "#8f7a72", 0.3)))
            for i in range(n):
                a, b = x0 + pitch * (i + 0.17), x0 + pitch * (i + 0.83)
                on = 1.0 if r.random() < awake else 0.0
                warm = r.choice(("#ffd98c", "#ffc877", "#ffe9b8", "#cfe6ee"))
                out += [(self.front(a - 0.06, y0 - 0.06, b + 0.06, y1 + 0.06, 0), frame), (self.front(a, y0, b, y1, 0), self.glow(glass, warm, on)),
                        ([(a + (b - a) * 0.12, y0, 0), (a + (b - a) * 0.38, y0, 0), (a + (b - a) * 0.72, y1, 0), (a + (b - a) * 0.46, y1, 0)], self.glow(light(glass, 0.3), light(warm, 0.3), on)), (self.front((a + b) / 2 - 0.025, y0, (a + b) / 2 + 0.025, y1, 0), frame)]
                if r.random() < 0.3:
                    out.append((self.front(a, y0, a + (b - a) * 0.3, y1, 0), self.glow(light(r.choice((CORAL, TEAL, BUTTER)), 0.4), "#ffcf94", on)))
        return out

    tone = self.streaks(int(w * 2), -w / 2, w / 2, 0.2, h, 0, color, 0.12)
    kw = {"casts": casts, "far": far}
    self.add((self.front(-w / 2, 0, w / 2, h, 0), color), marks=[*tone, *windows(w, cols, -w / 2), (self.front(-w / 2, h - 0.22, w / 2, h, 0), light(color, 0.3))], out=(0, 0, -1), **kw)
    n = max(1, round(cols * d / w))
    for x, out, tilt in ((-w / 2, (-1, 0, 0), 0.1), (w / 2, (1, 0, 0), 0.1)):
        q = [(x, 0, 0), (x, 0, d), (x, h, d), (x, h, 0)]
        self.add((q, shadow(color, tilt)), marks=self.on_side(windows(d, n, 0), x) if sides else (), out=out, **kw)
    self.add((self.lay(-w / 2, 0, w / 2, d, h), roof or shadow(color, 0.2)), out=(0, 1, 0), **kw)
    if balcony:
        for j in range(floors):
            y = base + j * step
            self.box(-w / 2 + 0.2, y, -0.6, w - 0.4, 0.09, 0.6, light(color, 0.2), **kw)
            self.box(-w / 2 + 0.2, y + 0.09, -0.6, w - 0.4, 0.7, 0.05, light(color, 0.35), marks=[(self.front(-w / 2 + 0.3 + i * 0.16, y + 0.14, -w / 2 + 0.36 + i * 0.16, y + 0.72, -0.6), shadow(color, 0.1)) for i in range(int((w - 0.6) / 0.16))], **kw)


@piece
def awning(self: Place, w: float, deep: float = 0.85, drop: float = 0.42, color: str = TEAL, other: str = CREAM, n: int = 0) -> None:
    """A canvas with stripes over a shop: `y` is where it meets the wall."""
    n = n or max(5, round(w / 0.32) | 1)
    st, a0, zz = w / n, -w / 2, -deep
    self.add(([(a0, -drop, zz), (-a0, -drop, zz), (-a0, 0, 0), (a0, 0, 0)], other), marks=[([(a0 + i * st, -drop, zz), (a0 + (i + 1) * st, -drop, zz), (a0 + (i + 1) * st, 0, 0), (a0 + i * st, 0, 0)], color) for i in range(0, n, 2)])
    self.add(*(([(a0 + i * st, -drop, zz), *[(a0 + (i + 0.5 - 0.5 * math.cos(math.pi * k / 8)) * st, -drop - 0.13 - 0.08 * math.sin(math.pi * k / 8), zz) for k in range(9)], (a0 + (i + 1) * st, -drop, zz)], color if i % 2 == 0 else other) for i in range(n)))
    for x in (a0, -a0):
        self.add(([(x, -drop, zz), (x, 0, 0), (x, -drop, 0)], shadow(color, 0.15)), casts=False)


@piece
def pole(self: Place, h: float = 7.5, arms: int = 2, box: bool = True, stripes: bool = True, color: str = "#b3a7a0") -> None:
    """A pole of electric wires with its transformer."""
    self.drum(0, 0, 0, 0.13, h, color, r2=0.09, n=10, bands=((0.02, 0.02 + 0.9 / h, BUTTER), (0.02 + 0.2 / h, 0.02 + 0.4 / h, INK), (0.02 + 0.6 / h, 0.02 + 0.8 / h, INK)) if stripes else ())
    for k in range(arms):
        y = h - 0.4 - k * 0.55
        self.box(-0.85, y, -0.06, 1.7, 0.09, 0.09, "#8c7f86")
        for x in (-0.75, -0.35, 0.35, 0.75):
            self.box(x - 0.03, y + 0.09, -0.04, 0.06, 0.13, 0.06, CREAM)
    if box:
        self.drum(0.42, h - 2.6, -0.02, 0.22, 0.6, "#a9b3bf", top="#c3ccd4", n=12, bands=((0.85, 0.95, "#8b97a6"), (0.1, 0.2, "#8b97a6")))
        self.box(0.05, h - 2.2, -0.05, 0.3, 0.07, 0.07, "#8c7f86")


@piece
def street_lamp(self: Place, h: float = 4.6, reach: float = 6.4, power: float = 1.0, color: str = INK, lit: bool = True, halo: float = 1.0) -> None:
    """A street lamp with its arm to the viewer's left; turn it to send it elsewhere."""
    self.drum(0, 0, 0, 0.08, 0.5, color, n=8)
    self.box(-0.035, 0.5, -0.035, 0.07, h - 0.5, 0.07, color)
    self.box(-0.7, h - 0.06, -0.03, 0.72, 0.06, 0.06, color)
    self.box(-0.86, h - 0.12, -0.12, 0.4, 0.09, 0.24, color)
    self.box(-0.82, h - 0.155, -0.09, 0.32, 0.035, 0.18, self.glow("#e9e2cf", "#fff0c2"), casts=False)
    if lit:
        self.lamp(-0.66, h - 0.2, 0, "#ffcf87", reach=reach, power=power, halo=halo)


@piece
def vending(self: Place, color: str = CORAL, w: float = 0.95, h: float = 1.86, lamp: bool = True) -> None:
    """A machine of drinks: rows of cans that shine at night."""
    a = -w / 2
    self.box(a, 0, 0, w, h, 0.62, color, side=shadow(color, 0.08), top=light(color, 0.25), marks=[
        (self.front(a + 0.09, h * 0.43, a + w * 0.9, h * 0.94, 0), self.glow("#d7ecec", "#f2fbff")),
        *[(self.front(a + 0.14 + i * w * 0.152, h * (0.46 + j * 0.16), a + 0.14 + (i + 0.62) * w * 0.152, h * (0.565 + j * 0.16), 0), self.glow(c := (TEAL, BUTTER, "#7f9fc9", CORAL, "#8f8aa6")[(i * 3 + j) % 5], c)) for i in range(5) for j in range(3)],
        (self.front(a + 0.09, h * 0.1, a + w * 0.63, h * 0.225, 0), shadow(color, 0.5)), (self.front(a + w * 0.72, h * 0.24, a + w * 0.86, h * 0.37, 0), CREAM)])
    if lamp:
        self.lamp(0, h * 0.7, -0.12, "#c5ecff", reach=2.6, power=0.8, aim=(0, -0.55, -1))


@piece
def bench(self: Place, w: float = 1.5, color: str = "#dba06c", legs: str = INK, back: bool = True) -> None:
    for x in (-w / 2 + 0.12, w / 2 - 0.2):
        self.box(x, 0, 0.05, 0.07, 0.42, 0.36, legs)
        if back:
            self.box(x, 0.42, 0.4, 0.07, 0.44, 0.05, legs)
    for k in range(3):
        self.box(-w / 2, 0.42, k * 0.15, w, 0.045, 0.125, color, top=light(color))
    if back:
        for k in range(2):
            self.box(-w / 2, 0.56 + k * 0.17, 0.38, w, 0.12, 0.035, color, top=light(color))


@piece
def railing(self: Place, w: float = 3.0, h: float = 0.9, color: str = CREAM, bars: float = 0.5, rows: int = 2, thick: float = 0.05) -> None:
    """A rail with its posts, along x."""
    n = max(1, round(w / bars))
    for i in range(n + 1):
        self.box(-w / 2 + w * i / n - thick / 2, 0, 0, thick, h, thick, color, side=shadow(color, 0.1))
    for j in range(rows):
        self.box(-w / 2, h - j * (h - 0.25) / max(1, rows) - thick, -0.005, w, thick, thick + 0.01, color, top=light(color, 0.3))


@piece
def bicycle(self: Place, color: str = TEAL) -> None:
    """A bicycle from the side, flat."""
    z = 0.0
    wheel = lambda x: [*hoop(x, 0.33, z, 0.33, 0.045, INK, 22), *[([(x + math.cos(a) * 0.3 - math.sin(a) * 0.005, 0.33 + math.sin(a) * 0.3 + math.cos(a) * 0.005, z), (x + math.cos(a) * 0.3 + math.sin(a) * 0.005, 0.33 + math.sin(a) * 0.3 - math.cos(a) * 0.005, z), (x - math.cos(a) * 0.3 + math.sin(a) * 0.005, 0.33 - math.sin(a) * 0.3 - math.cos(a) * 0.005, z), (x - math.cos(a) * 0.3 - math.sin(a) * 0.005, 0.33 - math.sin(a) * 0.3 + math.cos(a) * 0.005, z)], STEEL) for a in (0.2, 1.2, 2.2)]]

    def bar(a: tuple[float, float], b: tuple[float, float], t: float = 0.035, c: str = color) -> Face:
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = -(b[1] - a[1]) / n * t / 2, (b[0] - a[0]) / n * t / 2
        return [(a[0] + ux, a[1] + uy, z), (b[0] + ux, b[1] + uy, z), (b[0] - ux, b[1] - uy, z), (a[0] - ux, a[1] - uy, z)], c

    self.add(*wheel(-0.52), *wheel(0.52))
    self.add(bar((-0.52, 0.33), (-0.1, 0.3)), bar((-0.52, 0.33), (-0.2, 0.74)), bar((-0.1, 0.3), (-0.23, 0.84)), bar((-0.1, 0.3), (0.36, 0.7)), bar((-0.2, 0.7), (0.36, 0.76)), bar((0.52, 0.33), (0.33, 0.98)), bar((0.33, 0.98), (0.18, 1.02), 0.03, INK), bar((-0.36, 0.86), (-0.1, 0.87), 0.06, DARK))
    self.add((self.front(0.42, 0.66, 0.78, 0.9, z - 0.01), "#c99a68"), marks=[(self.front(0.42 + i * 0.07, 0.66, 0.44 + i * 0.07, 0.9, z - 0.01), DARK) for i in range(6)])


@piece
def postbox(self: Place, color: str = "#d95f4a") -> None:
    self.box(-0.06, 0, 0.12, 0.12, 0.6, 0.12, INK)
    self.box(-0.24, 0.6, 0, 0.48, 0.62, 0.36, color, side=shadow(color, 0.12), top=light(color), marks=[(self.front(-0.17, 1.02, 0.17, 1.08, 0), INK), (self.front(-0.15, 0.7, 0.15, 0.9, 0), CREAM), *self.write("郵便", 0, 0.755, 0, 0.1, color)])


@piece
def taxi(self: Place, color: str = "#efb94f", other: str = CORAL, sign: bool = True) -> None:
    """A small car seen from the side, its nose to the left (4 m long, 1.6 deep)."""
    glass = "#8fb4c8"
    for x in (-1.25, 1.2):
        for z in (-0.02, 1.38):
            _wheel(self, x, 0.33, z, 0.33)
    self.box(-2.0, 0.28, 0, 4.0, 0.62, 1.6, color, side=color, top=light(color, 0.25), marks=[(self.front(-2, 0.5, 2, 0.62, 0), other), (self.front(-2, 0.28, 2, 0.38, 0), shadow(color, 0.4)), *[(ring(x, 0.33, 0, 0.42), INK) for x in (-1.25, 1.2)],
             (self.front(-0.42, 0.42, -0.4, 0.9, 0), shadow(color, 0.3)), (self.front(0.5, 0.42, 0.52, 0.9, 0), shadow(color, 0.3)), (self.front(-2.0, 0.66, -1.82, 0.8, 0), self.glow(CREAM, "#fff2c8")), (self.front(1.86, 0.66, 2.0, 0.8, 0), self.glow(CORAL, "#ff8a6a"))])
    lo, hi = [(-1.15, 0.9), (1.35, 0.9)], [(-0.55, 1.42), (0.95, 1.42)]
    for z, out in ((0.08, -1), (1.52, 1)):
        self.add(([(lo[0][0], lo[0][1], z), (lo[1][0], lo[1][1], z), (hi[1][0], hi[1][1], z + 0.08 * -out), (hi[0][0], hi[0][1], z + 0.08 * -out)], color),
                 marks=[([(-0.98, 0.94, z), (-0.05, 0.94, z), (-0.05, 1.36, z + 0.075 * -out), (-0.5, 1.36, z + 0.075 * -out)], glass), ([(0.03, 0.94, z), (1.12, 0.94, z), (0.86, 1.36, z + 0.075 * -out), (0.03, 1.36, z + 0.075 * -out)], glass)])
    self.add(([(-1.15, 0.9, 0.08), (-0.55, 1.42, 0.16), (-0.55, 1.42, 1.44), (-1.15, 0.9, 1.52)], light(glass, 0.2)))
    self.add(([(1.35, 0.9, 0.08), (0.95, 1.42, 0.16), (0.95, 1.42, 1.44), (1.35, 0.9, 1.52)], glass))
    self.add((self.lay(-0.55, 0.16, 0.95, 1.44, 1.42), light(color, 0.3)))
    if sign:
        self.box(-0.05, 1.42, 0.62, 0.42, 0.15, 0.2, self.glow(CREAM, "#ffe9a8"), marks=self.write("TAXI", 0.16, 1.45, 0.62, 0.1, INK))


def _wheel(self: Place, x: float, y: float, z: float, r: float) -> None:
    self.add((ring(x, y, z, r), INK), marks=[(ring(x, y, z, r * 0.55), STEEL), (ring(x, y, z, r * 0.2), INK)])


@piece
def torii(self: Place, w: float = 3.2, h: float = 3.8, color: str = VERMILION, thick: float = 0.0, plate: str = "") -> None:
    """The gate of a shrine; w: between its posts. plate: two letters in the middle."""
    t = thick or w * 0.075
    dark = INK
    for x in (-w / 2, w / 2):
        self.drum(x, 0, 0, t * 0.62, h * 0.86, color, r2=t * 0.5, n=12, bands=((0.0, 0.09, dark),))
    y1, y2 = h * 0.7, h * 0.86
    self.box(-w / 2 - t * 2.2, y1, -t * 0.35, w + t * 4.4, t * 0.95, t * 0.7, color, side=shadow(color, 0.15), top=light(color))
    over, z0, z1 = w * 0.21, -t * 0.62, t * 0.62
    bend = lambda u: (abs(u) ** 2.6) * h * 0.055
    n, half = 12, w / 2 + over
    xs = [-half + 2 * half * i / n for i in range(n + 1)]
    for y, tall, c, grow in ((y2, h * 0.055, color, 0.95), (y2 + h * 0.055, h * 0.05, dark, 1.03)):
        line = [(x * grow, y + bend(x / half)) for x in xs]
        shape = [*line, *[(x, v + tall) for x, v in reversed(line)]]
        self.add(([(x, v, z0) for x, v in shape], c), out=(0, 0, -1))
        self.add(([(x, v, z1) for x, v in shape], c), out=(0, 0, 1))
        for (xa, ya), (xb, yb) in itertools.pairwise(line):
            self.add(([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], shadow(c, 0.15)))
            self.add(([(xa, ya + tall, z0), (xb, yb + tall, z0), (xb, yb + tall, z1), (xa, ya + tall, z1)], light(c, 0.12)))
    ph = y2 - y1 - t * 0.95
    self.box(-t * 0.5, y1 + t * 0.95, -t * 0.3, t, ph, t * 0.6, color)
    if plate:
        s = min(ph * 1.25, w * 0.2)
        self.box(-s * 0.36, y2 - s * 1.02, -t * 0.62, s * 0.72, s * 1.05, t * 0.25, dark, marks=[(self.front(-s * 0.3, y2 - s * 0.97, s * 0.3, y2 - s * 0.02, -t * 0.62), "#6b5a78"), *self.write(plate, 0, y2 - s * 0.05, -t * 0.62, s * 0.42, BUTTER, down=True)])


@piece
def stone_lantern(self: Place, h: float = 1.5, color: str = "#c9beb2", lit: bool = True, reach: float = 4.2) -> None:
    k = h / 1.5
    for w, y, t, c in ((0.5, 0, 0.16, shadow(color, 0.1)), (0.2, 0.16, 0.62, color), (0.42, 0.78, 0.1, shadow(color, 0.1)), (0.32, 0.88, 0.3, color), (0.62, 1.18, 0.1, shadow(color, 0.2)), (0.34, 1.28, 0.14, shadow(color, 0.2))):
        self.box(-w / 2 * k, y * k, -w / 2 * k, w * k, t * k, w * k, c, top=light(c), marks=[(self.front(-0.09 * k, 0.93 * k, 0.09 * k, 1.12 * k, -w / 2 * k), self.glow(INK, "#ffdf9a"))] if y == 0.88 else ())
    if lit:
        self.lamp(0, 1.02 * k, -0.34 * k, "#ffd08a", reach=reach, power=0.9, aim=(0, -0.4, -1), shadows=False)


@piece
def pagoda_roof(self: Place, w: float, d: float, h: float = 0.9, over: float = 0.9, color: str = SLATE, under: str = "#a05a48", lift: float = 0.35, top: float = 0.35, cols: int = 18, rows: int = 4) -> None:
    """A roof of four slopes whose corners go up, over a body of w by d; its eaves come out `over` metres. top: how much of the plan is left where it ends (0.35), for another floor or a ridge. y: the height of the eaves."""
    a, b, g, i = -w / 2 - over, w / 2 + over, -over, d + over
    m = d / 2
    ta, tb, tg, ti = a * top, b * top, m - (d / 2 + over) * top, m + (d / 2 + over) * top
    lip = light(color, 0.35)
    # each slope in three strips: the middle one flat, the two of the corners lifted
    for front in (True, False):
        z, tz = (g, tg) if front else (i, ti)
        cut = lambda u, z=z, tz=tz: ((a + (b - a) * u, 0.0, z), (ta + (tb - ta) * u, h, tz))
        (p0, q0), (p1, q1), (p2, q2), (p3, q3) = cut(0), cut(0.2), cut(0.8), cut(1)
        c0, c3 = (p0[0], lift, p0[2]), (p3[0], lift, p3[2])
        self.tiles(p1, p2, q2, q1, color, max(2, int(cols * 0.6)), rows, light=lip)
        self.add(([c0, p1, q1], color), marks=[([c0, (c0[0] + (p1[0] - c0[0]) * 0.5, lift * 0.4, z), q1], light(color, 0.1))])
        self.add(([c0, q1, q0], light(color, 0.06)))
        self.add(([p2, c3, q2], color))
        self.add(([c3, q3, q2], light(color, 0.06)))
        for s, t in ((c0, p1), (p1, p2), (p2, c3)):                            # the edge of the eaves
            self.add(([s, t, (t[0], t[1] - 0.12, t[2]), (s[0], s[1] - 0.12, s[2])], under))
    for left in (True, False):
        x, tx = (a, ta) if left else (b, tb)
        z0, z1 = g + (i - g) * 0.22, i - (i - g) * 0.22
        y0, y1 = tg + (ti - tg) * 0.22, ti - (ti - tg) * 0.22
        ends = [(x, 0, z1), (x, 0, z0), (tx, h, y0), (tx, h, y1)] if left else [(x, 0, z0), (x, 0, z1), (tx, h, y1), (tx, h, y0)]
        self.tiles(*ends, color, max(2, int(cols * 0.6 * d / w)), rows, light=lip)
        self.add(([(x, lift, g), (x, 0, z0), (tx, h, y0)], light(color, 0.05)))
        self.add(([(x, lift, g), (tx, h, y0), (tx, h, tg)], color))
        self.add(([(x, lift, i), (x, 0, z1), (tx, h, y1)], light(color, 0.05)))
        self.add(([(x, lift, i), (tx, h, y1), (tx, h, ti)], color))
        for s, t in (((x, lift, g), (x, 0, z0)), ((x, 0, z0), (x, 0, z1)), ((x, 0, z1), (x, lift, i))):
            self.add(([s, t, (t[0], t[1] - 0.12, t[2]), (s[0], s[1] - 0.12, s[2])], under))
    self.add((self.lay(a, g, b, i, -0.06), shadow(under, 0.3)), casts=False)


@piece
def hedge(self: Place, w: float = 2.0, h: float = 0.8, d: float = 0.5, colors: Sequence[str] = ("#5f9069", "#86b266", "#b4cf72")) -> None:
    """A trimmed hedge: a body, and leaves over its front."""
    self.box(-w / 2, 0, 0, w, h * 0.92, d, colors[0], top=colors[1])
    self.leaves(0, h * 0.5, -0.02, w * 1.04, h * 1.08, int(70 * w * h) + 20, colors, (0.09, 0.17), casts=False)
    self.leaves(0, h * 0.95, d * 0.4, w, 0.2, int(24 * w) + 8, colors[1:], (0.09, 0.17), casts=False)


@piece
def signal(self: Place, h: float = 3.1, go: bool = True, color: str = "#8b97a6") -> None:
    """A traffic light for people who walk, with its post."""
    self.box(-0.04, 0, 0, 0.08, h, 0.08, color)
    self.box(-0.16, h - 0.75, -0.14, 0.32, 0.66, 0.16, INK, marks=[(self.front(-0.12, h - 0.4, 0.12, h - 0.14, -0.14), "#7d4a50" if go else self.glow("#e8705c", "#ff8a70")), (self.front(-0.12, h - 0.7, 0.12, h - 0.44, -0.14), self.glow("#6fc3a0", "#8af0c4") if go else "#47685f")])


@piece
def bin(self: Place, color: str = TEAL, h: float = 0.8, w: float = 0.4, label: str = "") -> None:
    self.box(-w / 2, 0, 0, w, h, w * 0.9, color, side=shadow(color, 0.12), top=INK, marks=[(ring(0, h * 0.78, 0, w * 0.2), INK), *(self.write(label, 0, h * 0.35, 0, h * 0.16, CREAM, wide=w * 0.8) if label else ())])


@piece
def cone(self: Place, h: float = 0.55, color: str = CORAL) -> None:
    self.box(-0.17, 0, 0, 0.34, 0.03, 0.34, INK)
    self.drum(0, 0.03, 0.17, 0.12, h, color, r2=0.03, n=10, bands=((0.4, 0.62, CREAM),))


@piece
def flag(self: Place, text: str, h: float = 2.0, w: float = 0.45, color: str = CORAL, ink: str = CREAM) -> None:
    """A tall banner of cloth on its pole, written from top to bottom: shops, fairs, temples."""
    self.box(-w / 2 - 0.03, 0, 0, 0.03, h + 0.45, 0.03, PALE)
    self.box(-w / 2 - 0.03, h + 0.4, 0, w + 0.06, 0.025, 0.025, PALE)
    c = color
    self.add(([(-w / 2, 0.4, 0), (w / 2, 0.42, 0), (w / 2, h + 0.4, 0), (-w / 2, h + 0.4, 0)], c), marks=[(self.front(-w / 2, 0.4, w / 2, 0.5, 0), shadow(c, 0.15)), *self.write(text, 0, h + 0.3, 0, w * 0.78, ink, down=True, wide=h - 0.25)])


@piece
def person(self: Place, h: float = 1.68, color: str = TEAL, below: str = "#5f7fa8", hair: str = "#5b3a34", skin: str = "#efb48c", bag: str = "", back: bool = True, skirt: bool = False, step: float = 0.1) -> None:
    """Somebody who passes at a distance, flat and without a face: for the crowd behind a character, from z 9 on. Near the viewer use `stand` with a real character."""
    k = h / 1.68
    q = lambda *ps: [(x * k, y * k, 0.0) for x, y in ps]
    legs = [q((-0.13, 0.78), (0.0, 0.78), (-0.02 - step, 0.0), (-0.12 - step, 0.0)), q((0.0, 0.78), (0.13, 0.78), (0.12 + step, 0.0), (0.02 + step, 0.0))]
    self.add(*((f, skin if skirt else below) for f in legs), *((q((x - 0.06, 0.0), (x + 0.06, 0.0), (x + 0.05, 0.07), (x - 0.05, 0.07)), INK) for x in (-0.07 - step, 0.07 + step)))
    if skirt:
        self.add((q((-0.15, 0.85), (0.15, 0.85), (0.24, 0.45), (-0.24, 0.45)), below))
    arms = [q((-0.17, 1.27), (-0.26, 0.78), (-0.19, 0.76), (-0.1, 1.2)), q((0.17, 1.27), (0.26, 0.78), (0.19, 0.76), (0.1, 1.2))]
    self.add(*((f, shadow(color, 0.12)) for f in arms), (q((-0.17, 1.3), (0.17, 1.3), (0.18, 0.74), (-0.18, 0.74)), color))
    head = [(x, y, z) for x, y, z in ring(0, 1.48 * k, 0, 0.15 * k, 18, 1.05)]
    self.add((head, hair if back else skin), marks=[] if back else [([(x, max(y, 1.53 * k), z) for x, y, z in head], hair)])
    if bag:
        self.add((q((-0.14, 1.24), (0.14, 1.24), (0.15, 0.86), (-0.15, 0.86)) if back else q((0.16, 0.86), (0.36, 0.86), (0.36, 0.6), (0.16, 0.6)), bag))


@piece
def tower(self: Place, h: float = 30.0, w: float = 9.0, color: str = VERMILION, far: float = 0.25) -> None:
    """A tall tower of red and white iron, for the end of a street of the capital."""
    bands: list[Face] = []
    half = lambda u: w / 2 * ((1 - u) ** 2.3 * 0.94 + 0.035)
    n = 13
    at = lambda s, u: (s * half(u), h * u, 0.0)
    for i in range(n):
        u, v = i / n, (i + 1) / n
        c = color if i % 3 else CREAM
        t = lambda q, k=0.16: k * half(q) + 0.12
        for s in (-1, 1):
            bands.append(([at(s, u), at(s, v), (s * (half(v) - t(v)), h * v, 0), (s * (half(u) - t(u)), h * u, 0)], c))
            bands.append(([(s * half(u), h * u, 0), (s * (half(u) - t(u, 0.1)), h * u, 0), (-s * half(v), h * v, 0), (-s * (half(v) - t(v, 0.1)), h * v, 0)], c))
        bands.append(([(-half(v), h * v - 0.14, 0), (half(v), h * v - 0.14, 0), (half(v), h * v + 0.14, 0), (-half(v), h * v + 0.14, 0)], c))
    self.add(*bands, casts=False, far=far)
    for u, k, tall in ((0.44, 1.75, 1.5), (0.74, 2.0, 0.9)):
        x = half(u) * k
        self.add((self.front(-x, h * u, x, h * u + tall, -0.05), CREAM), marks=[(self.front(-x + 0.1, h * u + tall * 0.3, x - 0.1, h * u + tall * 0.7, -0.05), self.glow("#7f9fb8", "#ffd98c"))], casts=False, far=far)


__all__ = ["BUTTER", "STONE", "WHITE", "WOOD", "hoop", "ring", "turned"]
