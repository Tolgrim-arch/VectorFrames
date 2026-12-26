"""Deformation: drawings, letters and pictures that bend, wave, melt, bulge and turn, with pins (puppet) and bones (rig).

    flag  = Deform("flag", [cloth, logo], wave(18, 420, pin="left"))                      # everything inside bends as one thing
    title = Deform("t", [Text("w", text="ELÁSTICO", size=190)], squash(keys((1, 0), (1.1, 0.4), (1.5, 0, "elastic_out"))), x=540, y=800)
    cat   = Puppet("cat", [drawing], pins={"feet": (0, 0), "head": (0, -300)}).pin("head", x=wiggle(1, 60))
    arm   = Rig("arm", [drawing], bones={"upper": ((0, 0), (0, 200)), "fore": ((0, 200), (0, 390), "upper")}).turn("fore", keys((0, 0), (1, -80, "smooth")))

A deformation is a function of time and place, so all of them can be combined: they apply in the order in which they are written. Numbers can be `Anim`s.
Measures: `u`, `v` are fractions of the box of the drawing at its start (0, 0 top left; 1, 1 bottom right); the rest are px.
Letters become outlines. What does not move inside costs nothing; what moves is stored once per frame, so bend the thing that matters and not the whole scene.
"""

from __future__ import annotations

import copy
import math
from collections.abc import Callable, Sequence
from dataclasses import replace
from typing import Any

from vectorframes.animation import Anim, _noise1
from vectorframes.elements import Element, Extent, Group, Outline, Path, _n, moments
from vectorframes.images import Picture
from vectorframes.outline import ID, Matrix, can, matrix_at, mul, path_of, pieces
from vectorframes.pathmath import Point, bounds

Map = Callable[[float, float], Point]
SIDES = {"left": (0.0, 0.5), "right": (1.0, 0.5), "top": (0.5, 0.0), "bottom": (0.5, 1.0), "center": (0.5, 0.5)}


def at(v: Any, t: float) -> float:
    return v.value(t) if isinstance(v, Anim) else float(v)


def place(where: str | Sequence[Any], t: float, box: Extent) -> Point:
    """A side by name, or (u, v), as px."""
    if isinstance(where, str):
        if where not in SIDES:
            raise ValueError(f"no side {where!r}: use {', '.join(SIDES)} or (u, v)")
        where = SIDES[where]
    elif any(isinstance(q, (int, float)) and abs(q) > 5 for q in where):
        raise ValueError(f"the point {tuple(where)} is in px: here it is a fraction of the drawing, (0, 0) its upper left corner and (1, 1) the lower right one")
    return box[0] + (box[2] - box[0]) * at(where[0], t), box[1] + (box[3] - box[1]) * at(where[1], t)


class Warp:
    """A deformation. `make(t, box)` returns the map of that moment. `straight`: it keeps straight lines straight, so they need no cutting."""

    def __init__(self, make: Callable[[float, Extent], Map], straight: bool = False) -> None:
        self.make, self.straight = make, straight

    def moving(self) -> list[Anim]:
        """The animations that it was given, whatever the deformation."""
        cells = [c.cell_contents for c in getattr(self.make, "__closure__", None) or ()]
        return [x for v in cells for x in (v if isinstance(v, (list, tuple)) else (v,)) if isinstance(x, Anim)]

    def map(self, t: float, box: Extent, owner: tuple[str, ...]) -> Map:
        return self.make(t, box)


# ----------------------------------------------------------------------------- the repertoire
def bend(angle: Any, axis: str = "y", root: str | Sequence[Any] | None = None) -> Warp:
    """The drawing curves as a reed: `angle` degrees between its two ends. axis "y": it stands on its base and leans (a stalk, a figure, a lamp);
    "x": a line of text that arches from its centre (positive: the ends go down). `root`: the point that stays."""
    if axis not in ("x", "y"):
        raise ValueError('axis is "x" or "y"')

    def make(t: float, box: Extent) -> Map:
        long = max(1e-6, box[2] - box[0] if axis == "x" else box[3] - box[1])
        k = math.radians(at(angle, t)) / long
        ox, oy = place(root or ("center" if axis == "x" else "bottom"), t, box)
        if abs(k) < 1e-7:
            return lambda x, y: (x, y)

        def go(x: float, y: float) -> Point:
            s, off = (x - ox, y - oy) if axis == "x" else (oy - y, x - ox)
            c, z = math.cos(k * s), math.sin(k * s)
            return (ox + z / k - off * z, oy + (1 - c) / k + off * c) if axis == "x" else (ox + (1 - c) / k + off * c, oy - z / k + off * z)

        return go

    return Warp(make)


def wave(amp: Any = 14, length: float = 400, speed: float = 0.8, axis: str = "x", pin: str | None = None) -> Warp:
    """A wave that travels: a flag (`pin="left"`: that side is held), water, a snake. speed: waves per second. axis "x": it runs sideways and lifts; "y": it runs down and sways."""
    if axis not in ("x", "y"):
        raise ValueError('axis is "x" or "y"')
    if pin is not None and pin not in ("left", "right", "top", "bottom"):
        raise ValueError("pin is left, right, top or bottom")

    def make(t: float, box: Extent) -> Map:
        a, w, h = at(amp, t), max(1e-6, box[2] - box[0]), max(1e-6, box[3] - box[1])
        held = {None: lambda x, y: 1.0, "left": lambda x, y: (x - box[0]) / w, "right": lambda x, y: (box[2] - x) / w,
                "top": lambda x, y: (y - box[1]) / h, "bottom": lambda x, y: (box[3] - y) / h}[pin]

        def go(x: float, y: float) -> Point:
            s = a * max(0.0, held(x, y)) * math.sin(math.tau * ((x if axis == "x" else y) / length - speed * t))
            return (x, y + s) if axis == "x" else (x + s, y)

        return go

    return Warp(make)


def squash(amount: Any, root: str | Sequence[Any] = "bottom", belly: float = 0.5) -> Warp:
    """Squash (positive, 0.3 = 30 % shorter) and stretch (negative) with the same mass: what it loses in height it gains in width, more in the middle (`belly`)."""

    def make(t: float, box: Extent) -> Map:
        sy = max(0.05, 1 - at(amount, t))
        extra, (ox, oy), h = 1 / sy - 1, place(root, t, box), max(1e-6, box[3] - box[1])

        def go(x: float, y: float) -> Point:
            v = max(0.0, min(1.0, (y - box[1]) / h))
            return ox + (x - ox) * (1 + extra * (1 - belly + belly * 6 * v * (1 - v))), oy + (y - oy) * sy

        return go

    return Warp(make)


def lean(amount: Any, root: str | Sequence[Any] = "bottom") -> Warp:
    """The top goes sideways and the base stays: 0.3 = 30 px for every 100 of height. With `drag(x, ...)` as the amount, a thing leans when it brakes."""

    def make(t: float, box: Extent) -> Map:
        k, (_, oy) = at(amount, t), place(root, t, box)
        return lambda x, y: (x + (oy - y) * k, y)

    return Warp(make, True)


def taper(top: Any = 1.0, bottom: Any = 1.0) -> Warp:
    """Width of the top and of the base: (0.4, 1.2) is a road, a skirt, a spaceship's beam."""

    def make(t: float, box: Extent) -> Map:
        a, b, ox, h = at(top, t), at(bottom, t), (box[0] + box[2]) / 2, max(1e-6, box[3] - box[1])
        return lambda x, y: (ox + (x - ox) * (a + (b - a) * (y - box[1]) / h), y)

    return Warp(make)


def twist(angle: Any, center: str | Sequence[Any] = "center", radius: float | None = None) -> Warp:
    """A whirl: the centre turns `angle` degrees and the edge stays."""

    def make(t: float, box: Extent) -> Map:
        a, (ox, oy) = math.radians(at(angle, t)), place(center, t, box)
        big = radius or math.hypot(box[2] - box[0], box[3] - box[1]) / 2 or 1.0

        def go(x: float, y: float) -> Point:
            dx, dy = x - ox, y - oy
            q = a * max(0.0, 1 - math.hypot(dx, dy) / big)
            c, s = math.cos(q), math.sin(q)
            return ox + dx * c - dy * s, oy + dx * s + dy * c

        return go

    return Warp(make)


def bulge(amount: Any = 0.5, center: str | Sequence[Any] = "center", radius: float = 220) -> Warp:
    """A lens: what is under it grows (negative: it sinks). Move it with an animated centre: `(keys((1, 0), (2, 1, "smooth")), 0.5)` runs along a word."""

    def make(t: float, box: Extent) -> Map:
        a, (ox, oy) = at(amount, t), place(center, t, box)

        def go(x: float, y: float) -> Point:
            dx, dy = x - ox, y - oy
            f = 1 + a * max(0.0, 1 - (dx * dx + dy * dy) / radius**2) ** 2
            return ox + dx * f, oy + dy * f

        return go

    return Warp(make)


def pull(point: str | Sequence[Any], dx: Any = 0.0, dy: Any = 0.0, radius: float = 260) -> Warp:
    """Something takes one point and pulls: only what is near follows, as rubber or skin. Let it go with "elastic_out"."""

    def make(t: float, box: Extent) -> Map:
        (ox, oy), mx, my = place(point, t, box), at(dx, t), at(dy, t)

        def go(x: float, y: float) -> Point:
            f = math.exp(-((x - ox) ** 2 + (y - oy) ** 2) / (radius * radius * 0.5))
            return x + mx * f, y + my * f

        return go

    return Warp(make)


def jelly(x: Anim | None = None, y: Anim | None = None, lag: float = 0.12, root: str | Sequence[Any] = "top") -> Warp:
    """What hangs arrives later. Give it the same `x` and `y` that move the element: the part far from `root` is `lag` seconds behind, and the drawing stretches and swings in between."""

    def make(t: float, box: Extent) -> Map:
        (ox, oy), long = place(root, t, box), max(1e-6, math.hypot(box[2] - box[0], box[3] - box[1]))
        nx, ny = x.value(t) if x else 0.0, y.value(t) if y else 0.0
        late: dict[float, Point] = {}

        def go(px: float, py: float) -> Point:
            d = round(math.hypot(px - ox, py - oy) / long, 3)
            if d not in late:
                late[d] = (x.value(t - lag * d) - nx if x else 0.0, y.value(t - lag * d) - ny if y else 0.0)
            return px + late[d][0], py + late[d][1]

        return go

    return Warp(make)


def shock(when: float, center: str | Sequence[Any] = "center", amp: float = 40, speed: float = 1400, width: float = 260, fade: float = 0.8) -> Warp:
    """One ring that crosses the drawing from `center` at `speed` px/s and pushes what it meets: a blow, a drop in the water."""

    def make(t: float, box: Extent) -> Map:
        u, (ox, oy) = t - when, place(center, t, box)
        if not 0 <= u <= fade:
            return lambda x, y: (x, y)
        front, a = u * speed, amp * (1 - u / fade) ** 1.5

        def go(x: float, y: float) -> Point:
            dx, dy = x - ox, y - oy
            r = math.hypot(dx, dy) or 1e-6
            k = max(0.0, 1 - abs(r - front) / width)
            f = 1 + a * k * k * (3 - 2 * k) / r
            return ox + dx * f, oy + dy * f

        return go

    return Warp(make)


def melt(amount: Any, drops: float = 6, seed: int = 1) -> Warp:
    """It runs down in uneven drops: 0 whole, 1 the longest drop is as long as the drawing is tall."""

    def make(t: float, box: Extent) -> Map:
        a, w, h = at(amount, t), max(1e-6, box[2] - box[0]), max(1e-6, box[3] - box[1])

        def go(x: float, y: float) -> Point:
            v = max(0.0, (y - box[1]) / h)
            drip = (0.5 + 0.5 * _noise1((x - box[0]) / w * drops, seed)) ** 2
            return x, y + a * h * (0.12 + 0.88 * drip) * v * v

        return go

    return Warp(make)


def tremble(amp: Any = 4, scale: float = 90, fps: float = 8, seed: int = 1) -> Warp:
    """The outline is drawn again `fps` times per second by a hand that is never exact."""

    def make(t: float, box: Extent) -> Map:
        a, k = at(amp, t), math.floor(t * fps + 1e-6) % 6
        n = lambda x, y, s: _noise1(x / scale + y / scale * 0.37 + 40 * k, s) + _noise1(y / scale - x / scale * 0.31 + 40 * k, s + 1)
        return lambda x, y: (x + a * n(x, y, seed) * 0.7, y + a * n(x, y, seed + 7) * 0.7)

    return Warp(make)


def tilt(rx: Any = 0.0, ry: Any = 0.0, rz: Any = 0.0, distance: float = 1100, center: str | Sequence[Any] = "center") -> Warp:
    """The flat drawing turns in space with real perspective. ry: like a door (positive: the right side goes away); rx: like a fallen sign (positive: the top goes away).
    A smaller `distance` exaggerates it. For several things in one space, `camera3d.Camera3D`."""

    def make(t: float, box: Extent) -> Map:
        ox, oy = place(center, t, box)
        turn = _turn(at(rx, t), at(ry, t), at(rz, t))

        def go(x: float, y: float) -> Point:
            X, Y, Z = turn(x - ox, y - oy, 0.0)
            k = distance / max(distance * 0.08, distance + Z)
            return ox + X * k, oy + Y * k

        return go

    return Warp(make, True)


def _turn(rx: float, ry: float, rz: float) -> Callable[[float, float, float], tuple[float, float, float]]:
    """Rotation in space: x right, y down, z away. First rz, then rx, then ry."""
    (a, b), (c, d), (e, f) = ((math.cos(math.radians(q)), math.sin(math.radians(q))) for q in (rz, rx, ry))

    def go(x: float, y: float, z: float) -> tuple[float, float, float]:
        x, y = x * a - y * b, x * b + y * a
        y, z = y * c + z * d, z * c - y * d
        x, z = x * e - z * f, z * e + x * f
        return x, y, z

    return go


def cylinder(turn: Any = 0.0, radius: float | None = None, distance: float = 1400) -> Warp:
    """The drawing printed around a can that turns: `turn` in degrees. What goes to the back disappears at the edge."""

    def make(t: float, box: Extent) -> Map:
        ox, oy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        r, a = radius or (box[2] - box[0]) / math.pi, math.radians(at(turn, t))

        def go(x: float, y: float) -> Point:
            q = max(-math.pi / 2, min(math.pi / 2, (x - ox) / r + a))
            k = distance / (distance + r * (1 - math.cos(q)))
            return ox + r * math.sin(q) * k, oy + (y - oy) * k

        return go

    return Warp(make)


def ball(turn: Any = 0.0, tip: Any = 0.0, radius: float | None = None) -> Warp:
    """The drawing printed on a ball that turns: degrees sideways (`turn`) and forwards (`tip`). Put a circle with a gradient under it and a gleam above.
    Nothing of it should pass exactly behind: a pattern of up to 5 radii wide, turned a little to each side. For the world, `Globe`."""

    def make(t: float, box: Extent) -> Map:
        ox, oy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        r, a, b = radius or (box[2] - box[0]) / math.pi, math.radians(at(turn, t)), math.radians(at(tip, t))

        def go(x: float, y: float) -> Point:
            lon, lat = (x - ox) / r + a, max(-1.5, min(1.5, (y - oy) / r))
            X, Y, Z = math.cos(lat) * math.sin(lon), math.sin(lat), math.cos(lat) * math.cos(lon)
            Y, Z = Y * math.cos(b) + Z * math.sin(b), Z * math.cos(b) - Y * math.sin(b)
            if Z < 0:                                                          # behind: flattened on the edge, where it has no area
                k = math.hypot(X, Y) or 1e-6
                X, Y = X / k, Y / k
            return ox + r * X, oy + r * Y

        return go

    return Warp(make)


# ----------------------------------------------------------------------------- the element
class _Cut(Group):
    """A group cut by an outline that bends with the rest."""

    def __init__(self, id: str, by: Outline, rule: str, children: list[Element]) -> None:
        super().__init__(id, children=children)
        self.by, self.rule = by, rule

    @property
    def edge(self) -> Path:
        return Path(f"{self.id}_by", d=self.by, rule=self.rule)

    def _local_box(self) -> Extent | None:                                     # what is outside the cut is not seen
        return self.edge._local_box()

    def _box_at(self, t: float) -> Extent | None:
        return self.edge._box_at(t)

    def _changes(self) -> bool:
        return True

    def vary(self, t: float) -> dict[str, str]:
        return {"_by|d": self.by.at(t)}

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        name = f"{prefix}{self.id}"
        return (f'<defs><clipPath id="{name}_clip"><path id="{name}_by" clip-rule="{self.rule}" d="{self.by.at(t)}"/></clipPath></defs>'
                f'<g clip-path="url(#{name}_clip)">{super()._shape(t, prefix)}</g>')


class _Tiles(Element):
    """A picture in small tiles, each one with the matrix that suits its place."""

    def __init__(self, src: Picture, go: Callable[[float], Map], n: int, **kw: Any) -> None:
        super().__init__(src.id, **kw)
        self.src, self.go = src, go
        k = max(src.w, src.h) / n
        self.nx, self.ny = max(1, round(src.w / k)), max(1, round(src.h / k))

    def _tiles(self, t: float) -> list[str]:
        go, w, h = self.go(t), self.src.w, self.src.h
        dx, dy, out = w / self.nx, h / self.ny, []
        grid = [[go(-w / 2 + i * dx, -h / 2 + j * dy) for i in range(self.nx + 1)] for j in range(self.ny + 1)]
        for j in range(self.ny):
            for i in range(self.nx):
                (ax, ay), (bx, by), (cx, cy), (ex, ey) = grid[j][i], grid[j][i + 1], grid[j + 1][i], grid[j + 1][i + 1]
                a, b = (bx - ax + ex - cx) / 2 / dx, (by - ay + ey - cy) / 2 / dx
                c, d = (cx - ax + ex - bx) / 2 / dy, (cy - ay + ey - by) / 2 / dy
                mx, my = (ax + bx + cx + ex) / 4, (ay + by + cy + ey) / 4
                out.append(f"matrix({a:.5f} {b:.5f} {c:.5f} {d:.5f} {mx:.2f} {my:.2f})")
        return out

    def vary(self, t: float) -> dict[str, str]:
        return {f"_t{i}|transform": m for i, m in enumerate(self._tiles(t))}

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        dx, dy, how = self.src.w / self.nx, self.src.h / self.ny, ' style="image-rendering:pixelated"' if self.src.pixelated else ""
        return "".join(f'<g id="{prefix}{self.id}_t{k}" transform="{m}"><image x="{_n(x * dx)}" y="{_n(y * dy)}" width="{_n(w * dx)}" height="{_n(h * dy)}" preserveAspectRatio="none"{how} href="{uri}"/></g>'
                       for k, (m, (x, y, w, h, uri)) in enumerate(zip(self._tiles(t), _pieces_of(self.src, self.nx, self.ny), strict=True)))


def _pieces_of(src: Picture, nx: int, ny: int) -> list[tuple[float, float, float, float, str]]:
    """The file cut in nx x ny little pictures, each a hair over the next one (or the seams are seen): x, y, w, h in tiles from its centre, and its data."""
    import base64
    import io

    from vectorframes.preview import _need

    if (done := getattr(src, "_cut", None)) and done[0] == (nx, ny):
        return done[1]
    _need("PIL")
    from PIL import Image

    im = Image.open(io.BytesIO(base64.b64decode(src._uri.split(",", 1)[1])))
    cx, cy, cw, ch = src.crop or (0, 0, src._pw, src._ph)
    im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB").crop((round(cx), round(cy), round(cx + cw), round(cy + ch)))
    if im.width > src.w * 2.2 and not src.pixelated:                           # more than twice what is seen only weighs
        im = im.resize((round(src.w * 2), max(1, round(src.w * 2 * im.height / im.width))), Image.Resampling.LANCZOS)
    out = []
    for j in range(ny):
        for i in range(nx):
            x0, y0 = max(0, math.floor(i * im.width / nx)), max(0, math.floor(j * im.height / ny))
            x1, y1 = min(im.width, math.ceil((i + 1) * im.width / nx) + 1), min(im.height, math.ceil((j + 1) * im.height / ny) + 1)
            data = io.BytesIO()
            tile = im.crop((x0, y0, x1, y1))
            tile.save(data, "PNG" if im.mode == "RGBA" or src.pixelated else "JPEG", **({} if im.mode == "RGBA" or src.pixelated else {"quality": 92, "subsampling": 0}))
            kind = "png" if im.mode == "RGBA" or src.pixelated else "jpeg"
            out.append((x0 * nx / im.width - i - 0.5, y0 * ny / im.height - j - 0.5, (x1 - x0) * nx / im.width, (y1 - y0) * ny / im.height, f"data:image/{kind};base64,{base64.b64encode(data.getvalue()).decode()}"))
    src._cut = ((nx, ny), out)
    return out


class Deform(Group):
    """Elements that are deformed together. Inside they keep their own movement, colours, clips, finishes and shaders.

    detail: px of the longest piece between two calculated points (smaller = smoother and heavier). tiles: parts along the long side of a picture.
    box: (x0, y0, x1, y1) that the fractions refer to, when the drawing at second 0 is not the reference."""

    def __init__(self, id: str, children: Sequence[Element], *warps: Warp, detail: float = 46, tiles: int = 10, box: Extent | None = None, digits: int = 1, **kw: Any) -> None:
        super().__init__(id, **kw)
        if wrong := [w for w in warps if not isinstance(w, Warp)]:
            raise ValueError(f"{id!r}: {wrong[0]!r} is not a deformation: use bend(), wave(), squash()... of vectorframes.deform")
        self.warps, self.detail, self.tiles, self._num = list(warps), detail, tiles, f"{{:.{digits}f}} {{:.{digits}f}}"
        self.box = box or _box(children)
        self._maps: tuple[tuple[float, tuple[str, ...]], Map] | None = None
        self.children = [self._copy(c, (), ()) for c in children]

    def add(self, *els: Element) -> Deform:
        self.children.extend(self._copy(c, (), ()) for c in els)
        return self

    def _map(self, t: float, owner: tuple[str, ...]) -> Map:
        if self._maps and self._maps[0] == (t, owner):
            return self._maps[1]
        steps = [w.map(t, self.box, owner) for w in self.warps]

        def go(x: float, y: float) -> Point:
            for f in steps:
                x, y = f(x, y)
            return x, y

        self._maps = ((t, owner), go)
        return go

    def _bent(self, shape: Element, chain: tuple[Element, ...], owner: tuple[str, ...]) -> Outline:
        straight = all(w.straight for w in self.warps)
        moves = shape._changes() or isinstance(shape, Path) and (shape.morphs() or isinstance(shape.draw, Anim))
        still = None if moves else path_of(shape)
        big = max(max(math.hypot(m[0], m[1]), math.hypot(m[2], m[3])) for m in (_chain(chain, i * 0.5) for i in range(6 if any(e.animated_props() for e in chain) else 1)))
        step = self.detail / max(big, 1e-3)

        def draw(t: float) -> str:
            a, b, c, d, e, f = _chain(chain, t)
            go, out = self._map(t, owner), []
            for cmd, pts in pieces(still if still is not None else path_of(shape, t), step, straight):
                out.append(cmd + " ".join(self._num.format(*go(a * x + c * y + e, b * x + d * y + f)) for x, y in pts))
            return "".join(out)

        return Outline(draw, tuple(moments([a for w in self.warps for a in w.moving()])))

    def _copy(self, e: Element, chain: tuple[Element, ...], owner: tuple[str, ...]) -> Element:
        """The same tree with every shape already in the coordinates of this group and bent; transforms are absorbed, the rest is kept."""
        chain, owner = (*chain, e), (*owner, e.id)
        rest = {"opacity": e.opacity, "blur": e.blur, "finish": e.finish}
        if isinstance(e, Group):
            g = copy.copy(e)
            g.x = g.y = g.rotation = 0.0
            g.scale_x = g.scale_y = 1.0
            g._area = None
            if isinstance(e, _Cut):                                            # what was bent already is bent again, with its cut
                g.by = self._bent(e.edge, (*chain, e.edge), owner)
            kids = [self._copy(c, chain, owner) for c in e.children]
            for name in e._inside:
                if getattr(e, name) is not None:
                    setattr(g, name, self._copy(getattr(e, name), chain, owner))
            if e.clip is not None:
                g.clip = None
                kids = [_Cut(f"{e.id}_cut", self._bent(e.clip, (*chain, e.clip), owner), getattr(e.clip, "rule", "nonzero"), kids)]
            g.children = kids
            return g
        if can(e):
            m = _chain(chain, 0.0)
            thick = e.stroke_width * math.sqrt(max(1e-6, abs(m[0] * m[3] - m[1] * m[2]))) if e.stroke_width else 0.0
            same = {k: getattr(e, k) for k in ("rule", "cap", "join")} if isinstance(e, Path) else {}
            return Path(e.id, d=self._bent(e, chain, owner), fill=e.fill, stroke=e.stroke, stroke_width=thick, **rest, **same)
        if isinstance(e, Picture):
            def go(t: float) -> Map:
                a, b, c, d, x0, y0 = _chain(chain, t)
                f = self._map(t, owner)
                return lambda x, y: f(a * x + c * y + x0, b * x + d * y + y0)

            return _Tiles(e, go, self.tiles, **rest)
        raise ValueError(f"{e.id!r} ({type(e).__name__}) cannot be deformed: use Rect, Ellipse, Path, Text, Picture and groups of them")


def _chain(chain: tuple[Element, ...], t: float) -> Matrix:
    m = ID
    for e in chain:
        m = mul(m, matrix_at(e, t))
    return m


def _box(children: Sequence[Element], t: float = 0.0) -> Extent:
    """The box of the real outlines at t (letters included), in the coordinates of the parent of `children`."""
    xs: list[float] = []
    ys: list[float] = []

    def visit(e: Element, m: Matrix) -> None:
        m = mul(m, matrix_at(e, t))
        if isinstance(e, Group) and e.clip is None and not isinstance(e, _Cut):
            for c in e.children:
                visit(c, m)
            return
        shape = e.edge if isinstance(e, _Cut) else e.clip if isinstance(e, Group) else e
        if shape is not e:
            m = mul(m, matrix_at(shape, t))
        if can(shape):
            d = path_of(replace(shape, draw=1.0) if isinstance(shape, Path) and shape.draws() else shape, t)
            b = bounds(d) if d != "M0 0" else None
        else:
            b = shape._local_box()
        if b:
            for x, y in ((b[0], b[1]), (b[2], b[1]), (b[0], b[3]), (b[2], b[3])):
                xs.append(m[0] * x + m[2] * y + m[4])
                ys.append(m[1] * x + m[3] * y + m[5])

    for c in children:
        visit(c, ID)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else (0.0, 0.0, 1.0, 1.0)


# ----------------------------------------------------------------------------- puppet and rig
def _carried(ps: Sequence[Point], qs: Sequence[Point], power: float) -> Map:
    """The plane when the points `ps` go to `qs`: moving least squares, rigid (Schaefer et al., 2006). Each place turns and moves as the points around it."""
    pairs = [(*p, *q) for p, q in zip(ps, qs, strict=True)]

    def go(x: float, y: float) -> Point:
        ws, total, mx, my, nx, ny = [], 0.0, 0.0, 0.0, 0.0, 0.0
        for px, py, qx, qy in pairs:
            w = 1 / ((px - x) ** 2 + (py - y) ** 2 + 1e-3) ** (power / 2)
            ws.append(w)
            total, mx, my, nx, ny = total + w, mx + w * px, my + w * py, nx + w * qx, ny + w * qy
        mx, my, nx, ny = mx / total, my / total, nx / total, ny / total
        c = z = 0.0
        for w, (px, py, qx, qy) in zip(ws, pairs, strict=True):
            ax, ay, bx, by = px - mx, py - my, qx - nx, qy - ny
            c, z = c + w * (ax * bx + ay * by), z + w * (ax * by - ay * bx)
        n = math.hypot(c, z)
        c, z, dx, dy = (c / n, z / n, x - mx, y - my) if n > 1e-9 else (1.0, 0.0, x - mx, y - my)
        return nx + dx * c - dy * z, ny + dx * z + dy * c

    return go


class Puppet(Deform):
    """The puppet tool: pins stuck in a drawing. The ones that move carry what is near and the others hold it; everything between them bends without tearing.

        Puppet("cat", [drawing], pins={"feet_l": (-60, 0), "feet_r": (60, 0), "head": (0, -320)}).pin("head", x=wiggle(1, 40), y=-320)

    Pins are in the coordinates of the drawing. Put pins where the thing must not move: at least two, usually four or more."""

    def __init__(self, id: str, children: Sequence[Element], pins: dict[str, Point], *warps: Warp, **kw: Any) -> None:
        if len(pins) < 2:
            raise ValueError(f"{id!r}: a puppet needs at least two pins, one that holds and one that moves")
        self.pins, self.to = dict(pins), {k: [p[0], p[1]] for k, p in pins.items()}
        super().__init__(id, children, Warp(self._pinned), *warps, **kw)

    def pin(self, name: str, x: Any = None, y: Any = None) -> Puppet:
        """Where a pin goes (number or Anim); what is not given stays."""
        if name not in self.pins:
            raise ValueError(f"{self.id!r} has no pin {name!r}: it has {', '.join(self.pins)}")
        for i, v in enumerate((x, y)):
            if v is not None:
                self.to[name][i] = v
        return self

    def _pinned(self, t: float, box: Extent) -> Map:
        ps = list(self.pins.values())
        qs = [(at(x, t), at(y, t)) for x, y in self.to.values()]
        if all(math.dist(p, q) < 1e-6 for p, q in zip(ps, qs, strict=True)):
            return lambda x, y: (x, y)

        return _carried(ps, qs, 2)


class Rig(Deform):
    """Bones inside a drawing. Each bone turns around its start, carries its children and bends what is around it.

        rig = Rig("arm", [sleeve, hand], bones={"upper": ((0, 0), (0, 200)), "fore": ((0, 200), (0, 390), "upper")})
        rig.turn("upper", keys((0, 0), (0.5, -60, "smooth")))        # degrees from how it was drawn, clockwise
        rig.reach(("upper", "fore"), x, y)                           # or: the end of the second bone goes to a point (inverse kinematics)

    skin: {id of an element inside: names of the bones that move it}; without it, the arm that hangs next to the body pulls the body too.
    stiff: 2 soft as rubber, 4 cloth, 8 almost cut-out paper."""

    def __init__(self, id: str, children: Sequence[Element], bones: dict[str, tuple], *warps: Warp, skin: dict[str, Sequence[str]] | None = None, stiff: float = 4, **kw: Any) -> None:
        self.bones = {k: (b[0], b[1], b[2] if len(b) > 2 else None) for k, b in bones.items()}
        seen: set[str] = set()
        for k, (_, _, parent) in self.bones.items():
            if parent is not None and parent not in seen:
                raise ValueError(f"{id!r}: the bone {k!r} hangs from {parent!r}, which has to be written before it")
            seen.add(k)
        for names in (skin or {}).values():
            if missing := set(names) - seen:
                raise ValueError(f"{id!r}: skin names bones that do not exist: {', '.join(sorted(missing))}")
        self.skin, self.stiff = {k: tuple(v) for k, v in (skin or {}).items()}, stiff
        self.angles: dict[str, Any] = {}
        self.goals: list[tuple[str, str, Any, Any, int]] = []
        own = Warp(lambda t, box: lambda x, y: (x, y))
        own.map = lambda t, box, owner: self._skinned(t, owner)                # type: ignore[method-assign]
        super().__init__(id, children, own, *warps, **kw)

    def _known(self, name: str) -> str:
        if name not in self.bones:
            raise ValueError(f"{self.id!r} has no bone {name!r}: it has {', '.join(self.bones)}")
        return name

    def turn(self, name: str, angle: Any) -> Rig:
        self.angles[self._known(name)] = angle
        return self

    def reach(self, pair: tuple[str, str], x: Any, y: Any, bend: int = 1) -> Rig:
        """The end of the second bone of `pair` goes to (x, y), in the coordinates of the drawing; `bend` 1 or -1 chooses the side of the elbow."""
        a, b = self._known(pair[0]), self._known(pair[1])
        if self.bones[b][2] != a:
            raise ValueError(f"{self.id!r}: {b!r} has to hang from {a!r}")
        self.goals.append((a, b, x, y, 1 if bend >= 0 else -1))
        return self

    def pose(self, t: float) -> dict[str, Matrix]:
        """How each bone has moved from its place in the drawing. Useful to hang other things from it: `rig.at("fore", t)`."""
        out: dict[str, Matrix] = {}
        solved: dict[str, float] = {}
        for name, (start, end, parent) in self.bones.items():
            up = out[parent] if parent else ID
            for a, b, gx, gy, side in self.goals:
                if name == a:
                    solved[a], solved[b] = self._solve(up, a, b, (at(gx, t), at(gy, t)), side)
            q = math.radians(solved.get(name, 0.0) + at(self.angles.get(name, 0.0), t))
            c, s = math.cos(q), math.sin(q)
            x, y = start
            out[name] = mul(up, (c, s, -s, c, x - c * x + s * y, y - s * x - c * y))
        return out

    def at(self, name: str, t: float, end: bool = True) -> Point:
        m, p = self.pose(t)[self._known(name)], self.bones[name][1 if end else 0]
        return m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5]

    def _solve(self, up: Matrix, a: str, b: str, goal: Point, side: int) -> tuple[float, float]:
        det = up[0] * up[3] - up[1] * up[2]
        gx, gy = goal[0] - up[4], goal[1] - up[5]
        gx, gy = (up[3] * gx - up[2] * gy) / det, (up[0] * gy - up[1] * gx) / det
        s, e, f = self.bones[a][0], self.bones[a][1], self.bones[b][1]
        one, two = math.dist(s, e), math.dist(self.bones[b][0], f)
        d = max(abs(one - two) + 1e-3, min(one + two - 1e-3, math.hypot(gx - s[0], gy - s[1])))
        inner = math.acos(max(-1.0, min(1.0, (one * one + d * d - two * two) / (2 * one * d))))
        elbow = math.acos(max(-1.0, min(1.0, (one * one + two * two - d * d) / (2 * one * two))))
        first = math.atan2(gy - s[1], gx - s[0]) - side * inner
        second = first + side * (math.pi - elbow)
        rest_a, rest_b = math.atan2(e[1] - s[1], e[0] - s[0]), math.atan2(f[1] - self.bones[b][0][1], f[0] - self.bones[b][0][0])
        wrap = lambda q: (q + math.pi) % math.tau - math.pi
        qa = wrap(first - rest_a)
        return math.degrees(qa), math.degrees(wrap(second - rest_b - qa))

    def _skinned(self, t: float, owner: tuple[str, ...]) -> Map:
        names = next((self.skin[o] for o in reversed(owner) if o in self.skin), tuple(self.bones))
        pose = self.pose(t)
        if len(names) == 1:
            a, b, c, d, e, f = pose[names[0]]
            return lambda x, y: (a * x + c * y + e, b * x + d * y + f)
        ps, qs = [], []
        for k in names:                                                        # each bone holds what is around it by six points
            (a, b, c, d, e, f), (px, py), (qx, qy) = pose[k], *self.bones[k][:2]
            for i in range(6):
                x, y = px + (qx - px) * (i + 0.5) / 6, py + (qy - py) * (i + 0.5) / 6
                ps.append((x, y))
                qs.append((a * x + c * y + e, b * x + d * y + f))
        return _carried(ps, qs, self.stiff)


__all__ = ["Deform", "Puppet", "Rig", "Warp", "ball", "bend", "bulge", "cylinder", "jelly", "lean", "melt", "pull", "shock", "squash", "taper", "tilt", "tremble", "twist", "wave"]
