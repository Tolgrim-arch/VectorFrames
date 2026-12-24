"""Rooms and furniture for a `Place`: methods like those of place_pieces.py (`p.room(...)`, `p.table(...)`).

Every piece of furniture is placed by the middle of its front, `x` and `z`, with `turn` (0 its front looks at the viewer, -90 to the right, 90 to the left) and `y` when it stands on something.
Sizes are those of real things, in metres. As in the rest, no light here: colours of daylight and geometry."""

from __future__ import annotations

import itertools
import math
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, Any

from vectorframes.colour import mix, shadow

if TYPE_CHECKING:
    from vectorframes.places import Face, Place

WOOD, DARK, PALE, CREAM, INK, CORAL, TEAL, BUTTER, STEEL, WHITE = "#c08a5e", "#80594e", "#e0bd8c", "#fbf0d8", "#4b4a63", "#e0705a", "#6fb3a6", "#efc46c", "#b9c3cf", "#f3f1ec"
GOODS = (CORAL, TEAL, BUTTER, "#7f9fc9", "#f0d9b2", "#8fb35c", "#d98a9a", "#9a86b8", CREAM)
Hole = tuple[float, float, float, float]
FURNITURE: dict[str, Callable[..., Any]] = {}


def piece(f: Callable[..., Any]) -> Callable[..., Any]:
    """A piece that stands somewhere: it is drawn around its own origin, the middle of its front on the floor."""
    def put(self: Place, x: float = 0.0, z: float = 0.0, *a: Any, y: float = 0.0, turn: float = 0.0, **k: Any) -> Any:
        with self.at(x, z, turn, y):
            return f(self, *a, **k)

    put.__name__, put.__doc__ = f.__name__, f.__doc__
    FURNITURE[f.__name__] = put
    return put


def method(f: Callable[..., Any]) -> Callable[..., Any]:
    FURNITURE[f.__name__] = f
    return f


def light(c: str, k: float = 0.22) -> str:
    return mix(c, "#ffffff", k)


def pieces(u0: float, v0: float, u1: float, v1: float, holes: Sequence[Hole]) -> list[Hole]:
    """A rectangle without its holes, as rectangles."""
    us = sorted({u0, u1, *(min(max(h[k], u0), u1) for h in holes for k in (0, 2))})
    out = []
    for a, b in itertools.pairwise(us):
        inside, v = sorted((h[1], h[3]) for h in holes if h[0] <= a + 1e-9 and h[2] >= b - 1e-9), v0
        for lo, hi in [*inside, (v1, v1)]:
            if lo > v + 1e-6:
                out.append((a, v, b, lo))
            v = max(v, hi)
    return out


# ----------------------------------------------------------------------------- the room
@method
def room(self: Place, a: float, b: float, d: float, h: float, floor: str | Sequence[Face] = "boards", wall: str = "#f3dfbb", ceiling: str = "#e9d5b2", *, left: Sequence[Hole] = (), right: Sequence[Hole] = (),
         back: Sequence[Hole] = (), front: float = -1.4, side: str | None = None, low: tuple[float, str] | None = None, marks: Sequence[Face] = (), over: Sequence[Face] = ()) -> None:
    """Floor, three walls and a ceiling, from x a to x b, with the back wall at z d and the ceiling at h; the wall behind the viewer is there, unseen, so that the sun enters only by the holes.
    left, right: holes in the side walls, (z0, y0, z1, y1); back: (x0, y0, x1, y1). Frame them with `sash`, `shoji` or `doorway`. floor: "boards", "tatami", "tiles", or marks of your own over a cream floor.
    low: height and colour of a wooden base along the walls. marks, over: paint on the back wall and on the ceiling."""
    side = side or shadow(wall, 0.06)
    self.deep = max(self.placed((x, 0, d))[0] * self.space.s + self.placed((x, 0, d))[2] * self.space.c for x in (a, b))      # where the outside begins, for the weather
    kind = floor if isinstance(floor, str) else "own"
    base = {"boards": "#c1895c", "tatami": "#cfc48d", "tiles": "#e4e2da"}.get(kind, "#e8d8bd")
    self.add((self.lay(a, front, b, d), base), marks=floor if kind == "own" else FLOORS[kind](self, a, b, 0.4, d), casts=False)
    base = lambda u0, u1, at: [(at(q), low[1]) for q in ((u0, 0, u1, low[0]),)] + [(at((u0, low[0], u1, low[0] + 0.05)), shadow(low[1], 0.3))] if low else []
    wide = lambda q: self.front(q[0], q[1], q[2], q[3], d)
    self.add(*((wide(q), wall) for q in pieces(a, 0, b, h, back)), marks=[*base(a, b, wide), *(self.streaks(16, a, b, 0.2, h, d, wall)), *marks])
    for x, holes in ((a, left), (b, right)):
        deep = lambda q, x=x: [(x, q[1], q[0]), (x, q[1], q[2]), (x, q[3], q[2]), (x, q[3], q[0])]
        self.add(*((deep(q), side) for q in pieces(front, 0, d, h, holes)), marks=base(front, d, deep))
    self.add((self.lay(a, front, b, d, h), ceiling), marks=over)
    self.add((self.front(a, 0, b, h, front), INK), takes=False, seen=False)
    unseen = lambda q: self.add((q, INK), takes=False, seen=False)               # a second skin outside: where two walls meet, a line of sun would slip in
    unseen(self.lay(a - 0.5, front, b + 0.5, d + 0.5, h + 0.12))
    for x, holes in ((a - 0.08, left), (b + 0.08, right)):
        z = max((q[2] for q in holes), default=d - 1.2)
        for z0, z1 in ((z + 0.15, d + 0.5), (front - 0.2, min((q[0] for q in holes), default=front) - 0.15)):
            if z1 > z0:
                unseen([(x, -0.4, z0), (x, -0.4, z1), (x, h + 0.4, z1), (x, h + 0.4, z0)])
        top, low_ = max((q[3] for q in holes), default=h - 0.3), min((q[1] for q in holes), default=0.3)
        unseen([(x, top + 0.12, front), (x, top + 0.12, d + 0.3), (x, h + 0.4, d + 0.3), (x, h + 0.4, front)])
        unseen([(x, -0.4, front), (x, -0.4, d + 0.3), (x, max(low_ - 0.12, 0.0), d + 0.3), (x, max(low_ - 0.12, 0.0), front)])


@method
def streaks(self: Place, n: int, a: float, b: float, c: float, d: float, z: float, color: str, k: float = 0.16) -> list[Face]:
    """n large, quiet touches of other tones on a wall that faces the viewer."""
    r = self.r
    return [(self.wobble(self.front(x := r.uniform(a, b - 0.3), y := r.uniform(c, d - 0.1), min(b, x + r.uniform(0.25, 0.9)), min(d, y + r.uniform(0.05, 0.16)), z), 0.02), mix(color, r.choice(("#ffffff", "#e79a62", "#7c8fb8")), r.uniform(0.04, k))) for _ in range(n)]


def boards(p: Place, a: float, b: float, g: float, d: float, color: str = "#c1895c", wide: float = 0.19) -> list[Face]:
    r, out, x = p.r, [], a
    while x < b:
        z = g - r.uniform(0, 1.4)
        while z < d:
            n = r.uniform(1.0, 1.9)
            out.append((p.lay(x, max(g, z), min(b, x + wide - 0.008), min(d, z + n - 0.012)), mix(color, r.choice(("#f3cf9c", "#8f5b45", "#d49b6a", "#a7705a")), r.uniform(0.08, 0.42))))
            z += n
        x += wide
    return out


def tatami(p: Place, a: float, b: float, g: float, d: float) -> list[Face]:
    """Mats of 0.9 by 1.8, side by side in rows that turn, with their borders of cloth."""
    r, out, edge = p.r, [], "#5d6f5c"
    z, row = d, 0
    while z > g - 1:
        n = 0.9 if row % 2 else 1.8
        w = 1.8 if row % 2 else 0.9
        x = a
        while x < b:
            x1, z0 = min(b, x + w), z - n
            out.append((p.lay(x, z0, x1, z), mix("#d5ca92", r.choice(("#fff3c4", "#a9b07a", "#e6c98a")), r.uniform(0.05, 0.35))))
            for k in range(1, 3 if n < 1 else 5):
                out.append((p.lay(x + 0.05, z0 + n * k / (3 if n < 1 else 5), x1 - 0.05, z0 + n * k / (3 if n < 1 else 5) + 0.008), "#c0b57e"))
            out += [(p.lay(x, z0, x1, z0 + 0.035), edge), (p.lay(x, z - 0.035, x1, z), edge)] if w > n else [(p.lay(x, z0, x + 0.035, z), edge), (p.lay(x1 - 0.035, z0, x1, z), edge)]
            x += w
        z -= n
        row += 1
    return out


def square_tiles(p: Place, a: float, b: float, g: float, d: float, size: float = 0.42, colors: Sequence[str] = ("#ebe7dd", "#dcdcd8")) -> list[Face]:
    r = p.r
    return [(p.lay(a + i * size, g + j * size, min(b, a + (i + 1) * size - 0.012), min(d, g + (j + 1) * size - 0.012)), mix(colors[(i + j) % len(colors)], r.choice(("#ffffff", "#b7c4cf", "#e8c9a4")), r.uniform(0.0, 0.22)))
            for i in range(math.ceil((b - a) / size)) for j in range(math.ceil((d - g) / size))]


FLOORS = {"boards": boards, "tatami": tatami, "tiles": square_tiles}


@method
def wall_tiles(self: Place, a: float, b: float, c: float, d: float, z: float, size: float = 0.2, color: str = "#dfe9e6", tall: float = 1.0) -> list[Face]:
    """Marks: glazed tiles on a wall that faces the viewer. With `on_side` they go to the other walls."""
    r = self.r
    n, m = math.ceil((b - a) / size), math.ceil((d - c) / (size * tall))
    return [(self.front(a + i * size, c + j * size * tall, min(b, a + (i + 1) * size - 0.01), min(d, c + (j + 1) * size * tall - 0.01), z), mix(color, r.choice(("#ffffff", "#9fc3c4", "#f0dcc0")), r.uniform(0.0, 0.3))) for i in range(n) for j in range(m)]


# ----------------------------------------------------------------------------- what goes in the holes, and what hangs on walls
@piece
def sash(self: Place, w: float, h: float, cols: int = 2, rows: int = 2, color: str = WOOD, thick: float = 0.06, deep: float = 0.08, sill: bool = True) -> None:
    """The frame of a window without glass: the sun goes through and draws its bars on the floor. (x, z): the middle of its base; on a wall of the left, turn=-90."""
    t = thick
    for x in (-w / 2, w / 2 - t):
        self.box(x, 0, 0, t, h, deep, color, side=shadow(color, 0.2))
    for y in (0, h - t):
        self.box(-w / 2, y, 0, w, t, deep, color, top=light(color))
    for i in range(1, cols):
        self.box(-w / 2 + w * i / cols - t * 0.3, t, deep * 0.3, t * 0.6, h - 2 * t, deep * 0.5, color, side=shadow(color, 0.2))
    for j in range(1, rows):
        self.box(-w / 2 + t, h * j / rows - t * 0.3, deep * 0.3, w - 2 * t, t * 0.6, deep * 0.5, color, top=light(color))
    if sill:
        self.box(-w / 2 - 0.05, -0.05, -0.1, w + 0.1, 0.05, 0.2, light(color, 0.1), top=light(color, 0.35))


@piece
def shoji(self: Place, w: float, h: float, cols: int = 3, rows: int = 5, color: str = "#9a6a50", foot: float = 0.0, on: float = 0.6) -> None:
    """A sliding screen of paper. By day the light goes through it; foot: height of its wooden base."""
    paper = self.glow("#fbf1da", "#ffe0a3", on)
    marks = [(self.front(-w / 2, 0, w / 2, h, 0.02), color), (self.front(-w / 2 + 0.05, foot + 0.05, w / 2 - 0.05, h - 0.05, 0.02), paper)]
    if foot:
        marks.append((self.front(-w / 2 + 0.05, 0.05, w / 2 - 0.05, foot, 0.02), light(color, 0.14)))
    marks += [(self.front(-w / 2 + w * i / cols - 0.008, foot, -w / 2 + w * i / cols + 0.008, h, 0.02), color) for i in range(1, cols)]
    marks += [(self.front(-w / 2, foot + (h - foot) * j / rows - 0.008, w / 2, foot + (h - foot) * j / rows + 0.008, 0.02), color) for j in range(1, rows)]
    self.add((self.front(-w / 2, 0, w / 2, h, 0.02), color), marks=marks)
    self.add((self.lay(-w / 2, 0.02, w / 2, 0.055, h), light(color)))


@piece
def frame(self: Place, w: float, h: float, kind: str = "hill", color: str = DARK) -> None:
    """A picture on a wall, 2 cm out of it. kind: "hill", "wave", "flower", "notes", "map", "eye"."""
    z, r = -0.025, self.r
    f = lambda a, b, c, d: self.front(-w / 2 + a * w, b * h, -w / 2 + c * w, d * h, z)
    disc = lambda u, v, q, n=18: [(-w / 2 + u * w + math.cos(math.tau * k / n) * q * h, v * h + math.sin(math.tau * k / n) * q * h, z) for k in range(n)]
    at = lambda *ps: [(-w / 2 + u * w, v * h, z) for u, v in ps]
    marks: list[Face] = [(f(0.06, 0.06, 0.94, 0.94), CREAM)]
    if kind == "hill":
        marks += [(f(0.06, 0.06, 0.94, 0.94), "#9cc9d8"), (disc(0.72, 0.72, 0.1), CORAL), (at((0.06, 0.2), (0.45, 0.78), (0.9, 0.2)), "#5f7fa8"), (at((0.36, 0.64), (0.45, 0.78), (0.53, 0.66), (0.48, 0.61), (0.44, 0.66), (0.40, 0.6)), CREAM), (f(0.06, 0.06, 0.94, 0.26), "#7fb08a")]
    elif kind == "wave":
        marks += [(f(0.06, 0.06, 0.94, 0.94), "#f3e2bd"), (disc(0.3, 0.68, 0.13), CORAL), *((at((0.06, 0.06), (0.06, v), (0.25, v + 0.12), (0.45, v), (0.65, v + 0.12), (0.94, v), (0.94, 0.06)), c) for v, c in ((0.42, "#7fb7c4"), (0.28, "#4f86ad"), (0.14, "#3d5f8c")))]
    elif kind == "flower":
        marks += [(at((0.48, 0.06), (0.53, 0.06), (0.54, 0.55), (0.49, 0.55)), "#5f9069"), *((disc(0.5 + math.cos(k * 1.257) * 0.17, 0.6 + math.sin(k * 1.257) * 0.12, 0.095), CORAL if k % 2 else "#ee9a86") for k in range(5)), (disc(0.5, 0.6, 0.07), BUTTER)]
    elif kind == "map":
        marks += [(f(0.06, 0.06, 0.94, 0.94), "#cfe3e4"), *((disc(r.uniform(0.2, 0.8), r.uniform(0.2, 0.8), r.uniform(0.07, 0.17), 7), c) for c in ("#a9c587", "#c9d59a", "#a9c587", "#e6d3a0")), (at((0.1, 0.3), (0.9, 0.7), (0.9, 0.72), (0.1, 0.32)), CORAL)]
    elif kind == "eye":
        marks += self.write("E", 0, h * 0.62, z, h * 0.24, INK) + self.write("FPT", 0, h * 0.4, z, h * 0.15, INK) + self.write("LZDH", 0, h * 0.22, z, h * 0.1, INK)
    else:
        marks += [(f(0.14, 0.82 - 0.11 * k, r.uniform(0.5, 0.86), 0.85 - 0.11 * k), CORAL if k == 0 else "#8a88a0") for k in range(6)]
    self.box(-w / 2, 0, z, w, h, 0.025, color, top=light(color), marks=marks)


@piece
def curtain(self: Place, w: float, h: float, color: str = TEAL, folds: int = 6, gather: float = 1.0) -> None:
    """Cloth in folds that hangs from its base line at y (its top at y + h)."""
    n, r = folds * 2, self.r
    for i in range(n):
        x0, x1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
        z0, z1 = (0.0, -0.05) if i % 2 else (-0.05, 0.0)
        lo = r.uniform(-0.01, 0.01)
        self.add(([(x0 * gather, lo, z0), (x1 * gather, lo, z1), (x1, h, z1), (x0, h, z0)], mix(color, "#ffffff" if i % 2 else INK, 0.10)))


@piece
def noren(self: Place, w: float, h: float, color: str = "#4a679f", text: str = "", n: int = 3, ink: str = CREAM, on: float = 1.0) -> None:
    """The short curtain of a Japanese door: n cloths from a bar, with a letter on each one, or a ring. y: the lower edge of the cloths."""
    self.box(-w / 2 - 0.08, h, -0.012, w + 0.16, 0.025, 0.025, PALE)
    for i in range(n):
        x0, x1, k = -w / 2 + w * i / n + 0.008, -w / 2 + w * (i + 1) / n - 0.008, self.r.uniform(-0.02, 0.02)
        m, c = (x0 + x1) / 2, self.glow(color, mix(color, "#ffcf8a", 0.22), on)
        big = min(x1 - x0, h) * 0.62
        sign = self.write(text[i % len(text)], m, h * 0.52 - big * 0.4, 0, big, ink) if text else [([(m + math.cos(math.tau * j / 22) * big * q, h * 0.5 + math.sin(math.tau * j / 22) * big * q, 0) for j in range(22)], cc) for q, cc in ((0.45, ink), (0.32, c), (0.17, ink))]
        self.add(([(x0 + k, 0.01, 0), (x1 + k, -0.01, 0), (x1, h, 0), (x0, h, 0)], c), marks=sign)


# ----------------------------------------------------------------------------- lamps of a room
@piece
def ceiling_lamp(self: Place, r: float = 0.3, h: float = 0.2, drop: float = 0.4, color: str = CREAM, night: str = "#ffe6ad", reach: float = 4.6, day: float = 0.5, power: float = 0.95, light: bool = True) -> None:
    """A lamp that hangs from y (the ceiling). In a room it is needed also by day: with little power it stands for the light that comes from everywhere, and it gives everything a soft shadow at its foot."""
    from vectorframes.places import Glow

    on = self.light.lamps > 0.3
    c = Glow(night if on else shadow(color, 0.07))
    self.box(-0.008, -drop, -0.008, 0.016, drop, 0.016, INK, casts=False)
    self.drum(0, -drop - h, 0, r * 0.82, h, c, top=c, r2=r, n=16, casts=False, bands=((0.0, 0.06, INK), (0.94, 1.0, INK)))
    if light:
        self.lamp(0, -0.06, 0, "#ffd9a0" if on else "#fff3e4", reach=reach, power=power if on else day, always=True)      # from the ceiling: a shade of paper lets the light out by all its sides
        self.lamp(0, -drop - h * 0.5, 0, "#ffd9a0", reach=2.4, power=0.6, aim=(0, 1, 0), shadows=False)


@piece
def tube(self: Place, w: float = 1.2, d: float = 0.16, night: str = "#fdfbef", reach: float = 4.6, day: float = 0.7, power: float = 0.95, color: str = "#fff8ea", light: bool = True) -> None:
    """A white tube on the ceiling (y): shops, offices, hospitals. It is always on."""
    from vectorframes.places import Glow

    self.box(-w / 2 - 0.04, -0.05, -0.02, w + 0.08, 0.05, d + 0.04, WHITE, casts=False)
    self.box(-w / 2, -0.09, 0, w, 0.045, d, Glow(night), casts=False)
    if light:
        self.lamp(0, -0.14, d / 2, color, reach=reach, power=power if self.light.lamps > 0.3 else day, always=True)


@piece
def paper_lamp(self: Place, r: float = 0.16, h: float = 0.42, color: str = CREAM, reach: float = 2.4, lit: bool = True) -> None:
    """A lamp of paper on the floor or on a table, that is on at night."""
    c = self.glow(color, "#ffdf9e")
    self.box(-r, 0, 0, 2 * r, h, 2 * r, c, side=c, top=c, marks=[(self.front(-r, h * k, r, h * k + 0.014, 0), DARK) for k in (0, 0.33, 0.66, 0.96)] + [(self.front(-r + 2 * r * k, 0, -r + 2 * r * k + 0.014, h, 0), DARK) for k in (0, 0.5, 0.94)], casts=False)
    if lit:
        self.lamp(0, h * 0.6, -0.06, "#ffcf8a", reach=reach, power=0.8, aim=(0, -0.5, -0.85))


# ----------------------------------------------------------------------------- things of any house
@piece
def table(self: Place, w: float = 1.2, d: float = 0.75, h: float = 0.72, color: str = WOOD, thick: float = 0.05, leg: float = 0.06, apron: bool = True) -> None:
    """A table; h=0.34, a low one for cushions."""
    self.box(-w / 2, h - thick, 0, w, thick, d, color, side=shadow(color, 0.12), top=light(color))
    c = shadow(color, 0.2)
    for x in (-w / 2 + 0.05, w / 2 - 0.05 - leg):
        for z in (0.05, d - 0.05 - leg):
            self.box(x, 0, z, leg, h - thick, leg, c)
    if apron:
        self.box(-w / 2 + 0.06, h - thick - 0.08, 0.06, w - 0.12, 0.08, 0.03, c)


@piece
def chair(self: Place, color: str = WOOD, seat: str = CORAL, h: float = 0.44, w: float = 0.42, back: float = 0.42) -> None:
    """A chair that looks at the viewer, with its back away."""
    c = shadow(color, 0.12)
    for x in (-w / 2, w / 2 - 0.04):
        self.box(x, 0, 0, 0.04, h, 0.04, c)
        self.box(x, 0, w - 0.04, 0.04, h + back, 0.04, c)
    self.box(-w / 2, h - 0.03, 0, w, 0.03, w, color)
    self.box(-w / 2 + 0.015, h, 0.015, w - 0.03, 0.04, w - 0.06, seat, top=light(seat, 0.18))
    for y in (h + back * 0.42, h + back * 0.82):
        self.box(-w / 2 + 0.04, y, w - 0.035, w - 0.08, 0.075, 0.025, color, top=light(color))


@piece
def stool(self: Place, h: float = 0.6, r: float = 0.17, seat: str = CORAL, color: str = DARK) -> None:
    for x, z in ((-0.7, 0.3), (0.7, 0.3), (-0.7, 1.7), (0.7, 1.7)):
        self.box(x * r - 0.018, 0, z * r, 0.036, h - 0.05, 0.036, color)
    self.drum(0, h - 0.06, r, r, 0.06, seat, top=light(seat, 0.18), n=16)


@piece
def cushion(self: Place, w: float = 0.55, color: str = "#5f7fa8", h: float = 0.07) -> None:
    """A flat cushion to sit on the floor."""
    self.box(-w / 2, 0, 0, w, h, w, color, top=light(color, 0.14))
    self.add(([(-0.03, h + 0.002, w / 2 - 0.03), (0.03, h + 0.002, w / 2 - 0.03), (0.03, h + 0.002, w / 2 + 0.03), (-0.03, h + 0.002, w / 2 + 0.03)], CREAM), casts=False)


@method
def goods(self: Place, a: float, b: float, y: float, h: float, z: float, kind: str = "boxes", colors: Sequence[str] = GOODS, gap: float = 0.0, on: float = 0.0) -> None:
    """A row of things that stand at height y from x a to x b, one sheet each, up to h high. kind: "boxes", "bottles", "books", "cups", "bags", "cans", "plates", "jars".
    on=1: inside a shop seen from the street, where the light of the shop reaches them at night."""
    warm = lambda c: self.glow(c, mix(c, "#ffd58a", 0.28), on)
    r, x = self.r, a
    while x < b - 0.02:
        c = r.choice(colors)
        w = {"boxes": r.uniform(0.09, 0.2), "bottles": 0.075, "books": r.uniform(0.025, 0.055), "cups": 0.1, "bags": r.uniform(0.13, 0.19), "cans": 0.07, "plates": 0.17, "jars": 0.11}[kind] * min(1.6, max(0.6, h / 0.3))
        x1 = x + w
        if x1 > b:
            break
        t = h * {"boxes": r.uniform(0.55, 0.95), "books": r.uniform(0.7, 0.98), "bags": r.uniform(0.75, 0.92), "bottles": 0.92, "cups": 0.42, "cans": 0.5, "plates": 0.3, "jars": 0.6}[kind]
        f = lambda p, q, s, u, x=x, w=w, t=t: self.front(x + w * p, y + t * q, x + w * s, y + t * u, z)
        at = lambda *ps, x=x, w=w, t=t: [(x + w * u, y + t * v, z) for u, v in ps]
        pale, marks = light(c, 0.55), []
        if kind == "bottles":
            body = at((0.05, 0), (0.95, 0), (0.95, 0.62), (0.66, 0.8), (0.66, 1), (0.34, 1), (0.34, 0.8), (0.05, 0.62))
            marks = [(f(0.05, 0.2, 0.95, 0.46), pale), (f(0.3, 0.92, 0.7, 1), INK)]
        elif kind == "bags":
            body = at((0.03, 0.0), (0.97, 0.0), (0.9, 0.5), (0.98, 0.97), (0.5, 0.93), (0.02, 0.97), (0.1, 0.5))
            marks = [(f(0.2, 0.3, 0.8, 0.62), pale)]
        elif kind == "cups":
            body, marks = at((0.18, 0), (0.82, 0), (0.95, 1), (0.05, 1)), [(f(0, 0.7, 1, 0.86), pale)]
        elif kind == "plates":
            body, marks = at((0.3, 0), (0.7, 0), (1, 1), (0, 1)), [(f(0, 0.55, 1, 0.75), pale)]
        elif kind == "jars":
            body, marks = f(0.06, 0, 0.94, 0.9), [(f(0.06, 0.78, 0.94, 0.9), DARK), (f(0.2, 0.2, 0.8, 0.55), pale)]
        elif kind == "cans":
            body, marks = f(0.04, 0, 0.96, 1), [(f(0, 0.3, 1, 0.65), pale), (f(0, 0.92, 1, 1), STEEL)]
        elif kind == "books":
            body, marks = f(0.02, 0, 0.98, 1), [(f(0, 0.74, 1, 0.82), pale)]
        else:
            body, marks = f(0.02, 0, 0.98, 1), [(f(0.14, r.uniform(0.2, 0.4), 0.86, r.uniform(0.6, 0.8)), pale)]
        self.add((body, warm(c)), marks=[(q, warm(k)) for q, k in marks], casts=w > 0.03)
        x = x1 + gap


@piece
def shelf(self: Place, w: float = 1.0, h: float = 1.8, d: float = 0.32, rows: int = 4, color: str = WOOD, stuff: Sequence[str] = ("books", "boxes"), back: str | None = None, colors: Sequence[str] = GOODS, foot: float = 0.08, deep: float = 0.05, sides: bool = True) -> None:
    """Shelves full of things: `stuff` is the kind of `goods` of each row, from the lowest, repeated."""
    t = 0.03
    self.add((self.front(-w / 2, 0, w / 2, h, d), back or shadow(color, 0.28)))
    if sides:
        for x in (-w / 2, w / 2 - t):
            self.box(x, 0, 0, t, h, d, color, side=shadow(color, 0.12))
    gap = (h - foot - t) / rows
    self.box(-w / 2, 0, 0.02, w, foot, d - 0.03, shadow(color, 0.3))
    for i in range(rows + 1):
        self.box(-w / 2 + t, foot + i * gap, 0, w - 2 * t, t, d, light(color, 0.12), top=light(color, 0.3))
        if i < rows and stuff[i % len(stuff)]:
            self.goods(-w / 2 + t + 0.02, w / 2 - t - 0.02, foot + i * gap + t, gap - t - 0.03, deep, stuff[i % len(stuff)], colors)


@piece
def cabinet(self: Place, w: float = 1.0, h: float = 0.85, d: float = 0.5, color: str = WOOD, doors: int = 2, drawers: int = 0, top: str | None = None, knob: str = INK, thick: float = 0.04) -> None:
    """A cabinet with doors, or drawers on top of them; also a kitchen counter or a wardrobe."""
    marks: list[Face] = []
    cut = h - thick - (0.2 * drawers if doors else h - 0.12)
    face = lambda a, b, c, e, k: [(self.front(a + 0.012, b + 0.012, c - 0.012, e - 0.012, 0), light(color, k))]
    for i in range(doors):
        a, b = -w / 2 + w * i / doors, -w / 2 + w * (i + 1) / doors
        marks += face(a, 0.06, b, cut, 0.14 if i % 2 else 0.2)
        kx = b - 0.06 if i % 2 == 0 and doors > 1 else a + 0.04
        marks.append((self.front(kx, cut - 0.22, kx + 0.02, cut - 0.08, 0), knob))
    n = drawers
    for j in range(n):
        a = cut if doors else 0.06
        y0, y1 = a + (h - thick - a) * j / n, a + (h - thick - a) * (j + 1) / n
        marks += [*face(-w / 2, y0, w / 2, y1, 0.16 if j % 2 else 0.22), (self.front(-0.07, (y0 + y1) / 2 - 0.01, 0.07, (y0 + y1) / 2 + 0.012, 0), knob)]
    self.box(-w / 2, 0, 0, w, h - thick, d, color, side=shadow(color, 0.12), marks=[(self.front(-w / 2, 0, w / 2, 0.06, 0), shadow(color, 0.4)), *marks])
    self.box(-w / 2 - 0.015, h - thick, -0.02, w + 0.03, thick, d + 0.02, top or light(color, 0.25), top=light(top or color, 0.4))


@piece
def fridge(self: Place, w: float = 0.68, h: float = 1.75, d: float = 0.62, color: str = "#dfe6e4", notes: bool = True) -> None:
    f = lambda a, b, c, e, k: (self.front(a, b, c, e, 0), k)
    cut = h * 0.62
    marks = [f(-w / 2, cut - 0.012, w / 2, cut + 0.012, shadow(color, 0.35)), f(-w / 2 + 0.05, cut + 0.09, -w / 2 + 0.08, h - 0.2, STEEL), f(-w / 2 + 0.05, cut - 0.42, -w / 2 + 0.08, cut - 0.08, STEEL), f(-w / 2, 0, w / 2, 0.05, INK)]
    if notes:
        marks += [f(0.0, cut + 0.24, 0.15, cut + 0.42, BUTTER), f(0.17, cut + 0.18, 0.28, cut + 0.32, "#d98a9a"), f(0.05, cut + 0.12, 0.13, cut + 0.2, TEAL), f(0.02, 0.62, 0.2, 0.86, CREAM), f(0.05, 0.66, 0.17, 0.75, "#9cc9d8")]
    self.box(-w / 2, 0, 0, w, h, d, color, side=shadow(color, 0.14), top=light(color, 0.4), marks=marks)


@piece
def stove(self: Place, w: float = 0.62, h: float = 0.85, d: float = 0.6, color: str = "#e9e4d8", pot: bool = True) -> None:
    """A cooker with its oven under it."""
    f = lambda a, b, c, e, k: (self.front(a, b, c, e, 0), k)
    marks = [f(-w / 2 + 0.05, 0.12, w / 2 - 0.05, 0.56, "#5b5a70"), f(-w / 2 + 0.1, 0.17, w / 2 - 0.1, 0.46, self.glow("#8b6a63", "#ffb765")), f(-w / 2 + 0.1, 0.29, w / 2 - 0.1, 0.3, INK), f(-w / 2 + 0.08, 0.585, w / 2 - 0.08, 0.61, STEEL), f(-w / 2, 0.65, w / 2, 0.8, light(color)), f(-w / 2, 0, w / 2, 0.06, INK),
             *(([(x + math.cos(math.tau * k / 12) * 0.03, 0.725 + math.sin(math.tau * k / 12) * 0.03, 0) for k in range(12)], INK if i != 1 else CORAL) for i, x in enumerate((-0.21, -0.07, 0.07, 0.21)))]
    self.box(-w / 2, 0, 0, w, h, d, color, side=shadow(color, 0.14), top="#6b6a7d", marks=marks)
    for x, z in ((-0.15, 0.18), (0.15, 0.18), (-0.15, 0.44), (0.15, 0.44)):
        self.drum(x, h, z, 0.085, 0.02, INK, n=12)
    if pot:
        self.drum(-0.15, h + 0.02, 0.18, 0.12, 0.13, CORAL, top=light(CORAL, 0.2), n=14, bands=((0.86, 1, light(CORAL, 0.4)),))
        self.drum(-0.15, h + 0.15, 0.18, 0.025, 0.03, INK, n=8)
        self.drum(0.15, h + 0.02, 0.44, 0.09, 0.15, STEEL, top=light(STEEL, 0.4), r2=0.07, n=12)
        self.box(0.23, h + 0.12, 0.42, 0.06, 0.025, 0.03, INK)


@piece
def basin(self: Place, w: float = 0.6, h: float = 0.82, d: float = 0.45, color: str = WHITE, body: str | None = WOOD, tap: str = STEEL) -> None:
    """A washbasin on its cabinet; body=None, only the basin on the wall."""
    if body:
        self.box(-w / 2 + 0.03, 0, 0.04, w - 0.06, h - 0.12, d - 0.04, body, side=shadow(body, 0.12), marks=[(self.front(-w / 2 + 0.05, 0.08, -0.01, h - 0.15, 0.04), light(body, 0.16)), (self.front(0.01, 0.08, w / 2 - 0.05, h - 0.15, 0.04), light(body, 0.2))])
    self.box(-w / 2, h - 0.13, 0, w, 0.13, d, color, side=shadow(color, 0.1), top=light(color, 0.6))
    self.add((self.lay(-w / 2 + 0.07, 0.06, w / 2 - 0.07, d - 0.12, h + 0.002), "#bfd3d8"), casts=False)
    self.box(-0.015, h, d - 0.09, 0.03, 0.2, 0.03, tap)
    self.box(-0.015, h + 0.17, d - 0.24, 0.03, 0.03, 0.17, tap)


@piece
def mirror(self: Place, w: float = 0.6, h: float = 0.8, color: str = WOOD) -> None:
    glass = "#bcd8dc"
    slant = lambda a, k: [(-w / 2 + a * w, 0.04, -0.03), (-w / 2 + (a + k) * w, 0.04, -0.03), (-w / 2 + (a + k + 0.35) * w, h - 0.04, -0.03), (-w / 2 + (a + 0.35) * w, h - 0.04, -0.03)]
    self.box(-w / 2, 0, -0.03, w, h, 0.03, color, top=light(color), marks=[(self.front(-w / 2 + 0.035, 0.035, w / 2 - 0.035, h - 0.035, -0.03), glass), (slant(0.1, 0.16), light(glass, 0.5)), (slant(0.34, 0.06), light(glass, 0.5))])


@piece
def toilet(self: Place, color: str = WHITE, seat: str = "#dfe6e4") -> None:
    """A toilet that looks at the viewer, with its tank against the wall (0.68 deep)."""
    self.drum(0, 0, 0.27, 0.13, 0.33, color, r2=0.2, n=16)
    self.box(-0.11, 0, 0.26, 0.22, 0.3, 0.24, color, side=shadow(color, 0.08))
    self.drum(0, 0.33, 0.25, 0.215, 0.05, color, top=seat, n=18)
    self.drum(0, 0.381, 0.25, 0.185, 0.02, light(seat, 0.3), top="#ffffff", n=18)
    self.box(-0.21, 0.30, 0.47, 0.42, 0.42, 0.19, color, side=shadow(color, 0.1), top=light(color, 0.5), marks=[(self.front(0.09, 0.62, 0.17, 0.66, 0.47), STEEL)])
    self.box(-0.225, 0.72, 0.455, 0.45, 0.04, 0.22, light(color, 0.3), top="#ffffff")


@piece
def shower(self: Place, h: float = 1.95, color: str = STEEL) -> None:
    """The bar, the hose and the head of a shower on a wall."""
    self.box(-0.012, 0.95, -0.05, 0.024, h - 0.95, 0.024, color)
    self.drum(-0.0, h - 0.1, -0.2, 0.1, 0.035, color, top=light(color), r2=0.05, n=14)
    self.box(-0.012, h - 0.08, -0.2, 0.024, 0.024, 0.18, color)
    self.box(-0.12, 0.92, -0.07, 0.24, 0.05, 0.05, light(color), marks=[(self.front(-0.12, 0.92, -0.07, 0.97, -0.07), CORAL), (self.front(0.07, 0.92, 0.12, 0.97, -0.07), "#7f9fc9")])
    self.add(([(0.05, 0.9, -0.03), (0.07, 0.9, -0.03), (0.16, 0.6, -0.03), (0.13, 1.1, -0.03), (0.03, h - 0.15, -0.03), (0.01, h - 0.15, -0.03), (0.11, 1.1, -0.03), (0.135, 0.62, -0.03)], shadow(color, 0.2)), casts=False)


@piece
def tub(self: Place, w: float = 1.4, d: float = 0.75, h: float = 0.55, color: str = WHITE, water: str = "#9fd2d6", face: str | None = None) -> None:
    """A bath full of water, its long side to the viewer. face: another colour for its outside, like hinoki wood."""
    c, t = face or shadow(color, 0.05), 0.07
    marks = [(self.front(-w / 2 + i * 0.14, 0, -w / 2 + i * 0.14 + 0.01, h, 0), shadow(c, 0.25)) for i in range(1, int(w / 0.14))] if face else []
    self.box(-w / 2, 0, 0, w, h, t, c, top=light(color, 0.4), marks=marks)
    self.box(-w / 2, 0, d - t, w, h, t, c, top=light(color, 0.4))
    for x in (-w / 2, w / 2 - t):
        self.box(x, 0, t, t, h, d - 2 * t, c, top=light(color, 0.4))
    self.add((self.lay(-w / 2 + t, t, w / 2 - t, d - t, h - 0.09), water), marks=[(self.lay(x, z, x + k, z + 0.02, h - 0.09), light(water, 0.55)) for x, z, k in ((-0.4, 0.2, 0.3), (0.1, 0.35, 0.36), (-0.2, 0.52, 0.2), (0.3, 0.17, 0.14))], casts=False)


@piece
def washer(self: Place, w: float = 0.6, h: float = 0.85, d: float = 0.6, color: str = WHITE) -> None:
    ring = lambda q, c: ([(math.cos(math.tau * k / 24) * q, 0.4 + math.sin(math.tau * k / 24) * q, 0) for k in range(24)], c)
    self.box(-w / 2, 0, 0, w, h, d, color, side=shadow(color, 0.12), top=light(color, 0.5), marks=[ring(0.22, STEEL), ring(0.17, "#7d97ad"), ([(-0.12, 0.33, 0), (0.02, 0.28, 0), (0.13, 0.36, 0), (0.05, 0.45, 0), (-0.08, 0.42, 0)], "#d98a9a"), (self.front(-w / 2, 0.68, w / 2, 0.69, 0), STEEL), (self.front(-0.24, 0.73, -0.05, 0.8, 0), INK), ring(0.0, INK), *(([(x + math.cos(math.tau * k / 10) * 0.025, 0.765 + math.sin(math.tau * k / 10) * 0.025, 0) for k in range(10)], c) for x, c in ((0.08, CORAL), (0.18, TEAL)))])


@piece
def bed(self: Place, w: float = 1.2, d: float = 2.0, color: str = WOOD, cover: str = "#7f9fc9", sheet: str = CREAM, h: float = 0.44) -> None:
    """A bed with its foot to the viewer and its head away."""
    self.box(-w / 2, 0.1, 0, w, 0.17, d, color, side=shadow(color, 0.12), top=light(color))
    for x in (-w / 2, w / 2 - 0.07):
        for z in (0.02, d - 0.1):
            self.box(x, 0, z, 0.07, 0.12, 0.07, shadow(color, 0.25))
    self.box(-w / 2 + 0.03, 0.27, 0.03, w - 0.06, h - 0.27, d - 0.1, sheet, side=shadow(sheet, 0.08), top=light(sheet, 0.3))
    stripes = [(self.front(-w / 2 - 0.02 + (w + 0.04) * k / 7, 0.18, -w / 2 - 0.02 + (w + 0.04) * (k + 0.5) / 7, h + 0.04, -0.02), light(cover, 0.2)) for k in range(7)]
    self.box(-w / 2 - 0.02, 0.18, -0.02, w + 0.04, h - 0.14, d * 0.66, cover, side=shadow(cover, 0.1), top=light(cover, 0.12), marks=stripes)
    self.add(*((self.lay(-w / 2 - 0.02 + (w + 0.04) * k / 7, -0.02, -w / 2 - 0.02 + (w + 0.04) * (k + 0.5) / 7, d * 0.66 - 0.02, h + 0.042), light(cover, 0.3)) for k in range(7)), casts=False)
    self.box(-w / 2 - 0.02, h + 0.04, d * 0.58, w + 0.04, 0.03, d * 0.09, light(sheet, 0.3))
    n = 2 if w > 1.3 else 1
    for i in range(n):
        x = -w / 2 + w * (i + 0.5) / n
        self.box(x - 0.27, h, d - 0.5, 0.54, 0.11, 0.33, "#ffffff", side=shadow(WHITE, 0.08), top="#ffffff")
    self.box(-w / 2 - 0.03, 0, d - 0.06, w + 0.06, 0.95, 0.06, color, top=light(color))


@piece
def desk_lamp(self: Place, color: str = CORAL, reach: float = 1.8) -> None:
    self.drum(0, 0, 0.08, 0.08, 0.02, color, n=12)
    self.box(-0.01, 0.02, 0.07, 0.02, 0.3, 0.02, INK)
    self.drum(0, 0.28, 0.08, 0.12, 0.13, self.glow(color, mix(color, "#ffe0a0", 0.6)), r2=0.06, n=12, casts=False)
    self.lamp(0, 0.25, 0.08, "#ffd08a", reach=reach, power=0.85, shadows=False)


@piece
def screen(self: Place, w: float = 0.55, h: float = 0.34, kind: str = "work", stand: float = 0.12, always: bool = True, color: str = INK) -> None:
    """A monitor or a television that shines. kind: "work", "code", "news", "heart", "map", "off"."""
    from vectorframes.places import Glow

    z = 0.0
    lit = kind != "off" and (always or self.light.lamps > 0.3)
    g = (lambda c: Glow(c)) if lit else (lambda c: shadow(c, 0.7))
    f = lambda a, b, c, e, k: (self.front(-w / 2 + a * w, stand + b * h, -w / 2 + c * w, stand + e * h, z), g(k))
    marks = [f(0.03, 0.05, 0.97, 0.95, "#8fc1d6" if kind in ("work", "news", "map") else "#33486a")]
    if kind == "work":
        marks += [f(0.08, 0.15, 0.55, 0.85, "#f4f7f2"), *(f(0.12, 0.74 - 0.12 * k, 0.5 - 0.06 * (k % 3), 0.79 - 0.12 * k, "#8fa3b8") for k in range(5)), f(0.6, 0.5, 0.92, 0.85, "#f7c98b"), f(0.6, 0.15, 0.92, 0.44, "#a9d3a8")]
    elif kind == "code":
        marks += [f(0.08 + 0.05 * (k % 3), 0.84 - 0.1 * k, 0.4 + 0.12 * (k * 7 % 4), 0.88 - 0.1 * k, ("#ffd58a", "#9fe0c0", "#f3a08c", "#a9c6f5")[k % 4]) for k in range(8)]
    elif kind == "heart":
        pulse = [(0.05, 0.5), (0.3, 0.5), (0.36, 0.62), (0.42, 0.3), (0.5, 0.86), (0.57, 0.42), (0.63, 0.5), (0.95, 0.5)]
        line = [(-w / 2 + u * w, stand + v * h, z) for u, v in pulse] + [(-w / 2 + u * w, stand + (v - 0.045) * h, z) for u, v in reversed(pulse)]
        marks += [(line, g("#8df0b4")), f(0.72, 0.72, 0.92, 0.88, "#ffb07c"), f(0.08, 0.1, 0.4, 0.18, "#7fc3ee"), f(0.5, 0.1, 0.9, 0.18, "#f0d27a")]
    elif kind == "map":
        marks += [f(0.2, 0.2, 0.45, 0.6, "#a9d3a8"), f(0.4, 0.45, 0.7, 0.85, "#a9d3a8"), f(0.03, 0.05, 0.97, 0.14, "#e0705a"), f(0.62, 0.3, 0.68, 0.4, "#e0705a")]
    elif kind == "news":
        marks += [f(0.03, 0.05, 0.97, 0.28, "#d9553f"), f(0.08, 0.12, 0.7, 0.2, "#fff6e4"), f(0.4, 0.28, 0.6, 0.62, "#4a5f8f"), f(0.44, 0.58, 0.56, 0.82, "#f6cda4")]
    self.box(-w / 2, stand, z, w, h, 0.04, color, side=shadow(color, 0.2), marks=marks)
    if stand > 0.02:
        self.box(-0.03, 0, 0.03, 0.06, stand, 0.03, color)
        self.box(-0.12, 0, -0.03, 0.24, 0.02, 0.16, color, top=light(color))


@piece
def desk(self: Place, w: float = 1.3, d: float = 0.65, h: float = 0.72, color: str = WOOD, drawers: bool = True) -> None:
    """A desk seen by the side of who sits at it."""
    self.box(-w / 2, h - 0.04, 0, w, 0.04, d, color, side=shadow(color, 0.12), top=light(color))
    self.box(-w / 2, 0, 0.02, 0.04, h - 0.04, d - 0.04, shadow(color, 0.12))
    if drawers:
        self.box(w / 2 - 0.42, 0.04, 0.02, 0.42, h - 0.08, d - 0.04, color, side=shadow(color, 0.15), marks=[m for k in range(3) for m in ((self.front(w / 2 - 0.4, 0.07 + k * 0.2, w / 2 - 0.02, 0.25 + k * 0.2, 0.02), light(color, 0.18)), (self.front(w / 2 - 0.26, 0.15 + k * 0.2, w / 2 - 0.16, 0.17 + k * 0.2, 0.02), INK))])
    else:
        self.box(w / 2 - 0.04, 0, 0.02, 0.04, h - 0.04, d - 0.04, shadow(color, 0.12))


@piece
def sofa(self: Place, w: float = 1.6, d: float = 0.8, color: str = TEAL, seats: int = 2) -> None:
    self.box(-w / 2, 0.08, 0, w, 0.24, d, shadow(color, 0.12))
    self.box(-w / 2, 0.2, d - 0.22, w, 0.6, 0.22, color, side=shadow(color, 0.1), top=light(color))
    for x in (-w / 2, w / 2 - 0.16):
        self.box(x, 0.2, 0, 0.16, 0.36, d - 0.2, color, side=shadow(color, 0.12), top=light(color))
    n = (w - 0.32) / seats
    for i in range(seats):
        self.box(-w / 2 + 0.165 + n * i, 0.32, -0.02, n - 0.01, 0.13, d - 0.2, light(color, 0.1), top=light(color, 0.24))


@piece
def clock(self: Place, r: float = 0.16, color: str = INK, hands: tuple[float, float] | None = None) -> None:
    """A round clock on a wall (y: its middle). It says the hour of the moment."""
    h, m = hands or {"dawn": (5, 40), "morning": (9, 10), "noon": (12, 25), "afternoon": (17, 45), "night": (21, 10)}.get(self.light.name, (10, 10))
    ring = lambda q, c: ([(math.cos(math.tau * k / 24) * q, math.sin(math.tau * k / 24) * q, -0.03) for k in range(24)], c)
    hand = lambda a, long, wide: [(math.sin(a) * u * long + math.cos(a) * v * wide, math.cos(a) * u * long - math.sin(a) * v * wide, -0.03) for u, v in ((-0.1, -1), (-0.1, 1), (1, 1), (1, -1))]
    ticks = [(hand(math.tau * k / 12, 1, 1), color) for k in ()]
    self.add(ring(r, color), marks=[ring(r * 0.86, CREAM), *ticks, *(([(math.sin(math.tau * k / 12) * r * 0.72 + dx, math.cos(math.tau * k / 12) * r * 0.72 + dy, -0.03) for dx, dy in ((-0.008, -0.008), (0.008, -0.008), (0.008, 0.008), (-0.008, 0.008))], color) for k in range(12)),
             (hand(math.tau * (h + m / 60) / 12, r * 0.45, 0.009), color), (hand(math.tau * m / 60, r * 0.66, 0.006), CORAL)])


@piece
def plant(self: Place, h: float = 0.9, w: float = 0.3, color: str = CREAM, n: int = 46, colors: Sequence[str] = ("#5f9069", "#7fa869", "#a9c46c")) -> None:
    """A plant of the house in its pot, with long leaves that open."""
    r, t = self.r, h * 0.32
    self.drum(0, 0, w / 2, w * 0.36, t, color, top="#6b5148", r2=w * 0.5, n=14, bands=((0.84, 1, light(color, 0.3)),))
    for _ in range(n):
        a = r.uniform(-1.25, 1.25)
        k, z = r.uniform(0.5, 1.0) * (h - t) * (1 - abs(a) * 0.22), w / 2 + r.uniform(-0.12, 0.12)
        x1, y1, b = math.sin(a) * k * 0.75, t + math.cos(a) * k, 0.035 + 0.05 * h
        self.add(([(0, t, z), (x1 * 0.55 - b, t + (y1 - t) * 0.6 + b * 0.3, z), (x1, y1, z), (x1 * 0.55 + b, t + (y1 - t) * 0.6 - b * 0.3, z)], r.choice(colors)))


@piece
def cup(self: Place, color: str = CREAM, r: float = 0.045, h: float = 0.08, drink: str | None = "#9c6b4a", steam: bool = False) -> None:
    self.drum(0, 0, 0, r * 0.8, h, color, top=drink or light(color), r2=r, n=12, bands=((0.88, 1, light(color, 0.4)),))
    if steam:
        self.steam(0, 0, 0.2, y=h + 0.02)


@piece
def steam(self: Place, h: float = 0.5, w: float = 0.05, n: int = 3) -> None:
    for k in range(n):
        dx, t = (k - (n - 1) / 2) * w * 2.6, h * (0.7 + 0.3 * (k % 2))
        line = [(dx + math.sin(u * 5.2 + k * 1.7) * w, t * u, 0) for u in (i / 10 for i in range(11))]
        self.add(([*line, *[(x + w * math.sin(math.pi * i / 10) + 0.002, y, z) for i, (x, y, z) in reversed(list(enumerate(line)))]], self.glow("#f6f1e8", "#ffeccb")), casts=False, takes=False)


@piece
def crate(self: Place, w: float = 0.5, h: float = 0.35, d: float = 0.35, color: str = "#c99a68", label: str = "", tape: bool = True) -> None:
    """A cardboard box, with a word."""
    marks = [(self.front(-0.03, h * 0.7, 0.03, h, 0), light(color, 0.35))] if tape else []
    if label:
        marks += self.write(label, 0, h * 0.28, 0, h * 0.3, shadow(color, 0.45), wide=w * 0.8)
    self.box(-w / 2, 0, 0, w, h, d, color, side=shadow(color, 0.14), top=light(color, 0.2), marks=marks)


@piece
def vase(self: Place, h: float = 0.24, color: str = "#7f9fc9", flowers: str | None = CORAL) -> None:
    self.drum(0, 0, 0, h * 0.2, h * 0.55, color, r2=h * 0.32, n=12, casts=False)
    self.drum(0, h * 0.55, 0, h * 0.32, h * 0.45, color, top=INK, r2=h * 0.13, n=12, bands=((0.2, 0.45, light(color, 0.6)),))
    if flowers:
        self.leaves(0, h * 1.7, 0, h * 1.3, h * 1.3, 22, ("#6f9f78", "#8fb35c", flowers, flowers, light(flowers, 0.4)), (h * 0.22, h * 0.42))


@piece
def sign(self: Place, w: float, h: float, text: str, color: str = CORAL, ink: str = CREAM, d: float = 0.12, down: bool = False, lit: bool = True, on: float = 1.0, border: str | None = None, second: str = "", size: float | None = None) -> None:
    """A sign of a shop: a box with a word, that shines at night. down=True: written from top to bottom. second: a smaller line under it. y: its lower edge."""
    c = self.glow(color, mix(light(color, 0.12), "#ffdf9e", 0.18), on) if lit else color
    i = self.glow(ink, light(ink, 0.6), on) if lit else ink
    marks: list[Face] = [(self.front(-w / 2, 0, w / 2, h, 0), border), (self.front(-w / 2 + 0.03, 0.03, w / 2 - 0.03, h - 0.03, 0), c)] if border else []
    if down:
        s = size or min(w * 0.72, h * 0.9 / max(1, len(text)))
        marks += self.write(text, 0, h / 2 + len(text) * s * 1.04 / 2, 0, s, i, down=True, wide=h * 0.94)
    else:
        s = size or h * (0.62 if not second else 0.48)
        marks += self.write(text, 0, (h - s * 0.76) / 2 if not second else h * 0.42, 0, s, i, wide=w * 0.9)
        if second:
            marks += self.write(second, 0, h * 0.13, 0, h * 0.17, i, wide=w * 0.86)
    self.box(-w / 2, 0, 0, w, h, d, c, side=shadow(color, 0.15) if not lit else c, marks=marks, casts=True)

