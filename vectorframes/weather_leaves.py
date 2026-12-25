"""Petals and leaves in the wind: they fall turning over, with a light side and a dark one, gusts carry them, and they can take a word with them. Used by `weather("petals")` and `weather("autumn")`, and alone:

    flurry("petals", kind="cherry", strength=0.6, gusts=(1.5,))                # cherry, maple, ginkgo, oval, or "autumn" for all three leaves
    whirl("eddy", at=1.0, dur=2.2, kind="autumn", x=540, y=1500)               # a column of leaves that turns, goes up and opens
    blown(word, at=1.5)                                                        # the wind tears an element off its place and takes it away: do not add it to the scene again
"""

from __future__ import annotations

import copy
import math
import random
from collections.abc import Sequence
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim
from vectorframes.elements import Element, Group, Outline, Path
from vectorframes.weather import H, W, _Of, _shown

TAU = math.tau
Shape = list[tuple[str, list[tuple[float, float]]]]                            # commands with their points, in a leaf 2 long: turned in space without becoming anything else


def _smooth(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def _maple() -> Shape:
    half = [(1.0, 0.0), (0.62, 0.1), (0.66, 0.3), (0.36, 0.24), (0.42, 0.86), (0.2, 0.72), (0.06, 0.95), (-0.06, 0.5), (-0.4, 0.66), (-0.34, 0.42), (-0.62, 0.4), (-0.46, 0.08)]
    return [("M", [half[0]]), *(("L", [p]) for p in half[1:]), ("L", [(-1.0, 0.03)]), ("L", [(-1.0, -0.03)]), *(("L", [(x, -y)]) for x, y in reversed(half[1:]))]


SHAPES: dict[str, Shape] = {
    "cherry": [("M", [(-1.0, 0.0)]), ("C", [(-0.7, 0.62), (0.35, 0.95), (1.0, 0.34)]), ("L", [(0.72, 0.0)]), ("L", [(1.0, -0.34)]), ("C", [(0.35, -0.95), (-0.7, -0.62), (-1.0, 0.0)])],
    "maple": _maple(),
    "ginkgo": [("M", [(-1.0, 0.04)]), ("C", [(-0.4, 0.1), (-0.1, 0.55), (0.18, 0.98)]), ("C", [(0.55, 0.82), (0.72, 0.5), (0.74, 0.16)]), ("L", [(0.42, 0.0)]), ("L", [(0.74, -0.16)]), ("C", [(0.72, -0.5), (0.55, -0.82), (0.18, -0.98)]), ("C", [(-0.1, -0.55), (-0.4, -0.1), (-1.0, -0.04)])],
    "oval": [("M", [(-1.1, 0.0)]), ("L", [(-0.72, 0.03)]), ("C", [(-0.4, 0.62), (0.45, 0.62), (1.0, 0.0)]), ("C", [(0.45, -0.62), (-0.4, -0.62), (-0.72, -0.03)])],
}
VEINS = {"cherry": "", "maple": ((-0.9, 0.0, 0.8, 0.0), (-0.42, 0.0, 0.3, 0.62), (-0.42, 0.0, 0.3, -0.62)), "ginkgo": ((-0.9, 0.0, 0.3, 0.0),), "oval": ((-0.9, 0.0, 0.8, 0.0),)}
TONES = {"cherry": ("#f5b3c5", "#f9cbd7", "#fde3e8"), "maple": ("#c04a2e", "#dc6a30", "#e88a35"), "ginkgo": ("#eab13f", "#f3c553"), "oval": ("#b5562f", "#d9822f", "#c99a3a")}
KINDS_OF = {"cherry": ("cherry",), "autumn": ("maple", "ginkgo", "oval"), "maple": ("maple",), "ginkgo": ("ginkgo",), "oval": ("oval",)}
SIZE = {"cherry": 1.0, "maple": 1.9, "ginkgo": 1.7, "oval": 1.6}


def _put(shape: Shape, x: float, y: float, s: float, a: float, flip: float, lean: float) -> str:
    """The shape at (x, y): turned `a` on the page and `flip` around its own length, `lean` out of the page. The curves stay curves."""
    ca, sa, cf, k = math.cos(a) * s, math.sin(a) * s, math.cos(flip), 0.35 + 0.65 * abs(math.cos(lean))
    out = []
    for c, pts in shape:
        out.append(c + " ".join(f"{x + u * k * ca - v * cf * sa:.1f} {y + u * k * sa + v * cf * ca:.1f}" for u, v in pts))
    return "".join(out) + "Z"


class _Leaf:
    """One leaf: its shape, size, tone, and how it turns."""

    __slots__ = ("a", "f", "kind", "lean", "ph", "s", "spin", "swing", "tone", "tumble")

    def __init__(self, r: random.Random, kinds: Sequence[str], size: tuple[float, float]) -> None:
        self.kind = r.choice(kinds)
        self.s, self.tone = r.uniform(*size) * SIZE[self.kind], r.randrange(len(TONES[self.kind]))
        self.a, self.f, self.ph, self.lean = r.uniform(0, TAU), r.uniform(0, TAU), r.uniform(0, TAU), r.uniform(0, TAU)
        self.spin, self.tumble, self.swing = r.uniform(0.3, 1.3) * r.choice((-1, 1)), r.uniform(1.6, 3.6) * r.choice((-1, 1)), r.uniform(0.9, 1.7)

    def draw(self, x: float, y: float, t: float, k: float = 1.0) -> tuple[str, bool]:
        flip = self.f + self.tumble * t
        return _put(SHAPES[self.kind], x, y, self.s * k, self.a + self.spin * t + 0.5 * math.sin(self.swing * t + self.ph), flip, self.lean + 0.8 * t), math.cos(flip) >= 0

    def vein(self, x: float, y: float, t: float, k: float = 1.0) -> str:
        line: Shape = [(c, [p]) for u, v, u2, v2 in VEINS[self.kind] for c, p in (("M", (u, v)), ("L", (u2, v2)))]
        return _put(line, x, y, self.s * k, self.a + self.spin * t + 0.5 * math.sin(self.swing * t + self.ph), self.f + self.tumble * t, self.lean + 0.8 * t)[:-1] if line else ""


def _paint(id: str, leaves: Sequence[_Leaf], where: Any, opacity: float = 1.0, veins: bool = True, tint: Any = None) -> list[Element]:
    """The leaves in a few paths: one for each tone and side. where(i, t): x, y and size of each, or None when it is not there."""
    out: list[Element] = []
    seen: dict[float, list[tuple[str, int, bool, str]]] = {}

    def at(t: float) -> list[tuple[str, int, bool, str]]:
        if t not in seen:
            seen.clear()
            rows = []
            for i, q in enumerate(leaves):
                if (p := where(i, t)) is not None:
                    d, front = q.draw(p[0], p[1], t, p[2])
                    rows.append((q.kind, q.tone, front, d, q.vein(p[0], p[1], t, p[2]) if veins else ""))
            seen[t] = rows
        return seen[t]

    tint = tint or (lambda c: c)
    for kind in dict.fromkeys(q.kind for q in leaves):
        for n, c in enumerate(TONES[kind]):
            for front in (False, True):
                shade = tint(c if front else colour.shadow(c, 0.2) if kind != "cherry" else colour.mix(c, "#d9849f", 0.38))
                out.append(Path(f"{id}_{kind}{n}{int(front)}", d=Outline(lambda t, kind=kind, n=n, front=front: "".join(row[3] for row in at(t) if row[:3] == (kind, n, front)) or "M0 0"), fill=shade, opacity=opacity))
    if veins and any(VEINS[q.kind] for q in leaves):
        out.append(Path(f"{id}_v", d=Outline(lambda t: "".join(row[4] for row in at(t)) or "M0 0"), fill=None, stroke=tint("#7e3a26"), stroke_width=2.2, opacity=0.45 * opacity))
    return out


LAYERS = (("far", 46, (8, 12), 120, 0.85), ("mid", 26, (14, 20), 200, 1.0), ("near", 6, (30, 42), 330, 0.95))                  # name, leaves of a full screen at strength 1, half length, px per second, opacity


def flurry(id: str, *, kind: str = "cherry", strength: float = 0.6, wind: float = 0.35, w: float = W, h: float = H, gusts: Sequence[float] = (), depths: Sequence[str] = ("far", "mid", "near"), tint: Any = None, at: float | None = None, until: float | None = None, seed: int = 1, **kw: Any) -> Group:
    """Petals or leaves that fall over (0, 0, w, h), for ever. kind: cherry, maple, ginkgo, oval, or autumn, the three leaves. wind: px to the right for each px that they fall.
    gusts: seconds at which the wind blows hard: everything runs across and goes up a little. tint: a function of a colour, for the light of the hour."""
    if kind not in KINDS_OF:
        raise ValueError(f"kind={kind!r}: use {', '.join(KINDS_OF)}")
    if not 0 < strength <= 2:
        raise ValueError("strength goes from 0.1, a few, to 2")
    r, g, way = random.Random(seed), Group(id, clip=Path(f"{id}_c", d=f"M0 0H{w}V{h}H0Z"), **kw), 1 if wind >= 0 else -1
    blow = lambda t: sum(_smooth((t - q) / 1.5) for q in gusts)
    for d, (name, many, size, speed, op) in enumerate(LAYERS):
        if name not in depths:
            continue
        m = 90 + size[1]
        W2, H2 = w + 2 * m, h + 2 * m
        n = max(2, round(many * strength))
        leaves = [_Leaf(r, KINDS_OF[kind], size) for _ in range(n)]
        rows = [(W2 * (i + r.random()) / n, H2 * r.random(), r.uniform(0.8, 1.25), r.uniform(26, 70) * (1 + 0.5 * d)) for i in range(n)]

        def where(i: int, t: float, rows: Any = rows, leaves: Any = leaves, speed: float = speed, W2: float = W2, H2: float = H2, m: float = m, d: int = d) -> tuple[float, float, float]:
            x, y, v, swing = rows[i]
            q, b = leaves[i], blow(t)
            s = math.sin(q.swing * t + q.ph)
            x += wind * speed * v * t + swing * s + way * b * (700 + 330 * d) * v
            y += speed * v * t + 0.32 * swing * abs(s) - b * (150 + 70 * d) * v     # it glides to each side and drops at the ends
            return x % W2 - m, y % H2 - m, 1.0

        g.add(Group(f"{id}_{name}", opacity=_shown(at, until, 0.3 * (2 - d), 1.4), children=_paint(f"{id}_{name}", leaves, where, op, veins=d > 0, tint=tint)))
    return g


def whirl(id: str, *, at: float = 0.0, dur: float = 2.4, kind: str = "autumn", n: int = 34, r: float = 210, h: float = 760, turns: float = 2.6, size: tuple[float, float] = (13, 20), front: bool | None = None, tint: Any = None, seed: int = 1, **kw: Any) -> Group:
    """An eddy: leaves of the floor at (x, y) that rise turning, open at the top and scatter. front: True or False draws only the half that passes before or behind, to put somebody in the middle."""
    q = random.Random(seed)
    leaves = [_Leaf(q, KINDS_OF[kind], size) for _ in range(n)]
    rows = [(q.uniform(0, TAU), q.uniform(0.35, 1.0), q.uniform(0, 0.34), q.uniform(0.6, 1.1), q.uniform(0.8, 1.2)) for _ in range(n)]

    def where(i: int, t: float) -> tuple[float, float, float] | None:
        a0, far, late, high, quick = rows[i]
        u = ((t - at) / dur - late) / (1 - late)
        if u <= 0 or u >= 1:
            return None
        a = a0 + TAU * turns * quick * u ** 0.8
        if front is not None and (math.sin(a) >= 0) != front:
            return None
        R = r * far * (0.55 + 0.45 * _smooth(u * 3) + 1.5 * max(0.0, u - 0.62) ** 1.2 * 2)
        return R * math.cos(a), -h * high * u ** 1.25 + 0.26 * R * math.sin(a), min(1.0, u * 9, (1 - u) * 7) * (1 + 0.18 * math.sin(a))

    return Group(id, children=_paint(id, leaves, where, tint=tint), **kw)


def blown(el: Element, at: float, *, dur: float = 1.7, wind: float = 1.0, kind: str | None = "autumn", tint: Any = None, w: float = W, seed: int = 1) -> Group:
    """The wind takes an element: it trembles, is lifted by one side, and leaves the picture turning among leaves (`kind`; None: alone). Do not add it to the scene again."""
    if el.x is None or isinstance(el.x, Anim) or isinstance(el.y, Anim):
        raise ValueError(f"{el.id!r} moves by itself: put it in a Group that stands still, Group('box', x=..., y=..., children=[...]), and give the group")
    x0, y0, way = float(el.x), float(el.y), 1 if wind >= 0 else -1
    twin = copy.deepcopy(el)
    twin.x = twin.y = 0.0
    far = (w - x0 if way > 0 else x0) + 760

    def go(t: float) -> tuple[float, float, float, float]:
        u = max(0.0, min(1.0, (t - at) / dur))
        shiver = _smooth((t - at + 0.55) / 0.55) if u <= 0 else 0.0
        if u <= 0:
            return x0 + 4 * shiver * math.sin(58 * t), y0, way * (2.2 * shiver + 1.6 * shiver * math.sin(47 * t)), 1.0
        return x0 + way * far * u ** 2.1, y0 - 330 * math.sin(math.pi * min(1.0, u * 0.9)) ** 1.3 * u - 60 * u, way * (2.2 + 330 * u ** 1.9), 1 - 0.3 * u

    times = [at - 0.55, at, at + dur]
    g = Group(f"{el.id}_blown")
    around = [_Leaf(random.Random(seed * 100 + i), KINDS_OF[kind], (11, 19)) for i in range(26)] if kind else []
    q = random.Random(seed)
    rows = [(q.uniform(-0.5, 0.5), q.uniform(-0.45, 0.45), q.uniform(-0.22, 0.3), q.uniform(0.8, 1.35), q.uniform(0, TAU)) for _ in around]

    def where(i: int, t: float) -> tuple[float, float, float] | None:
        dx, dy, late, v, ph = rows[i]
        u = (t - at - late * 0.6 + 0.5) / (dur + 0.4)
        if not 0 < u < 1.1:
            return None
        x, y, _, _ = go(t)
        back = way * -900 * (1 - _smooth(u * 1.9)) * v                          # they arrive with the gust, and go with it
        return x + back + dx * 620 + 60 * math.sin(5 * t + ph), y + dy * 380 + 50 * math.cos(4 * t + ph), 1.0

    g.add(Group(f"{el.id}_b", x=_Of(lambda t: go(t)[0], times), y=_Of(lambda t: go(t)[1], times), rotation=_Of(lambda t: go(t)[2], times), opacity=_Of(lambda t: 0.0 if t >= at + dur else 1.0, times), children=[twin]).scale(_Of(lambda t: go(t)[3], times)))
    if around:
        g.add(*_paint(f"{el.id}_l", around, where, tint=tint))
    return g


__all__ = ["blown", "flurry", "whirl"]
