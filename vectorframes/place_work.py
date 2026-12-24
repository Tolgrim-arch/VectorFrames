"""The things of a laboratory, a hospital, a police station and a television studio: pieces for a `Place` like those of place_rooms.py (`p.microscope(...)`, `p.operating_table(...)`)."""

from __future__ import annotations

import itertools
import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

from vectorframes.colour import mix, shadow
from vectorframes.place_rooms import BUTTER, CORAL, CREAM, INK, STEEL, TEAL, WHITE, light, piece
from vectorframes.place_shops import star
from vectorframes.place_streets import ring

if TYPE_CHECKING:
    from vectorframes.places import P3, Face, Place

LEAF, LILAC, INDIGO, PALE_STEEL = "#8fb35c", "#9a86b8", "#4a679f", "#dfe5e6"


def bar(a: tuple[float, float], b: tuple[float, float], z: float, t: float, c: str) -> Face:
    """A straight strip from a to b, t wide, on a plane that faces the viewer."""
    n = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    u, v = (b[1] - a[1]) / n * t / 2, -(b[0] - a[0]) / n * t / 2
    return ([(a[0] + u, a[1] + v, z), (b[0] + u, b[1] + v, z), (b[0] - u, b[1] - v, z), (a[0] - u, a[1] - v, z)], c)


# ----------------------------------------------------------------------------- laboratory
@piece
def flask(self: Place, h: float = 0.24, color: str = TEAL, kind: str = "cone", full: float = 0.5, shines: bool = True) -> None:
    """Glass with something of a colour in it. kind: "cone", "ball", "tube", "beaker". At night what is inside shines a little."""
    g, w = "#dcebea", h * {"cone": 0.36, "ball": 0.34, "tube": 0.1, "beaker": 0.3}[kind]
    c = self.glow(color, light(color, 0.18)) if shines else color
    if kind == "cone":
        side = [(1, 0), (0.94, 0.07), (0.26, 0.66), (0.26, 0.95), (0.36, 1)]
    elif kind == "ball":
        side = [(0.5, 0), *((math.sin(a) * 1.0, 0.36 - math.cos(a) * 0.36) for a in (math.radians(d) for d in (45, 70, 95, 120, 145))), (0.24, 0.72), (0.24, 0.96), (0.34, 1)]
    else:
        side = [(0.7 if kind == "tube" else 1, 0), (1, 0.08), (1, 0.97), (1.12, 1)]
    q = lambda pts: [(u * w, v * h, 0.0) for u, v in pts] + [(-u * w, v * h, 0.0) for u, v in reversed(pts)]
    level = [(u, v) for u, v in side if v <= full]
    (u0, v0), (u1, v1) = max(level, key=lambda s: s[1]), min((s for s in side if s[1] > full), key=lambda s: s[1])
    k = (full - v0) / (v1 - v0)
    level.append((u0 + (u1 - u0) * k, full))
    self.add((q(side), g), marks=[(q([(u * 0.93, v if v else 0.015) for u, v in level]), c), (self.front(-level[-1][0] * w * 0.93, full * h - 0.008, level[-1][0] * w * 0.93, full * h + 0.004, 0), light(color, 0.45)), ([(-w * 0.62, h * 0.1, 0), (-w * 0.5, h * 0.1, 0), (-w * 0.18, h * 0.6, 0), (-w * 0.26, h * 0.6, 0)] if kind == "cone" else self.front(-w * 0.62, h * 0.18, -w * 0.45, h * 0.5, 0), "#f7fbf9")])


@piece
def tube_rack(self: Place, n: int = 6, colors: Sequence[str] = (CORAL, TEAL, BUTTER, LILAC, LEAF), color: str = "#c58a5c") -> None:
    w = n * 0.055 + 0.03
    for y in (0.0, 0.09):
        self.box(-w / 2, y, 0, w, 0.018, 0.09, color, top=light(color))
    for x in (-w / 2, w / 2 - 0.015):
        self.box(x, 0, 0, 0.015, 0.105, 0.09, color)
    for i in range(n):
        self.flask(-w / 2 + 0.043 + i * 0.055, 0.04, 0.2, colors[i % len(colors)], "tube", 0.35 + 0.1 * (i * 2 % 4), y=0.02)


@piece
def microscope(self: Place, color: str = CREAM, h: float = 0.42) -> None:
    """A microscope from the side."""
    s = h / 0.42
    q = lambda *ps: [(x * s, y * s, 0.06) for x, y in ps]
    self.box(-0.1 * s, 0, 0, 0.22 * s, 0.04 * s, 0.16, INK, top="#6d6c80")
    self.add((q((0.06, 0.04), (0.12, 0.04), (0.14, 0.2), (0.08, 0.33), (0.03, 0.31), (0.08, 0.19)), color), (q((-0.075, 0.13), (0.09, 0.13), (0.09, 0.155), (-0.075, 0.155)), INK), (q((-0.045, 0.18), (-0.005, 0.18), (0.015, 0.31), (-0.03, 0.33)), shadow(color, 0.12)),
             (q((-0.03, 0.31), (0.09, 0.27), (0.11, 0.33), (-0.01, 0.37)), color), (q((0.0, 0.35), (0.045, 0.335), (0.085, 0.42), (0.045, 0.435)), INK), (q((-0.04, 0.15), (-0.01, 0.15), (-0.01, 0.185), (-0.04, 0.185)), STEEL), (q((-0.05, 0.155), (0.0, 0.155), (0.0, 0.16), (-0.05, 0.16)), TEAL), ([(x, y, 0.06) for x, y, _ in ring(0.1 * s, 0.13 * s, 0, 0.028 * s, 12)], INK))


@piece
def whiteboard(self: Place, w: float = 1.4, h: float = 0.9, kind: str = "science", text: str = "") -> None:
    """A white board with things written on it. kind: "science" (a molecule, a curve and E=mc2), "case" (photographs joined by a red thread), "plan" (columns of notes). y: its lower edge."""
    r, z = self.r, 0.0
    f = lambda a, b, c, d, k: (self.front(-w / 2 + a * w, b * h, -w / 2 + c * w, d * h, z), k)
    pt = lambda u, v: (-w / 2 + u * w, v * h)
    marks: list[Face] = [f(0.03, 0.05, 0.97, 0.95, "#f8f7f1")]
    if kind == "science":
        nodes = [(0.12, 0.45), (0.2, 0.62), (0.3, 0.62), (0.38, 0.45), (0.3, 0.28), (0.2, 0.28)]
        for i, a in enumerate(nodes):
            marks.append(bar(pt(*a), pt(*nodes[(i + 1) % 6]), z, 0.018, INDIGO))
        marks += [bar(pt(0.38, 0.45), pt(0.47, 0.45), z, 0.018, INDIGO), *(([(x, y, z) for x, y, _ in ring(*pt(*a), 0, h * 0.05, 14)], CORAL if i % 3 == 0 else TEAL) for i, a in enumerate([*nodes, (0.47, 0.45)]))]
        marks += [bar(pt(0.58, 0.18), pt(0.94, 0.18), z, 0.014, INK), bar(pt(0.58, 0.18), pt(0.58, 0.58), z, 0.014, INK)]
        curve = [(0.58 + 0.35 * k / 10, 0.2 + 0.34 / (1 + math.exp(-(k - 5) * 0.9))) for k in range(11)]
        marks += [bar(pt(*a), pt(*b), z, 0.022, CORAL) for a, b in itertools.pairwise(curve)]
        marks += self.write(text or "H2O + CO2", 0, h * 0.74, z, h * 0.13, INDIGO, wide=w * 0.8)
    elif kind == "case":
        marks[0] = f(0.03, 0.05, 0.97, 0.95, "#d9b283")
        spots = [(0.16, 0.72), (0.48, 0.76), (0.8, 0.68), (0.28, 0.34), (0.62, 0.32), (0.87, 0.28)]
        for i, (u, v) in enumerate(spots):
            c = ("#f6cda4", "#cfe3e4", "#f7efd9")[i % 3]
            marks.append(f(u - 0.075, v - 0.12, u + 0.075, v + 0.13, CREAM))
            if i % 3 == 0:                                                       # somebody in silhouette: never a face
                x, y = pt(u, v)
                marks += [f(u - 0.06, v - 0.09, u + 0.06, v + 0.1, "#a9b8c9"), (ring(x, y + h * 0.03, z, h * 0.045, 14), INK), ([(x - w * 0.045, y - h * 0.09, z), (x + w * 0.045, y - h * 0.09, z), (x + w * 0.03, y - h * 0.02, z), (x - w * 0.03, y - h * 0.02, z)], INK)]
            else:
                marks += [f(u - 0.06, v - 0.09, u + 0.06, v + 0.1, c), *(f(u - 0.045, v + 0.05 - 0.05 * k, u + 0.02 + 0.01 * k, v + 0.068 - 0.05 * k, INK) for k in range(3))]
        for a, b in ((0, 1), (1, 2), (0, 3), (1, 4), (2, 5), (3, 4)):
            marks.append(bar(pt(spots[a][0], spots[a][1] + 0.12), pt(spots[b][0], spots[b][1] + 0.12), z, 0.01, "#d9553f"))
        marks += [(ring(*pt(u, v + 0.12), z, h * 0.018, 10), CORAL) for u, v in spots]
    else:
        for i in range(4):
            marks.append(f(0.07 + i * 0.23, 0.82, 0.24 + i * 0.23, 0.86, INK))
            for j in range(r.randint(2, 3)):
                marks.append(f(0.07 + i * 0.23, 0.6 - j * 0.22, 0.22 + i * 0.23, 0.76 - j * 0.22, (BUTTER, "#d98a9a", TEAL, "#a9c6e0")[(i + j) % 4]))
    self.box(-w / 2, 0, z, w, h, 0.03, STEEL, top=light(STEEL), marks=marks)
    self.box(-w / 2 + 0.1, -0.03, -0.06, w - 0.2, 0.03, 0.09, STEEL, top=light(STEEL, 0.5))


@piece
def tank(self: Place, r: float = 0.36, h: float = 1.9, color: str = "#8fd3c4", inside: str = "plant", lamp: bool = True) -> None:
    """A cylinder of glass full of water that shines, with a plant or bubbles in it."""
    from vectorframes.places import Glow

    base = 0.42
    self.drum(0, 0, r, r * 1.15, base, "#c6d0d4", top="#dfe6e7", n=20, bands=((0.2, 0.32, TEAL), (0.8, 1, "#a9b5bd")))
    self.drum(0, base, r, r, h - base - 0.2, Glow(mix(color, "#ffffff", 0.18)), top=Glow(light(color, 0.6)), n=20, casts=False)
    self.drum(0, h - 0.2, r, r * 1.15, 0.2, "#c6d0d4", top="#dfe6e7", n=20)
    z = -0.02
    if inside == "plant":
        for k in range(11):
            a = -0.9 + 1.8 * k / 10
            y0 = base + 0.12
            tall = (h - base) * (0.62 - abs(a) * 0.2)
            x1, y1 = math.sin(a) * tall * 0.42, y0 + math.cos(a) * tall
            self.add(([(0, y0, z), (x1 * 0.6 - 0.05, y0 + (y1 - y0) * 0.6, z), (x1, y1, z), (x1 * 0.6 + 0.05, y0 + (y1 - y0) * 0.55, z)], Glow(("#4f9a7e", "#6fb57f", "#a4cf7a")[k % 3])), casts=False)
    for _ in range(9):
        self.add((ring(self.r.uniform(-r * 0.7, r * 0.7), self.r.uniform(base + 0.2, h - 0.35), z - 0.005, self.r.uniform(0.012, 0.03), 12), Glow("#eafaf5")), casts=False)
    self.add((self.front(-r * 0.78, base + 0.1, -r * 0.68, h - 0.32, z - 0.006), Glow("#f1fffb")), casts=False)
    if lamp:
        self.lamp(0, base + 0.7, -0.15, light(color, 0.3), reach=2.6, power=0.75, aim=(0, -0.45, -1), shadows=False)


# ----------------------------------------------------------------------------- hospital
@piece
def operating_table(self: Place, w: float = 2.0, d: float = 0.62, h: float = 0.9, cloth: str = "#6fae9f", someone: bool = False) -> None:
    """The table of an operating theatre, along x, with its green cloth. someone: a shape under the cloth, no face."""
    self.box(-0.22, 0, 0.08, 0.44, 0.1, d - 0.16, "#aab5bd", top="#c3ccd2")
    self.box(-0.11, 0.1, 0.18, 0.22, h - 0.28, d - 0.36, STEEL, marks=[(self.front(-0.11, 0.1 + 0.1 * k, 0.11, 0.115 + 0.1 * k, 0.18), "#8f9aa6") for k in range(1, 5)])
    self.box(-w / 2, h - 0.18, 0, w, 0.07, d, STEEL)
    self.box(-w / 2, h - 0.11, 0, w, 0.11, d, "#5f7180", top="#74869a")
    self.box(-w / 2 + 0.05, h - 0.005, d * 0.16, 0.38, 0.09, d * 0.68, WHITE, top="#ffffff")
    n, a, b = 9, -w / 2 + 0.55, w / 2 + 0.02
    step = (b - a) / n
    for k in range(n):
        self.add(([(a + k * step, h + 0.02, -0.015), (a + (k + 1) * step, h + 0.02, -0.015), (a + (k + 1) * step - 0.01, h - 0.42 + 0.03 * (k % 2), -0.02), (a + k * step + 0.01, h - 0.42 + 0.03 * ((k + 1) % 2), -0.02)], mix(cloth, "#ffffff" if k % 2 else INK, 0.09)))
    self.add((self.lay(a, -0.015, b, d, h + 0.02), light(cloth, 0.16)))
    self.add(([(b, h + 0.02, -0.015), (b, h + 0.02, d), (b, h - 0.4, d), (b, h - 0.4, -0.015)], shadow(cloth, 0.1)))
    if someone:
        self.add(([(a, h + 0.02, d / 2), (a + 0.15, h + 0.22, d / 2), (a + 0.6, h + 0.2, d / 2), (b - 0.35, h + 0.14, d / 2), (b - 0.2, h + 0.22, d / 2), (b - 0.05, h + 0.02, d / 2)], light(cloth, 0.08)))


@piece
def surgical_lamp(self: Place, r: float = 0.42, drop: float = 0.7, tilt: float = 0.0, reach: float = 4.2, power: float = 1.0) -> None:
    """The great lamp of an operating theatre, that hangs from y (the ceiling) on its arm."""
    from vectorframes.places import Glow

    self.box(-0.035, -drop * 0.55, 0, 0.07, drop * 0.55, 0.07, "#c6d0d4")
    self.add(bar((0, -drop * 0.5), (tilt * 0.6, -drop), 0.035, 0.05, "#aab5bd"))
    x, y = tilt * 0.6, -drop
    self.drum(x, y - 0.09, 0, r * 0.98, 0.09, WHITE, top="#ffffff", r2=r * 0.55, n=24, casts=False)
    self.drum(x, y - 0.14, 0, r, 0.055, "#cfd8db", n=24, casts=False)
    face = lambda cx, cz, q, n=20: [(x + cx + math.cos(math.tau * k / n) * q, y - 0.143, cz + math.sin(math.tau * k / n) * q) for k in range(n)]
    self.add((face(0, 0, r * 0.94, 24), "#e3eaea"), marks=[(face(math.cos(math.tau * k / 6) * r * 0.58, math.sin(math.tau * k / 6) * r * 0.58, r * 0.22), Glow("#fffbe6")) for k in range(6)] + [(face(0, 0, r * 0.24), Glow("#fffbe6"))], casts=False)
    self.lamp(x, y - 0.2, 0, "#fffaf0", reach=reach, power=power, always=True)


@piece
def iv_stand(self: Place, h: float = 1.85, color: str = "#f0d27a") -> None:
    self.drum(0, 0, 0, 0.2, 0.04, "#aab5bd", r2=0.05, n=10)
    self.box(-0.012, 0.04, -0.012, 0.024, h - 0.04, 0.024, STEEL)
    self.box(-0.16, h - 0.02, -0.012, 0.32, 0.022, 0.022, STEEL)
    self.add(([(-0.2, h - 0.38, -0.03), (-0.07, h - 0.38, -0.03), (-0.06, h - 0.07, -0.03), (-0.21, h - 0.07, -0.03)], "#e6f0ee"), marks=[(self.front(-0.21, h - 0.38, -0.06, h - 0.18, -0.03), color)])
    self.add(bar((-0.135, h - 0.38), (-0.12, h - 0.8), -0.03, 0.012, "#dfeae8"), bar((-0.12, h - 0.8), (0.03, h - 1.05), -0.03, 0.012, "#dfeae8"))


@piece
def trolley(self: Place, w: float = 0.7, h: float = 0.82, d: float = 0.42, tools: bool = True, color: str = STEEL) -> None:
    """A table on wheels with instruments on a cloth."""
    for x in (-w / 2, w / 2 - 0.025):
        for z in (0, d - 0.025):
            self.box(x, 0.05, z, 0.025, h - 0.05, 0.025, color)
            self.add((ring(x + 0.0125, 0.035, z, 0.035, 10), INK))
    for y in (0.3, h):
        self.box(-w / 2, y, 0, w, 0.03, d, color, top=PALE_STEEL)
    if tools:
        self.add((self.lay(-w / 2 + 0.04, 0.03, w / 2 - 0.04, d - 0.03, h + 0.032), "#7fb7ab"), marks=[(self.lay(-w / 2 + 0.1 + i * 0.09, 0.08, -w / 2 + 0.125 + i * 0.09, d - 0.1 - 0.04 * (i % 3), h + 0.032), "#eef2f2") for i in range(int((w - 0.2) / 0.09) + 1)], casts=False)
        self.box(-w / 2 + 0.08, 0.33, 0.08, w * 0.4, 0.13, d - 0.16, TEAL, top=light(TEAL))
        self.box(w * 0.08, 0.33, 0.08, w * 0.3, 0.09, d - 0.16, CREAM)


@piece
def monitor_cart(self: Place, kind: str = "heart", h: float = 1.5, color: str = "#e6e4da") -> None:
    """A tower of machines on wheels with a screen that shines on top."""
    self.box(-0.26, 0.08, 0, 0.52, h - 0.52, 0.42, color, side=shadow(color, 0.12), top=light(color), marks=[
        m for k in range(3) for m in ((self.front(-0.22, 0.14 + k * 0.29, 0.22, 0.38 + k * 0.29, 0), "#c3cdd2"), (self.front(-0.18, 0.28 + k * 0.29, 0.0, 0.33 + k * 0.29, 0), self.glow("#5d6f7f", ("#8df0b4", "#ffd58a", "#8fd0f0")[k])), (ring(0.07, 0.29 + k * 0.29, 0, 0.026, 12), (CORAL, TEAL, BUTTER)[k]), (ring(0.15, 0.29 + k * 0.29, 0, 0.026, 12), INK))])
    for x in (-0.2, 0.2):
        self.add((ring(x, 0.045, -0.002, 0.045, 12), INK))
    self.screen(0, 0.1, 0.5, 0.34, kind, 0.08, y=h - 0.44)


@piece
def xray(self: Place, w: float = 0.6, h: float = 0.72, kind: str = "chest") -> None:
    """A plate on its box of light, on a wall. kind: "chest" or "hand"."""
    from vectorframes.places import Glow

    bone, z = Glow("#dff1f5"), 0.0
    at = lambda *ps: [(u * w / 2, v * h, z) for u, v in ps]
    marks: list[Face] = [(self.front(-w / 2 + 0.03, 0.03, w / 2 - 0.03, h - 0.03, z), Glow("#3f5f86"))]
    if kind == "chest":
        marks += [(at((-0.07, 0.1), (0.07, 0.1), (0.07, 0.9), (-0.07, 0.9)), bone)]
        for k in range(5):
            y, q = 0.26 + k * 0.125, 0.72 - abs(k - 1.5) * 0.09
            for s in (-1, 1):
                up = [(s * q * t, y + 0.075 * math.sin(math.pi * t) - 0.07 * t) for t in (i / 8 for i in range(9))]
                marks.append((at(*up, *((u, v - 0.035) for u, v in reversed(up))), bone))
        marks += [(at((s * 0.08, 0.84), (s * 0.7, 0.88), (s * 0.72, 0.84), (s * 0.08, 0.8)), bone) for s in (-1, 1)]
    else:
        for i, (u, tall) in enumerate(((-0.42, 0.3), (-0.2, 0.42), (0.02, 0.46), (0.24, 0.4))):
            for k in range(3):
                y = 0.42 + tall * k / 3
                marks.append((at((u - 0.05, y), (u + 0.05, y), (u + 0.045, y + tall / 3 - 0.025), (u - 0.045, y + tall / 3 - 0.025)), bone))
            marks.append((at((u * 0.6 - 0.05, 0.2), (u * 0.6 + 0.05, 0.2), (u + 0.05, 0.4), (u - 0.05, 0.4)), bone))
        marks += [(at((0.3, 0.24), (0.4, 0.2), (0.62, 0.44), (0.53, 0.48)), bone), (at((-0.3, 0.07), (0.2, 0.07), (0.24, 0.17), (-0.32, 0.17)), bone)]
    self.box(-w / 2, 0, z, w, h, 0.05, WHITE, top="#ffffff", marks=marks)


@piece
def ambulance(self: Place, stripe: str = CORAL, color: str = WHITE) -> None:
    """An ambulance from the side, its nose to the left (4.6 m)."""
    glass, dark = "#8fb4c8", shadow(color, 0.4)
    g = lambda c, n: self.glow(c, n)
    for x in (-1.45, 1.35):
        for z in (-0.02, 1.72):
            self.add((ring(x, 0.36, z, 0.36), INK), marks=[(ring(x, 0.36, z, 0.2), STEEL)])
    outline: list[P3] = [(-2.3, 0.3, 0), (2.3, 0.3, 0), (2.3, 2.35, 0), (-0.75, 2.35, 0), (-1.55, 1.35, 0), (-2.25, 1.15, 0)]
    marks: list[Face] = [(self.front(-2.3, 0.85, 2.3, 1.05, 0), stripe), (self.front(-2.3, 0.3, 2.3, 0.4, 0), dark), ([(-1.4, 1.35, 0), (-0.72, 1.35, 0), (-0.72, 2.12, 0), (-0.82, 2.12, 0)], glass), (self.front(0.9, 1.45, 1.9, 2.0, 0), glass), (self.front(-0.62, 0.45, -0.6, 2.2, 0), dark),
                         (ring(0.15, 1.65, 0, 0.3, 24), stripe), (self.front(0.09, 1.45, 0.21, 1.85, 0), CREAM), (self.front(-0.05, 1.59, 0.35, 1.71, 0), CREAM), *((ring(x, 0.36, 0, 0.45), INK) for x in (-1.45, 1.35)), (self.front(-2.3, 0.68, -2.12, 0.82, 0), g(CREAM, "#fff2c8")), *self.write("救急", 1.4, 1.12, 0, 0.24, stripe)]
    self.add((outline, color), marks=marks)
    self.add(([(x, y, 1.75) for x, y, _ in outline], color))
    for a, b, c in ((outline[3], outline[2], light(color, 0.4)), (outline[4], outline[3], light(glass, 0.2)), (outline[5], outline[4], light(color, 0.2)), (outline[0], outline[5], color), (outline[2], outline[1], shadow(color, 0.1))):
        self.add(([a, b, (b[0], b[1], 1.75), (a[0], a[1], 1.75)], c))
    self.box(-0.6, 2.35, 0.3, 0.45, 0.16, 1.1, g(CORAL, "#ff7a63"))


# ----------------------------------------------------------------------------- police
@piece
def patrol_car(self: Place, dark: str = INK) -> None:
    """A police car from the side, white over dark, with its light."""
    self.taxi(0, 0, WHITE, dark, sign=False)
    self.add((self.front(-2.0, 0.38, 2.0, 0.64, -0.004), dark), casts=False)
    for x in (-1.25, 1.2):
        self.add((ring(x, 0.33, -0.008, 0.42), dark), (ring(x, 0.33, -0.026, 0.33), INK), (ring(x, 0.33, -0.028, 0.18), STEEL), casts=False)
    self.add(*self.write("警察", 0.5, 0.41, -0.008, 0.2, CREAM), casts=False)
    self.add((star(-0.72, 0.76, -0.008, 0.09), BUTTER), casts=False)
    self.box(-0.12, 1.42, 0.3, 0.42, 0.13, 1.0, self.glow("#d9553f", "#ff7a63"))
    self.box(0.0, 1.55, 0.36, 0.18, 0.03, 0.88, STEEL)


@piece
def bars(self: Place, w: float = 1.4, h: float = 2.2, color: str = "#8b97a6", gap: float = 0.13, door: bool = True) -> None:
    """The bars of a cell, with its door and its lock."""
    for y in (0.04, h * 0.5, h - 0.06):
        self.box(-w / 2, y, 0, w, 0.06, 0.05, color, top=light(color))
    for i in range(int(w / gap) + 1):
        self.box(-w / 2 + i * gap, 0, 0.01, 0.03, h, 0.03, color, side=shadow(color, 0.2))
    if door:
        for x in (-w * 0.02, w * 0.46):
            self.box(x, 0, -0.02, 0.06, h, 0.06, shadow(color, 0.12))
        self.box(0.02, h * 0.42, -0.05, 0.16, 0.24, 0.06, "#6d7796", marks=[(ring(0.1, h * 0.42 + 0.14, -0.05, 0.03, 12), BUTTER), (self.front(0.09, h * 0.42 + 0.05, 0.11, h * 0.42 + 0.13, -0.05), BUTTER)])


@piece
def lockers(self: Place, n: int = 3, h: float = 1.8, d: float = 0.42, color: str = "#8fa3b3", w: float = 0.38) -> None:
    """A row of metal lockers."""
    a = -n * w / 2
    marks: list[Face] = []
    for i in range(n):
        x = a + i * w
        marks += [(self.front(x + 0.012, 0.06, x + w - 0.012, h - 0.02, 0), light(color, 0.12 + 0.06 * (i % 2))), *((self.front(x + 0.09, h - 0.16 - 0.05 * k, x + w - 0.09, h - 0.14 - 0.05 * k, 0), shadow(color, 0.3)) for k in range(4)), (self.front(x + w - 0.08, h * 0.5, x + w - 0.05, h * 0.58, 0), INK), (self.front(x + 0.1, h * 0.72, x + w - 0.1, h * 0.77, 0), CREAM)]
    self.box(a, 0, 0, n * w, h, d, color, side=shadow(color, 0.12), top=light(color, 0.3), marks=marks)


# ----------------------------------------------------------------------------- television
@piece
def news_desk(self: Place, w: float = 2.7, h: float = 0.98, d: float = 0.66, text: str = "ニュース", color: str = INDIGO, trim: str = CORAL, bend: float = 0.32) -> None:
    """The desk of who reads the news: three faces, the middle one towards the viewer, with the name of the programme shining in front."""
    from vectorframes.places import Glow

    m = w * 0.31
    lines = [(-w / 2, bend), (-m, 0.0), (m, 0.0), (w / 2, bend)]
    for i, ((x0, z0), (x1, z1)) in enumerate(itertools.pairwise(lines)):
        at = lambda u, y, x0=x0, z0=z0, x1=x1, z1=z1: (x0 + (x1 - x0) * u, y, z0 + (z1 - z0) * u)
        strip = lambda lo, hi, c, u0=0.0, u1=1.0, at=at: ([at(u0, lo), at(u1, lo), at(u1, hi), at(u0, hi)], c)
        marks = [strip(0, 0.1, INK), strip(0.1, 0.14, Glow("#ffd9a0")), strip(h - 0.17, h - 0.12, trim), strip(0.22, h - 0.24, light(color, 0.1), 0.05, 0.95)]
        if i == 1:
            marks += [strip(0.24, h - 0.26, Glow(mix(trim, "#ffffff", 0.06)), 0.07, 0.93), *self.write(text, 0, 0.36, 0, 0.32, Glow("#fff8ea"), wide=m * 1.5)]
        self.add(strip(0, h - 0.05, color), marks=marks)
    top = [(x, h, z - 0.06) for x, z in lines] + [(w / 2, h, bend + d * 0.5), (m, h, d), (-m, h, d), (-w / 2, h, bend + d * 0.5)]
    self.add((top, "#e9dcc6"))
    for (x0, z0), (x1, z1) in itertools.pairwise(lines):
        self.add(([(x0, h - 0.05, z0 - 0.06), (x1, h - 0.05, z1 - 0.06), (x1, h, z1 - 0.06), (x0, h, z0 - 0.06)], "#fbf0d8"))


@piece
def studio_camera(self: Place, h: float = 1.5, color: str = INK) -> None:
    """A studio camera on its pedestal, seen from behind and from the side: it looks to the right and away. Good for a corner of the first plane."""
    self.drum(0, 0, 0, 0.32, 0.1, shadow(color, 0.1), r2=0.24, n=14)
    self.box(-0.06, 0.1, -0.06, 0.12, h - 0.42, 0.12, "#6d6c80", side="#5b5a70")
    self.box(-0.22, h - 0.32, -0.12, 0.5, 0.36, 0.5, color, side=shadow(color, 0.2), top=light(color, 0.2), marks=[(self.front(-0.16, h - 0.24, 0.1, h - 0.04, -0.12), self.glow("#8fc1d6", "#a9d9ea")), (ring(0.2, h - 0.08, -0.12, 0.025, 12), CORAL)])
    self.box(0.05, h - 0.26, 0.38, 0.2, 0.22, 0.24, shadow(color, 0.15))
    self.box(-0.2, h + 0.04, 0.1, 0.42, 0.05, 0.14, color)
    self.add(bar((-0.3, h - 0.5), (-0.05, h - 0.3), -0.14, 0.035, color))


@piece
def spotlight(self: Place, aim: float = 0.0, color: str = INK, on: bool = True) -> None:
    """A spotlight that hangs from y, on a truss. aim: metres to the side that its face looks at."""
    from vectorframes.places import Glow

    self.box(-0.012, -0.14, 0, 0.024, 0.14, 0.024, color)
    q = lambda *ps: [(x + aim * 0.22 * (-(y + 0.14)), y, z) for x, y, z in ps]
    self.add((q((-0.09, -0.14, 0), (0.09, -0.14, 0), (0.13, -0.42, 0), (-0.13, -0.42, 0)), color), marks=[(q((-0.13, -0.42, 0), (0.13, -0.42, 0), (0.125, -0.37, 0), (-0.125, -0.37, 0)), Glow("#fff3cf") if on else "#6d6c80")], casts=False)
    for s in (-1, 1):
        self.add((q((s * 0.13, -0.42, 0), (s * 0.2, -0.5, 0), (s * 0.12, -0.3, 0)), light(color, 0.12)), casts=False)


@piece
def truss(self: Place, w: float = 4.0, color: str = "#5d5c72", h: float = 0.2) -> None:
    """A beam of thin iron for lights, along x."""
    n = max(2, round(w / 0.3))
    faces: list[Face] = [(self.front(-w / 2, 0, w / 2, 0.03, 0), color), (self.front(-w / 2, h - 0.03, w / 2, h, 0), color)]
    faces += [bar((-w / 2 + w * i / n, 0.015 if i % 2 else h - 0.015), (-w / 2 + w * (i + 1) / n, h - 0.015 if i % 2 else 0.015), 0, 0.02, color) for i in range(n)]
    self.add(*faces, casts=False)


__all__ = ["bar"]
