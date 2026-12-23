"""A can, the machine that sells it, bubbles and ice, for the style vector-irasutoya: what a commercial of a drink needs, for any invented brand.

    fizz = can("fizz", 420, "#2fb9ac", name="Fizz\\nPop", x=540, y=1500, turn=keys((0, 0), (0.4, 180, "out")), tab=keys((1, 0), (1.1, 1, "out")))
    box = vending("box", 560, x=760, y=1500, can=lambda id, w: can(id, w, name="", drops=False), poster=[...])
    x, y = vending_at(560, "slot", x=760, y=1500)                  # where the coin goes in; also button, tray, poster

As in irasuto_props: `id` first, the width in px second, and (x, y) is the floor under what stands and the middle of what floats.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim
from vectorframes.deform import Deform, Warp, at
from vectorframes.drawing import curve, soft
from vectorframes.elements import Element, Ellipse, Group, Outline, Path, Rect, Text
from vectorframes.irasuto import ink
from vectorframes.irasuto_props import FONT, _Kit, _on

TALL = 1.86                                                  # height of a can, in widths
METAL, COLA, CREAM = "#c9d3da", "#6b3a2a", "#fff4dc"


class _Of(Anim):
    """An animation made from another number that may move."""

    def __init__(self, v: Any, f: Callable[[float], float]) -> None:
        super().__init__([])
        self.v, self.f = v, f

    def value(self, t: float) -> float:
        return float(self.f(at(self.v, t)))


def _printed(turn: Any, r: float, sag: float) -> Warp:
    """What is printed around the can: it turns, it narrows towards the edges and its lines sag in the middle, as seen from a little above."""

    def make(t: float, _box: Any) -> Any:
        a = math.radians((at(turn, t) + 90) % 180 - 90)      # the label is printed twice around

        def go(x: float, y: float) -> tuple[float, float]:
            q = x / r + a
            if abs(q) > math.pi / 2:                         # behind: it goes on straight, out of the outline that cuts it
                return math.copysign(r * (1 + abs(q) - math.pi / 2), q), y
            return r * math.sin(q), y + sag * math.cos(q)

        return go

    w = Warp(make)
    w.moving = lambda: [turn] if isinstance(turn, Anim) else []          # type: ignore[method-assign]
    return w


def _label(id: str, name: str, color: str, cola: str, cream: str) -> list[Element]:
    """The default label, in units of a width of 100: a wave of drink, bubbles and the name. Its middle is x = 0, its base y = 0."""
    half = 50 * math.pi / 2                                  # half a turn; the wave goes on a little beyond, along its slope, so the two labels meet without a step or a line
    a = half + 1.2

    def wave(y: float, h: float, more: float) -> str:
        rise = more * h / (0.3 * half)
        return (f"M{-half - more:.1f} {y + rise:.1f}L{-half:.2f} {y}C{-half * 0.7:.1f} {y - h} {-half * 0.35:.1f} {y - h} 0 {y}S{half * 0.7:.1f} {y + h} {half:.2f} {y}L{half + more:.1f} {y - rise:.1f}V6H{-half - more:.1f}Z")

    out: list[Element] = [Rect(f"{id}_band", y=-150, w=2 * a, h=7, fill=cream), Path(f"{id}_w1", d=wave(-50, 26, 1.2), fill=cream), Path(f"{id}_w2", d=wave(-41, 26, 2.4), fill=cola)]
    out += [Ellipse(f"{id}_o{k}", x=x, y=y, rx=r, fill=c) for k, (x, y, r, c) in enumerate((
        (-28, -22, 5, "#a8683f"), (-10, -14, 3, "#a8683f"), (22, -16, 4, "#a8683f"), (6, -27, 3.4, "#a8683f"), (40, -10, 3, "#a8683f"), (-46, -12, 3.4, "#a8683f"),
        (-38, -66, 5, cream), (36, -62, 6.5, cream), (24, -52, 3.4, cream), (-30, -138, 3.6, cream), (39, -132, 5, cream), (-66, -100, 7, cream), (68, -92, 5, cream), (62, -120, 3.4, cream), (-60, -78, 4, cream)))]
    rows = [r for r in name.split("\n") if r]
    size = min(38.0, 160 / max((len(r) for r in rows), default=1))
    letters: list[Element] = []
    for layer, more in (("e", {"fill": ink(cola), "stroke": ink(cola), "stroke_width": size * 0.27}), ("f", {"fill": cream})):
        letters += [Text(f"{id}_{layer}{n}", text=row, x=(n - (len(rows) - 1) / 2) * size * 0.32, y=(n - (len(rows) - 1) / 2) * size * 0.9, size=size, weight=800, family=FONT, **more) for n, row in enumerate(rows)]
    return [*out, Group(f"{id}_name", y=-101, rotation=-9, children=letters)] if rows else out


def can(id: str, w: float = 300, color: str = "#2fb9ac", *, name: str = "", cola: str = COLA, cream: str = CREAM, turn: Any = 0.0, tab: Any = 0.0, drops: bool = True, label: Sequence[Element] | None = None, seed: int = 1, **kw: Any) -> Group:
    """A can of 330 ml that stands on (x, y), 1.86 w tall. name: the brand on it, one row per `\\n`. turn: degrees that it has turned (the label is there twice, every 180).
    tab: 0 closed, 1 open. drops: cold water on it. label: your own drawing instead, in units of a width of 100, 157 wide and 160 tall, its base at y = 0. In a crowd of small ones: name="" and drops=False."""
    k = _Kit(id, w, **kw)
    body = "M-40 0C-45 -1 -49 -6 -50 -13V-158C-49 -166 -45 -172 -41 -177H41C45 -172 49 -166 50 -158V-13C49 -6 45 -1 40 0Q0 7 -40 0Z"
    art = [*(_label(f"{id}_l", name, color, cola, cream) if label is None else label)]
    if isinstance(turn, Anim) or turn:
        ring = [Group(f"{id}_p{n}", x=n * 50 * math.pi, children=[e if n == 0 else _again(e, f"_{n + 1}") for e in art]) for n in (-1, 0, 1)]
        art = [Deform(f"{id}_print", ring, _printed(turn, 50, 5), box=(-236, -190, 236, 10), detail=9, digits=2)]
    else:
        art = [Deform(f"{id}_print", art, _printed(0.0, 50, 5), box=(-79, -190, 79, 10), detail=9, digits=2)]
    k.els.append(Group(f"{id}_body", clip=Path(f"{id}_cut", d=body), children=[
        Path(f"{id}_b", d=body, fill=color), *art, Path(f"{id}_sh", d="M34 -190H60V20H34Q40 -80 34 -190Z", fill="#12403f", opacity=0.2), Rect(f"{id}_hl", x=-36, y=-88, w=7, h=122, r=3.5, fill="#ffffff", opacity=0.55),
        Rect(f"{id}_hs", x=-27.5, y=-62, w=3, h=58, r=1.5, fill="#ffffff", opacity=0.45), Path(f"{id}_neck", d="M-60 -200H60V-166Q0 -154 -60 -166Z", fill=METAL), Path(f"{id}_foot", d="M-60 -6Q0 5 60 -6V20H-60Z", fill=METAL)]))
    k.els += [Ellipse(f"{id}_rim", y=-177, rx=42, ry=8.5, fill="#eef3f6", stroke="#9fadb8", stroke_width=2), Ellipse(f"{id}_lid", y=-176, rx=36, ry=6, fill="#b4c0ca"), Ellipse(f"{id}_hole", x=-13, y=-175, rx=13, ry=3.2, fill="#4a2a22", opacity=_Of(tab, lambda v: float(v > 0.5)))]
    k.els.append(Group(f"{id}_tab", x=4, y=-177, rotation=_Of(tab, lambda v: -58 * v), children=[Rect(f"{id}_t1", x=11, y=-2, w=30, h=6.4, r=3.2, fill="#dfe6eb", stroke="#8898a5", stroke_width=1.8), Ellipse(f"{id}_t2", x=16, y=-2, rx=5, ry=1.3, fill="#8898a5")]))
    if drops:
        r = random.Random(seed * 7 + 3)
        for n, (x, y) in enumerate(((-41, -122), (43, -108), (-20, -152), (30, -146), (-44, -60), (41, -44), (-14, -8), (25, -27), (45, -76), (-34, -30))):
            s = r.uniform(0.7, 1.25)
            k.els.append(Group(f"{id}_d{n}", x=x, y=y, children=[Path(f"{id}_da{n}", d=curve([(0, -5.4, "corner"), (3.2, 1), (0, 4), (-3.2, 1)]), fill="#d9f3fb", stroke="#8fcfe0", stroke_width=0.9), Ellipse(f"{id}_db{n}", x=-1, y=0.8, rx=0.9, fill="#ffffff")]).scale(s))
    return k.done()


def _again(e: Element, suffix: str) -> Element:
    from vectorframes.shaders import delayed

    return delayed(e, 0.0, suffix)


# ----------------------------------------------------------------------------- the machine
_PLACES = {"poster": (28.5, -140.0), "slot": (20.0, -98.0), "button": (36.0, -98.0), "tray": (-18.0, -27.0), "window": (-18.0, -119.0)}
POSTER = 0.31                                                # width of the poster, in widths of the machine; its shape is 9:16


def vending_at(w: float, part: str, x: float = 0.0, y: float = 0.0) -> tuple[float, float]:
    """The middle of a part of a machine of that width that stands on (x, y): poster, slot, button, tray, window."""
    if part not in _PLACES:
        raise ValueError(f"no part {part!r} in a vending machine: use {', '.join(_PLACES)}")
    px, py = _PLACES[part]
    return x + px * w / 100, y + py * w / 100


def vending(id: str, w: float = 520, color: str = "#2fb9ac", *, can: Callable[[str, float], Element] | None = None, poster: Any = None, lit: Any = 0.0, rattle: Any = 0.0, **kw: Any) -> Group:
    """A street machine that stands on (x, y), 1.9 w tall. can: function (id, width) that draws the product of its window, on its floor. poster: elements in px around the middle of a 9:16 picture 0.31 w wide.
    lit: 0 to 1, the button when it is pressed. rattle: px that the cans of the window jump to one side."""
    k = _Kit(id, w, **kw)
    u = w / 100
    dark = colour.shadow(color, 0.35)
    k.box(-34, -3, 12, 8, "#5b6670", 1).box(34, -3, 12, 8, "#5b6670", 1).box(0, -96, 100, 184, color, 5).box(0, -180, 92, 9, CREAM, 3, False)
    k.box(-18, -119, 58, 104, CREAM, 3, False).box(-18, -119, 53, 98, "#eafaf8", 2, False)
    if can is not None:
        for row in range(2):
            y = -127 + 47 * row
            for n in range(4):
                c = can(f"{id}_c{row}{n}", 10.6 * u)
                c.x, c.y = (-18 + (n - 1.5) * 13) * u, 0
                k.els.append(Group(f"{id}_s{row}{n}", y=y - 2, x=_Of(rattle, lambda v, n=n: v * (-1) ** n / u), children=[Group(f"{id}_q{row}{n}", children=[c]).scale(1 / u)]))
            k.box(-18, y, 53, 3.4, "#b9d9d6", 0.5, False)
            for n in range(4):
                k.box(-18 + (n - 1.5) * 13, y + 5.2, 7, 3, "#f0b95a", 1.2, False)
    k.line("M-38 -160L-30 -160M-38 -154L-34 -154", "#ffffff", 2.6)
    pw = POSTER * 100
    ph = pw * 16 / 9
    k.box(28.5, -140, pw + 4, ph + 4, CREAM, 1.5, False)
    if poster is not None:
        k.els.append(Group(f"{id}_pp", x=28.5, y=-140, children=[Group(f"{id}_ps", clip=Rect(f"{id}_pc", w=pw * u, h=ph * u), children=_on(poster)).scale(1 / u)]))
    k.box(28.5, -98, 33, 19, dark, 3, False).box(20, -98, 9, 12, METAL, 1.5, False).box(20, -98, 1.8, 8, "#4c5560", 0.6, False)
    k.dot(36, -98, 6.4, "#e8606a").els.append(Ellipse(f"{id}_on", x=36, y=-98, rx=6.4, fill="#ffe27a", opacity=lit))
    k.els.append(Ellipse(f"{id}_halo", x=36, y=-98, rx=9.5, fill=None, stroke="#ffe27a", stroke_width=2.4, opacity=lit))
    return k.box(-18, -27, 56, 30, dark, 3, False).box(-18, -26, 48, 21, "#37474f", 2.5, False).line("M-36 -34H0", "#5d6f78", 2.4).box(28.5, -50, 27, 48, colour.light(color, 0.25), 2, False).line("M19 -62H38M19 -54H38M19 -46H38M19 -38H38", dark, 2.4).done()


# ----------------------------------------------------------------------------- what is light
def soap(id: str, r: float = 200, tint: str = "#ffffff", *, inside: Any = None, **kw: Any) -> Group:
    """A bubble around (x, y); what is `inside` (px from its middle) is seen through it."""
    arc = lambda q, a, b: f"M{q * math.cos(math.radians(a)):.1f} {q * math.sin(math.radians(a)):.1f}A{q:.1f} {q:.1f} 0 0 1 {q * math.cos(math.radians(b)):.1f} {q * math.sin(math.radians(b)):.1f}"
    line = lambda n, q, a, b, c, w, o: Path(f"{id}_{n}", d=arc(r * q, a, b), fill=None, stroke=c, stroke_width=max(2.0, r * w), opacity=o)
    return Group(id, children=[Ellipse(f"{id}_f", rx=r, fill=tint, opacity=0.2), *_on(inside), line("p", 0.93, 20, 100, "#f6a8c8", 0.035, 0.75), line("y", 0.93, 102, 140, "#fbdc7a", 0.035, 0.8), line("b", 0.93, 300, 18, "#8fdcf2", 0.035, 0.75),
                               Ellipse(f"{id}_e", rx=r, fill=None, stroke="#ffffff", stroke_width=max(2.5, r * 0.035), opacity=0.95), line("g", 0.8, 200, 246, "#ffffff", 0.075, 0.95), Ellipse(f"{id}_s", x=-r * 0.18, y=-r * 0.78, rx=r * 0.045, fill="#ffffff")], **kw)


def burst(id: str, at_: float, r: float = 200, color: str = "#ffffff", *, n: int = 10, dur: float = 0.32, **kw: Any) -> Path:
    """What is left of a bubble at the second in which it bursts: short lines that run away from its edge."""

    def lines(t: float) -> str:
        u = (t - at_) / dur
        if not 0 <= u < 1:
            return "M0 0"
        e = 1 - (1 - u) ** 3
        a, b = r * (0.92 + 0.42 * e), r * (0.92 + 0.42 * e + 0.26 * (1 - u))
        return "".join(f"M{a * math.cos(q):.1f} {a * math.sin(q):.1f}L{b * math.cos(q):.1f} {b * math.sin(q):.1f}" for q in (math.tau * (j + 0.3) / n for j in range(n)))

    return Path(id, d=Outline(lines), fill=None, stroke=color, stroke_width=max(3.0, r * 0.05), opacity=_Clock(lambda t: float(0 <= t - at_ < dur)), **kw)


class _Clock(Anim):
    def __init__(self, f: Callable[[float], float]) -> None:
        super().__init__([])
        self.f = f

    def value(self, t: float) -> float:
        return self.f(t)


def ice(id: str, w: float = 150, color: str = "#d8f1fb", **kw: Any) -> Group:
    """A cube of ice, around its middle."""
    return _Kit(id, w, **kw).fill(soft([(-46, -44), (44, -48), (48, 42), (-42, 48)], 14), color, False).fill(soft([(-30, -28), (30, -32), (33, 28), (-27, 32)], 10), colour.light(color, 0.6), False).line("M-34 -8Q-34 -32 -12 -34", "#ffffff", 6).line("M44 40L33 28", "#ffffff", 4).done()


__all__ = ["COLA", "CREAM", "METAL", "POSTER", "TALL", "burst", "can", "ice", "soap", "vending", "vending_at"]
