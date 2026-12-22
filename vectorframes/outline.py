"""Any element as outlines: letters, rectangles, circles and paths as path data, cut in short pieces so that they can bend.

Text needs the real glyphs (fontTools, installed by `setup`): what comes out is the drawing of the letters, not a <text>.
"""

from __future__ import annotations

import functools
import itertools
import math
from typing import Any

from vectorframes import pathmath
from vectorframes.elements import Element, Ellipse, Path, Rect, Text
from vectorframes.pathmath import Matrix, Point

ID: Matrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def mul(m: Matrix, n: Matrix) -> Matrix:
    a, b, c, d, e, f = m
    g, h, i, j, k, o = n
    return a * g + c * h, b * g + d * h, a * i + c * j, b * i + d * j, a * k + c * o + e, b * k + d * o + f


def matrix_at(e: Element, t: float) -> Matrix:
    r, sx, sy = math.radians(e.prop("rotation", t)), e.prop("scale_x", t), e.prop("scale_y", t)
    c, s = math.cos(r), math.sin(r)
    return c * sx, s * sx, -s * sy, c * sy, e.prop("x", t), e.prop("y", t)


@functools.lru_cache(maxsize=16)
def _font(path: str) -> Any:
    try:
        from fontTools.ttLib import TTFont
    except ImportError as exc:
        raise RuntimeError("to bend or turn letters in 3D, the package fonttools is needed: run `python -m vectorframes setup`") from exc
    font = TTFont(path, fontNumber=0, lazy=True)
    return font, font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm, (font["hhea"].ascent + font["hhea"].descent) / 2


@functools.lru_cache(maxsize=2048)
def text_path(text: str, size: float, weight: int = 800, family: str = "Inter", align: str = "middle", letter_spacing: float = 0.0) -> str:
    """The letters as one path, placed as `Text` places them: y = 0 is their middle."""
    from vectorframes.captions import _font_path, measure

    file = _font_path(family, weight)
    if not file:
        raise RuntimeError(f"no font found for {family!r}: letters can only bend when the font is installed and fontconfig (fc-match) can find it")
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen

    _, glyphs, cmap, upm, middle = _font(file)
    k, out = size / upm, []
    wide = measure(text, size, weight, family) + letter_spacing * len(text)
    left = {"start": 0.0, "middle": -wide / 2, "end": -wide}[align]
    for i, ch in enumerate(text):
        if ch.isspace():
            continue
        if ord(ch) not in cmap:
            raise ValueError(f"the font {family!r} has no {ch!r}: letters that bend come from one font; draw that sign as a Path")
        pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.3f}")
        x = left + measure(text[:i + 1], size, weight, family) - measure(ch, size, weight, family) + letter_spacing * i
        glyphs[cmap[ord(ch)]].draw(TransformPen(pen, (k, 0, 0, -k, x, middle * k)))
        out.append(pen.getCommands())
    return "".join(out) or "M0 0"


def _rounded(x: float, y: float, w: float, h: float, r: float) -> str:
    r = min(r, w / 2, h / 2)
    if r <= 0:
        return f"M{x} {y}H{x + w}V{y + h}H{x}Z"
    a = f"A{r} {r} 0 0 1 "
    return f"M{x + r} {y}H{x + w - r}{a}{x + w} {y + r}V{y + h - r}{a}{x + w - r} {y + h}H{x + r}{a}{x} {y + h - r}V{y + r}{a}{x + r} {y}Z"


def can(e: Element) -> bool:
    return isinstance(e, (Rect, Ellipse, Path, Text))


def path_of(e: Element, t: float = 0.0) -> str:
    """The outline of a shape around its own origin."""
    if isinstance(e, Text):
        return text_path(e.text, e.size, e.weight, e.family, e.align, e.letter_spacing)
    if isinstance(e, Rect):
        return _rounded(0.0 if e.anchor == "top_left" else -e.w / 2, {"center": -e.h / 2, "top_left": 0.0, "bottom": -e.h}[e.anchor], e.w, e.h, e.r)
    if isinstance(e, Ellipse):
        a, b = e.rx, e.rx if e.ry is None else e.ry
        return f"M{-a} 0A{a} {b} 0 1 1 {a} 0A{a} {b} 0 1 1 {-a} 0Z"
    if isinstance(e, Path):
        d = e.d_at(t)
        return trimmed(d, max(0.0, min(1.0, e.prop("draw", t)))) if e.draws() else d
    raise ValueError(f"{e.id!r} ({type(e).__name__}) has no outline")


def trimmed(d: str, u: float) -> str:
    """The first `u` (0-1) of every subpath, as polylines."""
    if u >= 1:
        return d
    if u <= 0:
        return "M0 0"
    out = []
    for sub in pathmath.flatten(d):
        left, pts = u * pathmath._len(sub), [sub[0]]
        for a, b in itertools.pairwise(sub):
            step = math.dist(a, b)
            if step >= left:
                k = left / step if step else 0.0
                pts.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
                break
            pts.append(b)
            left -= step
        out.append("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts))
    return "".join(out)


Piece = tuple[str, tuple[Point, ...]]


def _split(p: list[Point], u: float) -> tuple[list[Point], list[Point]]:
    """A Bezier curve in two."""
    a, b, q = [p[0]], [p[-1]], p
    while len(q) > 1:
        q = [(m[0] + (n[0] - m[0]) * u, m[1] + (n[1] - m[1]) * u) for m, n in itertools.pairwise(q)]
        a.append(q[0])
        b.insert(0, q[-1])
    return a, b


@functools.lru_cache(maxsize=2048)
def pieces(d: str, step: float, straight: bool = False) -> tuple[Piece, ...]:
    """Absolute M, L, C and Z with nothing longer than `step`. `straight`: lines are kept whole, for movements that keep them straight."""
    out: list[Piece] = []
    here = start = (0.0, 0.0)

    def line(a: Point, b: Point) -> None:
        n = 1 if straight else max(1, min(200, math.ceil(math.dist(a, b) / step)))
        at = lambda k: (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
        for i in range(n):
            out.append(("L", (at(i + 1),)) if straight else ("C", (at(i + 1 / 3), at(i + 2 / 3), at(i + 1))))

    for cmd, pts in pathmath.segments(d):
        if cmd == "M":
            here = start = pts[0]
            out.append((cmd, pts))
        elif cmd == "L":
            line(here, pts[0])
            here = pts[0]
        elif cmd == "Z":
            if math.dist(here, start) > 1e-6:
                line(here, start)
            out.append(("Z", ()))
            here = start
        else:
            q = [here, *pts]
            if len(q) == 3:
                a, b, c = q
                q = [a, (a[0] + (b[0] - a[0]) * 2 / 3, a[1] + (b[1] - a[1]) * 2 / 3), (c[0] + (b[0] - c[0]) * 2 / 3, c[1] + (b[1] - c[1]) * 2 / 3), c]
            n = max(1, min(60, math.ceil(sum(math.dist(a, b) for a, b in itertools.pairwise(q)) / step)))
            for i in range(n, 0, -1):
                head, q = _split(q, 1 / i) if i > 1 else (q, q)
                out.append(("C", tuple(head[1:])))
            here = pts[-1]
    return tuple(out)
