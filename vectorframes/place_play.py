"""The things of who plays and who studies: consoles, arcade machines, computers, school desks, the toys of a park. Pieces for a `Place` like those of place_rooms.py (`p.arcade(...)`, `p.school_desk(...)`)."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

from vectorframes.colour import mix, shadow
from vectorframes.place_rooms import BUTTER, CORAL, CREAM, DARK, GOODS, INK, PALE, STEEL, TEAL, WHITE, light, method, piece
from vectorframes.place_shops import star
from vectorframes.place_streets import ring
from vectorframes.place_work import bar

if TYPE_CHECKING:
    from vectorframes.places import Face, Place

LILAC, INDIGO, LEAF = "#9a86b8", "#4a679f", "#8fb35c"


# ----------------------------------------------------------------------------- games
@method
def game(self: Place, x0: float, y0: float, x1: float, y1: float, z: float, kind: str = "hills") -> list[Face]:
    """Marks: an invented game on a screen. kind: "hills" (somebody who jumps from block to block), "space" (ships), "race" (a road at sunset), "blocks" (pieces that fall)."""
    from vectorframes.places import Glow

    w, h = x1 - x0, y1 - y0
    f = lambda a, b, c, d, k: (self.front(x0 + a * w, y0 + b * h, x0 + c * w, y0 + d * h, z), Glow(k))
    q = lambda k, *ps: ([(x0 + u * w, y0 + v * h, z) for u, v in ps], Glow(k))
    o = lambda u, v, r, k, n=16: (ring(x0 + u * w, y0 + v * h, z, r * h, n), Glow(k))
    if kind == "space":
        out = [f(0, 0, 1, 1, "#3a3f74"), *(o((i * 37 % 97) / 97, (i * 53 % 89) / 89, 0.008 + 0.006 * (i % 3), "#fbf0d8", 6) for i in range(26)), o(0.8, 0.76, 0.15, "#e98f7a"), q("#f3c3a0", (0.6, 0.72), (1.0, 0.8), (1.0, 0.83), (0.6, 0.75))]
        out += [q("#8fd3c4", (u - 0.05, v), (u, v + 0.07), (u + 0.05, v), (u + 0.02, v - 0.05), (u - 0.02, v - 0.05)) for u, v in ((0.2, 0.72), (0.36, 0.8), (0.52, 0.7), (0.28, 0.56), (0.44, 0.58))]
        return [*out, q("#fbf0d8", (0.42, 0.12), (0.5, 0.3), (0.58, 0.12), (0.5, 0.16)), q("#e0705a", (0.47, 0.12), (0.5, 0.04), (0.53, 0.12)), f(0.49, 0.34, 0.51, 0.44, "#ffd98c"), f(0.05, 0.9, 0.3, 0.94, "#f0d27a")]
    if kind == "race":
        out = [f(0, 0, 1, 1, "#f3b08c"), o(0.5, 0.6, 0.2, "#ffe19a"), q("#9a86b8", (0, 0.5), (0.2, 0.68), (0.36, 0.55), (0.6, 0.7), (0.82, 0.54), (1, 0.62), (1, 0.45), (0, 0.45)), f(0, 0, 1, 0.48, "#7fae8a"), q("#6d7796", (0.1, 0), (0.46, 0.48), (0.54, 0.48), (0.9, 0))]
        out += [q("#fbf0d8", (0.49, y), (0.51, y), (0.5 + 0.012 * (1.6 - 2 * y), y + 0.09 - 0.1 * y), (0.5 - 0.012 * (1.6 - 2 * y), y + 0.09 - 0.1 * y)) for y in (0.02, 0.17, 0.3)]
        return [*out, q("#e0705a", (0.3, 0.06), (0.48, 0.06), (0.47, 0.16), (0.44, 0.23), (0.34, 0.23), (0.31, 0.16)), q("#8fc1d6", (0.345, 0.165), (0.435, 0.165), (0.425, 0.21), (0.355, 0.21)), f(0.72, 0.88, 0.95, 0.93, "#e0705a")]
    if kind == "blocks":
        out, n = [f(0, 0, 1, 1, "#4a5a8f"), f(0.25, 0, 0.75, 1, "#33406e")], 8
        cells = [(0, 0, 0), (1, 0, 0), (2, 0, 1), (3, 0, 1), (5, 0, 2), (6, 0, 2), (7, 0, 3), (0, 1, 0), (2, 1, 1), (3, 1, 1), (6, 1, 2), (7, 1, 3), (7, 2, 3), (6, 2, 2), (3, 6, 4), (4, 6, 4), (4, 7, 4), (5, 7, 4)]
        s, t = 0.5 / n, 0.5 / n * w / h
        return [*out, *(f(0.25 + i * s + 0.004, j * t + 0.006, 0.25 + (i + 1) * s - 0.004, (j + 1) * t - 0.006, ("#e0705a", "#efc46c", "#6fb3a6", "#b49ad0", "#8fc1d6")[c]) for i, j, c in cells), *(f(0.81, 0.8 - 0.16 * k, 0.94, 0.87 - 0.16 * k, ("#efc46c", "#e0705a", "#8fd3c4")[k]) for k in range(3))]
    out = [f(0, 0, 1, 1, "#8fcbe0"), o(0.22, 0.8, 0.07, "#fdf6e6"), o(0.29, 0.82, 0.09, "#fdf6e6"), o(0.36, 0.8, 0.06, "#fdf6e6"), q("#a9d39a", (0, 0.2), (0, 0.4), (0.18, 0.55), (0.4, 0.34), (0.62, 0.56), (0.85, 0.36), (1, 0.46), (1, 0.2)), f(0, 0, 0.62, 0.2, "#c98a5e"), f(0, 0.15, 0.62, 0.21, "#7fb35c"), f(0.76, 0, 1, 0.2, "#c98a5e"), f(0.76, 0.15, 1, 0.21, "#7fb35c")]
    out += [f(0.42 + 0.085 * k, 0.5, 0.5 + 0.085 * k, 0.61, "#efc46c" if k != 1 else "#e98f5a") for k in range(3)] + [o(0.84, 0.36, 0.04, "#ffd98c"), o(0.92, 0.36, 0.04, "#ffd98c")]
    return [*out, f(0.27, 0.29, 0.33, 0.4, "#e0705a"), o(0.3, 0.45, 0.065, "#f6cda4"), q("#4a679f", (0.255, 0.46), (0.345, 0.46), (0.335, 0.53), (0.265, 0.53)), *(o(0.07 + 0.06 * k, 0.91, 0.028, "#e0705a", 10) for k in range(3))]


@piece
def television(self: Place, w: float = 1.1, h: float = 0.64, kind: str = "hills", stand: float = 0.05, on: bool = True) -> None:
    """A large flat television with a game on it."""
    self.box(-w / 2, stand, 0, w, h, 0.05, INK, side="#3b3a52", marks=self.game(-w / 2 + 0.025, stand + 0.03, w / 2 - 0.025, stand + h - 0.025, 0, kind) if on else [(self.front(-w / 2 + 0.025, stand + 0.03, w / 2 - 0.025, stand + h - 0.025, 0), "#5b6584")])
    if stand > 0.02:
        for x in (-w * 0.3, w * 0.3):
            self.box(x - 0.06, 0, -0.04, 0.12, stand, 0.14, INK)


@piece
def arcade(self: Place, color: str = INDIGO, trim: str = CORAL, kind: str = "space", name: str = "GAME", h: float = 1.75, w: float = 0.72) -> None:
    """An arcade machine of the old kind, with its marquee that shines."""
    from vectorframes.places import Glow

    a, b, k = -w / 2, w / 2, h / 1.75
    side = [(0.0, 0.0), (0.0, 0.82), (-0.1, 0.9), (0.12, 1.0), (0.22, 1.42), (0.05, 1.5), (0.05, 1.75), (0.7, 1.75), (0.7, 0.0)]
    for x in (a, b):
        self.add(([(x, y * k, z) for z, y in side], color), marks=[([(x, y * k, z) for z, y in ((0.0, 0.2), (0.0, 0.42), (0.7, 1.1), (0.7, 0.88))], trim)])
    self.add((self.front(a, 0, b, 0.82 * k, 0), shadow(color, 0.12)), marks=[(self.front(a, 0, b, 0.08, 0), INK), (self.front(-0.16, 0.2 * k, 0.16, 0.6 * k, 0), INK), *((self.front(x - 0.04, 0.42 * k, x + 0.04, 0.52 * k, 0), Glow(CORAL)) for x in (-0.07, 0.07))])
    self.add(([(a, 0.82 * k, 0), (b, 0.82 * k, 0), (b, 0.9 * k, -0.1), (a, 0.9 * k, -0.1)], INK))
    self.add(([(a, 0.9 * k, -0.1), (b, 0.9 * k, -0.1), (b, 1.0 * k, 0.12), (a, 1.0 * k, 0.12)], light(color, 0.2)))
    at = lambda u, v: (a + u * w, (1.0 + 0.42 * v) * k, 0.12 + 0.1 * v)           # the screen leans back
    flat = self.game(0, 0, 1, 1, 0, kind)
    self.add(([at(0, 0), at(1, 0), at(1, 1), at(0, 1)], INK), marks=[([at(0.08 + 0.84 * x, 0.08 + 0.86 * y) for x, y, _ in q], c) for q, c in flat])
    self.box(a, 1.5 * k, 0.05, w, 0.25 * k, 0.64, color, top=light(color), marks=[(self.front(a + 0.03, 1.525 * k, b - 0.03, 1.725 * k, 0.05), Glow(mix(trim, "#ffe0a8", 0.35))), *self.write(name, 0, 1.56 * k, 0.05, 0.13 * k, Glow(CREAM), wide=w * 0.8)])
    self.box(-0.17, 0.95 * k, -0.02, 0.016, 0.09, 0.016, STEEL)
    self.add((ring(-0.162, 1.06 * k, -0.02, 0.028, 12), CORAL))
    for i, c in enumerate((BUTTER, TEAL, CORAL)):
        self.drum(0.03 + i * 0.09, 0.955 * k, -0.02 + 0.02 * (i % 2), 0.026, 0.02, c, n=10)


@piece
def gaming_chair(self: Place, color: str = CORAL, dark: str = INK) -> None:
    """The chair of who plays, seen from behind when turn=180."""
    self.drum(0, 0.05, 0.25, 0.28, 0.04, dark, r2=0.08, n=5)
    self.box(-0.03, 0.08, 0.22, 0.06, 0.34, 0.06, STEEL)
    self.box(-0.27, 0.42, 0, 0.54, 0.1, 0.5, dark, top=light(color, 0.1), marks=[(self.front(-0.27, 0.45, 0.27, 0.49, 0), color)])
    back = [(-0.24, 0.5), (0.24, 0.5), (0.29, 0.92), (0.2, 1.05), (0.17, 1.3), (-0.17, 1.3), (-0.2, 1.05), (-0.29, 0.92)]
    for z, c in ((0.46, dark), (0.54, shadow(dark, 0.1))):
        self.add(([(x, y, z) for x, y in back], c), marks=[([(s * 0.12, 0.5, z), (s * 0.24, 0.5, z), (s * 0.28, 0.92, z), (s * 0.17, 1.02, z)], color) for s in (-1, 1)] + [(self.front(-0.1, 1.08, 0.1, 1.2, z), color)])
    for s in (-1, 1):
        self.box(s * 0.31 - 0.035, 0.66, 0.08, 0.07, 0.04, 0.3, dark)
        self.box(s * 0.31 - 0.015, 0.46, 0.2, 0.03, 0.2, 0.05, dark)


@piece
def computer(self: Place, color: str = INK, h: float = 0.46, w: float = 0.22, d: float = 0.42) -> None:
    """A tower with its fans that shine through the glass."""
    from vectorframes.places import Glow

    self.box(-w / 2, 0, 0, w, h, d, color, side=light(color, 0.08), top=light(color, 0.15), marks=[m for k, c in enumerate(("#8fd3c4", "#b49ad0", "#f3a0b4")) for m in ((ring(0, h * (0.2 + 0.3 * k), 0, w * 0.36, 18), Glow(c)), (ring(0, h * (0.2 + 0.3 * k), 0, w * 0.27, 18), shadow(color, 0.1)), (ring(0, h * (0.2 + 0.3 * k), 0, w * 0.08, 10), Glow(c)))])


@piece
def console(self: Place, color: str = CREAM, pad: str = CORAL) -> None:
    """A small console with its pad in front."""
    self.box(-0.17, 0, 0.12, 0.34, 0.07, 0.22, color, side=shadow(color, 0.12), top=light(color, 0.4), marks=[(self.front(-0.14, 0.02, 0.03, 0.03, 0.12), INK), (self.front(0.09, 0.02, 0.13, 0.04, 0.12), CORAL)])
    self.box(-0.09, 0, -0.04, 0.18, 0.035, 0.09, pad, top=light(pad, 0.15))


@piece
def toys(self: Place, a: float = -0.4, b: float = 0.4, h: float = 0.18, colors: Sequence[str] = (CORAL, TEAL, BUTTER, LILAC, LEAF)) -> None:
    """A row of small toys on a shelf: a robot, a slime, a rocket, a star. From x a to x b."""
    n, i = max(1, int((b - a) / (h * 0.95))), 0
    for i in range(n):
        x, c, k = a + (b - a) * (i + 0.5) / n, colors[i % len(colors)], i % 4
        q = lambda *ps, x=x: [(x + u * h, v * h, 0.0) for u, v in ps]
        dot = lambda u, v, r, x=x, z=0.0: ring(x + u * h, v * h, z, r * h, 10)
        if k == 0:
            self.add((q((-0.22, 0.05), (0.22, 0.05), (0.22, 0.5), (-0.22, 0.5)), c), (q((-0.17, 0.55), (0.17, 0.55), (0.17, 0.9), (-0.17, 0.9)), light(c, 0.2)), (q((-0.34, 0.15), (-0.25, 0.15), (-0.25, 0.48), (-0.34, 0.48)), STEEL), (q((0.25, 0.15), (0.34, 0.15), (0.34, 0.48), (0.25, 0.48)), STEEL), (q((-0.17, 0), (-0.05, 0), (-0.05, 0.06), (-0.17, 0.06)), INK), (q((0.05, 0), (0.17, 0), (0.17, 0.06), (0.05, 0.06)), INK), (dot(-0.07, 0.73, 0.04), INK), (dot(0.07, 0.73, 0.04), INK))
        elif k == 1:
            self.add(([(x + math.cos(math.pi * j / 10) * h * 0.36, math.sin(math.pi * j / 10) * h * 0.62, 0) for j in range(11)], c), (dot(-0.1, 0.27, 0.045), INK), (dot(0.1, 0.27, 0.045), INK), (q((-0.2, 0.42), (-0.12, 0.5), (-0.08, 0.47), (-0.17, 0.39)), light(c, 0.6)))
        elif k == 2:
            self.add((q((-0.15, 0.12), (0.15, 0.12), (0.17, 0.55), (0, 1.0), (-0.17, 0.55)), CREAM), (q((-0.1, 0.75), (0.1, 0.75), (0, 1.0)), c), (q((-0.15, 0.1), (-0.3, 0.0), (-0.16, 0.38)), c), (q((0.15, 0.1), (0.3, 0.0), (0.16, 0.38)), c), (dot(0, 0.52, 0.08), TEAL))
        else:
            self.add((q((-0.12, 0), (0.12, 0), (0.08, 0.16), (-0.08, 0.16)), DARK), (star(x, h * 0.52, 0, h * 0.42), BUTTER))


@piece
def beanbag(self: Place, color: str = TEAL, r: float = 0.42) -> None:
    self.drum(0, 0, r, r * 0.9, r * 0.36, color, r2=r, n=18, casts=True)
    self.drum(0, r * 0.36, r, r, r * 0.42, light(color, 0.08), top=light(color, 0.2), r2=r * 0.55, n=18)


@piece
def neon(self: Place, text: str = "GAME", size: float = 0.3, color: str = "#f3a0b4", wide: float | None = None) -> None:
    """A word of light on a wall: it always shines. y: its base."""
    from vectorframes.places import Glow

    self.add(*self.write(text, 0.015, -0.015, -0.004, size, shadow(color, 0.45), wide=wide), casts=False)
    self.add(*self.write(text, 0, 0, -0.02, size, Glow(light(color, 0.25)), wide=wide), casts=False)


@piece
def rack(self: Place, h: float = 2.1, w: float = 0.7, d: float = 0.9, color: str = "#4b5270", rows: int = 11) -> None:
    """A cabinet of servers: rows of machines with their small lights."""
    from vectorframes.places import Glow

    r, marks = self.r, []
    a, b, step = -w / 2 + 0.05, w / 2 - 0.05, (h - 0.24) / rows
    marks.append((self.front(a, 0.1, b, h - 0.1, 0), "#363c58"))
    for j in range(rows):
        y = 0.12 + j * step
        tall = step - 0.03
        marks.append((self.front(a + 0.02, y, b - 0.02, y + tall, 0), ("#5f6a8c", "#6b7698", "#565f80")[j * 7 % 3]))
        if j * 5 % 4 == 0:
            marks += [(self.front(a + 0.05 + k * 0.05, y + tall * 0.2, a + 0.08 + k * 0.05, y + tall * 0.8, 0), "#454c6a") for k in range(7)]
        else:
            marks += [(self.front(a + 0.05, y + tall * (0.25 + 0.3 * k), b - 0.22, y + tall * (0.36 + 0.3 * k), 0), "#454c6a") for k in range(2)]
        marks += [(self.front(b - 0.17 + k * 0.045, y + tall * 0.35, b - 0.145 + k * 0.045, y + tall * 0.68, 0), Glow(r.choice(("#8df0b4", "#8df0b4", "#8fd8f0", "#ffd58a", "#ff9a80")))) for k in range(3) if r.random() < 0.85]
    self.box(-w / 2, 0, 0, w, h, d, color, side=shadow(color, 0.1), top=light(color, 0.2), marks=marks)


# ----------------------------------------------------------------------------- school
@piece
def school_desk(self: Place, chair: bool = True, away: bool = True, stuff: int = 0, color: str = "#dcae78") -> None:
    """The desk of a pupil with its chair: away=True looks at the board, away from us, so the chair is on our side. stuff: 1 a book, 2 a book and a pencil case."""
    metal = "#9aa8b5"
    z = 0.42 if away and chair else 0.0
    for x in (-0.29, 0.265):
        for q in (z + 0.03, z + 0.36):
            self.box(x, 0, q, 0.025, 0.66, 0.025, metal)
    self.box(-0.3, 0.52, z + 0.02, 0.6, 0.12, 0.37, "#b9c3cc", side="#a9b5bf")
    self.box(-0.32, 0.66, z, 0.64, 0.03, 0.43, color, side=shadow(color, 0.15), top=light(color, 0.2))
    if stuff:
        c = GOODS[stuff * 3 % 5]
        self.box(-0.17, 0.69, z + 0.1, 0.22, 0.025, 0.28, c, top=light(c, 0.1))
        if stuff > 1:
            self.box(0.11, 0.69, z + 0.12, 0.08, 0.04, 0.2, INDIGO, top=light(INDIGO))
    if chair:
        with self.at(0, 0.36 if away else 0.9, turn=180 if away else 0):
            for x in (-0.18, 0.155):
                self.box(x, 0, 0, 0.025, 0.4, 0.025, metal)
                self.box(x, 0, 0.33, 0.025, 0.74, 0.025, metal)
            self.box(-0.19, 0.4, 0, 0.38, 0.025, 0.36, color, top=light(color, 0.2))
            self.box(-0.19, 0.58, 0.33, 0.38, 0.17, 0.025, color, top=light(color, 0.2))


@piece
def blackboard(self: Place, w: float = 3.6, h: float = 1.2, lines: Sequence[str] = ("おはよう", "一二三"), day: str = "十二月", color: str = "#4f7a68") -> None:
    """The green board of a classroom, with chalk. lines: what is written, large; day: small, on the right. y: its lower edge."""
    a, b = -w / 2, w / 2
    marks = [(self.front(a + 0.04, 0.05, b - 0.04, h - 0.04, 0), color), *((self.wobble(self.front(x := self.r.uniform(a + 0.1, b - 0.9), y := self.r.uniform(0.12, h - 0.25), x + self.r.uniform(0.4, 0.8), y + self.r.uniform(0.05, 0.12), 0), 0.02), light(color, 0.07)) for _ in range(9))]
    s = (h - 0.3) / len(lines) * 0.72
    for i, line in enumerate(lines):
        marks += self.write(line, a + 0.25, h - 0.16 - (i + 1) * (h - 0.3) / len(lines) * 0.92, 0, s, "#f3f1e6", align="left", wide=w * 0.55)
    marks += self.write(day, b - 0.2, h - 0.14, 0, 0.15, "#f7dc96", down=True)
    x, y = w * 0.24, h * 0.42
    marks += [(self.front(b - 0.42, 0.12, b - 0.405, h - 0.12, 0), light(color, 0.4)), (ring(x, y, 0, 0.17, 20), "#f3c9a0"), (ring(x, y, 0, 0.145, 20), color), *(bar((x + math.cos(t) * 0.21, y + math.sin(t) * 0.21), (x + math.cos(t) * 0.28, y + math.sin(t) * 0.28), 0, 0.022, "#f3c9a0") for t in (math.tau * k / 8 for k in range(8)))]
    self.box(a, 0, 0, w, h, 0.05, "#c98f62", top="#e0bd8c", marks=marks)
    self.box(a + 0.1, -0.03, -0.09, w - 0.2, 0.035, 0.1, PALE, top=light(PALE, 0.4))
    for i, c in enumerate((WHITE, "#f3c9a0", "#f7dc96")):
        self.box(a + 0.5 + i * 0.14, 0.005, -0.06, 0.09, 0.018, 0.018, c, casts=False)
    self.box(b - 0.8, 0.005, -0.08, 0.2, 0.05, 0.07, INDIGO, top=light(INDIGO))


@piece
def shoe_lockers(self: Place, w: float = 2.4, h: float = 1.5, d: float = 0.36, color: str = "#d9ac78", rows: int = 5) -> None:
    """The open boxes where the shoes of a school wait."""
    n = round(w / 0.3)
    marks: list[Face] = []
    for i in range(n):
        for j in range(rows):
            x0, y0 = -w / 2 + 0.02 + i * (w - 0.02) / n, 0.1 + j * (h - 0.12) / rows
            x1, y1 = x0 + (w - 0.02) / n - 0.02, y0 + (h - 0.12) / rows - 0.03
            marks.append((self.front(x0, y0, x1, y1, 0), shadow(color, 0.42)))
            if self.r.random() < 0.72:
                c, m = self.r.choice((WHITE, CORAL, INDIGO, BUTTER, TEAL)), (x0 + x1) / 2
                marks += [([(x, y0, 0), (x + 0.09, y0, 0), (x + 0.085, y0 + 0.07, 0), (x + 0.045, y0 + 0.1, 0), (x + 0.005, y0 + 0.07, 0)], c) for x in (m - 0.1, m + 0.01)]
    self.box(-w / 2, 0, 0, w, h, d, color, side=shadow(color, 0.12), top=light(color, 0.3), marks=marks)


# ----------------------------------------------------------------------------- a park
@piece
def swing(self: Place, w: float = 2.6, h: float = 2.1, color: str = CORAL, seats: int = 2) -> None:
    for x in (-w / 2, w / 2):
        for z in (-0.55, 0.55):
            self.add(([(x - 0.035, 0, z), (x + 0.035, 0, z), (x + 0.035, h, 0), (x - 0.035, h, 0)], color))
        self.box(x - 0.03, h * 0.45, -0.3, 0.06, 0.05, 0.6, color)
    self.box(-w / 2 - 0.08, h, -0.04, w + 0.16, 0.08, 0.08, color, top=light(color, 0.3))
    for i in range(seats):
        x = -w / 2 + w * (i + 0.5) / seats
        for s in (-0.21, 0.2):
            self.box(x + s, 0.45, 0, 0.014, h - 0.45, 0.014, "#6d7796")
        self.box(x - 0.24, 0.42, -0.11, 0.48, 0.04, 0.22, BUTTER, top=light(BUTTER, 0.3))


@piece
def slide(self: Place, h: float = 1.6, color: str = BUTTER, frame: str = TEAL) -> None:
    """A slide from the side: its ladder on the left, and it goes down to the right."""
    for z in (0.0, 0.56):
        for x in (-0.5, 0.0):
            self.box(x - 0.03, 0, z, 0.06, h + 0.62, 0.06, frame)
        self.box(-0.5, h + 0.56, z, 0.5, 0.06, 0.06, frame)
        self.add(([(-0.95, 0, z), (-0.88, 0, z), (-0.47, h, z), (-0.54, h, z)], frame))
        self.add(([(0, h - 0.03, z), (1.75, 0.27, z), (2.15, 0.22, z), (2.15, 0.36, z), (1.8, 0.45, z), (0, h + 0.18, z)], color))
    for k in range(1, 6):
        x = -0.92 + 0.42 * k / 6
        self.box(x, h * k / 6, 0.0, 0.07, 0.035, 0.6, light(frame, 0.2))
    self.box(-0.5, h - 0.04, 0, 0.5, 0.05, 0.6, light(frame, 0.2), top=light(frame, 0.4))
    self.add(([(0, h, 0.03), (1.75, 0.3, 0.03), (1.75, 0.3, 0.56), (0, h, 0.56)], light(color, 0.35)), ([(1.75, 0.3, 0.03), (2.15, 0.25, 0.03), (2.15, 0.25, 0.56), (1.75, 0.3, 0.56)], light(color, 0.45)))


@piece
def spring_horse(self: Place, color: str = "#b9866a") -> None:
    """A toy on a spring, from the side."""
    q = lambda *ps: [(x, y, 0.0) for x, y in ps]
    self.drum(0, 0, 0, 0.2, 0.04, STEEL, n=12)
    self.add(*(bar((-0.09 if k % 2 else 0.09, 0.05 + k * 0.06), (0.09 if k % 2 else -0.09, 0.11 + k * 0.06), 0, 0.03, INK) for k in range(5)))
    self.add((q((-0.42, 0.42), (-0.3, 0.34), (0.3, 0.34), (0.38, 0.5), (0.34, 0.62), (-0.18, 0.6), (-0.22, 0.86), (-0.32, 0.98), (-0.56, 0.82), (-0.54, 0.74), (-0.4, 0.74)), color), marks=[(q((-0.24, 0.62), (-0.16, 0.6), (-0.2, 0.9), (-0.3, 1.0), (-0.32, 0.92)), CREAM), (ring(-0.4, 0.84, 0, 0.022, 10), INK), (q((-0.1, 0.62), (0.2, 0.62), (0.16, 0.48), (-0.06, 0.48)), CORAL)])

