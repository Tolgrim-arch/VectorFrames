"""Snow in the air, frost on the glass, snow on a word, and fog. Used by `weather("snow")`, `weather("blizzard")` and `weather("fog")`, and alone:

    snow("flakes", strength=0.6, wind=0.1)                                     # three depths of flakes that never repeat to the eye
    snow_cap("cap", 620, x=540, y=225, at=0.4, dur=2.5)                        # snow that heaps up on the top edge of a title of that width
    frost("ice", at=0.5)                                                       # crystals that grow from the corners of the picture
    mist("bank", y=1200, h=900, color="#cfd9e4", strength=0.7)                 # one bank of fog
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from typing import Any

from vectorframes.animation import Anim, keys
from vectorframes.colour import mix
from vectorframes.drawing import blob
from vectorframes.elements import Ellipse, Gradient, Group, Outline, Path, Rect
from vectorframes.pathmath import place as put
from vectorframes.weather import H, W, _Fall, _Of, _shown

TAU = math.tau
FLAKE, ICE = "#fbfdff", "#eaf4ff"
FLAKES = (("far", 270, (2.2, 4.6), 95, 0.75), ("mid", 125, (5.0, 9.5), 175, 0.92), ("near", 16, (15, 27), 320, 0.8))      # name, flakes of a full screen at strength 1, radius, px per second, opacity


class _Drift(Anim):
    """Across the picture: the wind, and the slow swing of what weighs nothing."""

    def __init__(self, fall: _Fall, swing: float, speed: float, phase: float) -> None:
        super().__init__([])
        self.fall, self.swing, self.speed, self.phase = fall, swing, speed, phase

    def value(self, t: float) -> float:
        return self.fall.value(t) + self.swing * (math.sin(self.speed * t + self.phase) + 0.4 * math.sin(2.3 * self.speed * t + 2 * self.phase))


def snow(id: str, *, strength: float = 0.6, wind: float = 0.08, w: float = W, h: float = H, color: str = FLAKE, depths: Sequence[str] = ("far", "mid", "near"), at: float | None = None, until: float | None = None, seed: int = 1, **kw: Any) -> Group:
    """Snow over (0, 0, w, h), for ever. strength: 0.25 some flakes, 0.6 it snows, 1 heavy, 1.5 a blizzard. wind: px to the right for each px that they fall; over 1 they become streaks. at, until: it begins, it stops."""
    if not 0 < strength <= 2:
        raise ValueError("strength goes from 0.1, a few flakes, to 2")
    r, g = random.Random(seed), Group(id, clip=Path(f"{id}_c", d=f"M0 0H{w}V{h}H0Z"), **kw)
    gale = max(0.0, abs(wind) - 0.5)
    pad = 90.0
    for d, (name, many, size, speed, op) in enumerate(FLAKES):
        if name not in depths:
            continue
        layer = Group(f"{id}_{name}", opacity=_shown(at, until, 0.5 * (2 - d), 1.6))
        for part in range(3):                                                  # each sheet swings by itself: seen together, every flake goes its own way
            tall, trip = h + 2 * pad, (h + 2 * pad) / (speed * (1 + 0.55 * gale) * (0.82 + 0.2 * part))
            side = wind * tall
            x0, x1 = -pad - 40 - abs(side), w + pad + 40 + abs(side)
            n = max(2, round(many * strength ** 1.1 / 3 * (x1 - x0) / w))
            flakes = []
            for i in range(n):
                x, y, R = x0 + (x1 - x0) * (i + r.random()) / n, tall * r.random(), r.uniform(*size)
                long = 1 + min(3.2, 2.4 * gale) * (0.6 + 0.5 * r.random())
                shape = f"M{-R:.1f} 0a{R:.1f} {R:.1f} 0 1 1 {2 * R:.1f} 0a{R:.1f} {R:.1f} 0 1 1 {-2 * R:.1f} 0Z" if R < 5 else blob(R, R * r.uniform(0.86, 1.0), seed=i + 50 * d, n=7, wobble=0.1)
                flakes.append(put(shape, x, y, math.degrees(math.atan2(1, wind)), sx=long, sy=1 / long ** 0.35) if gale else put(shape, x, y))
            one = "".join(flakes)
            fall, ph = _Fall(tall, trip, part * 0.41 + 0.13 * d), part * 2.1 + d
            layer.add(Path(f"{id}_{name}{part}", d=one + put(one, -side, -tall), fill=color if d else mix(color, "#b9c6e0", 0.18), opacity=op, blur=2.4 if d == 2 and not gale else 0,
                           x=_Drift(_Fall(side, trip, part * 0.41 + 0.13 * d), (16, 30, 46)[d] * (1 if part % 2 else -1), 0.75 + 0.18 * part, ph), y=_Of(lambda t, f=fall: f.value(t) - pad)))
        g.add(layer)
    return g


def snow_cap(id: str, w: float, h: float = 46, *, at: float = 0.0, dur: float = 2.4, color: str = FLAKE, shade: str = "#b9c9ea", seed: int = 1, **kw: Any) -> Group:
    """Snow that heaps up on an edge of w px, centred on (x, y): the top of a title, a sign, a table. It grows from `at` in `dur` seconds; some lobes hang over the edge."""
    r = random.Random(seed)
    n = max(3, round(w / 78))
    wide = [r.uniform(0.7, 1.3) for _ in range(n)]
    total, tops, lows = sum(wide), [r.uniform(0.65, 1.0) for _ in range(n)], [r.uniform(0.25, 1.0) for _ in range(n)]

    def draw(k: float, up: float, down: float) -> Any:
        def d(t: float) -> str:
            u = max(0.0, min(1.0, (t - at) / dur)) if dur > 0 else 1.0
            grown = lambda i: max(0.02, min(1.0, u * 1.5 - 0.5 * abs(2 * (i + 0.5) / n - 1)))          # the middle first
            x, over, under = -w / 2, f"M{-w / 2:.1f} 0", []
            for i, q in enumerate(wide):
                L = w * q / total
                over += f"C{x + L * 0.1:.1f} {-h * up * tops[i] * grown(i) * 1.25:.1f} {x + L * 0.9:.1f} {-h * up * tops[i] * grown(i) * 1.25:.1f} {x + L:.1f} {-h * 0.5 * up * grown(i) * (i < n - 1):.1f}"
                under.append((x, L, h * down * lows[i] * grown(i)))
                x += L
            return over + "".join(f"C{a + L * 0.95:.1f} {q * 1.2:.1f} {a + L * 0.05:.1f} {q * 1.2:.1f} {a:.1f} 0" for a, L, q in reversed(under)) + "Z"

        return Outline(d, (at, at + dur))

    shown = keys((0, 0), (max(0.001, at), 0), (max(0.001, at) + 0.25, 1)) if at > 0 else 1.0
    return Group(id, opacity=shown, children=[Path(f"{id}_s", d=draw(1, 1.0, 1.0), fill=shade), Path(f"{id}_w", y=-h * 0.07, d=draw(1, 1.0, 0.45), fill=color)], **kw)


def frost(id: str, *, w: float = W, h: float = H, at: float = 0.0, dur: float = 2.2, reach: float = 430, color: str = ICE, n: int = 8, seed: int = 1, **kw: Any) -> Group:
    """Ice that grows on the glass from the corners of the picture: ferns of crystal. The middle stays clear."""
    r, g = random.Random(seed), Group(id, **kw)
    start = max(0.0, at)
    for c, (cx, cy) in enumerate(((0, 0), (w, 0), (w, h), (0, h))):
        way = math.degrees(math.atan2(h / 2 - cy, w / 2 - cx))
        g.add(Ellipse(f"{id}_g{c}", x=cx, y=cy, rx=reach * 1.15, ry=reach * 1.35, fill=Gradient(((0, color, 0.46), (0.45, color, 0.17), (1, color, 0)), radial=True), opacity=keys((0, 0), (start + 0.001, 0), (start + dur, 1, "smooth")) if start or dur else 1.0))
        for i in range(n):
            a = math.radians(way + (i + 0.5) / n * 104 - 52 + r.uniform(-5, 5))
            L = reach * r.uniform(0.55, 1.1) * (1 - 0.25 * abs(2 * (i + 0.5) / n - 1))
            x0, y0 = cx + math.cos(a + 1.57) * r.uniform(-60, 60), cy + math.sin(a + 1.57) * r.uniform(-60, 60)
            stem, twigs, bend = [], [], r.uniform(-0.35, 0.35)
            x, y, q = x0, y0, a
            m = 12
            for k in range(m + 1):
                stem.append((x, y))
                if k and k < m:
                    for s in (-1, 1):
                        l2 = L * 0.24 * (1 - k / (m + 1)) * r.uniform(0.7, 1.2)
                        b = q + s * 1.05
                        tx, ty = x + math.cos(b) * l2, y + math.sin(b) * l2
                        twigs.append(f"M{x:.0f} {y:.0f}L{tx:.0f} {ty:.0f}")
                        for v in (0.45, 0.72):
                            px, py, l3 = x + (tx - x) * v, y + (ty - y) * v, l2 * 0.32 * (1.2 - v)
                            twigs += [f"M{px:.0f} {py:.0f}l{math.cos(b + e) * l3:.0f} {math.sin(b + e) * l3:.0f}" for e in (-0.9, 0.9)]
                x, y, q = x + math.cos(q) * L / m, y + math.sin(q) * L / m, q + bend / m
            t0 = start + dur * 0.5 * r.random()
            grow = lambda late, t0=t0: keys((0, 0), (t0 + late + 0.001, 0), (t0 + late + dur * 0.5, 1, "out"))
            g.add(Path(f"{id}_{c}{i}a", d="M" + "L".join(f"{u:.0f} {v:.0f}" for u, v in stem), fill=None, stroke="#ffffff", stroke_width=4.2, opacity=0.85, draw=grow(0)), Path(f"{id}_{c}{i}b", d="".join(twigs), fill=None, stroke="#ffffff", stroke_width=2.4, opacity=grow(dur * 0.2)))
    return g


# ----------------------------------------------------------------------------- fog
def mist(id: str, *, y: float = 1200, h: float = 900, w: float = W, color: str = "#d3dde8", strength: float = 0.7, wind: float = 26, puffs: int = 7, more: float = 330, at: float | None = None, until: float | None = None, seed: int = 1, **kw: Any) -> Group:
    """One bank of fog: thick at `y`, fading h/2 px above and below, with slow tongues that slide in the wind (px per second). Several, one behind another, are fog: `weather("fog")` puts what is built between them."""
    r, g = random.Random(seed), Group(id, opacity=_shown(at, until, 0.0, 1.8), **kw)
    k = min(1.0, strength)
    g.add(Rect(f"{id}_b", x=w / 2, y=y, w=w + 2 * more, h=h, fill=Gradient(((0, color, 0), (0.3, color, 0.34 * k), (0.52, color, 0.74 * k), (0.72, color, 0.5 * k), (1, color, 0)))))
    span = w + 2 * more
    for i in range(puffs):
        R, ph, v = span * r.uniform(0.24, 0.4), r.random(), wind * r.uniform(0.7, 1.5)
        y0, lift = y + h * r.uniform(-0.2, 0.17), r.uniform(6, 16)
        run = span + 2 * R
        x = lambda t, ph=ph, v=v, run=run, R=R: -more - R + ((v * t / run + ph) % 1.0) * run
        g.add(Ellipse(f"{id}_p{i}", x=_Of(x), y=_Of(lambda t, y0=y0, lift=lift, i=i: y0 + lift * math.sin(0.5 * t + i)), rx=R, ry=h * r.uniform(0.08, 0.15), fill=Gradient(((0, mix(color, "#ffffff", 0.35), 0.72 * k), (0.5, mix(color, "#ffffff", 0.22), 0.4 * k), (1, color, 0)), radial=True)))
    return g


__all__ = ["frost", "mist", "snow", "snow_cap"]
