"""Pieces for a `Place`, in metres: they are its methods (`p.window(...)`, `p.leaves(...)`), kept apart because they are only drawing. Everything that varies comes from `p.r`: the same seed, the same place.

Nothing here knows about light: a piece is geometry with colours, so every moment of the day and every shadow comes by itself.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from itertools import pairwise
from typing import TYPE_CHECKING

from vectorframes.colour import mix

if TYPE_CHECKING:
    from vectorframes.places import P3, Face, Place

FOLIAGE = ("#5f9069", "#8fb35c", "#bcd274")


def front(self: Place, a: float, b: float, c: float, d: float, z: float) -> list[P3]:
    """A rectangle that faces the viewer, from (a, b) to (c, d) at the distance z."""
    return [(a, b, z), (c, b, z), (c, d, z), (a, d, z)]


def lay(self: Place, a: float, g: float, b: float, i: float, y: float = 0.0) -> list[P3]:
    """A rectangle lying at height y, from x a, z g to x b, z i."""
    return [(a, y, g), (b, y, g), (b, y, i), (a, y, i)]


def wobble(self: Place, q: Sequence[P3], k: float = 0.012) -> list[P3]:
    """The same polygon drawn by hand: each corner k metres out of place."""
    return [(x + self.r.uniform(-k, k), y + self.r.uniform(-k, k), z) for x, y, z in q]


def dabs(self: Place, n: int, a: float, b: float, g: float, i: float, color: str, y: float = 0.0, k: float = 0.25) -> list[Face]:
    """n short touches of other tones on a floor: marks that take away its emptiness."""
    r = self.r
    out = []
    for _ in range(n):
        x, z = r.uniform(a, b), r.uniform(g, i)
        out.append((self.wobble(self.lay(x, z, x + r.uniform(0.12, 0.6), z + r.uniform(0.015, 0.05), y), 0.003), mix(color, r.choice(("#ffffff", "#e79a62", "#7c8fb8")), r.uniform(0.03, k))))
    return out


def leaves(self: Place, cx: float, cy: float, z: float, w: float, h: float, n: int, colors: Sequence[str] = FOLIAGE, size: tuple[float, float] = (0.1, 0.2), up: bool = True, **kw) -> None:
    """A mass of n pointed leaves in two or three tones, on one plane: plants, a hedge, flowers, or a branch out of the picture whose shadow falls on it."""
    r, out = self.r, []
    for i in range(n):
        a, q = r.uniform(0, math.tau), math.sqrt(r.random())
        x, y, L = cx + math.cos(a) * q * w / 2, cy + math.sin(a) * q * h / 2, r.uniform(*size)
        t = math.atan2(y - cy + (h * 0.5 if up else 0), x - cx) + r.uniform(-0.7, 0.7)
        u, v = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
        out.append(([(x + u[0] * L * k + v[0] * L * m, y + u[1] * L * k + v[1] * L * m, z) for k, m in ((-0.5, 0), (-0.05, 0.27), (0.5, 0), (-0.05, -0.27))], colors[min(len(colors) - 1, int(i / n * len(colors)))]))
    self.add(*out, **{"of": "leaf", **kw})


def crown(self: Place, cx: float, cy: float, z: float, w: float, h: float, colors: Sequence[str] = ("#6f9f78", "#8dba74", "#b9d27a"), seed: int = 1, lumps: int = 9, **kw) -> None:
    """A tree or a bush at some distance: ragged masses from dark to light. Backdrops: takes=False, casts=False, far=0.2."""
    q, out = random.Random(seed), []
    for k, c in enumerate(colors):
        for _ in range(lumps - k * 2):
            s, a = 1 - k * 0.24, q.uniform(0, math.tau)
            x, y = cx + math.cos(a) * w * 0.32 * s - k * w * 0.07, cy + math.sin(a) * h * 0.3 * s + k * h * 0.08
            R = w * q.uniform(0.15, 0.25) * (1 - k * 0.2)
            out.append(([(x + math.cos(math.tau * i / 26) * R * q.uniform(0.86, 1.14), y + math.sin(math.tau * i / 26) * R * 0.8 * q.uniform(0.86, 1.14), z) for i in range(26)], c))
    self.add(*out, **{"of": "crown", **kw})


def window(self: Place, a: float, b: float, c: float, d: float, z: float, cols: int, rows: int, frame: str, glass: str = "#5f7ea0", stuff: Sequence[Face] = (), on: float = 1.0) -> None:
    """A window on the wall at z, with bars that throw their shadow. stuff: what is seen behind the glass. on: how much light there is inside when the lamps are on; 0, nobody at home."""
    pane = lambda k: mix(glass, "#e8f3f2", 0.4 * k)
    warm = lambda col: self.glow(col, mix(mix(col, "#ffc36b", 0.42), "#fff0c4", 0.12), on)
    gl = [(self.front(a, b, c, d, z), self.glow(glass, "#f7c77c", on)), *((self.wobble([(x0, b, z), (x1, b, z), (x1 + (d - b) * 0.55, d, z), (x0 + (d - b) * 0.55, d, z)]), self.glow(pane(1), "#fbd793", on)) for x0, x1 in ((a + 0.1, a + 0.42), (c - 0.55, c - 0.42))),
          *((q, warm(col)) for q, col in stuff)]
    self.add((self.front(a, b, c, d, z - 0.004), glass), marks=[([(x, y, z - 0.004) for x, y, _ in q], k) for q, k in gl], casts=False)
    t = 0.055
    for i in range(cols + 1):
        x = a + (c - a) * i / cols
        self.box(x - t / 2, b, z - 0.05, t, d - b, 0.045, frame)
    for j in range(rows + 1):
        y = b + (d - b) * j / rows
        self.box(a - t / 2, y - t / 2, z - 0.055, c - a + t, t, 0.05, frame)


def wire(self: Place, a: P3, b: P3, sag: float = 0.5, thick: float = 0.028, color: str = "#6d7796", **kw) -> None:
    """A cable that hangs between two points, as a ribbon."""
    line = [tuple(a[c] + (b[c] - a[c]) * k / 16 - (4 * sag * k / 16 * (1 - k / 16) if c == 1 else 0) for c in range(3)) for k in range(17)]
    self.add((line + [(x, y + thick, z) for x, y, z in reversed(line)], color), **{"casts": False, "takes": False, **kw})


def pot(self: Place, x: float, z: float, h: float, w: float, color: str, n: int = 60, colors: Sequence[str] = ("#5f9069", "#8fb35c", "#8fb35c", "#c3d67c")) -> None:
    """A flowerpot with its plant."""
    self.add(([(x, 0, z), (x + w, 0, z), (x + w * 1.14, h, z), (x - w * 0.14, h, z)], color), marks=[(self.front(x - w, h * 0.8, x + 2 * w, h, z), mix(color, "#ffffff", 0.25))])
    self.leaves(x + w / 2, h + w * 1.0, z - 0.01, w * 2.1, w * 2.2, n, colors, (w * 0.38, w * 0.62))


def lantern(self: Place, x: float, y: float, z: float, r: float = 0.17, h: float = 0.44, color: str = "#e0705a", band: str = "#4b4a63", lamp: float = 1.0, reach: float = 3.2, on: float = 1.0) -> None:
    """A paper lantern that hangs from (x, y): it shines, and lights what is around it when the lamps of the moment are on. lamp=0: it shines without lighting (of a row, one or two light)."""
    n = 8
    side = lambda k: (1 - abs(2 * (k + 0.5) / n - 1) ** 2.4) * 0.42 + 0.58
    y0, yy = y - h, lambda k: y - h + h * k / n
    ribs = []
    for k in range(n):
        a, b = side(k - 0.5) * r, side(k + 0.5) * r
        ribs.append(([(x - a, yy(k), z), (x + a, yy(k), z), (x + b, yy(k + 1), z), (x - b, yy(k + 1), z)], self.glow(color if k % 2 else mix(color, "#ffffff", 0.12), mix(color, "#ffe2a0", 0.55 if k % 2 else 0.68), on)))
    self.add(*ribs)
    for yb in (y0 - 0.035, y):
        self.box(x - r * 0.62, yb, z - 0.03, r * 1.24, 0.04, 0.06, band)
    self.box(x - 0.008, y + 0.04, z - 0.005, 0.016, 0.12, 0.01, band)
    if lamp and on:
        self.lamp(x, y0 - 0.05, z - 0.02, "#ffc27a", reach=reach, power=lamp, halo=r * 3.4)


def drum(self: Place, x: float, y: float, z: float, r: float, h: float, color: str, top: str | None = None, r2: float | None = None, n: int = 12, bands: Sequence[tuple[float, float, str]] = (), **kw) -> None:
    """Something round that stands: a pot, a stool, a bowl, a cup. x, z: its axis; r at the bottom, r2 at the top. bands: rings of another colour, (from, to, colour) in fractions of its height."""
    r2 = r if r2 is None else r2
    at = lambda k, u: (x + math.sin(math.tau * k / n) * (r + (r2 - r) * u), y + h * u, z - math.cos(math.tau * k / n) * (r + (r2 - r) * u))
    slope = (r - r2) / h
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        m = math.hypot(1, slope)
        self.add(([at(k, 0), at(k + 1, 0), at(k + 1, 1), at(k, 1)], color), marks=[([at(k, u), at(k + 1, u), at(k + 1, v), at(k, v)], c) for u, v, c in bands], out=(math.sin(a) / m, slope / m, -math.cos(a) / m), **kw)
    self.add(([at(k, 1) for k in range(n)], top or color), out=(0.0, 1.0, 0.0), **kw)


def tiles(self: Place, a: P3, b: P3, c: P3, d: P3, color: str, cols: int, rows: int, light: str | None = None, **kw) -> None:
    """A roof of tiles on the slope a (low left), b (low right), c (high right), d (high left): ribs, the lip of each row, and some tiles of another tone."""
    r, light = self.r, light or mix(color, "#ffffff", 0.35)

    def at(u: float, v: float) -> P3:
        return tuple((a[i] + (b[i] - a[i]) * u) * (1 - v) + (d[i] + (c[i] - d[i]) * u) * v for i in range(3))

    quad = lambda u, v, U, V: [at(u, v), at(U, v), at(U, V), at(u, V)]
    odd = [(quad(i / cols, j / rows, (i + 1) / cols, (j + 1) / rows), mix(color, r.choice(("#ffffff", "#e79a62", "#4d5f9a")), r.uniform(0.1, 0.35))) for i, j in ((r.randrange(cols), r.randrange(rows)) for _ in range(cols * rows // 6))]
    lips = [([at((i + 0.12) / cols, j / rows), at((i + 0.88) / cols, j / rows), at((i + 0.88) / cols, (j + 0.16) / rows), at((i + 0.5) / cols, (j + 0.07) / rows), at((i + 0.12) / cols, (j + 0.16) / rows)], mix(color, "#2d2f55", 0.28)) for i in range(cols) for j in range(rows) if r.random() < 0.85]
    ribs = [(quad((i - 0.09) / cols, 0, (i + 0.09) / cols, 1), light) for i in range(cols + 1)]
    self.add(([a, b, c, d], color), marks=[*odd, *lips, *ribs], **kw)


def bough(self: Place, cx: float, cy: float, z: float, w: float, h: float, twigs: int = 7, color: str = "#4b4a63", leaf: float = 0.24, seen: bool = False, **kw) -> None:
    """A branch with its leaves, w x h metres around (cx, cy). By default nobody sees it: it is out of the picture, and what enters is its shadow, the best thing for an empty floor or wall."""
    r, out = self.r, []

    def limb(ax: float, ay: float, bx: float, by: float, thick: float) -> list[tuple[float, float]]:
        mx, my = (ax + bx) / 2 + r.uniform(-0.1, 0.1) * w, (ay + by) / 2 + r.uniform(0.0, 0.12) * h
        pts = [((1 - u) ** 2 * ax + 2 * u * (1 - u) * mx + u * u * bx, (1 - u) ** 2 * ay + 2 * u * (1 - u) * my + u * u * by) for u in (k / 6 for k in range(7))]
        for k, ((x0, y0), (x1, y1)) in enumerate(pairwise(pts)):
            n = math.hypot(x1 - x0, y1 - y0) or 1
            a, b = thick * (1 - k / 7) / 2, thick * (1 - (k + 1) / 7) / 2
            ux, uy = -(y1 - y0) / n, (x1 - x0) / n
            out.append(([(x0 + ux * a, y0 + uy * a, z), (x1 + ux * b, y1 + uy * b, z), (x1 - ux * b, y1 - uy * b, z), (x0 - ux * a, y0 - uy * a, z)], color))
        return pts

    main = limb(cx - w / 2, cy + h * 0.2, cx + w / 2, cy - h * 0.05, 0.09)
    for t in range(twigs):
        x, y = main[min(6, 1 + t * 6 // twigs)]
        way = 1 if t % 2 else -1
        pts = limb(x, y, x + r.uniform(0.16, 0.36) * w, y + way * r.uniform(0.28, 0.5) * h, 0.035)
        for k, (px, py) in enumerate(pts[1:], 1):
            for side in (-1, 1):
                L = leaf * r.uniform(0.7, 1.15)
                a = math.atan2(pts[-1][1] - pts[0][1], pts[-1][0] - pts[0][0]) + side * r.uniform(0.5, 1.1) * (0.4 if k == 6 else 1)
                u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
                out.append(([(px + u[0] * L * i + v[0] * L * j, py + u[1] * L * i + v[1] * L * j, z) for i, j in ((0, 0), (0.35, 0.2), (0.7, 0.17), (1, 0), (0.7, -0.17), (0.35, -0.2))], color))
    self.add(*out, **{"takes": seen, "seen": seen, **kw})
