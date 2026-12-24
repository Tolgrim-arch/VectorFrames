"""The brows of the ShapeGuys: eleven shapes, each with a character of its own. The feeling says where a brow goes; the shape says who has it.

A shape is drawn along the line that goes over each eye and has habits: how high it rests, how it leans, how much it moves. They are small, so that any feeling is
still read with any shape. A new one is a row of `BROWS` and, if it is not a line, a function of `_FILLED`. Everything is measured in eye radii.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, replace

from vectorframes.shapeguys_face import Eye, brow_height


@dataclass(frozen=True)
class Brow:
    says: str                # the character that it gives
    thick: float = 0.4
    wide: float = 0.84       # half its length
    cap: str = "round"
    rest: float = 0.0        # how much higher it is than the feeling says
    slant: float = 0.0       # degrees more towards the nose: positive is severe, negative is sweet
    bend: float = 0.0        # more arched
    read: float = 0.078      # how far its colour is from what is under it (OKLab): thin ones need more
    agile: float = 1.0       # how much it moves: light ones exaggerate, heavy ones hardly go


BROWS: dict[str, Brow] = {
    "round": Brow("friendly, says things as they are"),
    "thick": Brow("stubborn, strong, of few words", 0.84, 0.9, "butt", rest=0.06, slant=3, bend=-0.16, agile=0.85),
    "thin": Brow("fine, polite, a little distant", 0.19, 0.98, rest=0.08, bend=0.14, agile=1.15, read=0.12),
    "bushy": Brow("old, wise or grumpy, with a good heart", 0.78, 1.0, rest=0.08, bend=-0.02, agile=0.85),
    "pointed": Brow("bold, a hero or a rogue", 0.66, 1.06, rest=0.06, slant=6, bend=0.16, agile=1.1),
    "angular": Brow("sharp, cunning, always with a plan", 0.44, 1.02, rest=0.02, slant=5, agile=1.05, read=0.09),
    "arched": Brow("vain, dramatic, a diva", 0.34, 1.02, rest=0.18, slant=-3, bend=0.85, agile=1.15, read=0.1),
    "short": Brow("innocent, small, everything is new", 0.54, 0.2, rest=0.14, agile=1.3),
    "wavy": Brow("nervous, absent-minded, a genius", 0.25, 0.96, rest=0.12, slant=-2, agile=1.15, read=0.11),
    "split": Brow("tough, has lived, cool", 0.54, 0.96, "butt", rest=0.02, slant=2, bend=-0.06, read=0.09),
    "joined": Brow("rough and simple, one brow for two eyes", 0.56, 0.94, rest=0.04, slant=2, agile=0.85),
}


def own_way(e: Eye, b: Brow) -> Eye:
    """The same feeling, as this brow does it."""
    return replace(e, brow=b.rest + b.agile * e.brow, slant=b.slant + e.slant, bend=max(-0.1, b.bend + e.bend))


class _Line:
    """The line of a brow. v goes from 0, its outer end, to 1, next to the nose."""

    def __init__(self, e: Eye, r: float, mirrored: bool, wide: float) -> None:
        a = math.radians(-e.slant if mirrored else e.slant)
        self.c, self.s, self.y, self.w, self.side = math.cos(a), math.sin(a), brow_height(e, r), r * wide, -1 if mirrored else 1
        self.arch, self.r = r * 0.84 * e.bend, r

    def at(self, v: float, up: float = 0.0, along: float = 0.0) -> tuple[float, float]:
        """The point `up` px over the line and `along` px towards the nose."""
        x, y = self.side * (self.w * (2 * v - 1) + along), -self.arch * 2 * v * (1 - v) - up
        return x * self.c - y * self.s, self.y + x * self.s + y * self.c

    def bow(self, a: float = 0.0, z: float = 1.0, start: str = "M") -> str:
        """The piece from a to z as a curve."""
        p, q, m = self.at(a), self.at(z), self.at((a + z) / 2)
        return f"{start}{p[0]:.1f} {p[1]:.1f}Q{2 * m[0] - (p[0] + q[0]) / 2:.1f} {2 * m[1] - (p[1] + q[1]) / 2:.1f} {q[0]:.1f} {q[1]:.1f}"


def _sharp(points: list[tuple[float, float]]) -> str:
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "Z"


def _soft(points: list[tuple[float, float]]) -> str:
    """Round everywhere but at the first point, which is a tip."""
    p, rest = points[0], points[1:]
    out = f"M{p[0]:.1f} {p[1]:.1f}"
    for k, q in enumerate(rest):
        end = p if k == len(rest) - 1 else ((q[0] + rest[k + 1][0]) / 2, (q[1] + rest[k + 1][1]) / 2)
        out += f"Q{q[0]:.1f} {q[1]:.1f} {end[0]:.1f} {end[1]:.1f}"
    return out + "Z"


def _bushy(l: _Line, h: float, sway: float) -> str:
    """Tufts of uneven hair, that lean outwards and swing with the head."""
    top = ((0.02, 0.22, 0.6), (0.2, 0.34, 0.44), (0.38, 0.46, 0.54), (0.56, 0.46, 0.38), (0.72, 0.5, 0.48), (0.88, 0.36, 0.34))      # where, how tall is the body there, how long is the hair
    low = ((0.84, 0.42, 0.32), (0.62, 0.5, 0.24), (0.4, 0.44, 0.34), (0.18, 0.28, 0.3))
    k, sway = l.r, sway * l.side                                               # both brows are blown to the same side of the screen
    pts = [l.at(-0.1, h * 0.1, along=-0.1 * k + sway * k * 0.3)]
    for v, tall, hair in top:
        pts += [l.at(v + 0.05, h * tall * 1.5), l.at(v + 0.08, h * tall * 1.5 + hair * k * 0.62, along=(-0.16 + sway) * k * hair * 2)]
    pts += [l.at(0.97, h * 0.55), l.at(1.0, h * 0.1), l.at(0.95, -h * 0.5)]
    for v, tall, hair in low:
        pts += [l.at(v + 0.06, -h * tall), l.at(v, -h * tall - hair * k * 0.3, along=-0.1 * k + sway * k * 0.12)]
    return _sharp(pts)


def _pointed(l: _Line, h: float, sway: float) -> str:
    return _soft([l.at(-0.04, -h * 0.2), l.at(0.3, h * 0.55), l.at(0.7, h * 1.2), l.at(0.92, h * 1.25), l.at(1.0, 0), l.at(0.92, -h * 1.05), l.at(0.7, -h * 0.75), l.at(0.3, -h * 0.2)])


def _arched(l: _Line, h: float, sway: float) -> str:
    return _soft([l.at(-0.03, -h * 0.5), l.at(0.2, h * 0.75), l.at(0.5, h * 1.25), l.at(0.86, h * 1.2), l.at(1.05, h * 0.2), l.at(0.9, -h), l.at(0.55, -h * 0.55), l.at(0.2, -h * 0.35)])


def _angular(l: _Line, h: float, sway: float) -> str:
    peak = l.r * 0.4
    return _sharp([l.at(-0.03, -h * 0.9), l.at(0.32, peak + h * 0.85), l.at(1.0, h), l.at(1.03, -h), l.at(0.36, peak - h * 0.95)])


_FILLED: dict[str, Callable[[_Line, float, float], str]] = {"bushy": _bushy, "pointed": _pointed, "arched": _arched, "angular": _angular}


def filled(name: str) -> bool:
    return name in _FILLED


def brow(name: str, e: Eye, r: float, mirrored: bool, sway: float = 0.0) -> str:
    """Its path around the middle of the eye: an outline to fill, if `filled(name)`, or a line as thick as `BROWS[name].thick`. sway: -1 (left of the screen) to 1, where the hair goes."""
    b = BROWS[name]
    l = _Line(own_way(e, b), r, mirrored, b.wide)
    if name in _FILLED:
        return _FILLED[name](l, r * b.thick / 2, sway)
    if name == "split":
        return l.bow(0, 0.24) + l.bow(0.39, 1)
    if name == "wavy":
        out, p = "", l.at(0)
        for k in range(4):
            c, q = l.at((k + 0.5) / 4, r * 0.42 * (-1) ** k), l.at((k + 1) / 4)
            out += f"Q{c[0]:.1f} {c[1]:.1f} {q[0]:.1f} {q[1]:.1f}"
        return f"M{p[0]:.1f} {p[1]:.1f}{out}"
    return l.bow()


def joined(left: Eye, right: Eye, r: float, xs: tuple[float, float]) -> str:
    """One brow over both eyes, which are at `xs`: its two halves do what each eye says, and dip between them."""
    b, rows = BROWS["joined"], []
    for e, x, m in ((left, xs[0], False), (right, xs[1], True)):
        l = _Line(own_way(e, b), r, m, b.wide)
        rows.append([(px + x, py) for px, py in (l.at(0), l.at(0.5, l.arch * 0.5), l.at(0.86))])
    (a, p, q), (z, u, v) = rows
    n = lambda c: f"{c[0]:.1f} {c[1]:.1f}"
    dip = (q[0] + v[0]) / 2, (q[1] + v[1]) / 2 + r * 0.12
    return f"M{n(a)}Q{n(p)} {n(q)}Q{n(dip)} {n(v)}Q{n(u)} {n(z)}"
