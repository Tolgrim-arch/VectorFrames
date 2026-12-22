"""Lines drawn by a hand: underlines, circles around a word, arrows, crosses, markers, bursts. They grow as if somebody drew them now, with the pressure of a brush.

    mark(title, "circle", at=s.T("gratis"), color=RED)                    # around whatever it is, by its real size
    arrow("a", (200, 1300), (620, 980), at=1.2, bend=0.3)
    ink("wave", "M0 0C80 -60 160 60 240 0", at=0.4, dur=0.5, width=14, x=300, y=800)

`boil` redraws the line that many times per second (0 = still): with 6 to 8 it is alive during the whole scene. Marks are drawn on top: add them after what they mark.
"""

from __future__ import annotations

import bisect
import itertools
import math
import random
from typing import Any

from vectorframes import pathmath
from vectorframes.animation import Anim, Key, _noise1
from vectorframes.easing import resolve
from vectorframes.elements import Element, Group, Outline, Path
from vectorframes.pathmath import Point
from vectorframes.shaders import Blend

STEP = 13.0                                                                    # px between two points of a line


def _resampled(d: str) -> list[list[tuple[float, float, float]]]:
    """Each subpath as points at equal distances: x, y and how far along it is."""
    out = []
    for sub in pathmath.flatten(d):
        far = [0.0, *itertools.accumulate(math.dist(a, b) for a, b in itertools.pairwise(sub))]
        n = max(4, math.ceil(far[-1] / STEP))
        row = []
        for k in range(n + 1):
            want = far[-1] * k / n
            i = min(len(sub) - 2, max(0, bisect.bisect_right(far, want) - 1))
            seg = far[i + 1] - far[i]
            u = (want - far[i]) / seg if seg else 0.0
            row.append((sub[i][0] + (sub[i + 1][0] - sub[i][0]) * u, sub[i][1] + (sub[i + 1][1] - sub[i][1]) * u, want))
        out.append(row)
    return out


def ink(id: str, d: str, at: float = 0.0, dur: float = 0.5, *, width: float = 12, color: Any = "#e4452f", taper: float = 0.75, wobble: float = 3.0, boil: float = 0, ease: Any = "in_out", leave: float | None = None,
        seed: int = 1, **kw: Any) -> Path:
    """Any path as a brush line that draws itself. taper: how much thinner its ends are (0 marker, 1 brush). wobble: px that the hand is wrong. leave: when it starts to be erased from its beginning."""
    rows, f = _resampled(d), resolve(ease)
    total = sum(r[-1][2] for r in rows) or 1.0

    def draw(t: float) -> str:
        u = f(max(0.0, min(1.0, (t - at) / dur))) if dur > 0 else float(t >= at)
        gone = f(max(0.0, min(1.0, (t - leave) / (dur * 0.7)))) if leave is not None else 0.0
        if u <= 0 or gone >= 1:
            return "M0 0"
        turn = math.floor(t * boil + 1e-6) % 5 if boil else 0
        out, left, skip = [], u * total, gone * total
        for r, row in enumerate(rows):
            long = row[-1][2]
            a, b = max(0.0, skip), min(long, left)
            left, skip = left - long, skip - long
            if b - a < 1:
                continue
            pts = [p for p in row if a <= p[2] <= b]
            if len(pts) < 3:
                continue
            one, two = [], []
            for k, (x, y, s) in enumerate(pts):
                x += wobble * _noise1(s / 70 + 31 * turn, seed + 5 * r)
                y += wobble * _noise1(s / 70 + 31 * turn, seed + 5 * r + 1)
                (px, py, _), (qx, qy, _) = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]
                n = math.hypot(qx - px, qy - py) or 1.0
                near = min(s, long - s) / max(1.0, min(long * 0.35, width * 9))   # thin when it touches the paper and when it leaves it
                tip = min((b - s) / width, (s - a) / width)                    # the end of the brush is round, wherever it is now
                w = width / 2 * (1 - taper * (1 - min(1.0, near)) ** 1.5) * (1 + 0.16 * _noise1(s / 46 + 9 * turn, seed + 3))
                if tip < 0.5:
                    w *= math.sqrt(max(0.03, 1 - (1 - 2 * tip) ** 2))
                nx, ny = -(qy - py) / n * w, (qx - px) / n * w
                one.append((x + nx, y + ny))
                two.append((x - nx, y - ny))
            out.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in [*one, *reversed(two)]) + "Z")
        return "".join(out) or "M0 0"

    return Path(id, d=Outline(draw), fill=color, **kw)


def _curve(points: list[Point]) -> str:
    from vectorframes.drawing import curve

    return curve(points, closed=False)


# ----------------------------------------------------------------------------- shapes of marks, inside a box of w x h around (0, 0)
def _underline(w: float, h: float, r: random.Random) -> list[str]:
    y = h / 2 + 14
    return [_curve([(-w * 0.52, y + 6), (-w * 0.1, y - 5), (w * 0.52, y - 8)])]


def _double(w: float, h: float, r: random.Random) -> list[str]:
    y = h / 2 + 12
    return [_curve([(-w * 0.52, y + 4), (0, y - 4), (w * 0.53, y - 9)]) + _curve([(w * 0.46, y + 18), (0, y + 16), (-w * 0.36, y + 26)])]


def _zigzag(w: float, h: float, r: random.Random) -> list[str]:
    n, y = max(6, round(w / 46)), h / 2 + 22
    return [_curve([(-w / 2 + w * k / n, y + (11 if k % 2 else -9)) for k in range(n + 1)])]


def _circle(w: float, h: float, r: random.Random) -> list[str]:
    a, b = w * 0.5 + 44, h * 0.5 + 40
    pts = []
    for k in range(20):
        q, grow = math.radians(-118 + 405 * k / 19), 0.96 + 0.1 * k / 19          # more than a turn, and it does not close where it began
        pts.append((a * grow * math.cos(q), b * grow * math.sin(q) + 8 * math.cos(q)))
    return [_curve(pts)]


def _box(w: float, h: float, r: random.Random) -> list[str]:
    a, b = w / 2 + 28, h / 2 + 22
    return [_curve([(-a, -b + 4), (-a + 4, 0), (-a - 3, b)]) + _curve([(-a - 14, b - 3), (0, b + 5), (a + 12, b)]) + _curve([(a, b + 12), (a - 5, 0), (a + 2, -b - 8)]) + _curve([(a + 14, -b), (0, -b - 6), (-a - 10, -b + 3)])]


def _cross(w: float, h: float, r: random.Random) -> list[str]:
    a, b = w * 0.5 + 10, h * 0.5 + 10
    return [_curve([(-a, -b), (0, -4), (a, b)]) + _curve([(a, -b + 6), (6, 4), (-a, b - 4)])]


def _strike(w: float, h: float, r: random.Random) -> list[str]:
    return [_curve([(-w * 0.54, 8), (-w * 0.1, -4), (w * 0.54, -6)])]


def _scratch(w: float, h: float, r: random.Random) -> list[str]:
    n = max(5, round(w / 44))
    return [_curve([(-w / 2 - 10 + (w + 20) * k / n, (h * 0.42 if k % 2 else -h * 0.42) + r.uniform(-9, 9)) for k in range(n + 1)])]


def _check(w: float, h: float, r: random.Random) -> list[str]:
    k = min(w, h) / 2
    return [f"M{-k * 0.8:.1f} {k * 0.05:.1f}Q{-k * 0.45:.1f} {k * 0.35:.1f} {-k * 0.22:.1f} {k * 0.72:.1f}Q{k * 0.2:.1f} {-k * 0.35:.1f} {k:.1f} {-k * 0.85:.1f}"]


def _burst(w: float, h: float, r: random.Random) -> list[str]:
    n, a, b = 14, w / 2 + 36, h / 2 + 36
    out = ""
    for k in range(n):
        q = math.tau * (k + r.uniform(-0.15, 0.15)) / n
        long = r.uniform(46, 92)
        x, y = a * math.cos(q), b * math.sin(q)
        out += f"M{x:.1f} {y:.1f}L{x + long * math.cos(q):.1f} {y + long * math.sin(q):.1f}"
    return [out]


def _rays(w: float, h: float, r: random.Random) -> list[str]:
    """Three short lines at the upper right corner: surprise."""
    x, y = w / 2 + 12, -h / 2 - 8
    return ["".join(f"M{x + 14 * math.cos(q):.1f} {y + 14 * math.sin(q):.1f}L{x + (14 + k) * math.cos(q):.1f} {y + (14 + k) * math.sin(q):.1f}" for q, k in ((math.radians(-84), 58), (math.radians(-44), 74), (math.radians(-6), 56)))]


MARKS = {"underline": _underline, "double": _double, "zigzag": _zigzag, "circle": _circle, "box": _box, "cross": _cross, "strike": _strike, "scratch": _scratch, "check": _check, "burst": _burst, "surprise": _rays}


def mark(what: Element | tuple[float, float, float, float], kind: str = "circle", at: float = 0.0, dur: float | None = None, *, color: Any = "#e4452f", width: float | None = None, boil: float = 7, leave: float | None = None,
         seed: int = 1, id: str | None = None, **kw: Any) -> Group:
    """A mark by hand on an element (or on x0, y0, x1, y1): underline, double, zigzag, circle, box, cross, strike, scratch, check, burst, surprise, highlight.
    It uses the place that the element has at second 0; if it moves, put both in one Group and move the group."""
    from vectorframes.deform import _box as size_of

    x0, y0, x1, y1 = size_of([what]) if isinstance(what, Element) else what
    w, h, name = x1 - x0, y1 - y0, id or f"{what.id if isinstance(what, Element) else 'mark'}_{kind}"
    here = {"x": (x0 + x1) / 2, "y": (y0 + y1) / 2, **kw}
    if kind == "highlight":                                                    # a felt marker: wide, flat, and the letters are seen through it
        band = ink(f"{name}_i", f"M{-w / 2 - 14:.1f} {h * 0.06:.1f}L{w / 2 + 14:.1f} {-h * 0.02:.1f}", at, dur or 0.35, width=width or h * 1.08, color=color, taper=0.0, wobble=2, boil=0, leave=leave, seed=seed)
        return Blend(name, [band], "multiply", **here)
    if kind not in MARKS:
        raise ValueError(f"no mark {kind!r}: use {', '.join([*MARKS, 'highlight'])}")
    paths = MARKS[kind](w, h, random.Random(seed))
    dur = dur or {"circle": 0.6, "scratch": 0.6, "box": 0.7, "burst": 0.22, "surprise": 0.18}.get(kind, 0.35)
    thick = width or max(9.0, min(20.0, h * 0.085))
    return Group(name, children=[ink(f"{name}_{k}", d, at, dur, width=thick, color=color, boil=boil, leave=leave, seed=seed + k) for k, d in enumerate(paths)], **here)


def arrow(id: str, start: Point, end: Point, at: float = 0.0, dur: float = 0.45, *, bend: float = 0.25, width: float = 13, color: Any = "#e4452f", head: float = 58, boil: float = 7, leave: float | None = None, seed: int = 1) -> Group:
    """From one point to another, first the line and then the two strokes of its head. bend: curve to one side (negative: to the other)."""
    (x0, y0), (x1, y1) = start, end
    long = math.dist(start, end)
    if long < 1:
        raise ValueError(f"{id!r}: the arrow starts and ends at the same point")
    mx, my = (x0 + x1) / 2 + (y1 - y0) * bend, (y0 + y1) / 2 - (x1 - x0) * bend
    q = math.atan2(y1 - my, x1 - mx)
    tip = "".join(f"M{x1 - head * math.cos(q + s * 0.55):.1f} {y1 - head * math.sin(q + s * 0.55):.1f}L{x1:.1f} {y1:.1f}" for s in (1, -1))
    body = ink(f"{id}_b", f"M{x0} {y0}Q{mx:.1f} {my:.1f} {x1} {y1}", at, dur, width=width, color=color, boil=boil, leave=leave, seed=seed)
    return Group(id, children=[body, ink(f"{id}_h", tip, at + dur * 0.92, dur * 0.45, width=width, color=color, boil=boil, leave=leave, seed=seed + 1, taper=0.35)])


def scribble(id: str, w: float, h: float, at: float = 0.0, dur: float = 0.9, *, color: Any = "#e4452f", width: float = 60, angle: float = -18, boil: float = 0, seed: int = 1, **kw: Any) -> Path:
    """A surface filled by a hand that goes to and fro: a background that is coloured in, or the matte of `tricks.scratch`."""
    r = random.Random(seed)
    big = math.hypot(w, h) if angle else 0
    a, b = (big, big) if angle else (w, h)
    n = max(3, math.ceil(b / (width * 0.36)))
    pts = [((-a / 2 if k % 2 else a / 2) * r.uniform(0.94, 1.06), -b / 2 + b * k / n + r.uniform(-0.08, 0.08) * width) for k in range(n + 1)]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    # only as far as the box needs, so that no time is spent outside
    def inside(x: float, y: float) -> Point:
        u, v = x * c - y * s, x * s + y * c
        k = min(1.0, (w / 2 + width) / max(1e-6, abs(u)), (h / 2 + width) / max(1e-6, abs(v)))
        return u * k, v * k
    return ink(id, _curve([inside(*p) for p in pts]), at, dur, width=width, color=color, taper=0.1, wobble=8, boil=boil, ease="sine_in_out", seed=seed, **kw)


def sparkle(id: str, at: float = 0.0, *, size: float = 60, color: Any = "#ffd76a", dur: float = 0.7, **kw: Any) -> Path:
    """A star of four points that opens, turns a little and closes: something is clean, new or precious."""
    r, k = size, size * 0.13
    d = f"M0 {-r}Q{k} {-k} {r} 0Q{k} {k} 0 {r}Q{-k} {k} {-r} 0Q{-k} {-k} 0 {-r}Z"
    s = Anim([Key(0, 0), Key(max(at, 0.001), 0), Key(at + dur * 0.35, 1, "back_out"), Key(at + dur, 0, "in")])
    return Path(id, d=d, fill=color, rotation=Anim([Key(0, -20), Key(max(at, 0.001), -20), Key(at + dur, 45, "linear")]), **kw).scale(s)


__all__ = ["MARKS", "arrow", "ink", "mark", "scribble", "sparkle"]
