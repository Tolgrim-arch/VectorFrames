"""Ready-made movements for anything: a word, a logo, a character, a card. Each one has weight: it anticipates, hits, overshoots and settles.

    title = animate(title, slam(at=s.T("gratis")), leave(at=3.2, side="left"), blur=0.6)
    hero  = animate(hero, headbop(bpm=112), hover3d())                       # they add up: the first is the innermost
    for card, t in zip(cards, spread(5, 1.0, 0.5)): scene.add(animate(card, drop(at=t), wiggle(until=4)))

Entrances hide the thing until `at`; exits hide it when they end; loops run all the time or from `at` to `until`; accents happen once and leave everything as it was.
Rhythm: `bpm=` with `offset=`, or `beats=[seconds]` from a song. `python -m vectorframes moves` lists them, and `moves <name>` tells how to use one.
"""

from __future__ import annotations

import functools
import inspect
import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from vectorframes.animation import Anim, _noise1
from vectorframes.deform import Deform, _box, bend, place, pull, squash, tilt, tremble, twist, wave
from vectorframes.easing import resolve
from vectorframes.elements import Element, Extent, Group
from vectorframes.shaders import Effect, Shader, dissolve, glitch, grade, motion_blur

TAU = math.tau
Fn = Callable[[float], float]


class _Fn(Anim):
    def __init__(self, fn: Fn) -> None:
        super().__init__([])
        self.fn = fn

    def value(self, t: float) -> float:
        return self.fn(t)


@dataclass
class Move:
    """What `animate` applies: transforms around a pivot (functions of time), or `wrap`, which puts the element inside something that deforms it."""

    pivot: str | tuple[float, float] = "center"
    x: Fn | None = None
    y: Fn | None = None
    turn: Fn | None = None
    sx: Fn | None = None
    sy: Fn | None = None
    show: Fn | None = None
    wrap: Callable[[Element, Extent, str], Element] | None = None
    sound: tuple[float, str, float, float] | None = None   # second of the strike, a kind of `kinetic_sound.KINDS`, gain, length


def animate(e: Element, *moves: Move | list[Move], blur: float = 0.0, box: Extent | None = None, id: str | None = None, sound: bool = True) -> Group:
    """The element with its movements. blur: motion blur (0.5 as a camera, 1 exaggerated) that follows the speed of the entrances, exits and blows. box: when the element at second 0 is not in its place.
    sound: `kinetic_sound.score` plays the blow of each movement (`drop` a thump, `pop` a pop...); `heard(..., Hit(...))` on the result replaces it, False is silence."""
    every = [m for x in moves for m in (x if isinstance(x, list) else [x])]
    if wrong := [m for m in every if not isinstance(m, Move)]:
        raise ValueError(f"{e.id!r}: {wrong[0]!r} is not a movement: use one of {', '.join(sorted(MOVES))}, with its parentheses")
    if box is None:
        try:
            box = _box([e])
        except (RuntimeError, ValueError):                                     # no fonts to measure the letters, or a sign that they lack
            box = e._outer_box() or (0.0, 0.0, 1.0, 1.0)
    name = id or e.id
    out: Element = e
    if blur > 0:
        total = lambda axis: _Fn(lambda t: sum(f(t) for m in every if (f := getattr(m, axis))))
        out = Shader(f"{name}_mb", [out], motion_blur(total("x"), total("y"), blur))
    for k, m in enumerate(every):
        out = m.wrap(out, box, f"{name}_m{k}") if m.wrap else _moved(out, m, box, f"{name}_m{k}")
    out = out if isinstance(out, Group) else Group(f"{name}_mv", children=[out])
    if sound:
        out.struck = [m.sound for m in every if m.sound]                       # read by `kinetic.hits`
        out.struck_x = (box[0] + box[2]) / 2
    return out


def _sounds(kind: str, share: float = 0.0, gain: float = 1.0) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """The movement strikes at `at` + share of `dur`, and that is heard."""
    def deco(f: Callable[..., Any]) -> Callable[..., Any]:
        sig = inspect.signature(f)

        @functools.wraps(f)
        def made(*a: Any, **kw: Any) -> Any:
            b = sig.bind(*a, **kw)
            b.apply_defaults()
            out, dur = f(*a, **kw), b.arguments.get("dur", 0.0)
            (out[0] if isinstance(out, list) else out).sound = (b.arguments["at"] + share * dur, kind, gain, dur if kind in ("whoosh", "rush") else 0.0)
            return out
        return made
    return deco


def _moved(e: Element, m: Move, box: Extent, id: str) -> Group:
    px, py = place(m.pivot, 0.0, box)
    fn = lambda f, base: _Fn(f) if f and not base else _Fn(lambda t: base + f(t)) if f else base
    g = Group(id, x=fn(m.x, px), y=fn(m.y, py), rotation=fn(m.turn, 0.0), children=[Group(f"{id}i", x=-px, y=-py, children=[e])])
    if m.sx:
        g.scale_x = _Fn(m.sx)
    if m.sy:
        g.scale_y = _Fn(m.sy)
    if m.show:
        g.opacity = _Fn(m.show)
    return g


# ----------------------------------------------------------------------------- time
def _u(t: float, at: float, dur: float) -> float:
    return max(0.0, min(1.0, (t - at) / dur)) if dur > 0 else float(t >= at)


def _ring(u: float, turns: float, decay: float = 5.0) -> float:
    """What trembles after a blow: 0 at the start, dies at the end. u in seconds since the blow."""
    return math.exp(-decay * u) * math.sin(TAU * turns * u) if u > 0 else 0.0


def _while(at: float, until: float | None, ramp: float = 0.25) -> Fn:
    """How much of a loop there is: it enters and leaves without a jump."""
    return lambda t: min(1.0, max(0.0, (t - at) / ramp) if at > 0 else 1.0, max(0.0, (until - t) / ramp) if until is not None else 1.0)


def _born(at: float, fade: float = 0.0) -> Fn:
    return (lambda t: _u(t, at, fade)) if fade else (lambda t: 1.0 if t >= at - 1e-6 else 0.0)


def _pulse(bpm: float, beats: Sequence[float] | None, offset: float) -> Callable[[float], tuple[int, float]]:
    """(number of the beat, how far it is into the next one from 0 to 1)."""
    if beats is None:
        if bpm <= 0:
            raise ValueError("bpm is above 0")
        return lambda t: (math.floor((t - offset) * bpm / 60 + 1e-9), ((t - offset) * bpm / 60 + 1e-9) % 1.0)
    times = sorted(beats)
    if len(times) < 2:
        raise ValueError("beats needs at least two seconds")

    def go(t: float) -> tuple[int, float]:
        if t < times[0]:
            return -1, 1 - min(1.0, (times[0] - t) / (times[1] - times[0]))
        i = max(k for k, b in enumerate(times) if b <= t + 1e-9)
        end = times[i + 1] if i + 1 < len(times) else times[i] + times[i] - times[i - 1]
        return i, min(1.0, (t - times[i]) / max(1e-6, end - times[i]))

    return go


def beats(bpm: float, start: float, end: float) -> list[float]:
    """The seconds of the beats between `start` and `end`."""
    step, out = 60 / bpm, []
    while start + step * len(out) <= end + 1e-9:
        out.append(round(start + step * len(out), 4))
    return out


SIDE = {"left": (-1, 0), "right": (1, 0), "top": (0, -1), "bottom": (0, 1), "up": (0, -1), "down": (0, 1)}


def _side(side: str) -> tuple[int, int]:
    if side not in SIDE:
        raise ValueError(f"no side {side!r}: use {', '.join(SIDE)}")
    return SIDE[side]


# ----------------------------------------------------------------------------- entrances
@_sounds("pop")
def pop(at: float = 0.0, dur: float = 0.5, bounce: float = 0.45) -> Move:
    """It is born from a point, passes its size and settles, wide and tall taking turns."""
    def s(t: float, k: float) -> float:
        u = (t - at) / dur
        return 0.0 if u <= 0 else 1 - math.exp(-6.5 * u) * math.cos(TAU * (0.6 + bounce) * u) * (1.0 + k * u) if u < 1.6 else 1.0
    return Move(sx=lambda t: s(t, 0.0), sy=lambda t: s(t, 1.4 * bounce), show=_born(at))


@_sounds("slam")
def slam(at: float = 0.5, dur: float = 0.2, size: float = 3.2, turn: float = -7) -> Move:
    """It comes from the camera, enormous, and hits the frame at `at` (the blow, not the start): it flattens and trembles. With a `cam.shake(at)` or `dust(at)`."""
    fall = resolve("expo_in")
    def s(t: float) -> float:
        return size + (1 - size) * fall(_u(t, at - dur, dur)) if t < at else 1 - 0.13 * math.exp(-13 * (t - at)) * math.cos(TAU * 5 * (t - at))
    return Move(sx=s, sy=s, turn=lambda t: turn * (1 - fall(_u(t, at - dur, dur))) + 1.6 * _ring(t - at, 7, 9), show=lambda t: _u(t, at - dur, dur * 0.5))


@_sounds("thump", 1.0)
def drop(at: float = 0.5, dur: float = 0.45, height: float = 1300, bounces: float = 0.32) -> list[Move]:
    """It falls from above with its weight, touches the ground at `at` + `dur`, flattens, jumps a little and stays."""
    hit = at + dur
    g = 2 * height / dur**2
    v = bounces * math.sqrt(2 * g * height) * 0.42
    air = 2 * v / g
    def y(t: float) -> float:
        if t < hit:
            return -height + g * max(0.0, t - at) ** 2 / 2
        w = t - hit
        return -(v * w - g * w * w / 2) if w < air else -(v * 0.4 * (w - air) - g * (w - air) ** 2 / 2) if w < air * 1.4 else 0.0
    def flat(t: float) -> float:
        fast = min(0.2, 0.2 * (_u(t, at, dur)) ** 2) if t < hit else 0.0      # it stretches as it falls
        blow = sum(k * math.exp(-15 * (t - b)) * math.cos(TAU * 3 * (t - b)) for k, b in ((0.34, hit), (0.13, hit + air)) if t >= b)
        return blow - fast
    return [Move("bottom", sx=lambda t: 1 / max(0.3, 1 - flat(t)), sy=lambda t: max(0.3, 1 - flat(t))), Move(y=y, show=_born(at))]


@_sounds("whoosh", 0.15, 0.8)
def swoosh(at: float = 0.0, dur: float = 0.55, side: str = "left", far: float = 1300, over: float = 0.055) -> list[Move]:
    """It enters from one side at full speed, leans against its own brake, passes its place a little and comes back."""
    dx, dy = _side(side)
    def way(t: float) -> float:
        u = (t - at) / dur
        return 1.0 if u <= 0 else 0.0 if u >= 2.2 else math.exp(-7.5 * u) * (math.cos(TAU * 0.62 * u) + over * math.sin(TAU * 0.62 * u))
    speed = lambda t: (way(t) - way(t - 0.04)) / 0.04
    skew = Move("bottom", turn=lambda t: max(-16.0, min(16.0, speed(t) * dx * 1.1)) if dx else 0.0, sx=lambda t: 1 + min(0.35, abs(speed(t)) * 0.02) * abs(dx), sy=lambda t: 1 + min(0.35, abs(speed(t)) * 0.02) * abs(dy))
    return [skew, Move(x=lambda t: far * dx * way(t), y=lambda t: far * 1.3 * dy * way(t), show=_born(at))]


@_sounds("whoosh", 0.3, 0.6)
def spin_in(at: float = 0.0, dur: float = 0.7, turns: float = 1.0) -> Move:
    """It arrives turning and growing from far away, and brakes on its place."""
    e = resolve((0.12, 0.85, 0.2, 1.0))
    return Move(sx=lambda t: e(_u(t, at, dur)), sy=lambda t: e(_u(t, at, dur)), turn=lambda t: -360 * turns * (1 - e(_u(t, at, dur))) + 5 * _ring(t - at - dur * 0.6, 2.4, 6), show=_born(at))


@_sounds("clack", 0.3, 0.6)
def unfold(at: float = 0.0, dur: float = 0.5, hinge: str = "top") -> Move:
    """It opens from one edge as a shutter or a letter, and swings when it reaches the end."""
    v = hinge in ("top", "bottom")
    _side(hinge)
    s = lambda t: max(0.0, 1 - math.exp(-6 * (t - at) / dur) * math.cos(TAU * 0.95 * (t - at) / dur)) if t > at else 0.0
    return Move(hinge, sx=None if v else s, sy=s if v else None, show=_born(at))


@_sounds("tick")
def stretch_in(at: float = 0.0, dur: float = 0.55) -> Move:
    """First a line that shoots to both sides, then it opens in height: a screen that turns on."""
    a, b = resolve("expo_out"), resolve("spring")
    return Move(sx=lambda t: 0.02 + 0.98 * a(_u(t, at, dur * 0.45)), sy=lambda t: 0.015 + 0.985 * b(_u(t, at + dur * 0.4, dur * 0.6)), show=_born(at))


@_sounds("whoosh", 0.3, 0.5)
def roll_in(at: float = 0.0, dur: float = 0.9, side: str = "left", far: float = 1100) -> list[Move]:
    """It rolls in as a wheel: the turn corresponds to the distance."""
    dx, _ = _side(side)
    e = resolve("out")
    way = lambda t: 1 - e(_u(t, at, dur))
    return [Move(turn=lambda t: dx * way(t) * far / 2.6 + 4 * _ring(t - at - dur * 0.8, 2, 5)), Move(x=lambda t: dx * far * way(t), show=_born(at))]


@_sounds("clack", 0.2, 0.6)
def flip_in(at: float = 0.0, dur: float = 0.7, axis: str = "y", turns: float = 0.5) -> Move:
    """It turns in space with real perspective until it looks at you, and swings a little."""
    def q(t: float) -> float:
        u = (t - at) / dur
        return 180 * turns if u <= 0 else 180 * turns * math.exp(-5.5 * u) * math.cos(TAU * 0.55 * u)
    warp = tilt(ry=_Fn(q)) if axis == "y" else tilt(rx=_Fn(q))
    return Move(wrap=lambda e, box, id: Group(id, children=[Deform(f"{id}d", [e], warp, box=box)], opacity=_Fn(lambda t: _u(t, at, dur * 0.25))))


@_sounds("clack", 0.0, 0.7)
def glitch_in(at: float = 0.0, dur: float = 0.45, amount: float = 90) -> Move:
    """It appears as a signal that finds its frequency: bands, colours apart, and there it is."""
    return _shader(lambda: [glitch(at, dur, amount)], lambda t: 0.0 if t < at else 1.0 if t > at + dur * 0.5 else float(math.floor((t - at) * 15) % 3 != 1))


@_sounds("glass", 0.5, 0.6)
def appear(at: float = 0.0, dur: float = 0.8, edge: str | None = "#ffb03a") -> Move:
    """It is made out of sparks, as paper that burns backwards."""
    return _shader(lambda: [dissolve(_Fn(lambda t: 1 - _u(t, at, dur)), edge)], _born(at))


def _shader(fx: Callable[[], list[Effect]], show: Fn | None = None) -> Move:
    return Move(wrap=lambda e, box, id: Group(id, children=[Shader(f"{id}s", [e], *fx())], opacity=_Fn(show) if show else 1.0))


# ----------------------------------------------------------------------------- exits
@_sounds("whoosh", 0.6, 0.5)
def leave(at: float = 2.0, dur: float = 0.42, side: str = "left", far: float = 1500) -> list[Move]:
    """It gathers strength backwards and shoots out through one side."""
    dx, dy = _side(side)
    e = resolve((0.6, -0.28, 0.85, 0.3))
    way = lambda t: e(_u(t, at, dur))
    return [Move("bottom", turn=lambda t: -9 * dx * math.sin(math.pi * _u(t, at, dur * 0.7))), Move(x=lambda t: dx * far * way(t), y=lambda t: dy * far * 1.3 * way(t), show=lambda t: 1.0 if t < at + dur else 0.0)]


@_sounds("pop", 0.5, 0.6)
def shrink(at: float = 2.0, dur: float = 0.35) -> Move:
    """It swells for an instant and closes on itself."""
    e = resolve((0.6, -0.6, 0.75, 0.2))
    s = lambda t: max(0.0, 1 - e(_u(t, at, dur)))
    return Move(sx=s, sy=s, show=lambda t: 1.0 if t < at + dur else 0.0)


@_sounds("whoosh", 0.7, 0.5)
def topple(at: float = 2.0, dur: float = 0.9, side: str = "right") -> list[Move]:
    """It loses its balance, hangs by a corner and falls out of the frame."""
    dx, _ = _side(side)
    corner = (1.0, 1.0) if dx > 0 else (0.0, 1.0)
    def q(t: float) -> float:
        u = _u(t, at, dur * 0.55)
        return dx * (24 * u * u + 7 * math.sin(math.pi * 3 * u) * (1 - u)) + dx * 60 * max(0.0, t - at - dur * 0.55)
    return [Move(corner, turn=q), Move(y=lambda t: 2600 * (max(0.0, t - at - dur * 0.55) ** 2) / (dur * 0.45) ** 2 * 0.8, show=lambda t: 1.0 if t < at + dur * 1.15 else 0.0)]


@_sounds("rush", 0.8, 0.5)
def sucked(at: float = 2.0, dur: float = 0.5, to: tuple[float, float] = (0.0, 900.0)) -> list[Move]:
    """Something at `to` (px from where it is) swallows it: it stretches towards there, turns and disappears."""
    e = resolve("expo_in")
    k = lambda t: e(_u(t, at, dur))
    return [Move(sx=lambda t: max(0.0, 1 - k(t)) ** 1.3, sy=lambda t: max(0.0, 1 - k(t)) ** 0.7, turn=lambda t: 70 * k(t)), Move(x=lambda t: to[0] * k(t), y=lambda t: to[1] * k(t), show=lambda t: 1.0 if t < at + dur else 0.0)]


def vanish(at: float = 2.0, dur: float = 0.8, edge: str | None = "#ffb03a") -> Move:
    """Holes with a burning edge eat it."""
    return _shader(lambda: [dissolve(_Fn(lambda t: _u(t, at, dur)), edge)], lambda t: 1.0 if t < at + dur else 0.0)


# ----------------------------------------------------------------------------- loops
def headbop(bpm: float = 100, amount: float = 1.0, *, beats: Sequence[float] | None = None, offset: float = 0.0, at: float = 0.0, until: float | None = None) -> list[Move]:
    """It follows the music with its head: it sinks on each beat, to one side and then to the other, and comes up softly. For characters, logos and words."""
    beat, on = _pulse(bpm, beats, offset), _while(at, until)
    def down(t: float) -> float:
        p = beat(t)[1]
        return amount * on(t) * (0.5 + 0.5 * math.cos(TAU * p)) ** 1.4         # lowest on the beat itself, soft on top
    def tip(t: float) -> float:                                                # it goes to a side in one beat and to the other in the next
        n, p = beat(t)
        return amount * on(t) * math.cos(math.pi * (n + p))
    return [Move("bottom", sy=lambda t: 1 - 0.075 * down(t), sx=lambda t: 1 + 0.045 * down(t), turn=lambda t: 3.2 * tip(t)), Move(y=lambda t: 7 * down(t), x=lambda t: 5 * tip(t))]


def bounce(bpm: float = 100, height: float = 110, *, beats: Sequence[float] | None = None, offset: float = 0.0, at: float = 0.0, until: float | None = None) -> list[Move]:
    """A ball that touches the ground on each beat: it flattens there and stretches on the way."""
    beat, on = _pulse(bpm, beats, offset), _while(at, until)
    up = lambda t: 4 * beat(t)[1] * (1 - beat(t)[1])
    def flat(t: float) -> float:
        p = beat(t)[1]
        near = min(p, 1 - p)
        return on(t) * (0.24 * max(0.0, 1 - near / 0.11) ** 1.5 - 0.1 * max(0.0, 1 - abs(near - 0.17) / 0.1))
    return [Move("bottom", sy=lambda t: 1 - flat(t), sx=lambda t: 1 / (1 - flat(t))), Move(y=lambda t: -height * up(t) * on(t))]


def heartbeat(bpm: float = 70, amount: float = 0.14, *, beats: Sequence[float] | None = None, offset: float = 0.0, at: float = 0.0, until: float | None = None) -> Move:
    """Two beats together and a silence."""
    beat, on = _pulse(bpm, beats, offset), _while(at, until)
    hit = lambda p, c: math.exp(-(((p - c) / 0.055) ** 2)) if p < c else math.exp(-((p - c) / 0.11))
    s = lambda t: 1 + amount * on(t) * max(hit(beat(t)[1], 0.05), 0.62 * hit(beat(t)[1], 0.3))
    return Move(sx=s, sy=s)


def wiggle(speed: float = 2.0, amount: float = 1.0, *, at: float = 0.0, until: float | None = None, seed: int = 1) -> Move:
    """It is alive and does not know what to do with itself: place and turn wander, smoothly. amount 1 = 12 px and 3 degrees."""
    on = _while(at, until)
    n = lambda t, k: on(t) * amount * _noise1(t * speed, seed * 13 + k)
    return Move(x=lambda t: 12 * n(t, 1), y=lambda t: 12 * n(t, 2), turn=lambda t: 3 * n(t, 3))


def jitter(amount: float = 1.0, fps: float = 8, *, at: float = 0.0, until: float | None = None, seed: int = 1) -> Move:
    """Moved by hand between one photograph and the next: paper, stop motion, sticker."""
    on = _while(at, until)
    n = lambda t, k: on(t) * amount * _noise1(math.floor(t * fps + 1e-6) * 1.7 + 0.5, seed * 17 + k)
    return Move(x=lambda t: 5 * n(t, 1), y=lambda t: 5 * n(t, 2), turn=lambda t: 2.4 * n(t, 3))


def shake(at: float = 0.0, dur: float = 0.5, power: float = 1.0, seed: int = 2) -> Move:
    """It receives a blow, or it is about to explode: quick and in every direction, and it dies."""
    k = lambda t: power * (1 - _u(t, at, dur)) ** 1.6 if at <= t < at + dur else 0.0
    n = lambda t, i: k(t) * _noise1((t - at) * 24 + 0.5, seed * 19 + i)
    return Move(x=lambda t: 44 * n(t, 1), y=lambda t: 34 * n(t, 2), turn=lambda t: 6 * n(t, 3))


def rattle(amount: float = 1.0, *, at: float = 0.0, until: float | None = None, grow: float = 0.0, seed: int = 5) -> Move:
    """It vibrates without rest: a full washing machine, a phone. `grow`: seconds that it takes to reach all its strength."""
    on = _while(at, until, 0.05)
    n = lambda t, i: on(t) * amount * (min(1.0, max(0.0, t - at) / grow) ** 2 if grow else 1.0) * _noise1(t * 26, seed * 23 + i)
    return Move(x=lambda t: 9 * n(t, 1), y=lambda t: 9 * n(t, 2), turn=lambda t: 1.6 * n(t, 3))


def breathe(period: float = 3.4, amount: float = 0.025) -> Move:
    """Wide and tall take turns, slowly: a living thing that waits."""
    s = lambda t: math.sin(TAU * t / period)
    return Move("bottom", sx=lambda t: 1 - 0.6 * amount * s(t), sy=lambda t: 1 + amount * s(t))


def float_(height: float = 22, period: float = 3.2, turn: float = 1.6, phase: float = 0.0) -> Move:
    """It hangs in the air: up and down with a little turn that arrives later."""
    q = lambda t, late=0.0: math.sin(TAU * ((t - late) / period + phase))
    return Move(y=lambda t: height * q(t), turn=lambda t: turn * q(t, period * 0.22), x=lambda t: height * 0.3 * q(t * 0.5, 0.4))


def swing(angle: float = 14, period: float = 1.7, *, at: float = 0.0, decay: float = 0.0, hang: str = "top") -> Move:
    """It hangs from its upper edge: a sign, a medal, a lamp. With `decay` (0.6) somebody has touched it and it calms down."""
    return Move(hang, turn=lambda t: angle * (math.exp(-decay * max(0.0, t - at)) * math.cos(TAU * max(0.0, t - at) / period) if decay else math.sin(TAU * (t - at) / period)))


def rock(angle: float = 9, period: float = 0.9) -> list[Move]:
    """From one foot to the other, as a penguin or a paper doll: it turns on the corner that touches the floor."""
    q = lambda t: math.sin(TAU * t / period)
    return [Move("bottom", turn=lambda t: angle * q(t)), Move(y=lambda t: -abs(q(t)) * angle * 1.6, x=lambda t: 10 * q(t))]


def spin(speed: float = 0.25, *, at: float = 0.0, ramp: float = 0.6) -> Move:
    """It turns and turns: turns per second, negative to the left. It takes `ramp` seconds to reach its speed."""
    def q(t: float) -> float:
        w = max(0.0, t - at)
        return 360 * speed * (w * w / (2 * ramp) if ramp and w < ramp else w - ramp / 2)
    return Move(turn=q)


def orbit(rx: float = 200, ry: float | None = None, period: float = 4.0, phase: float = 0.0, depth: float = 0.25) -> list[Move]:
    """It goes around the point where it was; with `ry` smaller than `rx` it seems to go behind and come back (`depth`: how much its size changes)."""
    q, ry = (lambda t: TAU * (t / period + phase)), rx if ry is None else ry
    s = lambda t: 1 + (depth * math.sin(q(t)) if ry != rx else 0.0)
    return [Move(sx=s, sy=s), Move(x=lambda t: rx * math.cos(q(t)), y=lambda t: ry * math.sin(q(t)))]


def sway(angle: float = 9, period: float = 2.8, root: str = "bottom") -> Move:
    """It bends from its base as a plant in the wind; it does not turn as a board."""
    return _bent(lambda box: [bend(_Fn(lambda t: angle * (math.sin(TAU * t / period) + 0.35 * math.sin(TAU * t / period * 2.3 + 1))), "y", root)])


def ripple(amount: float = 12, length: float = 360, speed: float = 0.8) -> Move:
    """A wave runs along it: letters over water, a banner."""
    return _bent(lambda box: [wave(amount, length, speed)])


def scribble(amount: float = 4, fps: float = 8) -> Move:
    """Its outline is drawn again several times per second, always a little different."""
    return _bent(lambda box: [tremble(amount, 90, fps)])


def hover3d(angle: float = 14, period: float = 4.4, phase: float = 0.0) -> Move:
    """A card that floats in front of the camera and shows its sides: false 3D with true perspective."""
    q = lambda k, p: _Fn(lambda t: angle * k * math.sin(TAU * (t / period + phase) + p))
    return _bent(lambda box: [tilt(rx=q(0.55, 1.4), ry=q(1.0, 0.0))])


def spin3d(at: float = 0.0, dur: float = 1.0, turns: float = 1.0) -> Move:
    """One turn on its vertical axis, as a coin. Letters are seen from behind half way."""
    e = resolve("smooth")
    return _bent(lambda box: [tilt(ry=_Fn(lambda t: 360 * turns * e(_u(t, at, dur))))])


def _bent(warps: Callable[[Extent], list[Any]]) -> Move:
    return Move(wrap=lambda e, box, id: Deform(id, [e], *warps(box), box=box))


# ----------------------------------------------------------------------------- accents
@_sounds("thump", 0.0, 0.5)
def punch(at: float = 0.5, amount: float = 0.22, dur: float = 0.45) -> Move:
    """It grows at once on a word and comes back slowly."""
    e = resolve("out")
    s = lambda t: 1 + amount * (_u(t, at, 0.05) if t < at + 0.05 else 1 - e(_u(t, at + 0.05, dur - 0.05)))
    return Move(sx=s, sy=s)


@_sounds("glass", 0.2, 0.7)
def tada(at: float = 0.5, dur: float = 0.8) -> Move:
    """It shrinks, grows and trembles with joy: here it is."""
    def s(t: float) -> float:
        u = _u(t, at, dur)
        return 1 - 0.1 * math.sin(math.pi * u / 0.2) if u < 0.2 else 1 + 0.14 * math.sin(math.pi * min(1.0, (u - 0.2) / 0.8)) ** 0.6
    return Move(sx=s, sy=s, turn=lambda t: 5 * math.sin(TAU * 5 * (t - at)) * math.sin(math.pi * _u(t, at + dur * 0.2, dur * 0.8)))


@_sounds("boing")
def rubber(at: float = 0.5, amount: float = 0.34) -> Move:
    """Pulled to the sides and let go: wide and tall take turns until it calms down."""
    k = lambda t: amount * math.exp(-5.2 * (t - at)) * math.sin(TAU * 2.7 * (t - at)) if t > at else 0.0
    return Move(sx=lambda t: 1 + k(t), sy=lambda t: 1 / (1 + k(t)))


@_sounds("boing", 0.0, 0.7)
def jello(at: float = 0.5, amount: float = 26) -> Move:
    """Somebody touched the pudding: the base stays and the rest comes and goes."""
    return _bent(lambda box: [bend(_Fn(lambda t: amount * _ring(t - at, 2.8, 3.6)), "y"), squash(_Fn(lambda t: 0.12 * _ring(t - at, 5.6, 4)))])


@_sounds("clack", 0.0, 0.5)
def nope(at: float = 0.5, dur: float = 0.5, amount: float = 34) -> Move:
    """No, no, no: from side to side, as a password that is wrong."""
    k = lambda t: math.sin(TAU * 3 * _u(t, at, dur)) * (1 - _u(t, at, dur)) ** 0.8
    return Move(x=lambda t: amount * k(t), turn=lambda t: 2.5 * k(t))


@_sounds("thump", 0.7, 0.6)
def hop(at: float = 0.5, height: float = 190, dur: float = 0.75, turn: float = 0.0) -> list[Move]:
    """It crouches, jumps, stretches in the air, lands and flattens. `at` is the start; it lands at 70 % of `dur`. `turn=360` for a somersault."""
    a, b = at + dur * 0.24, at + dur * 0.7
    def flat(t: float) -> float:
        if t < at or t > at + dur * 1.5:
            return 0.0
        if t < a:
            return 0.24 * math.sin(math.pi / 2 * _u(t, at, dur * 0.17))
        if t < b:
            u = _u(t, a, b - a)
            return 0.24 - 0.44 * u / 0.18 if u < 0.18 else -0.2 * abs(1 - 2 * u) ** 1.2
        return 0.28 * math.exp(-11 * (t - b)) * math.cos(TAU * 2.6 * (t - b))
    up = lambda t: 4 * height * _u(t, a, b - a) * (1 - _u(t, a, b - a))
    return [Move("bottom", sy=lambda t: 1 - flat(t), sx=lambda t: 1 / (1 - flat(t))), Move(turn=lambda t: turn * resolve("in_out")(_u(t, a, b - a)) if t < b else 0.0), Move(y=lambda t: -up(t))]


@_sounds("thump")
def hit(at: float = 0.5, side: str = "left", power: float = 1.0) -> list[Move]:
    """Something strikes it from one side: it flies back a little, turns and returns to its place as a spring."""
    dx, dy = _side(side)
    k = lambda t: power * math.exp(-6 * (t - at)) * math.sin(TAU * 1.7 * (t - at)) if t > at else 0.0
    return [Move("bottom", turn=lambda t: -13 * dx * k(t), sx=lambda t: 1 - 0.16 * abs(k(t) * dx)), Move(x=lambda t: -130 * dx * k(t), y=lambda t: -130 * dy * k(t))]


@_sounds("boing", 1.0, 0.8)
def tug(at: float = 0.5, dur: float = 0.5, point: tuple[float, float] = (1.0, 0.5), dx: float = 160, dy: float = -40, radius: float = 200) -> Move:
    """Somebody takes a corner (u, v of its box), pulls and lets go: only that part stretches, and then it whips back."""
    def k(t: float) -> float:
        return resolve("out")(_u(t, at, dur)) if t < at + dur else math.exp(-7 * (t - at - dur)) * math.cos(TAU * 4 * (t - at - dur))
    return _bent(lambda box: [pull(point, _Fn(lambda t: dx * k(t)), _Fn(lambda t: dy * k(t)), radius)])


def whirl(at: float = 0.5, dur: float = 1.0, angle: float = 260) -> Move:
    """Its centre is wound and unwound, as something that goes down the drain and thinks better of it."""
    return _bent(lambda box: [twist(_Fn(lambda t: angle * math.sin(math.pi * _u(t, at, dur)) ** 2 if t < at + dur else 0.0))])


def blink(at: float = 0.5, times: int = 3, gap: float = 0.09) -> Move:
    """It disappears and comes back `times` times: a warning, a hit in an old game."""
    return Move(show=lambda t: 0.0 if at <= t < at + 2 * gap * times and math.floor((t - at) / gap + 1e-6) % 2 == 0 else 1.0)


def flash(at: float = 0.5, dur: float = 0.3, color: str = "#ffffff") -> Move:
    """It burns in one colour at the instant of a blow and recovers its own."""
    return _shader(lambda: [grade(tint=color, mix=_Fn(lambda t: (1 - _u(t, at, dur)) ** 2 if t >= at else 0.0))])


ENTRANCES = (pop, slam, drop, swoosh, spin_in, unfold, stretch_in, roll_in, flip_in, glitch_in, appear)
EXITS = (leave, shrink, topple, sucked, vanish)
LOOPS = (headbop, bounce, heartbeat, wiggle, jitter, rattle, breathe, float_, swing, rock, spin, orbit, sway, ripple, scribble, hover3d)
ACCENTS = (punch, tada, rubber, jello, nope, hop, hit, shake, tug, whirl, spin3d, blink, flash)
MOVES: dict[str, Callable[..., Any]] = {f.__name__.rstrip("_"): f for f in (*ENTRANCES, *EXITS, *LOOPS, *ACCENTS)}


__all__ = ["MOVES", "Move", "animate", "appear", "beats", "blink", "bounce", "breathe", "drop", "flash", "flip_in", "float_",
           "glitch_in", "headbop", "heartbeat", "hit", "hop", "hover3d", "jello", "jitter", "leave", "nope", "orbit", "pop", "punch",
           "rattle", "ripple", "rock", "roll_in", "rubber", "scribble", "shake", "shrink", "slam", "spin", "spin3d", "spin_in",
           "stretch_in", "sucked", "sway", "swing", "swoosh", "tada", "topple", "tug", "unfold", "vanish", "whirl", "wiggle"]
