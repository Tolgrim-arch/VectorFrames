"""What a season does to a lit place that is already built: snow on its floor, its roofs and its trees; autumn in its leaves; every tree in blossom; petals, leaves or footprints on the ground.

    p = scenery("quiet-street", "morning")
    snowed(p)                                                                  # before `element`. `weather("snow")` does it by itself, with the light and the flakes
    autumn(p); fallen(p, "leaves")
"""

from __future__ import annotations

import colorsys
import math
import random
from collections.abc import Callable, Sequence
from itertools import pairwise
from typing import Any

from vectorframes.animation import Anim
from vectorframes.colour import mix, rgb
from vectorframes.places import P3, Face, Glow, Place, Sheet, _cut, _ground, _over, dot, normal
from vectorframes.weather import _between, open_floor

SNOW, SHADE = "#f3f6fd", "#c3d0ec"                                              # and the blue in its hollows
AUTUMN = ("#a8432c", "#d9692f", "#ec9a3a", "#f3c553")                           # from the dark leaves to the light ones
BLOOM = ("#d98aa6", "#efb0c2", "#fbd9e0")


def _hls(c: str) -> tuple[float, float, float]:
    h, li, s = colorsys.rgb_to_hls(*rgb(c))
    return h * 360, li, s


def green(c: str) -> bool:
    h, _, s = _hls(c)
    return 52 <= h <= 175 and s > 0.1


def pink(c: str) -> bool:
    h, li, s = _hls(c)
    return (h >= 315 or h <= 12) and s > 0.25 and li > 0.6


def _ramp(tones: Sequence[str], u: float) -> str:
    x = max(0.0, min(0.9999, u)) * (len(tones) - 1)
    return mix(tones[int(x)], tones[int(x) + 1], x % 1)


def _faces(s: Sheet, fn: Callable[[str], str]) -> None:
    keep = lambda c: c if isinstance(c, Glow) else fn(c)
    s.body, s.marks = [(p, keep(c)) for p, c in s.body], [(p, keep(c)) for p, c in s.marks]


def _spread(faces: Sequence[Face]) -> float:
    ys = [q[1] for p, _ in faces for q in p]
    xs = [q[0] + q[2] for p, _ in faces for q in p]
    return max(max(ys) - min(ys), max(xs) - min(xs))


# ----------------------------------------------------------------------------- trees and grass
def autumn(place: Place, k: float = 1.0, tones: Sequence[str] = AUTUMN) -> Place:
    """Leaves turn red, orange and yellow, each tree its own way, and the grass goes to straw. Pines stay green. k: 0 to 1, how far the season has gone."""
    r = random.Random(3)
    for s in place.sheets:
        if s.of in ("crown", "leaf"):
            turn = r.uniform(-0.18, 0.2)                                       # one tree is red, the next is golden
            _faces(s, lambda c, turn=turn: mix(c, _ramp(tones, (_hls(c)[1] - 0.36) * 2.1 + turn), 0.94 * k) if green(c) or (s.of == "crown" and pink(c)) else c)  # noqa: B023
        elif s.of != "pine" and s.takes and abs(normal(s.body[0][0])[1]) > 0.9 and green(s.body[0][1]):
            _faces(s, lambda c: mix(c, "#d9b061", 0.55 * k) if green(c) else c)
    return place


def bloom(place: Place, k: float = 1.0) -> Place:
    """Every tree in blossom, except pines, bushes and pots."""
    for s in place.sheets:
        if s.of == "crown" and _spread(s.body) > 1.7 and max(q[1] for p, _ in s.body for q in p) > 2.2:
            _faces(s, lambda c: mix(c, _ramp(BLOOM, (_hls(c)[1] - 0.42) * 2.4), 0.95 * k) if green(c) else c)
    return place


# ----------------------------------------------------------------------------- snow
def _capped(faces: Sequence[Face], q: random.Random, share: float, white: Sequence[str]) -> list[Face]:
    """Each lump of a tree with snow on its top, whose lower edge is ragged."""
    out: list[Face] = []
    for i, (p, c) in enumerate(faces):
        out.append((p, c))
        lo, hi = min(v[1] for v in p), max(v[1] for v in p)
        if len(p) < 3 or hi - lo < 0.12 or isinstance(c, Glow):
            continue
        y = hi - (hi - lo) * share * q.uniform(0.8, 1.2)
        top = _cut(p, (0, 1, 0), y)
        if len(top) < 3:
            continue
        low = [v for v in top if abs(v[1] - y) < 1e-6]
        rest = [v for v in top if abs(v[1] - y) >= 1e-6]
        if len(low) == 2 and rest:                                             # the straight cut becomes a row of lobes
            k = next(j for j, v in enumerate(top) if v == low[0] and top[(j + 1) % len(top)] == low[1]) if any(top[j] == low[0] and top[(j + 1) % len(top)] == low[1] for j in range(len(top))) else next(j for j, v in enumerate(top) if v == low[1])
            a, b = top[k], top[(k + 1) % len(top)]
            n = max(2, min(6, round(math.dist(a, b) / 0.36)))
            deep = min(0.3, (hi - lo) * 0.13)
            lobes = [tuple(a[m] + (b[m] - a[m]) * u - (d if m == 1 else 0.0) for m in range(3)) for u, d in _lobes(n, deep * 0.6, deep * 1.3, q, 5)]
            top = [*top[:k + 1], *lobes, *top[k + 1:]]
        out.append((top, white[min(len(white) - 1, i * len(white) // max(1, len(faces)))]))
    return out


def _lobes(n: int, low: float, high: float, q: random.Random, fine: int) -> list[tuple[float, float]]:
    """A row of n round lobes of different sizes: (how far along, how deep)."""
    wide = [q.uniform(0.6, 1.4) for _ in range(n)]
    out, u, total = [], 0.0, sum(wide)
    for w in wide:
        deep = q.uniform(low, high)
        out += [(u + w / total * (j + 0.5) / fine, deep * math.sin(math.pi * (j + 0.5) / fine) ** 0.6) for j in range(fine)]
        u += w / total
    return out


def _lips(p: Sequence[P3], n: P3, eye: P3, thick: float, q: random.Random) -> list[list[P3]]:
    """The thickness of the snow on the edges of a surface that look at the camera: it hangs over them a little, in lobes."""
    out, m = [], [sum(v[i] for v in p) / len(p) for i in range(3)]
    for a, b in pairwise([*p, p[0]]):
        long = math.dist(a, b)
        flat = math.hypot(b[0] - a[0], b[2] - a[2])
        if long < 0.12 or flat < 0.6 * long:
            continue
        ex, ez = (b[2] - a[2]) / flat, -(b[0] - a[0]) / flat                   # across the edge, outwards
        mid = [(a[i] + b[i]) / 2 for i in range(3)]
        if ex * (mid[0] - m[0]) + ez * (mid[2] - m[2]) < 0:
            ex, ez = -ex, -ez
        if ex * (eye[0] - mid[0]) + ez * (eye[2] - mid[2]) <= 0.05 or a[1] + b[1] > (m[1] + 0.02) * 2 + 0.5:
            continue
        k = max(1, min(16, round(long / max(0.2, thick * 3.4))))
        at = lambda u, y, a=a, b=b, ex=ex, ez=ez: (a[0] + (b[0] - a[0]) * u + ex * 0.014, a[1] + (b[1] - a[1]) * u + y, a[2] + (b[2] - a[2]) * u + ez * 0.014)
        drop = [at(u, -thick * 0.25 - d) for u, d in _lobes(k, thick * 0.35, thick * 1.1, q, 6)]
        out.append([at(0.004, thick * 0.6), at(0.996, thick * 0.6), at(1, thick * 0.2), *reversed(drop), at(0, thick * 0.2)])
    return out


def snowed(place: Place, k: float = 1.0, *, heaps: int = 6, steps: bool = True, seed: int = 1) -> Place:
    """Snow over everything that looks at the open sky, with its thickness on the edges, on the trees, in heaps at the sides, and the footprints of who stands there. k: 0.4 a first coat, 1 all white."""
    q, eye = random.Random(seed), place.eye
    white = lambda c, u=1.0: mix(c, SNOW, min(1.0, (0.55 + 0.42 * k) * u))
    lips: list[tuple[float, list[P3]]] = []
    for s in list(place.sheets):
        if not s.seen or s.move:
            continue
        if s.of == "crown" and any(green(c) or pink(c) for _, c in s.body):
            tones = [mix(SHADE, SNOW, u) for u in (0.25, 0.6, 1.0)]
            s.body = _capped([(p, mix(c, "#8e9fb4", 0.28 * k)) for p, c in s.body], q, 0.3 + 0.24 * k, tones)
            continue
        if s.of == "pine":
            s.body = _capped([(p, mix(c, "#5c7a86", 0.3 * k)) for p, c in s.body], q, 0.2 + 0.22 * k, [SHADE, mix(SHADE, SNOW, 0.6), SNOW])
            continue
        if s.of == "leaf":
            s.body = [(p, white(c, 0.95) if q.random() < 0.42 * k else mix(c, "#93a5b8", 0.25 * k)) for p, c in s.body]
            continue
        up = place.facing(s)
        if up[1] < 0.3:
            continue
        faces = [p for p, _ in s.body]
        if _ground(s) and _spread(s.body) > 1.0:
            slim = 0.86 if _spread(s.body) > 3 else 0.95
            _faces(s, lambda c: white(c, 1.0))
            s.marks = [(p, mix(c, SNOW, slim * (0.6 + 0.4 * k))) if not isinstance(c, Glow) else (p, c) for p, c in s.marks]
            continue
        c0 = [sum(v[i] for p in faces for v in p) / sum(map(len, faces)) for i in range(3)]
        if s.takes and _between(place, (c0[0], c0[1] + 0.03, c0[2]), (c0[0] + 0.01, c0[1] + 14, c0[2] - 0.01), 0.004):
            continue
        base = s.body[0][1]
        _faces(s, lambda c, base=base: mix(white(base), white(c), 0.35))
        s.marks = [(p, mix(c, SNOW, 0.45)) for p, c in s.marks]
        if s.takes and c0[1] > 0.12:
            area = _spread(s.body)
            for p in faces if len(faces) < 5 else ():
                d = math.dist(c0, eye)
                lips += [(area / max(1.0, d), z) for z in _lips(p, up, eye, min(0.13, 0.035 + 0.045 * area) * (0.5 + 0.5 * k), q)]
    for _, z in sorted(lips, key=lambda x: -x[0])[:260]:
        place.add((z, SNOW), casts=False)
    far = next((s for s in place.sheets if _ground(s) and _spread(s.body) > 6), None)
    if far is not None:                                                        # hollows that the wind leaves
        for x, z in open_floor(place, 26, near=1.8, far=16, seed=seed + 4):
            a, b = q.uniform(0.35, 1.1) * (0.7 + z * 0.06), q.uniform(0.05, 0.14) * (0.7 + z * 0.06)
            far.marks.append(([(x + math.cos(t) * a, far.body[0][0][0][1], z + math.sin(t) * b * (1 + 0.4 * math.cos(2 * t))) for t in (math.tau * j / 14 for j in range(14))], mix(SNOW, q.choice((SHADE, SHADE, "#ffffff")), q.uniform(0.2, 0.45))))
    if heaps:
        _heaps(place, heaps, k, q)
    if steps:
        footprints(place, seed=seed)
    return place


def _heaps(place: Place, n: int, k: float, q: random.Random) -> None:
    """Snow heaped at the sides, where nobody walks."""
    sp, done = place.space, []
    spots = [v[:2] for v in place.spots.values()] + [(_now(f.x), _now(f.z)) for f in place.figures]
    for x, z in open_floor(place, 90, near=3.2, far=12, seed=9):
        side = x * sp.c - z * sp.s
        depth = x * sp.s + z * sp.c
        if len(done) >= n or abs(side) < 0.27 * depth or any(math.dist((x, z), v) < 1.0 for v in (*spots, *done)):
            continue
        w, h = q.uniform(0.7, 1.5), q.uniform(0.16, 0.34) * (0.5 + 0.5 * k)
        with place.at(x, z, turn=-math.degrees(math.atan2(sp.s, sp.c))):
            lump = lambda w, h, dx=0.0, z=0.0: [(dx + w * (j / 20 - 0.5), max(0.0, h * math.sin(math.pi * j / 20) ** 0.75 * (1 + 0.1 * math.sin(0.7 * j + w * 9))), z) for j in range(21)]
            place.add((lump(w, h), mix(SHADE, SNOW, 0.55)), casts=False)
            place.add((lump(w * 0.74, h * 0.7, -w * 0.13, -0.12), SNOW), casts=False)
        done.append((x, z))


_now: Callable[[Any], float] = lambda v: float(v.value(0) if isinstance(v, Anim) else v)


def footprints(place: Place, color: str = "#a9bbe2", n: int = 9, *, seed: int = 1) -> Place:
    """The steps in the snow of whoever stands there: they come from the side that is nearest, a little from the front."""
    for i, f in enumerate(place.figures):
        if isinstance(f.x, Anim) or isinstance(f.z, Anim) or _now(f.y) > 0.05:
            continue
        x, z, sp = float(f.x), float(f.z), place.space
        way = 1 if x * sp.c - z * sp.s > 0 else -1
        dx, dz = way * sp.c * 0.8 - sp.s * 0.5, -way * sp.s * 0.8 - sp.c * 0.5
        out: list[Face] = []
        for j in range(n):
            u = 0.24 + 0.3 * j
            s = 0.075 * (1 if j % 2 else -1)
            a, b = x + dx * u + 0.05 * math.sin(j) - dz * s, z + dz * u + dx * s
            if dot((a - 0.0, 0, b), (sp.s, 0, sp.c)) < 1.2:
                break
            out.append(([(a + dx * math.cos(t) * 0.085 - dz * math.sin(t) * 0.042, 0.013, b + dz * math.cos(t) * 0.085 + dx * math.sin(t) * 0.042) for t in (math.tau * v / 10 for v in range(10))], color))
        if out:
            place.add(*out, casts=False)
    return place


# ----------------------------------------------------------------------------- what lies on the ground
def fallen(place: Place, what: str = "petals", n: int = 170, *, tones: Sequence[str] | None = None, seed: int = 1) -> Place:
    """Petals or leaves on the open floor, more of them in drifts. What falls after goes through the air: `weather_leaves.flurry`."""
    q, leaf = random.Random(seed), what == "leaves"
    tones = tones or (AUTUMN if leaf else ("#f0a9bd", "#f9ccd7", "#fde8ec"))
    spots = open_floor(place, max(12, n // 4), near=1.9, far=13, seed=seed + 2)
    if not spots:
        return place
    out: list[Face] = []
    for i in range(n):
        x, z = spots[i] if i < len(spots) else spots[int(len(spots) * q.random() ** 2.2)]
        if i >= len(spots):
            x, z = x + q.gauss(0, 0.22), z + q.gauss(0, 0.16)
        L, a = (q.uniform(0.07, 0.12) if leaf else q.uniform(0.032, 0.055)) * (1 + 0.03 * z), q.uniform(0, math.tau)
        u, v = (math.cos(a) * L, math.sin(a) * L), (-math.sin(a) * L, math.cos(a) * L)
        shape = ((-1, 0), (-0.3, 0.55), (0.45, 0.42), (1.05, 0), (0.45, -0.42), (-0.3, -0.55)) if leaf else ((-0.9, 0), (0.1, 0.62), (0.9, 0.4), (0.66, 0), (0.9, -0.4), (0.1, -0.62))
        out.append(([(x + u[0] * m + v[0] * w, 0.016, z + u[1] * m + v[1] * w) for m, w in shape], q.choice(tones)))
    for k in range(0, len(out), 60):
        place.add(*out[k:k + 60], casts=False)
    return place


def misted(place: Place, k: float = 1.0) -> Place:
    """Air full of water: what is far loses its colour, and every lamp has its halo."""
    sp = place.space
    for s in place.sheets:
        d = min((q[0] * sp.s + q[2] * sp.c for p, _ in s.body for q in p), default=0.0)
        if d > 5 and not _ground(s):
            s.far = max(s.far, min(0.8, (1 - math.exp(-(d - 5) / 11)) * 0.85 * k))
            fade = s.far * 0.8
            s.body, s.marks = [(p, Glow(_over(c, place.light.haze, fade)) if isinstance(c, Glow) else c) for p, c in s.body], [(p, Glow(_over(c, place.light.haze, fade)) if isinstance(c, Glow) else c) for p, c in s.marks]
    for lamp in place.lamps:
        lamp.halo = max(lamp.halo * 1.7, 0.95 * min(1.0, lamp.power))
    return place


__all__ = ["AUTUMN", "BLOOM", "SHADE", "SNOW", "autumn", "bloom", "fallen", "footprints", "misted", "snowed"]
