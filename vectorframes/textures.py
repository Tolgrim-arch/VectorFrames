"""Marks of a material, as vectors with a fixed seed: halftone, hatching, grain and misregistered ink. Put them only where that material is."""

from __future__ import annotations

import math
import random
from collections.abc import Callable
from typing import Any

from vectorframes.elements import Element, Group, Path, _n


def _dot(x: float, y: float, r: float) -> str:
    return f"M{_n(x - r)} {_n(y)}a{_n(r)} {_n(r)} 0 1 0 {_n(2 * r)} 0a{_n(r)} {_n(r)} 0 1 0 {_n(-2 * r)} 0z"


def halftone(id: str, w: float, h: float, *, spacing: float = 22, tone: Callable[[float, float], float] = lambda u, v: v, angle: float = 45, fill: str = "#1c1b19", **kw: Any) -> Path:
    """Printed shade: dots on a rotated grid whose size is `tone(u, v)` (0 none .. 1 full; u, v = fractions of the box). Centred on its origin."""
    a, n, out = math.radians(angle), math.ceil(math.hypot(w, h) / spacing / 2) + 1, []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = (i * math.cos(a) - j * math.sin(a)) * spacing, (i * math.sin(a) + j * math.cos(a)) * spacing
            if abs(x) <= w / 2 and abs(y) <= h / 2:
                r = math.sqrt(max(0.0, min(1.0, tone(x / w + 0.5, y / h + 0.5)))) * spacing * 0.62
                if r > spacing * 0.06:
                    out.append(_dot(x, y, r))
    return Path(id, d="".join(out) or "M0 0", fill=fill, **kw)


def hatch(id: str, w: float, h: float, *, spacing: float = 16, angle: float = 45, stroke: str = "#1c1b19", stroke_width: float = 2, wobble: float = 0.0, seed: int = 1,
          clip: Element | None = None, **kw: Any) -> Group:
    """Parallel lines over a box centred on the origin: cut surfaces, engraving shade. `clip` is the shape they fill; `wobble` (px) makes them of a hand."""
    a, rng, half = math.radians(angle), random.Random(seed), math.hypot(w, h) / 2
    n, d = math.ceil(half / spacing), []
    for k in range(-n, n + 1):
        c = k * spacing + rng.uniform(-wobble, wobble)
        p, q = -half + rng.uniform(0, wobble * 4), half - rng.uniform(0, wobble * 4)
        at = lambda s, c=c: f"{_n(s * math.cos(a) - c * math.sin(a))} {_n(s * math.sin(a) + c * math.cos(a))}"
        d.append(f"M{at(p)}L{at(q)}")
    from vectorframes.elements import Rect

    return Group(id, clip=clip or Rect(f"{id}_box", w=w, h=h), children=[Path(f"{id}_l", d="".join(d), fill=None, stroke=stroke, stroke_width=stroke_width)], **kw)


def grain(id: str, w: float, h: float, *, n: int = 900, size: tuple[float, float] = (0.8, 2.2), fill: str = "#1c1b19", opacity: Any = 0.12, seed: int = 1, **kw: Any) -> Path:
    """Specks of paper or of a wall, still: grain that changes on each frame costs size and distracts. Centred on its origin."""
    rng = random.Random(seed)
    return Path(id, d="".join(_dot(rng.uniform(-w / 2, w / 2), rng.uniform(-h / 2, h / 2), rng.uniform(*size)) for _ in range(n)), fill=fill, opacity=opacity, **kw)


def misprint(id: str, make: Callable[[str, str], Element], inks: tuple[str, ...], *, shift: tuple[float, float] = (7, -5), opacity: float = 0.8) -> Group:
    """The same drawing once per ink, slightly out of register, as a cheap press does: make(id, color) -> element."""
    return Group(id, children=[Group(f"{id}_k{i}", x=shift[0] * i, y=shift[1] * i, opacity=1.0 if i == 0 else opacity, children=[make(f"{id}_{i}", c)]) for i, c in enumerate(inks)])
