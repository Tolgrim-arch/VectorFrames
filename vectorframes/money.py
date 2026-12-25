"""Money that falls in the metres of a place: gold coins that bounce and make heaps, banknotes that swing down as leaves. Normally through `celebration.celebration("coins" | "bills" | "money", ...)`.

The coins are larger than real ones, because a real one would be a dot of light: 20 cm wide. Each piece is computed in real perspective on each frame.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from typing import Any

from vectorframes.celebration import NONE, P3, STEP, Piece, Stage, View, _ease, _poly, _Swarm, toward, turned
from vectorframes.colour import mix
from vectorframes.elements import Element, Extent
from vectorframes.handwriting import GLYPHS
from vectorframes.pathmath import bounds, flatten
from vectorframes.places import dot, unit

GOLD, PAPER = "#f7c23c", "#8cc79a"
SIGNS = {"$": "M58 26C56 8 44 0 31 0C15 0 4 10 4 25C4 40 16 45 31 49C47 53 60 59 60 75C60 91 47 100 31 100C16 100 4 91 2 74M31 -20V2M31 98V120", "€": GLYPHS["€"], "¥": "M0 0L32 46L64 0M32 46V100M8 56H56M8 76H56", "£": "M58 20C50 -8 18 -4 18 28V60C18 84 14 92 6 98M0 100H60M0 54H44"}


def signed(sign: str) -> list[list[tuple[float, float]]]:
    """The sign of the money as polygons inside a circle of radius 1. "star": without a currency."""
    if sign in ("star", "★", ""):
        return [[((0.62 if i % 2 == 0 else 0.27) * math.sin(math.pi * i / 5), -(0.62 if i % 2 == 0 else 0.27) * math.cos(math.pi * i / 5)) for i in range(10)]]
    d = SIGNS.get(sign)
    if d is None:
        raise ValueError(f"no sign {sign!r} for the money: use $ € ¥ £ or 'star'")
    x0, y0, x1, y1 = bounds(d)
    k, cx, cy = 1.3 / (y1 - y0), (x0 + x1) / 2, (y0 + y1) / 2
    return [_stroke([((x - cx) * k, (y - cy) * k) for x, y in line], 0.095) for line in flatten(d, 5)]


def _stroke(line: Sequence[tuple[float, float]], half: float) -> list[tuple[float, float]]:
    """A line with a body, with its ends cut and its corners sharp."""
    left, right = [], []
    for i, (x, y) in enumerate(line):
        ways = [(b[0] - a[0], b[1] - a[1]) for a, b in (line[max(0, i - 1):i + 1], line[i:i + 2]) if a != b] if 0 < i < len(line) - 1 else [(line[1][0] - x, line[1][1] - y) if not i else (x - line[-2][0], y - line[-2][1])]
        ways = [(-dy / math.hypot(dx, dy), dx / math.hypot(dx, dy)) for dx, dy in ways]
        nx, ny = sum(w[0] for w in ways) / len(ways), sum(w[1] for w in ways) / len(ways)
        k = half / max(0.35, nx * nx + ny * ny)
        left.append((x + nx * k, y + ny * k))
        right.append((x - nx * k, y - ny * k))
    return left + right[::-1]


class _Money:
    """What coins and banknotes share: when and from where they fall, and one group of nodes for each piece, from far to near."""

    SLOTS, TONED = 6, 0                                                         # nodes of a piece, and which one changes its colour with the light
    WIDTH = 1.0                                                                 # half of it, in metres, for each unit of size
    face: tuple[str, str, str]
    paints: list[dict[str, Any]]

    def __init__(self, stage: Stage) -> None:
        self.stage, self.w, self.h = stage, stage.w, stage.h
        self.pieces: list[Piece] = []

    def _finish(self) -> None:
        """Which pieces go in each slice of depth, in the order in which they are painted."""
        v = self.stage.home
        self.pieces = [q for q in self.pieces if q.path and not self.stage.covers(q)]
        self.rank: list[list[Piece]] = [[] for _ in self.stage.cuts]
        for q in sorted(self.pieces, key=lambda q: (-round(v.depth(q.path[-1][0], q.path[-1][2]) / 0.07), q.path[-1][1])):
            self.rank[self.stage.slice(v.depth(q.path[-1][0], q.path[-1][2]))].append(q)

    def rows(self, k: int, t: float) -> dict[str, str]:
        v, out = self.stage.view(t), {}
        for i, q in enumerate(self.rank[k]):
            now = self._one(q, t, v) if t >= q.born else None
            for j in range(self.SLOTS):
                out[f"_{1 + i * self.SLOTS + j}|d"] = now[0][j] if now else NONE
            out[f"_{1 + i * self.SLOTS + self.TONED}|fill"] = now[1] if now else self.face[0]
        shadows = [self._shadow(q, t, v) for q in self.rank[k] if q.born <= t < q.land]
        return {"_0|d": "".join(shadows) or NONE, **out}

    def _shadow(self, q: Piece, t: float, v: View) -> str:
        x, y, z = q.path[min(int((t - q.born) / STEP), len(q.path) - 1)]
        g, sun = self.stage.ground.at(x, z), self.stage.place.sun
        high = y - g
        if not 0 <= high < 1.6 or sun[1] > -0.2:
            return ""
        foot = v.see((x - sun[0] / sun[1] * high, g + 0.01, z - sun[2] / sun[1] * high))
        if foot is None:
            return ""
        k = q.size * self.WIDTH * (1 - 0.35 * high / 1.6)
        e, f = v.step((k, 0, 0), foot), v.step((0, 0, k * 0.8), foot)
        return _poly([(foot[0] + e[0] * math.cos(a) + f[0] * math.sin(a), foot[1] + e[1] * math.cos(a) + f[1] * math.sin(a)) for a in (math.tau * i / 9 for i in range(9))])

    def layers(self, id: str) -> list[list[Element]]:
        dark = {"fill": mix(self.stage.light.blue, "#1d2550", 0.7), "opacity": "0.3"}
        return [[_Swarm(f"{id}_{k}", self, k, [dark, *(s for _ in mine for s in self.paints)])] if mine else [] for k, mine in enumerate(self.rank)]


class Coins(_Money):
    """Gold coins. heaps: how many of them go to the two or three heaps, 0 to 1; the rest is scattered."""

    TONED = 1

    def __init__(self, stage: Stage, *, strength: float = 0.6, rain: tuple[float | None, float | None] = (None, None), bursts: Sequence[tuple[float, Extent, int]] = (), sign: str = "$", color: str | None = None, heaps: float = 0.68, size: float = 1.0, seed: int = 1) -> None:
        super().__init__(stage)
        r, li, gold = random.Random(seed * 13 + 1), stage.light, color or GOLD
        night = li.name == "night"
        glad = lambda c: mix(li.lit(c), c, 0.5 if night else 0.25)
        deep = mix(gold, "#a8561c", 0.55)
        self.face = (glad(mix(gold, "#fff6c8", 0.38)), glad(gold), mix(glad(mix(gold, "#c9781f", 0.45)), li.shaded(gold), 0.3))
        self.mark = signed(sign)
        ring = glad(mix(gold, "#dd9a2a", 0.6))
        self.paints = [{"fill": mix(glad(deep), li.shaded(deep), 0.25)}, {"fill": self.face[0]}, {"fill": ring}, {"fill": glad(mix(gold, "#a8561c", 0.62))}, {"fill": "#fffbe6"}]
        self.SLOTS, self.R, self.T = 5, 0.105 * size, 0.034 * size
        self.high: dict[tuple[int, int], float] = {}
        self.rings: list[tuple[float, float, float]] = []                       # when, across (-1 to 1), how near: for the sound
        a, b = rain
        begin, end = -2.6 if a is None else a, (stage.dur if b is None else min(b, stage.dur)) - 0.1
        many = max(0, round((end - begin) * 72 * strength))
        spots = self._spots(r)
        for i in range(many):
            t = begin + (end - begin) * (i + r.random()) / max(1, many)
            if r.random() < heaps and spots:
                x, z = spots[r.randrange(len(spots))]
                x, z = x + r.gauss(0, 0.14), z + r.gauss(0, 0.14)
                d = stage.home.depth(x, z)
                p = (x, min(stage.home.py + d * stage.home.eye.horizon / stage.home.f + 0.3, stage.top - 0.1), z)
            else:
                p = stage.somewhere(r, 2.2, 1.7, 0.52)
            self.pieces.append(Piece(t, p, (r.gauss(0, 0.12), -2.2, r.gauss(0, 0.12)), self.R * r.uniform(0.92, 1.08), seed=r.random()))
        v = stage.home
        for t, box, n in bursts:
            for _ in range(n):
                x, y = r.uniform(box[0], box[2]), r.uniform(box[1], box[3])
                across, up, away = (x - (box[0] + box[2]) / 2) / max(60, box[2] - box[0]) * 4.4 + r.gauss(0, 0.5), r.uniform(1.0, 4.6), r.uniform(-0.2, 1.4)
                self.pieces.append(Piece(t + r.random() * 0.04, v.back(x, y, 3.3 + r.uniform(-0.3, 0.3)), (across * v.c + away * v.s, up, away * v.c - across * v.s), self.R * r.uniform(0.75, 0.95), seed=r.random()))
        for q in sorted(self.pieces, key=lambda q: q.born):
            self._fall(q, r)
        self._finish()

    def _spots(self, r: random.Random) -> list[tuple[float, float]]:
        """Where the heaps grow: open floor at both sides of whoever stands there, or in the middle."""
        st, v, out = self.stage, self.stage.home, []
        d = st.split or 4.6
        for side, more in ((-0.62, -0.35), (0.66, 0.1), (-0.2, 1.7), (0.3, -0.9)):
            for k in range(6):
                far = max(2.6, d + more + 0.3 * k)
                a = side * 0.5 * st.w / v.f * far * (0.9 + 0.02 * k)
                x, z = v.px + a * v.c + far * v.s, v.pz + far * v.c - a * v.s
                if all(st.ground.at(x + i * 0.25, z + j * 0.25) < 0.2 for i in (-1, 0, 1) for j in (-1, 0, 1)) and (st.place.inside is False or far < st.far - 0.4):
                    out.append((x, z))
                    break
        return out[:3]

    # -- the heap: how high the coins reach in cells of half a coin
    def _cell(self, x: float, z: float) -> tuple[int, int]:
        return round(x / 0.05), round(z / 0.05)

    def _level(self, x: float, z: float) -> float:
        return max(self.stage.ground.at(x, z), self.high.get(self._cell(x, z), 0.0))

    def _settle(self, x: float, z: float) -> tuple[float, float, float]:
        """A coin slides to where the heap is lower, as long as it is steep."""
        R = self.R
        for _ in range(14):
            here = self._level(x, z)
            best, to = here - 0.62 * R, None
            for i in range(8):
                a = math.tau * i / 8
                u, w = x + 1.1 * R * math.cos(a), z + 1.1 * R * math.sin(a)
                if self.stage.ground.at(u, w) <= self.stage.ground.at(x, z) + 0.05 and self._level(u, w) < best:
                    best, to = self._level(u, w), (u, w)
            if to is None:
                break
            x, z = to
        y = self._level(x, z)
        i0, j0 = self._cell(x, z)
        for i in range(-2, 3):
            for j in range(-2, 3):
                if i * i + j * j <= 5:
                    c = (i0 + i, j0 + j)
                    self.high[c] = max(self.high.get(c, 0.0), y + self.T * (0.92 if i * i + j * j < 4 else 0.55))
        return x, y, z

    def _fall(self, q: Piece, r: random.Random) -> None:
        st = self.stage
        (x, y, z), (vx, vy, vz), t, hops = q.p, q.v, q.born, 0
        while t < st.dur + STEP and len(q.path) < 3000:
            q.path.append((x, y, z))
            vy = max(-9.5, vy - 9.0 * STEP)
            nx, nz = x + vx * STEP, z + vz * STEP
            if st.ground.at(nx, nz) > y + 0.2:
                vx, vz, nx, nz = -0.3 * vx, -0.3 * vz, x, z
            x, z, y, t = nx, nz, y + vy * STEP, t + STEP
            floor = self._level(x, z)
            if y <= floor + self.T / 2 and vy < 0:
                y = floor + self.T / 2
                if hops < 3:
                    at = st.home.see((x, y, z))
                    if at and 0 <= t < st.dur:
                        self.rings.append((t, (at[0] - st.w / 2) / st.w * 2, min(1.0, at[2] / 420) * (0.55 ** hops)))
                hops += 1
                if -vy < 1.4 or hops > 2:
                    break
                vy, vx, vz = -vy * r.uniform(0.22, 0.38), vx * 0.5 + r.gauss(0, 0.5), vz * 0.5 + r.gauss(0, 0.5)
        else:
            return
        u, h, w = self._settle(x, z)
        n = max(1, round(math.dist((x, z), (u, w)) / 0.02))
        for i in range(1, min(n, 14) + 1):                                      # it slides down the heap
            k = _ease(i / min(n, 14))
            q.path.append((x + (u - x) * k, y + (h + self.T / 2 - y) * k, z + (w - z) * k))
        q.land = q.born + (len(q.path) - 1) * STEP

    def _pose(self, q: Piece, t: float) -> tuple[P3, P3]:
        """The normal of the coin and a direction inside it."""
        e = 9.7 * q.seed
        lean = 0.10 + 0.30 * ((q.seed * 7) % 1.0) * (1.0 if q.path[-1][1] > 0.08 + self.stage.ground.at(q.path[-1][0], q.path[-1][2]) else 0.15)
        rest = unit((lean * math.cos(5 * e), 1.0, lean * math.sin(5 * e)))
        axis = unit((math.cos(e), 0.25, math.sin(e)))
        if t >= q.land:
            n = rest
        else:
            left = q.land - t
            n = turned((0.0, 1.0, 0.0), axis, (8 + 7 * q.seed) * min(left, 5.0))
            if left < 0.4:                                                      # it wobbles before it lies down
                shake = left * 1.6
                n = toward(unit((rest[0] + shake * math.cos(30 * left), 1.0, rest[2] + shake * math.sin(30 * left))), n, _ease((left - 0.22) / 0.18))
        side = unit((n[1], -n[0], 0.0)) if abs(n[2]) > 0.9 else unit((-n[1] * math.cos(e) + 0.0, n[0] * math.cos(e) - n[2] * math.sin(e), n[1] * math.sin(e)))
        d = dot(side, n)
        return n, unit((side[0] - d * n[0], side[1] - d * n[1], side[2] - d * n[2]))

    def _one(self, q: Piece, t: float, v: View) -> tuple[list[str], str] | None:
        p = q.path[min(int((t - q.born) / STEP), len(q.path) - 1)]
        at = v.see(p)
        if at is None or not (-self.stage.edge < at[0] < self.w + self.stage.edge and -self.stage.edge < at[1] < self.h + self.stage.edge):
            return None
        n, U = self._pose(q, t)
        to = (p[0] - v.px, p[1] - v.py, p[2] - v.pz)
        if dot(n, to) > 0:                                                      # the side that we see
            n = (-n[0], -n[1], -n[2])
        V = (n[1] * U[2] - n[2] * U[1], n[2] * U[0] - n[0] * U[2], n[0] * U[1] - n[1] * U[0])
        R = q.size
        a, b, up = v.step(U, at), v.step(V, at), v.step(n, at)
        det = a[0] * b[1] - a[1] * b[0]
        if det < 0:
            b, det = (-b[0], -b[1]), -det
        x, y, h = at[0], at[1], self.T / 2
        front, back = (x + up[0] * h, y + up[1] * h), (x - up[0] * h, y - up[1] * h)
        # the circle as an ellipse: its two half axes and its turn
        E, F, G, K = (a[0] + b[1]) / 2, (a[0] - b[1]) / 2, (a[1] + b[0]) / 2, (a[1] - b[0]) / 2
        Q, S = math.hypot(E, K), math.hypot(F, G)
        major, minor, turn = (Q + S) * R, max(0.6, abs(Q - S) * R), math.degrees(math.atan2(K, E) + math.atan2(G, F)) / 2
        lean = (b[1] * up[0] - b[0] * up[1], a[0] * up[1] - a[1] * up[0])
        long = math.hypot(*lean)
        i, j = (lean[1] / long, -lean[0] / long) if long > 1e-9 else (1.0, 0.0)
        ex, ey = (a[0] * i + b[0] * j) * R, (a[1] * i + b[1] * j) * R
        side = 1 if ex * up[1] - ey * up[0] < 0 else 0
        fly = t < q.land - 0.1
        w = lambda *v: " ".join(f"{c:.0f}" if fly else f"{round(c, 1):g}" for c in v)
        arc = f"A{w(major, minor)} {turn:.0f} 0 {side} "
        edge = f"M{w(back[0] + ex, back[1] + ey)}{arc}{w(back[0] - ex, back[1] - ey)}L{w(front[0] - ex, front[1] - ey)}{arc}{w(front[0] + ex, front[1] + ey)}Z"

        def oval(k: float) -> str:
            half = f"a{w(major * k, minor * k)} {turn:.0f} 1 0 "
            return f"M{w(front[0] + ex * k, front[1] + ey * k)}{half}{w(-2 * ex * k, -2 * ey * k)}{half}{w(2 * ex * k, 2 * ey * k)}Z"

        small, flat = major < 11, minor < 0.2 * major
        put = lambda s: _poly([(front[0] + R * (a[0] * i + b[0] * j), front[1] + R * (a[1] * i + b[1] * j)) for i, j in s], fly)
        light = -dot(n, self.stage.place.sun)
        tone = self.face[0 if light > 0.75 else 1 if light > 0.12 else 2]
        shine = NONE
        if t < q.land:
            if light > 0.9 and not flat:
                shine = put([(-0.95, 0.1), (0.1, -0.95), (0.5, -0.82), (-0.82, 0.5)])
        elif not small:                                                        # a spark that comes and goes on some of the coins that lie there
            k = math.sin(2.1 * t + 40 * q.seed)
            if k > 0.93 and q.seed > 0.5:
                g, (fx, fy) = major * 0.62 * (k - 0.93) / 0.07, front
                shine = f"M{fx:.1f} {fy - g:.1f}Q{fx:.1f} {fy:.1f} {fx + g:.1f} {fy:.1f}Q{fx:.1f} {fy:.1f} {fx:.1f} {fy + g:.1f}Q{fx:.1f} {fy:.1f} {fx - g:.1f} {fy:.1f}Q{fx:.1f} {fy:.1f} {fx:.1f} {fy - g:.1f}Z"
        return [edge, oval(1.0), NONE if small or flat else oval(0.80), NONE if small or flat else "".join(put(s) for s in self.mark), shine], tone


class Bills(_Money):
    """Banknotes: they bend, swing from side to side and lie down where they land."""

    WIDTH = 0.15
    LONG, WIDE = 0.21, 0.098                                                    # half of each side, in metres

    def __init__(self, stage: Stage, *, strength: float = 0.6, rain: tuple[float | None, float | None] = (None, None), bursts: Sequence[tuple[float, Extent, int]] = (), sign: str = "$", color: str | None = None, size: float = 1.0, seed: int = 1) -> None:
        super().__init__(stage)
        r, li, paper = random.Random(seed * 17 + 5), stage.light, color or PAPER
        glad = lambda c: mix(li.lit(c), c, 0.5 if li.name == "night" else 0.25)
        pale, ink = mix(paper, "#fffbe8", 0.62), mix(paper, "#1d5a48", 0.55)
        self.face = (glad(mix(pale, "#ffffff", 0.35)), glad(pale), mix(glad(pale), li.shaded(pale), 0.45))
        self.mark = signed(sign)
        self.paints = [{"fill": self.face[0]}, {"fill": glad(paper), "fill-rule": "evenodd"}, {"fill": glad(ink)}, {"fill": li.shaded(ink), "opacity": "0.24"}]
        self.SLOTS, self.size, self.rings = 4, size, []
        a, b = rain
        room = stage.top < 50
        begin, end = (-2.4 if room else -6.0) if a is None else a, stage.dur if b is None else min(b, stage.dur)
        many = max(0, round((end - begin) * 30 * strength * (0.7 if room else 1.0)))
        for i in range(many):
            self.pieces.append(Piece(begin + (end - begin) * (i + r.random()) / max(1, many), stage.somewhere(r, 2.3, 1.35, 0.55), (0, -1.2, 0), size, seed=r.random()))
        v = stage.home
        for t, box, n in bursts:
            for _ in range(n):
                x, y = r.uniform(box[0], box[2]), r.uniform(box[1], box[3])
                across, up, away = (x - (box[0] + box[2]) / 2) / max(60, box[2] - box[0]) * 8 + r.gauss(0, 1.2), r.uniform(1.0, 6.5), r.uniform(-0.2, 1.6)
                self.pieces.append(Piece(t + r.random() * 0.05, v.back(x, y, 3.3 + r.uniform(-0.3, 0.3)), (across * v.c + away * v.s, up, away * v.c - across * v.s), 0.8 * size, seed=r.random()))
        for i, q in enumerate(sorted(self.pieces, key=lambda q: q.born)):
            self._fall(q, r, 0.004 * (i % 12))
        self._finish()

    def _fall(self, q: Piece, r: random.Random, lift: float) -> None:
        st, (x, y, z), (vx, vy, vz), t = self.stage, q.p, q.v, q.born
        slow, k = r.uniform(1.15, 1.7), math.exp(-2.1 * STEP)
        beat, wide = 2.3 + 1.5 * q.seed, 0.75
        yaw = 40 * q.seed
        while t < st.dur + STEP:
            q.path.append((x, y, z))
            u = t - q.born
            side = wide * math.cos(beat * u + 9 * q.seed) * min(1.0, u * 1.5)   # as a leaf: fast through the middle, still at the ends
            vx, vy, vz = st.wind + (vx - st.wind) * k, -slow * (0.55 + 0.9 * math.cos(beat * u + 9 * q.seed) ** 2) + (vy + slow) * k, vz * k
            nx, nz = x + (vx + side * math.cos(yaw)) * STEP, z + (vz + side * math.sin(yaw)) * STEP
            under = st.ground.at(nx, nz)
            if y > st.top - 0.1 and vy > 0:
                vy = 0.0
            if under > y + 0.25:
                nx, nz, under = x, z, st.ground.at(x, z)
            x, z, y, t = nx, nz, y + vy * STEP, t + STEP
            if y <= under + 0.02 + lift and vy < 0:
                q.path.append((x, under + 0.02 + lift, z))
                q.land = t
                at = st.home.see((x, y, z))
                if at and 0 <= t < st.dur:
                    self.rings.append((t, (at[0] - st.w / 2) / st.w * 2, min(1.0, at[2] / 420)))
                return

    def _one(self, q: Piece, t: float, v: View) -> tuple[list[str], str] | None:
        u = t - q.born
        p = q.path[min(int(u / STEP), len(q.path) - 1)]
        at = v.see(p)
        if at is None or not (-self.stage.edge - 70 < at[0] < self.w + self.stage.edge + 70 and -self.stage.edge - 70 < at[1] < self.h + self.stage.edge + 70):
            return None
        yaw, beat = 40 * q.seed, 2.3 + 1.5 * q.seed
        c, s = math.cos(yaw), math.sin(yaw)
        air = _ease((q.land - t) / 0.3) if q.land < 1e8 else 1.0
        tilt = -0.95 * math.sin(beat * u + 9 * q.seed) * air
        roll = (0.55 * math.sin(1.7 * u + 20 * q.seed) + (0.5 if q.seed > 0.5 else -0.4)) * air
        L = (c * math.cos(tilt), math.sin(tilt), s * math.cos(tilt))            # along the note, across it, and out of it
        X = turned((-s, 0.0, c), L, roll)
        N = (X[1] * L[2] - X[2] * L[1], X[2] * L[0] - X[0] * L[2], X[0] * L[1] - X[1] * L[0])
        if N[1] < 0:
            N = (-N[0], -N[1], -N[2])
        a, b, n = v.step(L, at), v.step(X, at), v.step(N, at)
        A, B = self.LONG * q.size, self.WIDE * q.size
        bend = A * (0.42 * air * math.sin(2.6 * u + 7 * q.seed) + (0.10 if q.seed > 0.4 else 0.05))
        wave = 5.0 * u + 11 * q.seed

        def on(i: float, j: float) -> tuple[float, float]:
            h = bend * (1 - i * i) + 0.06 * A * air * math.sin(3 * i + wave)
            return at[0] + A * i * a[0] + B * j * b[0] + h * n[0], at[1] + A * i * a[1] + B * j * b[1] + h * n[1]

        steps = (-1, -0.5, 0, 0.5, 1) if at[2] * A > 60 else (-1, 0, 1)
        fly = t < q.land - 0.1
        frame = lambda x, y: _poly([on(i * x, -y) for i in steps] + [on(i * x, y) for i in reversed(steps)], fly)
        light = abs(dot(N, self.stage.place.sun))
        tone = self.face[0 if light > 0.7 else 1 if light > 0.3 else 2]
        paper = frame(1, 1)
        if at[2] * A < 14:
            return [paper, frame(0.55, 0.5), NONE, NONE], tone
        r, way = 0.62, 1 if a[0] * b[1] - a[1] * b[0] > 0 else -1                 # a sign is never seen in a mirror
        oval = _poly([on(r * B / A * math.cos(w), r * math.sin(w)) for w in (math.tau * i / 9 for i in range(9))], fly)
        corner = "".join(_poly([on(i * 0.72 + dx * 0.07, dy * 0.16) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fly) for i in (-1, 1)) if at[2] * A > 60 else ""
        sign = "".join(_poly([on(i * r * B / A * 0.95, j * r * 0.95 * way) for i, j in s], fly) for s in self.mark)
        # the half that turns away from the sun is a little darker
        slope = [(-2 * bend * i, i) for i in (-0.6, 0.6)]
        lit = [dot(unit((N[0] - k / A * L[0], N[1] - k / A * L[1], N[2] - k / A * L[2])), self.stage.place.sun) for k, _ in slope]
        away = NONE
        if abs(lit[0] - lit[1]) > 0.12:
            q0, q1 = (-1, 0) if abs(lit[0]) < abs(lit[1]) else (0, 1)
            away = _poly([on(q0 + (q1 - q0) * i / 3, -1) for i in (0, 1.5, 3)] + [on(q1 - (q1 - q0) * i / 3, 1) for i in (0, 1.5, 3)], fly)
        return [paper, frame(0.93, 0.84) + frame(0.86, 0.68) + oval + corner, sign, away], tone


__all__ = ["Bills", "Coins", "signed"]
