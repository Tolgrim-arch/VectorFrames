"""What destruction leaves: stones that fly, bounce and stay on the floor, cracks that run, things that break into blocks, dust that falls from the ceiling. The other half of `blasts`; `destruction.Destruction` joins them. Alone:

    debris("stones", at=1.2, seen=flat_floor(540, 1500))                        # thrown from there; `fall=True`: they come from above
    crack("crack", at=0.6, x=540, y=900, reach=420)                             # on a wall, a screen, a map; with seen=flat_floor(...), on the floor
    broken("word", word, at=1.2, push=(540, 1500), floor=1650)                  # the element is drawn by it: do not add it to the scene again
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from typing import Any

from vectorframes.animation import _noise1
from vectorframes.blasts import DUST, METRE, TAU, _ball, _poly, _smooth
from vectorframes.colour import mix
from vectorframes.elements import Element, Group, Outline, Path
from vectorframes.weather import _bolt, _Of

P3 = tuple[float, float, float]
Seen = Callable[[float, float, float, float], tuple[float, float, float]]        # a point in metres (right, up, away) and the time -> x, y on the screen and px per metre
STONE = ("#8f8791", "#a99a90", "#7a6f7c")
CRACK = "#3a2c39"
GRAVITY = 9.8 * 0.72                                                            # a little less than the real one: with it, what flies can be followed


def flat_floor(x: float = 540, y: float = 1500, *, tilt: float = 0.26, metre: float = METRE) -> Seen:
    """The floor of a flat scene, for `debris` and `crack`: (0, 0, 0) is at (x, y), and what is nearer is lower and larger. tilt: 0 seen from the side, 1 from above."""
    def seen(a: float, b: float, c: float, t: float) -> tuple[float, float, float]:
        m = metre * max(0.3, 1 - 0.07 * c)
        return x + a * m, y - c * metre * tilt - b * m, m
    return seen


# ----------------------------------------------------------------------------- how things fall
class Flight:
    """The way of a thing that is thrown or let go: it flies, bounces less each time and stays. Positions in any unit, up is positive; g: gravity in that unit."""

    def __init__(self, at: float, p: P3, v: P3, *, g: float = GRAVITY, low: float = 0.0, bounce: float = 0.34, spin: float = 0.0, turn: float = 0.0) -> None:
        self.at, self.legs, self.turns = at, [], []
        t = at
        for k in range(4):
            high = max(0.0, p[1] - low)
            trip = (v[1] + math.sqrt(v[1] ** 2 + 2 * g * high)) / g             # until it touches the floor
            self.legs.append((t, p, v, trip))
            self.turns.append((turn, spin))
            down = v[1] - g * trip
            p, turn, t = (p[0] + v[0] * trip, low, p[2] + v[2] * trip), turn + spin * trip, t + trip
            v, spin = (v[0] * 0.5, -down * bounce, v[2] * 0.5), spin * 0.45
            if v[1] < 0.06 * g and k:
                break
        self.first, self.end, self.rest, self.angle, self.g = self.legs[0][0] + self.legs[0][3], t, p, turn, g

    def where(self, t: float) -> tuple[P3, float]:
        """Its place and how much it has turned."""
        if t >= self.end:
            return self.rest, self.angle
        for (a, p, v, trip), (turn, spin) in zip(self.legs, self.turns, strict=True):
            if t < a + trip:
                u = max(0.0, t - a)
                return (p[0] + v[0] * u, p[1] + v[1] * u - self.g * u * u / 2, p[2] + v[2] * u), turn + spin * u
        return self.rest, self.angle


def _turned(p: P3, axis: P3, a: float) -> P3:
    c, s, d = math.cos(a), math.sin(a), sum(x * y for x, y in zip(p, axis, strict=True)) * (1 - math.cos(a))
    x, y, z = p
    i, j, k = axis
    return x * c + (j * z - k * y) * s + i * d, y * c + (k * x - i * z) * s + j * d, z * c + (i * y - j * x) * s + k * d


CORNERS = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
FACES = ((0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (3, 2, 6, 7), (4, 5, 1, 0))


def debris(id: str, at: float = 1.0, *, seen: Seen | None = None, n: int = 14, size: float = 0.13, power: float = 1.0, fall: bool = False, until: float | None = None, wide: float = 1.6, height: float = 6.0, heart: float = 0.5, near: float = 1.0, colors: Sequence[str] = STONE, shadow: str = "#2b2340", dust: Sequence[str] | None = DUST, sun: int = -1, keep: Callable[[P3], bool] | None = None, seed: int = 1, **kw: Any) -> Group:
    """Stones, real solids that turn, bounce and stay. Thrown at `at` from the origin of `seen`, or with fall=True, from `height` metres above, between `at` and `until`, over `wide` metres to each side.
    size: half the side of a large one, in metres. power: how far they are thrown. heart: metres above the floor from which they come out. near: how much they come towards the viewer. keep: which ones are drawn, by the point where they end."""
    seen = seen or flat_floor()
    r, g = random.Random(seed * 17 + 5), Group(id, **kw)
    stones = []
    for i in range(n):
        s = size * r.uniform(0.35, 1.0) ** 1.3 * (1.25 if i % 5 == 0 else 1.0)
        spin, axis = r.choice((-1, 1)) * r.uniform(5, 13), (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))
        k = math.sqrt(sum(a * a for a in axis)) or 1.0
        if fall:
            start = at + ((until if until is not None else at + 0.8) - at) * (i + r.random() * 0.8) / n
            p, v = (wide * r.uniform(-1, 1), height * r.uniform(0.9, 1.2), r.uniform(-1.6, 1.2) * near), (r.uniform(-0.4, 0.4), 0.0, 0.0)
        else:
            start, a = at + 0.07, TAU * (i * 0.618034 + r.uniform(-0.1, 0.1))
            out = power * r.uniform(0.8, 2.9)
            p, v = (0.2 * math.cos(a), heart, 0.0), (math.cos(a) * out * 1.25, power ** 0.5 * r.uniform(2.6, 6.4), math.sin(a) * out * (0.8 if math.sin(a) > 0 else 0.62 * near))
        flight = Flight(start, p, v, low=s * 0.55, spin=spin, turn=r.uniform(0, TAU))
        if keep is None or keep(flight.rest):
            stones.append((i, flight, s, (axis[0] / k, axis[1] / k, axis[2] / k), [tuple(c * r.uniform(0.62, 1.05) * q for c, q in zip(p3, (1.15, 0.8, 1.0), strict=True)) for p3 in CORNERS], colors[i % len(colors)]))
    g.hits = [(f.first, s) for _, f, s, *_ in stones]                             # when each one lands and its size: its sound falls there
    stones.sort(key=lambda w: -w[1].rest[2])                                    # the far ones first

    def ground(t: float) -> str:
        out = []
        for _, f, s, *_ in stones:
            if t < f.at:
                continue
            (x, y, z), _ = f.where(t)
            a, b, m = seen(x, 0.0, z, t)
            far = seen(x, 0.0, z + 0.3, t)[1]
            k = s * 1.25 * m * (1 - 0.55 * _smooth((y - s) / 3))
            flat = min(0.6, max(0.08, abs(b - far) / (0.3 * m)))
            out.append(f"M{a - k:.0f} {b:.0f}a{k:.0f} {k * flat:.0f} 0 1 1 {2 * k:.0f} 0a{k:.0f} {k * flat:.0f} 0 1 1 {-2 * k:.0f} 0Z")
        return "".join(out) or "M0 0"

    g.add(Path(f"{id}_sh", d=Outline(ground), fill=shadow, opacity=0.34))
    tones = lambda c: (mix(c, "#fff4e2", 0.42), c, mix(c, "#2c2440", 0.42))      # what looks up, the side of the light, the other side

    def faces(t: float, stone: tuple, tone: int) -> str:
        _, f, s, axis, corners, _ = stone
        if t < f.at:
            return "M0 0"
        (x, y, z), turn = f.where(t)
        px, py, m = seen(x, y, z, t)
        ps = [_turned(c, axis, turn) for c in corners]
        out = ""
        for face in FACES:
            q = [ps[i] for i in face]
            a, b = [q[2][k] - q[0][k] for k in range(3)], [q[3][k] - q[1][k] for k in range(3)]
            nx, ny, nz = a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]
            flat = [(px + c[0] * s * m, py - (c[1] - 0.28 * c[2]) * s * m) for c in q]          # seen a little from above
            if sum(u[0] * w[1] - w[0] * u[1] for u, w in zip(flat, [*flat[1:], flat[0]], strict=True)) >= 0:      # it looks away
                continue
            long = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            if tone == (0 if abs(ny) / long > 0.62 else 1 if nx * sun >= 0 else 2):
                out += _poly(flat)
        return out or "M0 0"

    for stone in stones:
        i, f, s = stone[:3]
        for k, c in enumerate(tones(stone[5])):
            g.add(Path(f"{id}_{i}{'abc'[k]}", d=Outline(lambda t, stone=stone, k=k: faces(t, stone, k), (f.at, f.first, f.end)), fill=c))
    if dust:                                                                   # a puff where each large one lands
        def puffs(t: float) -> str:
            out = []
            for i, f, s, *_ in stones:
                u = (t - f.first) / 0.55
                if not 0 < u < 1 or s < size * 0.4:
                    continue
                (x, _, z), _ = f.where(f.first)
                a, b, m = seen(x, 0.0, z, t)
                for side in (-1, 1):
                    k = s * m * 1.3 * math.sin(math.pi * u ** 0.6)
                    out.append(_ball(a + side * s * m * (0.6 + 2.0 * u ** 0.5), b - k * 0.5, k, i + side))
            return "".join(out) or "M0 0"
        g.add(Path(f"{id}_puff", d=Outline(puffs), fill=dust[-1], opacity=0.8))
    return g


# ----------------------------------------------------------------------------- cracks
def crack_lines(reach: float = 2.4, *, arms: int = 6, seed: int = 1, wide: float = 0.05, along: float | None = None) -> list[tuple[float, list[tuple[float, float]]]]:
    """The pieces of a crack around (0, 0), in the unit of `reach`: (when it is there, from 0 at the centre to 1 at the last tip, the four corners). along: degrees; one long crack in that direction instead of a star."""
    r, out = random.Random(seed * 11 + 2), []
    if along is None:
        rays = [(TAU * (k + r.uniform(-0.25, 0.25)) / arms, reach * r.uniform(0.55, 1.0)) for k in range(arms)]
    else:
        q = math.radians(along)
        rays = [(q + r.uniform(-0.08, 0.08), reach), (q + math.pi + r.uniform(-0.08, 0.08), reach * r.uniform(0.85, 1.0))]
    for a, far in rays:
        parts = _bolt(r, (0.0, 0.0), (math.cos(a) * far * 400 / reach, math.sin(a) * far * 400 / reach), 0.12, 1.0)      # a bolt of 400 units: the same way of breaking
        for line, w0, w1 in parts:
            start = math.hypot(*line[0]) / 400
            n = len(line) - 1
            gone = 0.0
            normal = []
            for i in range(n + 1):
                p, q = line[max(0, i - 1)], line[min(n, i + 1)]
                d = math.dist(p, q) or 1.0
                half = wide * (w0 + (w1 * 0.4 - w0) * i / n) * (0.75 + 0.5 * r.random()) / 2 * (0.12 if i == n else 1)
                normal.append((-(q[1] - p[1]) / d * half, (q[0] - p[0]) / d * half))
            k = reach / 400
            for i in range(n):
                (x0, y0), (x1, y1), (a0, b0), (a1, b1) = line[i], line[i + 1], normal[i], normal[i + 1]
                out.append((min(1.0, start + gone / 400), [(x0 * k + a0, y0 * k + b0), (x1 * k + a1, y1 * k + b1), (x1 * k - a1, y1 * k - b1), (x0 * k - a0, y0 * k - b0)]))
                gone += math.dist(line[i], line[i + 1])
    return sorted(out, key=lambda v: v[0])


def crack(id: str, at: float = 1.0, *, reach: float = 420, dur: float = 0.35, seen: Seen | None = None, color: str = CRACK, lip: str | None = "#ffffff", hot: str | None = None, arms: int = 6, along: float | None = None, width: float = 0.042, seed: int = 1, **kw: Any) -> Group:
    """A crack that runs from (0, 0) to `reach` px (metres with `seen`) in `dur` seconds: a star, or one long one in the direction `along`. lip: the edge that catches the light, None on glass or paper. hot: what shines inside, lava or a fire below."""
    pieces = crack_lines(reach, arms=arms, along=along, wide=reach * width, seed=seed)

    def draw(t: float, dx: float = 0.0, k: float = 1.0) -> str:
        u = (t - at) / dur
        if u < 0:
            return "M0 0"
        out = []
        for when, q in pieces:
            if when > 1 - (1 - min(1.0, u)) ** 1.8 + 1e-9:
                break
            c = (sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4)
            if k == 1:                                                         # a little longer, so that no joint is seen
                q = [(x + (x - c[0]) * 0.04 + dx, y + (y - c[1]) * 0.04 + dx) for x, y in q]
            else:                                                              # only the middle of its width
                thin = lambda a, b: ((a[0] + b[0]) / 2 + (a[0] - b[0]) / 2 * k, (a[1] + b[1]) / 2 + (a[1] - b[1]) / 2 * k)
                q = [thin(q[0], q[3]), thin(q[1], q[2]), thin(q[2], q[1]), thin(q[3], q[0])]
            pts = [seen(x, 0.0, y, t)[:2] for x, y in q] if seen else q
            out.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
        return "".join(out) or "M0 0"

    d = reach * width * 0.22
    kids: list[Element] = [Path(f"{id}_lip", d=Outline(lambda t: draw(t, d)), fill=lip, opacity=0.55)] if lip else []
    kids.append(Path(f"{id}_a", d=Outline(draw), fill=color))
    if hot:
        kids += [Path(f"{id}_hot", d=Outline(lambda t: draw(t, k=0.62)), fill=hot, opacity=_Of(lambda t: 0.85 + 0.15 * _noise1(3 * t, seed))), Path(f"{id}_core", d=Outline(lambda t: draw(t, k=0.24)), fill=mix(hot, "#fff6d0", 0.7))]
    return Group(id, children=kids, **kw)


# ----------------------------------------------------------------------------- things that break
def broken(id: str, el: Element, at: float = 1.0, *, push: tuple[float, float] | None = None, power: float = 1.0, floor: float | None = None, n: int = 18, shake: float = 0.0, stay: bool = True, seed: int = 1) -> Group:
    """An element of yours that breaks into blocks at `at`. push: the point of the explosion that throws them; None: nobody pushes, it crumbles from below and falls.
    floor: y at which the blocks stop and stay (None: they fall out of the picture; stay=False: they sink into the floor after a while). shake: seconds that it trembles before. Each block draws the element again: a word, a sign, a logo, not a scene."""
    from vectorframes.deform import _box
    from vectorframes.shaders import delayed

    x0, y0, x1, y1 = _box([el], max(0.0, at))
    x0, y0, x1, y1 = x0 - 4, y0 - 4, x1 + 4, y1 + 4
    w, h, r = x1 - x0, y1 - y0, random.Random(seed * 7 + 3)
    cols = max(2, round(math.sqrt(n * w / max(h, 1))))
    rows = max(1, round(n / cols))
    if h > 60:
        rows = max(2, rows)
    grid = [[(x0 + w * i / cols + (r.uniform(-0.28, 0.28) * w / cols if 0 < i < cols else 0), y0 + h * j / rows + (r.uniform(-0.28, 0.28) * h / rows if 0 < j < rows else 0)) for i in range(cols + 1)] for j in range(rows + 1)]
    low = 3200.0 if floor is None else floor
    whole = Group(f"{id}_whole", children=[el], opacity=_Of(lambda t: 1.0 if t < at else 0.0, [at, at + 0.001]))
    if shake:
        k = lambda t: _smooth((t - at + shake) / shake) if at - shake < t < at else 0.0
        whole.x, whole.y = _Of(lambda t: 9 * k(t) * _noise1(t * 28, seed + 1), [at]), _Of(lambda t: 6 * k(t) * _noise1(t * 28, seed + 2), [at])
    kids: list[Element] = []
    for j in range(rows):
        for i in range(cols):
            a, b, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            cx, cy = (a[0] + b[0] + c[0] + d[0]) / 4, (a[1] + b[1] + c[1] + d[1]) / 4
            if push is None:                                                   # what is below gives way first
                late, v, spin = 0.05 + 0.30 * (rows - 1 - j) / max(1, rows - 1) * 0.6 + r.uniform(0, 0.16), (r.uniform(-90, 90), 0.0, 0.0), r.uniform(-90, 90)
            else:
                q, far = math.atan2(cy - push[1], cx - push[0]), math.dist(push, (cx, cy))
                late, k = min(0.22, far / 9000), power * r.uniform(0.7, 1.25) * 1500 / (1 + far / 900)
                v, spin = (math.cos(q) * k, -math.sin(q) * k + 260 * power, 0.0), r.choice((-1, 1)) * r.uniform(120, 520) * power
            half = 0.36 * min(w / cols, h / rows)
            f = Flight(at + late, (cx, -cy, 0.0), v, g=GRAVITY * METRE, low=-(low - half - r.uniform(-0.2, 0.5) * half), bounce=0.26, spin=spin)
            gone = f.end + 1.0 + r.uniform(0, 0.6)
            sink = lambda t, gone=gone: 0.0 if stay else 240 * max(0.0, t - gone) ** 1.4
            part = Group(f"{id}_{j}_{i}i", x=-cx, y=-cy, clip=Path(f"{id}_{j}_{i}c", d=_poly([a, b, c, d])), children=[delayed(el, 0.0, f"_k{j}_{i}")])
            kids.append(Group(f"{id}_{j}_{i}", x=_Of(lambda t, f=f: f.where(t)[0][0], [at, f.first, f.end]), y=_Of(lambda t, f=f, sink=sink: -f.where(t)[0][1] + sink(t), [at, f.first, f.end]), rotation=_Of(lambda t, f=f: f.where(t)[1], [at, f.end]),
                              opacity=_Of(lambda t, gone=gone: float(t >= at) * (1.0 if stay else 1 - _smooth((t - gone) / 0.8)), [at, at + 0.001]), children=[part]))
    return Group(id, children=[whole, *kids])


# ----------------------------------------------------------------------------- the ceiling
def dust_fall(id: str, at: float = 0.5, until: float = 2.5, *, w: float = 1080, h: float = 1500, n: int = 6, color: str = "#d9c4a8", seed: int = 1, **kw: Any) -> Group:
    """Threads of dust and grit that fall from what is above the picture while the ground moves. Its origin is the upper left corner."""
    r, g = random.Random(seed + 31), Group(id, **kw)
    for i in range(n):
        x, start, long = w * (i + r.uniform(0.15, 0.85)) / n, at + (until - at) * 0.75 * r.random(), r.uniform(0.7, 1.2)
        wide, reach = r.uniform(12, 27), h * r.uniform(0.4, 0.75)
        grit = [(r.random() * 0.75, r.uniform(-0.5, 0.5), r.uniform(4, 10), r.uniform(0, TAU)) for _ in range(9)]

        def veil(t: float, x: float = x, start: float = start, long: float = long, wide: float = wide, reach: float = reach, s: int = i) -> str:
            u = t - start
            if not 0 < u < long + 1.2:
                return "M0 0"
            low, top = min(reach, 900 * u ** 1.5), max(0.0, 900 * (u - long)) if u > long else -20.0
            if low - top < 12:
                return "M0 0"
            left, right, m = [], [], 9
            for k in range(m + 1):
                v = k / m
                y = top + (low - top) * v
                half = wide * (0.15 + 1.1 * v ** 1.6) * (1 if v < 0.8 else 1 - 0.5 * (v - 0.8) / 0.2) * (1 - max(0.0, u - long) / 1.2) * (0.35 if k == m else 1)
                sway = 10 * _noise1(y / 160 - 3 * t, s)
                left.append((x + sway - half, y))
                right.append((x + sway + half, y))
            return _poly([*left, *right[::-1]])

        def bits(t: float, x: float = x, start: float = start, wide: float = wide, reach: float = reach, grit: list = grit) -> str:
            out = []
            for late, side, s, q in grit:
                u = t - start - late
                y = 60 * u + 1100 * u * u
                if u <= 0 or y > reach * 1.15:
                    continue
                c, d = math.cos(q + 7 * t) * s, math.sin(q + 7 * t) * s
                px = x + side * wide * (1 + 2 * u)
                out.append(f"M{px + c:.0f} {y + d:.0f}L{px - d * .7:.0f} {y + c * .7:.0f}L{px - c:.0f} {y - d:.0f}L{px + d * .7:.0f} {y - c * .7:.0f}Z")
            return "".join(out) or "M0 0"

        g.add(Path(f"{id}_{i}", d=Outline(veil), fill=color, opacity=0.42), Path(f"{id}_{i}b", d=Outline(bits), fill=mix(color, "#5a4538", 0.45)))
    return g


__all__ = ["CRACK", "STONE", "Flight", "broken", "crack", "crack_lines", "debris", "dust_fall", "flat_floor"]
