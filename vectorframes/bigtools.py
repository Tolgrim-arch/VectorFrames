"""Giant things that do what they are for, alone or in the hand of `BigHand`: a pencil that draws, an eraser that rubs out, a magnet that attracts, a magnifying glass.

    pencil = BigPencil("pencil").write("GRATIS", 540, 800, at=0.8).underline(at=None)
    scene.add(pencil.element(s.duration))                                     # alone
    scene.add(BigHand("hand", arm="right").use(pencil).element(s.duration))   # or in the hand, which draws the pencil too

Every position is where the thing works (the point of the pencil, the edge of the eraser, the poles, the centre of the glass), in the
coordinates of the scene. What a tool touches is drawn by the tool: do not add it to the scene as well. Flat art, as the hand.
"""

from __future__ import annotations

import copy
import math
import random
from bisect import bisect_left
from collections.abc import Callable, Sequence
from itertools import accumulate, pairwise
from typing import Any

from vectorframes import colour
from vectorframes.animation import keys
from vectorframes.bighand import BigHand, Of, extent
from vectorframes.captions import measure
from vectorframes.drawing import soft, tube
from vectorframes.easing import resolve
from vectorframes.elements import Element, Ellipse, Extent, Group, Path, Rect, Text
from vectorframes.finish import Finish
from vectorframes.handwriting import strokes
from vectorframes.handwriting import width as written
from vectorframes.particles import _life, _Throw
from vectorframes.pathmath import flatten

__all__ = ["BigEraser", "BigLens", "BigMagnet", "BigPencil", "BigTool", "part"]
Pt = tuple[float, float]


def _turned(p: Pt, degrees: float) -> Pt:
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return p[0] * c - p[1] * s, p[0] * s + p[1] * c


def _boxes(els: Sequence[Element], t: float, who: str) -> Extent:
    found = [b for e in els if (b := extent(e, t)) is not None]
    if not found:
        raise ValueError(f"{who}: {', '.join(repr(e.id) for e in els) or 'nothing'} shows nothing at {t:.2f} s")
    return min(b[0] for b in found), min(b[1] for b in found), max(b[2] for b in found), max(b[3] for b in found)


def part(line: Element, words: str, at: float = 0.0) -> Extent:
    """The box of some words of a `Text`, in the coordinates of the scene; the last time they appear in it."""
    said = line.text if isinstance(line, Text) else None
    if said is None:
        raise ValueError(f"{line.id!r} is not a Text: give the Text that has the words, or a box (x0, y0, x1, y1)")
    k = line.text.lower().rfind(words.lower())
    if k < 0 or not words.strip():
        raise ValueError(f"{line.id!r} does not say {words!r}: it says {line.text!r}")
    if abs(line.prop("rotation", at)) > 0.5:
        raise ValueError(f"{line.id!r} is turned: give a box (x0, y0, x1, y1), or put the words in a Text of their own")
    long = lambda s: measure(s, line.size, line.weight, line.family.split(",")[0].strip(" '\"")) + line.letter_spacing * len(s)
    whole, before, until = long(line.text), long(line.text[:k]), long(line.text[:k + len(words)])
    left = {"start": 0.0, "middle": -whole / 2, "end": -whole}[line.align]
    x, y, sx, sy = (line.prop(p, at) for p in ("x", "y", "scale_x", "scale_y"))
    return x + (left + before) * sx, y - 0.42 * line.size * sy, x + (left + until) * sx, y + 0.42 * line.size * sy


def scribble(box: Extent, brush: float) -> tuple[str, Callable[[float], float]]:
    """A line that goes to and fro until it has covered a box with a brush that wide, and its rhythm: the hand slows down where it turns back."""
    x0, y0, x1, y1 = box
    wide = x1 - x0 >= y1 - y0
    a0, a1, b0, b1 = (x0, x1, y0, y1) if wide else (y0, y1, x0, x1)
    half, middle = max((b1 - b0) / 2, brush * 0.3), (b0 + b1) / 2
    n = max(3, math.ceil((a1 - a0) / (brush * 0.52)))                          # times it crosses
    steps = n * 12
    pts = []
    for k in range(steps + 1):
        u = k / steps
        a, b = a0 + (a1 - a0) * u, middle - half * math.cos(math.pi * n * u)
        pts.append((a, b) if wide else (b, a))
    long = list(accumulate((math.dist(p, q) for p, q in pairwise(pts)), initial=0.0))

    def rhythm(u: float) -> float:
        f = max(0.0, min(1.0, u)) * steps
        i = min(steps - 1, int(f))
        return (long[i] + (long[i + 1] - long[i]) * (f - i)) / long[-1]

    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts), rhythm


class _Line:
    """A polyline by fraction of its length."""

    def __init__(self, pts: Sequence[Pt]) -> None:
        self.pts = list(pts)
        self.long = list(accumulate((math.dist(a, b) for a, b in pairwise(self.pts)), initial=0.0))

    def __call__(self, u: float) -> Pt:
        want = max(0.0, min(1.0, u)) * self.long[-1]
        i = max(1, min(len(self.pts) - 1, bisect_left(self.long, want)))
        a, b, d = self.pts[i - 1], self.pts[i], self.long[i] - self.long[i - 1]
        k = (want - self.long[i - 1]) / d if d else 0.0
        return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k


class BigTool:
    """What the four share: they come in, travel, are held and leave. x, y: it is already there when the scene begins; without them it comes from outside.
    size: 1 fits a hand of 1.25; in a hand it takes the size of the hand unless you give one. tilt: where its working end looks, in degrees (0 down, 90 left,
    180 up, -90 right); in a hand the arm decides it. frame: size of the picture. finish: "gouache", "cutout"..."""

    # how the hand takes it: degrees between the fingers and the tool, px from the working point, its fingers, and its fingers just before
    lean, grip, hold, ready = 39.0, 280.0, {"like": "pinch"}, "reach"
    down = True                                                                # in a hand, the side of the thumb is chosen so that it looks down
    tilt0, room, sway = 35.0, 120.0, 0.0022

    def __init__(self, id: str, *, x: float | None = None, y: float | None = None, size: float | None = None, tilt: float | None = None, frame: tuple[float, float] = (1080, 1920), finish: Any = None) -> None:
        if (x is None) != (y is None):
            raise ValueError(f"{id!r}: give x and y, or neither and it comes from outside")
        self.id, self._size, self._tilt, self.frame, self.finish = id, size, tilt, frame, finish
        self.hand: BigHand | None = None
        self.taken: tuple[float, float] = (-math.inf, math.inf)                # while it is in the hand
        self._way: list[tuple[float, float, Callable[[float], Pt] | None, Pt | None, Any]] = []    # start, end, path (None: to or from outside), its end (None: outside), ease
        self._jolts: list[float] = []
        self._lent = False
        if x is not None and y is not None:
            self._way.append((0.0, 0.0, lambda _: (x, y), (x, y), "linear"))

    # -- orders -----------------------------------------------------------------
    @property
    def end(self) -> float:
        """When its last order finishes."""
        return self._way[-1][1] if self._way else 0.0

    def _last(self) -> Pt:
        if not self._way:
            raise ValueError(f"{self.id!r} has not come in yet: give it an order with a place first")
        last = self._way[-1][3]
        if last is None:
            raise ValueError(f"{self.id!r} has already left: use another one, or call `leave` later")
        return last

    def _to(self, p: Pt, at: float | None, dur: float | None = None, ease: Any = "smooth", arc: float = 0.08) -> float:
        """Be at p at the second `at` (None: as soon as it can). Returns when it is there."""
        if not self._way:
            dur = 0.55 if dur is None else dur
            at = dur + 0.1 if at is None else at
            self._way.append((at - dur, at, None, p, ease))
            return at
        a, busy = self._last(), self.end
        far = math.dist(a, p)
        need = 0.0 if far < 2 else min(0.45, 0.14 + far / 2600)
        at = busy + (need if dur is None else dur) if at is None else at
        if at < busy + min(0.08, need) - 1e-6:
            raise ValueError(f"{self.id!r}: it has to be at ({p[0]:.0f}, {p[1]:.0f}) at {at:.2f} s and is busy until {busy:.2f} s; start later, or give the order before a shorter `dur`")
        if far >= 2:
            start = max(busy, at - (need if dur is None else dur))
            bow = arc * far
            nx, ny = (p[1] - a[1]) / far, (a[0] - p[0]) / far
            if ny > 0:
                nx, ny = -nx, -ny                                              # it is lifted, never dragged under
            self._way.append((start, at, lambda u: (a[0] + (p[0] - a[0]) * u + nx * bow * math.sin(math.pi * u), a[1] + (p[1] - a[1]) * u + ny * bow * math.sin(math.pi * u)), p, ease))
        return at

    def _trace(self, d: str, at: float | None, dur: float, ease: Any) -> list[tuple[str, float, float, Any]]:
        """Follow a path, lifting between its strokes. Returns each stroke with its start, its end and its ease."""
        subs = [s for s in flatten(d) if len(s) > 1]
        if not subs:
            raise ValueError(f"{self.id!r}: the path draws nothing")
        lines = [_Line(s) for s in subs]
        t = self._to(subs[0][0], at)
        cost = [max(25.0, x.long[-1]) for x in lines]
        hop = [0.0, *(0.5 * math.dist(a[-1], b[0]) + 12 for a, b in pairwise(subs))]
        rate, out = dur / (sum(cost) + sum(hop)), []
        for s, line, c, h in zip(subs, lines, cost, hop, strict=True):
            if h:
                a, b = self._last(), s[0]
                self._way.append((t, t + h * rate, lambda u, a=a, b=b: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - 22 * math.sin(math.pi * u)), b, "sine_in_out"))
                t += h * rate
            self._way.append((t, t + c * rate, line, s[-1], ease))
            out.append(("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in s), t, t + c * rate, ease))
            t += c * rate
        return out

    def move(self, x: float | None = None, y: float | None = None, at: float | None = None, dur: float = 0.6, ease: Any = "smooth") -> Any:
        """Go to (x, y) from `at`, in the air; the first time it comes from outside. What is left out stays as it was."""
        if not self._way and (x is None or y is None):
            raise ValueError(f"{self.id!r}: the first movement needs x and y")
        last = self._last() if self._way else (0.0, 0.0)
        start = self.end if at is None else at
        self._to((last[0] if x is None else x, last[1] if y is None else y), start + dur, dur, ease)
        return self

    def leave(self, at: float | None = None, dur: float = 0.5) -> Any:
        """Go out, with the hand if it is in one."""
        self._last()
        at = self.end if at is None else at
        if at < self.end - 1e-6:
            raise ValueError(f"{self.id!r}: it cannot leave at {at:.2f} s, it is busy until {self.end:.2f} s")
        self._way.append((at, at + dur, None, None, "in"))
        return self

    # -- state at a moment --------------------------------------------------------
    @property
    def size(self) -> float:
        return self._size if self._size is not None else self.hand.size / 1.25 if self.hand else 1.0

    @property
    def tilt(self) -> float:
        if self._tilt is not None:
            return self._tilt
        return self.hand.angle + self.hand.sign * self.lean if self.hand else self.tilt0

    def _outside(self, p: Pt, t: float) -> Pt:
        held = self.hand if self.hand is not None and self.taken[0] <= t <= self.taken[1] else None
        fx, fy = held.ahead if held else _turned((0, 1), self.tilt)
        room, (w, h), (x, y) = max(self.room * self.size, 175 * held.size if held else 0), self.frame, p
        for _ in range(400):
            if x < -room or y < -room or x > w + room or y > h + room:
                break
            x, y = x - fx * 20, y - fy * 20
        return x, y

    def where(self, t: float) -> Pt:
        """The working point at time t."""
        k = next((k for k in range(len(self._way) - 1, -1, -1) if t >= self._way[k][0]), 0)
        a, b, path, to, ease = self._way[k]
        u = resolve(ease)(max(0.0, min(1.0, (t - a) / (b - a)))) if b > a else 1.0
        if path is not None:
            return path(u)
        p, q = (self._outside(to, a), to) if to is not None else (self._way[k - 1][3], self._outside(self._way[k - 1][3], b))
        return p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u

    def turn(self, t: float) -> float:
        """Its angle at time t: it leans a little with its speed, and shakes when something hits it."""
        a, b = self.where(t - 0.07), self.where(t + 0.07)
        fx, fy = _turned((0, 1), self.tilt)
        across = ((b[0] - a[0]) * fy - (b[1] - a[1]) * fx) / 0.14
        shake = sum(2.6 * math.sin(46 * (t - j)) * math.exp(-11 * (t - j)) for j in self._jolts if 0 <= t - j < 0.6)
        return self.tilt - 7 * math.tanh(across * self.sway / 7) + shake

    def held_at(self, t: float) -> Pt:
        """Where the fingers go."""
        (x, y), (dx, dy) = self.where(t), _turned((0, -self.grip * self.size), self.turn(t))
        return x + dx, y + dy

    # -- drawing ----------------------------------------------------------------
    def _parts(self) -> list[Element]:                                         # pragma: no cover - abstract
        """The thing itself, with its working point in (0, 0) and the rest of it above."""
        raise NotImplementedError

    def under(self, duration: float) -> list[Element]:
        """What it works on, below the thing and the hand."""
        return []

    def body(self, duration: float) -> list[Element]:
        s = Group(f"{self.id}_thing", scale_x=self.size, scale_y=self.size, finish=self.finish, children=self._parts())
        return [Group(f"{self.id}_at", x=Of(lambda t: self.where(t)[0]), y=Of(lambda t: self.where(t)[1]), rotation=Of(self.turn), children=[s])]

    def element(self, duration: float) -> Group:
        """The thing and what it touches, as one Group in the coordinates of the scene. duration: seconds of the scene."""
        if self.hand is not None:
            raise ValueError(f"{self.id!r} is in the hand {self.hand.id!r}, which draws it: add only {self.hand.id}.element(...)")
        if not self._way:
            raise ValueError(f"{self.id!r} never comes in: give it an order")
        return Group(self.id, children=[*self.under(duration), *self.body(duration)])


# ----------------------------------------------------------------------------- pencil
class BigPencil(BigTool):
    """color: the paint of the wood. lead: the line it draws. width: px of that line. grain: a line of graphite; False leaves it clean."""

    def __init__(self, id: str, *, color: str = "#f2b632", lead: str = "#2b3040", width: float = 16, grain: bool = True, **kw: Any) -> None:
        super().__init__(id, **kw)
        self.color, self.lead, self.width, self.grain = color, lead, width, grain
        self._marks: list[Element] = []
        self._rub: list[tuple[float, float, str]] = []                         # while it draws: start, end, colour
        self._box: Extent | None = None

    def draw(self, d: str, at: float | None = None, dur: float | None = None, color: str | None = None, width: float | None = None, ease: Any = "in_out") -> BigPencil:
        """Draw a path of the scene, stroke by stroke; the line begins at `at` and appears under the point. Without `dur`, at the pace of a hand."""
        subs = flatten(d)
        long = sum(math.dist(a, b) for s in subs for a, b in pairwise(s))
        dur = max(0.25, min(2.4, 0.15 + long / 2600 + 0.05 * len(subs))) if dur is None else dur
        n, tint, w = len(self._marks), color or self.lead, width or self.width
        lines = self._trace(d, at, dur, ease)
        for k, (line, a, b, e) in enumerate(lines):
            self._marks.append(Path(f"{self.id}_m{n}_{k}", d=line, fill=None, stroke=tint, stroke_width=w, draw=keys((a, 0), (b, 1, e))))
        self._rub.append((lines[0][1], lines[-1][2], tint))
        pts = [p for s in subs for p in s]
        self._box = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
        return self

    def write(self, text: str, x: float, y: float, size: float = 170, at: float | None = None, dur: float | None = None, align: str = "middle", loose: float = 1.0, seed: int = 1, **kw: Any) -> BigPencil:
        """Write a line by hand, in capitals. y: its middle. size: height of the letters, smaller if the line would not fit in the frame."""
        size = min(size, size * 0.86 * self.frame[0] / max(1.0, written(text, size)))
        d = strokes(text, x, y, size, align, seed, loose)
        return self.draw(d, at, 0.12 * len(text) + 0.25 if dur is None else dur, ease="sine_in_out", **kw)

    def _around(self, what: Element | Extent | None, at: float | None) -> Extent:
        if what is None:
            if self._box is None:
                raise ValueError(f"{self.id!r} has drawn nothing yet: say around what")
            return self._box
        return _boxes([what], self.end if at is None else at, self.id) if isinstance(what, Element) else what

    def underline(self, what: Element | Extent | None = None, at: float | None = None, dur: float | None = None, **kw: Any) -> BigPencil:
        """A line under an element, a box (x0, y0, x1, y1) or, without either, what it has just drawn."""
        x0, _, x1, y1 = self._around(what, at)
        w = x1 - x0
        return self.draw(f"M{x0 - 10} {y1 + 34}C{x0 + w * 0.3} {y1 + 22} {x0 + w * 0.7} {y1 + 24} {x1 + 14} {y1 + 30}C{x0 + w * 0.7} {y1 + 38} {x0 + w * 0.4} {y1 + 44} {x0 + w * 0.22} {y1 + 60}", at, dur, **kw)

    def circle(self, what: Element | Extent | None = None, at: float | None = None, dur: float | None = None, **kw: Any) -> BigPencil:
        """A loop around it, which does not close exactly, as when something is marked by hand."""
        x0, y0, x1, y1 = self._around(what, at)
        cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 * 1.12 + 40, (y1 - y0) / 2 * 1.2 + 44
        if isinstance(what, tuple):                                            # some words of a line have others beside them
            a = (x1 - x0) / 2 + 16
        turn = lambda k: (-2.2 + 6.9 * k / 40, 1 + 0.1 * (k / 40 - 0.5))
        pts = [(cx + a * r * math.cos(q), cy + b * r * math.sin(q)) for q, r in map(turn, range(41))]
        return self.draw("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts), at, dur, **kw)

    def cross(self, what: Element | Extent | None = None, at: float | None = None, dur: float | None = None, **kw: Any) -> BigPencil:
        """Two strokes that cross it out."""
        x0, y0, x1, y1 = self._around(what, at)
        return self.draw(f"M{x0 - 10} {y0 - 14}L{x1 + 10} {y1 + 14}M{x1 + 6} {y0 - 18}L{x0 - 14} {y1 + 16}", at, dur, **kw)

    def arrow(self, a: Pt, b: Pt, at: float | None = None, dur: float | None = None, bend: float = 0.18, **kw: Any) -> BigPencil:
        """An arrow from a to b, curved."""
        long = math.dist(a, b)
        c = ((a[0] + b[0]) / 2 + (b[1] - a[1]) * bend, (a[1] + b[1]) / 2 - (b[0] - a[0]) * bend)
        back, head = math.atan2(c[1] - b[1], c[0] - b[0]), min(90.0, long * 0.3)
        p, q = ((b[0] + head * math.cos(back + s), b[1] + head * math.sin(back + s)) for s in (0.55, -0.55))
        return self.draw(f"M{a[0]} {a[1]}Q{c[0]} {c[1]} {b[0]} {b[1]}M{p[0]} {p[1]}L{b[0]} {b[1]}L{q[0]} {q[1]}", at, dur, **kw)

    def reveal(self, el: Element, at: float | None = None, dur: float | None = None, brush: float = 90, color: str | None = None) -> BigPencil:
        """Any element of yours appears under the scribbling of the pencil, as when a drawing is coloured in."""
        box = _boxes([el], self.end if at is None else at, self.id)
        d, rhythm = scribble(box, brush)
        dur = max(0.5, min(2.6, _Line(flatten(d)[0]).long[-1] / 3600)) if dur is None else dur
        ((line, a, b, _),) = self._trace(d, at, dur, rhythm)
        k = len(self._marks)
        self._marks.append(Group(f"{self.id}_m{k}", children=[el], mask=Path(f"{self.id}_m{k}c", d=line, fill=None, stroke="#ffffff", stroke_width=brush * 1.25, draw=keys((a, 0), (b, 1, rhythm)))))
        self._rub.append((a, b, color or self.lead))
        self._box = box
        return self

    def sheet(self) -> Group:
        """Only what it has drawn, to give it to another tool: `eraser.erase(pencil.sheet())`. The pencil no longer draws it."""
        self._lent = True
        finish = Finish("chalk", edge=1.6, scale=7, grain=0.75, wash=0.25) if self.grain else None
        lines = [m for m in self._marks if isinstance(m, Path)]
        return Group(f"{self.id}_sheet", children=[*(m for m in self._marks if not isinstance(m, Path)), *([Group(f"{self.id}_lines", children=lines, finish=finish)] if lines else [])])

    def under(self, duration: float) -> list[Element]:
        r, dust = random.Random(7), []
        for a, b, tint in self._rub:                                           # specks of lead that jump from the point
            for k in range(min(40, round((b - a) * 16))):
                t = a + (b - a) * (k + r.random()) / max(1, round((b - a) * 16))
                x, y = self.where(t)
                q, v, s = math.radians(r.uniform(-165, -15)), r.uniform(120, 420), r.uniform(3, 7.5) * self.size
                dust.append(Ellipse(f"{self.id}_d{len(dust)}", rx=s, ry=s * 0.7, fill=tint, x=_Throw(t, v * math.cos(q), 3, start=x), y=_Throw(t, v * math.sin(q), 3, g=1500, start=y), opacity=_life(t, r.uniform(0.35, 0.6), 0.4)))
        return [*([] if self._lent else [self.sheet()] if self._marks else []), *([Group(f"{self.id}_dust", children=dust)] if dust else [])]

    def _parts(self) -> list[Element]:
        i, c = self.id, self.color
        lit, dark, wood = colour.light(c, 0.4), colour.shadow(c, 0.3), "#ecc79a"
        return [Path(f"{i}_wood", d="M0 0L-42 -150L42 -150Z", fill=wood), Path(f"{i}_woodd", d="M0 0L42 -150H14Z", fill=colour.shadow(wood, 0.28)),
                Path(f"{i}_lead", d="M0 4Q-5 4 -7 -6L-15 -54Q0 -44 15 -54L7 -6Q5 4 0 4Z", fill=self.lead),
                Path(f"{i}_mid", d="M-42 -146Q-28 -116 -14 -146Q0 -116 14 -146Q28 -116 42 -146V-820H-42Z", fill=c),
                Path(f"{i}_lit", d="M-42 -146Q-28 -116 -14 -146V-820H-42Z", fill=lit), Path(f"{i}_dark", d="M14 -146Q28 -116 42 -146V-820H14Z", fill=dark),
                Path(f"{i}_rub", d="M-40 -880V-930Q-40 -968 0 -968Q40 -968 40 -930V-880Z", fill="#e98a8a"), Path(f"{i}_rubd", d="M14 -880V-966Q40 -960 40 -930V-880Z", fill=colour.shadow("#e98a8a", 0.3)),
                Path(f"{i}_iron", d="M-46 -812H46V-888H-46Z", fill="#cdd3da"), Path(f"{i}_irond", d="M14 -812H46V-888H14Z", fill="#9aa4b1"), Path(f"{i}_ring", d="M-46 -836H46V-846H-46ZM-46 -858H46V-868H-46Z", fill="#8993a1")]


# ----------------------------------------------------------------------------- eraser
class BigEraser(BigTool):
    """color: the rubber. sleeve: its cardboard, or None. label: a short word on it."""

    lean, grip, hold, ready = 24.0, 235.0, {"like": "reach", "index": (-2, 30, 22), "thumb": (46, -22, -16)}, "open"
    tilt0, room, sway = 28.0, 150.0, 0.0016

    def __init__(self, id: str, *, color: str = "#f3a1a4", sleeve: str | None = "#3f6f9a", label: str = "", **kw: Any) -> None:
        super().__init__(id, **kw)
        self.color, self.sleeve, self.label = color, sleeve, label
        self._done: list[Element] = []
        self._rubs: list[tuple[float, float, Sequence[str], float]] = []
        self._area: list[tuple[Element, Extent]] = []

    def erase(self, el: Element, at: float | None = None, dur: float | None = None, words: str | None = None, box: Extent | None = None, ghost: float = 0.0, ink: str | None = None) -> BigEraser:
        """Rub an element out: it goes where the eraser passes, over any background. words: only those of a `Text`.
        box: only that part of it (x0, y0, x1, y1), in the coordinates of the scene.
        ghost: how much of it is still seen, 0 to 0.3. ink: its colour, for the crumbs."""
        when = self.end if at is None else at
        if words is not None:
            x0, y0, x1, y1 = part(el, words, when)
            gap = 0.1 * (y1 - y0)                                              # half a space: what is beside them is not touched
            box = (x0 - gap, y0 - 0.3 * (y1 - y0), x1 + gap, y1 + 0.3 * (y1 - y0))
        area = box or _boxes([el], when, self.id)
        brush = 150 * self.size
        d, rhythm = scribble(area, brush)
        dur = max(0.6, min(2.6, _Line(flatten(d)[0]).long[-1] / 2900)) if dur is None else dur
        ((line, a, b, _),) = self._trace(d, at, dur, rhythm)
        k = len(self._done)
        out: Element = Path(f"{self.id}_h{k}c", d=line, fill=None, stroke="#000000", stroke_width=brush, draw=keys((a, 0), (b, 1, rhythm)), opacity=1 - ghost)
        if box is not None:                                                    # the rubber is wider than the edge of what goes
            x0, y0, x1, y1 = box
            out = Group(f"{self.id}_h{k}b", children=[out], clip=Rect(f"{self.id}_h{k}r", x=(x0 + x1) / 2, y=(y0 + y1) / 2, w=x1 - x0, h=y1 - y0))
        self._done.append(Group(f"{self.id}_h{k}", children=[el], hole=out))
        self._rubs.append((a, b, (self.color, self.color, colour.mix(self.color, ink or _ink(el) or self.color, 0.55)), 1.0))
        return self

    def sheet(self) -> Group:
        """What it has rubbed out, to give it to another tool. The eraser no longer draws it."""
        self._lent = True
        return Group(f"{self.id}_sheet", children=list(self._done))

    def under(self, duration: float) -> list[Element]:
        r, crumbs = random.Random(5), []
        for a, b, tints, _ in self._rubs:
            n = max(10, min(54, round((b - a) * 30)))
            for k in range(n):                                                 # little rolls of rubber that jump out and fall
                t = a + (b - a) * (k + 0.4 + 0.5 * r.random()) / n
                (x, y), q = self.where(t), math.radians(r.uniform(-170, -10))
                v, s, life = r.uniform(180, 760), r.uniform(15, 34) * self.size, r.uniform(0.7, 1.15)
                d = tube([(-s, 0), (0, -s * r.uniform(0.1, 0.7)), (s, r.uniform(-0.3, 0.4) * s)], (s * 0.3, s * 0.62, s * 0.26))
                crumbs.append(Path(f"{self.id}_c{len(crumbs)}", d=d, fill=tints[k % len(tints)], x=_Throw(t, v * math.cos(q), 1.6, start=x + r.uniform(-50, 50)), y=_Throw(t, v * math.sin(q), 1.6, g=2300, start=y + r.uniform(0, 40)),
                                   rotation=keys((0, r.uniform(0, 360)), (max(t, 0.001), r.uniform(0, 360)), (t + life, r.uniform(-500, 700), "linear")), opacity=_life(t, life, 0.25)))
        return [*([] if self._lent else self._done), *([Group(f"{self.id}_crumbs", children=crumbs)] if crumbs else [])]

    def _parts(self) -> list[Element]:
        i, c = self.id, self.color
        out: list[Element] = [Path(f"{i}_base", d=soft([(-84, 26, 34), (62, 48, 40), (84, 4, 30), (84, -400, 26), (-84, -400, 26)]), fill=c),
                              Path(f"{i}_dark", d=soft([(34, 44, 8), (62, 48, 40), (84, 4, 30), (84, -400, 26), (34, -400, 2)]), fill=colour.shadow(c, 0.26)),
                              Path(f"{i}_worn", d=soft([(-82, 24, 30), (62, 48, 38), (80, 8, 16), (20, 14, 30), (-78, 2, 10)]), fill=colour.mix(colour.shadow(c, 0.45), "#6b6f7c", 0.25))]
        if self.sleeve:
            s, d = self.sleeve, colour.shadow(self.sleeve, 0.32)
            out += [Path(f"{i}_slv", d="M-90 -118H90V-372H-90Z", fill=s), Path(f"{i}_slvb", d="M-90 -146H90V-176H-90ZM-90 -340H90V-352H-90Z", fill="#f5efe2"), Path(f"{i}_slvd", d="M34 -118H90V-372H34Z", fill=d, opacity=0.6)]
        if self.label:
            out.append(Text(f"{i}_label", text=self.label, x=-24, y=-256, rotation=-90, size=54, fill="#f5efe2", weight=900))
        return out


def _ink(el: Element) -> str | None:
    """The first flat colour of a drawing."""
    return next((p for e in el.iter() for p in (e.fill, e.stroke) if isinstance(p, str) and p.startswith("#")), None)


# ----------------------------------------------------------------------------- magnet
class _Stuck:
    """Something that the magnet moves."""

    def __init__(self, el: Element, box: Extent, at: float, dur: float, offset: Pt, turn: float) -> None:
        self.el, self.at, self.dur, self.offset, self.turn = el, at, dur, offset, turn
        self.c = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
        self.half = ((box[2] - box[0]) / 2, (box[3] - box[1]) / 2)
        self.loose: tuple[float, float | None] | None = None
        self.away: tuple[Pt, float] | None = None


class BigMagnet(BigTool):
    """color: the paint of the horseshoe. tips: its poles. field: colour of the lines in the air while it pulls (default, a light tone of its paint), or None."""

    lean, grip, hold, ready = 0.0, 440.0, {"like": "grip", "thumb": (48, -30, -26)}, "spread"
    tilt0, room, sway = 0.0, 230.0, 0.004

    def __init__(self, id: str, *, color: str = "#d9463d", tips: str = "#dfe4ea", field: str | None = "auto", **kw: Any) -> None:
        super().__init__(id, **kw)
        self.color, self.tips, self.field = color, tips, colour.light(color, 0.5) if field == "auto" else field
        self._things: list[_Stuck] = []
        self._on: list[tuple[float, float]] = []

    def _new(self, els: Sequence[Element], at: float | None, what: str) -> float:
        self._last()
        at = self.end if at is None else at
        if not els:
            raise ValueError(f"{self.id!r}: say what it has to {what}")
        if again := [e.id for e in els if any(e is s.el for s in self._things)]:
            raise ValueError(f"{self.id!r} already moves {again[0]!r}: use another magnet for the second time")
        return at

    def pull(self, *els: Element, at: float | None = None, dur: float = 0.5, stagger: float = 0.05) -> BigMagnet:
        """The elements tremble, fly to the poles from `at` and stay on them wherever it goes, the nearest first. The magnet has to be there already (`move`)."""
        at = self._new(els, at, "attract")
        held = [s for s in self._things if s.loose is None and s.away is None]
        spots = [(e, _boxes([e], at, self.id)) for e in els]
        x, y = self.where(at)
        spots.sort(key=lambda s: math.dist((x, y), ((s[1][0] + s[1][2]) / 2, (s[1][1] + s[1][3]) / 2)))
        f, r = _turned((0, 1), self.tilt), random.Random(len(self._things) + 3)
        side, depth, row = (-f[1], f[0]), max([0.0, *(0.9 * 2 * (abs(f[0]) * s.half[0] + abs(f[1]) * s.half[1]) for s in held)]), 1 if len(els) == 1 else 2 if len(els) < 5 else 4
        for a in range(0, len(spots), row):                                    # rows of things in front of the poles
            line = spots[a:a + row]
            deep = [abs(f[0]) * (b[2] - b[0]) / 2 + abs(f[1]) * (b[3] - b[1]) / 2 for _, b in line]
            wide = [abs(side[0]) * (b[2] - b[0]) / 2 + abs(side[1]) * (b[3] - b[1]) / 2 for _, b in line]
            along = -sum(wide)
            for k, (e, b) in enumerate(line):
                along += wide[k]
                out = depth + deep[k] - 14 * self.size
                s = _Stuck(e, b, at + (a + k) * stagger, dur, (f[0] * out + side[0] * along, f[1] * out + side[1] * along), 0.0 if len(els) == 1 else r.uniform(-13, 13))
                along += wide[k]
                self._things.append(s)
                self._jolts.append(s.at + dur)
            depth += max(deep) * 1.9
        last = at + (len(els) - 1) * stagger + dur
        self._on.append((at - 0.3, last))
        return self._wait(last)

    def _wait(self, until: float) -> BigMagnet:
        """Stay where it is, so that the next order begins afterwards; unless an order given later says its own second."""
        p = self._last()
        if until > self.end:
            self._way.append((self.end, until, lambda _: p, p, "linear"))
        return self

    def push(self, *els: Element, at: float | None = None, power: float = 1.0) -> BigMagnet:
        """The same poles face to face: the elements are thrown away from it, out of the frame."""
        at = self._new(els, at, "repel")
        x, y = self.where(at)
        for k, e in enumerate(els):
            s = _Stuck(e, _boxes([e], at, self.id), at, 0.0, (0, 0), 0.0)
            dx, dy = s.c[0] - x, s.c[1] - y
            n = math.hypot(dx, dy) or 1.0
            s.away = ((dx / n * 5200 * power, dy / n * 5200 * power), (90 if k % 2 else -90) * power)
            self._things.append(s)
        self._jolts.append(at)
        self._on.append((at - 0.3, at + 0.35))
        return self._wait(at + 0.35)

    def drop(self, at: float | None = None, fall: float | None = None) -> BigMagnet:
        """Let go of everything: it falls out of the frame, or `fall` px, where it bounces once."""
        at = self.end if at is None else at
        held = [s for s in self._things if s.loose is None and s.away is None]
        if not held:
            raise ValueError(f"{self.id!r}: there is nothing on the poles to drop; `pull` comes first")
        if at < max(s.at + s.dur for s in held):
            raise ValueError(f"{self.id!r}: at {at:.2f} s something is still flying to it; drop it after {max(s.at + s.dur for s in held):.2f} s")
        for s in held:
            s.loose = (at, fall)
        self._jolts.append(at)
        return self._wait(at + 0.2)

    def _spot(self, s: _Stuck, t: float) -> tuple[float, float, float]:
        """On the poles."""
        lean = self.turn(t) - self.tilt
        (x, y), (dx, dy) = self.where(t), _turned(s.offset, lean)
        return x + dx, y + dy, s.turn + lean

    def _placed(self, s: _Stuck, t: float) -> tuple[float, float, float]:
        if t < s.at:
            k = max(0.0, 1 - (s.at - t) / 0.28)                                # it feels the pull before it goes
            return s.c[0] + 5 * k * math.sin(t * 95), s.c[1] + 4 * k * math.cos(t * 83), 1.6 * k * math.sin(t * 71)
        if s.away is not None:
            (ax, ay), spin = s.away
            q = t - s.at
            return s.c[0] + ax * q * q / 2, s.c[1] + ay * q * q / 2, spin * q * min(1.0, q * 3)
        if s.loose is not None and t > s.loose[0]:
            (x, y, turn), q, fall = self._spot(s, s.loose[0]), t - s.loose[0], s.loose[1]
            if fall is None:
                return x, y + 2600 * q * q, turn + 40 * q * (1 if s.turn >= 0 else -1)
            down = math.sqrt(2 * max(1.0, fall) / 5200)
            if q < down:
                return x, y + 2600 * q * q, turn * (1 - q / down)
            up = (q - down) / (down * 0.7)
            return x, y + fall - (fall * 0.48 * up * (1 - up) if up < 1 else 0), 0.0
        x, y, turn = self._spot(s, t)
        u = (t - s.at) / s.dur
        if u < 1:
            v = u ** 2.6                                                       # the nearer, the faster
            return s.c[0] + (x - s.c[0]) * v, s.c[1] + (y - s.c[1]) * v, turn * v
        q = t - s.at - s.dur
        k = 9 * math.sin(60 * q) * math.exp(-14 * q)
        f = _turned((0, 1), self.tilt)
        return x + f[0] * k, y + f[1] * k, turn

    def under(self, duration: float) -> list[Element]:
        air = self._lines()
        field = [Group(f"{self.id}_air", x=Of(lambda t: self.where(t)[0]), y=Of(lambda t: self.where(t)[1]), rotation=Of(self.turn), children=[Group(f"{self.id}_airs", scale_x=self.size, scale_y=self.size, children=air)])] if air else []
        return field + [Group(f"{self.id}_t{k}", x=Of(lambda t, s=s: self._placed(s, t)[0]), y=Of(lambda t, s=s: self._placed(s, t)[1]), rotation=Of(lambda t, s=s: self._placed(s, t)[2]),
                      children=[Group(f"{self.id}_t{k}o", x=-s.c[0], y=-s.c[1], children=[s.el])]) for k, s in enumerate(self._things)]

    def _lines(self) -> list[Element]:
        """Arcs from pole to pole that go in towards the magnet."""
        if not self.field or not self._on:
            return []
        on = lambda t: max(min(1.0, max(0.0, (t - a) / 0.15)) * min(1.0, max(0.0, (b - t) / 0.2)) for a, b in self._on)
        out: list[Element] = []
        for k in range(3):
            phase = lambda t, k=k: 1 - (t * 1.9 + k / 3) % 1.0
            grow = Of(lambda t, phase=phase: 0.5 + 0.95 * phase(t))
            out.append(Path(f"{self.id}_f{k}", d="M-128 26C-150 250 150 250 128 26", fill=None, stroke=self.field, stroke_width=15, scale_x=grow, scale_y=grow, opacity=Of(lambda t, phase=phase: on(t) * math.sin(math.pi * phase(t)))))
        return out

    def _parts(self) -> list[Element]:
        i, c = self.id, self.color
        horse = "M-190 0V-270A190 190 0 0 1 190 -270V0H76V-270A76 76 0 0 0 -76 -270V0Z"
        return [Path(f"{i}_base", d=horse, fill=c), Path(f"{i}_lit", d="M-190 -92V-270A190 190 0 0 1 0 -460V-428A158 158 0 0 0 -158 -270V-92Z", fill=colour.light(c, 0.34)),
                Path(f"{i}_dark", d="M190 -92V-270A190 190 0 0 0 134 -404L112 -382A158 158 0 0 1 152 -270V-92ZM-76 -92V-270A76 76 0 0 1 -30 -340L-44 -366A106 106 0 0 0 -106 -270V-92Z", fill=colour.shadow(c, 0.32)),
                Path(f"{i}_tips", d="M-190 0V-94H-76V0ZM76 0V-94H190V0Z", fill=self.tips), Path(f"{i}_tipsd", d="M-106 0V-94H-76V0ZM152 0V-94H190V0Z", fill=colour.shadow(self.tips, 0.28))]


# ----------------------------------------------------------------------------- magnifying glass
def _copy(el: Element, mark: str) -> Element:
    """The same drawing with other ids."""
    el = copy.deepcopy(el)
    for e in el.iter():
        e.id = f"{mark}{e.id}"
    return el


class BigLens(BigTool):
    """over: what it is held over, seen normally outside and `zoom` times larger in the glass. inside: seen only in the glass (what was hidden). outside: only out of it.
    paper: colour of the background, which the glass shows behind them. r: radius of the glass. zoom may change with time (`keys`). rim, handle: colours."""

    lean, grip, hold, down = 39.0, 505.0, {"like": "pinch"}, False
    tilt0, room, sway = 140.0, 330.0, 0.0012

    def __init__(self, id: str, *over: Element, inside: Sequence[Element] = (), outside: Sequence[Element] = (), zoom: Any = 1.8, paper: str = "#ffffff", r: float = 250, rim: str = "#e3a83b", handle: str = "#7a3f35", **kw: Any) -> None:
        super().__init__(id, **kw)
        self.over, self.inside, self.outside, self.zoom, self.paper, self.r, self.rim, self.handle = list(over), list(inside), list(outside), zoom, paper, r, rim, handle
        if not (over or self.inside):
            raise ValueError(f"{id!r}: a glass needs something to look at: BigLens({id!r}, element, ...)")

    def look(self, el: Element | Extent | None = None, at: float | None = None, dur: float | None = None) -> BigLens:
        """Pass over an element, a box, or all that it is held over, along its longest side, from `at`."""
        x0, y0, x1, y1 = el if isinstance(el, tuple) else _boxes([el] if el is not None else (self.over or self.inside), self.end if at is None else at, self.id)
        cx, cy, k = (x0 + x1) / 2, (y0 + y1) / 2, 0.4 * self.r * self.size
        if x1 - x0 >= y1 - y0:
            a, b = (min(cx, x0 + k), cy), (max(cx, x1 - k), cy)
        else:
            a, b = (cx, min(cy, y0 + k)), (cx, max(cy, y1 - k))
        self._to(a, at)
        if (far := math.dist(a, b)) > 4:
            self.move(*b, dur=max(0.5, min(2.6, far / 480)) if dur is None else dur, ease="sine_in_out")
        return self

    def under(self, duration: float) -> list[Element]:
        return [*self.over, *self.outside]

    def _zoom(self, t: float) -> float:
        return self.zoom.value(t) if hasattr(self.zoom, "value") else float(self.zoom)

    def body(self, duration: float) -> list[Element]:
        i, r = self.id, self.r * self.size
        x, y = Of(lambda t: self.where(t)[0]), Of(lambda t: self.where(t)[1])
        seen = Group(f"{i}_seen", x=Of(lambda t: -self._zoom(t) * self.where(t)[0]), y=Of(lambda t: -self._zoom(t) * self.where(t)[1]), children=[*(_copy(e, f"{i}_z_") for e in self.over), *self.inside]).scale(Of(self._zoom))
        glare = Path(f"{i}_glare", d=_arc(r * 0.8, 200, 258) + _arc(r * 0.8, 270, 282), fill=None, stroke="#ffffff", stroke_width=r * 0.075, opacity=0.75)
        glass = Group(f"{i}_glass", x=x, y=y, clip=Ellipse(f"{i}_cut", rx=r + 4), children=[Ellipse(f"{i}_paper", rx=r + 6, fill=self.paper), seen, Ellipse(f"{i}_tint", rx=r + 6, fill="#6fa8dc", opacity=0.13),
                      Path(f"{i}_shade", d=f"M{-r - 9:.1f} 0A{r + 9:.1f} {r + 9:.1f} 0 1 1 {r + 9:.1f} 0A{r + 9:.1f} {r + 9:.1f} 0 1 1 {-r - 9:.1f} 0ZM{-r + 6:.1f} 12A{r:.1f} {r:.1f} 0 1 1 {r + 6:.1f} 12A{r:.1f} {r:.1f} 0 1 1 {-r + 6:.1f} 12Z", rule="evenodd", fill="#1b2340", opacity=0.16), glare])
        return [glass, *super().body(duration)]

    def _parts(self) -> list[Element]:
        i, r, w = self.id, self.r, 38
        far, near, h = r + 26, r + 78, self.handle
        self.grip = r + 255
        iron = colour.shadow(self.rim, 0.3)
        return [Path(f"{i}_neck", d=f"M-24 {-far + 18}H24V{-near - 10}H-24Z", fill=iron), Ellipse(f"{i}_rim", rx=r + w / 2 - 3, fill=None, stroke=self.rim, stroke_width=w),
                Path(f"{i}_rimd", d=_arc(r + w - 9, -80, 100), fill=None, stroke=iron, stroke_width=13, cap="butt"),
                Path(f"{i}_han", d=soft([(-33, -near, 12), (33, -near, 12), (45, -near - 420, 40), (-45, -near - 420, 40)]), fill=h), Path(f"{i}_hanl", d=soft([(-33, -near, 12), (-14, -near, 2), (-18, -near - 420, 2), (-45, -near - 420, 40)]), fill=colour.light(h, 0.25)),
                Path(f"{i}_hand", d=soft([(14, -near, 2), (33, -near, 12), (45, -near - 420, 40), (18, -near - 420, 2)]), fill=colour.shadow(h, 0.35)),
                Path(f"{i}_band", d=soft([(-39, -near + 14, 6), (39, -near + 14, 6), (39, -near - 30, 6), (-39, -near - 30, 6)]), fill=self.rim), Path(f"{i}_bandd", d=f"M14 {-near + 14}H37V{-near - 30}H14Z", fill=iron)]


def _arc(r: float, a: float, b: float) -> str:
    """A piece of circle, in degrees clockwise from the right."""
    p, q = ((r * math.cos(math.radians(v)), r * math.sin(math.radians(v))) for v in (a, b))
    return f"M{p[0]:.1f} {p[1]:.1f}A{r:.1f} {r:.1f} 0 {int(b - a > 180)} 1 {q[0]:.1f} {q[1]:.1f}"
