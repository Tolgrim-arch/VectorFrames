"""How a painted person moves over the floor: walk, run, sit, stand up, jump and dance. `Painted` uses it; you call its methods.

    leo = Painted("leo", x=200, size=1.3).walk(800, at=0.4).sit(at=3.2, height=230)

Everything is a function of time. The feet decide: a planted foot stays where it is while the body passes over it, and hip, knee and ankle
are solved from there, so nobody slides. Lengths are those of a person at size 1 (about 700 px tall), angles are degrees.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from typing import Any

from vectorframes.animation import Anim

JOINT, ANKLE, GRAVITY = 30, 22, 2600.0                                        # the hip under the waist line; the ankle over the floor


class Fn(Anim):
    """An animation that is a function of the time."""

    def __init__(self, fn: Callable[[float], float]) -> None:
        super().__init__([])
        self.fn = fn

    def value(self, t: float) -> float:
        return self.fn(t)


def ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


@dataclass
class State:
    """x: the body to one side. drop: how much the hip goes down (negative: up). feet: (x, height, pitch) of each one, left and right of the screen."""

    x: float = 0.0
    drop: float = 0.0
    lean: float = 0.0
    swing: float = 0.0        # the arms, -1 to 1: the one on the left goes forward with 1
    bent: float = 0.0         # how much the forearms bend forward
    knees: int = 0            # where they point: 1 right, -1 left, 0 each one to its side
    feet: tuple[tuple[float, float, float], ...] = ((-20.0, 0.0, 0.0), (20.0, 0.0, 0.0))

    def to(self, o: State, w: float) -> State:
        if w <= 0:
            return self
        m = lambda a, b: a + (b - a) * w
        return State(m(self.x, o.x), m(self.drop, o.drop), m(self.lean, o.lean), m(self.swing, o.swing), m(self.bent, o.bent), o.knees, tuple(tuple(m(a, b) for a, b in zip(p, q, strict=True)) for p, q in zip(self.feet, o.feet, strict=True)))


@dataclass
class Move:
    kind: str
    at: float
    until: float
    side: int = 1
    v: dict[str, float] = field(default_factory=dict)


class Gait:
    def __init__(self, stand: tuple[float, float], leg: float, moves: list[Move], hip: float = 13, thigh: float = 0.49) -> None:
        self.stand, self.moves = State(feet=((stand[0], 0.0, 0.0), (stand[1], 0.0, 0.0)), drop=3), sorted(moves, key=lambda m: m.at)
        self.hip = hip                                                         # each leg hangs this far from the middle
        self.long = leg - JOINT - ANKLE
        self.thigh, self.shin = self.long * thigh, self.long * (1 - thigh)
        self._last: tuple[float, State] | None = None
        for a, b in zip(self.moves, self.moves[1:], strict=False):
            if b.at < min(a.until, 1e8) - 1e-6 and a.kind != "sit":
                raise ValueError(f"{b.kind} at {b.at:g} s begins before {a.kind} ends, at {a.until:g} s")
            if a.kind == "sit":
                a.until = min(a.until, b.at)

    # -- where the body is ------------------------------------------------------
    def travel(self, t: float) -> float:
        """How far the person has gone, in px of the scene."""
        return sum(m.v["go"] * self._gone(m, t) for m in self.moves if m.kind == "walk" and not m.v["spot"])

    @staticmethod
    def _gone(m: Move, t: float) -> float:
        """0 to 1: it starts and stops softly, and in between the speed does not change."""
        if m.v["spot"]:
            return (t - m.at) / (m.until - m.at)
        a = min(0.3, (m.until - m.at) / 3)
        u, n = min(max(t - m.at, 0.0), m.until - m.at), m.until - m.at
        return (u * u / (2 * a) if u < a else u - a / 2 if u < n - a else n - a - (n - u) ** 2 / (2 * a)) / (n - a)

    def state(self, t: float) -> State:
        if self._last and self._last[0] == t:
            return self._last[1]
        s = self.stand
        for m in self.moves:
            if t >= m.at or (m.kind == "walk" and m.v["spot"]):
                s = getattr(self, f"_{m.kind}")(m, t, s)
        self._last = (t, s)
        return s

    def _walk(self, m: Move, t: float, s: State) -> State:
        run, d = bool(m.v["run"]), 0.36 if m.v["run"] else 0.6                # d: the part of the cycle that a foot is on the floor
        w = (1 - ease((t - m.until) / 0.24)) if m.v["spot"] else min(ease((t - m.at) / 0.24), ease((m.until - t) / 0.24 + (0.0 if t < m.until else -9)))
        turn, reach = m.v["cycles"] * self._gone(m, t), m.v["step"] * d
        feet, drops = [], []
        for n, offset in enumerate((0.0, 0.5)):
            p = (turn + offset + 0.5 * d) % 1.0
            if p < d:
                u = p / d
                x, up, tip = reach * (1 - 2 * u), 0.0, -14 * max(0.0, 1 - u * 5) + 34 * max(0.0, u - 0.72) / 0.28
                drops.append(self.long - math.sqrt(max(1.0, self.long ** 2 - (x * (0.75 if u > 0.72 else 0.92)) ** 2)))
            else:
                u = (p - d) / (1 - d)
                x, up, tip = -reach * math.cos(math.pi * u), (96 if run else 26) * math.sin(math.pi * u ** 0.8), 34 + (-14 - 34) * ease(u)
            feet.append((m.side * x + (0.6 if n else -0.6) * self.hip, up + 40 * max(0.0, math.sin(math.radians(tip))), m.side * tip))
        air = math.sin(2 * math.pi * ((2 * turn) % 1.0) + (0.2 if run else 0))
        drop = (max(drops) if drops else 6) + 4 if not run else 20 - 16 * air
        return s.to(State(0, drop, m.side * (9 if run else 2.5), m.side * (1.0 if run else 0.75) * math.cos(2 * math.pi * turn), 1.0 if run else 0.22, m.side, tuple(feet)), w)

    def _sit(self, m: Move, t: float, s: State) -> State:
        """The feet stay on the floor in front of the seat."""
        w = ease((t - m.at) / 0.5) if m.at > 0 else 1.0
        w *= 1.0 if t < m.until else 1 - ease((t - m.until) / 0.42)
        drop = self.long + ANKLE - m.v["height"]
        far = self.thigh * 0.98
        return s.to(replace(self.stand, drop=drop, lean=m.side * 13 * math.sin(math.pi * w) if w < 1 else 0, knees=m.side, feet=tuple((m.side * (far + (14 if n == (m.side < 0) else -18)), 0.0, 0.0) for n in (0, 1))), w)

    def _jump(self, m: Move, t: float, s: State) -> State:
        u, h = t - m.at, m.v["height"]
        fly = 2 * math.sqrt(2 * h / GRAVITY)
        up, bend = 0.0, 0.0
        if u < 0.26:
            bend = 46 * (ease(u / 0.18) if u < 0.18 else 1 - ease((u - 0.18) / 0.08))
        elif u < 0.26 + fly:
            k = (u - 0.26) / fly
            up = 4 * h * k * (1 - k)
        else:
            k = u - 0.26 - fly
            bend = 40 * (ease(k / 0.09) if k < 0.09 else 1 - ease((k - 0.09) / 0.26))
        tuck, tip = 0.16 * up, 30 * ease(up / 40)
        feet = tuple((x * (1 + 0.4 * ease(up / h)), y + up * 0.92 + tuck, p + (tip if n else -tip)) for n, (x, y, p) in enumerate(s.feet))
        return replace(s, drop=s.drop + bend - up, feet=feet) if up or bend else s

    def _dance(self, m: Move, t: float, s: State) -> State:
        """The weight goes from one foot to the other, one side per beat, and the free heel goes up."""
        w = (ease((t - m.at) / 0.25) if m.at > 0 else 1.0) * (1.0 if t < m.until else 1 - ease((t - m.until) / 0.25))
        b = (t - m.at) / m.v["beat"]
        side, down = math.sin(math.pi * b), math.cos(2 * math.pi * b)
        a, z = self.stand.feet[0][0] - 6, self.stand.feet[1][0] + 6
        free = lambda k: ease((k - 0.2) / 0.8)
        feet = ((a, 30 * free(side), -26 * free(side)), (z, 30 * free(-side), 26 * free(-side)))
        return s.to(State(26 * side, 12 + 9 * down, -5 * side, 0.7 * side, 0.7, 0, feet), w)

    # -- the joints ----------------------------------------------------------------
    def leg(self, n: int, hip: float, t: float) -> tuple[float, float, float]:
        """Rotation of thigh, shin and foot, each one inside the one before."""
        s = self.state(t)
        x, up, tip = s.feet[n]
        dx, dy = x - s.x - hip, self.long - s.drop - up
        d = max(abs(self.thigh - self.shin) + 1, min(self.long - 0.05, math.hypot(dx, dy)))
        a = math.acos(max(-1.0, min(1.0, (self.thigh ** 2 + d * d - self.shin ** 2) / (2 * self.thigh * d))))
        bend = s.knees or (1 if n else -1)
        base = math.atan2(-dx, dy)
        first = base - bend * a
        kx, ky = -math.sin(first) * self.thigh, math.cos(first) * self.thigh
        ex, ey = -math.sin(base) * d, math.cos(base) * d
        second = math.atan2(-(ex - kx), ey - ky)
        return math.degrees(first), math.degrees(second - first), tip - math.degrees(second)

    def anim(self, fn: Callable[[State], Any]) -> Fn:
        return Fn(lambda t: float(fn(self.state(t))))
