"""Trees, bushes, hills, clouds, rocks, grass and water built as masses with a light side, a middle and a shadow, never as a lollipop.

Everything stands on (0, 0) and grows upwards. The same `sun` angle as in `drawing.solid`. `seed` changes the individual: a wood needs several seeds and sizes.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from typing import Any

from vectorframes import colour
from vectorframes.animation import loop
from vectorframes.drawing import blob, curve, leaf, place, solid, tube
from vectorframes.elements import Element, Gradient, Group, Path

TREES = ("round", "tall", "pine", "palm", "bare")


def _puffs(rng: random.Random, spots: Sequence[tuple[float, float, float]], seed: int, flat: float = 1.0, wobble: float = 0.09) -> str:
    return "".join(place(blob(r, r * flat * rng.uniform(0.86, 0.98), seed=seed + i, n=8, wobble=wobble), x, y) for i, (x, y, r) in enumerate(spots))


def _foliage(id: str, spots: Sequence[tuple[float, float, float]], color: str, sun: float, seed: int) -> list[Element]:
    """Three layers of overlapping masses: all of it in shadow, most in the local colour, and the light on the side of the sun."""
    rng, a = random.Random(seed), math.radians(sun)
    ux, uy = math.cos(a), math.sin(a)
    size = max(r for *_, r in spots)
    near = sorted(spots, key=lambda s: -(s[0] * ux + s[1] * uy))
    mid = [(x + ux * r * 0.2, y + uy * r * 0.2, r * 0.84) for x, y, r in spots]
    top = [(x + ux * r * 0.42, y + uy * r * 0.42, r * rng.uniform(0.4, 0.58)) for x, y, r in near[: max(2, round(len(near) * 0.6))]]
    dabs = "".join(place(leaf(size * 0.2, size * 0.12), x + rng.uniform(-r, r) * 0.7, y + rng.uniform(-r, r) * 0.6, rotation=rng.uniform(-70, 70)) for x, y, r in spots)
    return [Path(f"{id}_dark", d=_puffs(rng, spots, seed), fill=colour.shadow(color, 0.55)), Path(f"{id}_mid", d=_puffs(rng, mid, seed + 40), fill=color),
            Path(f"{id}_lit", d=_puffs(rng, top, seed + 80, 0.72, 0.17), fill=colour.light(color, 0.26)), Path(f"{id}_dabs", d=dabs, fill=colour.shadow(color, 0.3), opacity=0.55)]


def tree(id: str, kind: str = "round", height: float = 500, color: str = "#5f8f4e", trunk: str = "#6b4a3a", *, seed: int = 1, sun: float = -125, sway: float = 1.0, **kw: Any) -> Group:
    """kind: round (oak), tall (poplar), pine, palm, bare. sway: degrees that the wind bends it, 0 = still."""
    if kind not in TREES:
        raise ValueError(f"no tree {kind!r}: use {', '.join(TREES)}")
    rng, h, dark = random.Random(seed), height, colour.shadow(trunk, 0.5)
    wood: list[Element] = []
    top: list[Element] = []
    stem = lambda pts, w, n="tr": solid(f"{id}_{n}", tube(pts, w, "flat" if n == "tr" else "round"), trunk, sun=sun, shade=0.3)
    if kind in ("round", "bare"):
        lean = rng.uniform(-0.03, 0.03) * h
        limbs = [((0, -0.3 * h), (-0.11 * h, -0.45 * h), (-0.2 * h, -0.62 * h)), ((lean, -0.36 * h), (0.1 * h, -0.5 * h), (0.19 * h, -0.66 * h)), ((lean, -0.42 * h), (0.0, -0.6 * h), (0.03 * h, -0.84 * h))]
        wood = [Path(f"{id}_li{i}", d=tube(p, (0.045 * h, 0.03 * h, 0.01 * h)), fill=dark if i == 1 else trunk) for i, p in enumerate(limbs)]
        if kind == "bare":
            twigs = "".join(tube([(x, y), (x + s * 0.06 * h, y - 0.06 * h), (x + s * 0.08 * h, y - 0.15 * h)], (0.018 * h, 0.01 * h, 0.003 * h)) for p in limbs for (x, y), s in ((p[1], -1), (p[2], 1), (p[2], -1)))
            wood.append(Path(f"{id}_tw", d=twigs, fill=trunk))
        wood.append(solid(f"{id}_tr", curve([(-0.06 * h, 4, "corner"), (-0.032 * h, -0.08 * h), (-0.027 * h, -0.3 * h), (-0.02 * h + lean, -0.46 * h, "corner"), (0.02 * h + lean, -0.46 * h, "corner"), (0.03 * h, -0.28 * h), (0.034 * h, -0.08 * h), (0.066 * h, 4, "corner")]), trunk, sun=sun, shade=0.32))
        if kind == "round":
            spots = [(x * h + rng.uniform(-0.02, 0.02) * h, y * h, r * h * rng.uniform(0.92, 1.08)) for x, y, r in ((-0.21, -0.55, 0.13), (0.2, -0.57, 0.135), (0, -0.58, 0.16), (-0.13, -0.74, 0.15), (0.13, -0.75, 0.145), (0.01, -0.86, 0.13))]
            top = _foliage(id, spots, color, sun, seed)
    elif kind == "tall":
        wood = [stem([(0, 2), (0, -0.3 * h)], (0.05 * h, 0.035 * h))]
        top = _foliage(id, [(rng.uniform(-0.02, 0.02) * h, -y * h, r * h) for y, r in ((0.24, 0.085), (0.36, 0.115), (0.5, 0.12), (0.64, 0.11), (0.77, 0.085), (0.89, 0.055))], color, sun, seed)
    elif kind == "pine":
        wood = [stem([(0, 2), (0, -0.25 * h)], (0.055 * h, 0.045 * h))]
        n = 5
        for i in range(n):
            y0, w = -(0.13 + 0.155 * i) * h, (0.25 - 0.04 * i) * h * rng.uniform(0.94, 1.06)
            teeth, m = [], 6
            for k in range(m + 1):
                x = w - 2 * w * k / m
                teeth += [(x, y0 + 0.02 * h * (1 - abs(x) / w) + rng.uniform(-0.008, 0.008) * h, "corner"), *([(x - w / m, y0 - 0.028 * h)] if k < m else [])]
            c = colour.mix(color, colour.light(color, 0.3), i / n)
            top.append(solid(f"{id}_p{i}", curve([(0, y0 - 0.29 * h, "corner"), (w * 0.5, y0 - 0.11 * h), *teeth, (-w * 0.5, y0 - 0.11 * h)]), c, sun=sun, shade=0.24, lit=0.0))
            if i:                                                              # each tier darkens the one below
                top.insert(-1, Path(f"{id}_s{i}", d=place(curve([(-w * 0.8, y0 + 0.012 * h), (0, y0 + 0.042 * h), (w * 0.8, y0 + 0.012 * h), (0, y0 - 0.05 * h)]), 0, 0), fill=colour.shadow(color, 0.45)))
    else:
        bend = (0.07 + rng.uniform(0, 0.05)) * h * rng.choice((-1, 1))
        line = [(0, 2), (bend * 0.2, -0.4 * h), (bend, -0.78 * h)]
        wood = [solid(f"{id}_tr", tube(line, (0.062 * h, 0.036 * h, 0.03 * h), "flat"), trunk, sun=sun, shade=0.3)]
        for i, (a, r) in enumerate(((-200, 0.3), (18, 0.3), (-165, 0.33), (-14, 0.34), (-135, 0.29), (-48, 0.3), (-92, 0.24))):
            ang = math.radians(a + rng.uniform(-7, 7))
            ex, ey, up = math.cos(ang) * r * h, math.sin(ang) * r * h * 0.7, -0.11 * h
            rib = [(0, 0), (ex * 0.5, ey * 0.55 + up), (ex, ey + 0.09 * h)]
            fr = tube(rib, (0.02 * h, 0.075 * h, 0.05 * h, 0.004 * h), "point")
            c = colour.shadow(color, 0.5) if i < 2 else color if i < 5 else colour.light(color, 0.3)
            top.append(Group(f"{id}_f{i}", x=bend, y=-0.78 * h, children=[Path(f"{id}_fr{i}", d=fr, fill=c), Path(f"{id}_ri{i}", d=tube(rib, (0.007 * h, 0.006 * h, 0.001 * h)), fill=colour.shadow(c, 0.4))]))
    crown = Group(f"{id}_crown", rotation=loop((0, -sway * 0.5), (1.9 + seed % 5 * 0.13, sway * 0.5, "sine_in_out"), (3.8 + seed % 5 * 0.26, -sway * 0.5, "sine_in_out")) if sway else 0, children=top)
    return Group(id, children=[*wood, crown], **kw)


def bush(id: str, w: float = 300, color: str = "#5f8f4e", *, seed: int = 1, sun: float = -125, flowers: str | None = None, **kw: Any) -> Group:
    rng = random.Random(seed)
    spots = [(x * w, -r * w * 0.72, r * w * rng.uniform(0.92, 1.08)) for x, r in ((-0.33, 0.15), (0.34, 0.16), (-0.15, 0.22), (0.16, 0.21), (0.01, 0.25))]
    els = _foliage(id, spots, color, sun, seed)
    if flowers:
        pts = [(x + rng.uniform(-0.7, 0.7) * r, y + rng.uniform(-0.7, 0.4) * r) for x, y, r in spots for _ in range(3)]
        els.append(Path(f"{id}_fl", d="".join(place(blob(w * 0.022, seed=i, n=5, wobble=0.25), x, y) for i, (x, y) in enumerate(pts)), fill=flowers))
    return Group(id, children=els, clip=Path(f"{id}_c", d=f"M{-w} {-w}H{w}V2H{-w}Z"), **kw)


def rock(id: str, w: float = 220, color: str = "#8b8f96", *, seed: int = 1, moss: str | None = None, **kw: Any) -> Group:
    """Three planes: the top takes the light, the front is the colour, the side is dark. The light comes from the left; scale_x=-1 for the other side."""
    r = random.Random(seed)
    j = lambda v: v * w * r.uniform(0.92, 1.08)
    a, b, c, d, e = (-j(0.5), 0.0), (-j(0.4), -j(0.26)), (-j(0.12), -j(0.45)), (j(0.24), -j(0.4)), (j(0.42), -j(0.18))
    f, m, n = (j(0.52), 0.0), (j(0.08), -j(0.24)), (j(0.14), 0.0)
    poly = lambda *p: "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in p) + "Z"
    crack = tube([m, (m[0] - 0.05 * w, m[1] + 0.09 * w), (m[0] - 0.03 * w, m[1] + 0.16 * w)], (3, 4, 1))
    top = moss or colour.light(color, 0.45)
    return Group(id, children=[Path(f"{id}_f", d=poly(a, b, m, n), fill=color), Path(f"{id}_s", d=poly(m, d, e, f, n), fill=colour.shadow(color, 0.55)), Path(f"{id}_t", d=poly(b, c, d, m), fill=top), Path(f"{id}_k", d=crack, fill=colour.shadow(color, 0.7))], **kw)


def grass(id: str, w: float = 300, h: float = 60, color: str = "#6c9a4e", *, seed: int = 1, n: int | None = None, **kw: Any) -> Group:
    """A strip of blades in two tones. Put it where an object meets the ground, not all over."""
    r, n = random.Random(seed), n or max(6, round(w / h * 3.2))
    blades = lambda k: "".join(place(leaf(h * r.uniform(0.55, 1.05), h * 0.16, bend=h * r.uniform(-0.4, 0.4)), -w / 2 + w * (i + r.random()) / n, 2) for i in range(n - k))
    return Group(id, children=[Path(f"{id}_b", d=blades(0), fill=colour.shadow(color, 0.45)), Path(f"{id}_f", d=blades(n // 3), fill=color)], **kw)


def cloud(id: str, w: float = 420, color: str = "#ffffff", *, seed: int = 1, shade: str | None = None, **kw: Any) -> Group:
    """Flat below, heaped above, with its belly in shadow."""
    r = random.Random(seed)
    spots = [(x * w, -k * w * 0.8, k * w * r.uniform(0.92, 1.1)) for x, k in ((-0.34, 0.09), (-0.17, 0.15), (0.04, 0.19), (0.22, 0.14), (0.36, 0.08))]
    base = f"M{-0.36 * w:.1f} {-0.15 * w:.1f}H{0.37 * w:.1f}V0H{-0.36 * w:.1f}Z"
    d = "".join(place(blob(k, k, seed=seed + i, n=9, wobble=0.03), x, y) for i, (x, y, k) in enumerate(spots)) + base
    lit = "".join(place(blob(k * 0.93, k * 0.9, seed=seed + i, n=9, wobble=0.03), x - k * 0.06, y - k * 0.2) for i, (x, y, k) in enumerate(spots))
    flat = Path(f"{id}_c", d=f"M{-w} {-w}H{w}V0H{-w}Z")
    return Group(id, children=[Group(f"{id}_in", clip=flat, children=[Path(f"{id}_d", d=d, fill=shade or colour.shadow(color, 0.22)), Path(f"{id}_l", d=lit, fill=color)])], **kw)


def ridge(id: str, color: str | Gradient, *, width: float = 1080, height: float = 260, kind: str = "hills", seed: int = 1, depth: float = 900, **kw: Any) -> Path:
    """A line of land across the picture, solid below: kind "hills", "mountains" or "trees" (a distant wood). Its base line is y = 0."""
    r, x0, x1 = random.Random(seed), -80.0, width + 80.0
    if kind == "hills":
        n = 5
        top = [(x0 + (x1 - x0) * i / n, -height * (r.uniform(0.55, 1) if i % 2 else r.uniform(0.05, 0.4))) for i in range(n + 1)]
    elif kind == "mountains":
        top, n = [], 5
        for i in range(n):
            a, s = x0 + (x1 - x0) * i / n, (x1 - x0) / n
            peak = height * r.uniform(0.6, 1)
            top += [(a, -height * r.uniform(0.05, 0.25), "corner"), (a + s * r.uniform(0.2, 0.3), -peak * r.uniform(0.5, 0.62), "corner"), (a + s * r.uniform(0.46, 0.56), -peak, "corner"), (a + s * r.uniform(0.7, 0.8), -peak * r.uniform(0.45, 0.6), "corner")]
        top.append((x1, -height * 0.2, "corner"))
    elif kind == "trees":
        top, x = [], x0
        while x < x1:
            s = height * r.uniform(0.2, 0.42)
            top += [(x, -height * r.uniform(0.28, 0.45), "corner"), (x + s / 2, -height * r.uniform(0.6, 1), "corner" if r.random() < 0.6 else "")]
            x += s
        top.append((x1, -height * 0.3, "corner"))
    else:
        raise ValueError(f"no ridge {kind!r}: use hills, mountains or trees")
    return Path(id, d=curve([*top, (x1, depth, "corner"), (x0, depth, "corner")]), fill=color, **kw)


def water(id: str, w: float, h: float, color: str = "#3f7f9a", *, seed: int = 1, light: str | None = None, **kw: Any) -> Group:
    """A surface from y = 0 (the far shore) to h: glints short and thin far away, long and thick near, sliding slowly."""
    r, rows = random.Random(seed), 9
    g = Group(id, clip=Path(f"{id}_c", d=f"M0 0H{w}V{h}H0Z"), children=[Path(f"{id}_b", d=f"M0 0H{w}V{h}H0Z", fill=Gradient((colour.light(color, 0.45), color, colour.shadow(color, 0.5))))], **kw)
    for i in range(rows):
        k = ((i + 0.6) / rows) ** 1.7
        n, y, s = max(2, round(6 - 3 * k)), h * k, 0.25 + k
        d = "".join(place(tube([(-90 * s, 0), (0, -5 * s), (90 * s, 0)], (0, 9 * s, 0)), r.uniform(0, w), y + r.uniform(-4, 4) * s, sx=r.uniform(0.6, 1.3), sy=1) for _ in range(n))
        g.add(Path(f"{id}_g{i}", d=d, fill=light or colour.light(color, 0.8), opacity=0.55, x=loop((0, -12 * s), (2.1 + i * 0.17, 12 * s, "sine_in_out"), (4.2 + i * 0.34, -12 * s, "sine_in_out"))))
    return g
