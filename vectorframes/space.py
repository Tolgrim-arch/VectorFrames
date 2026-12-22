"""Perspective: rooms, streets, buildings and boxes measured in metres, and the size a person has at each distance.

    sp = Space(horizon=900, eye=1.6)                       # eye height: 0.4 makes things heroic, 6 looks down on them
    x, y, m = sp.at(-0.8, 4)                               # a point of the floor: pixels, and px per metre there
    [sp.room("den", 5, 2.8, 6, wall="#d8c7a8", floor="#8a5a3c"), sp.box("desk", 0.4, 3.5, 1.6, 0.75, 0.7, "#7a4b2e"), Character("ana", x=x, y=y, size=m * 1.68 / 660).element(d)]

x goes right, z away from the viewer, y up, floor at 0. `turn` rotates the camera: 0 is one vanishing point, 25 to 40 is a corner view with two.
For isometric drawings without perspective, `technical.Iso`. Draw from far to near.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from itertools import product
from typing import Any

from vectorframes import colour
from vectorframes.elements import Element, Gradient, Group, Path

P3 = tuple[float, float, float]
Plane = Callable[[float, float], P3]


class Space:
    def __init__(self, width: float = 1080, height: float = 1920, *, horizon: float | None = None, eye: float = 1.6, turn: float = 0.0, lens: float = 1.0, x: float | None = None,
                 light: str = "left") -> None:
        """lens: 0.6 is a wide angle that exaggerates depth, 2 a telephoto that flattens it. x: screen x of the vanishing point. light: the side it comes from."""
        self.horizon, self.eye, self.f, self.cx = height * 0.46 if horizon is None else horizon, eye, width * lens, width / 2 if x is None else x
        self.c, self.s, self.light = math.cos(math.radians(turn)), math.sin(math.radians(turn)), light

    def _view(self, p: P3) -> P3:
        return p[0] * self.c - p[2] * self.s, p[1] - self.eye, p[0] * self.s + p[2] * self.c

    def _screen(self, v: P3) -> tuple[float, float]:
        return self.cx + self.f * v[0] / v[2], self.horizon - self.f * v[1] / v[2]

    def point(self, x: float, y: float, z: float) -> tuple[float, float]:
        v = self._view((x, y, z))
        if v[2] < 0.05:
            raise ValueError(f"({x}, {y}, {z}) is behind the camera: give it more z")
        return self._screen(v)

    def at(self, x: float, z: float, y: float = 0.0) -> tuple[float, float, float]:
        """Screen x, y and pixels per metre at a point: where to put a character and how big."""
        return (*self.point(x, y, z), self.f / self._view((x, y, z))[2])

    def outline(self, pts: Sequence[P3]) -> str:
        """Path of a flat face; what falls behind the camera is cut, not turned inside out. Empty if nothing is left."""
        v, near, out = [self._view(p) for p in pts], 0.12, []
        for a, b in zip(v, [*v[1:], v[0]], strict=True):
            if a[2] >= near:
                out.append(a)
            if (a[2] >= near) != (b[2] >= near):
                k = (near - a[2]) / (b[2] - a[2])
                out.append(tuple(a[i] + (b[i] - a[i]) * k for i in range(3)))
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in map(self._screen, out)) + "Z" if len(out) > 2 else ""

    def face(self, id: str, pts: Sequence[P3], color: str | Gradient, **kw: Any) -> Path:
        return Path(id, d=self.outline(pts) or "M0 0", fill=color, **kw)

    def floor(self, id: str, x0: float, x1: float, z0: float, z1: float, color: str, y: float = 0.0, **kw: Any) -> Path:
        """A flat patch: a road, a rug, a pavement, a pool of light."""
        return self.face(id, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], color, **kw)

    def tiles(self, id: str, plane: Plane, w: float, h: float, cols: int, rows: int, color: str, gap: float = 0.012, **kw: Any) -> Path:
        """Joints between boards, tiles or bricks on a plane: they get thinner with distance, unlike strokes. cols or rows 1 = none in that direction."""
        q = lambda a, b, c, e: self.outline([plane(a, b), plane(c, b), plane(c, e), plane(a, e)])
        return Path(id, d="".join([q(w * i / cols - gap / 2, 0, w * i / cols + gap / 2, h) for i in range(1, cols)] + [q(0, h * j / rows - gap / 2, w, h * j / rows + gap / 2) for j in range(1, rows)]) or "M0 0", fill=color, **kw)

    def _tones(self, color: str) -> dict[str, str]:
        dark, half = colour.shadow(color, 0.62), colour.shadow(color, 0.3)
        return {"front": half if self.light == "back" else color, "left": colour.light(color, 0.18) if self.light == "left" else dark, "right": colour.light(color, 0.18) if self.light == "right" else dark, "top": colour.light(color, 0.4)}

    def _walls(self, x: float, z: float, w: float, h: float, d: float, y: float = 0.0) -> dict[str, tuple[Plane, float]]:
        """The vertical faces that the camera sees, each with its plane (along, up) and its length. x is the centre, z the near side."""
        a, b, out = x - w / 2, x + w / 2, {}
        if b < 0:
            out["right"] = (lambda u, v: (b, y + v, z + u)), d
        if a > 0:
            out["left"] = (lambda u, v: (a, y + v, z + d - u)), d
        if z > 0:
            out["front"] = (lambda u, v: (a + u, y + v, z)), w
        return out

    def box(self, id: str, x: float, z: float, w: float, h: float, d: float, color: str, y: float = 0.0, shadow: bool = True) -> Group:
        """A block standing at height y, centred on x, with its near side at z: tables, screens, crates, parcels, plinths."""
        g, tone = Group(id), self._tones(color)
        if shadow and y == 0:
            s = 0.35 * h * (1 if self.light == "left" else -1)
            g.add(self.floor(f"{id}_sh", min(x - w / 2, x - w / 2 + s), max(x + w / 2, x + w / 2 + s), z + 0.02, z + d * 1.1, "#1b2340", opacity=0.25))
        for k, (pl, n) in self._walls(x, z, w, h, d, y).items():
            g.add(self.face(f"{id}_{k}", [pl(0, 0), pl(n, 0), pl(n, h), pl(0, h)], tone[k]))
        if abs(y + h - self.eye) > 1e-6:
            up = y + h if y + h < self.eye else y if y > self.eye else None
            if up is not None:
                g.add(self.floor(f"{id}_top", x - w / 2, x + w / 2, z, z + d, tone["top"] if up > y else colour.shadow(color, 0.9), y=up))
        return g

    def room(self, id: str, w: float, h: float, d: float, wall: str, floor: str, ceiling: str | None = None, boards: int = 9, skirting: str | None = None) -> Group:
        """An interior seen from inside, d metres deep: three walls of different value, boards, skirting and the dark of the corners."""
        a, b, g = -w / 2, w / 2, Group(id)
        side = {"left": colour.shadow(wall, 0.42), "right": colour.shadow(wall, 0.2)} if self.light == "left" else {"left": colour.shadow(wall, 0.2), "right": colour.shadow(wall, 0.42)}
        n = 0.0
        g.add(self.floor(f"{id}_floor", a, b, n, d, floor), self.tiles(f"{id}_boards", lambda u, v: (a + u, 0, n + v), w, d, boards, 1, colour.shadow(floor, 0.45), gap=0.014),
              self.face(f"{id}_back", [(a, 0, d), (b, 0, d), (b, h, d), (a, h, d)], wall),
              self.face(f"{id}_left", [(a, 0, n), (a, 0, d), (a, h, d), (a, h, n)], side["left"]), self.face(f"{id}_right", [(b, 0, n), (b, 0, d), (b, h, d), (b, h, n)], side["right"]),
              self.floor(f"{id}_ceil", a, b, n, d, ceiling or colour.light(wall, 0.3), y=h))
        sk, t = skirting or colour.light(wall, 0.6), 0.12
        g.add(self.face(f"{id}_s1", [(a, 0, d), (b, 0, d), (b, t, d), (a, t, d)], sk), self.face(f"{id}_s2", [(a, 0, n), (a, 0, d), (a, t, d), (a, t, n)], colour.shadow(sk, 0.25)),
              self.face(f"{id}_s3", [(b, 0, n), (b, 0, d), (b, t, d), (b, t, n)], colour.shadow(sk, 0.25)))
        g.add(Path(f"{id}_dark", d=self.outline([(a, 0, d), (b, 0, d), (b, 0, d - 0.35), (a, 0, d - 0.35)]), fill="#1b1a2c", opacity=0.16))
        return g

    def opening(self, id: str, plane: Plane, u: float, v: float, w: float, h: float, inside: str | Gradient, frame: str, bars: tuple[int, int] = (2, 1), t: float = 0.06, depth: float = 0.0) -> Group:
        """A window, door, poster or screen on a wall. plane(u, v) gives the 3D point; for the back wall of a room 6 m deep: lambda u, v: (u, v, 6)."""
        q = lambda a, b, c, e: self.outline([plane(a, b), plane(c, b), plane(c, e), plane(a, e)])
        g = Group(id, children=[Path(f"{id}_f", d=q(u - t, v - t, u + w + t, v + h + t), fill=frame), Path(f"{id}_in", d=q(u, v, u + w, v + h), fill=inside),
                                Path(f"{id}_sh", d=q(u, v + h * 0.9, u + w, v + h), fill="#1b2340", opacity=0.3)])
        d = "".join([q(u + w * i / bars[0] - t / 3, v, u + w * i / bars[0] + t / 3, v + h) for i in range(1, bars[0])] + [q(u, v + h * j / bars[1] - t / 3, u + w, v + h * j / bars[1] + t / 3) for j in range(1, bars[1])])
        return g.add(*([Path(f"{id}_b", d=d, fill=frame)] if d else []), Path(f"{id}_sill", d=q(u - t * 2, v - t * 2, u + w + t * 2, v - t * 0.6), fill=colour.light(frame, 0.4)))

    def building(self, id: str, x: float, z: float, w: float, h: float, d: float, color: str, *, floors: int = 4, cols: int = 4, roof: str = "flat", roof_color: str | None = None, glass: str = "#3d5a73",
                 lit: float = 0.0, lamp: str = "#ffd27a", door: bool = True, shop: str | None = None, seed: int = 1) -> Group:
        """A house or block: recessed windows with the shadow of the lintel and a sill, cornice or gable roof that sticks out, plinth and door.

        lit: share of windows with the light on. roof: "flat" | "gable". shop: colour of an awning over the ground floor."""
        if roof not in ("flat", "gable"):
            raise ValueError(f"no roof {roof!r}: use flat or gable")
        g, tone, rng = Group(id), self._tones(color), random.Random(seed)
        fh, rc = h / floors, roof_color or colour.shadow(color, 0.8)
        for k, (pl, n) in self._walls(x, z, w, h, d).items():
            base, m = tone[k], max(1, round(cols * n / w))
            q = lambda a, b, c, e, out=0.0, pl=pl, k=k: self.outline([_push(pl(*p), k, out) for p in ((a, b), (c, b), (c, e), (a, e))])
            on, off, shade, sill, cw = [], [], [], [], n / m
            for i, j in product(range(m), range(floors)):
                ground = j == 0 and k == "front"
                if ground and (shop or door and i == m // 2):
                    continue
                ww, wh = cw * 0.46, fh * 0.54
                a, b = cw * i + (cw - ww) / 2, fh * j + fh * 0.24
                (on if rng.random() < lit else off).append(q(a, b, a + ww, b + wh))
                shade.append(q(a, b + wh * 0.8, a + ww, b + wh) + q(a, b, a + ww * 0.14, b + wh))
                sill.append(q(a - ww * 0.12, b - fh * 0.045, a + ww * 1.12, b))
            g.add(self.face(f"{id}_{k}", [pl(0, 0), pl(n, 0), pl(n, h), pl(0, h)], base), Path(f"{id}_{k}_pl", d=q(0, 0, n, fh * 0.12), fill=colour.shadow(base, 0.5)))
            for name, parts, c, o in (("off", off, glass if k == "front" else colour.shadow(glass, 0.3), 1), ("on", on, lamp, 1), ("lintel", shade, "#161b30", 0.42), ("sill", sill, colour.light(base, 0.5), 1)):
                if parts:
                    g.add(Path(f"{id}_{k}_{name}", d="".join(parts), fill=c, opacity=o))
            if k == "front" and shop:
                g.add(Path(f"{id}_shop", d=q(n * 0.08, fh * 0.12, n * 0.92, fh * 0.74), fill=lamp if lit else glass), Path(f"{id}_shop_sh", d=q(n * 0.08, fh * 0.62, n * 0.92, fh * 0.74), fill="#161b30", opacity=0.4))
                for i in range(8):
                    a, b = n * (0.04 + 0.115 * i), n * (0.04 + 0.115 * (i + 1))
                    lo = [_push(pl(p, fh * 0.6), k, 0.9) for p in (a, b)]
                    g.add(self.face(f"{id}_aw{i}", [pl(a, fh * 0.9), pl(b, fh * 0.9), lo[1], lo[0]], shop if i % 2 == 0 else "#f6efe0"))
            elif k == "front" and door:
                a = cw * (m // 2) + cw * 0.25
                g.add(Path(f"{id}_door", d=q(a, 0, a + cw * 0.5, fh * 0.76), fill=colour.shadow(rc, 0.3)), Path(f"{id}_door_sh", d=q(a, fh * 0.68, a + cw * 0.5, fh * 0.76), fill="#161b30", opacity=0.4))
        o, a, b = min(0.45, w * 0.05) * (0.45 if roof == "flat" else 1), x - w / 2, x + w / 2
        if roof == "flat":
            if h > self.eye:                                                   # the underside of the cornice
                g.add(self.floor(f"{id}_soffit", a - o, b + o, z - o, z + d + o, colour.shadow(rc, 0.6), y=h))
            for k, (pl, n) in self._walls(x, z - o, w + 2 * o, fh * 0.16, d + 2 * o, h).items():
                g.add(self.face(f"{id}_co_{k}", [pl(0, 0), pl(n, 0), pl(n, fh * 0.16), pl(0, fh * 0.16)], self._tones(rc)[k]))
            for k, (pl, n) in self._walls(x, z, w, h, d).items():
                g.add(self.face(f"{id}_cs_{k}", [pl(0, h - fh * 0.12), pl(n, h - fh * 0.12), pl(n, h), pl(0, h)], "#161b30", opacity=0.3))
            if h + fh * 0.16 < self.eye:
                g.add(self.floor(f"{id}_roof", a - o, b + o, z - o, z + d + o, colour.light(rc, 0.3), y=h + fh * 0.16))
        else:                                                                  # the ridge goes away from the viewer, the gable faces them
            top, t = h + w * 0.42, self._tones(rc)
            g.add(self.face(f"{id}_gable", [(a, h, z), (b, h, z), (x, top, z)], tone["front"]))
            slopes = {"left": [(a - o, h - o * 0.8, z - o), (x, top, z - o), (x, top, z + d + o), (a - o, h - o * 0.8, z + d + o)], "right": [(b + o, h - o * 0.8, z - o), (x, top, z - o), (x, top, z + d + o), (b + o, h - o * 0.8, z + d + o)]}
            for k in ("left", "right") if x > 0 else ("right", "left"):
                (ax, ay, _), (bx, by, _) = slopes[k][0], slopes[k][1]
                if (ay - self.eye + (by - ay) / (bx - ax) * (0 - ax)) < 0 or (self.eye > by) or (k == "left" and ax > 0) or (k == "right" and ax < 0):
                    g.add(self.face(f"{id}_sl_{k}", slopes[k], t[k]))
            e = 0.16 * fh                                                      # the edge of the roof, in front of the gable, and the shadow it throws
            for k, px in (("left", a - o), ("right", b + o)):
                low = h - o * 0.8
                g.add(self.face(f"{id}_es_{k}", [(px, low - e, z), (x, top - e, z), (x, top - 2.4 * e, z), (px, low - 2.4 * e, z)], "#161b30", opacity=0.28),
                      self.face(f"{id}_ed_{k}", [(px, low, z - o), (x, top, z - o), (x, top - e * 1.3, z - o), (px, low - e, z - o)], colour.light(t[k], 0.25)))
        return g


def _push(p: P3, side: str, out: float) -> P3:
    """A point moved out of its wall."""
    return (p[0], p[1], p[2] - out) if side == "front" else (p[0] + (out if side == "right" else -out), p[1], p[2])


def stack(*items: tuple[float, Element]) -> list[Element]:
    """Elements with their distance, ordered from far to near: stack((4, desk), (9, house))."""
    return [e for _, e in sorted(items, key=lambda i: -i[0])]
