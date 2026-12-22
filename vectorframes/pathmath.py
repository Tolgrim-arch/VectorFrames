"""Geometry of SVG path strings: reading and writing them, matrices, bounds, length, position along a path and morphing."""

from __future__ import annotations

import functools
import itertools
import math
import re
from collections.abc import Iterable

_NUMBER = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
_ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}
Point = tuple[float, float]
Matrix = tuple[float, float, float, float, float, float]          # a b c d e f, as in SVG's matrix()
Segment = tuple[str, tuple[Point, ...]]                             # ("M" | "L" | "Q" | "C" | "Z", its points)


def _read(d: str) -> list[tuple[str, list[float]]]:
    """Commands with their numbers, also in the compact writing of icon sets (`a1 1 0 01.5-2`: flags without spaces)."""
    out, i, cmd = [], 0, ""
    while i < len(d):
        if d[i] in " ,\t\r\n":
            i += 1
            continue
        if d[i].isalpha():
            cmd, i = d[i], i + 1
            if cmd.upper() not in _ARGS:
                raise ValueError(f"{cmd!r} is not a path command")
            if cmd in "zZ":
                out.append((cmd, []))
                cmd = ""
                continue
        elif not cmd:
            raise ValueError(f"path data does not make sense at {d[i:i + 12]!r}")
        nums: list[float] = []
        for k in range(_ARGS[cmd.upper()]):
            while i < len(d) and d[i] in " ,\t\r\n":
                i += 1
            if cmd in "aA" and k in (3, 4) and i < len(d) and d[i] in "01":
                nums.append(float(d[i]))
                i += 1
                continue
            m = _NUMBER.match(d, i)
            if not m:
                raise ValueError(f"path command {cmd!r} needs {_ARGS[cmd.upper()]} numbers at {d[i:i + 12]!r}")
            nums.append(float(m.group()))
            i = m.end()
        out.append((cmd, nums))
        cmd = {"m": "l", "M": "L"}.get(cmd, cmd)
    return out


def _arc(p: Point, rx: float, ry: float, turn: float, large: float, sweep: float, q: Point) -> list[Segment]:
    """An elliptical arc as cubic curves of at most a quarter turn each."""
    rx, ry = abs(rx), abs(ry)
    if p == q:
        return []
    if rx == 0 or ry == 0:
        return [("L", (q,))]
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    dx, dy = (p[0] - q[0]) / 2, (p[1] - q[1]) / 2
    x, y = c * dx + s * dy, -s * dx + c * dy
    k = math.sqrt(max(1.0, (x / rx) ** 2 + (y / ry) ** 2))
    rx, ry = rx * k, ry * k
    under = (rx * y) ** 2 + (ry * x) ** 2
    f = math.sqrt(max(0.0, ((rx * ry) ** 2 - under) / under)) * (-1 if bool(large) == bool(sweep) else 1)
    u, v = f * rx * y / ry, -f * ry * x / rx
    cx, cy = c * u - s * v + (p[0] + q[0]) / 2, s * u + c * v + (p[1] + q[1]) / 2
    a0, a1 = math.atan2((y - v) / ry, (x - u) / rx), math.atan2((-y - v) / ry, (-x - u) / rx)
    if sweep and a1 < a0:
        a1 += math.tau
    elif not sweep and a1 > a0:
        a1 -= math.tau
    n = max(1, math.ceil(abs(a1 - a0) / (math.pi / 2) - 1e-9))
    step = (a1 - a0) / n
    h = 4 / 3 * math.tan(step / 4)
    put = lambda i, j: (cx + rx * i * c - ry * j * s, cy + rx * i * s + ry * j * c)
    out: list[Segment] = []
    for i in range(n):
        a, b = a0 + i * step, a0 + (i + 1) * step
        out.append(("C", (put(math.cos(a) - h * math.sin(a), math.sin(a) + h * math.cos(a)), put(math.cos(b) + h * math.sin(b), math.sin(b) - h * math.cos(b)),
                          q if i == n - 1 else put(math.cos(b), math.sin(b)))))
    return out


@functools.lru_cache(maxsize=512)
def segments(d: str) -> tuple[Segment, ...]:
    """Any path as absolute M, L, Q, C and Z."""
    out: list[Segment] = []
    x = y = sx = sy = 0.0
    ctrl, prev = (0.0, 0.0), ""
    for cmd, a in _read(d):
        up = cmd.upper()
        ox, oy = (x, y) if cmd.islower() else (0.0, 0.0)
        if up == "Z":
            out.append(("Z", ()))
            x, y = sx, sy
        elif up == "M":
            x, y = sx, sy = a[0] + ox, a[1] + oy
            out.append(("M", ((x, y),)))
        else:
            if prev == "Z":
                out.append(("M", ((x, y),)))
            if not out:
                raise ValueError("a path starts with M")
            if up in "LHV":
                x, y = (a[0] + ox if up != "V" else x), (a[-1] + oy if up != "H" else y)
                out.append(("L", ((x, y),)))
            elif up == "A":
                end = (a[5] + ox, a[6] + oy)
                out += _arc((x, y), *a[:5], end)
                x, y = end
            else:
                pts = [(a[k] + ox, a[k + 1] + oy) for k in range(0, len(a), 2)]
                if up in "ST":
                    same = prev in (("C", "S") if up == "S" else ("Q", "T"))
                    pts.insert(0, (2 * x - ctrl[0], 2 * y - ctrl[1]) if same else (x, y))
                ctrl = pts[-2]
                out.append(("C" if len(pts) == 3 else "Q", tuple(pts)))
                x, y = pts[-1]
        prev = up
    return tuple(out)


def write(segs: Iterable[Segment], digits: int = 2) -> str:
    """Segments back to path data."""
    def num(v: float) -> str:
        s = f"{v:.{digits}f}"
        s = s.rstrip("0").rstrip(".") if "." in s else s
        return "0" if s in ("-0", "") else s

    return "".join(c + " ".join(f"{num(x)} {num(y)}" for x, y in pts) for c, pts in segs)


def transform(d: str, m: Matrix, digits: int = 2) -> str:
    """The same path after a matrix."""
    a, b, c, e, f, g = m
    return write(((k, tuple((a * x + c * y + f, b * x + e * y + g) for x, y in pts)) for k, pts in segments(d)), digits)


def place(d: str, x: float = 0, y: float = 0, rotation: float = 0, sx: float = 1, sy: float | None = None) -> str:
    """The same path scaled, turned and moved (sx=-1, sy=1 mirrors it)."""
    c, s = math.cos(math.radians(rotation)), math.sin(math.radians(rotation))
    sy = sx if sy is None else sy
    return transform(d, (c * sx, s * sx, -s * sy, c * sy, x, y))


@functools.lru_cache(maxsize=512)
def bounds(d: str) -> tuple[float, float, float, float]:
    """x0, y0, x1, y1 of the outline."""
    pts = [p for s in flatten(d) for p in s]
    if not pts:
        raise ValueError("an empty path has no bounds")
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


@functools.lru_cache(maxsize=512)
def flatten(d: str, steps: int = 24) -> tuple[tuple[Point, ...], ...]:
    """Subpaths as polylines."""
    subs: list[list[Point]] = []
    for cmd, pts in segments(d):
        if cmd == "M":
            subs.append([pts[0]])
        elif cmd == "L":
            subs[-1].append(pts[0])
        elif cmd == "Z":
            subs[-1].append(subs[-1][0])
        else:
            poly = [subs[-1][-1], *pts]
            for k in range(1, steps + 1):
                q, u = poly, k / steps
                while len(q) > 1:
                    q = [(p[0] + (r[0] - p[0]) * u, p[1] + (r[1] - p[1]) * u) for p, r in itertools.pairwise(q)]
                subs[-1].append(q[0])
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


# ----------------------------------------------------------------------------- morphing
def _closed(p: tuple[Point, ...]) -> bool:
    return math.dist(p[0], p[-1]) < 1e-6


def _resample(pts: tuple[Point, ...], n: int, closed: bool) -> list[Point]:
    total = _len(pts)
    if total <= 0:
        return [pts[0]] * n
    out, i, done = [], 0, 0.0
    for k in range(n):
        want = total * k / (n if closed else n - 1)
        while i < len(pts) - 2 and done + math.dist(pts[i], pts[i + 1]) < want:
            done += math.dist(pts[i], pts[i + 1])
            i += 1
        seg = math.dist(pts[i], pts[i + 1])
        u = min(1.0, (want - done) / seg) if seg else 0.0
        out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u))
    return out


def _area(p: list[Point]) -> float:
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1], strict=True)) / 2


@functools.lru_cache(maxsize=128)
def matched(a: str, b: str, n: int = 120) -> tuple[tuple, tuple, bool]:
    """Two paths as subpaths of n corresponding points. Each closed outline starts where the pair travels least, so shapes do not twist.

    A subpath without a partner grows from (or shrinks to) the centre of the other shape.
    """
    sa, sb = list(flatten(a)), list(flatten(b))
    if not sa or not sb:
        raise ValueError("morph needs two paths with at least one line each")
    closed = all(_closed(s) for s in (*sa, *sb))

    def centre(subs: list) -> tuple[Point, ...]:
        pts = [p for s in subs for p in s]
        c = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        return (c, c)

    ca, cb = centre(sa), centre(sb)
    sa += [ca] * (len(sb) - len(sa))
    sb += [cb] * (len(sa) - len(sb))
    out_a, out_b = [], []
    for p, q in zip(sa, sb, strict=True):
        u, v = _resample(p, n, closed), _resample(q, n, closed)
        if closed:
            if _area(u) * _area(v) < 0:
                v.reverse()
            mu = (sum(x for x, _ in u) / n, sum(y for _, y in u) / n)
            mv = (sum(x for x, _ in v) / n, sum(y for _, y in v) / n)
            cu, cv = [(x - mu[0], y - mu[1]) for x, y in u], [(x - mv[0], y - mv[1]) for x, y in v]
            s = min(range(n), key=lambda s, cu=cu, cv=cv: sum(math.dist(cu[k], cv[(k + s) % n]) ** 2 for k in range(0, n, 4)))
            v = v[s:] + v[:s]
        elif math.dist(u[0], v[0]) + math.dist(u[-1], v[-1]) > math.dist(u[0], v[-1]) + math.dist(u[-1], v[0]):
            v.reverse()
        out_a.append(tuple((round(x, 1), round(y, 1)) for x, y in u))
        out_b.append(tuple((round(x, 1), round(y, 1)) for x, y in v))
    return tuple(out_a), tuple(out_b), closed


def blend(a: tuple, b: tuple, closed: bool, u: float) -> str:
    """The outline between two matched shapes. The runtime does the same sum in JavaScript."""
    num = lambda v: f"{v:.2f}"
    return "".join("M" + "L".join(f"{num(p[0] + (q[0] - p[0]) * u)} {num(p[1] + (q[1] - p[1]) * u)}" for p, q in zip(s, r, strict=True)) + ("Z" if closed else "")
                   for s, r in zip(a, b, strict=True))
