"""Small things with a cause: confetti for a victory, sparks from a blow, dust where something lands, rays behind a hero.

Each effect has a reason, happens once or twice in a video, and starts on the frame of its cause (`at`). Positions are baked, so the same seed gives the same burst.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from typing import Any

from vectorframes.animation import Anim, Key, keys, loop
from vectorframes.drawing import blob, leaf
from vectorframes.elements import Element, Ellipse, Group, Path


class _Throw(Anim):
    """A coordinate thrown with speed v, slowed by the air (drag, 1/s) and pulled by gravity g (px/s2)."""

    def __init__(self, at: float, v: float, drag: float, g: float = 0.0, start: float = 0.0, sway: float = 0.0, phase: float = 0.0) -> None:
        super().__init__([])
        self.at, self.v, self.drag, self.g, self.start, self.sway, self.phase = at, v, drag, g, start, sway, phase

    def value(self, t: float) -> float:
        u = max(0.0, t - self.at)
        k = (1 - math.exp(-self.drag * u)) / self.drag
        return self.start + self.v * k + self.g * (u - k) / self.drag + self.sway * (math.sin(5 * u + self.phase) - math.sin(self.phase)) * min(1.0, u)


def _life(at: float, dur: float, fade: float = 0.35) -> Anim:
    return Anim(([Key(0, 0)] if at > 0 else []) + [Key(at, 1, "hold"), Key(at + dur * (1 - fade), 1, "hold"), Key(at + dur, 0, "in")])


def confetti(id: str, at: float, *, colors: Sequence[str] = ("#e0a030", "#d9573f", "#3f7f86", "#f5efe2"), n: int = 46, spread: float = 75, power: float = 1900, dur: float = 2.6, size: float = 26, angle: float = -90, seed: int = 1, **kw: Any) -> Group:
    """Papers shot from (0, 0) towards `angle` that turn over as they fall."""
    r, g = random.Random(seed), Group(id, **kw)
    for i in range(n):
        a, v = math.radians(angle + r.gauss(0, spread / 2.4)), power * r.uniform(0.45, 1.15)
        s, spin = size * r.uniform(0.7, 1.25), r.uniform(1.4, 3.2)
        flip = loop((0, 1), (0.5 / spin, -1, "sine_in_out"), (1 / spin, 1, "sine_in_out"))
        g.add(Path(f"{id}_{i}", d=f"M{-s / 2:.1f} {-s / 3:.1f}L{s / 2:.1f} {-s / 3:.1f}L{s * 0.4:.1f} {s / 3:.1f}L{-s * 0.6:.1f} {s / 3:.1f}Z", fill=colors[i % len(colors)], x=_Throw(at, v * math.cos(a), 2.4, sway=26, phase=r.uniform(0, 6)),
                   y=_Throw(at, v * math.sin(a), 2.4, g=2100), rotation=keys((0, r.uniform(0, 360)), (max(0.001, at), 0), (at + dur, r.uniform(-500, 500), "linear")), scale_y=flip, opacity=_life(at, dur * r.uniform(0.8, 1), 0.2)))
    return g


def sparks(id: str, at: float, *, color: str = "#ffd76a", core: str = "#fff6d8", n: int = 14, reach: float = 260, spread: float = 360, angle: float = -90, dur: float = 0.42, seed: int = 1, **kw: Any) -> Group:
    """Thin rays that jump out of a blow and die: metal, a hit, a short circuit."""
    r, g = random.Random(seed), Group(id, **kw)
    for i in range(n):
        a = angle + spread * ((i + r.uniform(0.1, 0.9)) / n - 0.5)
        d, long = reach * r.uniform(0.55, 1.1), reach * r.uniform(0.16, 0.34)
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = max(at, 0.001)
        g.add(Path(f"{id}_{i}", d=leaf(long, long * 0.17), fill=core if i % 3 == 0 else color, x=keys((0, 0), (q, ca * d * 0.12), (at + dur, ca * d, "expo_out")), y=keys((0, 0), (q, sa * d * 0.12), (at + dur, sa * d, "expo_out")), rotation=a + 90,
                   scale_y=keys((0, 1), (at + dur * 0.35, 1), (at + dur, 0.1, "in")), opacity=_life(at, dur, 0.3)))
    return g


def dust(id: str, at: float, *, w: float = 300, color: str = "#d8c9b0", n: int = 10, dur: float = 0.75, seed: int = 1, **kw: Any) -> Group:
    """Puffs that roll out to both sides where something heavy lands."""
    r, g = random.Random(seed), Group(id, **kw)
    for i in range(n):
        s, k = -1 if i % 2 else 1, r.uniform(0.4, 1)
        size, q = w * 0.13 * r.uniform(0.6, 1.2), max(at, 0.001)
        near = s * w * r.uniform(0.08, 0.42)
        g.add(Path(f"{id}_{i}", d=blob(size, size * 0.85, seed=seed + i), fill=color, x=keys((0, near), (q, near), (at + dur, s * w * (0.45 + 0.55 * k), "expo_out")), y=keys((0, -size * 0.4), (q, -size * 0.4), (at + dur, -size * r.uniform(0.6, 2.2), "out")),
                   opacity=_life(at, dur, 0.75)).scale(keys((0, 0.3), (q, 0.3), (at + dur * 0.35, 1, "out"), (at + dur, 0.55, "in"))))
    return g


def ring(id: str, at: float, *, r: float = 320, color: str = "#ffffff", width: float = 0.16, dur: float = 0.5, **kw: Any) -> Group:
    """A wave that opens from (0, 0) and gets thinner: a pulse, a signal, an impact."""
    steps, q = 6, max(at, 0.001)
    # a stroke cannot change width over time, so crescents of decreasing thickness take turns
    g = Group(id, children=[], **kw).scale(keys((0, 0.12), (q, 0.12), (at + dur, 1, "expo_out")))
    for i in range(steps):
        a, b, k = at + dur * i / steps, at + dur * (i + 1) / steps, r * width * (1 - i / steps) + 2
        g.add(Ellipse(f"{id}_{i}", rx=r, fill=None, stroke=color, stroke_width=k, opacity=Anim(([Key(0, 0)] if a > 0 else []) + [Key(a, 1, "hold"), Key(b, 0, "hold")])))
    return g


def rays(id: str, *, r: float = 1300, color: str = "#ffffff", n: int = 14, share: float = 0.5, turn: float = 6, inner: float = 0, opacity: Any = 0.18, **kw: Any) -> Path:
    """Sun rays behind something important, turning slowly (`turn` degrees per second; 0 = still)."""
    d = ""
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + share) / n
        d += f"M{inner * math.cos(a):.1f} {inner * math.sin(a):.1f}L{r * math.cos(a):.1f} {r * math.sin(a):.1f}L{r * math.cos(b):.1f} {r * math.sin(b):.1f}L{inner * math.cos(b):.1f} {inner * math.sin(b):.1f}Z"
    return Path(id, d=d, fill=color, opacity=opacity, rotation=keys((0, 0), (60, turn * 60, "linear")) if turn else 0, **kw)


def drift(id: str, w: float, h: float, *, make: Any = None, n: int = 26, color: str = "#ffffff", size: float = 7, fall: float = 40, sway: float = 26, opacity: float = 0.6, seed: int = 1, **kw: Any) -> Group:
    """Things that float in the air the whole scene inside (0, 0, w, h): snow (fall 90), embers (fall -70), dust in the light (fall 8), leaves with make(id, i)."""
    r, g = random.Random(seed), Group(id, clip=Path(f"{id}_c", d=f"M0 0H{w}V{h}H0Z"), **kw)
    for i in range(n):
        k, x, y = r.uniform(0.45, 1.3), r.uniform(0, w), r.uniform(0, h)
        one: Element = make(f"{id}_e{i}", i) if make else Ellipse(f"{id}_e{i}", rx=size * k, fill=color)
        t, span = r.uniform(2.2, 4), h + 80
        trip = span / abs(fall * k) if fall else 0
        f = (y + 40) / span if fall > 0 else 1 - (y + 40) / span
        a, b = (-40, h + 40) if fall > 0 else (h + 40, -40)
        yy = loop((0, a + (b - a) * f), (trip * (1 - f), b, "linear"), (trip * (1 - f) + 0.001, a), (trip, a + (b - a) * f, "linear")) if fall else y
        g.add(Group(f"{id}_{i}", x=loop((0, x - sway * k), (t, x + sway * k, "sine_in_out"), (2 * t, x - sway * k, "sine_in_out")), y=yy, opacity=opacity * min(1.0, k), children=[one]))
    return g
