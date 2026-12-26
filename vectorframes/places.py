"""Lit places: a place described once in metres as flat sheets, one sun, and the moment of the day. In a video it is real 3D (WebGL shaders inside the page);
in previews, boards and SVG files the same description is painted as vector shapes with the same shadows.

    from vectorframes.scenery import scenery                               # ready-made places, each one in five moments
    shop = scenery("console-shop", "night")
    shop.stand(ana, x=-1.75, z=4.95, tall=1.5)                             # she has the right size, the light of the place, her shadow, and what is nearer passes in front
    scene.add(shop.element("shop", s.duration, Camera(x=keys((0, -.5), (4, .7, "smooth")), turn=keys((0, -4), (4, 5, "smooth")))))

    p = Place("dawn", horizon=1165, eye=1.55, turn=-15, lens=1.16)         # a place of your own
    p.box(-1, 0, 6, 2, 1, .6, "#c98a5e")                                   # x to the right, y up, z away from the viewer; the near lower left corner first

The look is fixed in this file and in places_gl.js: change both together, and look at the five moments of every ready place afterwards. Skill: vf-places.
"""

from __future__ import annotations

import base64
import functools
import hashlib
import json
import math
import random
import re
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from pathlib import Path as File
from typing import Any

from vectorframes import place_food as _food  # noqa: F401  (they register their pieces)
from vectorframes import place_nature as _nature  # noqa: F401
from vectorframes import place_play as _play  # noqa: F401
from vectorframes import place_town as _town  # noqa: F401
from vectorframes.animation import Anim
from vectorframes.colour import rgb
from vectorframes.elements import PAGE, Element, Extent, Gradient, Group, Path, Rect, _n
from vectorframes.place_rooms import FURNITURE
from vectorframes.place_shops import cup_mark, flower, star
from vectorframes.place_streets import ring
from vectorframes.place_water import before, surface
from vectorframes.place_work import bar
from vectorframes.shaders import Blend, Effect, Matte, Shader
from vectorframes.space import Space

P3 = tuple[float, float, float]
Face = tuple[list[P3], str]                                                    # a polygon and its colour


class Glow(str):
    """A colour that shines by itself: the light and the shadows of the place do not change it."""

    __slots__ = ()


class Unlit(str):
    """The colour of something with a light inside that is off: painted as any other, and still known to be a lamp, a sign or a screen."""

    __slots__ = ()


# ----------------------------------------------------------------------------- the light of each moment
@dataclass(frozen=True)
class Light:
    """sun: where its rays go (x right, y up, z away). key: multiplies what it touches. A shadow multiplies by `blue`, with a coat of `veil`; `ember` is its thin edge and `peach` the breath outside it.
    air: a coat over everything, for a night. lamps: 0 off, 1 all on. sky: from the top to the horizon. cloud: its lit side and its shaded side. haze: what far things fade into."""

    name: str
    sun: P3
    key: str = "#ffffff"
    blue: str = "#aecaf2"
    ember: str = "#f0946c"
    peach: str = "#ffe3cb"
    veil: str = "#6fa6dc"
    veiled: float = 0.18
    air: str = "#ffffff"
    aired: float = 0.0
    lamps: float = 0.0
    sky: tuple[str, ...] = ("#7fb9d8", "#7fb9d8")
    dabs: tuple[str, ...] = ("#8bc2dc", "#78b2d4", "#93c8dc")
    cloud: tuple[str, str] = ("#fdf6e6", "#c5dbe6")
    haze: str = "#a9cfe0"
    stars: int = 0
    cover: float = 0.0                                                         # how covered the sky is: a room under rain loses the warmth of its shade

    def lit(self, c: str) -> str:
        return c if isinstance(c, Glow) else _over(_times(c, self.key), self.air, self.aired)

    def shaded(self, c: str) -> str:
        return c if isinstance(c, Glow) else _over(_times(c, self.blue), self.veil, self.veiled)

    def but(self, **changes: Any) -> Light:
        return replace(self, **changes)


MOMENTS = {
    "dawn": Light("dawn", (0.80, -0.30, 0.80), key="#ffd9cf", blue="#9fa9e6", ember="#f5877f", peach="#ffd9c9", veil="#8a88d6", veiled=0.22, lamps=0.6,
                  sky=("#8fa9d8", "#f8c6b4"), dabs=("#a9b3dc", "#c8b4d6", "#e9bcc6", "#f9cdb4"), cloud=("#ffe3d0", "#d9a9c0"), haze="#d9bccb"),
    "morning": Light("morning", (0.62, -0.52, 0.80)),                          # the light that the user approved: do not touch it
    "noon": Light("noon", (0.34, -0.80, 0.74), key="#fffdf4", blue="#a5c3ee", ember="#f3a074", peach="#fff0d8", veil="#5f9cdc", veiled=0.17,
                  sky=("#5fb0e0", "#a5d8ea"), dabs=("#6fbae4", "#7cc3e6", "#95d0ea"), cloud=("#ffffff", "#bfdcec"), haze="#b5dbe8"),
    "afternoon": Light("afternoon", (-0.80, -0.38, 0.72), key="#ffd2a2", blue="#a5a8e4", ember="#ee7c58", peach="#ffd3a4", veil="#7d86cf", veiled=0.20,
                       sky=("#74a3dc", "#c2b3d0", "#f4b9a6", "#ffc88c"), dabs=("#93b1dc", "#c9b4cc", "#f3bfa6", "#ffb27c"), cloud=("#ffe9c4", "#ec9a80"), haze="#f0c8a2"),
    "night": Light("night", (0.55, -0.62, 0.72), key="#8e9fd8", blue="#5a66ae", ember="#7f78c8", peach="#9aa6de", veil="#28306c", veiled=0.22, air="#39448a", aired=0.16, lamps=1.0,
                   sky=("#1d2552", "#48579a"), dabs=("#262f63", "#313b74", "#3d4a88"), cloud=("#6673b4", "#414c8c"), haze="#46539a", stars=90),
}
NAMES = {"dawn": "dawn", "sunrise": "dawn", "amanecer": "dawn", "alba": "dawn", "morning": "morning", "mañana": "morning", "manana": "morning", "day": "morning", "dia": "morning", "día": "morning",
         "noon": "noon", "midday": "noon", "mediodia": "noon", "mediodía": "noon", "afternoon": "afternoon", "evening": "afternoon", "sunset": "afternoon", "tarde": "afternoon", "atardecer": "afternoon",
         "night": "night", "noche": "night"}


def moment(name: str | Light) -> Light:
    """The light of a moment, by its name in English or Spanish."""
    if isinstance(name, Light):
        return name
    key = NAMES.get(str(name).strip().lower())
    if key is None:
        raise ValueError(f"no moment {name!r}: use {', '.join(MOMENTS)} (amanecer, mañana, mediodía, tarde, noche)")
    return MOMENTS[key]


FROM_BEHIND = {"dawn": (0.50, -0.34, -0.80), "morning": (0.42, -0.55, -0.72), "noon": (0.20, -0.84, -0.50), "afternoon": (-0.52, -0.40, -0.75), "night": (0.38, -0.62, -0.68)}
INDOORS = {"dawn": (0.86, -0.32, 0.42), "morning": (0.78, -0.55, 0.36), "noon": (0.50, -0.80, 0.30), "afternoon": (0.88, -0.38, 0.24), "night": (0.66, -0.62, 0.40)}


def indoors(li: Light, window: str, sun: P3 | None = None, awake: float = 0.0) -> Light:
    """The light of a room with its windows on one side: the sun always finds them, and what it does not touch is warm, because walls and wood send light back.
    awake: 0 to 1, how much of the day its own light keeps at night, and how pale its shade is by day (a shop, a hospital, a train)."""
    if window not in ("left", "right", "back"):
        raise ValueError(f"window={window!r}: use 'left', 'right' or 'back', the side by which the sun comes in")
    table = FROM_BEHIND if window == "back" else INDOORS
    x, y, z = sun or table.get(li.name, table["morning"])
    warm = {"dawn": "#efc6bd", "morning": "#f3d8be", "noon": "#f6e0c9", "afternoon": "#eab592", "night": "#7f719f"}.get(li.name, "#f3d8be")
    if li.cover:
        warm = _over(warm, "#8088a8" if li.name != "night" else "#5d6390", 0.75 * li.cover)
    if li.name == "night" and awake:
        day = lambda c, to: _over(c, to, awake)
        li, warm = li.but(key=day(li.key, "#f4ecdf"), blue=day(li.blue, "#dcd3cd"), veiled=li.veiled * (1 - awake), aired=li.aired * (1 - awake), ember=day(li.ember, "#c9a59c"), peach=day(li.peach, "#f4e6d6")), day(warm, "#dcd3cd")
    elif awake:
        warm = _over(warm, "#fff8ee", 0.5 * awake)                             # by day its white tubes lift the shade a little
    return li.but(sun=(x, y, -abs(z)) if window == "back" else (abs(x) if window == "left" else -abs(x), y, z), blue=_over(li.blue, warm, 0.76), veiled=li.veiled * 0.3)


@dataclass
class Camera:
    """How the camera moves from where the place was drawn: metres to the right, up and forward, degrees that it turns, and zoom. Any of them can be an `Anim`."""

    x: Any = 0.0
    y: Any = 0.0
    z: Any = 0.0
    turn: Any = 0.0
    zoom: Any = 1.0

    def at(self, t: float) -> tuple[float, float, float, float, float]:
        return tuple(round(_at(v, t), 4) for v in (self.x, self.y, self.z, self.turn, self.zoom))  # type: ignore[return-value]


@dataclass
class Sheet:
    """body: polygons of one plane with their colour, the outline of all together. marks: paint on it, cut by the outline.
    casts, takes: whether it throws shadow, and whether light and shadow fall on it. far: 0 to 1, how much it fades into the distance."""

    body: list[Face]
    marks: list[Face] = field(default_factory=list)
    casts: bool = True
    takes: bool = True
    far: float = 0.0
    seen: bool = True                                                          # False: nobody sees it, only its shadow (a branch or a wall that is "out of the picture")
    move: tuple[float, float, float, float] | None = None                      # it slides for ever: metres per second in x, y, z, and the metres after which it begins again. It throws no shadow
    out: P3 | None = None                                                      # the side of a solid that is outside: from the other one it is not seen
    of: str = ""                                                               # what it is made of, for a season that repaints it: "crown", "leaf", "pine"
    born: float | None = None                                                  # the second at which it appears: a crack, a scorch. It throws no shadow
    piece: int | None = None                                                   # which thing of the place it belongs to: see `Place.pieces` and `Place.loose`


@dataclass
class Lamp:
    at: P3
    color: str = "#ffd08a"
    reach: float = 4.0
    power: float = 1.0
    aim: P3 = (0.0, -1.0, 0.0)
    halo: float = 0.0
    shadows: bool = True
    level: Any = None                                                          # an `Anim` from 0 to 1 that multiplies its power: an explosion, a fire that flickers, a lamp that fails
    dyes: float = 1.0                                                          # how much it colours the characters: a strong blue makes a skin green


@dataclass
class Loose:
    """A thing of the place that moves as one solid: at(t) gives how far it is from its place (metres in x, y, z) and how it is turned around its middle (degrees around x, y, z)."""

    pivot: P3
    at: Callable[[float], Sequence[float]]
    reach: float = 3.0                                                         # metres that it goes away, at most

    def now(self, t: float) -> tuple[float, ...]:
        return tuple(round(v, 4) for v in self.at(t))


@dataclass
class Figure:
    who: Any
    x: Any
    z: Any
    tall: float
    height: float
    casts: bool
    y: Any = 0.0
    tint: bool = True
    el: Any = None
    px: float = 0.0                                                            # height of `el` in its own units
    when: float = 0.0                                                          # the second at which its distance and its light are taken, if it walks: the one at which it is where it matters
    roll: Any = 0.0                                                            # degrees that it is turned around its middle, with its shadow


# ----------------------------------------------------------------------------- small geometry
def _at(v: Any, t: float) -> float:
    return v.value(t) if isinstance(v, Anim) else float(v)


def _hex(c: Sequence[float]) -> str:
    return "#" + "".join(f"{max(0, min(255, round(v * 255))):02x}" for v in c)


def _times(c: str, k: str) -> str:
    return _hex([a * b for a, b in zip(rgb(c), rgb(k), strict=True)])


def _over(c: str, coat: str, k: float) -> str:
    return _hex([a + (b - a) * k for a, b in zip(rgb(c), rgb(coat), strict=True)]) if k else c


def moved(move: tuple[float, float, float, float], t: float) -> P3:
    """How far something that slides for ever is from where it was drawn, at t seconds."""
    x, y, z, loop = move
    v = math.sqrt(x * x + y * y + z * z)
    k = (v * t) % loop / v if v else 0.0
    return x * k, y * k, z * k


def spun(rx: float, ry: float, rz: float) -> tuple[P3, P3, P3]:
    """The rows of a turn around x, then y, then z, in degrees. The same as in places_gl.js."""
    (a, b), (c, d), (e, f) = ((math.cos(math.radians(v)), math.sin(math.radians(v))) for v in (rx, ry, rz))
    return (e * c, e * d * b - f * a, e * d * a + f * b), (f * c, f * d * b + e * a, f * d * a - e * b), (-d, c * b, c * a)


def dot(a: Sequence[float], b: Sequence[float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def minus(a: Sequence[float], b: Sequence[float]) -> P3:
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def cross(a: P3, b: P3) -> P3:
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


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


def _basis(n: P3) -> tuple[P3, P3]:
    u = unit(cross((0, 1, 0) if abs(n[1]) < 0.9 else (1, 0, 0), n))
    return u, cross(n, u)


def _cut(p: Sequence[P3], n: P3, off: float) -> list[P3]:
    """The part of a polygon where n.p >= off."""
    d, out = [dot(n, q) - off for q in p], []
    for i, a in enumerate(p):
        j = (i + 1) % len(p)
        if d[i] >= 0:
            out.append(a)
        if (d[i] >= 0) != (d[j] >= 0):
            u = d[i] / (d[i] - d[j])
            out.append(tuple(a[c] + (p[j][c] - a[c]) * u for c in range(3)))
    return out if len(out) > 2 else []


class _Eye(Space):
    """The space of the place seen by a camera that has moved."""

    def __init__(self, sp: Space, cam: Sequence[float]) -> None:
        self.__dict__.update(sp.__dict__)
        self.px, self.eye, self.pz, a, self.f = cam[0], sp.eye + cam[1], cam[2], math.atan2(sp.s, sp.c) + math.radians(cam[3]), sp.f * cam[4]
        self.c, self.s = math.cos(a), math.sin(a)

    def _view(self, p: P3) -> P3:
        return super()._view((p[0] - self.px, p[1], p[2] - self.pz))

    @property
    def here(self) -> P3:
        return self.px, self.eye, self.pz


STILL = (0.0, 0.0, 0.0, 0.0, 1.0)


def _edge(width: float, light: Light) -> Effect:
    """The colours of a shadow by the distance to its edge: peach fading outside, ember at the edge, blue from `width` px inwards."""
    def make(b, src: str, t: float) -> str:
        soft = b.blur(src, width / 2)
        far = b.matrix(soft, (0, 0, 0, 1, 0), (0, 0, 0, 1, 0), (0, 0, 0, 1, 0), (0, 0, 0, 0, 1))       # its alpha, read as a colour
        steps = [rgb(c) for c in (light.peach, light.peach, _over(light.peach, light.ember, 0.4), light.ember, _over(light.ember, light.blue, 0.62), light.blue, light.blue)]
        curve = "".join(f'<feFunc{c} type="table" tableValues="{" ".join(f"{s[i]:.3f}" for s in steps)}"/>' for i, c in enumerate("RGB"))
        inside = b.both(b.add("feComponentTransfer", curve, in_=far), src, "in")
        halo = b.both(b.flood(light.peach, 1.0), b.matrix(soft, (1, 0, 0, 0, 0), (0, 1, 0, 0, 0), (0, 0, 1, 0, 0), (0, 0, 0, 1.3, 0)), "in")
        return b.merge(halo, inside)

    return Effect(make, reach=width * 2)


def _affine(mul: Sequence[float], add: Sequence[float]) -> Effect:
    rows = [tuple(mul[i] if j == i else add[i] if j == 4 else 0 for j in range(5)) for i in range(3)]
    return Effect(lambda b, src, t: b.both(b.matrix(src, *rows, (0, 0, 0, 1, 0)), src, "in"))


def _affine_now(at: Callable[[float], tuple[Sequence[float], Sequence[float]]]) -> Effect:
    def make(b, src: str, t: float) -> str:
        mul, add = at(t)
        return b.both(b.matrix(src, *(tuple(mul[i] if j == i else add[i] if j == 4 else 0 for j in range(5)) for i in range(3)), (0, 0, 0, 1, 0), live=True), src, "in")

    return Effect(make)


def _ground(s: Sheet) -> bool:
    """Whether a sheet is floor: flat, and no higher than a step."""
    return all(q[1] < 0.2 for p, _ in s.body for q in p) and abs(normal(s.body[0][0])[1]) > 0.9


# ----------------------------------------------------------------------------- the place
class Place:
    def __init__(self, light: str | Light = "morning", *, width: int = 1080, height: int = 1920, horizon: float | None = None, eye: float = 1.55, turn: float = 0.0, lens: float = 1.16,
                 sun: P3 | None = None, rim: float = 16, seed: int = 7, focus: P3 | None = None, window: str | None = None, awake: float = 0.0) -> None:
        """horizon, eye, turn, lens: as in `space.Space`. sun: another direction for this place only. focus: the point of the place that the eye follows; the crayon stays stuck to it when the camera moves.
        window: "left", "right" or "back" for a room: the sun of every moment enters by the windows of that side, and the shade is the warm one of a house. See `room`.
        awake: with a window, how much of the day its own light keeps at night: 0 a home, 0.8 a shop or a hospital."""
        self.light = moment(light) if sun is None else moment(light).but(sun=sun)
        if window is not None:
            self.light = indoors(self.light, window, sun, awake)
        self._frame: tuple[float, float, float, float, float] | None = None         # where `at` puts what is being built
        self.w, self.h, self.space, self.sun, self.rim = width, height, Space(width, height, horizon=horizon, eye=eye, turn=turn, lens=lens), unit(self.light.sun), rim
        self._awake = 0.0                                                          # inside `awake`
        self.inside = window is not None                                           # a room: weather stays behind its windows
        self._move: tuple[float, float, float, float] | None = None
        self.sheets: list[Sheet] = []
        self.lamps: list[Lamp] = []
        self.figures: list[Figure] = []
        self.r = random.Random(seed)
        self.spots: dict[str, tuple[float, ...]] = {}                              # where somebody can stand: name -> x, z and, if there is a step, its height
        self.focus = focus or (7 * self.space.s, eye + 1, 7 * self.space.c)
        self.clouds: list[tuple[list[tuple[float, float, float]], float]] = CLOUDS
        self.sway: Any = 0.0                                                       # metres that everything leans to the right for each metre of height; an `Anim` in an earthquake
        self.things: list[tuple[Any, ...]] = []                                    # see `amid`
        self.pieces: list[tuple[str, tuple[int, int]]] = []                        # everything that was built with one call (a chair, a box): its name, and its first sheet and the one after the last
        self.loose: dict[int, Loose] = {}                                          # those that move: number of the piece -> how
        self._piece: int | None = None
        self.again: tuple[Any, ...] | None = None                                  # how `scenery` built it
        self.water: Any = None                                                     # see `flood`

    # ------------------------------------------------------------------ building
    def add(self, *body: Face, marks: Sequence[Face] = (), **kw: Any) -> Sheet:
        """One flat sheet: polygons `([(x, y, z), ...], "#colour")` of the same plane. casts=, takes=, far= as in `Sheet`."""
        if self._frame is not None:
            go = self.placed
            body, marks = [([go(q) for q in f], c) for f, c in body], [([go(q) for q in f], c) for f, c in marks]
            if kw.get("out"):
                kw["out"] = self.placed(kw["out"], direction=True)
        if self._awake:
            warm = lambda c: c if isinstance(c, Glow) else self.glow(c, _over(c, "#ffd99a", 0.2), self._awake)
            body, marks = [(q, warm(c)) for q, c in body], [(q, warm(c)) for q, c in marks]
        if kw.get("born") is not None:
            kw["casts"] = False
        if self._move is not None:
            kw = {**kw, "move": self._move, "casts": False}
        kw.setdefault("piece", self._piece)
        self.sheets.append(Sheet(list(body), list(marks), **kw))
        return self.sheets[-1]

    @contextmanager
    def moving(self, speed: float, loop: float, along: P3 = (1.0, 0.0, 0.0)) -> Iterator[Place]:
        """What is built inside slides for ever, `speed` metres per second: what is seen from a train, a belt, clouds. It begins again after `loop` metres, so repeat what you draw every `loop` metres
        (`for k in range(-2, 3): p.box(x + k * loop, ...)`) and nobody will see the seam."""
        a = unit(self.placed(along, direction=True))
        before, self._move = self._move, (a[0] * speed, a[1] * speed, a[2] * speed, float(loop))
        try:
            yield self
        finally:
            self._move = before

    @contextmanager
    def thing(self, name: str = "thing") -> Iterator[int]:
        """What is built inside is one thing, that can come off its place as a whole: `with p.thing("sign") as sign: p.box(...); p.drum(...)`, and then `p.let(sign, at)`.
        Every piece of furniture and every box is already one by itself; inside another one it is part of it."""
        if self._piece is not None:
            yield self._piece
            return
        self._piece, first = len(self.pieces), len(self.sheets)
        self.pieces.append((name, (first, first)))
        try:
            yield self._piece
        finally:
            self.pieces[self._piece] = (name, (first, len(self.sheets)))
            self._piece = None

    def let(self, piece: int, at: Callable[[float], Sequence[float]], *, pivot: P3 | None = None, reach: float = 3.0) -> Place:
        """A thing of the place moves as one solid, with its shadow: at(t) -> (metres in x, y, z from where it was, degrees around x, y, z). It turns around its middle, or around `pivot`."""
        a, b = self.pieces[piece][1]
        q = [v for s in self.sheets[a:b] for f, _ in s.body for v in f]
        if not q:
            raise ValueError(f"the thing {piece} has nothing to move")
        self.loose[piece] = Loose(pivot or tuple((min(v[c] for v in q) + max(v[c] for v in q)) / 2 for c in range(3)), at, reach)
        return self

    @contextmanager
    def awake(self, on: float = 1.0) -> Iterator[Place]:
        """What is built inside is a room with its lights on, seen from the street: by day it is like the rest, at night all of it shines, warm. It needs no lamp."""
        before, self._awake = self._awake, on
        try:
            yield self
        finally:
            self._awake = before

    @contextmanager
    def at(self, x: float, z: float, turn: float = 0.0, y: float = 0.0) -> Iterator[Place]:
        """What is built inside has its own metres, from (x, y, z): `with p.at(-2, 6, turn=-90): p.box(0, 0, 0, 1, 1, .4, "#...")`.
        turn: degrees; at 0 its front looks at the viewer, at 90 to the left, at -90 to the right (a piece of furniture on the wall of the left), at 180 away. It can be nested."""
        before = self._frame
        ox, oy, oz = self.placed((x, y, z))
        a = math.radians(turn) + (math.atan2(before[4], before[3]) if before else 0.0)
        self._frame = (ox, oy, oz, math.cos(a), math.sin(a))
        try:
            yield self
        finally:
            self._frame = before

    def placed(self, q: P3, direction: bool = False) -> P3:
        """A point, or a direction, of what is being built, in the metres of the place."""
        if self._frame is None:
            return q
        ox, oy, oz, c, s = self._frame
        x, z = q[0] * c + q[2] * s, q[2] * c - q[0] * s
        return (round(x, 6), q[1], round(z, 6)) if direction else (ox + x, oy + q[1], oz + z)

    def box(self, x: float, y: float, z: float, w: float, h: float, d: float, color: str, side: str | None = None, top: str | None = None, marks: Sequence[Face] = (), **kw: Any) -> None:
        """x, y, z: the near lower left corner. `marks` go on the front."""
        a, b, e, f, g, i = x, x + w, y, y + h, z, z + d
        faces = [([(a, e, i), (b, e, i), (b, f, i), (a, f, i)], (0, 0, 1), color), ([(a, e, g), (b, e, g), (b, e, i), (a, e, i)], (0, -1, 0), side or color), ([(a, f, g), (b, f, g), (b, f, i), (a, f, i)], (0, 1, 0), top or color),
                 ([(a, e, g), (a, e, i), (a, f, i), (a, f, g)], (-1, 0, 0), side or color), ([(b, e, g), (b, e, i), (b, f, i), (b, f, g)], (1, 0, 0), side or color), ([(a, e, g), (b, e, g), (b, f, g), (a, f, g)], (0, 0, -1), color)]
        with self.thing("box"):
            for p, n, c in faces:
                self.add((p, c), marks=marks if n == (0, 0, -1) else (), out=n, **kw)

    def lamp(self, x: float, y: float, z: float, color: str = "#ffd08a", *, reach: float = 4.0, power: float = 1.0, aim: P3 = (0, -1, 0), halo: float = 0.0, shadows: bool = True, always: bool = False, level: Any = None) -> None:
        """A light with a colour, that is on as much as the moment says (`always`: also by day). It gives back the colours of the day around it, up to `reach` metres, inside a wide cone towards `aim`.
        Put it just outside the thing that shines, which is painted with `Glow`. halo: metres of the light seen in the air. level: an `Anim` from 0 to 1, for a light that is born, flickers or dies; it lights the
        characters too, and goes before the other lamps, because a place paints six."""
        k = power * (1.0 if always else self.light.lamps)
        if k > 0:
            self.lamps.insert(len(self.lamps) if level is None else 0, Lamp(self.placed((x, y, z)), color, reach, k, unit(self.placed(aim, direction=True)), halo, shadows, level))

    def amid(self, far: float, things: Sequence[Element]) -> Place:
        """Elements in px that stand on the floor of the place, `far` metres from the camera: an explosion, a fire, a cloud of smoke. What is nearer, characters too, passes in front of them; the floor never does.
        `element` puts them there, and so does everything that calls it, as a weather."""
        self.things.append((far, list(things), True))
        return self

    def glow(self, day: str, night: str, k: float = 1.0) -> str:
        """The colour of something with a light inside: `day` when it is off, `night`, shining, when it is on."""
        on = self.light.lamps * k
        return Glow(_over(self.light.lit(day), night, min(1.0, 0.8 + 0.2 * on))) if on > 0.3 else day if isinstance(day, Glow) else Unlit(day)              # half on does not exist: it would be a grey window

    def stand(self, who: Any, x: Any, z: Any = None, tall: float | None = None, *, y: Any = 0.0, height: float | None = None, casts: bool = True, tint: bool = True) -> Place:
        """A character on its feet at (x, z), `tall` metres high: `Irasuto`, `Character`, or any element whose origin is between its feet and that is `height` px high (660).
        Without `tall`, 1.6; a person of `Irasuto` with another body or age is measured, and a child or a baby is as small as it is.
        `x` can be the name of a spot of the place instead ("guest"). x and z can be an `Anim`: it walks, and its shadow with it. It gets the light of the place as a whole, never a shadow inside."""
        if isinstance(x, str):                                                     # one of the spots that the place offers: stand(ana, "guest", tall=1.5)
            if x not in self.spots:
                raise ValueError(f"no spot {x!r} here; there are: {', '.join(self.spots) or 'none'}")
            x, z, *step = self.spots[x]
            y = step[0] if step and not y else y
        elif z is None:
            raise ValueError("say where: stand(who, x, z), or the name of a spot of the place")
        if height is None:
            height = who.height if getattr(who, "fig", None) else 660
        tall = tall or 1.6 * height / 660 / (who.size / who.whole if getattr(who, "fig", None) else 1)
        if hasattr(who, "shadow") and not isinstance(who, Element):
            who.shadow = False                                                 # the patch under the feet: the place throws the real one
        self.figures.append(Figure(who, x, z, tall, height, casts, y, tint))
        return self

    # ------------------------------------------------------------------ pieces: see place_pieces.py
    from vectorframes.place_pieces import bough, crown, dabs, drum, front, lantern, lay, leaves, pot, tiles, window, wire, wobble
    from vectorframes.place_signs import on_side, write
    from vectorframes.place_water import afloat, flood

    # ------------------------------------------------------------------ light
    @property
    def eye(self) -> P3:
        return 0.0, self.space.eye, 0.0

    def facing(self, s: Sheet, eye: P3 | None = None) -> P3:
        if s.out:
            return s.out
        p = s.body[0][0]
        n = normal(p)
        return n if dot(n, minus(eye or self.eye, p[0])) > 0 else (-n[0], -n[1], -n[2])

    def lit(self, s: Sheet) -> bool:
        return dot(self.facing(s), self.sun) < -0.02

    def thrown(self, p: Sequence[P3], n: P3, o: P3, lamp: P3 | None = None) -> list[P3]:
        """The shadow of a polygon on the plane through `o`, from the sun or from a lamp: only the part of it that is on the bright side."""
        off = dot(n, o)
        q = _cut(p, n, off + 0.02)
        if lamp is None:
            k = dot(n, self.sun)
            return [tuple(a[c] - self.sun[c] * (dot(n, a) - off) / k for c in range(3)) for a in q]
        top = dot(n, lamp) - off
        q = _cut(q, (-n[0], -n[1], -n[2]), -(off + top * 0.97)) if q else []
        return [tuple(lamp[c] + (a[c] - lamp[c]) * top / (top - dot(n, a) + off) for c in range(3)) for a in q]

    def _shade(self, s: Sheet, eye: _Eye, figures: Sequence[tuple[Figure, P3]], tag: str, lamp: P3 | None = None) -> tuple[list[list], list[Element]]:
        """Outlines of everything thrown on this sheet, and the figures that throw on it, already in their place."""
        n, o = self.facing(s, eye.here), s.body[0][0][0]
        box = _box("".join(eye.outline(p) for p, _ in s.body))
        near = (max(box[0], 0) - 70, max(box[1], 0) - 70, min(box[2], self.w) + 70, min(box[3], self.h) + 70)
        near = [(near[0], near[1]), (near[2], near[1]), (near[2], near[3]), (near[0], near[3])]      # a shadow can be a kilometre long: what is far from the sheet is not kept
        d, out = [], []
        for c in self.sheets:
            if c is s or not c.casts or (c.out and dot(c.out, self.sun if lamp is None else minus(c.body[0][0][0], lamp)) >= 0):       # of a solid, the faces towards the light throw it all, also those that nobody sees
                continue
            for p, _ in c.body:
                q = self.thrown(p, n, o, lamp)
                line = eye.outline(q) if q else ""
                if line and _meet(_box(line), box) and (z := _trim(_points(line), near)):
                    d.append(z)
        for i, (f, foot) in enumerate(figures if lamp is None else ()):
            half = f.tall / 2
            quad = [(foot[0] - half, foot[1], foot[2]), (foot[0] + half, foot[1], foot[2]), (foot[0] + half, foot[1] + f.tall, foot[2]), (foot[0] - half, foot[1] + f.tall, foot[2])]
            q = self.thrown(quad, n, o) if f.casts else []
            if q and (line := eye.outline(q)) and _meet(_box(line), box):
                # a figure is flat: its shadow is itself, sheared by the matrix that the sun gives
                go = lambda a: eye.point(*tuple(a[k] - self.sun[k] * dot(n, minus(a, o)) / dot(n, self.sun) for k in range(3)))
                A, B, E = go(quad[0]), go(quad[1]), go(quad[3])
                h = f.px
                out.append(_Sheared(f"{tag}_f{i}", f.el, ((B[0] - A[0]) / h, (B[1] - A[1]) / h, (A[0] - E[0]) / h, (A[1] - E[1]) / h, A[0], A[1]), h / 2, h))
        return d, out

    def lamp_at(self, lamp: Lamp, p: P3, n: P3 | None = None) -> float:
        """How much a lamp gives at a point, from 0 to 1. The same formula as the shader."""
        v = minus(p, lamp.at)
        d = math.sqrt(dot(v, v)) or 1e-6
        if d >= lamp.reach:
            return 0.0
        side = 1.0 if n is None else max(0.0, -dot(v, n) / d)
        if side <= 0:
            return 0.0
        cone = _smooth(0.10, 0.45, dot(v, lamp.aim) / d)
        return min(1.0, lamp.power * (1 - (d / lamp.reach) ** 2) ** 1.6 * (0.3 + 0.7 * side) * cone * 1.15)

    def hidden(self, p: P3) -> bool:
        """Whether something stands between a point and the sun."""
        for s in self.sheets:
            if not s.casts:
                continue
            for q, _ in s.body:
                n = normal(q)
                k = dot(n, self.sun)
                if abs(k) < 1e-6:
                    continue
                u = dot(n, minus(p, q[0])) / k                                  # going back along the ray
                if u > 0.05 and _inside(tuple(p[c] - self.sun[c] * u for c in range(3)), q, n):
                    return True
        return False

    def tint(self, x: float, z: float, tall: float, y: float = 0.0) -> tuple[list[float], list[float]]:
        """What the light does to a figure as a whole, colour x multiplier + addition: the key of the moment, some of the shadow it stands in, and the lamps near it."""
        li = self.light
        spots = [(x + dx * tall, y + dy * tall, z) for dx, dy in ((0, 0.9), (-0.12, 0.6), (0.12, 0.6), (0, 0.35))]
        dark = 0.6 * sum(map(self.hidden, spots)) / len(spots)
        key, blue, air, veil = rgb(li.key), rgb(_over(li.blue, li.peach, 0.7)), rgb(li.air), rgb(li.veil)      # the full blue on a skin is the face of somebody ill
        mul = [k * (1 - li.aired) * (1 - dark) + b * (1 - li.veiled / 3) * dark for k, b in zip(key, blue, strict=True)]
        plus = [a * li.aired * (1 - dark) + v * li.veiled / 3 * dark for a, v in zip(air, veil, strict=True)]
        for lamp in self.lamps:
            if lamp.level is not None:                                         # see `_tint_now`
                continue
            k = 0.7 * max(self.lamp_at(lamp, p) for p in spots)
            mul, plus = [m * (1 - k) + c * k for m, c in zip(mul, rgb(_over(lamp.color, "#ffffff", 0.4)), strict=True)], [a * (1 - k) for a in plus]
        return mul, plus

    def _tint_now(self, x: float, z: float, tall: float, y: float) -> Callable[[float], tuple[list[float], list[float]]] | None:
        """The same at each moment, when a lamp whose level changes reaches the figure; None if there is not one."""
        spots = [(x + dx * tall, y + dy * tall, z) for dx, dy in ((0, 0.9), (-0.12, 0.6), (0.12, 0.6), (0, 0.35))]
        live = [(lamp.level, rgb(_over(lamp.color, "#ffffff", 0.4)), k) for lamp in self.lamps if lamp.level is not None and (k := 0.7 * lamp.dyes * max(self.lamp_at(lamp, p) for p in spots)) > 0.01]
        if not live:
            return None
        mul, plus = self.tint(x, z, tall, y)

        def now(t: float) -> tuple[list[float], list[float]]:
            m, a = mul, plus
            for level, tone, top in live:
                k = top * max(0.0, min(1.0, _at(level, t)))
                m, a = [v * (1 - k) + c * k for v, c in zip(m, tone, strict=True)], [v * (1 - k) for v in a]
            return m, a

        return now

    # ------------------------------------------------------------------ vector painter
    def _colour(self, s: Sheet, c: str, lit: bool, lamps: Sequence[tuple[Lamp, float]] = ()) -> str:
        if isinstance(c, Glow):
            return c
        out = self.light.lit(c) if lit else self.light.shaded(c)
        for lamp, k in lamps:
            out = _over(out, _times(c, lamp.color), k)
        return _over(out, self.light.haze, s.far) if s.far else out

    def _sheet(self, i: int, s: Sheet, eye: _Eye, figures: Sequence[tuple[Figure, P3]], name: str) -> list[Element]:
        """A sheet with the light on it. Polygons are cut here, not with clips: each clip is a pass of the renderer over the whole picture."""
        body = [_grow(_points(eye.outline(p))) for p, _ in s.body]                # half a pixel more: neighbours overlap and no seam of what is behind shows
        shape = "".join(map(_line, body))
        if not shape or not _meet(_box(shape), (0, 0, self.w, self.h)):
            return []
        x0, y0, x1, y1 = _box(shape)
        cutter = body[0] if len(body) == 1 and _convex(body[0]) else None
        cut = lambda q: _trim(q, cutter) if cutter else q
        paint = [*((q, c) for q, (_, c) in zip(body, s.body, strict=True)), *((cut(_points(eye.outline(p))), c) for p, c in s.marks)]
        clip = lambda tag, needed=True: Path(f"{name}{tag}_c", d=shape) if needed and cutter is None else None

        def group(tag: str, colour: Callable[[str], str | None], inside: Sequence[list] | None = None) -> Group:
            """The paint of the sheet with other colours; `inside`: only within these polygons."""
            kids = []
            for k, (q, c) in enumerate(paint):
                if not q or not (f := colour(c)):
                    continue
                d = _line(q) if inside is None else "".join(_same_way(_line(z)) for w in inside if (z := _trim(w, q) if _convex(q) else _trim(q, w) if _convex(w) else []))
                if d:
                    kids.append(Path(f"{name}{tag}_{k}", d=d, fill=f))
            return Group(f"{name}{tag}", children=kids, clip=clip(tag, bool(s.marks)))

        if not s.takes:
            return [group("", lambda c: self._colour(s, c, True))]
        n = self.facing(s, eye.here)
        lit = dot(n, self.sun) < -0.02
        big = min(x1 - x0, y1 - y0) > 70
        middle = tuple(sum(q[c] for q in s.body[0][0]) / len(s.body[0][0]) for c in range(3))
        near = [(lamp, self.lamp_at(lamp, middle, n)) for lamp in self.lamps] if not big else []
        near = [(lamp, k) for lamp, k in near if k > 0.01]
        out: list[Element] = [group("", lambda c: self._colour(s, c, lit, near))]
        covered = False
        if lit:
            thrown, shades = self._shade(s, eye, figures, name)
            thrown = [z for q in thrown if (z := cut(q))] if cutter and not shades and min(x1 - x0, y1 - y0) < self.rim * 2.4 else thrown
            d = "".join(_same_way(_line(q)) for q in thrown)
            if d and not shades and min(x1 - x0, y1 - y0) < self.rim * 2.4:       # on a thin bar there is no room for an edge
                out.append(group("_n", lambda c: None if isinstance(c, Glow) else self._colour(s, c, False, near), thrown))
            elif d or shades:
                covered = True
                if self.light.key != "#ffffff" or self.light.aired:             # a shadow has none of the colour of the sun: the plain colours come back under it
                    plain = lambda tag, q=None: group(tag, lambda c: None if isinstance(c, Glow) else _over(c, self.light.haze, s.far), q)
                    if d:
                        out.append(plain("_n", thrown))
                    out += [Matte(f"{name}_w{e.id}", [plain(f"_n{k}")], matte=_Sheared(f"{name}_n{e.id}", e.child, e.m, e.shift, e.up)) for k, e in enumerate(shades)]
                rim = self.rim * (0.3 if shades else 0.55 if abs(n[1]) > 0.7 else 1)      # the floor is seen almost edge on: so is the edge of its shadows
                m = rim * 3
                area = (max(-m, x0 - m), max(-m, y0 - m), min(self.w + m, x1 + m) - max(-m, x0 - m), min(self.h + m, y1 + m) - max(-m, y0 - m))
                stuff = [*([Path(f"{name}_sh", d=d, fill="#000")] if d else []), *shades]
                veil = [Path(f"{name}_vs", d=v, fill=self.light.veil, opacity=self.light.veiled)] if d and (v := "".join(_same_way(_line(z)) for q in thrown if (z := cut(q)))) else []
                if shades:
                    veil.append(Shader(f"{name}_vf", [_Sheared(f"{name}_v{e.id}", e.child, e.m, e.shift, e.up) for e in shades], Effect(lambda b, src, t: b.both(b.flood(self.light.veil, 1.0), src, "in")), area=area, opacity=self.light.veiled))
                out += [Blend(f"{name}_shade", [Shader(f"{name}_edge", stuff, _edge(rim, self.light), area=area)], "multiply", clip=Path(f"{name}_sc", d=shape)), Group(f"{name}_veil", children=veil, clip=clip("_v", True) if not shades else Path(f"{name}_vc", d=shape))]
        for k, lamp in enumerate(self.lamps if big else ()):
            if pool := self._pool(lamp, n, s.body[0][0][0], eye, _box(shape), f"{name}_l{k}"):
                covered = True
                warm = group(f"_l{k}", lambda c, lamp=lamp: None if isinstance(c, Glow) else _over(_times(c, lamp.color), self.light.haze, s.far))
                d = "".join(_same_way(_line(q)) for q in self._shade(s, eye, (), name, lamp.at)[0]) if lamp.shadows else ""
                holes = [Path(f"{name}_l{k}d", d=d, fill="#000")] if d else []       # in a mask, black over the light: both in one pass
                out.append(Group(f"{name}_l{k}m", children=[warm], mask=_Light(f"{name}_l{k}q", children=pool, dark=holes)))
        if covered and any(isinstance(c, Glow) for _, c in paint):
            out.append(group("_g", lambda c: c if isinstance(c, Glow) else None))
        return out

    def _pool(self, lamp: Lamp, n: P3, o: P3, eye: _Eye, box: Extent, tag: str) -> list[Element]:
        """Rings of light on a plane around the foot of a lamp, each one a little brighter."""
        h = dot(n, minus(lamp.at, o))
        if not 0 < h < lamp.reach:
            return []
        foot = tuple(lamp.at[c] - n[c] * h for c in range(3))
        u, v = _basis(n)
        out, before, wide = [], 0.0, math.sqrt(lamp.reach ** 2 - h * h)
        for k in range(12):
            r = wide * (1 - (k + 0.5) / 12)
            now = self.lamp_at(replace(lamp, aim=(-n[0], -n[1], -n[2])) if dot(lamp.aim, n) < -0.3 else lamp, tuple(foot[c] + u[c] * r for c in range(3)), n)
            line = eye.outline([tuple(foot[c] + (u[c] * math.cos(a) + v[c] * math.sin(a)) * r for c in range(3)) for a in (math.tau * j / 40 for j in range(40))])
            if now > before and line and _meet(_box(line), box):
                out.append(Path(f"{tag}{k}", d=line, fill="#fff", opacity=round((now - before) / (1 - before + 1e-9), 4)))
            before = max(before, now)
        return out

    def painted(self, t: float = 0.0, camera: Camera | None = None, prefix: str = "p", *, nearer: float | None = None, bare: bool = False, floor: bool = True) -> Group:
        """Everything as vector shapes under one crayon. nearer: only what is closer to the camera than so many metres, to be put over a figure; floor=False: without the ground. bare: without its sky."""
        if any(k.level is not None for k in self.lamps):                       # the lamps as they are at t
            kept, self.lamps = self.lamps, [k if k.level is None else replace(k, power=k.power * max(0.0, min(1.0, _at(k.level, t))), level=None) for k in self.lamps]
            try:
                self.lamps = [k for k in self.lamps if k.power > 0.01]
                return self.painted(t, camera, prefix, nearer=nearer, bare=bare, floor=floor)
            finally:
                self.lamps = kept
        if self.loose:                                                         # what is loose, where it is at t: its shadows come from there
            kept = self.sheets, self.loose
            self.sheets, self.loose = [self._let(s, t) for s in self.sheets], {}
            try:
                return self.painted(t, camera, prefix, nearer=nearer, bare=bare, floor=floor)
            finally:
                self.sheets, self.loose = kept
        from vectorframes.finish import Finish

        cam = (camera or Camera()).at(t)
        eye = _Eye(self.space, cam)
        figures = [(f, (_at(f.x, t), _at(f.y, t), _at(f.z, t))) for f in self.figures]
        sheets = surface(self, eye, self.now(t), t) if self.water else self.now(t)
        shown = [s for s in sheets if s.seen and (not s.out or dot(s.out, minus(eye.here, s.body[0][0][0])) > 1e-6)]
        out: list[Element] = []
        if nearer is None:
            turned = math.tan(math.radians(cam[3])) * self.space.f
            out += [] if bare else [Group(f"{prefix}_sky", x=-turned, children=self.sky(prefix))]
        else:
            shown = [s for s in shown if max(eye._view(q)[2] for p, _ in s.body for q in p) < nearer and (floor or not _ground(s))]
        for i, s in enumerate(_far_first(shown, eye)):
            out += self._sheet(i, s, eye, figures, f"{prefix}{i}")
        if self.water and nearer is not None:
            out += before(self, eye, t, nearer, prefix)
        for k, lamp in enumerate(self.lamps if nearer is None else ()):
            if lamp.halo and eye._view(lamp.at)[2] > 0.2:
                x, y = eye.point(*lamp.at)
                r = lamp.halo * eye.f / eye._view(lamp.at)[2]
                out.append(Blend(f"{prefix}h{k}", [Rect(f"{prefix}h{k}r", x=x, y=y, w=2 * r, h=2 * r, r=r, fill=Gradient(tuple((u / 5, lamp.color, 0.55 * lamp.power * (1 - u / 5) ** 2) for u in range(6)), radial=True))], "screen"))
        return Group(f"{prefix}_place", children=out, finish=Finish("crayon"))

    def _let(self, s: Sheet, t: float) -> Sheet:
        """A sheet where the thing that it belongs to is at t."""
        if (k := self.loose.get(s.piece) if s.piece is not None else None) is None:
            return s
        x, y, z, *turn = k.now(t)
        m, o = spun(*turn), k.pivot
        go = lambda q: (dot(m[0], v := minus(q, o)) + o[0] + x, dot(m[1], v) + o[1] + y, dot(m[2], v) + o[2] + z)
        faces = lambda f: [([go(q) for q in p], c) for p, c in f]
        return replace(s, body=faces(s.body), marks=faces(s.marks), out=(dot(m[0], s.out), dot(m[1], s.out), dot(m[2], s.out)) if s.out else None)

    def now(self, t: float) -> list[Sheet]:
        """The sheets as they are at t seconds: those that slide, in their place; those that are not born, not yet; all of them leaning, in an earthquake."""
        lean = _at(self.sway, t)

        def slid(s: Sheet) -> Sheet:
            if s.move is None and not lean:
                return s
            d = moved(s.move, t) if s.move else (0.0, 0.0, 0.0)
            go = lambda faces: [([(x + d[0] + lean * y, y + d[1], z + d[2]) for x, y, z in f], c) for f, c in faces]
            return replace(s, body=go(s.body), marks=go(s.marks))

        return [slid(self._let(s, t)) for s in self.sheets if s.born is None or t >= s.born - 1e-6]

    def _time(self, t: float) -> float | None:
        """What the picture of the sheets depends on: the time if something slides for ever, until the last one is born, or never."""
        if any(s.move for s in self.sheets):
            return round(t, 4)
        born = [s.born for s in self.sheets if s.born is not None]
        return round(min(t, max(born) + 0.02), 4) if born else None

    def _live(self, t: float) -> list[float]:
        """What also changes: where the loose things are, how much it leans, the level of each lamp, and at the end the height of the water and its time."""
        loose = [v for k in self.loose.values() for v in k.now(t)]
        if not isinstance(self.sway, Anim) and not self.sway and all(k.level is None for k in self.lamps[:6]) and not self.water:
            return loose
        return [*loose, round(_at(self.sway, t), 5), *(1.0 if k.level is None else round(max(0.0, min(1.0, _at(k.level, t))), 3) for k in self.lamps[:6]), *((round(self.water.at(t), 4), round(t, 3)) if self.water else ())]

    def sky(self, prefix: str = "p", more: float = 0) -> list[Element]:
        """Paint for behind: more px at each side, for a camera that turns."""
        r, li, w, h = random.Random(4), self.light, self.w, self.h
        k, top = w / 1080, len(set(li.sky)) == 1
        low = self.space.horizon / h
        out: list[Element] = [Rect(f"{prefix}sky", x=w / 2, y=h / 2, w=w + 80 + 2 * more, h=h + 80, fill=li.sky[0] if top else Gradient((*((low * i / (len(li.sky) - 1), c, 1) for i, c in enumerate(li.sky)), (1, li.sky[-1], 1)), angle=90))]
        if li.stars:
            q = random.Random(11)
            for n in range(li.stars):
                x, y, a = q.uniform(-more, w + more), h * low * q.random() ** 1.4 * 0.9, q.uniform(1.6, 4.4) * k
                out.append(Path(f"{prefix}st{n}", x=x, y=y, d=f"M0 {-a:.1f}L{a:.1f} 0L0 {a:.1f}L{-a:.1f} 0Z", fill="#fff3cf", opacity=round(q.uniform(0.35, 0.95), 2)))
        for n in range(26 if top else 40):                                     # strokes of a wide brush
            y, x, a = r.uniform(0, 1000), r.uniform(-100, 1080), r.uniform(160, 520)
            if not top:
                x = r.uniform(-more - 200, 1080 + more)
            d = f"M{x * k:.0f} {y * k:.0f}l{a * k:.0f} {r.uniform(-14, 14) * k:.0f}l{r.uniform(-30, 30) * k:.0f} {r.uniform(24, 70) * k:.0f}l{-a * k:.0f} {r.uniform(-14, 14) * k:.0f}Z"
            c = r.choice(li.dabs) if top else li.dabs[min(len(li.dabs) - 1, max(0, int(y / (low * h) * len(li.dabs) + r.uniform(-0.5, 0.5))))]
            out.append(Path(f"{prefix}sk{n}", d=d, fill=c, opacity=0.6 if top else 0.5))
        for n, (lumps, base) in enumerate(self.clouds):
            if n > 1 and not more:
                continue
            ring = lambda dx, dy, z: "".join("M" + "L".join(f"{(x + dx + math.cos(math.tau * i / 30) * R * z * r.uniform(0.93, 1.05)) * k:.0f} {min(base, y + dy + math.sin(math.tau * i / 30) * R * z * 0.86 * r.uniform(0.93, 1.05)) * k:.0f}" for i in range(30)) + "Z" for x, y, R in lumps)  # noqa: B023
            out += [Path(f"{prefix}c{n}a", d=ring(0, 0, 1), fill=li.cloud[0]), Path(f"{prefix}c{n}b", d=ring(34, 46, 0.8), fill=li.cloud[1])]
        return out

    # ------------------------------------------------------------------ for a scene
    def element(self, id: str, dur: float = 4.0, camera: Camera | None = None, *, shadow_fps: float = 8, behind: Sequence[Element] = (), within: Sequence[tuple[Any, ...]] = ()) -> Group:
        """The place with its figures, as one element of a scene. shadow_fps: new silhouettes per second for the shadow of a figure that moves.
        behind: elements in px between the sky and everything that is built (a bolt, a balloon, a plane). within: (metres, elements): the same, at a distance: what is nearer covers them. `weather.over` uses both. Those of `amid` go too."""
        cam = camera or Camera()
        for f in self.figures:
            if f.el is None:
                f.px, f.el = f.height, f.who
                if not isinstance(f.who, Element):                             # drawn at the size that it has at the beginning: its own chalk is then of the size of the crayon of the place
                    f.px = f.height * (k := round(_Eye(self.space, cam.at(0)).at(_at(f.x, 0), _at(f.z, 0))[2] * f.tall / f.height, 4))
                    f.who.x, f.who.y, f.who.size = 0, 0, k
                    f.el = f.who.element(dur)
                if isinstance(f.roll, Anim) or f.roll:
                    f.el = Group(f"{f.el.id}_roll", y=-0.5 * f.px, rotation=f.roll, children=[Group(f"{f.el.id}_up", y=0.5 * f.px, children=[f.el])])
        depth = lambda f: _Eye(self.space, cam.at(0.0))._view((_at(f.x, f.when), 0, _at(f.z, f.when)))[2]
        kids: list[Element] = [_Layer(f"{id}_l0", place=self, camera=cam, dur=dur, shadow_fps=shadow_fps, bare=bool(behind))]
        if behind:
            turned = _Shift(self, cam) if isinstance(cam.turn, Anim) else _Shift(self, cam).value(0.0)
            kids = [Group(f"{id}_sky", x=turned, children=self.sky(f"{id}s", MORE)), *behind, *kids]
        amid = sorted([*within, *self.things], key=lambda w: -w[0])

        def between(than: float) -> None:
            """What stands farther than so many metres, before what comes next."""
            while amid and amid[0][0] >= than:
                far, things, standing = (*amid.pop(0), False)[:3]
                kids.extend(things)
                if not standing or self.water or self._nearer(far, cam, dur):
                    kids.append(_Layer(f"{id}_w{len(within) + len(self.things) - len(amid) - 1}", place=self, camera=cam, dur=dur, shadow_fps=shadow_fps, cut=far, floor=not standing))

        for i, f in enumerate(sorted(self.figures, key=depth, reverse=True)):
            between(depth(f))
            put = [_Foot(self, cam, f, k) for k in range(3)]
            moves = any(isinstance(v, Anim) for v in (cam.x, cam.y, cam.z, cam.turn, cam.zoom, f.x, f.y, f.z))
            x, y, s = put if moves else [a.value(0.0) for a in put]
            stands = (_at(f.x, f.when), _at(f.z, f.when), f.tall, _at(f.y, f.when))
            mul, plus = self.tint(*stands) if f.tint else ([1, 1, 1], [0, 0, 0])
            now = self._tint_now(*stands) if f.tint else None
            same = all(abs(m - 1) < 0.004 for m in mul) and all(abs(a) < 0.004 for a in plus)
            m = 0.75 * f.px
            who = f.el if same and not now else Shader(f"{id}_t{i}", [f.el], _affine_now(now) if now else _affine(mul, plus), area=(-m, -f.px - m * 0.6, 2 * m, f.px + m))
            kids.append(Group(f"{id}_f{i}", x=x, y=y, scale_x=s, scale_y=s, children=[who]))
            if self.water or self._in_front(f, cam, dur):
                kids.append(_Layer(f"{id}_l{i + 1}", place=self, camera=cam, dur=dur, shadow_fps=shadow_fps, over=f))
        between(-1e9)
        return Group(id, children=kids)

    def _nearer(self, far: float, cam: Camera, dur: float) -> bool:
        """Whether something that is not the floor is ever nearer than so many metres, and in the picture."""
        for t in (0.0, dur / 2, dur):
            eye = _Eye(self.space, cam.at(t))
            for s in self.now(t):
                if s.seen and not _ground(s) and min(eye._view(q)[2] for p, _ in s.body for q in p) < far - 0.02 and _meet(_box("".join(eye.outline(p) for p, _ in s.body)), (0, 0, self.w, self.h)):
                    return True
        return False

    def _in_front(self, f: Figure, cam: Camera, dur: float) -> bool:
        """Whether something of the place is ever nearer than a figure and over it."""
        for t in (0.0, dur / 3, dur * 2 / 3, dur):
            eye, x, z = _Eye(self.space, cam.at(t)), _at(f.x, t), _at(f.z, t)
            far, box = eye._view((x, 0, z))[2], self._around(f, t, cam)
            for s in self.now(t):
                if s.seen and min(eye._view(q)[2] for p, _ in s.body for q in p) < far - 0.02 and abs(normal(s.body[0][0])[1]) < 0.99 and (line := "".join(eye.outline(p) for p, _ in s.body)) and _meet(_box(line), box):
                    return True
        return False

    def _around(self, f: Figure, t: float, cam: Camera) -> Extent:
        x, y, m = _Foot(self, cam, f, 0).all(t)
        m *= f.px
        return x - 0.6 * m, y - 1.15 * m, x + 0.6 * m, y + 0.05 * m

    def data(self) -> dict[str, Any]:
        """What the 3D painter needs: points in millimetres of precision, final colours, the light, and the box of the world that the shadow map must cover."""
        li, eye = self.light, self.eye
        sheets = []
        for s in self.sheets:
            flat = lambda c, s=s: self._colour(s, c, True) if not s.takes else _over(c, li.haze, s.far) if s.far and not isinstance(c, Glow) else str(c)
            pack = lambda faces, s=s, flat=flat: [[[[round(v, 3) for v in q] for q in p], flat(c), int(isinstance(c, Glow) or not s.takes)] for p, c in faces]
            sheets.append({"b": pack(s.body), "m": pack(s.marks), "c": int(s.casts), **({} if s.seen else {"h": 1}), **({"v": [round(v, 4) for v in s.move]} if s.move else {}), **({"n": s.out} if s.out else {}), **({"t": round(s.born, 4)} if s.born is not None else {}), **({"p": list(self.loose).index(s.piece)} if s.piece in self.loose else {})})
        u = unit(cross((0, 1, 0), self.sun))
        v = cross(self.sun, u)
        seen = [q for s in self.sheets if s.takes and s.seen for p, _ in s.body for q in self._in_view(p)] or [(0, 0, 5)]
        depth = [dot(q, self.sun) for s in self.sheets if s.casts for p, _ in s.body for q in p] + [dot(q, self.sun) for q in seen]
        depth += [dot(k.pivot, self.sun) + side * (k.reach + 1) for k in self.loose.values() for side in (-1, 1)]
        span = [(min(d), max(d)) for d in ([dot(q, u) for q in seen], [dot(q, v) for q in seen], depth)]
        return {"w": self.w, "h": self.h, "sun": self.sun, "u": u, "v": v, "mid": [round((a + b) / 2, 3) for a, b in span], "half": [round((b - a) / 2 + 0.3, 3) for a, b in span], "eye": eye, "yaw": math.atan2(self.space.s, self.space.c),
                "f": self.space.f, "horizon": self.space.horizon, "cx": self.space.cx, "focus": self.focus, "key": li.key, "haze": li.haze, "blue": li.blue, "ember": li.ember, "peach": li.peach, "veil": li.veil, "veiled": li.veiled, "air": li.air, "aired": li.aired,
                "lamps": [{"at": k.at, "color": k.color, "reach": k.reach, "power": round(k.power, 3), "aim": k.aim, "halo": k.halo, "shadows": int(k.shadows)} for k in self.lamps[:6]], "live": len(self._live(0.0)) - 6 * len(self.loose), "loose": [k.pivot for k in self.loose.values()], "sheets": sheets, **({"water": self.water.data()} if self.water else {})}

    def _in_view(self, p: Sequence[P3]) -> list[P3]:
        """The part of a face that the camera sees, with room for it to move."""
        c, s, f = self.space.c, self.space.s, self.space.f
        go = lambda x, z: (x * c + z * s, z * c - x * s)                         # a direction of the camera, in the place
        q = list(p)
        for x, y, z in ((0, 0, 1), (f, 0, self.w * 0.8), (-f, 0, self.w * 0.8), (0, f, self.h - self.space.horizon + 200), (0, -f, self.space.horizon + 200)):
            a, b = go(x, z)
            n = unit((a, y, b))
            q = _cut(q, n, dot(n, self.eye) + (0.8 if not x and not y else 0)) if q else q
        return _cut(q, (0, 0, -1), -30) if q else q


CLOUDS = [([(880, 520, 130), (1010, 400, 170), (1090, 560, 190), (780, 640, 120), (960, 660, 170), (1000, 860, 230)], 1100), ([(120, 150, 70), (210, 120, 90), (310, 165, 66)], 200),
          ([(-250, 420, 90), (-150, 380, 120), (-40, 440, 80)], 480), ([(1290, 700, 160), (1420, 780, 190), (1240, 850, 170)], 1100)]
MORE = 320                                                                     # px of sky at each side, for a camera that turns


class _Foot(Anim):
    """Where the feet of a figure are on the screen, and its scale, while the camera and the figure move."""

    def __init__(self, place: Place, cam: Camera, f: Figure, what: int) -> None:
        super().__init__([])
        self.place, self.cam, self.f, self.what = place, cam, f, what

    def all(self, t: float) -> tuple[float, float, float]:
        x, y, m = _Eye(self.place.space, self.cam.at(t)).at(_at(self.f.x, t), _at(self.f.z, t), _at(self.f.y, t))
        return x, y, m * self.f.tall / self.f.px

    def value(self, t: float) -> float:
        return self.all(t)[self.what]


class _Shift(Anim):
    """How far the sky goes when the camera turns."""

    def __init__(self, place: Place, cam: Camera) -> None:
        super().__init__([])
        self.place, self.cam = place, cam

    def value(self, t: float) -> float:
        return -math.tan(math.radians(self.cam.at(t)[3])) * self.place.space.f


class _Sheared(Element):
    """A copy of a figure as a shadow. It is not in `iter`: it is nobody."""

    def __init__(self, id: str, child: Element, m: tuple[float, ...], shift: float, up: float) -> None:
        super().__init__(id)
        self.child, self.m, self.shift, self.up = child, m, shift, up

    def _local_box(self) -> Extent:
        a, b, c, d, e, f = self.m
        ps = [(a * x + c * y + e, b * x + d * y + f) for x in (-0.1 * self.up, 1.1 * self.up) for y in (-1.15 * self.up, 0)]
        return min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        return f'<g transform="matrix({" ".join(f"{v:.5f}" for v in self.m)}) translate({self.shift:.2f} 0)">{_bare(self.child.to_svg(t, f"{prefix}{self.id}"))}</g>'


class _Light(Group):
    """What a mask lets through: rings of light and, over them, the shadows in black."""

    def __init__(self, id: str, children: list[Element], dark: list[Element]) -> None:
        super().__init__(id, children=children)
        self.dark = dark

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        return super()._shape(t, prefix) + "".join(e.to_svg(t, prefix) for e in self.dark)


def _bare(svg: str) -> str:
    """A silhouette needs no texture: without its filters it is lighter and faster."""
    return re.sub(r'<filter .*?</filter>| filter="url\([^"]*\)"', "", svg, flags=re.DOTALL)


@dataclass
class _Layer(Element):
    """The picture of a place: a canvas painted by places_gl.js in a page, vector shapes everywhere else. over: only what is nearer than this figure; cut: than so many metres (floor=False: and is not the ground). bare: without its sky."""

    place: Any = None
    camera: Any = None
    dur: float = 4.0
    shadow_fps: float = 8
    over: Any = None
    cut: float | None = None
    bare: bool = False
    clock: Callable[[float], float] | None = None                              # the second of the place that is seen at t: `shaders.retimed` freezes it with this
    floor: bool = True
    hidden: Any = None                                                         # a function of the time that says when it is not seen, and a second at which it is: two places that dissolve cost as one
    shown_at: float = 0.0

    def __post_init__(self) -> None:
        super().__post_init__()
        self._drawn: dict[Any, str] = {}

    def _local_box(self) -> Extent:
        return 0, 0, self.place.w, self.place.h

    def _poses(self) -> list[float]:
        n = max(1, min(64, math.ceil(self.dur * self.shadow_fps)))
        return [i * self.dur / n for i in range(n)]

    def _state(self, t: float) -> str:
        """Everything that decides the picture at t, for the painter of the page."""
        t = self.clock(t) if self.clock else t
        if self.hidden is not None and self.hidden(t):                             # nobody sees it: the page keeps the last picture and paints nothing
            return self._state(self.shown_at)
        p, ts = self.place, self._poses()
        out = list(self.camera.at(t))
        for f in p.figures:
            out += [round(_at(f.x, t), 3), round(_at(f.y, t), 3), round(_at(f.z, t), 3), self._which(f, max(0, min(len(ts) - 1, int(t / self.dur * len(ts) + 1e-6))))]
        if self.over is not None:
            out += [round(_Eye(p.space, self.camera.at(t))._view((_at(self.over.x, t), 0, _at(self.over.z, t)))[2] - 0.02, 3), *(round(v) for v in p._around(self.over, t, self.camera))]
        elif self.cut is not None:
            out += [self.cut if self.floor else -self.cut, 0, 0, p.w, p.h]
        if (now := p._time(t)) is not None:
            out.append(now)
        out += p._live(t)
        return " ".join(_n(v) for v in out)

    def _which(self, f: Figure, k: int) -> int:
        return self._silhouettes(f)[1][k]

    def _silhouettes(self, f: Figure) -> tuple[list[str], list[int]]:
        """The different silhouettes of a figure and which one shows at each moment."""
        cache = self.place.__dict__.setdefault("_sil", {})
        key = (id(f), self.dur, self.shadow_fps)
        if key not in cache:
            h, table, turns = f.px, {}, []
            for t in self._poses() if f.casts else [0.0] * len(self._poses()):
                turns.append(table.setdefault(_bare(f.el.to_svg(t, "v")), len(table)))
            page = lambda s: (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{h * 1.2:.0f}" height="{h * 1.2:.0f}" viewBox="{-0.6 * h:.1f} {-1.15 * h:.1f} {1.2 * h:.1f} {1.2 * h:.1f}">{s}</svg>')
            cache[key] = [page(s) for s in table], turns
        return cache[key]

    def vary(self, t: float) -> dict[str, str]:
        return {"_c|data-now": self._state(t)} if PAGE.get() is not None else {}

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        p, page = self.place, PAGE.get()
        if page is None:
            t = self.clock(t) if self.clock else t
            far = self.cut if self.over is None else _Eye(p.space, self.camera.at(t))._view((_at(self.over.x, t), 0, _at(self.over.z, t)))[2]
            moving = [(_at(f.x, t), _at(f.y, t), _at(f.z, t), f.el.to_svg(t) if f.casts else "") for f in p.figures]
            key = (self.camera.at(t), str(moving), prefix, p._time(t), str(p._live(t)))
            if key not in self._drawn:
                self._drawn.clear()
                self._drawn[key] = p.painted(t, self.camera, f"{self.id}p", nearer=far, bare=self.bare, floor=self.floor).to_svg(t, prefix)
            return self._drawn[key]
        from vectorframes.svgfile import illustration, svg_text

        uri = lambda s: "data:image/svg+xml;base64," + base64.b64encode(s.encode()).decode()
        data = p.data()
        data["sky"] = uri(svg_text(illustration(Group("sky_all", x=MORE, children=p.sky("s", MORE)), width=p.w + 2 * MORE, height=p.h), 0.0))
        data["more"] = MORE
        data["figures"] = [{"tall": f.tall, "casts": int(f.casts), "poses": [uri(s) for s in self._silhouettes(f)[0]] if f.casts else []} for f in p.figures]
        text = json.dumps(data, separators=(",", ":"))
        key = hashlib.sha1(text.encode()).hexdigest()[:10]
        page.scripts.setdefault("places", (File(__file__).parent / "places_gl.js").read_text(encoding="utf-8"))
        page.scripts.setdefault(f"place {key}", f'window.VFPlaces.add("{key}",{text});')
        bare = 'data-bare="1" ' if self.bare else ""
        return (f'<foreignObject x="0" y="0" width="{p.w}" height="{p.h}"><canvas id="{prefix}{self.id}_c" class="vf-place" data-place="{key}" data-over="{int(self.over is not None or self.cut is not None)}" {bare}data-now="{self._state(t)}" '
                f'width="{p.w}" height="{p.h}" style="display:block"></canvas></foreignObject>')


# ----------------------------------------------------------------------------- order and outlines
def _far_first(sheets: list[Sheet], eye: _Eye) -> list[Sheet]:
    """From far to near, whatever the order in which they were added: a sheet goes before another if it is all behind the plane of the other, seen from here. Those that nobody can tell keep their order."""
    here = eye.here
    info = []
    for s in sheets:
        n = normal(s.body[0][0])
        off = dot(n, s.body[0][0][0])
        side = 1 if dot(n, here) - off > 0 else -1
        pts = [q for p, _ in s.body for q in p]
        lines = [_points(eye.outline(p)) for p, _ in s.body]
        info.append(((n[0] * side, n[1] * side, n[2] * side), off * side, pts, _box("".join(map(_line, lines))), lines))
    after: list[list[int]] = [[] for _ in sheets]
    waits = [0] * len(sheets)
    loose: list[tuple[int, int]] = []
    for i, (ni, oi, pi, bi, li) in enumerate(info):
        for j in range(i + 1, len(info)):
            nj, oj, pj, bj, lj = info[j]
            if not _meet(bi, bj) or not _overlap(li, lj):
                continue
            di, dj = [dot(nj, q) - oj for q in pi], [dot(ni, q) - oi for q in pj]           # i against the plane of j, and the other way round; positive: on the side of the viewer
            e = 0.0015
            i_first = max(di) <= e or min(dj) >= -e
            j_first = max(dj) <= e or min(di) >= -e
            if i_first == j_first:                                             # nobody can tell, or they do not touch: the order in which they were added
                loose.append((i, j))
                continue
            a, b = (i, j) if i_first else (j, i)
            after[a].append(b)
            waits[b] += 1
    for a, b in loose:                                                         # only where it closes no ring
        seen, todo = {b}, [b]
        while todo and a not in seen:
            new = [x for x in after[todo.pop()] if x not in seen]
            seen.update(new)
            todo += new
        if a not in seen:
            after[a].append(b)
            waits[b] += 1
    out, left = [], set(range(len(sheets)))
    ready = [i for i in range(len(sheets)) if not waits[i]]
    while left:
        if not ready:                                                          # they hide each other in a ring: the farthest goes first
            ready = [max(left, key=lambda i: (sum(eye._view(q)[2] for q in info[i][2]) / len(info[i][2])))]
        i = min(ready)
        ready.remove(i)
        if i not in left:
            continue
        left.discard(i)
        out.append(sheets[i])
        for j in after[i]:
            waits[j] -= 1
            if waits[j] == 0 and j in left:
                ready.append(j)
    return out


def _overlap(a: list[list], b: list[list]) -> bool:
    """Whether two drawings share more than a border on the screen. Leaves and other sheets of many pieces: their boxes are enough."""
    if len(a) * len(b) > 1:
        return True
    p, q = a[0], b[0]
    if len(p) < 3 or len(q) < 3:
        return False
    if not _convex(q):
        p, q = q, p
    if not _convex(q):
        return True
    z = _trim(p, q)
    return bool(z) and abs(_turn(z)) > 3


def _smooth(a: float, b: float, x: float) -> float:
    u = max(0.0, min(1.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def _inside(p: P3, poly: Sequence[P3], n: P3) -> bool:
    k = max(range(3), key=lambda i: abs(n[i]))
    a, b = [i for i in range(3) if i != k]
    hit = False
    for u, v in zip(poly, [*poly[1:], poly[0]], strict=True):
        if (u[b] > p[b]) != (v[b] > p[b]) and p[a] < (v[a] - u[a]) * (p[b] - u[b]) / (v[b] - u[b]) + u[a]:
            hit = not hit
    return hit


def _numbers(d: str) -> list[float]:
    return [float(v) for v in d.replace("M", " ").replace("L", " ").replace("Z", " ").split()]


def _box(d: str) -> Extent:
    n = _numbers(d)
    return (min(n[::2]), min(n[1::2]), max(n[::2]), max(n[1::2])) if n else (1e9, 1e9, -1e9, -1e9)


def _meet(a: Extent, b: Extent) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _points(d: str) -> list[tuple[float, float]]:
    n = _numbers(d)
    return list(zip(n[::2], n[1::2], strict=True))


def _line(p: Sequence[tuple[float, float]]) -> str:
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in p) + "Z" if len(p) > 2 else ""


def _turn(p: Sequence[tuple[float, float]]) -> float:
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, [*p[1:], p[0]], strict=True))


def _convex(p: Sequence[tuple[float, float]]) -> bool:
    if len(p) < 3:
        return False
    way = 0.0
    for i, (x, y) in enumerate(p):
        (ax, ay), (bx, by) = p[i - 1], p[(i + 1) % len(p)]
        k = (x - ax) * (by - y) - (y - ay) * (bx - x)
        if abs(k) > 1.0:
            if way * k < 0:
                return False
            way = k
    return True


def _trim(p: Sequence[tuple[float, float]], by: Sequence[tuple[float, float]]) -> list[tuple[float, float]]:
    """The part of a polygon inside a convex one."""
    way = 1 if _turn(by) >= 0 else -1
    out = list(p)
    for (ax, ay), (bx, by_) in zip(by, [*by[1:], by[0]], strict=True):
        if not out:
            break
        side = [((bx - ax) * (y - ay) - (by_ - ay) * (x - ax)) * way for x, y in out]
        if min(side) >= 0:
            continue
        kept = []
        for i, (x, y) in enumerate(out):
            j = (i + 1) % len(out)
            if side[i] >= 0:
                kept.append((x, y))
            if (side[i] >= 0) != (side[j] >= 0):
                u = side[i] / (side[i] - side[j])
                kept.append((x + (out[j][0] - x) * u, y + (out[j][1] - y) * u))
        out = kept
    return out if len(out) > 2 else []


def _grow(q: list[tuple[float, float]], by: float = 0.6) -> list[tuple[float, float]]:
    """The outline moved outwards by a hair."""
    p = [a for a, before in zip(q, [q[-1], *q[:-1]], strict=True) if a != before] if q else []
    if len(p) < 3:
        return q
    turn = 1 if _turn(p) >= 0 else -1
    out = []
    for i, (x, y) in enumerate(p):
        (ax, ay), (bx, by_) = p[i - 1], p[(i + 1) % len(p)]
        u, v = math.hypot(x - ax, y - ay), math.hypot(bx - x, by_ - y)
        nx, ny = (y - ay) / u + (by_ - y) / v, -(x - ax) / u - (bx - x) / v
        k = by * 2 / max(nx * nx + ny * ny, 0.5) * turn
        out.append((x + nx * k, y + ny * k))
    return out


def _same_way(d: str) -> str:
    """All outlines turn the same way, so that shadows that overlap add up and never cancel (nonzero)."""
    p = _points(d)
    return d if not p or _turn(p) >= 0 else _line(p[::-1])


def whole(name: str, build: Callable[..., Any]) -> Callable[..., Any]:
    """A function that draws one thing of a place, build(place, ...): all its sheets go together if gravity ends or something throws it."""
    @functools.wraps(build)
    def put(self: Place, *a: Any, **k: Any) -> Any:
        with self.thing(name):
            return build(self, *a, **k)

    return put


__all__ = ["MOMENTS", "Camera", "Glow", "Lamp", "Light", "Loose", "Place", "Sheet", "bar", "cup_mark", "flower", "moment", "ring", "star", "whole"]


for _name, _piece in FURNITURE.items():                                        # p.table(...), p.fridge(...): see place_rooms.py
    setattr(Place, _name, whole(_name, _piece))
