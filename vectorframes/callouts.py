"""The name of a thing and what somebody says, for whoever does not know what they are looking at.

    callout("rc", "GLÓBULO ROJO", at=lambda t: (300 + 40 * t, 900), to=(700, 1200), start=1.2, end=4, note="lleva el oxígeno")     # a white dot on the thing, a line, and its name
    balloon("b1", "¡Yo lo tapo!", at=(420, 800), start=2, end=4)                                                                  # its tail points at whoever speaks

In px of the video, in any scene of any style. In a video on the beat, `v.name` and `v.say` do it (vectorframes/pulse/names.py).
"""

from __future__ import annotations

import math
from collections.abc import Callable

from vectorframes import balloons
from vectorframes.animation import Anim
from vectorframes.elements import Element, Ellipse, Group, Path, Rect, Text
from vectorframes.platforms import Box, right_of

Point = tuple[float, float]
FONT = "'Rounded Mplus 1c', 'M PLUS Rounded 1c', Nunito, Inter, sans-serif"
DARK, LIGHT, ACCENT, CREAM = "#150d26", "#ffffff", "#ffd65a", "#fff7e2"


class _Of(Anim):
    def __init__(self, f: Callable[[float], float]) -> None:
        super().__init__([])
        self.f = f

    def value(self, t: float) -> float:
        return float(self.f(t))


def _wide(text: str, size: float, family: str) -> float:
    from vectorframes.captions import measure

    return measure(text, size, 800, family)


def card_size(text: str, note: str = "", size: float = 50, family: str = FONT) -> Point:
    """Width and height of the card of a name, to find a place for it."""
    rows = [(x, size) for x in text.split("\n")] + [(x, size * 0.8) for x in note.split("\n") if x]
    return max(_wide(x, s, family) for x, s in rows) + size * 0.9, sum(s * 1.2 for _, s in rows) + size * 0.42


def callout(id: str, text: str, at: Point | Callable[[float], Point], to: Point, *, start: float = 0.0, end: float = 1e9, note: str = "", size: float = 50, family: str = FONT,
            fill: str = DARK, color: str = LIGHT, accent: str = ACCENT) -> Group:
    """A white dot on a thing, a line, and a card with its name. at: the thing (a point, or a function of the seconds if it moves). to: the middle of the card, which stays still to be read.
    note: what it does, in four words, in the colour of accent. The line runs, the card opens, and both leave at `end`."""
    where = at if callable(at) else lambda t: at
    w, h = card_size(text, note, size, family)
    x0, y0 = to

    def edge(t: float) -> Point:                                                    # the point of the card that is nearest to the thing
        px, py = where(t)
        return min(x0 + w / 2 - 14, max(x0 - w / 2 + 14, px)), min(y0 + h / 2 - 6, max(y0 - h / 2 + 6, py))

    run = lambda t: min(1.0, max(0.0, (t - start) / 0.12))
    far = lambda t: math.dist(where(t), edge(t))
    angle = _Of(lambda t: math.degrees(math.atan2(edge(t)[1] - where(t)[1], edge(t)[0] - where(t)[0])))
    alive = _Of(lambda t: min(1.0, max(0.0, end - t) / 0.08) if t >= start - 1e-6 else 0.0)
    grow = _Of(lambda t: 0.0 if t < start + 0.06 else 1 - math.exp(-(t - start - 0.06) / 0.035) * math.cos(24 * (t - start - 0.06)))
    px, py = _Of(lambda t: where(t)[0]), _Of(lambda t: where(t)[1])
    dot = _Of(lambda t: 1 + 0.7 * math.exp(-max(0.0, t - start) / 0.06))
    line = lambda n, c, thick: Group(f"{id}_{n}", x=px, y=py, rotation=angle, scale_x=_Of(lambda t: max(0.001, far(t) * run(t) / 100)), children=[Rect(f"{id}_{n}r", x=50, w=100, h=thick, fill=c)])
    rows: list[Element] = [Rect(f"{id}_bg", w=w, h=h, r=14, fill=fill, stroke=LIGHT, stroke_width=3)]
    y = -h / 2 + size * 0.21
    for k, (row, s, c) in enumerate([(x, size, color) for x in text.split("\n")] + [(x, size * 0.8, accent) for x in note.split("\n") if x]):
        rows.append(Text(f"{id}_t{k}", text=row, y=y + s * 0.6, size=s, weight=800, family=family, fill=c))
        y += s * 1.2
    spot = Group(f"{id}_dot", x=px, y=py, scale_x=dot, scale_y=dot, children=[Ellipse(f"{id}_do", rx=15, fill=fill), Ellipse(f"{id}_di", rx=10, fill=LIGHT)])
    return Group(id, opacity=alive, children=[line("lo", fill, 11), line("li", LIGHT, 5), spot, Group(f"{id}_card", x=x0, y=y0, scale_x=grow, scale_y=grow, children=rows)])


def balloon_size(text: str, size: float = 50, family: str = FONT, style: str = "", name: str = "") -> Point:
    """Width and height of what somebody says, to find a place for it."""
    if (style := balloons.style_of(style)) != "classic":
        return balloons.size_of(style, text, size, family, name)
    rows = text.split("\n")
    return max(_wide(x, size, family) for x in rows) + size * 1.1, size * 1.2 * len(rows) + size * 0.55


def balloon(id: str, text: str, at: Point | Callable[[float], Point], to: Point | Callable[[float], Point] | None = None, *, start: float = 0.0, end: float = 1e9, size: float = 50, family: str = FONT, fill: str = "",
            ink: str = "", lift: float = 34, frame: float = 1080, inside: Box | None = None, style: str = "", tone: str = "", name: str = "") -> Group:
    """What a character says. For one of the people of vector-irasutoya, `leo.say(text, at, until)` finds the place alone. at: where its tail goes, the top of the head or the mouth of whoever speaks, or a function of the seconds. Two lines with a line break.
    to: the middle of the balloon, for one beside the head; without it, it is over `at` and stays inside the frame, or inside the box `inside` (platforms.SAFE: what the apps leave free).
    style: nombre, ficha, sobrio, suave, papel, color, comic, manga, juego (balloons.py), or classic, the only one that takes fill= and ink= (they choose it). tone: the colour of who speaks. name: theirs, for the plate of papel, nombre, ficha, sobrio and juego."""
    style = balloons.style_of(style or ("classic" if fill or ink else ""))
    fill, ink = fill or CREAM, ink or "#1d1330"
    where = at if callable(at) else lambda t: at
    lines = text.split("\n")
    w, h = balloon_size(text, size, family, style, name)
    grow = _Of(lambda t: 0.0 if t < start else 1 - math.exp(-(t - start + 0.02) / 0.04) * math.cos(24 * (t - start)))
    alive = _Of(lambda t: min(1.0, max(0.0, end - t) / 0.08) if t >= start - 1e-6 else 0.0)
    line = {"fill": fill, "stroke": ink, "stroke_width": 7}

    def middle(t: float) -> Point:                                                  # of the box, from the point of the tail
        x, y = where(t)
        if inside and not to:
            cy = min(inside[3] - h / 2, max(inside[1] + h / 2, y - lift - h / 2))
            return min(min(inside[2], right_of(cy + h / 2)) - w / 2, max(inside[0] + w / 2, x)) - x, cy - y
        if to:
            tx, ty = to(t) if callable(to) else to
            return tx - x, ty - y
        return min(frame - 28 - w / 2, max(28 + w / 2, x)) - x, -lift - h / 2

    if style != "classic":
        return balloons.draw(id, style, text, where, middle, start=start, end=end, size=size, family=family, tone=tone, name=name)

    def root(t: float) -> Point:                                                    # where the tail leaves the box: as near as it can
        x, y = middle(t)
        return min(x + w / 2 - 44, max(x - w / 2 + 44, 0.0)), min(y + h / 2 - 34, max(y - h / 2 + 34, 0.0))

    long = _Of(lambda t: math.hypot(*root(t)) / 100)
    turn = _Of(lambda t: math.degrees(math.atan2(root(t)[1], root(t)[0])))
    tail = lambda n, k, paint: Group(f"{id}_{n}", rotation=turn, scale_x=long, children=[Path(f"{id}_{n}p", d=f"M100 {-k}L0 0L100 {k}Z", **paint)])
    bx, by = _Of(lambda t: middle(t)[0]), _Of(lambda t: middle(t)[1])
    box = Group(f"{id}_box", x=bx, y=by, children=[Rect(f"{id}_bg", w=w, h=h, r=18, **line)])
    words = Group(f"{id}_words", x=bx, y=by, children=[Text(f"{id}_t{k}", text=x, y=(k - (len(lines) - 1) / 2) * size * 1.2, size=size, weight=800, family=family, fill=ink) for k, x in enumerate(lines)])
    # the edge of the tail goes under the box and its inside over it: they are one shape
    return Group(id, x=_Of(lambda t: where(t)[0]), y=_Of(lambda t: where(t)[1]), scale_x=grow, scale_y=grow, opacity=alive,
                 children=[tail("tl", 30, {"fill": ink}), box, Group(f"{id}_in", x=_Of(lambda t: root(t)[0] * 0.09), y=_Of(lambda t: root(t)[1] * 0.09), children=[tail("ti", 20, {"fill": fill})]), words])

__all__ = ["balloon", "balloon_size", "callout", "card_size"]
