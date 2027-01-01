"""Things that are a pleasure to watch: a glass that fills, a zipper that opens the scene, a word cut in two, glass that breaks, a sticker that peels off.

    glass = Glass("g", w=320, h=520, color="#f2a33c", x=540, y=1100).pour(0.4, 1.4, 0.8)
    door  = zipper("zip", [next_look], at=1.2, dur=1.1)                          # a cloth with whatever is drawn on it, that opens; what is under it is the scene
    [under, peel("sticker", [old_price], at=2.0)]

Each one is a mechanism with a cause and a consequence: use it when the story says "it fills", "it opens", "it breaks", and give it the time to be enjoyed.
"""

from __future__ import annotations

import itertools
import math
import random
from collections.abc import Sequence
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, Key, _noise1, keys
from vectorframes.deform import Deform, Warp, _box, _Cut
from vectorframes.easing import resolve
from vectorframes.elements import Element, Ellipse, Extent, Gradient, Group, Outline, Path, Rect
from vectorframes.pathmath import Point, bounds
from vectorframes.shaders import Matte, Shader, delayed, grade, shadow
from vectorframes.strokes import scribble


class _Fn(Anim):
    def __init__(self, fn: Any) -> None:
        super().__init__([])
        self.fn = fn

    def value(self, t: float) -> float:
        return self.fn(t)


def _u(t: float, at: float, dur: float) -> float:
    return max(0.0, min(1.0, (t - at) / dur)) if dur > 0 else float(t >= at)


def _poly(pts: Sequence[Point]) -> str:
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


def _run(pts: Sequence[Point]) -> str:
    """A soft line along the points, to continue a path that is already at the first one: it passes halfway between them, so no wave has a corner."""
    mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in itertools.pairwise(pts)]
    return "".join(f"Q{x:.1f} {y:.1f} {mx:.1f} {my:.1f}" for (x, y), (mx, my) in zip(pts[1:-1], mid[1:], strict=True)) + f"L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"


def _soft(*lines: Sequence[Point]) -> str:
    """A closed shape made of soft lines joined by straight ones."""
    return "M" + "L".join(f"{line[0][0]:.1f} {line[0][1]:.1f}" + _run(line) for line in lines) + "Z"


# ----------------------------------------------------------------------------- liquid
class Liquid(Group):
    """A liquid inside any closed outline (a glass, a heart, a logo, a letter through `outline.text_path`). It rises to a level, its surface sways with the pouring and calms down.

        Liquid("l", d, "#3fa7f0").pour(at=0.3, dur=1.2, level=0.8).slosh(at=2.0)        # level: 0 empty, 1 full

    `lean` is a number or an `Anim` in degrees: the surface stays level while the vessel is tilted."""

    def __init__(self, id: str, d: str, color: str = "#3fa7f0", *, level: float = 0.0, bubbles: int = 9, foam: str | None = None, lean: Any = 0.0, seed: int = 1, **kw: Any) -> None:
        super().__init__(id, **kw)
        self.d, self.color, self.box, self.lean, self.seed = d, color, bounds(d), lean, seed
        self._level, self._waves = [Key(0.0, float(level))], []
        self._bubbles, self._foam = bubbles, foam
        self.clip = Path(f"{id}_in", d=d)
        self._draw()

    def pour(self, at: float, dur: float = 1.2, level: float = 1.0, ease: Any = (0.3, 0.0, 0.35, 1.0)) -> Liquid:
        """Up or down to `level`; the surface is thrown according to how fast it goes."""
        last = self._level[-1]
        if at < last.t - 1e-6:
            raise ValueError(f"{self.id!r}: it starts at {at:.2f} s and the previous one ends at {last.t:.2f} s")
        self._level += [Key(at, last.value, "hold"), Key(at + dur, level, ease)] if at > last.t else [Key(at + dur, level, ease)]
        self._waves.append((at, dur, min(1.0, abs(level - last.value) / dur * 1.1)))
        self._draw()
        return self

    def slosh(self, at: float, power: float = 1.0) -> Liquid:
        """Somebody moved the vessel."""
        self._waves.append((at, 0.12, power * 1.4))
        return self

    def level_at(self, t: float) -> float:
        """y of the surface, in the coordinates of the outline."""
        return self.box[3] - (self.box[3] - self.box[1]) * self._rise.value(t)

    def surface(self, x: float, t: float) -> tuple[float, float]:
        """Height (y) of the surface at that x, waves included, and its slope in degrees: for what floats."""
        pts = self._surface(t, False)
        k = max(0, min(len(pts) - 2, int((x - pts[0][0]) / (pts[1][0] - pts[0][0]))))
        (xa, ya), (xb, yb) = pts[k], pts[k + 1]
        return ya + (yb - ya) * (x - xa) / (xb - xa), math.degrees(math.atan2(yb - ya, xb - xa))

    def body(self, back: bool = False) -> Outline:
        """The outline of the liquid, before the vessel cuts it."""
        x0, _, x1, y1 = self.box
        return Outline(lambda t: _soft(self._surface(t, back), [(x1 + 10, y1 + 60), (x0 - 10, y1 + 60)]) if self._rise.value(t) > 0.002 else "M0 0")

    def _force(self, t: float) -> float:
        f = 0.16
        for at, dur, k in self._waves:
            if t >= at:
                f += k * (min(1.0, (t - at) / 0.2) if t < at + dur else math.exp(-1.9 * (t - at - dur)))
        return f

    def _surface(self, t: float, back: bool) -> list[Point]:
        x0, _, x1, _ = self.box
        w, y, a = x1 - x0, self.level_at(t), self._force(t) * min(26.0, (x1 - x0) * 0.055)
        q = math.radians(self.lean.value(t) if isinstance(self.lean, Anim) else self.lean)
        full = min(1.0, max(0.0, self._rise.value(t)) * 9)
        out = []
        for k in range(25):
            x = x0 - 10 + (w + 20) * k / 24
            v = (x - x0) / w
            s = math.sin(math.tau * (v * 1.15 - 0.95 * t) + (2.1 if back else 0)) + 0.45 * math.sin(math.tau * (v * 2.3 + 1.3 * t) + (0.7 if back else 0)) + 0.5 * math.cos(math.pi * v) * math.sin(math.tau * 1.1 * t)
            out.append((x, y + a * full * s * (0.8 if back else 1) - (7 if back else 0) * full - math.tan(q) * (x - (x0 + x1) / 2)))
        return out

    def _draw(self) -> None:
        x0, _, x1, y1 = self.box
        self._rise = Anim(list(self._level))
        deep = Gradient(((0, colour.light(self.color, 0.12)), (0.55, self.color), (1, colour.shadow(self.color, 0.45))))
        rng, w = random.Random(self.seed), x1 - x0
        kids: list[Element] = [Path(f"{self.id}_b", d=self.body(True), fill=colour.light(self.color, 0.45)), Path(f"{self.id}_f", d=self.body(), fill=deep)]
        for i in range(self._bubbles):
            r, x, trip, start = rng.uniform(0.008, 0.024) * w + 2, rng.uniform(x0 + w * 0.12, x1 - w * 0.12), rng.uniform(1.3, 2.6), rng.uniform(0, 2.6)
            where = lambda t, trip=trip, start=start: ((t + start) / trip) % 1.0
            top = lambda t, r=r: self.level_at(t) + r + 10
            kids.append(Ellipse(f"{self.id}_o{i}", rx=r, fill="#ffffff", x=_Fn(lambda t, x=x, i=i, where=where: x + 7 * math.sin(9 * where(t) + i)), y=_Fn(lambda t, where=where, top=top: y1 - 8 + (top(t) - y1 + 8) * where(t)),
                                opacity=_Fn(lambda t, where=where, top=top: (0.42 * min(1.0, where(t) * 8, (1 - where(t)) * 8)) if y1 - top(t) > 30 else 0.0)))
        if self._foam:
            big = max(1.0, w / 330)                                            # a glass that fills the frame has more foam
            line = lambda t: _soft(self._surface(t, False), [(x, y - big * (16 + 9 * _noise1(x / 24 / big, 3)) * min(1.0, self._rise.value(t) * 4) * (1 + 0.9 * self._rise.value(t))) for x, y in reversed(self._surface(t, False))])
            kids.append(Path(f"{self.id}_s", d=Outline(lambda t: line(t) if self._rise.value(t) > 0.02 else "M0 0"), fill=self._foam))
        self.children = kids


class Glass(Group):
    """A glass on a table that fills: origin at the middle of its base. shape: "glass" | "mug" | "bottle" | "jar". full: the level that it already has (0.86). `.pour(at, dur, level)` fills it, with the stream that falls from above (`stream=False`: without it).
    `.drop(ice, at, x)` lets something fall into it, and it floats there."""

    def __init__(self, id: str, w: float = 320, h: float = 520, color: str = "#f2a33c", *, shape: str = "glass", glass: str = "#e8f3ff", foam: str | None = None, full: float = 0.0, bubbles: int = 9, seed: int = 1, **kw: Any) -> None:
        super().__init__(id, **kw)
        a, b, r = w / 2, h, w * 0.1
        shapes = {
            "glass": f"M{-a} {-b}L{-a * 0.8} {-r}Q{-a * 0.78} 0 {-a * 0.62} 0H{a * 0.62}Q{a * 0.78} 0 {a * 0.8} {-r}L{a} {-b}Z",
            "mug": f"M{-a} {-b}V{-r * 1.6}Q{-a} 0 {-a + r * 1.6} 0H{a - r * 1.6}Q{a} 0 {a} {-r * 1.6}V{-b}Z",
            "jar": f"M{-a * 0.72} {-b}V{-b * 0.9}Q{-a} {-b * 0.86} {-a} {-b * 0.72}V{-r * 1.6}Q{-a} 0 {-a + r * 1.6} 0H{a - r * 1.6}Q{a} 0 {a} {-r * 1.6}V{-b * 0.72}Q{a} {-b * 0.86} {a * 0.72} {-b * 0.9}V{-b}Z",
            "bottle": f"M{-a * 0.34} {-b}V{-b * 0.72}Q{-a * 0.36} {-b * 0.62} {-a * 0.8} {-b * 0.54}Q{-a} {-b * 0.5} {-a} {-b * 0.42}V{-r}Q{-a} 0 {-a + r} 0H{a - r}Q{a} 0 {a} {-r}V{-b * 0.42}Q{a} {-b * 0.5} {a * 0.8} {-b * 0.54}Q{a * 0.36} {-b * 0.62} {a * 0.34} {-b * 0.72}V{-b}Z"}
        if shape not in shapes:
            raise ValueError(f"no shape {shape!r}: use {', '.join(shapes)}")
        d, self.h, self.w, self.color = shapes[shape], h, w, color
        self.liquid = Liquid(f"{id}_liq", d, color, level=full, foam=foam, bubbles=bubbles, seed=seed)
        self._streams: list[tuple[float, float]] = []
        rim = a * (0.34 if shape == "bottle" else 0.72 if shape == "jar" else 1)
        gleam = lambda k, x, wide, op: Rect(f"{id}_g{k}", x=x, y=-b * 0.42, w=wide, h=b * 0.5, r=wide / 2, fill="#ffffff", opacity=op, rotation=-3 if shape == "glass" else 0)
        handle = [Path(f"{id}_h", d=f"M{a} {-b * 0.78}C{a * 1.75} {-b * 0.8} {a * 1.75} {-b * 0.22} {a} {-b * 0.24}", fill=None, stroke=glass, stroke_width=w * 0.09, opacity=0.55)] if shape == "mug" else []
        self._stream = Path(f"{id}_st", d=Outline(self._falling), fill=color)
        self._floats = Group(f"{id}_floats", clip=Path(f"{id}_fc", d=f"M{-9 * w} {-b}V{-9 * h}H{9 * w}V{-b}H{a * 0.98}L{a * (0.79 if shape == 'glass' else 0.98)} {-w * 0.02}H{-a * (0.79 if shape == 'glass' else 0.98)}L{-a * 0.98} {-b}Z"))      # what floats stays inside; above the rim it may be anywhere
        self.children = [*handle, Path(f"{id}_back", d=d, fill=glass, opacity=0.2), self._stream, self.liquid, self._floats, Path(f"{id}_edge", d=d, fill=None, stroke=glass, stroke_width=max(5, w * 0.026), opacity=0.8), gleam(1, -a * 0.62, w * 0.055, 0.5),
                         gleam(2, -a * 0.44, w * 0.022, 0.4), Ellipse(f"{id}_rim", y=-b, rx=rim, ry=max(5, w * 0.022), fill=None, stroke=glass, stroke_width=max(4, w * 0.018))]

    def pour(self, at: float, dur: float = 1.4, level: float = 0.82, *, stream: bool = True, ease: Any = (0.35, 0.0, 0.4, 1.0)) -> Glass:
        now = self.liquid._level[-1].value
        self.liquid.pour(at, dur, level, ease)
        if stream and level > now:
            self._streams.append((at, at + dur * 0.9))
        return self

    def slosh(self, at: float, power: float = 1.0) -> Glass:
        self.liquid.slosh(at, power)
        return self

    def drop(self, e: Element, at: float, x: float = 0.0, *, deep: float = 0.0, high: float = 900.0, power: float = 0.8, spin: float = 60.0) -> Glass:
        """Something that floats (ice, a slice of lemon, a duck), drawn around its middle: it falls from `high` px above the rim, hits the surface at `at`, sinks, comes up and goes with the waves.
        x: from the middle of the glass. deep: px of its middle below the surface. power: of the waves that it raises. spin: degrees that it turns as it falls."""
        fall = 0.3

        def place(t: float) -> tuple[float, float]:
            y, q = self.liquid.surface(x, max(t, at))
            u = t - at
            if u < 0:
                top = -self.h - high
                return top + (y + deep - top) * max(0.0, 1 + u / fall) ** 2, -spin * u / fall
            return y + deep + 0.16 * self.h * power * math.exp(-3.4 * u) * math.sin(8.5 * u), 0.6 * q + 14 * math.exp(-1.6 * u) * math.sin(6 * u)

        if not self._floats.children:
            self._floats.children.append(Path(f"{self.id}_veil", d=self.liquid.body(), fill=self.color, opacity=0.5))
        self._floats.children.insert(-1, Group(f"{self.id}_drop{len(self._floats.children)}", x=x, y=_Fn(lambda t: place(t)[0]), rotation=_Fn(lambda t: place(t)[1]), opacity=_Fn(lambda t: float(t >= at - fall)), children=[e]))
        self.liquid.slosh(at, power)
        return self

    def _falling(self, t: float) -> str:
        for a, b in self._streams:
            if a - 0.22 <= t <= b + 0.16:
                top = -self.h - 1500 + (1500 + self.h * 0.9) * _u(t, b, 0.16) ** 2
                low = -self.h - 1500 + (1500 + self.h + self.liquid.level_at(t)) * _u(t, a - 0.22, 0.22) ** 2 + 12
                k, big, pts = self.w * 0.055, max(1.0, self.w / 330), []
                for i in range(25):
                    y = top + (low - top) * i / 24
                    pts.append((k * (1 + 0.22 * _noise1(y / 90 / big - t * 14, 2)) * (1.15 - 0.3 * i / 24) + 3 * _noise1(y / 160 - t * 9, 5), y))
                return _soft(pts, [(-x, y) for x, y in reversed(pts)])
        return "M0 0"


# ----------------------------------------------------------------------------- cloth
def zipper(id: str, children: Sequence[Element] = (), at: float = 0.5, dur: float = 1.1, *, w: float = 1080, h: float = 1920, color: str = "#d9553f", metal: str = "#e9e4d6", tape: str | None = None, pitch: float = 30,
           close: bool = False, **kw: Any) -> Group:
    """A cloth that covers a frame of w x h (origin: its upper left corner) and opens with a zip from top to bottom. `children` are printed on it and part with it. `close=True`: it closes instead."""
    cx, over = w / 2, 260.0
    e = resolve((0.45, 0.0, 0.35, 1.0))

    def run(t: float) -> float:
        """How far down the slider is, beyond the frame at both ends."""
        u = e(_u(t, at, dur))
        return -60 + (h + 60 + over * 5.2) * (1 - u if close else u)

    def gap(y: float, t: float) -> float:
        """Half of the opening at that height."""
        s = max(0.0, run(t) - y)
        return s * s / (s + over) * (0.36 + 0.5 * s / (h + over)) if s else 0.0

    tape, dark = tape or colour.shadow(color, 0.5), colour.shadow(metal, 0.55)
    halves: list[Element] = []
    for side, name in ((-1, "l"), (1, "r")):
        part = Warp(lambda t, box, side=side: lambda x, y: (x + side * gap(y, t), y))
        cut = Rect(f"{id}_{name}c", x=cx + side * w * 0.35, y=h / 2, w=w * 0.7, h=h + 40)
        printed = [delayed(c, 0.0, f"_{name}") for c in children]
        cloth = Group(f"{id}_{name}g", clip=cut, children=[Rect(f"{id}_{name}k", x=cx + side * w * 0.35, y=h / 2, w=w * 0.7, h=h + 40, fill=color), *printed, Rect(f"{id}_{name}t", x=cx + side * 27, y=h / 2, w=54, h=h + 40, fill=tape),
                                                           Path(f"{id}_{name}s", d=_dashes(cx + side * 68, -20, h + 20), fill=colour.light(color, 0.35))])
        halves.append(Deform(f"{id}_{name}", [cloth], part, detail=70))

        def teeth(t: float, side: int = side, shade: bool = False) -> str:
            out = []
            for k in range(int(h / pitch) + 2):
                y = k * pitch + (pitch / 2 if side > 0 else 0)
                g = gap(y, t)
                q = math.atan2(gap(y + 4, t) - gap(y - 4, t), 8) * -side
                c, s = math.cos(q), math.sin(q)
                x0 = cx + side * g
                if abs(x0 - cx) > w / 2 + 40:
                    continue
                a, b = 17, -11
                box = ((a, -8), (b, -8), (b - 4, 0), (b, 8), (a, 8)) if not shade else ((a, 3), (b - 2, 3), (b, 8), (a, 8))
                out.append(_poly([(x0 + side * px * c - py * s, y + side * px * s + py * c) for px, py in box]))
            return "".join(out) or "M0 0"

        halves += [Path(f"{id}_{name}m", d=Outline(teeth), fill=metal), Path(f"{id}_{name}n", d=Outline(lambda t, f=teeth: f(t, shade=True)), fill=dark)]
    swing = _Fn(lambda t: 9 * math.sin(math.tau * 2.1 * (t - at)) * (1 if at < t < at + dur else math.exp(-4 * abs(t - at - dur)) if t > at else 0.0))
    pull = Group(f"{id}_pull", y=34, rotation=swing, children=[Rect(f"{id}_p1", y=62, w=44, h=128, r=18, fill=metal), Rect(f"{id}_p2", y=88, w=20, h=52, r=10, fill=color), Rect(f"{id}_p3", x=17, y=62, w=8, h=120, r=4, fill=dark)])
    slider = Group(f"{id}_slider", x=cx, y=_Fn(lambda t: run(t) + 10), children=[Path(f"{id}_sb", d="M-46 -44Q0 -62 46 -44L31 46Q0 58 -31 46Z", fill=metal), Path(f"{id}_sd", d="M-34 30L31 46Q0 58 -31 46Z", fill=dark), Rect(f"{id}_sr", y=2, w=22, h=58, r=11, fill=dark), pull])
    return Group(id, children=[*(Shader(f"{x.id}_sh", [x], shadow(0, 14, 16, opacity=0.35), area=(-60.3, -60.3, w + 120.6, h + 120.6)) if isinstance(x, Deform) else x for x in halves), slider], **kw)


def _dashes(x: float, y0: float, y1: float) -> str:
    return "".join(f"M{x - 2:.0f} {y:.0f}h4v20h-4z" for y in range(int(y0), int(y1), 34))


def curtains(id: str, at: float = 0.4, dur: float = 1.4, *, w: float = 1080, h: float = 1920, color: str = "#b3262e", folds: int = 7, close: bool = False, **kw: Any) -> Group:
    """Two theatre curtains that gather at the sides (origin: upper left corner of the frame). Their folds get narrower and the hem arrives later than the rail."""
    e = resolve((0.5, 0.0, 0.25, 1.0))
    kids: list[Element] = []
    tones = (colour.shadow(color, 0.55), color, colour.light(color, 0.16))
    for side in (-1, 1):
        def edge(v: float, y: float, t: float, side: int = side) -> float:
            """x of a fold (v = 0 at the wall, 1 at the centre) at that height."""
            u = e(_u(t - 0.16 * y / h, at, dur))
            open_ = 1 - u if close else u
            wide = (w / 2 + 14) * (1 - 0.84 * open_)
            sway = 9 * math.sin(math.tau * (0.35 * t + v * 0.9) + side) * (y / h) * (1 + 3 * math.sin(math.pi * open_))
            wall = -8 if side < 0 else w + 8
            return wall - side * (wide * v + sway * v)

        for k in range(folds):
            for j, (a, b) in enumerate(((0.0, 1.0 + (0.12 if k < folds - 1 else 0)), (0.36, 0.86), (0.5, 0.68))):
                v0, v1 = (k + a) / folds, (k + b) / folds
                def fold(t: float, v0: float = v0, v1: float = v1, edge: Any = edge) -> str:
                    ys = [h * i / 8 * 1.02 - 10 for i in range(9)]
                    return _poly([*((edge(v0, y, t), y) for y in ys), *((edge(v1, y, t), y) for y in reversed(ys))])
                kids.append(Path(f"{id}_{'l' if side < 0 else 'r'}{k}_{j}", d=Outline(fold), fill=tones[j], opacity=1.0 if j < 2 else 0.7))
    return Group(id, children=kids, **kw)


# ----------------------------------------------------------------------------- what is broken
def _side_of(box: Extent, point: Point, angle: float, first: bool) -> list[Point]:
    """The part of the plane on one side of a line."""
    far = 2 * (math.hypot(box[2] - box[0], box[3] - box[1]) + 200)
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    k = -1 if first else 1
    a, b = (point[0] - far * c, point[1] - far * s), (point[0] + far * c, point[1] + far * s)
    return [a, b, (b[0] - s * far * k, b[1] + c * far * k), (a[0] - s * far * k, a[1] + c * far * k)]


def slice_(id: str, children: Sequence[Element], at: float = 1.0, *, angle: float = -18, gap: float = 34, fall: bool = True, color: str = "#ffffff", hold: float = 0.35, box: Extent | None = None) -> Group:
    """A blade goes through it: a line of light, the two halves slide along the cut and, after `hold` seconds, fall."""
    box = box or _box(children)
    mid = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    e, halves = resolve("expo_out"), []
    for k, name in ((-1, "a"), (1, "b")):
        slide = lambda t, k=k: k * gap * e(_u(t, at + 0.06, 0.3))
        drop = lambda t, k=k: 2600 * max(0.0, t - at - hold - (0.08 if k < 0 else 0)) ** 2 if fall else 0.0
        cut = Path(f"{id}_{name}c", d=_poly(_side_of(box, mid, angle, k < 0)))
        inner = Group(f"{id}_{name}i", x=-mid[0], y=-mid[1], clip=cut, children=[delayed(x, 0.0, f"_{name}") for x in children])
        halves.append(Group(f"{id}_{name}", x=_Fn(lambda t, k=k, slide=slide: mid[0] + slide(t) * c * 1.0 - k * s * 0.25 * abs(slide(t)) + (k * 160 * max(0.0, t - at - hold) if fall else 0)),
                            y=_Fn(lambda t, k=k, slide=slide, drop=drop: mid[1] + slide(t) * s + k * c * 0.25 * abs(slide(t)) + drop(t)), rotation=_Fn(lambda t, k=k: k * 42 * max(0.0, t - at - hold) if fall else 0.0), children=[inner],
                            opacity=keys((0, 1), (at + hold + 2, 1), (at + hold + 2.001, 0, "hold")) if fall else 1.0))
    long = math.hypot(box[2] - box[0], box[3] - box[1]) * 0.75 + 160
    blade = Path(f"{id}_cut", x=mid[0], y=mid[1], rotation=angle, d=f"M{-long} 0Q0 -9 {long} 0Q0 9 {-long} 0Z", fill=color, scale_x=keys((0, 0), (max(0.001, at - 0.07), 0), (at + 0.03, 1, "out")), scale_y=keys((0, 1), (at + 0.05, 1), (at + 0.26, 0, "in")))
    return Group(id, children=[*halves, blade])


def shatter(id: str, children: Sequence[Element], at: float = 1.0, *, n: int = 16, point: Point | None = None, power: float = 1.0, crack: float = 0.12, seed: int = 1, box: Extent | None = None) -> Group:
    """It breaks as glass from `point` (its centre): cracks for `crack` seconds, and then the pieces fly, turn and fall. Each piece draws `children` again: for a card or a word, not for a whole scene."""
    box, rng = box or _box(children), random.Random(seed)
    x0, y0, x1, y1 = box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6
    px, py = point or ((x0 + x1) / 2, (y0 + y1) / 2)
    big = math.hypot(x1 - x0, y1 - y0)
    spokes = max(5, n // 2)
    turns = sorted(math.tau * (k + rng.uniform(-0.28, 0.28)) / spokes for k in range(spokes))
    inner = [big * rng.uniform(0.13, 0.24) for _ in turns]
    ray = lambda q, r: (px + r * math.cos(q), py + r * math.sin(q))
    shards = []
    for k in range(spokes):                                                    # a star of triangles and what is left outside it
        a, b, ra, rb = turns[k], turns[(k + 1) % spokes] + (math.tau if k == spokes - 1 else 0), inner[k], inner[(k + 1) % spokes]
        shards += [[(px, py), ray(a, ra), ray(b, rb)], [ray(a, ra), ray(a, big * 1.4), ray((a + b) / 2, big * 1.6), ray(b, big * 1.4), ray(b, rb)]]
    kids: list[Element] = []
    go, whole = at + crack, Group(f"{id}_whole", children=list(children), opacity=keys((0, 1), (at, 1), (at + 0.001, 0, "hold")))
    for k, pts in enumerate(shards):
        inside = [(max(x0, min(x1, x)), max(y0, min(y1, y))) for x, y in pts]
        cx, cy = sum(p[0] for p in inside) / len(pts), sum(p[1] for p in inside) / len(pts)
        q, v = math.atan2(cy - py, cx - px), power * rng.uniform(260, 760) * (1.3 if len(pts) == 3 else 1)
        w = rng.uniform(-260, 260) * power
        part = Group(f"{id}_{k}i", x=-cx, y=-cy, clip=Path(f"{id}_{k}c", d=_poly(pts)), children=[delayed(x, 0.0, f"_s{k}") for x in children])
        s = lambda t: max(0.0, t - go)
        small = 5 * rng.uniform(0.4, 1.0)
        kids.append(Group(f"{id}_{k}", children=[part], opacity=keys((0, 0), (at, 0), (at + 0.001, 1, "hold"), (go + 2, 1), (go + 2.001, 0, "hold")),
                          x=_Fn(lambda t, cx=cx, q=q, v=v, s=s, small=small: cx + small * math.cos(q) * _u(t, at, 0.04) + v * math.cos(q) * s(t)),
                          y=_Fn(lambda t, cy=cy, q=q, v=v, s=s, small=small: cy + small * math.sin(q) * _u(t, at, 0.04) + (v * math.sin(q) - 260 * power) * s(t) + 1500 * s(t) ** 2),
                          rotation=_Fn(lambda t, w=w, s=s: w * s(t)), scale_x=_Fn(lambda t, w=w, s=s: math.cos(math.radians(w * 1.6) * s(t)))))
    return Group(id, children=[whole, *kids])


def peel(id: str, children: Sequence[Element], at: float = 1.0, dur: float = 0.9, *, angle: float = 40, back: str = "#f3ece0", box: Extent | None = None, **kw: Any) -> Group:
    """A sticker or a page that comes off from a corner: the part that is lifted folds over and shows its back. angle: direction in which it is pulled, in degrees (40: from the upper left to the lower right)."""
    box = box or _box(children)
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    corners = [(box[i], box[j]) for i in (0, 2) for j in (1, 3)]
    lo, hi = min(x * c + y * s for x, y in corners), max(x * c + y * s for x, y in corners)
    e = resolve((0.55, 0.0, 0.5, 1.0))
    line = lambda t: lo - 4 + (hi - lo + 8) * e(_u(t, at, dur))                 # where the fold is, along the direction of the pull
    far = 3 * (hi - lo) + 400

    def half(t: float, ahead: bool) -> str:
        p, k = line(t), 1 if ahead else -1
        ox, oy = p * c, p * s
        return _poly([(ox - s * far, oy + c * far), (ox + s * far, oy - c * far), (ox + s * far + c * far * k, oy - c * far + s * far * k), (ox - s * far + c * far * k, oy + c * far + s * far * k)])

    def folded(t: float, _box: Extent) -> Any:
        p = line(t)

        def go(x: float, y: float) -> Point:
            d = p - (x * c + y * s)                                            # behind the fold: to the other side of it, a little shorter because it rises
            k = 1.86 if d > 0 else 1.0                                         # what is still stuck collapses into the fold: only the lifted part has a back
            return x + c * d * k, y + s * d * k
        return go

    stay = _Cut(f"{id}_stay", Outline(lambda t: half(t, True)), "nonzero", list(children))
    flap = Deform(f"{id}_flap", [delayed(x, 0.0, "_back") for x in children], Warp(folded), box=box)
    lifted = _Cut(f"{id}_lift", Outline(lambda t: half(t, True)), "nonzero", [Shader(f"{id}_paper", [flap], grade(tint=back, mix=1.0), shadow(-c * 6, -s * 6 + 8, 12, opacity=0.35))])
    reach = 90.0
    shade = _Cut(f"{id}_roll", Outline(lambda t: half(t, True)), "nonzero", [Matte(f"{id}_rollm", [Group(f"{id}_rollg", rotation=angle, x=_Fn(lambda t: line(t) * c), y=_Fn(lambda t: line(t) * s),
            children=[Rect(f"{id}_rollr", x=reach / 2, w=reach, h=far, fill=Gradient(((0, "#20160c", 0.34), (0.35, "#ffffff", 0.35), (1, "#20160c", 0.0)), angle=0))])], delayed(flap, 0.0, "_m"))])
    away = lambda t: 3400 * max(0.0, t - at - dur * 0.92) ** 2                   # once it is free it flies off, towards where it was pulled
    gone = at + dur + 1.1
    return Group(id, children=[Group(f"{id}_fly", children=[stay, lifted, shade], x=_Fn(lambda t: away(t) * c), y=_Fn(lambda t: away(t) * s), opacity=keys((0, 1), (gone, 1), (gone + 0.001, 0, "hold")))], **kw)


def scratch(id: str, children: Sequence[Element], at: float = 0.4, dur: float = 1.0, *, width: float = 90, angle: float = -18, seed: int = 1, box: Extent | None = None, **kw: Any) -> Matte:
    """It appears under the strokes of a hand that goes to and fro: a lottery ticket, a drawing that is coloured, a brush that paints the picture."""
    x0, y0, x1, y1 = box or _box(children)
    hand = scribble(f"{id}_hand", x1 - x0, y1 - y0, at, dur, width=width, angle=angle, seed=seed, x=(x0 + x1) / 2, y=(y0 + y1) / 2)
    return Matte(id, list(children), hand, **kw)


def unroll(id: str, children: Sequence[Element], at: float = 0.4, dur: float = 0.9, *, back: str = "#e6dcc8", box: Extent | None = None, **kw: Any) -> Group:
    """A poster that unrolls downwards, with its roll getting thinner."""
    x0, y0, x1, y1 = box or _box(children)
    e, w, h = resolve((0.4, 0.0, 0.2, 1.0)), x1 - x0, y1 - y0
    low = lambda t: y0 + h * e(_u(t, at, dur))
    r = lambda t: 8 + h * 0.055 * math.sqrt(max(0.0, 1 - e(_u(t, at, dur))))
    seen = Outline(lambda t: _poly([(x0 - 9, y0 - 9), (x1 + 9, y0 - 9), (x1 + 9, low(t)), (x0 - 9, low(t))]))
    roll = Rect(f"{id}_roll", w=w + 14, h=2, fill=Gradient(((0, colour.light(back, 0.6)), (0.4, back), (1, colour.shadow(back, 0.8)))), x=(x0 + x1) / 2, y=_Fn(low), scale_y=_Fn(r),
                opacity=_Fn(lambda t: (1.0 if t >= at - 0.15 else 0.0) * (1 - _u(t, at + dur * 0.92, 0.12))))
    return Group(id, children=[_Cut(f"{id}_seen", seen, "nonzero", list(children)), roll], **kw)


# ----------------------------------------------------------------------------- light
def spotlight(id: str, x: Any, y: Any, r: Any = 300, *, w: float = 1080, h: float = 1920, color: str = "#070a18", dark: float = 0.8, soft: float = 34, at: float = 0.0, dur: float = 0.4) -> Matte:
    """Everything falls into the dark except a circle that follows what matters."""
    hole = Ellipse(f"{id}_hole", x=x, y=y, rx=100, blur=soft * 0.35).scale(_Fn(lambda t: (r.value(t) if isinstance(r, Anim) else r) / 100))
    on = keys((0, 0), (max(at, 0.001), 0), (at + dur, dark, "out")) if at > 0 else dark
    return Matte(id, [Rect(f"{id}_night", x=w / 2, y=h / 2, w=w + 20, h=h + 20, fill=color)], hole, invert=True, opacity=on)


# ----------------------------------------------------------------------------- transitions that cover the frame
def iris(id: str, at: float = 1.0, dur: float = 0.55, *, x: float = 540, y: float = 960, open: bool = False, hold: float = 0.12, back: float | None = None, w: float = 1080, h: float = 1920, color: str = "#10131f") -> Path:
    """The circle of the old cartoons: it closes on (x, y), waits an instant on the detail and shuts; `open=True` is the other way.
    Over a cut (in `composition.overlay`), `back=0.5` opens it again in that time, on the next scene: change the scene at `at` + `hold` + `dur`."""
    big = max(math.dist((x, y), p) for p in ((0, 0), (w, 0), (0, h), (w, h))) + 20
    e, small = resolve((0.6, 0.0, 0.2, 1.0)), 90.0

    def size(t: float) -> float:
        if back and t >= at + dur + hold:
            return big * e(_u(t, at + dur + hold, back))
        u = _u(t, at, dur + hold)
        u = 1 - u if open else u
        a = dur * 0.8 / (dur + hold)
        b = a + hold / (dur + hold)
        return big + (small - big) * e(u / a) if u < a else small if u < b else small * (1 - (u - b) / (1 - b)) ** 1.5 if u < 1 else 0.0

    def ring(t: float) -> str:
        r = max(0.0, size(t))
        if r >= big - 0.1:                                                     # wide open: nothing to draw
            return "M0 0"
        frame = f"M-20 -20H{w + 20}V{h + 20}H-20Z"
        return frame + (f"M{x - r:.1f} {y}A{r:.1f} {r:.1f} 0 1 0 {x + r:.1f} {y}A{r:.1f} {r:.1f} 0 1 0 {x - r:.1f} {y}Z" if r > 0.5 else "")

    return Path(id, d=Outline(ring), rule="evenodd", fill=color)


def splash(id: str, at: float = 1.0, dur: float = 0.9, *, colors: Sequence[str] = ("#f2c14e", "#d9553f", "#22304a"), side: str = "bottom", w: float = 1080, h: float = 1920, seed: int = 1) -> Group:
    """Waves of thick paint that cover the frame one after another and go out through the other side. The frame is completely covered from `at` + 45 % to 55 % of `dur`: change the scene there."""
    if side not in ("bottom", "top", "left", "right"):
        raise ValueError("side is bottom, top, left or right")
    flat = side in ("left", "right")
    long, across = (w, h) if flat else (h, w)
    e, kids, n = resolve((0.55, 0.0, 0.35, 1.0)), [], len(colors)
    for k, c in enumerate(colors):
        late = 0.13 * k / max(1, n - 1)
        def wave(t: float, k: int = k, late: float = late) -> str:
            u = (t - at) / dur
            a, b = e(max(0.0, min(1.0, (u - late) / 0.32))), e(max(0.0, min(1.0, (u - 0.56 - 0.13 + late) / 0.31)))
            if a <= 0 or b >= 1:
                return "M0 0"
            edge = lambda q, s: [(across * i / 16, -130 + (long + 260) * (1 - q) + 95 * math.sin(math.pi * q) * math.sin(math.tau * (i / 16 * (1.1 + 0.25 * k) + 0.7 * t) + seed + k * 1.9 + s) + 40 * math.sin(math.pi * q) * math.sin(math.tau * i / 16 * 2.4 + k)) for i in range(-1, 18)]
            pts = [*edge(a, 0), *reversed(edge(b, 2.2))]
            place = {"bottom": lambda x, y: (x, y), "top": lambda x, y: (x, h - y), "left": lambda x, y: (w - y, x), "right": lambda x, y: (y, x)}[side]
            return _poly([place(*p) for p in pts])
        kids.append(Path(f"{id}_{k}", d=Outline(wave), fill=c))
    return Group(id, children=kids)


def bars(id: str, at: float = 1.0, dur: float = 0.8, *, colors: Sequence[str] = ("#22304a", "#d9553f"), n: int = 7, angle: float = 0, w: float = 1080, h: float = 1920) -> Group:
    """Slats that close in a stair and open in the same stair. The frame is covered at the middle of `dur`."""
    e, tall, long = resolve((0.6, 0.0, 0.2, 1.0)), (h * 1.5 if angle else h) / n, w * (1.7 if angle else 1) + 40
    kids = []
    for k in range(n):
        late = 0.16 * k / max(1, n - 1)
        a, b = (lambda t, late=late: e(max(0.0, min(1.0, ((t - at) / dur - late) / 0.3)))), (lambda t, late=late: e(max(0.0, min(1.0, ((t - at) / dur - 0.54 - late) / 0.3))))
        kids.append(Rect(f"{id}_{k}", x=_Fn(lambda t, a=a, b=b, k=k: (long / 2 * (a(t) - 1) + long / 2 * b(t)) * (1 if k % 2 else -1)), y=(k - (n - 1) / 2) * tall, w=long, h=tall + 1.5, fill=colors[k % len(colors)], scale_x=_Fn(lambda t, a=a, b=b: max(0.0, a(t) - b(t)))))
    return Group(id, x=w / 2, y=h / 2, rotation=angle, children=kids)


__all__ = ["Glass", "Liquid", "bars", "curtains", "iris", "peel", "scratch", "shatter", "slice_", "splash", "spotlight", "unroll", "zipper"]
