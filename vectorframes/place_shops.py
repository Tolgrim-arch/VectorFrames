"""Buildings one can look into, and what is inside a shop: pieces for a `Place` like those of place_rooms.py (`p.facade(...)`, `p.showcase(...)`)."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

from vectorframes.colour import mix, shadow
from vectorframes.place_rooms import (
    BUTTER,
    CORAL,
    CREAM,
    DARK,
    GOODS,
    INK,
    PALE,
    STEEL,
    TEAL,
    WHITE,
    WOOD,
    Hole,
    light,
    method,
    piece,
    pieces,
)
from vectorframes.place_streets import ring

if TYPE_CHECKING:
    from vectorframes.places import P3, Face, Place

CHALK = "#4f6d62"


@piece
def facade(self: Place, w: float, h: float, wall: str = "#f0ddb9", holes: Sequence[Hole] = (), deep: float = 2.4, tall: float = 2.9, inside: str = "#efdcb6", floor: str = "#c99a6c", marks: Sequence[Face] = (), behind: Sequence[Face] = (), d: float = 4.5, streaks: int = 26, on: float = 1.0) -> None:
    """The front of a house with real holes: (x0, y0, x1, y1), measured from the middle of its base. One looks through them into a room `deep` metres long and `tall` high, that waits for its furniture (z from 0 to deep).
    marks: paint on the front; behind: paint on the back wall of the room. on: whether its lights are on at night; put the furniture inside `with p.awake():` too. Frame the holes with `pane` or `sash`."""
    a, b = -w / 2, w / 2
    self.add(*((self.front(q[0], q[1], q[2], q[3], 0), wall) for q in pieces(a, 0, b, h, holes)), marks=[*self.streaks(streaks, a, b, 0.2, h, 0, wall), *marks])
    side = shadow(wall, 0.08)
    for x in (a, b):
        self.add(([(x, 0, 0), (x, 0, d), (x, h, d), (x, h, 0)], side))
    self.add((self.lay(a, 0, b, d, h), shadow(wall, 0.2)))
    if holes:
        i, o = max(a + 0.08, min(q[0] for q in holes) - 0.5), min(b - 0.08, max(q[2] for q in holes) + 0.5)
        with self.awake(on):
            self.add((self.front(i, 0, o, tall, deep), inside), marks=behind)
            for x in (i, o):
                self.add(([(x, 0, 0.02), (x, 0, deep), (x, tall, deep), (x, tall, 0.02)], shadow(inside, 0.1)))
            self.add((self.lay(i, 0.02, o, deep, 0.03), floor), casts=False)
            self.add((self.lay(i, 0.02, o, deep, tall), light(inside, 0.2)))


@piece
def pane(self: Place, w: float, h: float, cols: int = 1, rows: int = 1, color: str = CREAM, thick: float = 0.07, shine: bool = True, sill: bool = False) -> None:
    """The frame of a shop window with its glass: only the gleam of it is drawn. (x, z): the middle of its base, y its lower edge."""
    self.sash(0, -0.03, w, h, cols, rows, color, thick, 0.1, sill)
    if shine:
        step = w / cols
        for i in range(0, cols, 2):
            x0 = -w / 2 + i * step
            for u, k in ((0.2, 0.05), (0.33, 0.02)):
                q = [(x0 + step * u, h * 0.12, 0.03), (x0 + step * u + k, h * 0.12, 0.03), (x0 + step * u + k + h * 0.22, h * 0.88, 0.03), (x0 + step * u + h * 0.22, h * 0.88, 0.03)]
                if q[2][0] < x0 + step - thick:
                    self.add((q, "#eef6f3"), casts=False)


def cup_mark(x: float, y: float, z: float, w: float, color: str, drink: str | None = None) -> list[Face]:
    """Marks: a cup of coffee with its saucer and three threads of steam. (x, y): the middle of its rim."""
    body = [(x - w * 0.36, y, z), *((x - w * 0.36 + w * 0.72 * (0.5 - 0.5 * math.cos(math.pi * k / 12)), y - w * 0.46 * math.sin(math.pi * k / 12) ** 0.55, z) for k in range(1, 12)), (x + w * 0.36, y, z)]
    n, cx, cy = 14, x + w * 0.38, y - w * 0.15
    arc = [math.radians(-100 + 200 * k / n) for k in range(n + 1)]
    ear = [(cx + math.cos(a) * w * 0.17, cy + math.sin(a) * w * 0.15, z) for a in arc] + [(cx + math.cos(a) * w * 0.1, cy + math.sin(a) * w * 0.085, z) for a in reversed(arc)]
    out: list[Face] = [(ear, color), (body, color), ([(x - w * 0.5, y - w * 0.5, z), (x + w * 0.5, y - w * 0.5, z), (x + w * 0.34, y - w * 0.58, z), (x - w * 0.34, y - w * 0.58, z)], color)]
    if drink:
        out.append((ring(x, y, z, w * 0.33, 20, 0.2), drink))
    for j in (-1, 0, 1):
        line: list[P3] = [(x + j * w * 0.2 + math.sin(u * 5.6) * w * 0.045, y + w * (0.12 + 0.4 * u), z) for u in (k / 10 for k in range(11))]
        out.append(([*line, *((q[0] + w * 0.055 * math.sin(math.pi * min(0.97, 0.15 + (10 - k) / 12)), q[1], z) for k, q in enumerate(reversed(line)))], color))
    return out


@piece
def round_sign(self: Place, r: float = 0.42, color: str = CORAL, ink: str = CREAM, kind: str = "cup", text: str = "", d: float = 0.12, on: float = 1.0) -> None:
    """A round sign that hangs over a door. kind: "cup", "cross", "star", or "" with a text. y: its middle."""
    c, i = self.glow(color, mix(color, "#ffd58a", 0.35), on), self.glow(ink, light(ink, 0.6), on)
    marks: list[Face] = [(ring(0, 0, 0, r * 0.88, 30), c)]
    if kind == "cup":
        marks += cup_mark(-r * 0.05, r * 0.1, 0, r * 1.0, i)
    elif kind == "cross":
        marks += [(self.front(-r * 0.17, -r * 0.55, r * 0.17, r * 0.55, 0), i), (self.front(-r * 0.55, -r * 0.17, r * 0.55, r * 0.17, 0), i)]
    elif kind == "star":
        marks.append((star(0, 0, 0, r * 0.62), i))
    if text:
        marks += self.write(text, 0, -r * 0.3, 0, r * 0.85, i, wide=r * 1.4)
    n = 30
    rim = ring(0, 0, 0, r, n)
    self.add((ring(0, 0, d, r, n), shadow(color, 0.25)))
    self.add((rim, i), marks=marks)


def star(x: float, y: float, z: float, r: float, n: int = 5, inner: float = 0.45) -> list[P3]:
    return [(x + math.sin(math.pi * k / n) * r * (inner if k % 2 else 1), y + math.cos(math.pi * k / n) * r * (inner if k % 2 else 1), z) for k in range(2 * n)]


def flower(x: float, y: float, z: float, r: float, petal: str, heart: str, n: int = 11) -> list[Face]:
    """Marks: a sunflower."""
    out: list[Face] = []
    for k in range(n):
        a = math.tau * k / n
        s, c = math.sin(a), math.cos(a)
        out.append(([(x + s * r * u + c * r * v, y + c * r * u - s * r * v, z) for u, v in ((0.35, -0.13), (0.7, -0.19), (1, 0), (0.7, 0.19), (0.35, 0.13))], petal))
    return [*out, (ring(x, y, z, r * 0.47, 20), heart)]


@piece
def menu(self: Place, w: float = 1.0, h: float = 0.7, title: str = "MENU", items: Sequence[tuple[str, str]] = (("コーヒー", "400"), ("カフェラテ", "480"), ("ココア", "450")), color: str = CHALK, border: str = WOOD, picture: bool = False) -> None:
    """A board with what is sold: a title and lines, name and price. y: its lower edge."""
    f = lambda a, b, c, e, k: (self.front(a, b, c, e, 0), k)
    left = -w / 2 + (w * 0.36 if picture else 0.07)
    marks = [f(-w / 2 + 0.03, 0.03, w / 2 - 0.03, h - 0.03, color), *self.write(title, (left + w / 2) / 2, h * 0.8, 0, h * 0.13, BUTTER, wide=(w / 2 - left) * 0.9), f(left, h * 0.755, w / 2 - 0.07, h * 0.765, CREAM)]
    step = h * 0.66 / max(1, len(items))
    for i, (name, price) in enumerate(items):
        y = h * 0.72 - step * (i + 0.82)
        s = min(step * 0.62, h * 0.12)
        marks += self.write(name, left, y, 0, s, CREAM, align="left", wide=(w / 2 - left) * 0.6)
        marks += self.write(price, w / 2 - 0.08, y, 0, s, "#f3c9a0", align="right", wide=(w / 2 - left) * 0.24)
    if picture:
        marks += cup_mark(-w / 2 + w * 0.18, h * 0.42, 0, w * 0.24, CREAM)
    self.box(-w / 2, 0, 0, w, h, 0.03, border, top=light(border), marks=marks)


@piece
def easel(self: Place, title: str = "本日", h: float = 0.9, w: float = 0.5, color: str = WOOD, board: str = CHALK, cup: bool = True) -> None:
    """The board that a shop puts on the pavement, open like a tent."""
    marks = [(self.front(-w / 2 + 0.05, 0.14, w / 2 - 0.05, h - 0.05, 0), board), *self.write(title, 0, h * 0.74, 0, w * 0.27, CREAM, wide=w * 0.74)]
    marks += cup_mark(-0.01, h * 0.5, 0, w * 0.46, "#f3c9a0") if cup else [(self.front(-w * 0.32, h * (0.3 + 0.12 * k), w * (0.1 + 0.08 * k), h * (0.3 + 0.12 * k) + 0.025, 0), CREAM) for k in range(3)]
    self.add(([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0)], color), marks=marks)
    for x in (-w / 2, w / 2):
        self.add(([(x, 0, 0), (x, h, 0), (x, h, 0.03), (x, 0, 0.3)], shadow(color, 0.25)))
    self.add(([(-w / 2, h, 0.0), (w / 2, h, 0.0), (w / 2, 0, 0.3), (-w / 2, 0, 0.3)], shadow(color, 0.3)))


@piece
def parasol(self: Place, r: float = 1.05, h: float = 2.3, color: str = CORAL, other: str = CREAM, n: int = 12) -> None:
    """A sunshade of cloth in two colours, over its pole."""
    self.box(-0.02, 0, -0.02, 0.04, h, 0.04, CREAM)
    self.drum(0, 0, 0, 0.2, 0.07, INK, n=12)
    at = lambda k, q, y: (math.cos(math.tau * k / n) * q, y, math.sin(math.tau * k / n) * q)
    for k in range(n):
        c = color if k % 2 else other
        self.add(([at(k, r, h - 0.42), at(k + 1, r, h - 0.42), (0, h, 0)], c))
        a, b = at(k, r, h - 0.42), at(k + 1, r, h - 0.42)
        self.add(([a, b, (b[0], h - 0.56, b[2]), ((a[0] + b[0]) / 2, h - 0.6, (a[2] + b[2]) / 2), (a[0], h - 0.56, a[2])], shadow(c, 0.05)))


# ----------------------------------------------------------------------------- on and behind a counter
@piece
def counter(self: Place, w: float = 2.0, h: float = 1.0, d: float = 0.55, color: str = WOOD, top: str = PALE, slats: float = 0.14, foot: str = DARK) -> None:
    """The counter of a shop, by the side of who buys, with slats of wood (slats=0: smooth)."""
    marks = [(self.front(-w / 2, 0, w / 2, 0.1, 0), foot)]
    if slats:
        marks = [(self.front(-w / 2 + i * slats, 0, -w / 2 + i * slats + slats * 0.88, h - 0.05, 0), mix(color, self.r.choice(("#f3cf9c", "#8f5b45", "#d49b6a")), self.r.uniform(0.04, 0.3))) for i in range(math.ceil(w / slats))] + marks
    self.box(-w / 2, 0, 0, w, h - 0.05, d, shadow(color, 0.25), side=shadow(color, 0.15), marks=marks)
    self.box(-w / 2 - 0.04, h - 0.05, -0.06, w + 0.08, 0.05, d + 0.08, top, side=shadow(top, 0.08), top=light(top, 0.35))


@piece
def coffee_machine(self: Place, w: float = 0.72, color: str = CORAL, h: float = 0.46, d: float = 0.42) -> None:
    """An espresso machine with two groups and warm cups on top."""
    f = lambda a, b, c, e, k: (self.front(a, b, c, e, 0), k)
    marks = [f(-w / 2 + 0.03, 0.02, w / 2 - 0.03, h * 0.62, "#5d5c72"), f(-w / 2, h * 0.62, w / 2, h, color), f(-w / 2, h * 0.62, w / 2, h * 0.66, STEEL), (ring(0, h * 0.82, 0, 0.045, 16), CREAM), f(-0.005, h * 0.82, 0.005, h * 0.82 + 0.035, CORAL if color != CORAL else INK), *(f(x, h * 0.78, x + 0.03, h * 0.86, BUTTER) for x in (-w * 0.36, w * 0.3))]
    self.box(-w / 2, 0, 0, w, h, d, STEEL, side=shadow(color, 0.1), top="#d9dfe2", marks=marks)
    self.box(-w / 2, 0, -0.12, w, 0.05, 0.12, STEEL, top="#d9dfe2")
    for x in (-w * 0.22, w * 0.22):
        self.box(x - 0.045, h * 0.46, -0.09, 0.09, 0.05, 0.1, "#d9dfe2")
        self.box(x - 0.012, h * 0.44, -0.2, 0.024, 0.03, 0.13, INK)
        self.cup(x, -0.05, CREAM, 0.035, 0.06, y=0.05)
    for i in range(5):
        self.cup(-w / 2 + 0.09 + i * (w - 0.18) / 4, 0.12 + 0.12 * (i % 2), (CREAM, TEAL)[i % 2], 0.045, 0.07, None, y=h)


@piece
def grinder(self: Place, color: str = INK, h: float = 0.5) -> None:
    self.box(-0.08, 0, 0, 0.16, h * 0.56, 0.2, color, side=shadow(color, 0.2), top=light(color), marks=[(self.front(-0.03, h * 0.36, 0.03, h * 0.42, 0), BUTTER)])
    self.box(-0.05, h * 0.2, -0.08, 0.1, 0.03, 0.09, STEEL)
    self.drum(0, h * 0.56, 0.1, 0.05, h * 0.36, "#a9795a", top=INK, r2=0.1, n=12, bands=((0.7, 1.0, "#dfe6e4"),))


@piece
def register(self: Place, color: str = CREAM, w: float = 0.36) -> None:
    """A till seen by the side of who buys: its box, the small screen and the tray for the money."""
    self.box(-w / 2, 0, 0, w, 0.11, 0.34, shadow(color, 0.15), top=color, marks=[(self.front(-0.05, 0.04, 0.05, 0.06, 0), INK)])
    self.box(-0.03, 0.11, 0.14, 0.06, 0.1, 0.05, INK)
    self.box(-w * 0.42, 0.19, 0.11, w * 0.84, 0.21, 0.04, color, side=shadow(color, 0.15), top=light(color), marks=[(self.front(-w * 0.34, 0.225, w * 0.34, 0.365, 0.11), INK), (self.front(-w * 0.28, 0.27, w * 0.1, 0.31, 0.11), self.glow("#9fd8b8", "#b8ffd0"))])


@method
def cakes(self: Place, a: float, b: float, y: float, z: float, kinds: str = "slice roll tart crown", size: float = 0.13) -> None:
    """A row of sweet things on a plate each, from x a to x b: slice, roll (croissant), tart, crown (doughnut), bun, sandwich."""
    names, i, x = kinds.split(), 0, a + size * 0.6
    while x < b - size * 0.4:
        k, s = names[i % len(names)], size
        hue = (CORAL, BUTTER, "#a5704f", "#d98a9a", "#8fb35c")[i * 2 % 5]
        at = lambda *q, x=x, s=s: [(x + u * s, y + 0.012 + v * s, z) for u, v in q]
        self.add((at((-0.55, -0.05), (0.55, -0.05), (0.45, 0.04), (-0.45, 0.04)), WHITE), casts=False)
        if k == "slice":
            self.add((at((-0.4, 0.04), (0.4, 0.04), (0.4, 0.62), (-0.4, 0.5)), "#f3dcae"), marks=[(at((-0.4, 0.2), (0.4, 0.22), (0.4, 0.31), (-0.4, 0.28)), hue), (at((-0.4, 0.4), (0.4, 0.5), (0.4, 0.62), (-0.4, 0.5)), CREAM if hue != BUTTER else "#a5704f")])
            self.add(([(q[0], q[1], z - 0.002) for q in ring(x + 0.12 * s, y + 0.012 + 0.68 * s, z, 0.12 * s, 10)], CORAL), casts=False)
        elif k == "roll":
            self.add((at((-0.5, 0.06), (-0.3, 0.3), (0, 0.42), (0.3, 0.3), (0.5, 0.06), (0.22, 0.12), (0, 0.16), (-0.22, 0.12)), "#d9964f"), marks=[(at((u, 0), (u + 0.06, 0), (u + 0.1, 0.5), (u + 0.04, 0.5)), "#b8743e") for u in (-0.32, -0.14, 0.04, 0.22)])
        elif k == "tart":
            self.add((at((-0.36, 0.04), (0.36, 0.04), (0.45, 0.26), (-0.45, 0.26)), "#c98a52"), (at((-0.4, 0.26), (0.4, 0.26), (0.26, 0.42), (0, 0.48), (-0.26, 0.42)), hue))
        elif k == "crown":
            self.add((ring(x, y + 0.012 + 0.34 * s, z, 0.33 * s, 16), "#d9a066"), marks=[(ring(x, y + 0.012 + 0.38 * s, z, 0.28 * s, 14), hue), (ring(x, y + 0.012 + 0.36 * s, z, 0.1 * s, 10), "#8a5f4c")])
        elif k == "bun":
            self.add((at((-0.42, 0.04), (0.42, 0.04), (0.46, 0.22), (0.3, 0.46), (0, 0.56), (-0.3, 0.46), (-0.46, 0.22)), "#fbf3e2"), marks=[(at((-0.04, 0.4), (0.04, 0.4), (0.1, 0.56), (-0.1, 0.56)), "#d9c3a4")])
        else:
            self.add((at((-0.45, 0.04), (0.45, 0.04), (0.45, 0.72)), "#fbeed2"), marks=[(at((-0.32, 0.04), (-0.12, 0.04), (0.45, 0.46), (0.45, 0.62)), "#8fb35c" if i % 2 else hue)])
        x, i = x + size * 1.35, i + 1


@piece
def showcase(self: Place, w: float = 1.2, h: float = 1.15, d: float = 0.5, color: str = WOOD, rows: int = 2, kinds: Sequence[str] = ("slice tart crown", "roll slice roll"), base: float = 0.35, lamp: bool = False) -> None:
    """A case of glass with cakes, lit from inside."""
    a, b, t = -w / 2, w / 2, 0.03
    self.box(a, 0, 0, w, base, d, color, side=shadow(color, 0.12), top=light(color), marks=[(self.front(a, 0, b, 0.06, 0), shadow(color, 0.4)), (self.front(a + 0.05, 0.1, b - 0.05, base - 0.05, 0), light(color, 0.12))])
    self.add((self.front(a, base, b, h, d), self.glow("#e9dcc2", "#ffe7b5")))
    for x in (a, b - t):
        for z in (0, d - t):
            self.box(x, base, z, t, h - base, t, STEEL)
    self.box(a, h - t, 0, w, t, d, STEEL, top="#dfe6e4")
    gap = (h - base - t) / rows
    for j in range(rows):
        y = base + 0.015 + j * gap
        if j:
            self.box(a + t, y - 0.015, 0.06, w - 2 * t, 0.015, d - 0.1, "#dfe9e6")
        for i, z in enumerate((0.34 * d, 0.7 * d)):
            self.cakes(a + 0.05 + 0.06 * i, b - 0.05, y, z, kinds[(j + i) % len(kinds)])
    for u in (0.16, 0.24, 0.66):
        k = 0.03 if u != 0.24 else 0.012
        self.add(([(a + w * u, base + 0.04, 0.0), (a + w * u + k, base + 0.04, 0.0), (a + w * u + k + 0.2, h - 0.06, 0.0), (a + w * u + 0.2, h - 0.06, 0.0)], "#f3f8f4"), casts=False)
    if lamp:
        self.lamp(0, h - 0.06, d * 0.4, "#ffe2a8", reach=1.6, power=0.8, aim=(0, -0.8, -0.6), shadows=False, always=True)


@piece
def cooler(self: Place, w: float = 2.4, h: float = 2.1, d: float = 0.6, doors: int = 3, color: str = "#c9d3d6", rows: int = 4, stuff: Sequence[str] = ("bottles", "cans", "bottles", "boxes"), title: str = "", band: str = TEAL) -> None:
    """The wall of cold drinks of a shop, behind doors of glass that always shine."""
    from vectorframes.places import Glow

    a, b, foot, head = -w / 2, w / 2, 0.16, 0.26
    self.add((self.front(a, 0, b, h, 0.22), Glow("#e9f6f5")))
    self.box(a, 0, 0, w, foot, d, INK)
    self.box(a, h - head, 0, w, head, d, band, top=light(band), marks=self.write(title, 0, h - head * 0.74, 0, head * 0.6, CREAM, wide=w * 0.8) if title else ())
    gap = (h - head - foot) / rows
    for j in range(rows):
        y = foot + j * gap
        self.box(a, y, 0.08, w, 0.025, 0.14, "#f3f8f7")
        x, i = a + 0.05, 0
        kind = stuff[j % len(stuff)]
        s = {"bottles": 0.095, "cans": 0.085, "boxes": 0.11}.get(kind, 0.1)
        while x < b - s:                                                         # the same drink three or four times, as shops do
            c = GOODS[(i // 4 * 5 + j * 2) % 8]
            top = (gap - 0.1) * {"bottles": 1, "cans": 0.62, "boxes": 0.8}.get(kind, 0.8)
            q = lambda u, v, x=x, top=top, y=y, s=s: (x + u * s, y + 0.025 + v * top, 0.1)
            outline = ((0.1, 0), (0.9, 0), (0.9, 0.62), (0.68, 0.8), (0.68, 1), (0.32, 1), (0.32, 0.8), (0.1, 0.62)) if kind == "bottles" else ((0.08, 0), (0.92, 0), (0.92, 1), (0.08, 1))
            self.add(([q(*uv) for uv in outline], Glow(mix(c, "#ffffff", 0.12))), marks=[([q(0, 0.2), q(1, 0.2), q(1, 0.45), q(0, 0.45)], Glow(mix(c, "#ffffff", 0.66)))], casts=False)
            x, i = x + s, i + 1
    for k in range(doors + 1):
        self.box(a + (w - 0.05) * k / doors, foot, 0, 0.05, h - head - foot, 0.05, color)
    for k in range(doors):
        x0, n = a + w * k / doors, w / doors
        self.box(x0 + n - 0.12, 0.85, -0.04, 0.025, 0.45, 0.04, INK, casts=False)
        for u, t in ((0.22, 0.035), (0.33, 0.014)):
            self.add(([(x0 + n * u, foot + 0.1, 0.02), (x0 + n * u + t, foot + 0.1, 0.02), (x0 + n * u + t + 0.3, h - head - 0.1, 0.02), (x0 + n * u + 0.3, h - head - 0.1, 0.02)], Glow("#fbfffd")), casts=False)


@piece
def steamer(self: Place, w: float = 0.42, h: float = 0.55, d: float = 0.32, title: str = "肉まん", color: str = CORAL) -> None:
    """The hot case of steamed buns next to the till."""
    from vectorframes.places import Glow

    self.box(-w / 2, 0, 0, w, 0.08, d, INK)
    self.add((self.front(-w / 2, 0.08, w / 2, h - 0.12, d - 0.05), Glow("#ffe9bd")))
    for j in range(2):
        y = 0.08 + j * (h - 0.2) / 2
        self.box(-w / 2, y, 0.05, w, 0.012, d - 0.1, STEEL)
        self.cakes(-w / 2 + 0.02, w / 2 - 0.02, y + 0.004, 0.12, "bun", 0.115)
    for x in (-w / 2, w / 2 - 0.02):
        self.box(x, 0.08, 0, 0.02, h - 0.2, d, STEEL)
    self.box(-w / 2, h - 0.12, 0, w, 0.12, d, color, top=light(color), marks=self.write(title, 0, h - 0.1, 0, 0.085, CREAM, wide=w * 0.86))


@piece
def gondola(self: Place, w: float = 2.0, h: float = 1.45, d: float = 0.36, rows: int = 4, stuff: Sequence[str] = ("boxes", "bags", "cups", "bags"), color: str = "#e4e2da", title: str = "", band: str = BUTTER, colors: Sequence[str] = GOODS) -> None:
    """The white shelves of a supermarket, with their strips of prices; title: a small board over them."""
    a, b, foot, t = -w / 2, w / 2, 0.14, 0.03
    self.add((self.front(a, 0, b, h, d), shadow(color, 0.14)))
    for x in (a - t, b):
        self.box(x, 0, 0, t, h, d, color, side=light(color, 0.1))
    self.box(a, 0, 0, w, foot, d, shadow(color, 0.25))
    gap = (h - foot) / rows
    for j in range(rows):
        y, z = foot + j * gap, 0.05 * j
        self.box(a, y - 0.035, z, w, 0.035, d - z, color, top=light(color, 0.4), marks=[(self.front(a, y - 0.03, b, y - 0.006, z), band), *((self.front(x := a + 0.08 + i * 0.27, y - 0.034, x + 0.1, y - 0.002, z), CREAM) for i in range(int(w / 0.27)))])
        self.goods(a + 0.02, b - 0.02, y, gap - 0.06, z + 0.04, stuff[j % len(stuff)], colors)
    self.box(a, h, 0.12, w, 0.03, d - 0.12, color, top=light(color, 0.4))
    if title:
        self.box(-w * 0.24, h + 0.05, d * 0.6, w * 0.48, 0.22, 0.03, band, marks=self.write(title, 0, h + 0.1, d * 0.6, 0.12, INK if band == BUTTER else CREAM, wide=w * 0.42))


@piece
def basket(self: Place, w: float = 0.42, color: str = CORAL, n: int = 1) -> None:
    """A pile of n shopping baskets."""
    for k in range(n):
        y = k * 0.07
        self.add(([(-w * 0.42, y, 0), (w * 0.42, y, 0), (w / 2, y + 0.24, -0.02), (-w / 2, y + 0.24, -0.02)], color), marks=[([(-w * 0.36 + i * 0.07, y + 0.05, 0), (-w * 0.36 + i * 0.07 + 0.03, y + 0.05, 0), (-w * 0.38 + i * 0.074 + 0.03, y + 0.18, 0), (-w * 0.38 + i * 0.074, y + 0.18, 0)], shadow(color, 0.4)) for i in range(5)])
        self.add((self.lay(-w / 2, -0.02, w / 2, 0.28, y + 0.2), shadow(color, 0.35)))
        self.box(-w / 2 - 0.01, y + 0.22, -0.035, w + 0.02, 0.03, 0.025, light(color, 0.2))


__all__ = ["cup_mark", "flower", "star"]
