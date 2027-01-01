"""Elastic motion: things with weight, rubber and character, whatever they look like. You say where and when they arrive; the rest comes by itself.

    from vectorframes.elastic import Pose, Shifter, Stop, bouncy_text, eyes, hose, perform, springy, tail
    hero = perform(ball, Stop(0.6, 540, 900), Stop(1.4, 820, 500, arc=300), feel="jolly")     # it gathers, stretches along its arc, lands on the word and wobbles

`at` is always the second of the blow, the one that goes on the word: what prepares it happens before. `feel` is its temper (`FEELS`, or `Feel(...)` of yours).
No style is imposed: it works on a text, a logo, a photograph or a square. Ready entrances and accents for one thing are in `moves`; here are the things that travel, hang, change shape and carry others.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from itertools import pairwise
from typing import Any

from vectorframes.animation import Anim, Fn
from vectorframes.colour import colours
from vectorframes.elements import Element, Ellipse, Group, Outline, Path
from vectorframes.kinetic import Hit, heard
from vectorframes.motion import SplitText, spread
from vectorframes.pathmath import _area, _closed, _resample, flatten

Point = tuple[float, float]
TAU = 2 * math.pi
STEP = 1 / 240


# ----------------------------------------------------------------------------- temper
@dataclass(frozen=True)
class Feel:
    """How something moves. Everything is relative: 0 is a machine, 1 is a lot."""

    gather: float = 0.5                                    # anticipation: how far back it goes before it leaves
    soft: float = 0.35                                     # squash and stretch: 0.35 = 35 % longer at full speed, shorter in the blow
    over: float = 0.5                                      # how far it goes past its place
    wobble: float = 3.2                                    # times per second that it trembles when it arrives
    calm: float = 6.0                                      # how soon the trembling dies
    pace: float = 1.0                                      # length of its flights


FEELS: dict[str, Feel] = {
    "jolly": Feel(),                                                                         # cheerful: the default
    "rubber": Feel(0.7, 0.6, 0.8, 3.0, 4.2, 1.05),                                           # an old cartoon: all of it stretches
    "jelly": Feel(0.35, 0.42, 0.45, 4.2, 3.2, 1.1),                                          # soft, and it goes on trembling
    "heavy": Feel(0.6, 0.22, 0.12, 2.2, 7.0, 1.35),                                          # an elephant: it takes time to leave and nothing moves it afterwards
    "nervous": Feel(0.3, 0.3, 0.6, 7.0, 7.5, 0.7),                                           # an insect
    "lazy": Feel(0.25, 0.25, 0.3, 1.6, 3.0, 1.6),                                            # Sunday
    "crisp": Feel(0.2, 0.14, 0.18, 4.0, 11.0, 0.8),                                          # elegant: a logo, a figure, a serious subject
}


def feeling(feel: str | Feel) -> Feel:
    if isinstance(feel, Feel):
        return feel
    if feel not in FEELS:
        raise ValueError(f"feel {feel!r}: use {', '.join(FEELS)}, or a Feel(...)")
    return FEELS[feel]


def _ring(s: float, f: Feel) -> float:
    return math.exp(-f.calm * s) * math.sin(TAU * f.wobble * s) if s > 0 else 0.0


# ----------------------------------------------------------------------------- follow through
class springy(Anim):  # used as a function: springy(x)
    """What is tied with rubber to an animation: it arrives late, goes past and comes back. For ears, antennas, labels, shadows, a camera that follows.

    freq: how hard the rubber is (1.5 loose, 3 normal, 6 tight). damp: 0.1 goes on and on, 0.35 alive, 1 without a bounce."""

    def __init__(self, lead: Anim | float, freq: float = 3.0, damp: float = 0.35) -> None:
        super().__init__([])
        if freq <= 0 or damp < 0:
            raise ValueError("springy needs freq above 0 and damp of 0 or more")
        self.lead, self.w, self.damp = lead if isinstance(lead, Anim) else Fn(lambda t: lead), TAU * freq, damp
        self._at = [self.lead.value(0.0)]
        self._v = 0.0

    def value(self, t: float) -> float:
        i = max(0.0, t) / STEP
        k = int(i)
        while len(self._at) < k + 2:                                           # one step after another, kept: every frame sees the same
            x, n = self._at[-1], len(self._at)
            self._v += (self.w * self.w * (self.lead.value(n * STEP) - x) - 2 * self.damp * self.w * self._v) * STEP
            self._at.append(x + self._v * STEP)
        return self._at[k] + (self._at[k + 1] - self._at[k]) * (i - k)


# ----------------------------------------------------------------------------- travelling
@dataclass
class Stop:
    """A place where it arrives. at: the second of the landing. arc: px that the flight rises over the straight line (negative: under it). dur: of the flight (by its distance if it is not said).
    turn: degrees that it turns on the way (360: a somersault). size: how big it is there. sound: a kind of `kinetic_sound.KINDS`, or None."""

    at: float
    x: float
    y: float
    arc: float | None = None
    dur: float | None = None
    turn: float = 0.0
    size: float = 1.0
    sound: str | None = "thump"


class _Route:
    """Where a traveller is, and how it is deformed: everything of `perform`, as functions of the time."""

    def __init__(self, stops: Sequence[Stop], feel: Feel) -> None:
        if not stops:
            raise ValueError("perform needs at least one Stop")
        self.stops, self.f = sorted(stops, key=lambda s: s.at), feel
        self.legs: list[tuple[float, float, float, float]] = [(-1.0, 0.0, 0.0, 0.0)]                      # of each stop: it gathers, leaves, arrives, rise
        for a, b in zip(self.stops, self.stops[1:], strict=False):
            far = math.dist((a.x, a.y), (b.x, b.y))
            room = b.at - a.at
            if room <= 0.1:
                raise ValueError(f"from {a.at:g} s to {b.at:g} s there is no time to travel: leave more than 0.1 s between two stops")
            dur = min(room * 0.8, b.dur if b.dur is not None else feel.pace * (0.2 + far / 4200))
            gather = min(room - dur, feel.pace * (0.1 + 0.14 * feel.gather))
            self.legs.append((b.at - dur - gather, b.at - dur, b.at, b.arc if b.arc is not None else min(260.0, far * 0.22)))

    def _leg(self, t: float) -> int:
        """The stop that it comes from, or is at."""
        k = 0
        while k + 1 < len(self.stops) and t >= self.legs[k + 1][0]:
            k += 1
        return k

    def _flight(self, k: int, u: float) -> Point:
        a, b, rise = self.stops[k - 1], self.stops[k], self.legs[k][3]
        v = u * u * (2.2 - 1.2 * u)                                            # slow in, and it arrives with speed: the blow needs it
        return a.x + (b.x - a.x) * v, a.y + (b.y - a.y) * v - rise * 4 * v * (1 - v)

    def heading(self, k: int, u: float) -> Point:
        p, q = self._flight(k, max(0.0, u - 0.02)), self._flight(k, min(1.0, u + 0.02))
        d = math.dist(p, q) or 1.0
        return (q[0] - p[0]) / d, (q[1] - p[1]) / d

    def push(self, k: int, u: float) -> Point:
        """Against what it flattens: the floor when it goes up or comes down, the air in front otherwise."""
        h = self.heading(k, u)
        return (0.0, math.copysign(1.0, h[1])) if abs(h[1]) > 0.35 else h

    def _settle(self, k: int, t: float) -> tuple[float, float, float, Point]:
        """After stop k: offset, squash and its direction."""
        if k == 0:
            return 0.0, 0.0, 0.0, (0.0, 1.0)
        s, h, way = t - self.legs[k][2], self.push(k, 1.0), self.heading(k, 1.0)          # it flattens against the floor, and goes on along its way
        far = min(1.0, math.dist((self.stops[k - 1].x, self.stops[k - 1].y), (self.stops[k].x, self.stops[k].y)) / 420)
        go = 62 * self.f.over * far * _ring(s, self.f)
        sink = -self.f.soft * 1.1 * far * math.exp(-self.f.calm * s) * math.cos(TAU * self.f.wobble * s) * min(1.0, s / 0.035) if s > 0 else 0.0
        return way[0] * go, way[1] * go, sink, h

    def at(self, t: float) -> tuple[float, float, float, Point, float, float]:
        """x, y, stretch along its direction, direction, turn, size."""
        k = self._leg(t)
        if k and t < self.legs[k][2]:
            gather, go, end, _ = self.legs[k]
            a, b = self.stops[k - 1], self.stops[k]
            turned = sum(s.turn for s in self.stops[1:k])
            ox, oy, sink, h0 = self._settle(k - 1, t)                          # what is left of the last trembling
            if t < go:
                u = (t - gather) / max(1e-6, go - gather)
                h, pull = self.push(k, 0.06), math.sin(math.pi / 2 * min(1.0, u * 1.25)) ** 2
                back = 90 * self.f.gather * min(1.0, math.dist((a.x, a.y), (b.x, b.y)) / 300) * pull
                keep = 1 - pull
                return a.x + ox * keep - h[0] * back, a.y + oy * keep - h[1] * back * 0.35, sink * keep - self.f.soft * self.f.gather * pull, h if pull > 0.25 else h0, turned - 10 * self.f.gather * pull * (1 if b.turn >= 0 else -1) * (b.turn != 0), a.size
            u = (t - go) / (end - go)
            x, y = self._flight(k, u)
            h, left = self.heading(k, u), max(0.0, 1 - u / 0.22)               # the spring of the preparation is let go
            h1 = self.heading(k, 0.06)
            back = 90 * self.f.gather * min(1.0, math.dist((a.x, a.y), (b.x, b.y)) / 300) * left ** 2
            fast = min(1.0, math.dist(self._flight(k, max(0.0, u - 0.02)), self._flight(k, min(1.0, u + 0.02))) / 0.04 / (end - go) / 2600)
            long = self.f.soft * 1.5 * fast * (1 - left) - self.f.soft * self.f.gather * left ** 2
            smooth = u * u * (3 - 2 * u)
            h = self.push(k, 0.06) if long < 0 else h                          # the axis changes when it has no deformation: no jump
            return x - h1[0] * back, y - h1[1] * back * 0.35, long, h, turned + b.turn * smooth, a.size + (b.size - a.size) * smooth
        s = self.stops[k]
        ox, oy, sink, h = self._settle(k, t)
        return s.x + ox, s.y + oy, sink, h, sum(q.turn for q in self.stops[1:k + 1]), s.size


def perform(e: Element, *stops: Stop, feel: str | Feel = "jolly", id: str | None = None, lag: float = 0.0) -> Group:
    """The element travels from stop to stop: it gathers strength backwards, flies in an arc and stretches along it, lands at `at`, flattens against where it was going, goes past and trembles.

    Draw it around (0, 0); if it stands on the floor, with its feet at (0, 0), so that it flattens against the ground. The first stop is where it is at the beginning (put it outside the frame for an entrance).
    `lag`: seconds late, for what accompanies it. Other things can hang from it: `carried(hero)` gives its place as two animations."""
    f = feeling(feel)
    route = _Route([replace(s, at=s.at + lag) for s in stops], f)
    seen: dict[float, tuple] = {}

    def now(t: float) -> tuple:
        if t not in seen:
            if len(seen) > 4000:
                seen.clear()
            seen[t] = route.at(t)
        return seen[t]

    angle = lambda t: math.degrees(math.atan2(now(t)[3][1], now(t)[3][0]))
    wide = lambda t: max(0.3, 1 + now(t)[2])
    name = id or f"{e.id}_go"
    inner = Group(f"{name}i", rotation=Fn(lambda t: now(t)[4] - angle(t)), scale_x=Fn(lambda t: now(t)[5]), scale_y=Fn(lambda t: now(t)[5]), children=[e])
    out = Group(name, x=Fn(lambda t: now(t)[0]), y=Fn(lambda t: now(t)[1]), rotation=Fn(angle),
                children=[Group(f"{name}s", scale_x=Fn(wide), scale_y=Fn(lambda t: wide(t) ** -0.8), children=[inner])])
    for s, (_, go, _, _) in zip(route.stops[1:], route.legs[1:], strict=True):
        if s.sound:
            way = route.heading(route.stops.index(s), 0.5)[0]
            heard(out, Hit(s.at, s.sound, min(1080.0, max(0.0, s.x)), 0.9), Hit((go + s.at) / 2, "rush", min(1080.0, max(0.0, s.x)), 0.3, s.at - go, way))
    return out


def groove(e: Element, beats: Sequence[float], *, x: float = 540, y: float = 1500, much: float = 1.0, swing: float = 1.0, feel: str | Feel = "jolly", id: str | None = None) -> Group:
    """A body that has the song inside: on each of `beats` it sinks over its feet, springs back taller than it is and leans to the other side; between them it breathes. For any figure that is already in its place:
    groove(ana.element(3), [0.4, 0.8, 1.2], x=540, y=1500), with (x, y) the point of the floor where it stands. much: the squash. swing: the leaning."""
    f = feeling(feel)
    beats = sorted(beats)

    def tall(t: float) -> float:
        before = max((math.exp(-((b - 0.05 - t) / 0.035) ** 2) for b in beats if 0 < b - t < 0.2), default=0.0)                  # it gathers just before
        return 1 + much * (0.06 * f.gather * before - sum(0.16 * f.soft * math.exp(-f.calm * 0.9 * (t - b)) * math.cos(TAU * f.wobble * 0.8 * (t - b)) for b in beats if 0 <= t - b < 1) + 0.008 * math.sin(TAU * 0.45 * t))

    side = springy(Fn(lambda t: (-1) ** sum(b <= t for b in beats) * 3.2 * swing if beats and t >= beats[0] else 0.0), 2.2, 0.35)
    name = id or f"{e.id}_gr"
    out = Group(name, x=x, y=y, rotation=side, scale_y=Fn(tall), scale_x=Fn(lambda t: tall(t) ** -0.8), children=[Group(f"{name}i", x=-x, y=-y, children=[e])])
    out.beaten = beats
    return out


def carried(traveller: Element, dx: float = 0.0, dy: float = 0.0) -> tuple[Anim, Anim]:
    """Where something that `perform` moves is, for what goes with it: x, y = carried(hero, 0, -120); label.x, label.y = springy(x), springy(y)."""
    val = lambda v, t: v.value(t) if isinstance(v, Anim) else float(v)
    return Fn(lambda t: val(traveller.x, t) + dx), Fn(lambda t: val(traveller.y, t) + dy)


# ----------------------------------------------------------------------------- limbs and tails
def _value(v: Any, t: float) -> float:
    return v.value(t) if isinstance(v, Anim) else float(v)


def _ribbon(ps: Sequence[Point], widths: Sequence[float]) -> str:
    """A limb as a closed outline, with round ends, through the points."""
    left, right, n = [], [], len(ps)
    for i, (x, y) in enumerate(ps):
        (ax, ay), (bx, by) = ps[max(0, i - 1)], ps[min(n - 1, i + 1)]
        d = math.hypot(bx - ax, by - ay) or 1.0
        nx, ny, w = -(by - ay) / d, (bx - ax) / d, widths[i] / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    put = lambda p: f"{p[0]:.1f} {p[1]:.1f}"
    a, b = max(0.1, widths[-1] / 2), max(0.1, widths[0] / 2)
    return "M" + "L".join(map(put, left)) + f"A{a:.1f} {a:.1f} 0 0 0 {put(right[-1])}L" + "L".join(map(put, reversed(right[:-1]))) + f"A{b:.1f} {b:.1f} 0 0 0 {put(left[0])}Z"


def hose(id: str, a: Sequence[Any], b: Sequence[Any], *, length: float = 300, width: float = 34, color: Any = "#16131f", bow: float = 1.0, loose: float = 2.6, end: Element | None = None) -> Group:
    """An arm or a leg without bones, of the cartoons of the thirties: a tube of rubber between two points (x, y; numbers or animations). When they come closer it bows, when they part it stretches and gets thinner, and its belly arrives late.

    bow: to which side it bends and how much (-1 the other side). loose: how late the belly is (1.5 very, 5 hardly). end: a hand or a foot, drawn around (0, 0) pointing to the right: it follows the end of the tube."""
    def belly(t: float) -> Point:
        ax, ay, bx, by = (_value(v, t) for v in (*a, *b))
        d = math.hypot(bx - ax, by - ay)
        sag = math.sqrt(max(0.0, length * length - d * d)) * 0.62 * bow
        nx, ny = (-(by - ay) / d, (bx - ax) / d) if d > 1e-6 else (0.0, 1.0)
        return (ax + bx) / 2 + nx * sag, (ay + by) / 2 + ny * sag

    mx, my = springy(Fn(lambda t: belly(t)[0]), loose, 0.3), springy(Fn(lambda t: belly(t)[1]), loose, 0.3)

    def line(t: float) -> list[Point]:
        ax, ay, bx, by = (_value(v, t) for v in (*a, *b))
        cx, cy = 2 * mx.value(t) - (ax + bx) / 2, 2 * my.value(t) - (ay + by) / 2
        return [((1 - u) ** 2 * ax + 2 * u * (1 - u) * cx + u * u * bx, (1 - u) ** 2 * ay + 2 * u * (1 - u) * cy + u * u * by) for u in (i / 14 for i in range(15))]

    def draw(t: float) -> str:
        ps = line(t)
        long = sum(math.dist(p, q) for p, q in pairwise(ps))
        return _ribbon(ps, [width * max(0.45, min(1.15, math.sqrt(length / max(1.0, long))))] * len(ps))

    g = Group(id, children=[Path(f"{id}_t", d=Outline(draw), fill=color)])
    if end is not None:
        def tip(t: float) -> float:
            ps = line(t)
            return math.degrees(math.atan2(ps[-1][1] - ps[-3][1], ps[-1][0] - ps[-3][0]))

        g.add(Group(f"{id}_e", x=Fn(lambda t: _value(b[0], t)), y=Fn(lambda t: _value(b[1], t)), rotation=Fn(tip), children=[end]))
    return g


def tail(id: str, root: Sequence[Any], *, length: float = 260, angle: float = 90, width: float = 30, thin: float = 0.25, color: Any = "#16131f", lag: float = 0.28, sway: float = 10, speed: float = 0.7, curl: float = 0.0, tip: Element | None = None) -> Group:
    """Something that hangs from a thing that moves and arrives late, more the farther from its root: a tail, an ear, an antenna, hair, a scarf, a cable, the string of a balloon.

    root: x, y (animations, for instance of `carried`). angle: where it points at rest (90 down, -90 up). lag: seconds that its tip is late. sway: degrees that it moves by itself. curl: degrees that it curves at rest. tip: a thing at its end."""
    n = 12

    def line(t: float) -> list[Point]:
        here = _value(root[0], t), _value(root[1], t)
        out, x, y = [here], *here
        for i in range(1, n + 1):
            u = i / n
            a = math.radians(angle + curl * u + sway * u * math.sin(TAU * (speed * t - 0.45 * u)))
            x, y = x + math.cos(a) * length / n, y + math.sin(a) * length / n
            late = t - lag * u ** 1.3
            dx, dy = _value(root[0], late) - here[0], _value(root[1], late) - here[1]
            far = math.hypot(dx, dy)
            k = min(1.0, length * u * 1.25 / far) if far > 1 else 1.0         # rubber, but it does not come off
            out.append((x + dx * k, y + dy * k))
        return out

    g = Group(id, children=[Path(f"{id}_t", d=Outline(lambda t: _ribbon(line(t), [width * (1 + (thin - 1) * i / n) for i in range(n + 1)])), fill=color)])
    if tip is not None:
        g.add(Group(f"{id}_e", x=Fn(lambda t: line(t)[-1][0]), y=Fn(lambda t: line(t)[-1][1]), children=[tip]))
    return g


def eyes(id: str, *, gap: float = 90, size: float = 34, look: Sequence[Any] = (0.0, 0.0), blinks: Sequence[float] = (), happy: Sequence[tuple[float, float]] = (), wide: Any = 1.0, white: str = "#ffffff", ink: str = "#16131f") -> Group:
    """Two eyes for anything: with them a square is somebody. look: x, y from -1 to 1 (animations; through `springy` they arrive late). blinks: seconds. happy: (from, to) in which they are closed with joy. wide: how open (1.3 a fright)."""
    def open_(t: float) -> float:
        shut = max((1 - abs(t - b) / 0.08 for b in blinks), default=0.0)
        glad = any(a <= t < b for a, b in happy)
        return 0.001 if glad else max(0.06, 1 - max(0.0, shut)) * _value(wide, t)

    g = Group(id)
    for s in (-1, 1):
        g.add(Group(f"{id}{s + 1}", x=s * gap / 2, scale_y=Fn(open_), scale_x=Fn(lambda t: 0.5 + 0.5 * min(1.3, _value(wide, t))), children=[
            Ellipse(f"{id}{s + 1}w", rx=size, ry=size * 1.18, fill=white),
            Ellipse(f"{id}{s + 1}p", rx=size * 0.5, ry=size * 0.58, x=Fn(lambda t: _value(look[0], t) * size * 0.45), y=Fn(lambda t: _value(look[1], t) * size * 0.52), fill=ink),
            Ellipse(f"{id}{s + 1}g", rx=size * 0.16, x=Fn(lambda t: _value(look[0], t) * size * 0.45 - size * 0.14), y=Fn(lambda t: _value(look[1], t) * size * 0.52 - size * 0.2), fill=white)]))
        if happy:
            g.add(Path(f"{id}{s + 1}h", d=f"M{-size} {size * 0.35}Q0 {-size * 1.1} {size} {size * 0.35}", x=s * gap / 2, fill=None, stroke=ink, stroke_width=size * 0.36,
                       opacity=Fn(lambda t: 1.0 if any(a <= t < b for a, b in happy) else 0.0)))
    return g


def glove(id: str, *, size: float = 120, color: Any = "#ffffff", line: str = "#16131f", wiggle: Any = 0.0, speed: float = 5.0, point: Any = 0.0) -> Group:
    """A cartoon hand that looks to the right, its wrist at (0, 0): for the `end` of a `hose`, or alone. wiggle: 0 to 1, fingers that tickle. point: 0 to 1, the others close and the first one points."""
    def finger(k: int, t: float) -> list[Point]:
        shut = _value(point, t) * (k > 0)
        a = math.radians((-27, -6, 16)[k] * (1 - 0.6 * shut) + _value(wiggle, t) * 26 * math.sin(TAU * speed * t - 1.1 * k))
        x, y, long = size * 0.62, size * (-0.3, 0.0, 0.29)[k], size * (0.72, 0.78, 0.66)[k] * (1 - 0.62 * shut) * (1 + 0.25 * _value(point, t) * (k == 0))
        curl = _value(wiggle, t) * 0.7 * math.sin(TAU * speed * t - 1.1 * k + 0.9)
        out = [(x, y)]
        for _ in range(5):
            x, y, a = x + math.cos(a) * long / 5, y + math.sin(a) * long / 5, a + curl / 5
            out.append((x, y))
        return out

    thumb = [(size * 0.3, -size * 0.3), (size * 0.38, -size * 0.58), (size * 0.56, -size * 0.8)]
    g = Group(id)
    for grow, c, tag in ((size * 0.13, line, "o"), (0.0, color, "c")):        # the line first and the skin over it: hand and fingers are one piece
        g.add(*(Path(f"{id}{tag}{k}", d=Outline(lambda t, k=k, grow=grow: _ribbon(finger(k, t), [size * 0.3 + grow] * 6)), fill=c) for k in range(3)),
              Path(f"{id}{tag}t", d=_ribbon(thumb, [size * 0.3 + grow] * 3), fill=c), Ellipse(f"{id}{tag}p", x=size * 0.42, rx=size * 0.46 + grow / 2, ry=size * 0.44 + grow / 2, fill=c))
    return g


def toon(id: str, *stops: Stop, color: Any = "#ff6fae", size: float = 420, tall: float = 1.15, legs: float = 150, limb: float = 30, line: str = "#16131f", feel: str | Feel = "rubber", shape: str = "bean",
         left: Sequence[Any] | None = None, right: Sequence[Any] | None = None, squirm: Sequence[tuple[float, float]] = (), look: Sequence[Any] = (0.0, 0.0), blinks: Sequence[float] = (), happy: Sequence[tuple[float, float]] = (),
         wide: Any = 1.0, mouth: Any = 0.25, hands: str = "#ffffff", wiggle: tuple[Any, Any] = (0.0, 0.0), front: Sequence[Element] = ()) -> Group:
    """A whole character of rubber: a body of any shape, a face, two arms and two legs without bones. Each `Stop` is where its feet land. The feet stay on the floor until the last moment and are dragged in the air; the face and the arms arrive late.

    left, right: where each hand goes (x, y; animations), or nothing and they hang. squirm: (from, to) in which it twists with laughter. mouth: how open, 0 to 1 (negative: sad). front: things drawn on the body, around its centre.
    `.body` is the animation (x, y) of its middle, for what goes with it."""
    f = feeling(feel)
    route = _Route(list(stops), f)
    seen: dict[float, tuple] = {}

    def now(t: float) -> tuple:
        if t not in seen:
            if len(seen) > 4000:
                seen.clear()
            seen[t] = route.at(t)
        return seen[t]

    mad = lambda t: max((min(1.0, (t - a) / 0.15, (b - t) / 0.25) for a, b in squirm if a < t < b), default=0.0)
    h, w = size * tall, size
    hip = lambda t: now(t)[1] - legs * (1 + 0.55 * min(0.0, now(t)[2]) * 1.5) + mad(t) * 16 * math.sin(TAU * 6.5 * t)
    stretch = lambda t: 1 + max(-0.38, min(0.34, now(t)[2] * (0.9 if abs(now(t)[3][1]) > 0.5 else -0.25))) + 0.018 * math.sin(TAU * 0.55 * t) + mad(t) * 0.1 * math.sin(TAU * 6.5 * t + 1)
    speed = springy(Fn(lambda t: (now(t)[0] - now(max(0.0, t - 0.05))[0]) / 0.05), 3.2, 0.3)
    bend = lambda t: -0.11 * max(-2200.0, min(2200.0, speed.value(t))) + mad(t) * 120 * math.sin(TAU * 3.1 * t) + 7 * math.sin(TAU * 0.31 * t)          # px that the head goes sideways
    ring = _resample(flatten(SHAPES.get(shape, shape))[0], 72, True)

    def at(t: float, x: float, y: float) -> Point:
        """A point of the body at rest (x, y from -1 to 1, 1 is the hip) where it is now."""
        up, k = (1 - y) / 2, stretch(t)
        side = mad(t) * 46 * math.sin(TAU * 3.1 * t + 2.4 * up + 1.5)
        return now(t)[0] + x * w / 2 * max(0.5, k) ** -0.8 + bend(t) * up * up + side * math.sin(math.pi * up), hip(t) + h * 0.06 - h * up * k

    body = Path(f"{id}_b", d=Outline(lambda t: "M" + "L".join("{:.1f} {:.1f}".format(*at(t, x / 100, y / 100)) for x, y in ring) + "Z"), fill=color)
    foot = lambda s: (springy(Fn(lambda t: now(t)[0] + s * w * 0.24 + mad(t) * 60 * math.sin(TAU * 4 * t + s)), 6, 0.45), springy(Fn(lambda t: now(t)[1] - mad(t) * 70 * max(0.0, math.sin(TAU * 4 * t + 1.6 * s))), 7, 0.5))
    shoe = lambda s: Group(f"{id}_s{s + 1}", scale_x=1, children=[Path(f"{id}_sp{s + 1}", d=f"M{-limb * .8} {limb * .5}C{-limb * .9} {-limb * .9} {limb * .6} {-limb} {limb * 1.2} {-limb * .3}C{limb * 2.3} {-limb * .2} {limb * 2.2} {limb * .5} {limb * 2} {limb * .5}Z", fill=line)])
    g, below = Group(id), []
    for s in (-1, 1):
        fx, fy = foot(s)
        below.append(hose(f"{id}_g{s + 1}", (Fn(lambda t, s=s: at(t, s * 0.34, 0.84)[0]), Fn(lambda t, s=s: at(t, s * 0.34, 0.84)[1])), (fx, fy), length=legs * 1.15, width=limb, color=line, bow=-s * 0.8, loose=6))
        below.append(Group(f"{id}_f{s + 1}", x=fx, y=Fn(lambda t, fy=fy: fy.value(t) - limb * 0.5), scale_x=s, children=[shoe(s)]))
    arms = []
    for s, goal, wg in ((-1, left, wiggle[0]), (1, right, wiggle[1])):
        px, py = Fn(lambda t, s=s: at(t, s * 0.74, -0.05)[0]), Fn(lambda t, s=s: at(t, s * 0.74, -0.05)[1])
        if goal is None:                                                       # it hangs, and flies when the body does; laughing, it is thrown about
            goal = (springy(Fn(lambda t, s=s: at(t, s * 1.22, 0.6)[0] + mad(t) * s * 130 * (0.5 + 0.5 * math.sin(TAU * 3.7 * t + s))), 2.6, 0.28), springy(Fn(lambda t, s=s: at(t, s * 1.22, 0.6)[1] - mad(t) * 330 * (0.5 + 0.5 * math.sin(TAU * 3.1 * t + 2 * s))), 2.6, 0.28))
        arms.append(hose(f"{id}_a{s + 1}", (px, py), goal, length=size * 0.66, width=limb, color=line, bow=-s * 0.8, loose=3, end=glove(f"{id}_h{s + 1}", size=limb * 2.3, color=hands, line=line, wiggle=wg)))
    lx, ly = springy(Fn(lambda t: _value(look[0], t)), 3.5, 0.4), springy(Fn(lambda t: _value(look[1], t)), 3.5, 0.4)
    late = [springy(Fn(lambda t, i=i: at(t, 0.0, -0.36)[i]), 7, 0.45) for i in (0, 1)]
    slip = lambda t, i: at(t, 0.0, -0.36)[i] + size * 0.13 * math.tanh((late[i].value(t) - at(t, 0.0, -0.36)[i]) / (size * 0.13))          # it arrives late, and never leaves the body
    face = Group(f"{id}_face", x=Fn(lambda t: slip(t, 0)), y=Fn(lambda t: slip(t, 1)), rotation=Fn(lambda t: bend(t) * 0.09), children=[
        Group(f"{id}_fe", x=Fn(lambda t: lx.value(t) * size * 0.07), y=Fn(lambda t: ly.value(t) * size * 0.05), children=[eyes(f"{id}_e", gap=size * 0.3, size=size * 0.105, look=(lx, ly), blinks=blinks, happy=happy, wide=wide, ink=line)]),
        Path(f"{id}_m", x=Fn(lambda t: lx.value(t) * size * 0.08), y=size * 0.25, d=Outline(lambda t: _mouth(size * 0.14, max(_value(mouth, t), mad(t) * (0.8 + 0.2 * math.sin(TAU * 6.5 * t))) if mad(t) else _value(mouth, t))), fill=line, stroke=line, stroke_width=size * 0.02)])
    g.add(*below, body, *([Group(f"{id}_on", x=Fn(lambda t: at(t, 0, 0.25)[0]), y=Fn(lambda t: at(t, 0, 0.25)[1]), children=list(front))] if front else []), face, *arms)
    g.body = Fn(lambda t: at(t, 0, 0)[0]), Fn(lambda t: at(t, 0, 0)[1])
    for s, (_, go, _, _) in zip(route.stops[1:], route.legs[1:], strict=True):
        if s.sound:
            heard(g, Hit(s.at, s.sound, min(1080.0, max(0.0, s.x)), 0.9), Hit((go + s.at) / 2, "rush", min(1080.0, max(0.0, s.x)), 0.3, s.at - go, math.copysign(1, s.x)))
    return g


def _mouth(r: float, open_: float) -> str:
    """A smile that opens (0 to 1), or falls (negative)."""
    top, low = (r * 0.12, r * (0.5 + 1.5 * open_)) if open_ >= 0 else (r * 1.5 * open_, r * (1.1 * open_ + 0.1))
    return f"M{-r:.1f} 0Q0 {top:.1f} {r:.1f} 0Q{r * 0.9:.1f} {low:.1f} 0 {low:.1f}Q{-r * 0.9:.1f} {low:.1f} {-r:.1f} 0Z" if open_ >= 0 else f"M{-r:.1f} 0Q0 {top:.1f} {r:.1f} 0Q0 {low:.1f} {-r:.1f} 0Z"


# ----------------------------------------------------------------------------- one shape that becomes others
def _round(n: int, r: Callable[[float], float]) -> str:
    return "M" + "L".join(f"{r(a) * math.cos(a):.2f} {r(a) * math.sin(a):.2f}" for a in (TAU * i / n - math.pi / 2 for i in range(n))) + "Z"


SHAPES: dict[str, str] = {                                                     # in a square of 200 around (0, 0)
    "circle": _round(72, lambda a: 100.0),
    "square": "M-70 -92H70Q92 -92 92 -70V70Q92 92 70 92H-70Q-92 92 -92 70V-70Q-92 -92 -70 -92Z",
    "bar": "M-80 -22H80Q102 -22 102 0Q102 22 80 22H-80Q-102 22 -102 0Q-102 -22 -80 -22Z",
    "triangle": "M0 -96Q12 -96 20 -82L98 62Q108 88 82 88H-82Q-108 88 -98 62L-20 -82Q-12 -96 0 -96Z",
    "star": _round(80, lambda a: 74 + 30 * math.cos(5 * (a + math.pi / 2))),
    "burst": _round(120, lambda a: 82 + 20 * math.cos(12 * (a + math.pi / 2))),
    "flower": _round(96, lambda a: 80 + 20 * abs(math.cos(3 * (a + math.pi / 2))) ** 0.6),
    "heart": "M0 88C-60 40 -100 10 -100 -36C-100 -72 -72 -90 -46 -90C-24 -90 -8 -78 0 -58C8 -78 24 -90 46 -90C72 -90 100 -72 100 -36C100 10 60 40 0 88Z",
    "drop": "M0 -104C12 -70 78 -20 78 32C78 72 44 98 0 98C-44 98 -78 72 -78 32C-78 -20 -12 -70 0 -104Z",
    "bean": "M-20 -96C40 -104 74 -60 62 -16C54 14 60 30 66 50C74 84 36 102 -4 98C-58 92 -88 46 -84 -6C-80 -56 -64 -90 -20 -96Z",
    "cloud": "M-62 56C-104 56 -112 2 -74 -10C-78 -56 -22 -76 2 -46C26 -72 76 -52 70 -14C112 -6 106 56 62 56Z",
    "bolt": "M18 -100L-62 14H-8L-22 100L66 -22H10L38 -100Z",
}


@dataclass
class Pose:
    """What a `Shifter` is at a moment. at: the second in which it is already that. shape: a name of SHAPES or the `d` of a path of one piece around (0, 0), about 200 wide. size: px of those 200. turn: degrees, added up."""

    at: float
    shape: str
    x: float = 540
    y: float = 800
    size: float = 300
    color: str | None = None
    turn: float = 0.0
    dur: float = 0.4
    wide: float = 1.0                                      # 1.3: 30 % wider and lower
    sound: str | None = "pop"


class Shifter(Path):
    """One piece of rubber that becomes one thing after another, without a cut: the protagonist that carries a whole video, and every transition of it (with a size of 3000 it is the background of the next scene).

        blob = Shifter("s", Pose(0, "circle", 540, 800, 300, "#ff5a3c"), Pose(1.2, "star", 300, 500, 380, "#ffd22e"), Pose(2, "circle", 540, 900, 3000))

    Its points do not travel together: those in front leave first, those behind are dragged, all go past their place and come back. That is what makes it flesh instead of a morph. `carried(blob)` for what goes on it."""

    N = 96

    def __init__(self, id: str, *poses: Pose, feel: str | Feel = "jelly", drag: float = 0.35, **kw: Any) -> None:
        if not poses:
            raise ValueError("a Shifter needs at least one Pose")
        self.poses, self.f, self.drag = sorted(poses, key=lambda p: p.at), feeling(feel), drag
        self._rings = self._outlines()
        cs, last = [], "#ff5a3c"
        for p in self.poses:
            new = p.color or last
            if cs and new != last:
                cs.append((max(cs[-1][0], p.at - p.dur * 0.75), last))
            cs.append((max(p.at - p.dur * 0.2, cs[-1][0] + 0.01) if cs else p.at, new))
            last = new
        kw.setdefault("fill", colours(*cs) if len({c for _, c in cs}) > 1 else last)
        super().__init__(id, d=Outline(self._draw, tuple(p.at for p in self.poses)), **kw)
        self.route = Fn(lambda t: self._middle(t)[0]), Fn(lambda t: self._middle(t)[1])
        for a, p in zip(self.poses, self.poses[1:], strict=False):
            if p.sound:
                far = math.hypot(p.x - a.x, p.y - a.y) + abs(p.size - a.size)
                heard(self, Hit(p.at - p.dur * 0.35, p.sound, min(1080.0, max(0.0, p.x)), 0.9), *([Hit(p.at - p.dur * 0.5, "rush", min(1080.0, max(0.0, p.x)), 0.35, p.dur, math.copysign(1, p.x - a.x) if p.x != a.x else 0.0)] if far > 300 else []))

    def _outlines(self) -> list[list[Point]]:
        """Every pose as N points in the frame, in the same order, so that no shape twists while it changes."""
        out: list[list[Point]] = []
        for p in self.poses:
            d = SHAPES.get(p.shape, p.shape)
            if not d.lstrip().startswith(("M", "m")):
                raise ValueError(f"shape {p.shape!r}: use {', '.join(SHAPES)}, or the d of a path")
            subs = flatten(d)
            if len(subs) != 1:
                raise ValueError(f"the shape of a Shifter is one closed outline, and this one has {len(subs)} pieces")
            pts = subs[0] if _closed(subs[0]) else (*subs[0], subs[0][0])
            ring = _resample(pts, self.N, True)
            if _area(ring) < 0:
                ring.reverse()
            if out:                                                            # it starts where the last one does, seen from the centre of each
                ref = self._local[-1]
                s = min(range(self.N), key=lambda s: sum(math.dist(ref[k], (ring[(k + s) % self.N][0] / 100, ring[(k + s) % self.N][1] / 100)) ** 2 for k in range(0, self.N, 4)))
                ring = ring[s:] + ring[:s]
            else:
                self._local: list[list[Point]] = []
            self._local.append([(x / 100, y / 100) for x, y in ring])
            turn = math.radians(sum(q.turn for q in self.poses[:len(out) + 1]))
            c, s_, k, w = math.cos(turn), math.sin(turn), p.size / 200, math.sqrt(p.wide)
            out.append([(p.x + (x * c - y * s_) * k * w, p.y + (x * s_ + y * c) * k / w) for x, y in ring])
        return out

    def _go(self, s: float, dur: float) -> float:
        """Of a point, `s` seconds after it left: it gathers, runs, goes past its place and comes back."""
        f = self.f
        if s <= 0:
            return 0.0
        g = 0.24 * dur * (f.gather > 0)
        if s < g:
            return -0.16 * f.gather * math.sin(math.pi / 2 * s / g)
        u = (s - g) / (dur - g)
        if u < 1:
            v = u * u * (3 - 2 * u) * 0.35 + (1 - (1 - u) ** 2) * 0.65
            return -0.16 * f.gather * (1 - u) ** 3 + v * (1 + 0.16 * f.gather * 0)
        return 1 + 0.2 * f.over * _ring(s - dur, f)

    def _points(self, t: float) -> list[Point]:
        k = 0
        while k + 1 < len(self.poses) and t >= self.poses[k + 1].at - self.poses[k + 1].dur:
            k += 1
        if k == 0:
            return self._rings[0]
        a, b, p, q = self._rings[k - 1], self._rings[k], self.poses[k - 1], self.poses[k]
        begin, dx, dy = q.at - q.dur, q.x - p.x, q.y - p.y
        d = math.hypot(dx, dy)
        if d > 40:
            along = [((x - p.x) * dx + (y - p.y) * dy) / d for x, y in a]      # those in front leave first
        else:
            along = [-y if q.size >= p.size else y for _, y in a]              # without a journey, a wave from top to bottom
        lo, hi = min(along), max(along)
        late = [self.drag * q.dur * (hi - v) / (hi - lo + 1e-6) for v in along]
        # what is still trembling from the change before is kept: one movement grows out of another
        rest = self._left(k - 1, t) if k > 1 else None
        out = []
        for i in range(self.N):
            u = self._go(t - begin - late[i], q.dur * (1 - self.drag * 0.55))
            x, y = a[i]
            if rest:
                x, y = x + rest[i][0] * (1 - min(1.0, max(0.0, u))), y + rest[i][1] * (1 - min(1.0, max(0.0, u)))
            out.append((x + (b[i][0] - x) * u, y + (b[i][1] - y) * u))
        return out

    def _left(self, k: int, t: float) -> list[Point]:
        a, b, q = self._rings[k - 1], self._rings[k], self.poses[k]
        r = self._go(t - (q.at - q.dur) - self.drag * q.dur * 0.5, q.dur * (1 - self.drag * 0.55)) - 1
        return [((v[0] - u[0]) * r, (v[1] - u[1]) * r) for u, v in zip(a, b, strict=True)] if abs(r) > 1e-3 else [(0.0, 0.0)] * self.N

    def _middle(self, t: float) -> Point:
        ps = self._points(t)
        return sum(x for x, _ in ps) / self.N, sum(y for _, y in ps) / self.N

    def _draw(self, t: float) -> str:
        ps = self._points(t)
        breath = 1 + 0.012 * math.sin(TAU * 0.5 * t)                           # never a dead pose
        cx, cy = sum(x for x, _ in ps) / self.N, sum(y for _, y in ps) / self.N
        return "M" + "L".join(f"{cx + (x - cx) * breath:.1f} {cy + (y - cy) / breath:.1f}" for x, y in ps) + "Z"

    def rider(self, dx: float = 0.0, dy: float = 0.0, loose: float = 4.0) -> tuple[Anim, Anim]:
        """Where something drawn on it goes (a face, a word): with the body, a little late."""
        x, y = springy(self.route[0], loose, 0.35), springy(self.route[1], loose, 0.35)
        return Fn(lambda t: x.value(t) + dx), Fn(lambda t: y.value(t) + dy)


# ----------------------------------------------------------------------------- letters with a body
TEXTS = ("jump", "hop", "accordion", "domino", "yank", "grow")


def bouncy_text(id: str, text: str, at: float, *, by: str = "jump", size: float = 190, total: float = 0.35, x: float = 540, y: float = 800, feel: str | Feel = "jolly", leave: float | None = None,
                alive: float = 1.0, hopper: Element | None = None, width: float = 960, sound: str | None = "tick", **kw: Any) -> Group:
    """A word whose letters are bodies: each one stands on its line, flattens against it and pushes its neighbours. `at`: when the first lands. Too wide for `width`, it is made smaller.

    by: "jump" (each one leaps from below in an arc), "hop" (something jumps along the word and every letter sinks under it: `hopper`, or a ball), "accordion" (the word comes squeezed and opens, goes too far and comes back),
    "domino" (each one falls on the next), "yank" (somebody pulls it in by the first letter, the others follow as a train of rubber), "grow" (they shoot up from the line, too tall, and come down).
    leave: when they go, one behind another, with their own anticipation. alive: how much they breathe while they wait (0: still, to be read calmly)."""
    from vectorframes.motion import fit_size

    if by not in TEXTS:
        raise ValueError(f"by={by!r}: use {', '.join(TEXTS)}")
    f = feeling(feel)
    size = min(size, *(fit_size(line, width, weight=kw.get("weight", 900), family=kw.get("family", "Inter"), largest=size) for line in text.split("\n")))
    kw.setdefault("weight", 900)
    st = SplitText(f"{id}_w", text=text, by="char", size=size, align="middle", x=x, y=y, **kw)
    n, half, base = len(st.parts), size * 0.36, [float(p.x) for p in st.parts]
    lands = spread(n, at, max(total, 0.13 * (n - 1)) if by == "hop" else total)          # the one that jumps needs time in the air
    outs = spread(n, leave, min(0.25, 0.04 * n)) if leave is not None else None

    def letter(i: int, t: float) -> tuple[float, float, float, float, float]:
        """x, y of its foot (from its place), turn, stretch in height, opacity."""
        s, dx, dy, turn, tall, show = t - lands[i], 0.0, 0.0, 0.0, 0.0, 1.0
        blow = lambda v, k=1.0: -f.soft * 1.5 * k * math.exp(-f.calm * v) * math.cos(TAU * f.wobble * v) * min(1.0, v / 0.03) if v > 0 else 0.0
        if by == "jump":
            d = 0.3 * f.pace
            if s < 0:
                u = max(0.0, 1 + s / d)
                dy, dx, tall, turn, show = (1 - u) ** 1.1 * size * 2.4 - math.sin(math.pi * u) * size * 1.25, -(1 - u) * size * 0.9, f.soft * 1.3 * math.cos(math.pi * u) ** 2, -24 * (1 - u), float(u > 0)
            tall += blow(s)
        elif by == "hop":
            d = 0.16
            show = min(1.0, max(0.0, (t - at + 0.42) / 0.01))
            if s < -d or show < 1:
                v = t - at + 0.42 - 0.02 * i
                dy, tall = 0.0, -1 + min(1.0, max(0.0, v / 0.12)) + 0.5 * _ring(v - 0.12, f)
            else:
                tall = blow(s, 1.5)
        elif by == "accordion":
            v = t - at
            u = -0.0 if v <= -0.28 else min(1.0, (v + 0.28) / 0.28)
            open_ = u * u * (3 - 2 * u) * (0.82 if u < 1 else 1) + 0.18 * (u >= 1) * (1 - math.exp(-30 * max(0.0, v))) + 0.55 * f.over * _ring(v, f)
            dx, tall, show = base[i] * (0.12 + 0.88 * open_ - 1), f.soft * 1.9 * (1 - open_), float(v > -0.28)
        elif by == "domino":
            d = 0.24 * f.pace
            u = min(1.0, max(0.0, 1 + s / d))
            turn, show = -95 * (1 - u * u) + 15 * f.over * _ring(s, f), float(u > 0)
            tall = blow(s, 0.5)
        elif by == "yank":
            v = t - at - 0.035 * i
            d = 0.34 * f.pace
            u = min(1.0, max(0.0, 1 + v / d))
            dx, show = -(1 - u) ** 2 * 1500 + 85 * f.over * _ring(v, f), float(u > 0)
            turn, tall = -16 * (1 - u) + 12 * f.over * _ring(v, f), -f.soft * 0.9 * (1 - u) + 0.4 * blow(v)
        else:
            d = 0.16
            u = min(1.0, max(0.0, 1 + s / d))
            tall, show = -1 + u * u * (1 + 0.9 * f.soft * 2.2) - (0.9 * f.soft * 2.2) * min(1.0, max(0.0, s / 0.1)) + f.soft * 1.6 * _ring(s - 0.06, f), float(u > 0)
        if by in ("jump", "hop", "domino"):                                    # the floor is the word: who lands shakes the one beside
            for j in (i - 1, i + 1):
                if 0 <= j < n and lands[j] > lands[i] - 1e-6:
                    v = t - lands[j]
                    dy -= size * 0.11 * f.over * max(0.0, _ring(v, replace(f, calm=9))) * 1.6
                    dx += (1 if i > j else -1) * size * 0.05 * f.over * _ring(v, f)
        rest = max(0.0, min(1.0, (s - 0.5) / 0.5)) * alive
        tall += 0.035 * rest * math.sin(TAU * (0.55 * t - 0.13 * i))
        turn += 1.6 * rest * math.sin(TAU * (0.4 * t - 0.17 * i))
        if outs is not None and t > outs[i]:
            v = t - outs[i]
            if v < 0.1:
                tall -= f.soft * 1.2 * math.sin(math.pi / 2 * v / 0.1)
            else:
                w = (v - 0.1) / 0.24
                dy, tall, turn = dy - size * 7 * w * w - size * 0.8 * w, tall * 0 + f.soft * (-1.2 + 3 * min(1.0, w * 2)), turn + 26 * w * (1 if i % 2 else -1)
                show *= float(w < 1.6)
        return dx, dy, turn, max(-0.94, min(1.6, tall)), show

    seen: dict[tuple[int, float], tuple] = {}

    def now(i: int, t: float) -> tuple:
        if (i, t) not in seen:
            if len(seen) > 20000:
                seen.clear()
            seen[i, t] = letter(i, t)
        return seen[i, t]

    for i, p in enumerate(st.parts):
        row = float(p.y) if not isinstance(p.y, Anim) else 0.0
        # the foot stays on the line: the letter turns and flattens around it, not around its middle
        
        p.x = Fn(lambda t, i=i: base[i] + now(i, t)[0] + math.sin(math.radians(now(i, t)[2])) * half * (1 + now(i, t)[3]))
        p.y = Fn(lambda t, i=i, row=row: row + half + now(i, t)[1] - math.cos(math.radians(now(i, t)[2])) * half * (1 + now(i, t)[3]))
        p.rotation = Fn(lambda t, i=i: now(i, t)[2])
        p.scale_y = Fn(lambda t, i=i: max(0.06, 1 + now(i, t)[3]))
        p.scale_x = Fn(lambda t, i=i: min(1.9, max(0.4, 1 / math.sqrt(max(0.1, 1 + now(i, t)[3])))))
        p.opacity = Fn(lambda t, i=i: now(i, t)[4])
    g = Group(id, children=[st])
    if by == "hop":
        r = size * 0.24
        ball = hopper or Ellipse(f"{id}_b", rx=r, y=-r, fill=kw.get("fill", "#ffffff"))
        foot_y = y + half - size * 0.72
        stops = [Stop(at - 0.5, x + base[0] - 500, foot_y - 700, sound=None)]
        stops += [Stop(t, x + bx, foot_y + size * 0.1, arc=size * 0.75, sound=None) for t, bx in zip(lands, base, strict=True) if t - stops[-1].at > 0.1]
        stops.append(Stop(lands[-1] + 0.5, x + base[-1] + 700, foot_y - 300, arc=size * 2.2, sound=None))
        g.add(perform(ball, *stops, feel=replace(f, gather=0.0), id=f"{id}_h"))
    if sound:
        times = [at] if by == "accordion" else lands
        g = heard(g, *(Hit(t, "pop" if by == "accordion" else sound, min(1080.0, max(0.0, x + base[i])), 1.0) for i, t in enumerate(times)))
    if outs is not None:
        heard(g, Hit(outs[0] + 0.2, "rush", x, 0.4, 0.4))
    return g


__all__ = ["FEELS", "SHAPES", "TEXTS", "Feel", "Pose", "Shifter", "Stop", "bouncy_text", "carried", "eyes", "glove", "groove", "hose", "perform", "springy", "tail", "toon"]
