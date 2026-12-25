"""Animation primitives: keyframes, After-Effects-like expressions (wiggle, loop) and stagger.

A property is animated by one `Anim`: an ordered list of keyframes plus optional
modifiers. Everything is a pure function of time, so the same value is produced in
the Python preview and in the baked HyperFrames runtime.
"""

from __future__ import annotations

import functools
import math
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Any

from vectorframes.easing import EaseFn, resolve


@dataclass
class Key:
    t: float
    value: float
    ease: Any = "out"  # easing used to arrive at this key (preset, bezier tuple or callable)


@dataclass
class Anim:
    """Keyframed scalar with optional loop and wiggle (AE `loopOut` / `wiggle`)."""

    keys: list[Key] = field(default_factory=list)
    loop: str | None = None  # None | "cycle" | "pingpong"
    wiggle: tuple[float, float, int] | None = None  # (frequency Hz, amplitude, seed)

    def __post_init__(self) -> None:
        self.keys.sort(key=lambda k: k.t)
        self._eases: list[EaseFn] = [resolve(k.ease) for k in self.keys]
        if self.loop not in (None, "cycle", "pingpong"):
            raise ValueError("loop must be None, 'cycle' or 'pingpong'")

    def _base(self, t: float) -> float:
        ks = self.keys
        if not ks:
            return 0.0
        if len(ks) > 1 and self.loop and t > ks[-1].t:
            t0, t1 = ks[0].t, ks[-1].t
            span = max(1e-9, t1 - t0)
            n, r = divmod(t - t0, span)
            t = t0 + (span - r if self.loop == "pingpong" and int(n) % 2 else r)
        if t <= ks[0].t:
            return ks[0].value
        if t >= ks[-1].t:
            return ks[-1].value
        for i in range(len(ks) - 1):
            a, b = ks[i], ks[i + 1]
            if a.t <= t <= b.t:
                u = (t - a.t) / max(1e-9, b.t - a.t)
                return a.value + (b.value - a.value) * self._eases[i + 1](u)
        return ks[-1].value

    def value(self, t: float) -> float:
        v = self._base(t)
        if self.wiggle:
            freq, amp, seed = self.wiggle
            v += amp * _noise1(t * freq, seed)
        return v


class Layered(Anim):
    """Several animations on one property: `base` plus what each layer adds to its `rest` value.

    Lets a jump, a breathing loop and a camera drift share `y` without merging keyframes by hand.
    """

    def __init__(self, base: Any = 0.0, *layers: Anim, rest: float = 0.0) -> None:
        super().__init__([])
        self.base, self.layers, self.rest = base, list(layers), rest

    def value(self, t: float) -> float:
        b = self.base.value(t) if isinstance(self.base, Anim) else float(self.base)
        return b + sum(a.value(t) - self.rest for a in self.layers)


class Fn(Anim):
    """An animation that is a function of the time."""

    def __init__(self, fn: Callable[[float], float]) -> None:
        super().__init__([])
        self.fn = fn

    def value(self, t: float) -> float:
        return self.fn(t)


class _Along(Anim):
    def __init__(self, d: str, progress: Anim, axis: int) -> None:
        super().__init__([])
        self.d, self.progress, self.axis = d, progress, axis

    def value(self, t: float) -> float:
        from vectorframes.pathmath import point_at

        return point_at(self.d, self.progress.value(t))[self.axis]


def along(d: str, *pairs: Sequence[Any]) -> tuple[Anim, Anim, Anim]:
    """Move along an SVG path: x, y, rotation = along(d, (0, 0), (2, 1, "smooth")); values are fractions of the path."""
    progress = keys(*pairs)
    return _Along(d, progress, 0), _Along(d, progress, 1), _Along(d, progress, 2)


@functools.lru_cache(maxsize=1 << 17)
def _corner(k: int) -> float:
    return random.Random(k).uniform(-1, 1)                                     # to start a generator costs more than all the rest: water and smoke ask for the same corners thousands of times


def _noise1(x: float, seed: int) -> float:
    """Smooth deterministic 1D value noise in [-1, 1] (AE wiggle-like, seeded)."""
    i = math.floor(x)
    f = x - i
    a, b = _corner(seed * 1_000_003 + i), _corner(seed * 1_000_003 + i + 1)
    s = f * f * (3 - 2 * f)
    return a + (b - a) * s


# ----------------------------------------------------------------------------- helpers
def keys(*pairs: Sequence[Any]) -> Anim:
    """keys((t, v), (t, v, ease), ...) -> Anim."""
    return Anim([Key(*p) for p in pairs])


def wiggle(freq: float, amp: float, *, seed: int = 1, base: float = 0.0) -> Anim:
    """Organic deterministic jitter around `base` (AE `wiggle(freq, amp)`)."""
    return Anim([Key(0.0, base)], wiggle=(freq, amp, seed))


def loop(*pairs: Sequence[Any], mode: str = "cycle") -> Anim:
    """Keyframes that repeat forever after the last key (AE `loopOut`)."""
    return Anim([Key(*p) for p in pairs], loop=mode)


def wave(period: float, amp: float, *, phase: float = 0.0, base: float = 0.0) -> Anim:
    """A sine around `base` that never stops: steam, a lantern, a curtain, something that floats. phase: from 0 to 1, where in the wave it begins.
    It repeats without a jump if the picture lasts a whole number of periods: wave(D / 2, 6)."""
    if period <= 0:
        raise ValueError("the period of a wave is in seconds, above 0")
    return Fn(lambda t: base + amp * math.sin(2 * math.pi * (t / period + phase)))


def formula(fn: Callable[[float], float]) -> Anim:
    """Any function of the time in seconds as an animation: x=formula(lambda t: 540 + 90 * math.cos(t)). It must depend on t alone."""
    return Fn(fn)


def pop_in(t0: float, *, dur: float = 0.45, ease: Any = "punch", start: float = 0.0, end: float = 1.0) -> Anim:
    """Scale pop: start -> end with an overshoot ease."""
    return Anim([Key(t0, start), Key(t0 + dur, end, ease)])


def stagger(n: int, t0: float, step: float) -> list[float]:
    """Start times for n elements offset by `step` seconds (AE text/shape stagger)."""
    return [round(t0 + i * step, 4) for i in range(n)]
