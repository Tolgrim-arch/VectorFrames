"""Study: flat drawings that stand in space and are lit by one sun. The geometry is 3D, everything painted is a flat vector shape.

A `Sheet` is a flat cut-out in metres (a wall, a plank, the leaves of a plant). `Place.elements()` paints the sheets from far to near and, over each one,
the exact shadow that the others throw on it: a multiplied pale blue whose edge burns to red orange. Nothing here is a finished library: see docs/research/BACKGROUNDS.md.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from vectorframes.elements import Element, Group, Path
from vectorframes.shaders import Blend, Effect, Shader
from vectorframes.space import Space

P3 = tuple[float, float, float]
BLUE, EMBER, PEACH = "#aecaf2", "#f0946c", "#ffe3cb"                            # what multiplies: body of the shadow, its edge, the breath outside it
VEIL, VEILED = "#6fa6dc", 0.18                                                  # over it, a thin coat of opaque sky blue: multiplying alone turns cream walls grey


def dot(a: P3, b: P3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def unit(a: P3) -> P3:
    n = math.sqrt(dot(a, a)) or 1.0
    return a[0] / n, a[1] / n, a[2] / n


def normal(p: Sequence[P3]) -> P3:
    n = [0.0, 0.0, 0.0]
    for a, b in zip(p, [*p[1:], p[0]], strict=True):
        n[0] += (a[1] - b[1]) * (a[2] + b[2])
        n[1] += (a[2] - b[2]) * (a[0] + b[0])
        n[2] += (a[0] - b[0]) * (a[1] + b[1])
    return unit((n[0], n[1], n[2]))


@dataclass
class Sheet:
    """body: polygons of one plane with their colour, the first ones decide the outline. marks: paint on it, cut by the outline. lit=None: the sun decides."""

    body: list[tuple[list[P3], str]]
    marks: list[tuple[list[P3], str]] = field(default_factory=list)
    casts: bool = True
    takes: bool = True
    figure: Callable[[str], Element] | None = None                             # a drawing (a character) that throws its silhouette from this plane, but is painted apart


def edge(width: float, blue: str = BLUE, ember: str = EMBER, peach: str = PEACH) -> Effect:
    """The colours of a shadow by the distance to its edge: peach fading outside, ember at the edge, blue from `width` px inwards."""
    from vectorframes.colour import mix, rgb

    def make(b, src: str, t: float) -> str:
        soft = b.blur(src, width / 2)
        far = b.matrix(soft, (0, 0, 0, 1, 0), (0, 0, 0, 1, 0), (0, 0, 0, 1, 0), (0, 0, 0, 0, 1))       # its alpha, read as a colour
        steps = [rgb(c) for c in (peach, peach, mix(peach, ember, 0.4), ember, mix(ember, blue, 0.62), blue, blue)]
        curve = "".join(f'<feFunc{c} type="table" tableValues="{" ".join(f"{s[i]:.3f}" for s in steps)}"/>' for i, c in enumerate("RGB"))
        paint = b.add("feComponentTransfer", curve, in_=far)
        inside = b.both(paint, src, "in")
        halo = b.both(b.flood(peach, 1.0), b.matrix(soft, (1, 0, 0, 0, 0), (0, 1, 0, 0, 0), (0, 0, 1, 0, 0), (0, 0, 0, 1.3, 0)), "in")
        return b.merge(halo, inside)

    return Effect(make, reach=width * 2)


class Place:
    def __init__(self, space: Space, sun: P3, *, rim: float = 16) -> None:
        self.space, self.sun, self.rim, self.sheets = space, unit(sun), rim, []

    # ------------------------------------------------------------------ building
    def add(self, *body: tuple[list[P3], str], marks: Sequence[tuple[list[P3], str]] = (), **kw) -> Sheet:
        self.sheets.append(Sheet(list(body), list(marks), **kw))
        return self.sheets[-1]

    def box(self, x: float, y: float, z: float, w: float, h: float, d: float, color: str, side: str | None = None, top: str | None = None, marks: Sequence[tuple[list[P3], str]] = (), **kw) -> None:
        """x, y, z: the near lower left corner. The faces that look away from the viewer only throw shadow; `marks` go on the front."""
        a, b, e, f, g, i = x, x + w, y, y + h, z, z + d
        faces = [([(a, e, i), (b, e, i), (b, f, i), (a, f, i)], (0, 0, 1), color), ([(a, e, g), (b, e, g), (b, e, i), (a, e, i)], (0, -1, 0), side or color), ([(a, f, g), (b, f, g), (b, f, i), (a, f, i)], (0, 1, 0), top or color),
                 ([(a, e, g), (a, e, i), (a, f, i), (a, f, g)], (-1, 0, 0), side or color), ([(b, e, g), (b, e, i), (b, f, i), (b, f, g)], (1, 0, 0), side or color), ([(a, e, g), (b, e, g), (b, f, g), (a, f, g)], (0, 0, -1), color)]
        for p, n, c in faces:
            seen = dot(n, tuple(q - r for q, r in zip(self.eye, p[0], strict=True))) > 1e-6
            if seen or n == (0, 0, 1) or dot(n, self.sun) < 0:                   # the faces towards the sun throw even when nobody sees them: without them light slips under a shelf
                self.sheets.append(Sheet([(p, c)], list(marks) if n == (0, 0, -1) else [], takes=seen, **kw))
                self.sheets[-1].seen = seen

    @property
    def eye(self) -> P3:
        return 0.0, self.space.eye, 0.0

    # ------------------------------------------------------------------ light
    def lit(self, s: Sheet) -> bool:
        return dot(self._facing(s), self.sun) < -0.02

    def _facing(self, s: Sheet) -> P3:
        p = s.body[0][0]
        n = normal(p)
        return n if dot(n, tuple(a - b for a, b in zip(self.eye, p[0], strict=True))) > 0 else (-n[0], -n[1], -n[2])

    def thrown(self, p: Sequence[P3], n: P3, o: P3) -> list[P3]:
        """The shadow of a polygon on the plane through `o`: only the part of it that is on the sunny side."""
        eps, k, out = 0.02, dot(n, self.sun), []
        d = [dot(n, (q[0] - o[0], q[1] - o[1], q[2] - o[2])) - eps for q in p]
        for i, a in enumerate(p):
            j = (i + 1) % len(p)
            if d[i] >= 0:
                out.append((a, d[i]))
            if (d[i] >= 0) != (d[j] >= 0):
                u = d[i] / (d[i] - d[j])
                out.append((tuple(a[c] + (p[j][c] - a[c]) * u for c in range(3)), 0.0))
        return [tuple(a[c] - self.sun[c] * h / k for c in range(3)) for a, h in out] if len(out) > 2 else []

    def shade_of(self, s: Sheet, tag: str = "a") -> tuple[str, list[Element]]:
        """Path of everything thrown on this sheet, and the figures that throw on it, already in their place."""
        n, o = self._facing(s), s.body[0][0][0]
        box = _box("".join(self.space.outline(p) for p, _ in s.body))
        d, figures = "", []
        for c in self.sheets:
            if c is s or not c.casts:
                continue
            for p, _ in c.body:
                q = self.thrown(p, n, o)
                line = self.space.outline(q) if q else ""
                if line and _meet(_box(line), box):
                    if c.figure is None:
                        d += _same_way(line)
                    else:
                        figures.append(self._figure(c, n, o, f"{tag}{self.sheets.index(s)}"))
        return d, figures

    def _figure(self, c: Sheet, n: P3, o: P3, tag: str) -> Element:
        """A character is flat: its shadow is itself, sheared by the matrix that the sun gives. body[0] of its sheet is a, b, c, d around the drawing: foot left, foot right, up."""
        (a, b, _, e), (w, h) = c.body[0][0], c.size
        go = lambda p: self.space.point(*tuple(p[i] - self.sun[i] * dot(n, tuple(q - r for q, r in zip(p, o, strict=True))) / dot(n, self.sun) for i in range(3)))
        A, B, E = go(a), go(b), go(e)
        m = ((B[0] - A[0]) / w, (B[1] - A[1]) / w, (A[0] - E[0]) / h, (A[1] - E[1]) / h, A[0], A[1])
        return _Sheared(f"{tag}_fig", c.figure(tag), m, w / 2)

    # ------------------------------------------------------------------ painting
    def elements(self, prefix: str = "p", shadows: bool = True) -> list[Element]:
        out: list[Element] = []
        for i, s in enumerate(self.sheets):
            name = f"{prefix}{i}"
            if s.figure is not None or not getattr(s, "seen", True):
                continue
            shape = "".join(_grown(self.space.outline(p)) for p, _ in s.body)           # half a pixel more: neighbours overlap and no seam of what is behind shows
            if not shape or not _meet(_box(shape), (0, 0, 1080, 1920)):
                continue
            g = Group(name, clip=Path(f"{name}_c", d=shape) if s.marks else None)
            for k, (p, c) in enumerate([*s.body, *s.marks]):
                if line := _grown(self.space.outline(p)) if k < len(s.body) else self.space.outline(p):
                    g.add(Path(f"{name}_{k}", d=line, fill=c))
            out.append(g)
            if not (shadows and s.takes):
                continue
            if not self.lit(s):
                out += [Blend(f"{name}_dark", [Path(f"{name}_full", d=shape, fill=BLUE)], "multiply"), Path(f"{name}_veil", d=shape, fill=VEIL, opacity=VEILED)]
                continue
            d, figures = self.shade_of(s)
            if d or figures:
                stuff = [*([Path(f"{name}_sh", d=d, fill="#000")] if d else []), *figures]
                x0, y0, x1, y1 = _box(shape)
                flat = abs(self._facing(s)[1]) > 0.7
                rim = self.rim * (0.3 if figures else 0.55 if flat else 1)                          # the floor is seen almost edge on: so is the edge of its shadows
                m = rim * 3
                area = (max(-m, x0 - m), max(-m, y0 - m), min(1080 + m, x1 + m) - max(-m, x0 - m), min(1920 + m, y1 + m) - max(-m, y0 - m))
                small = min(x1 - x0, y1 - y0) < rim * 2.4                # on a thin bar there is no room for an edge
                paint = stuff if small and not figures else [Shader(f"{name}_edge", stuff, edge(rim), area=area)]
                if small and not figures:
                    paint[0].fill = BLUE
                out.append(Blend(f"{name}_shade", paint, "multiply", clip=Path(f"{name}_sc", d=shape)))
                veil = [*([Path(f"{name}_vs", d=d, fill=VEIL)] if d else []), *([Shader(f"{name}_vf", self.shade_of(s, "v")[1], Effect(lambda b, src, t: b.both(b.flood(VEIL, 1.0), src, "in"), reach=0), area=area)] if figures else [])]
                out.append(Group(f"{name}_veil", children=veil, opacity=VEILED, clip=Path(f"{name}_vc", d=shape)))
        return out


class _Sheared(Group):
    def __init__(self, id: str, child: Element, m: tuple[float, ...], shift: float) -> None:
        super().__init__(id, children=[child])
        self.m, self.shift = m, shift

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        return f'<g transform="matrix({" ".join(f"{v:.5f}" for v in self.m)}) translate({self.shift:.2f} 0)">{super()._shape(t, prefix)}</g>'


def _box(d: str) -> tuple[float, float, float, float]:
    n = [float(v) for v in d.replace("M", " ").replace("L", " ").replace("Z", " ").split()]
    return (min(n[::2]), min(n[1::2]), max(n[::2]), max(n[1::2])) if n else (1e9, 1e9, -1e9, -1e9)


def _meet(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _grown(d: str, by: float = 0.6) -> str:
    """The outline moved outwards by a hair."""
    if not d:
        return d
    n = [float(v) for v in d[1:-1].replace("L", " ").split()]
    q = list(zip(n[::2], n[1::2], strict=True))
    p = [a for a, before in zip(q, [q[-1], *q[:-1]], strict=True) if a != before]
    if len(p) < 3:
        return d
    turn = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, [*p[1:], p[0]], strict=True)) >= 0 else -1
    out = []
    for i, (x, y) in enumerate(p):
        (ax, ay), (bx, by_) = p[i - 1], p[(i + 1) % len(p)]
        u, v = math.hypot(x - ax, y - ay), math.hypot(bx - x, by_ - y)
        nx, ny = (y - ay) / u + (by_ - y) / v, -(x - ax) / u - (bx - x) / v
        k = by * 2 / max(nx * nx + ny * ny, 0.5) * turn
        out.append(f"{x + nx * k:.1f} {y + ny * k:.1f}")
    return "M" + "L".join(out) + "Z"


def _same_way(d: str) -> str:
    """All outlines turn the same way, so that shadows that overlap add up and never cancel (nonzero)."""
    n = [float(v) for v in d[1:-1].replace("L", " ").split()]
    p = list(zip(n[::2], n[1::2], strict=True))
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, [*p[1:], p[0]], strict=True))
    return d if area >= 0 else "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in reversed(p)) + "Z"
