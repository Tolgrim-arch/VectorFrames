"""Explosions, fire and smoke, drawn: the pieces of `destruction.Destruction`, which puts them in a lit place or in a flat scene with their light, their sound and what they break. Alone:

    explosion("boom", at=1.2, size=1.4, x=540, y=1500)                          # its origin is the floor under it; size 1 is a ball of fire of 1.2 m, and 330 px are 1 m
    fire("fire", w=420, h=520, at=0.5, x=540, y=1500)                           # flames on a base of that width
    fire("fire", line=((200, 640), (880, 640)), h=180)                          # the top of a word, a roof or a table burns
    smoke("smoke", h=1100, w=190, wind=0.3, x=540, y=1500)                      # a column; `at` and `until`: it begins, it stops
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from typing import Any

from vectorframes.animation import Anim, _noise1
from vectorframes.colour import mix
from vectorframes.drawing import glow
from vectorframes.elements import Element, Group, Outline, Path
from vectorframes.weather import _Of

TAU = math.tau
METRE = 330.0                                                                  # px of a metre in the pieces: the same as in the drops of the rain
Point = tuple[float, float]
FLAMES = ("#e4482b", "#ff8a2b", "#ffc93f", "#fff2bd")                          # from the edge to the core
SMOKE = ("#4d4552", "#665c68", "#82767f")                                      # in the shade, itself, in the light
DUST = ("#a98f76", "#c9b096", "#e3cfb4")


# ----------------------------------------------------------------------------- small things
def _smooth(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


LOBES = [(TAU * (k + 0.5 * math.sin(2.3 * k + 1)) / 7 * 1.0, 0.86 + 0.09 * math.sin(4.1 * k)) for k in range(7)]             # angle and distance of the valleys between the lobes


def _ball(x: float, y: float, r: float, q: float = 0.0) -> str:
    """A lump of smoke: a cauliflower of seven lobes, or a circle if it is small. q: how it is turned."""
    if r < 1.5:
        return ""
    if r < 16:
        return f"M{x - r:.0f} {y:.0f}a{r:.0f} {r:.0f} 0 1 1 {2 * r:.0f} 0a{r:.0f} {r:.0f} 0 1 1 {-2 * r:.0f} 0Z"
    p = [(x + math.cos(a + q) * r * k, y + math.sin(a + q) * r * k) for a, k in LOBES]
    out = f"M{p[-1][0]:.0f} {p[-1][1]:.0f}"
    for i, (px, py) in enumerate(p):
        a = 0.60 * math.dist(p[i - 1], (px, py))
        out += f"A{a:.0f} {a:.0f} 0 0 1 {px:.0f} {py:.0f}"
    return out + "Z"


def _poly(pts: Sequence[Point]) -> str:
    return "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + "Z"


def _soft(pts: Sequence[Point]) -> str:
    """A closed line without corners: it passes halfway between its points."""
    n = len(pts)
    mid = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    return f"M{mid[-1][0]:.0f} {mid[-1][1]:.0f}" + "".join(f"Q{x:.0f} {y:.0f} {mid[i][0]:.0f} {mid[i][1]:.0f}" for i, (x, y) in enumerate(pts)) + "Z"


def presence(at: float | None, until: float | None, rise: float = 0.7, fall: float = 1.0) -> Anim:
    """How much of something is there, from 0 to 1: it grows from `at` and dies from `until`. None: it was already there, it does not end."""
    def k(t: float) -> float:
        a = 1.0 if at is None else _smooth((t - at) / rise)
        return a if until is None else a * (1 - _smooth((t - until) / fall))

    return _Of(k, [q for q in (at, None if at is None else at + rise, until, None if until is None else until + fall) if q is not None])


def flicker(seed: int = 1, low: float = 0.72, k: Anim | None = None) -> Anim:
    """The light of a fire, between low and 1: slow breath and a quick tremble, never a blink. k: how much fire there is."""
    def f(t: float) -> float:
        v = 0.5 + 0.38 * _noise1(t * 3.1 + 7 * seed, seed) + 0.24 * _noise1(t * 8.3 + seed, seed + 5)
        return (low + (1 - low) * max(0.0, min(1.0, v))) * (k.value(t) if k is not None else 1.0)

    return _Of(f, [q.t for q in k.keys] if k is not None else [])


def _lumps(id: str, rows: Any, tones: Sequence[str], sun: int, slices: int = 3) -> list[Element]:
    """Balls that overlap, with volume: each slice of them, from the back to the front, in the shade, in its colour and in the light. rows(t) gives (slice, x, y, radius, turn) of each ball."""
    out: list[Element] = []
    for s in range(slices):
        for k, (dx, dy, z) in enumerate(((0.0, 0.0, 1.0), (0.13 * sun, -0.15, 0.80), (0.30 * sun, -0.34, 0.47))):
            draw = lambda t, s=s, dx=dx, dy=dy, z=z: "".join(_ball(x + dx * r, y + dy * r, r * z, q) for i, x, y, r, q in rows(t) if i == s) or "M0 0"
            back = 0.16 * (1 - s / max(1, slices - 1))                          # what is behind is a little darker
            out.append(Path(f"{id}_{s}{'abc'[k]}", d=Outline(draw), fill=mix(tones[k], tones[0], back)))
    return out


# ----------------------------------------------------------------------------- smoke
def smoke(id: str, *, h: float = 1100, w: float = 190, wind: float = 0.22, at: float | None = None, until: float | None = None, tones: Sequence[str] = SMOKE, hot: str | None = None, speed: float = 1.0, n: int = 26, sun: int = -1, seed: int = 1, **kw: Any) -> Group:
    """A column of smoke that climbs from (0, 0): thin at its foot, wide above, bent by the wind (px to the right for each px up). tones: in the shade, itself, in the light, which comes from the left (sun=-1) or the right (1).
    hot: colour of the fire that lights its foot. speed: 1 a fire, 0.5 something that smoulders."""
    r = random.Random(seed)
    life = 3.4 / speed * max(0.6, h / 1100) ** 0.6
    lots = [(i / n, r.uniform(-1, 1), r.uniform(0.72, 1.2), r.uniform(0, TAU), i % 3, r.uniform(-0.5, 0.5)) for i in range(n)]

    def rows(t: float) -> list[tuple[int, float, float, float, float]]:
        out = []
        for phase, side, big, q, s, turn in lots:
            lap, u = divmod(t / life + phase, 1.0)
            born = t - u * life
            if (at is not None and born < at) or (until is not None and born > until):
                continue
            up = u ** 0.82
            y = -h * up
            x = wind * h * up ** 1.5 + side * w * (0.12 + 0.62 * u) + 0.10 * w * math.sin(2.1 * t + 5 * up + q)
            size = w * big * (0.30 + 0.62 * u ** 0.75) * min(1.0, 0.35 + 6 * u) * (1 - _smooth((u - 0.68) / 0.32))
            out.append((s, x, y, size, q + turn * u * 5 + lap))
        return sorted(out, key=lambda v: v[2])                                  # the high ones behind

    kids = _lumps(id, rows, tones, sun)
    if hot:                                                                    # the fire lights it from below
        kids.append(Path(f"{id}_hot", d=Outline(lambda t: "".join(_ball(x, y + size * 0.34, size * 0.6 * (1 + y / (0.22 * h)), q) for _, x, y, size, q in rows(t) if y > -0.22 * h) or "M0 0"), fill=hot, opacity=0.55))
    return Group(id, children=kids, **kw)


# ----------------------------------------------------------------------------- fire
def fire(id: str, *, w: float = 420, h: float = 520, line: tuple[Point, Point] | None = None, at: float | None = None, until: float | None = None, strength: float = 1.0, wind: float = 0.0, colors: Sequence[str] = FLAMES, sparks: int = 12, light: bool = True, seed: int = 1, **kw: Any) -> Group:
    """Flames on a base of width w, with its middle at (0, 0), or along a line (the top of a word, a roof), where all of them are alike. h: the height of the tallest ones. at, until: it catches and it goes out.
    colors: from the edge to the core, for a fire of another colour. sparks: embers that fly up. light: its halo in the air."""
    r = random.Random(seed)
    (ax, ay), (bx, by) = line or ((-w / 2, 0.0), (w / 2, 0.0))
    long = math.dist((ax, ay), (bx, by))
    many = max(3, round(long / max(34.0, h * 0.17)))
    k = presence(at, until, 0.9, 1.1)
    tongues = []
    for i in range(many):
        u = (i + 0.5) / many + r.uniform(-0.22, 0.22) / many
        hill = 1.0 if line else 0.30 + 0.76 * math.sin(math.pi * u) ** 1.3      # a bonfire has its peak in the middle
        tongues.append((u, hill * r.uniform(0.74, 1.12), long / many * r.uniform(0.86, 1.25) * (1.0 if line else 0.62 + 0.5 * math.sin(math.pi * u)), r.uniform(0, 50), r.uniform(4.6, 7.2), r.randrange(100)))

    def tongue(t: float, row: tuple, z: float) -> str:
        """One flame: a body that waves from below upwards, wide near its foot, with a tip that is thrown."""
        u, hill, wide, phase, beat, s = row
        force = k.value(t - 0.25 * abs(u - 0.5) if at is not None else t) * strength
        if force < 0.03:
            return ""
        tall = h * hill * force * (0.70 + 0.42 * _noise1(t * 2.7 + phase, s) + 0.16 * math.sin(beat * 1.9 * t + phase)) * (1 - 0.94 * (1 - z) ** 0.85)
        half = wide * (0.62 + 0.38 * force) * (0.42 + 0.58 * z)
        x0, y0 = ax + (bx - ax) * u, ay + (by - ay) * u
        left, right, m = [], [], 6
        for j in range(m + 1):
            v = j / m
            sway = (0.10 * tall + 0.35 * wide) * v ** 1.25 * math.sin(4.6 * v - beat * t + phase) * 0.62 + wind * tall * v ** 1.5
            body = half * ((1 - v) ** 0.72) * (0.86 + 0.62 * math.sin(math.pi * min(1.0, v * 1.7 + 0.12)))
            y = y0 - tall * v
            left.append((x0 + sway - body, y))
            right.append((x0 + sway + body, y))
        low = 0.16 * half
        pts = [(left[0][0] * 0.55 + right[0][0] * 0.45, y0 + low), *left[:-1], (left[-1][0], left[-1][1]), (left[-1][0], left[-1][1] - 0.04 * tall), *right[:-1][::-1], (left[0][0] * 0.45 + right[0][0] * 0.55, y0 + low)]
        return _soft(pts)

    licks = [(r.random(), r.uniform(0.75, 1.25), r.choice(tongues), r.uniform(0, 9)) for _ in range(max(3, many // 2))]

    def lick(t: float, z: float) -> str:
        """Pieces of flame that come off the tips, climb and go out."""
        out = []
        for phase, trip, row, q in licks:
            lap, v = divmod(t / (0.62 * trip) + phase, 1.0)
            force = k.value(t) * strength
            if force < 0.5:
                continue
            u, hill = row[0], row[1]
            x = ax + (bx - ax) * u + 0.16 * h * v * math.sin(q + 2.4 * lap + 5 * v) + wind * h * hill * (0.7 + 0.5 * v)
            y, s = ay + (by - ay) * u - h * hill * force * (0.74 + 0.52 * v), min(h, 520) * 0.075 * math.sin(math.pi * min(1.0, 0.18 + 0.85 * v)) * z
            lean = 0.5 * math.sin(q + 7 * v)
            out.append(_soft([(x, y + s * 1.2), (x - s * 0.72, y + s * 0.5), (x - s * 0.4 + lean * s, y - s * 0.7), (x + lean * 2 * s, y - s * 2.1), (x + s * 0.5 + lean * s, y - s * 0.6), (x + s * 0.72, y + s * 0.6)]))
        return "".join(out)

    kids: list[Element] = []
    mid = ((ax + bx) / 2, (ay + by) / 2)
    if light:
        halo = glow(f"{id}_halo", 1.0, colors[1], x=mid[0], y=mid[1] - 0.42 * h, strength=0.62)
        kids.append(Group(f"{id}_light", opacity=flicker(seed, 0.6, k), children=[halo]))
        halo.scale_x, halo.scale_y = long * 0.55 + h * 0.75, h * 1.12
    for j, z in enumerate((1.0, 0.74, 0.50, 0.27)):
        kids.append(Path(f"{id}_{j}", d=Outline(lambda t, z=z, j=j: "".join(tongue(t, row, z) for row in tongues) + (lick(t, 1.0 if not j else 0.5) if j < 2 else "") or "M0 0"), fill=colors[j]))
    if sparks:
        kids.append(embers(f"{id}_e", w=long * 0.8, h=h * 1.9, n=sparks, at=at, until=until, wind=wind + 0.08, color=colors[2], seed=seed, x=mid[0], y=mid[1] - 0.2 * h))
    return Group(id, children=kids, **kw)


def embers(id: str, *, w: float = 300, h: float = 900, n: int = 16, size: float = 7, at: float | None = None, until: float | None = None, wind: float = 0.1, color: str = "#ffc93f", seed: int = 1, **kw: Any) -> Path:
    """Specks of fire that climb from a base of width w, go to and fro and die."""
    r = random.Random(seed + 77)
    rows = [(r.random(), r.uniform(-0.5, 0.5), r.uniform(0.6, 1.3), r.uniform(1.3, 2.4), r.uniform(0, TAU)) for _ in range(n)]

    def draw(t: float) -> str:
        out = []
        for phase, side, big, trip, q in rows:
            u = (t / trip + phase) % 1.0
            born = t - u * trip
            if (at is not None and born < at) or (until is not None and born > until):
                continue
            x, y = side * w + 0.09 * h * u * math.sin(6 * u + q) + wind * h * u ** 1.4, -h * u ** 0.85
            s = size * big * (1 - u) ** 0.6
            c, d = math.cos(q + 5 * t) * s, math.sin(q + 5 * t) * s
            out.append(f"M{x + c:.0f} {y + d:.0f}L{x - d * .6:.0f} {y + c * .6:.0f}L{x - c:.0f} {y - d:.0f}L{x + d * .6:.0f} {y - c * .6:.0f}Z")
        return "".join(out) or "M0 0"

    return Path(id, d=Outline(draw), fill=color, **kw)


# ----------------------------------------------------------------------------- explosion
def explosion(id: str, at: float = 1.0, *, size: float = 1.0, air: bool = False, linger: float = 1.0, tones: Sequence[str] = SMOKE, dust: Sequence[str] = DUST, colors: Sequence[str] = FLAMES, streaks: int = 9, ring: bool = True, flat: float = 0.24, wind: float = 0.1, sun: int = -1, seed: int = 1, **kw: Any) -> Group:
    """A ball of fire at the second `at`, over the floor at (0, 0): a white star, fire that opens from inside, smoke that eats it and climbs, dust that runs along the floor, a ring and pieces with their trails.
    size: 1 is a ball of about 1.2 m of radius (400 px). air: in the air, with its middle at (0, 0) and without floor. linger: how long the smoke stays (1: some 2.6 s). flat: how flat the ring of the floor is seen."""
    r = random.Random(seed * 13 + 1)
    R = 400.0 * size
    high = 0.0 if air else -0.55 * R                                            # where its heart is
    puffs = []
    for i in range(24):
        a = TAU * (i * 0.618034) + r.uniform(-0.2, 0.2) if air else math.pi * (1 + (i * 0.618034 + r.uniform(-0.05, 0.05)) % 1.0)      # all around, or over the floor
        far = (0.25 + 0.75 * ((i * 0.37 + 0.2) % 1.0) ** 0.6)
        if i in (7, 15, 23):                                                    # the heart, before the others
            a, far = TAU * i / 24, 0.22
        puffs.append((a, far, r.uniform(0.30, 0.47) * (1.18 - 0.42 * far), r.uniform(0, TAU), i % 3, r.uniform(0.7, 1.3), r.uniform(0.82, 1.18)))

    def rows(t: float, layer: str) -> list[tuple[int, float, float, float, float]]:
        u = t - at
        if u < 0:
            return []
        out = []
        for a, far, big, q, s, up, late in puffs:
            open_ = 1 - math.exp(-13 * u)
            rise = R * (0.10 * u + 0.62 * up * max(0.0, u - 0.18) ** 1.15)
            d = R * far * open_ * (1 + 0.10 * u)
            x = math.cos(a) * d * 1.06 + wind * rise * 1.4 + 0.03 * R * math.sin(3 * u + q)
            y = high * (0.4 + 0.6 * open_) + math.sin(a) * d * 0.86 - rise
            grow = 1 - math.exp(-13 * u)
            if layer == "smoke":
                end = (1.15 + 0.75 * up) * linger * late
                k = grow * (0.94 + 0.22 * _smooth(u)) * (1 - _smooth((u - end) / (0.85 * linger)))
            else:
                j = int(layer)
                end = (0.62, 0.44, 0.29, 0.15)[j] * late * (1.25 - 0.5 * far) * (0.9 + 0.1 * size)
                k = grow * (0.95, 0.80, 0.62, 0.45)[j] * (1 - _smooth((u - end * 0.35) / end))
                x, y = x * (1 - 0.06 * j), y + (high - y) * 0.07 * j + R * 0.02 * j
            out.append((s, x, y, R * big * k, q + 0.8 * u * late))
        return out

    def star(t: float, z: float) -> str:
        u = t - at
        if not 0 <= u < 0.12:
            return "M0 0"
        n, k = 13, z * R * (0.75 + 9 * u) * (1 - _smooth((u - 0.05) / 0.07))
        rr = random.Random(seed + 3)
        return _poly([(math.cos(TAU * i / (2 * n) + 0.1) * k * (rr.uniform(0.95, 1.7) if i % 2 == 0 else 0.62), high * 0.9 + math.sin(TAU * i / (2 * n) + 0.1) * k * (rr.uniform(0.9, 1.5) if i % 2 == 0 else 0.62)) for i in range(2 * n)]) if k > 2 else "M0 0"

    kids: list[Element] = []
    g = 9.8 * METRE * 0.55
    shots = []
    for i in range(streaks):
        a = r.uniform(0, TAU) if air else math.radians(-90 + 78 * (2 * (i + r.uniform(0.15, 0.85)) / max(1, streaks) - 1))
        v, life = R * r.uniform(2.6, 4.4), r.uniform(0.55, 1.0)
        while not air and life > 0.1 and high + math.sin(a) * v * (1 - math.exp(-2.2 * life)) / 2.2 + g * life * life / 2 > 0:
            life -= 0.02                                                       # it ends on the floor
        shots.append((a, v, life, r.uniform(0.05, 0.085)))

    def trail(t: float, z: float, late: float) -> str:
        """The way that a piece has made in the last moments, thin behind."""
        out, u = [], t - at
        for a, v, life, thick in shots:
            top, low = min(u, life), max(0.02, u * 0.35 if u < life else u - life * 0.65)
            low = max(low, top - 0.30 * late)
            if u <= 0.02 or top - low < 0.015:
                continue
            up, down, m = [], [], 7
            for j in range(m + 1):
                q = low + (top - low) * j / m
                x, y = math.cos(a) * v * (1 - math.exp(-2.2 * q)) / 2.2, high + math.sin(a) * v * (1 - math.exp(-2.2 * q)) / 2.2 + g * q * q / 2
                vx, vy = math.cos(a) * v * math.exp(-2.2 * q), math.sin(a) * v * math.exp(-2.2 * q) + g * q
                w = R * thick * z * (j / m) ** 0.8 * (1 - 0.55 * u / (life * 1.65))
                n = math.hypot(vx, vy) or 1.0
                up.append((x - vy / n * w, y + vx / n * w))
                down.append((x + vy / n * w, y - vx / n * w))
            out.append(_poly([*up, *down[::-1]]))
        return "".join(out) or "M0 0"

    if not air:
        skirt = [(r.uniform(-1, 1), r.uniform(0.7, 1.2), r.uniform(0.5, 1.0), r.uniform(0, TAU), i % 2) for i in range(18)]

        def ground(t: float) -> list[tuple[int, float, float, float, float]]:
            u = t - at - 0.03
            if u < 0:
                return []
            out = []
            for i, (side, big, far, q, s) in enumerate(skirt):
                way = (1 if i % 2 else -1) * (0.35 + 0.65 * abs(side))
                x = way * R * 2.15 * far * (1 - math.exp(-3.2 * u))
                size_ = R * 0.25 * big * (1 - math.exp(-7 * u)) * (1.15 - 0.45 * abs(way) * far) * (1 - _smooth((u - 0.55 * big) / (1.1 * linger)))
                out.append((s, x, -size_ * (0.45 + 0.5 * u) + R * 0.10 * (s - 0.4), size_, q))
            return out

        if ring:
            def wave(t: float) -> str:
                u = (t - at) / 0.5
                if not 0 < u < 1:
                    return "M0 0"
                a = R * (0.5 + 2.9 * (1 - (1 - u) ** 2.6))
                b, thin = a * flat, (1 - u) ** 1.3 * 0.20
                hole = lambda a, b: f"M{-a:.0f} 0A{a:.0f} {b:.0f} 0 1 0 {a:.0f} 0A{a:.0f} {b:.0f} 0 1 0 {-a:.0f} 0Z"
                return hole(a, b) + hole(a * (1 - thin), b * (1 - thin * 1.5))
            kids.append(Path(f"{id}_wave", d=Outline(wave), rule="evenodd", fill="#fff4dc", opacity=0.85))
        kids += _lumps(f"{id}_dust", ground, dust, sun, 2)
    kids += [Path(f"{id}_trail", d=Outline(lambda t: trail(t, 1.0, 1.0)), fill=mix(tones[1], tones[2], 0.5)), Path(f"{id}_trailb", d=Outline(lambda t: trail(t, 0.55, 0.42) if t - at < 0.75 else "M0 0"), fill=colors[1])]
    kids += _lumps(f"{id}_smoke", lambda t: rows(t, "smoke"), tones, sun)
    kids += [Path(f"{id}_{j}", d=Outline(lambda t, j=j: "".join(_ball(x, y, k, q) for _, x, y, k, q in rows(t, str(j))) or "M0 0"), fill=colors[j]) for j in range(4)]
    kids += [Path(f"{id}_star", d=Outline(lambda t: star(t, 1.02)), fill=colors[2]), Path(f"{id}_starb", d=Outline(lambda t: star(t, 0.72)), fill="#ffffff")]
    kids.append(embers(f"{id}_e", w=R * 1.5, h=R * 2.6, n=16, size=8 * size ** 0.5, at=at + 0.1, until=at + 0.9, wind=wind, color=colors[2], seed=seed, y=high))
    return Group(id, children=kids, **kw)


__all__ = ["DUST", "FLAMES", "METRE", "SMOKE", "embers", "explosion", "fire", "flicker", "presence", "smoke"]
