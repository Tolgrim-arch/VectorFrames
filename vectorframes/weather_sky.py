"""Lights in the sky: the aurora and the rainbow. Behind the place, over its sky. Used by `weather("aurora")` and `weather("rainbow")`, and alone:

    aurora("lights", y=760, h=620)                                             # three curtains that wave, over a dark sky
    rainbow("bow", x=540, y=1200, r=520, at=0.6)                               # it is drawn from one foot to the other
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from typing import Any

from vectorframes.animation import _noise1, keys
from vectorframes.colour import mix
from vectorframes.elements import Ellipse, Gradient, Group, Outline, Path, Rect
from vectorframes.weather import H, W, _Of, _shown

TAU = math.tau
BANDS = ("#e4695c", "#f0934f", "#f6cd5e", "#93c66e", "#5fb6bb", "#5e8acb", "#8f72b8")
LIGHTS = (("#c9ffd9", "#58e6a4", "#2fb7b4", "#7a5fd0"), ("#b6fff0", "#46d6c0", "#4a86dd", "#a45fd0"), ("#d9ffc4", "#7ff09a", "#33bfa8", "#5a6fd6"))                # each curtain, from its lower edge up


def aurora(id: str, *, y: float = 760, h: float = 640, w: float = W, strength: float = 1.0, curtains: int = 3, colors: Sequence[Sequence[str]] = LIGHTS, speed: float = 1.0, more: float = 320, at: float | None = None, until: float | None = None, seed: int = 1, **kw: Any) -> Group:
    """Curtains of light that fold and wave. y: about where their lower edge hangs; h: how high their rays go. strength: 0.4 a veil, 1 a great night. colors: for each curtain, from its edge to its top."""
    r, g = random.Random(seed), Group(id, opacity=_shown(at, until, 0.0, 2.2), **kw)
    k = min(1.3, strength)
    for i, (x, c) in enumerate(((0.28, colors[0][1]), (0.74, colors[min(1, len(colors) - 1)][2]))):
        g.add(Ellipse(f"{id}_g{i}", x=w * x, y=y - h * 0.32, rx=w * 0.75, ry=h * 0.8, fill=Gradient(((0, c, 0.3 * k), (0.5, c, 0.13 * k), (1, c, 0)), radial=True), opacity=_Of(lambda t, i=i: 0.75 + 0.25 * math.sin(0.7 * t * speed + 2 * i))))
    x0, x1, n = -more, w + more, 46
    for q in range(curtains):
        tones, ph, size = colors[q % len(colors)], r.uniform(0, TAU), (1.0, 0.76, 0.58)[q % 3]
        base, side = y - h * (0.0, 0.34, 0.62)[q % 3], -1 if q % 2 else 1

        def edge(u: float, t: float, ph: float = ph, base: float = base, side: int = side, size: float = size) -> tuple[float, float]:
            """A point of the lower edge: it goes across and folds back on itself."""
            v = t * 0.34 * speed
            x = x0 + (x1 - x0) * u + 86 * size * math.sin(TAU * 2.1 * u + 1.5 * v + ph) + 34 * size * math.sin(TAU * 4.7 * u - 2.2 * v + 2 * ph)
            return x, base + side * 150 * (u - 0.5) + 92 * size * math.sin(TAU * 1.15 * u - 1.1 * v + ph) + 30 * size * math.sin(TAU * 3.4 * u + 1.9 * v)

        for i in range(n):
            a, b = i / n, (i + 1) / n
            high = lambda t, u, size=size, q=q: h * size * (0.62 + 0.3 * _noise1(u * 9 + 0.45 * t * speed, seed + 7 * q) + 0.24 * _noise1(u * 34 - 0.8 * t * speed, seed + 7 * q + 3))

            def ray(t: float, a: float = a, b: float = b, edge: Any = edge, high: Any = high) -> str:
                (ax, ay), (bx, by) = edge(a, t), edge(b, t)
                ha, hb = max(30.0, high(t, a)), max(30.0, high(t, b))
                return f"M{ax:.0f} {ay:.0f}L{bx:.0f} {by:.0f}L{bx + 0.05 * hb:.0f} {by - hb:.0f}L{ax + 0.05 * ha:.0f} {ay - ha:.0f}Z"

            fill = Gradient(((0, tones[3], 0), (0.36, tones[3], 0.2), (0.62, tones[2], 0.44), (0.85, tones[1], 0.74), (0.955, tones[0], 0.9), (1, tones[1], 0.1)))
            g.add(Path(f"{id}_{q}r{i}", d=Outline(ray), fill=fill, opacity=_Of(lambda t, u=a, q=q: round(k * (0.95, 0.72, 0.5)[q % 3] * max(0.12, min(1.0, 0.62 + 0.62 * _noise1(u * 13 - 0.6 * t * speed, seed + 11 * q + 5))), 3))))
    return g


def rainbow(id: str, *, x: float = W / 2, y: float = 1200, r: float = 520, wide: float = 118, at: float | None = 0.0, dur: float = 1.8, strength: float = 0.8, second: bool = True, colors: Sequence[str] = BANDS, foot: float = 260, **kw: Any) -> Group:
    """Half a circle of flat bands around (x, y), which is the middle of its base; r: to its outer edge. It is drawn from the left foot to the right one from `at` in `dur` seconds (None: it was there). foot: px in which its feet melt into the air.
    second: the pale one outside, with its colours the other way round, that follows a real one."""
    n = len(colors)
    band = wide / n

    def bow(tag: str, R: float, tones: Sequence[str], op: float, late: float, thick: float) -> Group:
        drawn = 1.0 if at is None else keys((0, 0), (max(0.001, at + late), 0), (max(0.001, at + late) + dur, 1, "smooth"))
        arcs = [Path(f"{id}_{tag}{i}", d=f"M{-(q := R - thick * (i + 0.5)):.1f} 0A{q:.1f} {q:.1f} 0 0 1 {q:.1f} 0", fill=None, stroke=c, stroke_width=thick + 1.2, draw=drawn) for i, c in enumerate(tones)]
        melt = Rect(f"{id}_{tag}m", x=0, y=-R / 2, w=2 * R + 80, h=R + 60, fill=Gradient(((0, "#ffffff", 1), (max(0.05, 1 - foot / (R + 60)), "#ffffff", 1), (1, "#ffffff", 0))))
        return Group(f"{id}_{tag}", children=arcs, opacity=op, mask=melt)

    g = Group(id, x=x, y=y, **kw)
    g.add(Group(f"{id}_i", clip=Path(f"{id}_ic", d=f"M{-r} {-r}H{r}V0H{-r}Z"), children=[Ellipse(f"{id}_in", rx=r - wide, ry=r - wide, fill=Gradient(((0, "#ffffff", 0), (0.7, "#ffffff", 0.05), (1, "#ffffff", 0.2)), radial=True), opacity=strength if at is None else keys((0, 0), (at + dur * 0.5 + 0.001, 0), (at + dur * 1.3 + 0.002, strength)))]))
    g.add(bow("a", r, colors, strength, 0.0, band))
    if second:
        g.add(bow("b", r * 1.3, [mix(c, "#ffffff", 0.2) for c in reversed(colors)], 0.3 * strength, 0.5, band * 0.8))
    return g


def glitter(id: str, *, n: int = 16, w: float = W, y: tuple[float, float] = (250, H * 0.95), color: str = "#fffbe6", size: tuple[float, float] = (9, 22), at: float = 0.0, seed: int = 1, **kw: Any) -> Group:
    """Points of light that open and close: the last drops in the sun, snow that shines."""
    r, g = random.Random(seed), Group(id, **kw)
    for i in range(n):
        s, trip, ph = r.uniform(*size), r.uniform(1.4, 2.8), r.random()
        q = s * 0.16
        k = _Of(lambda t, trip=trip, ph=ph: 0.0 if t < at else max(0.0, math.sin(TAU * (t / trip + ph))) ** 3)
        g.add(Path(f"{id}_{i}", x=w * (i * 0.618034 % 1.0), y=r.uniform(*y), d=f"M0 {-s:.1f}L{q:.1f} {-q:.1f}L{s:.1f} 0L{q:.1f} {q:.1f}L0 {s:.1f}L{-q:.1f} {q:.1f}L{-s:.1f} 0L{-q:.1f} {-q:.1f}Z", fill=color, opacity=k).scale(k))
    return g


__all__ = ["aurora", "glitter", "rainbow"]
