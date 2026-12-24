"""The things of a neighbourhood and of its great buildings: a fire engine, a house with its garden, a fountain, the belts and robots of a factory. Pieces for a `Place` like those of place_streets.py (`p.fire_engine(...)`, `p.conveyor(...)`)."""

from __future__ import annotations

import itertools
import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

from vectorframes.colour import mix, shadow
from vectorframes.place_rooms import BUTTER, CORAL, CREAM, DARK, INK, STEEL, TEAL, WOOD, light, piece
from vectorframes.place_shops import star
from vectorframes.place_streets import SLATE, ring
from vectorframes.place_work import bar

if TYPE_CHECKING:
    from vectorframes.places import Face, Place

RED, INDIGO, LEAF, SAND = "#d4543f", "#4a679f", "#8fb35c", "#e9d3a2"


# ----------------------------------------------------------------------------- a neighbourhood
@piece
def house(self: Place, w: float = 5.0, h: float = 5.2, d: float = 5.0, wall: str = "#f3e3c6", roof: str = SLATE, door: float = 0.3, lit: Sequence[float] = (1, 0, 1), wood: str = WOOD, balcony: bool = True, over: float = 0.45) -> None:
    """A house of a Japanese suburb: two floors, a door with its little roof, a balcony with the washing. Its front looks at the viewer; door: where, in fractions of its width. lit: the windows of below, left above and right above."""
    a, b = -w / 2, w / 2
    marks: list[Face] = [*self.streaks(12, a, b, 0.5, h, 0, wall), (self.front(a, 0, b, 0.35, 0), "#b9b0aa"), (self.front(a, h * 0.52, b, h * 0.52 + 0.06, 0), shadow(wall, 0.25))]

    def glass(x0: float, y0: float, x1: float, y1: float, on: float, cols: int = 2) -> list[Face]:
        g, s = self.glow("#7f9db8", "#ffd58c", on), self.glow("#a9c3d3", "#ffe9b8", on)
        q = (x1 - x0) / 5
        return [(self.front(x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, 0), CREAM), (self.front(x0, y0, x1, y1, 0), g), ([(x0 + q, y0, 0), (x0 + 2 * q, y0, 0), (x0 + 3.4 * q, y1, 0), (x0 + 2.4 * q, y1, 0)], s), *((self.front(x0 + (x1 - x0) * k / cols - 0.025, y0, x0 + (x1 - x0) * k / cols + 0.025, y1, 0), CREAM) for k in range(1, cols))]

    x = a + w * door
    marks += [(self.front(x - 0.52, 0, x + 0.52, 2.2, 0), DARK), (self.front(x - 0.44, 0.06, x + 0.44, 2.12, 0), wood), (self.front(x - 0.12, 0.5, x + 0.12, 1.9, 0), self.glow("#a9c3d3", "#ffe0a0", 1)), (self.front(x + 0.28, 1.0, x + 0.34, 1.3, 0), BUTTER)]
    x0, x1 = (x + 0.95, b - 0.4) if door < 0.5 else (a + 0.4, x - 0.95)
    marks += glass(x0, 0.75, x1, 2.15, lit[0], 3)
    y = h * 0.52 + 0.45
    marks += [*glass(a + w * 0.12, y, a + w * 0.4, y + 1.25, lit[1]), *glass(a + w * 0.58, y, a + w * 0.88, y + 1.25, lit[2])]
    self.box(a, 0, 0, w, h, d, wall, side=shadow(wall, 0.08), marks=marks)
    self.box(x - 0.8, 2.35, -0.75, 1.6, 0.1, 0.75, roof, top=light(roof, 0.25))
    if balcony:
        m = a + w * 0.73
        self.box(m - w * 0.21, h * 0.52, -0.7, w * 0.42, 0.08, 0.7, CREAM)
        for k in range(int(w * 0.42 / 0.14) + 1):
            self.add((self.front(m - w * 0.21 + k * 0.14, h * 0.52, m - w * 0.21 + k * 0.14 + 0.03, h * 0.52 + 0.72, -0.7), CREAM))
        self.box(m - w * 0.21, h * 0.52 + 0.7, -0.72, w * 0.42, 0.06, 0.05, CREAM)
        self.add((self.front(m - w * 0.19, h * 0.52 + 1.42, m + w * 0.19, h * 0.52 + 1.445, -0.45), INK), *((self.wobble(self.front(m - w * 0.17 + k * w * 0.085, h * 0.52 + 0.85 + (k % 2) * 0.12, m - w * 0.17 + k * w * 0.085 + w * 0.07, h * 0.52 + 1.42, -0.45), 0.03), (CREAM, CORAL, "#a9c9dd", BUTTER)[k % 4]) for k in range(4)))
    # the roof: two slopes, the ridge along the front
    y0, y1, m = h - 0.12, h + 1.35, d / 2
    self.add(([(a, h, 0), (a, h + 1.25, m), (a, h, d)], shadow(wall, 0.05)))
    self.add(([(b, h, 0), (b, h + 1.25, m), (b, h, d)], shadow(wall, 0.05)))
    self.tiles((a - over, y0, -over), (b + over, y0, -over), (b + over, y1, m), (a - over, y1, m), roof, int(w / 0.24), 6)
    self.add(([(a - over, y0, d + over), (b + over, y0, d + over), (b + over, y1, m), (a - over, y1, m)], roof))
    self.box(a - over, y0 - 0.1, -over - 0.03, w + 2 * over, 0.12, 0.06, CREAM)


@piece
def garden_wall(self: Place, w: float = 4.0, h: float = 1.2, color: str = "#cfc5ba", d: float = 0.16, bricks: bool = True) -> None:
    """The low wall of blocks of a garden."""
    marks = [(self.wobble(self.front(-w / 2 + (i + 0.5 * (j % 2)) * 0.42 + 0.01, j * 0.2 + 0.01, min(w / 2, -w / 2 + (i + 1 + 0.5 * (j % 2)) * 0.42 - 0.01), j * 0.2 + 0.19, 0), 0.006), mix(color, self.r.choice(("#ffffff", "#e2a57c", "#8f9cb8")), self.r.uniform(0.04, 0.2))) for j in range(int(h / 0.2)) for i in range(int(w / 0.42) + 1)] if bricks else []
    self.box(-w / 2, 0, 0, w, h, d, shadow(color, 0.2) if bricks else color, side=color, marks=marks)
    self.box(-w / 2, h, -0.03, w, 0.07, d + 0.06, light(color, 0.3))


@piece
def street_mirror(self: Place, h: float = 2.5) -> None:
    """The round orange mirror of a corner without a view."""
    self.box(-0.035, 0, 0, 0.07, h, 0.07, "#ee9a4a")
    self.add((ring(0, h, -0.05, 0.36, 24), "#ee9a4a"), marks=[(ring(0, h, -0.05, 0.3, 24), self.glow("#a9cfe0", "#5f78a8")), ([(-0.18, h - 0.2, -0.05), (-0.08, h - 0.26, -0.05), (0.2, h + 0.2, -0.05), (0.1, h + 0.26, -0.05)], self.glow("#d3e8ee", "#7f96c0"))])


@piece
def cat(self: Place, color: str = "#e9a45f", other: str = CREAM) -> None:
    """A cat that sits and looks at the viewer, 0.36 m tall."""
    q = lambda *ps: [(x, y, 0.0) for x, y in ps]
    body = [(math.cos(math.pi * k / 12) * 0.12, math.sin(math.pi * k / 12) * 0.25, 0.0) for k in range(13)]
    self.add(*(bar(a, b, 0.004, 0.035, color) for a, b in (((0.09, 0.03), (0.19, 0.05)), ((0.18, 0.04), (0.2, 0.16)))), (body, color), (ring(0, 0.27, 0, 0.095, 20, 0.86), color), (q((-0.09, 0.3), (-0.02, 0.35), (-0.085, 0.41)), color), (q((0.09, 0.3), (0.02, 0.35), (0.085, 0.41)), color), (ring(0, 0.24, 0, 0.045, 14, 0.8), other), (ring(0, 0.1, 0, 0.055, 14, 1.4), other), *((ring(s * 0.042, 0.285, 0, 0.012, 8), INK) for s in (-1, 1)), (q((-0.012, 0.258), (0.012, 0.258), (0, 0.245)), "#d9776a"), *((q((s * 0.03, 0.35), (s * 0.012, 0.35), (s * 0.018, 0.32)), shadow(color, 0.25)) for s in (-1, 1)))


@piece
def fountain(self: Place, r: float = 1.4, color: str = "#d9cdbd") -> None:
    """A round fountain with two bowls and its threads of water."""
    water = "#8fcbd6"
    self.drum(0, 0, r, r, 0.42, color, top=light(color, 0.35), n=28, bands=((0.0, 0.2, shadow(color, 0.15)),))
    self.add(([(math.cos(math.tau * k / 28) * r * 0.88, 0.425, r + math.sin(math.tau * k / 28) * r * 0.88) for k in range(28)], water), marks=[(self.wobble([(x, 0.425, r + z), (x + w, 0.425, r + z), (x + w, 0.425, r + z + 0.03), (x, 0.425, r + z + 0.03)], 0.02), "#cdeaf0") for x, z, w in ((self.r.uniform(-0.8, 0.5) * r, self.r.uniform(-0.6, 0.5) * r, self.r.uniform(0.15, 0.4)) for _ in range(14))])
    self.drum(0, 0.42, r, 0.16, 0.62, color, r2=0.1, n=14)
    self.drum(0, 1.02, r, 0.18, 0.16, color, top=water, r2=r * 0.46, n=22)
    self.drum(0, 1.18, r, 0.07, 0.32, color, n=10)
    arc = lambda s, x0, y0, x1, y1, t: [(s * (x0 + (x1 - x0) * u), y0 + (y1 - y0) * u + t * 4 * u * (1 - u), r - 0.02) for u in (k / 8 for k in range(9))]
    for s in (-1, 1):
        for x0, y0, x1, y1, t, w in ((0.0, 1.5, r * 0.34, 1.2, 0.32, 0.05), (r * 0.42, 1.16, r * 0.72, 0.43, 0.1, 0.06), (0.0, 1.5, r * 0.16, 1.2, 0.42, 0.04)):
            c = arc(s, x0, y0, x1, y1, t)
            self.add(([*c, *((x + s * w * 0.6, y + w * 0.4, z) for x, y, z in reversed(c))], "#d9f0f3"), casts=False)


@piece
def hydrant(self: Place, color: str = RED) -> None:
    self.drum(0, 0, 0.13, 0.13, 0.06, INK, n=12)
    self.drum(0, 0.06, 0.13, 0.09, 0.44, color, n=12, bands=((0.72, 0.8, light(color, 0.4)),))
    self.drum(0, 0.5, 0.13, 0.12, 0.05, shadow(color, 0.1), n=12)
    self.drum(0, 0.55, 0.13, 0.1, 0.09, color, r2=0.04, n=12)
    for s in (-1, 1):
        self.box(s * 0.11 - 0.04, 0.32, 0.09, 0.08, 0.08, 0.08, BUTTER)


# ----------------------------------------------------------------------------- firefighters
@piece
def fire_engine(self: Place, name: str = "消防", length: float = 6.0, color: str = RED) -> None:
    """A fire engine whose nose looks at the viewer (2.3 wide, 2.7 tall); turn it 90 to see its side."""
    w, h, L = 2.3, 2.55, length
    g = lambda c, n: self.glow(c, n)
    dark, glass = shadow(color, 0.28), "#8fbcd0"
    for x in (-w / 2 - 0.02, w / 2 - 0.3):
        for z in (0.75, L - 1.5):
            with self.at(x + 0.16, z + 0.48, turn=90 if x < 0 else -90):
                self.add((ring(0, 0.48, -0.17, 0.48, 22), INK), marks=[(ring(0, 0.48, -0.17, 0.26, 18), STEEL), (ring(0, 0.48, -0.17, 0.1, 12), dark)])
    for x in (-w / 2 + 0.02, w / 2 - 0.34):                                       # the tyres, as they are seen from the front
        for z in (0.78, L - 1.45):
            self.box(x, 0, z, 0.32, 0.6, 0.9, INK)
    front = [(self.front(-w / 2, 0.42, w / 2, 0.72, 0), STEEL), (self.front(-w / 2, 0.72, w / 2, 0.8, 0), INK), (self.front(-0.62, 0.86, 0.62, 1.2, 0), INK), *((self.front(-0.58, 0.9 + 0.075 * k, 0.58, 0.935 + 0.075 * k, 0), STEEL) for k in range(4)), (self.front(-w / 2 + 0.1, 1.42, w / 2 - 0.1, 2.28, 0), INK), (self.front(-w / 2 + 0.16, 1.47, w / 2 - 0.16, 2.23, 0), glass),
             ([(-0.75, 1.47, 0), (-0.45, 1.47, 0), (-0.05, 2.23, 0), (-0.35, 2.23, 0)], light(glass, 0.35)), ([(0.25, 1.47, 0), (0.37, 1.47, 0), (0.77, 2.23, 0), (0.65, 2.23, 0)], light(glass, 0.35)), *self.write(name, 0, 1.25, 0, 0.13, CREAM, wide=0.8), (star(0, 0.57, 0, 0.12), BUTTER)]
    for s in (-1, 1):
        front += [(ring(s * 0.88, 1.03, 0, 0.17, 18), CREAM), (ring(s * 0.88, 1.03, 0, 0.125, 18), g("#fff4d2", "#fff2c0")), (self.front(min(s * 1.03, s * 1.12), 0.86, max(s * 1.03, s * 1.12), 1.2, 0), g("#f0a94a", "#ffb84f"))]
    self.box(-w / 2, 0.4, 0, w, h - 0.4, L, color, side=color, top=light(color, 0.15), marks=front)
    for s in (-1, 1):                                                            # its sides: the doors, the shutters of metal, the pumps
        with self.at(s * (w / 2 + 0.004), L / 2, turn=-90 * s):
            f = lambda z0, y0, z1, y1, c, s=s: (self.front(*sorted((s * (z0 - L / 2), s * (z1 - L / 2)))[:1], y0, sorted((s * (z0 - L / 2), s * (z1 - L / 2)))[1], y1, 0), c)
            side = [f(0, 1.26, L, 1.4, CREAM), f(0.16, 1.5, 1.0, 2.22, INK), f(0.2, 1.54, 0.96, 2.18, glass), f(1.14, 1.5, 1.9, 2.22, INK), f(1.18, 1.54, 1.86, 2.18, glass), f(1.05, 0.6, 1.07, 2.3, dark), f(2.0, 0.42, 2.03, 2.4, dark)]
            side += [m for k in range(3) for m in (f(2.2 + k * 1.24, 1.45, 3.32 + k * 1.24, 2.3, STEEL), *(f(2.2 + k * 1.24, 1.55 + j * 0.13, 3.32 + k * 1.24, 1.565 + j * 0.13, shadow(STEEL, 0.25)) for j in range(6)))]
            side += [f(2.2, 0.62, 3.1, 1.18, INK), *((ring(s * (2.42 + k * 0.23 - L / 2), 0.98, 0, 0.07, 12), CREAM) for k in range(3)), (ring(s * (2.65 - L / 2), 0.76, 0, 0.08, 12), BUTTER), *((ring(s * (z + 0.48 - L / 2), 0.48, 0, 0.58, 22), INK) for z in (0.75, L - 1.5))]
            self.add((self.front(-0.01, 0.5, 0.01, 0.52, 0), color), marks=side, casts=False)
    self.box(-0.95, h, 0.35, 1.9, 0.08, 0.34, INK)
    self.box(-0.92, h + 0.08, 0.38, 0.72, 0.17, 0.28, g(CORAL, "#ff7a63"))
    self.box(0.2, h + 0.08, 0.38, 0.72, 0.17, 0.28, g(CORAL, "#ff7a63"))
    for x in (-0.42, 0.36):                                                      # the ladder on its back
        self.box(x, h + 0.34, 0.9, 0.07, 0.1, L - 1.0, CREAM)
    for k in range(int((L - 1.2) / 0.34)):
        self.box(-0.4, h + 0.36, 1.05 + k * 0.34, 0.8, 0.05, 0.05, STEEL)
    self.box(-0.4, h, 1.6, 0.8, 0.36, 0.3, INK)
    for s in (-1, 1):                                                            # the mirrors
        self.box(s * (w / 2 + 0.13) - 0.07, 1.6, -0.1, 0.14, 0.42, 0.05, INK)


@piece
def fire_pole(self: Place, h: float = 4.0, r: float = 0.55) -> None:
    """The pole by which they come down, out of a hole of the ceiling at height h."""
    flat = lambda q, y: [(math.cos(math.tau * k / 24) * q, y, r + math.sin(math.tau * k / 24) * q) for k in range(24)]
    self.add((flat(r, h - 0.01), BUTTER), marks=[(flat(r * 0.84, h - 0.01), INK)], casts=False)
    self.drum(0, 0.08, r, 0.045, h - 0.1, "#e3c98a", n=10)
    self.drum(0, 0, r, 0.5, 0.1, CORAL, top=light(CORAL, 0.15), n=20)


@piece
def fire_coats(self: Place, n: int = 4, w: float = 0.46, coat: str = "#d9a35c", helmet: str = RED) -> None:
    """The open lockers of the firefighters: the coat, the helmet over it and the boots under it."""
    from vectorframes.place_food import garment

    W = n * w
    self.box(-W / 2, 0, 0.4, W, 2.1, 0.03, "#a9b5bf")
    for i in range(n + 1):
        self.box(-W / 2 + i * w - 0.015, 0, 0, 0.03, 2.1, 0.42, "#8fa0ae")
    for y in (0.12, 1.66, 2.08):
        self.box(-W / 2, y, 0, W, 0.03, 0.42, "#8fa0ae")
    for i in range(n):
        x = -W / 2 + (i + 0.5) * w
        c = coat if i % 2 == 0 else INK
        sheet = garment(x, 1.56, 0.2, 0.4, "coat", c)
        band = lambda y, q, k, x=x: (self.front(x - q, y, x + q, y + 0.045, 0.2), k)
        self.add(*sheet, band(1.22, 0.115, "#f0e06a"), band(1.05, 0.14, "#f0e06a"), band(1.06, 0.14, CREAM), casts=False)
        dome = [(x + math.cos(math.pi * k / 12) * 0.14, 1.72 + math.sin(math.pi * k / 12) * 0.16, 0.15) for k in range(13)]
        self.add((self.front(x - 0.19, 1.69, x + 0.19, 1.735, 0.15), shadow(helmet, 0.15)), (dome, helmet), (star(x, 1.8, 0.15, 0.05), BUTTER), casts=False)
        for s in (-0.09, 0.03):
            self.add((self.front(x + s, 0.15, x + s + 0.08, 0.44, 0.14), INK), (self.front(x + s - 0.03, 0.15, x + s + 0.08, 0.22, 0.14), INK), (self.front(x + s, 0.4, x + s + 0.08, 0.44, 0.14), BUTTER), casts=False)


@piece
def hose(self: Place, r: float = 0.3, color: str = CREAM, reel: str = RED) -> None:
    """A rolled hose on its red wheel, on a wall. y: its middle."""
    self.box(-r - 0.06, -r - 0.06, 0, 2 * r + 0.12, 2 * r + 0.12, 0.05, reel, marks=[(ring(0, 0, 0, r * q, 24), c) for q, c in ((1.0, INK), (0.94, color), (0.78, shadow(color, 0.3)), (0.74, color), (0.58, shadow(color, 0.3)), (0.54, color), (0.36, INK), (0.3, reel))])


# ----------------------------------------------------------------------------- a factory
def cog(x: float, y: float, z: float, r: float, color: str, n: int = 10, heart: str = CREAM) -> list[Face]:
    """Marks: a wheel with teeth."""
    pts = []
    for k in range(n):
        for u, q in ((0.0, 0.8), (0.22, 0.8), (0.3, 1.0), (0.62, 1.0), (0.7, 0.8)):
            a = math.tau * (k + u) / n
            pts.append((x + math.cos(a) * r * q, y + math.sin(a) * r * q, z))
    return [(pts, color), (ring(x, y, z, r * 0.52, 20), shadow(color, 0.18)), (ring(x, y, z, r * 0.24, 14), heart)]


@piece
def gears(self: Place, r: float = 0.5, colors: Sequence[str] = (BUTTER, TEAL, CORAL)) -> None:
    """Three wheels that bite each other, on a wall. y: the middle of the largest."""
    self.add(*cog(0, 0, 0.02, r, colors[0], 12), casts=False)
    self.add(*cog(r * 1.42, r * 0.62, 0.0, r * 0.62, colors[1], 9), casts=False)
    self.add(*cog(r * 1.05, -r * 1.02, 0.0, r * 0.5, colors[2], 8), casts=False)


@piece
def conveyor(self: Place, w: float = 4.0, d: float = 0.62, h: float = 0.82, speed: float = 0.25, step: float = 0.72, load: Sequence[str] = ("box", "robot", "box", "can"), color: str = STEEL) -> None:
    """A belt that carries what is made, to the right for ever. load: what passes, repeated: "box", "robot", "can", "open" (a box not closed yet), "" (nothing)."""
    for x in [(-w / 2 + 0.2) + k * (w - 0.4) / max(1, round(w / 1.3)) for k in range(max(1, round(w / 1.3)) + 1)]:
        for z in (0.04, d - 0.1):
            self.box(x - 0.035, 0, z, 0.07, h - 0.16, 0.07, shadow(color, 0.2))
    self.box(-w / 2, h - 0.18, 0, w, 0.16, d, color, side=shadow(color, 0.15), top=INK, marks=[(self.front(-w / 2, h - 0.12, w / 2, h - 0.08, 0), BUTTER)])
    self.add((self.lay(-w / 2, 0.05, w / 2, d - 0.05, h - 0.018), "#6b7286"))
    n = len(load)
    loop = n * step
    with self.moving(speed, loop):
        for k in range(-math.ceil((w / 2 + loop) / step), math.floor(w / 2 / step) + 1):
            x, kind = k * step, load[k % n]
            if x < -w / 2 - loop + 0.25 or x > w / 2 - 0.25:
                continue
            self.add((self.lay(x + step / 2 - 0.012, 0.06, x + step / 2 + 0.012, d - 0.06, h - 0.012), "#555c72"))
            if kind == "box":
                self.crate(x, 0.12, 0.42, 0.32, 0.36, y=h - 0.01)
            elif kind == "open":
                self.crate(x, 0.12, 0.42, 0.24, 0.36, tape=False, y=h - 0.01)
                self.add(([(x - 0.21, h + 0.23, 0.12), (x + 0.21, h + 0.23, 0.12), (x + 0.25, h + 0.15, 0.02), (x - 0.25, h + 0.15, 0.02)], "#dbb27e"))
            elif kind == "can":
                for q in (-0.1, 0.1):
                    self.drum(x + q, h - 0.01, 0.3, 0.08, 0.24, (CORAL, TEAL)[q > 0], top=STEEL, n=12, bands=((0.35, 0.65, CREAM),))
            elif kind == "robot":
                self.toy_robot(x, 0.24, (TEAL, CORAL, BUTTER)[k % 3], y=h - 0.01)


@piece
def toy_robot(self: Place, color: str = TEAL, h: float = 0.42) -> None:
    """A small robot of tin."""
    s = h / 0.42
    for x in (-0.07, 0.03):
        self.box(x * s, 0, 0.03, 0.05 * s, 0.08 * s, 0.08 * s, INK)
    self.box(-0.11 * s, 0.07 * s, 0, 0.22 * s, 0.17 * s, 0.14 * s, color, top=light(color, 0.2), marks=[(self.front(-0.06 * s, 0.12 * s, 0.06 * s, 0.2 * s, 0), CREAM), (ring(0.02 * s, 0.16 * s, 0, 0.018 * s, 8), CORAL if color != CORAL else BUTTER)])
    for x in (-0.15, 0.11):
        self.box(x * s, 0.09 * s, 0.04, 0.04 * s, 0.14 * s, 0.05 * s, STEEL)
    self.box(-0.09 * s, 0.25 * s, 0.0, 0.18 * s, 0.13 * s, 0.13 * s, light(color, 0.3), top=light(color, 0.45), marks=[(ring(q * s, 0.32 * s, 0, 0.026 * s, 10), INK) for q in (-0.042, 0.042)])
    self.box(-0.006 * s, 0.38 * s, 0.05, 0.012 * s, 0.05 * s, 0.012, STEEL)
    self.add((ring(0, 0.44 * s, 0.05, 0.02 * s, 10), CORAL), casts=False)


@piece
def robot_arm(self: Place, color: str = "#eda04c", h: float = 1.9, side: int = 1) -> None:
    """An arm that works over a belt; side=1 it reaches to the right, -1 to the left."""
    k = h / 1.9
    q = lambda x, y: (side * x * k, y * k)
    self.drum(0, 0, 0.32 * k, 0.34 * k, 0.16 * k, INK, n=16)
    self.drum(0, 0.16 * k, 0.32 * k, 0.24 * k, 0.4 * k, color, r2=0.19 * k, n=16, bands=((0.0, 0.18, shadow(color, 0.25)),))
    z = 0.3 * k
    joints = [q(0, 0.72), q(-0.28, 1.5), q(0.52, 1.86), q(0.78, 1.42)]
    for (a, b), t in zip(itertools.pairwise(joints), (0.24, 0.19, 0.13)):
        self.add(bar(a, b, z, t * k, color), marks=[bar((a[0] * 0.8 + b[0] * 0.2, a[1] * 0.8 + b[1] * 0.2), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75), z, t * k * 0.3, light(color, 0.35))])
    self.add(*(f for (x, y), r in zip(joints, (0.2, 0.17, 0.14, 0.09)) for f in ((ring(x, y, z - 0.03, r * k, 20), INK), (ring(x, y, z - 0.03, r * k * 0.5, 14), STEEL))))
    x, y = joints[3]
    self.add(*(bar((x + s * 0.02, y), (x + s * 0.11 * k, y - 0.13 * k), z, 0.045 * k, INK) for s in (-1, 1)), *(bar((x + s * 0.11 * k, y - 0.12 * k), (x + s * 0.06 * k, y - 0.27 * k), z, 0.045 * k, INK) for s in (-1, 1)))


@piece
def control_panel(self: Place, w: float = 1.1, h: float = 1.0, color: str = "#6f9a96") -> None:
    """A desk of buttons, levers and needles."""
    from vectorframes.places import Glow

    a, b = -w / 2, w / 2
    self.box(a, 0, 0, w, h * 0.72, 0.5, color, side=shadow(color, 0.12), marks=[(self.front(a + 0.06, 0.08, b - 0.06, h * 0.6, 0), shadow(color, 0.1)), (self.front(a, 0, b, 0.07, 0), INK)])
    at = lambda u, v: (a + u * w, h * (0.72 + 0.28 * v), 0.4 * v)
    dots = [([at(u + math.cos(t) * 0.028, v + math.sin(t) * 0.07) for t in (math.tau * k / 10 for k in range(10))], Glow(c)) for (u, v), c in zip(((x / 8, y) for y in (0.2, 0.42) for x in range(1, 5)), (CORAL, BUTTER, "#8fd3c4", CORAL, "#8fd3c4", BUTTER, CORAL, "#8fd3c4"))]
    self.add(([at(0, 0), at(1, 0), at(1, 1), at(0, 1)], light(color, 0.25)), marks=[*dots, ([at(0.62, 0.15), at(0.93, 0.15), at(0.93, 0.85), at(0.62, 0.85)], INK), ([at(0.65, 0.22), at(0.9, 0.22), at(0.9, 0.78), at(0.65, 0.78)], Glow("#8fd3c4")), ([at(0.66, 0.4), at(0.72, 0.6), at(0.78, 0.35), at(0.84, 0.66), at(0.84, 0.6), at(0.78, 0.28), at(0.72, 0.52), at(0.66, 0.33)], Glow("#fdf6e2"))])
    self.box(a, h, 0.4, w, 0.02, 0.1, color)
    for x, c in ((a + 0.14, CORAL), (a + 0.3, BUTTER)):
        self.box(x, h * 0.88, 0.24, 0.02, 0.2, 0.02, STEEL)
        self.add((ring(x + 0.01, h * 0.88 + 0.21, 0.23, 0.035, 12), c))


@piece
def barrel(self: Place, color: str = TEAL, h: float = 0.88, r: float = 0.29) -> None:
    self.drum(0, 0, r, r, h, color, top=light(color, 0.2), n=18, bands=((0.0, 0.04, shadow(color, 0.3)), (0.32, 0.36, shadow(color, 0.25)), (0.64, 0.68, shadow(color, 0.25)), (0.96, 1.0, light(color, 0.35))))


@piece
def silo(self: Place, h: float = 5.0, r: float = 0.9, color: str = "#d9dcd9", band: str = CORAL, legs: float = 0.8) -> None:
    """A tall tank on legs, with its ladder."""
    for x in (-r * 0.75, r * 0.75):
        for z in (r * 0.4, r * 1.6):
            self.box(x - 0.06, 0, z - 0.06, 0.12, legs + 0.1, 0.12, shadow(color, 0.25))
    self.drum(0, legs * 0.4, r, r * 0.3, legs * 0.6, shadow(color, 0.12), r2=r, n=22)
    self.drum(0, legs, r, r, h - legs, color, n=22, bands=((0.62, 0.74, band), (0.3, 0.315, shadow(color, 0.15)), (0.9, 0.915, shadow(color, 0.15))))
    self.drum(0, h, r, r, r * 0.4, light(color, 0.2), r2=r * 0.25, n=22)
    for s in (-0.12, 0.09):
        self.box(s, legs, -0.06, 0.03, h - legs, 0.03, INK)
    for k in range(int((h - legs) / 0.3)):
        self.box(-0.1, legs + 0.15 + k * 0.3, -0.06, 0.2, 0.025, 0.025, INK)


@piece
def chimney(self: Place, h: float = 9.0, r: float = 0.5, color: str = "#c98872", smoke: bool = True, puffs: Sequence[str] = ("#c9c6d3", "#e6e0e0", "#faf3ea")) -> None:
    """A chimney of brick with its smoke, that the wind takes to the right."""
    self.drum(0, 0, r, r, h, color, top=INK, r2=r * 0.72, n=16, bands=((0.86, 0.9, CREAM), (0.94, 1.0, shadow(color, 0.2)), (0.5, 0.505, shadow(color, 0.15)), (0.25, 0.255, shadow(color, 0.15))))
    if smoke:
        for k, (x, y, s) in enumerate(((0.25, 0.55, 1.0), (0.95, 1.35, 1.5), (2.05, 2.2, 2.1))):
            self.crown(x, h + y, r + 0.05 * k, 1.1 * s, 0.75 * s, puffs, 3 + k, takes=False, casts=False, lumps=6)


@piece
def forklift(self: Place, color: str = BUTTER) -> None:
    """A small forklift from the side, its fork to the left with a box."""
    q = lambda *ps: [(x, y, 0.0) for x, y in ps]
    for x, r in ((-0.42, 0.24), (0.62, 0.2)):
        for z in (-0.03, 0.75):
            self.add((ring(x, r, z, r), INK), marks=[(ring(x, r, z, r * 0.5), STEEL)])
    body = q((-0.66, 0.2), (0.92, 0.2), (0.95, 0.85), (0.3, 0.95), (0.2, 0.62), (-0.3, 0.62), (-0.36, 0.95), (-0.66, 0.95))
    self.add(([(x, y, 0.72) for x, y, _ in body], shadow(color, 0.1)))
    self.add((body, color), marks=[(self.front(0.45, 0.45, 0.88, 0.7, 0), shadow(color, 0.2)), *((ring(x, r, 0, r + 0.05), INK) for x, r in ((-0.42, 0.24), (0.62, 0.2)))])
    self.box(0.28, 0.62, 0.15, 0.1, 0.55, 0.45, INK)
    self.box(-0.12, 0.62, 0.15, 0.42, 0.1, 0.45, INK)
    for x in (-0.58, 0.48):
        self.box(x, 0.95, 0.02, 0.05, 1.05, 0.05, INK)
    self.box(-0.68, 1.98, -0.02, 1.26, 0.06, 0.78, color, top=light(color, 0.2))
    for z in (0.1, 0.55):
        self.box(-0.8, 0.05, z, 0.07, 2.0, 0.07, STEEL)
        self.box(-1.55, 0.18, z, 0.78, 0.05, 0.08, INK)
    self.crate(-1.2, 0.08, 0.62, 0.55, 0.6, y=0.23)
