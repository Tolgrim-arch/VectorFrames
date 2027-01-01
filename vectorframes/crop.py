"""Filters only where the frame sees them. resvg works on the whole region of a filter, also on what falls outside the picture, and a finish or a shader on a long landscape
or a big group can take ten times what its visible part needs. Pictures drawn with resvg (preview, boards, the render of pixelbeat) pass through `visible`."""

from __future__ import annotations

import math
import re

from vectorframes.outline import ID, Matrix, mul

MARGIN = 170.0                                                                  # px of the frame kept around it: blurs, shadows and displaced pixels come from there
_TAG = re.compile(r"<(/?)([\w:]+)((?:[^<>\"]|\"[^\"]*\")*?)(/?)>")
_FILTER = re.compile(r'<filter id="([^"]+)" filterUnits="userSpaceOnUse" x="([-\d.]+)" y="([-\d.]+)" width="([\d.]+)" height="([\d.]+)"')
_NUM = re.compile(r"-?\d*\.?\d+(?:e-?\d+)?")
_ATTR = {k: re.compile(rf'(?<![\w-]){k}="([^"]*)"') for k in ("transform", "filter", "id", "href")}
_APART = {"defs", "mask", "clipPath", "symbol", "pattern", "filter"}            # not drawn where they are written


def _matrix(text: str) -> Matrix | None:
    m = ID
    for name, args in re.findall(r"(\w+)\(([^)]*)\)", text):
        v = [float(x) for x in _NUM.findall(args)]
        if name == "matrix":
            n = tuple(v)
        elif name == "translate":
            n = (1.0, 0.0, 0.0, 1.0, v[0], v[1] if len(v) > 1 else 0.0)
        elif name == "scale":
            n = (v[0], 0.0, 0.0, v[1] if len(v) > 1 else v[0], 0.0, 0.0)
        elif name == "rotate":
            c, s = math.cos(math.radians(v[0])), math.sin(math.radians(v[0]))
            n = (c, s, -s, c, 0.0, 0.0)
            if len(v) > 2:
                n = mul(mul((1.0, 0.0, 0.0, 1.0, v[1], v[2]), n), (1.0, 0.0, 0.0, 1.0, -v[1], -v[2]))
        else:
            return None
        m = mul(m, n)
    return m


def _seen(m: Matrix, w: float, h: float) -> tuple[float, float, float, float] | None:
    """The frame and its margin, in the coordinates of an element."""
    a, b, c, d, e, f = m
    det = a * d - b * c
    if abs(det) < 1e-6:
        return None
    ps = [((d * (x - e) - c * (y - f)) / det, (a * (y - f) - b * (x - e)) / det) for x in (-MARGIN, w + MARGIN) for y in (-MARGIN, h + MARGIN)]
    return min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)


_G = re.compile(r'<g\b((?:[^<>"]|"[^"]*")*?)(/?)>|</g>')
_REF = re.compile(r'(?:url\(#|href="#)([^")]+)')


def present(svg: str) -> str:
    """The picture without the groups whose opacity is 0: resvg computes their filters and clips all the same, and the copies that a `join` hides cost more than the scene that is seen."""
    if ' opacity="0"' not in svg:
        return svg
    cuts, depth, since, level = [], 0, 0, -1
    for m in _G.finditer(svg):
        if m[0] == "</g>":
            depth -= 1
            if depth == level:
                cuts.append((since, m.end()))
                level = -1
        elif not m[2]:
            if level < 0 and ' opacity="0"' in m[1]:
                since, level = m.start(), depth
            depth += 1
    out, last = [], 0
    for a, b in cuts:
        ids = set(re.findall(r' id="([^"]+)"', svg[a:b]))
        if ids.isdisjoint(_REF.findall(svg[:a])) and ids.isdisjoint(_REF.findall(svg[b:])):       # nothing that is seen uses what it defines
            out.append(svg[last:a])
            last = b
    return "".join(out) + svg[last:]


def visible(svg: str) -> str:
    """The same picture, with the region of its filters cut to what the frame can show. What is drawn twice (`<use>`) or is not understood stays as it was."""
    regions = {f[0]: tuple(map(float, f[1:])) for f in _FILTER.findall(svg)}
    box = re.search(r'<svg[^>]*?viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    if not regions or not box:
        return svg
    w, h = float(box[1]), float(box[2])
    again = {x[1:] for x in re.findall(r'<use[^>]*?href="(#[^"]+)"', svg)}
    cut: dict[str, tuple[float, float, float, float]] = {}
    used: set[str] = set()
    stack: list[Matrix | None] = [ID]                                           # None: here the place in the frame is not known
    for tag in _TAG.finditer(svg):
        close, name, attrs, empty = tag.groups()
        if close:
            stack.pop()
            continue
        here = stack[-1]
        if name in _APART or (name == "svg" and tag.start() != box.start()):
            here = None
        elif here is not None and "transform=" in attrs and (move := _ATTR["transform"].search(attrs)):
            n = _matrix(move[1])
            here = None if n is None else mul(here, n)
        if again and here is not None and (own := _ATTR["id"].search(attrs)) and own[1] in again:
            here = None
        if "filter=" in attrs and (f := _ATTR["filter"].search(attrs)):
            id = f[1].removeprefix("url(#").removesuffix(")")
            if id in used:
                cut.pop(id, None)
            elif id in regions and here is not None and (s := _seen(here, w, h)) is not None:
                x, y, rw, rh = regions[id]
                x0, y0, x1, y1 = max(x, s[0]), max(y, s[1]), min(x + rw, s[2]), min(y + rh, s[3])
                if x1 <= x0 or y1 <= y0:
                    cut[id] = (x, y, 1.0, 1.0)
                elif (x1 - x0) * (y1 - y0) < 0.92 * rw * rh:
                    cut[id] = (x0, y0, x1 - x0, y1 - y0)
            used.add(id)
        if not empty:
            stack.append(here)

    def write(m: re.Match) -> str:
        if m[1] not in cut:
            return m[0]
        x, y, rw, rh = cut[m[1]]
        return f'<filter id="{m[1]}" filterUnits="userSpaceOnUse" x="{x:.1f}" y="{y:.1f}" width="{rw:.1f}37" height="{rh:.1f}37"'

    return _FILTER.sub(write, svg) if cut else svg


__all__ = ["present", "visible"]
