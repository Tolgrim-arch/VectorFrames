"""Geometry of SVG path strings: length (for strokes that draw themselves) and position along a path."""

from __future__ import annotations

import functools
import itertools
import math
import re

_TOKEN = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
_ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "Z": 0}
Point = tuple[float, float]


@functools.lru_cache(maxsize=512)
def flatten(d: str, steps: int = 24) -> tuple[tuple[Point, ...], ...]:
    """Subpaths as polylines. Arcs (A) are not supported: draw them with C or Q."""
    toks, i = _TOKEN.findall(d), 0
    subs: list[list[Point]] = []
    x = y = 0.0
    ctrl: Point | None = None
    cmd = prev = ""
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
        up = cmd.upper()
        if up not in _ARGS:
            raise ValueError(f"path command {cmd!r} has no length here: use M L H V C S Q T Z")
        a = [float(v) for v in toks[i:i + _ARGS[up]]]
        i += _ARGS[up]
        ox, oy = (x, y) if cmd.islower() else (0.0, 0.0)
        if up == "Z":
            if subs and subs[-1]:
                subs[-1].append(subs[-1][0])
                x, y = subs[-1][0]
            prev = "Z"
            continue
        if up == "M":
            x, y = a[0] + ox, a[1] + oy
            subs.append([(x, y)])
            cmd = "l" if cmd == "m" else "L"
            prev = "M"
            continue
        if prev == "Z":
            subs.append([(x, y)])
        if up in "LHV":
            x, y = (a[0] + ox if up != "V" else x), (a[-1] + oy if up != "H" else y)
            subs[-1].append((x, y))
        else:
            pts = [(a[k] + ox, a[k + 1] + oy) for k in range(0, len(a), 2)]
            if up in "ST":
                same = prev in ("CS" if up == "S" else "QT")
                pts.insert(0, (2 * x - ctrl[0], 2 * y - ctrl[1]) if same and ctrl else (x, y))
            poly = [(x, y), *pts]
            ctrl = poly[-2]
            for k in range(1, steps + 1):
                q = poly
                u = k / steps
                while len(q) > 1:
                    q = [(p[0] + (r[0] - p[0]) * u, p[1] + (r[1] - p[1]) * u) for p, r in itertools.pairwise(q)]
                subs[-1].append(q[0])
            x, y = poly[-1]
        prev = up
    return tuple(tuple(s) for s in subs if len(s) > 1)


def _len(pts: tuple[Point, ...]) -> float:
    return sum(math.dist(a, b) for a, b in itertools.pairwise(pts))


def longest(d: str) -> float:
    """Length of the longest subpath (dash patterns restart on each subpath)."""
    return max((_len(s) for s in flatten(d)), default=0.0)


def point_at(d: str, u: float) -> tuple[float, float, float]:
    """(x, y, heading in degrees) at fraction `u` of the first subpath."""
    pts = flatten(d)[0]
    left = max(0.0, min(1.0, u)) * _len(pts)
    for a, b in itertools.pairwise(pts):
        seg = math.dist(a, b)
        if seg > 0 and left <= seg:
            k = left / seg
            return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        left -= seg
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    return bx, by, math.degrees(math.atan2(by - ay, bx - ax))
