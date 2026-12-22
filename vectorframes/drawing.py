"""Drawing shapes that do not look assembled from circles and boxes: curves through points, tapering limbs, blobs, light and shadow planes.

The functions in lower case that return text give path data (`d`), to use in `Path`, as a clip, or in the next function.
The ones that take an `id` return finished elements. Angles are in degrees clockwise from the right, as in SVG; y grows downwards.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from itertools import pairwise
from typing import Any

from vectorframes import colour
from vectorframes.elements import Element, Ellipse, Gradient, Group, Path
from vectorframes.pathmath import bounds, flatten, place, segments, write

__all__ = ["blob", "bounds", "cast", "contact", "curve", "gleam", "glow", "leaf", "mirror", "place", "soft", "solid", "symmetric", "tube"]
Pt = Sequence[Any]


def _knots(points: Sequence[Pt]) -> tuple[list[tuple[float, float]], list[bool]]:
    return [(float(p[0]), float(p[1])) for p in points], [len(p) > 2 and p[2] == "corner" for p in points]


def curve(points: Sequence[Pt], closed: bool = True, ease: float = 1.0) -> str:
    """A smooth line through every point. (x, y, "corner") makes a corner there: mixing both is what gives a shape character.

    Put points only where the outline turns: 5 to 9 are enough for almost anything. ease: 0 = straight lines, 1 = full curves."""
    p, sharp = _knots(points)
    n = len(p)
    if n < 3 and closed or n < 2:
        raise ValueError("curve needs at least 3 points (2 if it is open)")

    def heading(i: int) -> tuple[float, float]:
        """Unit direction in which the line passes through a point; near neighbours weigh more, so it does not swing out."""
        if not closed and i in (0, n - 1):                                    # an open end continues the bend of its neighbour
            j = 1 if i == 0 else n - 2
            a, b = (p[0], p[1]) if i == 0 else (p[n - 2], p[n - 1])
            chord = _unit(b[0] - a[0], b[1] - a[1])
            if n == 2 or sharp[j]:
                return chord
            t = heading(j)
            return _unit(2 * chord[0] - t[0], 2 * chord[1] - t[1])
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        u, v = max(1e-6, math.dist(a, b)), max(1e-6, math.dist(b, c))
        return _unit((b[0] - a[0]) / u * v + (c[0] - b[0]) / v * u, (b[1] - a[1]) / u * v + (c[1] - b[1]) / v * u)

    out = [("M", (p[0],))]
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        if sharp[i] and sharp[j]:
            out.append(("L", (p[j],)))
            continue
        s, a, b = ease * 0.37 * math.dist(p[i], p[j]), heading(i), heading(j)
        ka, kb = 0.0 if sharp[i] else s, 0.0 if sharp[j] else s
        out.append(("C", ((p[i][0] + a[0] * ka, p[i][1] + a[1] * ka), (p[j][0] - b[0] * kb, p[j][1] - b[1] * kb), p[j])))
    return write([*out, ("Z", ())] if closed else out)


def _unit(x: float, y: float) -> tuple[float, float]:
    n = math.hypot(x, y)
    return (x / n, y / n) if n > 1e-9 else (0.0, 0.0)


def soft(points: Sequence[Pt], r: float = 12) -> str:
    """A polygon with rounded corners. A point may bring its own radius: (x, y, 40)."""
    n, out = len(points), []
    for i in range(n):
        a, b, c = points[i - 1], points[i], points[(i + 1) % n]
        la, lc = math.dist(a[:2], b[:2]), math.dist(b[:2], c[:2])
        k = min(b[2] if len(b) > 2 else r, la / 2, lc / 2)
        p, q = (tuple(b[j] + (e[j] - b[j]) * k / max(1e-6, m) for j in (0, 1)) for e, m in ((a, la), (c, lc)))
        out += [("L" if out else "M", (p,)), ("Q", (tuple(b[:2]), q))]
    return write([*out, ("Z", ())])


def symmetric(half: Sequence[Pt], ease: float = 1.0) -> str:
    """An outline from its right half, from top to bottom, with x measured from the axis: vases, heads, bottles, trees, shields."""
    pts = [tuple(p) for p in half]
    left = [(-p[0], *p[1:]) for p in reversed(pts) if abs(p[0]) > 1e-6]
    return curve([*pts, *left], ease=ease)


def mirror(d: str, axis: float = 0.0) -> str:
    """The same path reflected on the vertical line x = axis."""
    return place(d, x=2 * axis, sx=-1, sy=1)


def tube(points: Sequence[Pt], widths: Sequence[float] | float, ends: str = "round") -> str:
    """A line with body: arms, tails, branches, hair, tentacles, brush strokes. It goes through the points and is as wide as `widths` says along it.

    widths: one value or several, spread evenly from start to end ((60, 40, 48, 20) is a leg). ends: "round" | "point" | "flat"."""
    w = [float(widths)] * 2 if isinstance(widths, (int, float)) else [float(x) for x in widths]
    if ends == "point":
        w = [*w[:-1], w[-1] * 0.6, 0.0] if len(w) < 3 or w[-1] > 0 else w
    line = flatten(curve(points, closed=False) if len(points) > 2 else write([("M", (tuple(points[0][:2]),)), ("L", (tuple(points[1][:2]),))]), 14)[0]
    step = [math.dist(a, b) for a, b in pairwise(line)]
    total, n = sum(step) or 1.0, max(6, min(26, round(sum(step) / 22)))
    left, right, i, done = [], [], 0, 0.0
    for k in range(n + 1):
        want = total * k / n
        while i < len(step) - 1 and done + step[i] < want:
            done, i = done + step[i], i + 1
        a, b, u = line[i], line[i + 1], (want - done) / (step[i] or 1)
        before, after = line[max(0, i - 2)], line[min(len(line) - 1, i + 3)]
        ang = math.atan2(after[1] - before[1], after[0] - before[0])
        f = k / n * (len(w) - 1)
        j = min(int(f), len(w) - 2)
        g = f - j
        half = (w[j] + (w[j + 1] - w[j]) * (g * g * (3 - 2 * g))) / 2
        x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        left.append((x + half * math.sin(ang), y - half * math.cos(ang)))
        right.append((x - half * math.sin(ang), y + half * math.cos(ang)))
    tip = w[-1] < 1
    if tip:
        right.pop()
        right.append(left[-1])
    first, back = curve(left, closed=False), curve(right[::-1], closed=False)
    bend = lambda width, to: f"A{width / 2:.1f} {width / 2:.1f} 0 0 1 {to[0]:.1f} {to[1]:.1f}" if ends == "round" and width >= 1 else f"L{to[0]:.1f} {to[1]:.1f}"
    return write(segments(first + ("" if tip else bend(w[-1], right[-1])) + back[back.index("C"):] + bend(w[0], left[0]) + "Z"))


def blob(rx: float, ry: float | None = None, seed: int = 1, n: int = 7, wobble: float = 0.14) -> str:
    """An irregular rounded mass around (0, 0): stones, bushes, stains, clouds, puddles."""
    r, ry = random.Random(seed), rx if ry is None else ry
    turn = r.uniform(0, math.tau)
    pts = []
    for i in range(n):
        a, k = turn + math.tau * (i + r.uniform(-0.22, 0.22)) / n, 1 + r.uniform(-wobble, wobble)
        pts.append((rx * k * math.cos(a), ry * k * math.sin(a)))
    return curve(pts)


def leaf(length: float, width: float, bend: float = 0.0) -> str:
    """A leaf, flame, feather or petal from (0, 0) upwards. bend: how far the tip leans to the right, in px."""
    return curve([(0, 0, "corner"), (-width * 0.5 + bend * 0.1, -length * 0.38), (-width * 0.24 + bend * 0.55, -length * 0.78), (bend, -length, "corner"),
                  (width * 0.3 + bend * 0.45, -length * 0.7), (width * 0.5 + bend * 0.1, -length * 0.32)])


# ----------------------------------------------------------------------------- light
def solid(id: str, d: str, color: str, sun: float = -125, shade: float = 0.3, lit: float = 0.0, rim: float = 0.0, dark: str | None = None, bright: str | None = None,
          inside: Sequence[Element] = (), **kw: Any) -> Group:
    """One mass with planes of light: its shadow side and, if you ask, a lit plane and a rim. The planes follow the outline, as in flat illustration.

    sun: where the light comes from (-90 above, -125 above left, 0 from the right); the same in the whole scene. shade, lit: how much of the
    width each plane takes (0 to 1). rim: px of a thin bright edge on the side away from the sun. inside: elements that must not leave the
    mass (patterns, stripes, a cheek), painted under the light. The shadow is `dark` or the material's own (`colour.shadow`)."""
    x0, y0, x1, y1 = bounds(d)
    size, a = min(x1 - x0, y1 - y0), math.radians(sun)
    ux, uy = math.cos(a), math.sin(a)
    dark, bright = dark or colour.shadow(color, 0.55), bright or colour.light(color, 0.45)
    reach = 4 * max(x1 - x0, y1 - y0)
    ring = f"M{x0 - reach:.0f} {y0 - reach:.0f}H{x1 + reach:.0f}V{y1 + reach:.0f}H{x0 - reach:.0f}Z"

    def minus(k: str, dist: float, fill: str, sign: int, opacity: float = 1.0) -> Path:
        """What is left of the mass when the same outline, moved, is taken away."""
        return Path(f"{id}_{k}", d=ring + place(d, sign * ux * dist, sign * uy * dist), fill=fill, rule="evenodd", opacity=opacity)

    # the outline keeps its winding, so evenodd leaves a hole whatever its direction
    planes: list[Element] = [Path(f"{id}_base", d=d, fill=color), *inside]
    if shade > 0:
        planes.append(minus("shade", size * shade, dark, 1, 1.0 if not inside else 0.5))
    if lit > 0:
        planes.append(minus("lit", size * lit, bright, -1, 1.0 if not inside else 0.5))
    if rim > 0:
        planes.append(minus("rim", rim, colour.light(color, 0.9, cold=True), 1))
    return Group(id, children=[Group(f"{id}_in", children=planes, clip=Path(f"{id}_c", d=d))], **kw)


def cast(id: str, d: str, ground: float, sun: float = -125, length: float = 0.5, color: str = "#1b2340", opacity: float = 0.28, **kw: Any) -> Path:
    """The shadow that an upright shape throws on the floor. ground: y where it stands, in the coordinates of `d`."""
    lean = -math.cos(math.radians(sun)) / max(0.25, abs(math.sin(math.radians(sun))))
    from vectorframes.pathmath import transform

    # a point at height h above the ground lands h * length further back or forward, displaced by the sun
    m = (1.0, 0.0, -lean * length, -length * 0.42, ground * lean * length, ground + ground * length * 0.42)
    return Path(id, d=transform(d, m), fill=color, opacity=opacity, **kw)


def contact(id: str, w: float, x: Any = 0, y: Any = 0, color: str = "#1b2340", opacity: float = 0.3) -> Group:
    """The dark under a thing that touches the floor; without it, things float."""
    return Group(id, x=x, y=y, children=[Ellipse(f"{id}_out", rx=w / 2, ry=w * 0.075, fill=color, opacity=opacity * 0.55),
                                         Ellipse(f"{id}_in", rx=w * 0.36, ry=w * 0.045, fill=color, opacity=opacity)])


def glow(id: str, r: float, color: str, x: Any = 0, y: Any = 0, strength: float = 0.7) -> Ellipse:
    """Light in the air around a lamp, a screen or a fire."""
    return Ellipse(id, x=x, y=y, rx=r, fill=Gradient(((0, color, strength), (0.35, color, strength * 0.4), (1, color, 0)), radial=True))


def gleam(id: str, d: str, at: float = 0.4, width: float = 0.12, angle: float = 20, color: str = "#ffffff", opacity: float = 0.35) -> Group:
    """Two hard diagonal bands inside a shape: glass, polished metal, screens. at, width: fractions of its width."""
    x0, y0, x1, y1 = bounds(d)
    w, h = x1 - x0, y1 - y0
    lean = math.tan(math.radians(angle)) * h / 2
    band = lambda a, b: f"M{a + lean:.1f} {y0 - 2:.1f}L{b + lean:.1f} {y0 - 2:.1f}L{b - lean:.1f} {y1 + 2:.1f}L{a - lean:.1f} {y1 + 2:.1f}Z"
    a = x0 + w * at
    return Group(id, clip=Path(f"{id}_c", d=d), children=[Path(f"{id}_b", d=band(a, a + w * width) + band(a + w * width * 1.4, a + w * width * 1.75), fill=color, opacity=opacity)])

