"""What the whole body does with each pose of `irasuto.py`: who celebrates jumps, who is ashamed shrinks, who points steps and leans that way.

    leo.pose("cheer", at=1.2)                              # the arms of the pose, and with them the jump
    leo.pose("point", at=3, body="rest")                   # only the arms; body= takes the body of any other pose, or an Act(...) of your own
    Irasuto("leo", acting=0)                               # nobody moves but the arms: somebody whose legs are behind a desk

An `Act` is measured in px of a person of size 1 and in degrees, and every body gets its own: the legs of a child bend less, a grandmother hops where a girl jumps.
Before each act there is an impulse the other way (`irasuto_life.WIND` seconds, that end when the act begins), and the parts do not arrive together: the hip, the back, the head.
The feet stay on the floor unless an act lifts them, and they step to their new place. Walking, sitting and jumping (`gait.py`) come first: meanwhile an act moves only from the waist up.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import Any

from vectorframes.gait import GRAVITY, Gait, Move, State, ease
from vectorframes.irasuto_life import before

Foot = tuple[float, float, float]
FLAT: Foot = (0.0, 0.0, 0.0)


@dataclass(frozen=True)
class Act:
    """lean: degrees from the waist, to the right of the screen. x, drop: where the hip goes, to the right and down. left, right: each foot, (outwards, how high, degrees the heel is up).
    knees: 1 out, -1 in, 0 to us. nod: degrees of the head. duck: the head sinks between the shoulders. rise: the shoulders go up. sink: the chest folds forward, towards us.
    hop: how high they jump, again and again, or as many times as `times`. air: the feet while they are up, as in left and right. beat: (seconds, {what: how much}), a movement that goes on."""

    lean: float = 0.0
    x: float = 0.0
    drop: float = 0.0
    left: Foot = FLAT
    right: Foot = FLAT
    knees: tuple[float, float] = (1.0, 1.0)
    nod: float = 0.0
    duck: float = 0.0
    rise: float = 0.0
    sink: float = 0.0
    hop: float = 0.0
    times: int = 0
    air: tuple[Foot, Foot] = (FLAT, FLAT)
    beat: tuple[float, dict[str, float]] | None = None


NAMES = ("lean", "x", "drop", "nod", "duck", "rise", "sink", "lx", "lh", "lt", "rx", "rh", "rt", "kl", "kr")
AT = {n: k for k, n in enumerate(NAMES)}
UPPER = ("nod", "duck", "rise", "sink")
STILL = Act()
_TIP = 26.0                                                                    # the heel of who stands on tiptoe
_BOUNCE = (0.62, {"drop": 5.0})
ARRIVES = {"lean": 0.03, "sink": 0.04, "duck": 0.06, "nod": 0.1}                # seconds after the hip: a body does not move in one piece

ACTS: dict[str, Act] = {
    "rest": STILL, "hold": STILL,
    # -- joy: they leave the floor
    "cheer": Act(hop=96, drop=3, left=(4, 0, 0), right=(4, 0, 0), air=((10, 46, 62), (16, 6, 34)), nod=-3),
    "banzai": Act(hop=112, drop=3, left=(6, 0, 0), right=(6, 0, 0), air=((40, 20, 36), (40, 20, 36))),
    "punch": Act(lean=-5, x=4, hop=104, times=1, left=(2, 0, 20), right=(8, 0, 0), air=((8, 62, 66), (8, 0, 34)), nod=-5),
    "guts": Act(drop=26, sink=6, left=(15, 0, 0), right=(15, 0, 0), beat=(0.7, {"drop": 6, "sink": 3})),
    "double_peace": Act(lean=6, x=-5, drop=16, left=(6, 0, 0), right=(12, 0, 24), nod=7, beat=(1.0, {"lean": 3, "nod": 3})),
    "peace": Act(lean=-8, x=-10, drop=4, left=(-8, 0, 0), right=(10, 62, 78), knees=(1, 0.9), nod=-7),
    "clap": Act(drop=8, sink=4, left=(2, 0, 0), right=(2, 0, 0), beat=(0.5, {"drop": 5, "lean": 2})),
    "rock": Act(lean=-9, x=6, drop=24, left=(30, 0, 0), right=(24, 0, 0), nod=6, beat=(0.5, {"nod": 6, "sink": 5, "drop": 4})),
    "thumb": Act(lean=6, x=12, drop=5, left=(4, 0, 26), nod=-5), "like": Act(lean=7, x=13, drop=6, left=(6, 0, 30), nod=-6), "ok": Act(lean=5, x=10, drop=4, left=(3, 0, 22), nod=7),
    "three": Act(lean=-5, x=-9, drop=4, right=(5, 0, 24), nod=-5),
    # -- to show something: the body goes where the hand goes
    "wave": Act(lean=-5, x=-10, drop=4, right=(6, 0, 26), nod=5, beat=(1.0, {"lean": 2.4})),
    "point": Act(lean=15, x=26, drop=14, left=(12, 0, 34), right=(40, 0, 0), knees=(0.4, 1), nod=-6),
    "point_up": Act(lean=-4, x=4, drop=-15, left=(-4, 0, _TIP), right=(-4, 0, _TIP), nod=-7),
    "explain": Act(drop=2, sink=3, left=(6, 0, 0), right=(6, 0, 0), beat=(2.2, {"lean": 3, "x": 6, "nod": 2})),
    "present": Act(lean=-7, x=-11, drop=3, right=(14, 0, 20), nod=6), "invite": Act(lean=11, x=6, drop=12, sink=8, duck=4, left=(-4, 0, 30), right=(12, 0, 0), nod=5),
    "offer": Act(drop=18, sink=16, duck=8, left=(-4, 0, 0), right=(-4, 0, 0), knees=(0, 0), nod=4), "serve": Act(lean=-6, x=-8, drop=6, right=(12, 0, 0), nod=4),
    "stop": Act(lean=-7, x=-6, drop=22, left=(28, 0, 0), right=(16, 0, 0), nod=3), "no": Act(drop=20, sink=4, left=(24, 0, 0), right=(24, 0, 0), beat=(0.9, {"nod": 5})),
    "grab": Act(lean=17, x=24, drop=22, left=(16, 0, 40), right=(42, 0, 0), knees=(0.4, 1), nod=-5),
    "grab_up": Act(lean=8, x=14, drop=-17, left=(4, 46, 60), right=(-10, 0, _TIP + 4), knees=(0.8, 1), nod=8), "lean_on": Act(lean=15, x=-6, drop=5, left=(-58, 0, 48), right=(2, 0, 0), knees=(0.5, 1), nod=-8),
    # -- to think and to talk to oneself: the weight on one leg
    "think": Act(lean=-6, x=-12, drop=5, right=(6, 0, 26), nod=7), "ponder": Act(lean=-5, x=-12, drop=5, sink=5, duck=5, right=(-34, 0, 44), nod=8), "chin": Act(lean=6, x=12, drop=5, left=(6, 0, 26), nod=6),
    "phone": Act(lean=-5, x=-12, drop=5, right=(-40, 0, 46), nod=8), "crossed": Act(lean=-3, x=-6, drop=5, duck=-3, left=(8, 0, 0), right=(16, 0, 0), nod=-4, beat=(0.6, {"rt": 9})),
    "hips": Act(lean=-3, x=-9, drop=4, duck=-3, left=(8, 0, 0), right=(18, 0, 0), nod=3), "scratch_head": Act(lean=-7, x=-12, drop=9, right=(8, 0, 26), knees=(1, -1), nod=10), "type": Act(sink=12, duck=8, drop=4),
    "shrug": Act(drop=11, rise=15, duck=9, left=(8, 0, 0), right=(8, 0, 0), nod=8), "salute": Act(drop=1, sink=-5, left=(-15, 0, 0), right=(-15, 0, 0)),
    "shush": Act(lean=8, x=6, drop=30, rise=7, duck=9, sink=6, left=(6, 0, 22), right=(8, 0, 22), nod=4), "clasp": Act(drop=3, rise=5, left=(-13, 0, 0), right=(-13, 0, 0), nod=5, beat=(1.3, {"lean": 2.4})),
    "pray": Act(drop=22, sink=14, duck=9, left=(-12, 0, 0), right=(-12, 0, 0), knees=(0, 0)),
    # -- shame, fear and defeat: they take less room
    "shy": Act(lean=-5, drop=36, rise=17, duck=16, sink=14, left=(5, 0, 0), right=(9, 0, 22), knees=(-0.9, -1), nod=11, beat=(1.5, {"lean": 3.4, "x": 3})),
    "cheeks": Act(lean=4, drop=24, rise=8, duck=7, sink=4, left=(6, 0, 0), right=(8, 0, 20), knees=(-0.8, -1), nod=6, beat=(1.2, {"lean": 3})),
    "cover_mouth": Act(lean=-8, x=-8, drop=14, rise=7, duck=5, left=(2, 0, 0), right=(10, 0, 22), knees=(0.3, -1), nod=-3),
    "facepalm": Act(lean=5, drop=16, rise=4, duck=13, sink=14, left=(2, 0, 0), right=(2, 0, 0), knees=(0, 0), nod=5),
    "despair": Act(drop=58, sink=16, duck=15, rise=4, left=(14, 0, 0), right=(14, 0, 0), knees=(-1, -1), beat=(0.34, {"lean": 1.8})),
    "cover": Act(drop=88, sink=20, duck=16, left=(8, 0, 0), right=(8, 0, 0), knees=(-0.8, -0.8), beat=(0.16, {"x": 1.6})),
    "bow": Act(drop=5, sink=52, duck=32, left=(-14, 0, 0), right=(-14, 0, 0), knees=(0, 0)),
    "sulk": Act(drop=112, sink=26, duck=14, rise=4, left=(-9, 0, 0), right=(-9, 0, 0), knees=(0.35, 0.35), nod=9),
    # -- against somebody, or out of surprise
    "scold": Act(lean=15, x=6, drop=8, sink=5, left=(6, 0, 28), right=(26, 0, 0), knees=(0.5, 1), nod=-4, beat=(0.8, {"lean": 2, "nod": 3})),
    "startled": Act(lean=-11, x=-14, drop=10, rise=12, duck=6, left=(18, 0, 0), right=(12, 58, 40), hop=46, times=1, air=((14, 22, 30), (6, 10, 10)), nod=-4),
}
# what a feeling does to somebody who stands with the arms down; a pose has more to say and wins
MOODS: dict[str, Act] = {
    **dict.fromkeys(("embarrassed", "flushed", "blushing", "flustered", "sheepish"), replace(ACTS["shy"], drop=26, rise=12, duck=12, sink=9)),
    "excited": Act(hop=34, times=2, air=((4, 8, 30), (4, 8, 30))), "delighted": Act(hop=40, times=2, air=((4, 12, 34), (4, 4, 26))), "surprised": Act(lean=-3, hop=20, times=1, rise=6, air=((2, 0, 20), (2, 0, 20))),
    **dict.fromkeys(("scared", "panicked", "shivering"), Act(drop=22, rise=13, duck=11, sink=6, left=(4, 0, 0), right=(4, 0, 0), knees=(-0.9, -0.9), beat=(0.16, {"x": 1.3}))),
    **dict.fromkeys(("sad", "gloomy", "dejected", "tired", "exhausted", "queasy"), Act(drop=9, sink=15, duck=12, rise=-3, left=(-3, 0, 0), right=(-3, 0, 0), knees=(0, 0))), "crying": Act(drop=14, sink=12, duck=9, rise=6, knees=(-0.5, -0.5), beat=(0.5, {"rise": 3})),
    **dict.fromkeys(("proud", "arrogant", "smug"), Act(lean=-4, x=-5, sink=-7, duck=-4, left=(8, 0, 0), right=(12, 0, 0))),
    **dict.fromkeys(("angry", "furious", "enraged", "stern"), Act(drop=12, rise=7, duck=5, sink=5, left=(17, 0, 0), right=(17, 0, 0))), "determined": Act(drop=10, left=(12, 0, 0), right=(12, 0, 0)), "curious": Act(lean=9, x=6, drop=4, left=(4, 0, 22)),
}
VIGOUR = {"heavy": 0.5, "sturdy": 0.66, "stout": 0.5, "bony": 0.7, "pregnant": 0.0, "curvy": 0.8, "muscular": 1.1}          # how high a body jumps


def vector(a: Act) -> tuple[float, ...]:
    return (a.lean, a.x, a.drop, a.nod, a.duck, a.rise, a.sink, *a.left, *a.right, *a.knees)


def fly(h: float) -> float:
    """Seconds in the air of a jump of h px."""
    return 2 * math.sqrt(2 * h / GRAVITY)


CROUCH, LAND = 0.26, 0.3                                                       # seconds before and after the flight


def apex(name: str, vigour: float = 1.0) -> float:
    """Seconds from the start of a pose to the best moment for a still picture of it: up in the air, or settled."""
    a = ACTS[name]
    return CROUCH + fly(a.hop * vigour) / 2 if a.hop * vigour > 8 and a.times == 0 else 0.9


def _spring(u: float) -> float:
    """From 0 to 1 in some 0.4 s, past its place by a little: the weight of a body."""
    return 1 - math.exp(-9.5 * u) * (math.cos(11 * u) + 9.5 / 11 * math.sin(11 * u)) if u > 0 else 0.0


@dataclass
class _Row:
    at: float
    act: Act
    until: float
    was: tuple[float, ...]
    hops: list[float]
    step: float                                                                # how much of the way each foot walks through the air
    wind: tuple[float, ...] = ()                                               # the impulse before it: how far each number goes the other way,
    early: float = 0.0                                                         # and how many seconds before `at` it begins


class Acting(Gait):
    """The gait of a person with what the poses do to the body on top of it."""

    def __init__(self, stand: tuple[float, float], leg: float, moves: list[Move], hip: float, rows: Sequence[tuple[float, Act]], *, wide: float = 25.0, side: bool = False, bows: float = 0.0, much: float = 1.0, vigour: float = 1.0, legs: bool = True, span: float = 0.0, repeats: bool = False, life: float = 1.0) -> None:
        """rows: since when, which act. wide: half the thickness of a thigh. side: both feet point to the right. bows: how much of the chest that folds is seen as a lean, from the side. much: 0 to 1, how much of it is done. legs: False for who has none to move. span, repeats: the picture begins again after `span` s, and so do the movements that go on. life: how much impulse there is before each act, from 0 to 1."""
        super().__init__(stand, leg, moves, hip)
        self.side, self.bows, self.wide, self.r, self.vigour, self.legs_, self.span, self.repeats = side, bows, wide, self.long / 166, vigour, legs, span, repeats
        self.life = life
        self.rows: list[_Row] = []
        self._seen: dict[float, tuple[tuple[float, ...], float, float]] = {}
        ks = [k for k in sorted(rows, key=lambda r: r[0])]
        for n, (at, act) in enumerate(ks):
            act = self._own(act, much)
            until = ks[n + 1][0] if n + 1 < len(ks) else math.inf
            was, wind, early = self._value(at)[0] if self.rows else vector(act), (), 0.0
            if self.rows and life and (early := before(at, self.rows[-1].at)):
                wind = self._wind(was, act)
                was = tuple(a + b for a, b in zip(was, wind, strict=True))
            if until > at:
                self.rows.append(_Row(at, act, until, was, self._hops(act, at, until), 0.0, wind, early))
        self.acts = any(r.act != STILL for r in self.rows)

    def _own(self, a: Act, much: float) -> Act:
        """The act for the length of these legs."""
        if a == STILL or not much:
            return STILL
        r, w = self.r * much, (0.4 + 0.6 * min(1.2, self.r)) * much
        low = much if self.legs_ else 0.0
        foot = lambda f: (f[0] * w * low, f[1] * r * low, f[2] * low)
        beat = (a.beat[0], {k: v * (r * low if k == "drop" else w if k == "x" else low if k in ("lt", "rt") else much) for k, v in a.beat[1].items()}) if a.beat else None
        up = a.hop * r * self.vigour
        if a.hop and up < 8:                                                   # who does not jump goes up on the toes, and down
            a, up, beat = replace(a, left=(a.left[0], 0, 14), right=(a.right[0], 0, 14)), 0.0, (0.8, {"drop": 6 * r * low, "lt": 12 * low, "rt": 12 * low})
        return replace(a, lean=(a.lean + a.sink * self.bows) * much, x=a.x * w, drop=min(a.drop, self.long * 0.62 / max(r, 0.01)) * r * low, nod=a.nod * much, duck=a.duck * much, rise=a.rise * much, sink=a.sink * (1 - self.bows) * much,
                       left=foot(a.left), right=foot(a.right), air=tuple(foot(f) for f in a.air), hop=up if self.legs_ else min(up, 16.0), beat=beat)

    def _wind(self, was: tuple[float, ...], act: Act) -> tuple[float, ...]:
        """How the body prepares for an act: a little the other way, with the knees bent to push. Who is going to shrink rises first, and who jumps has a crouch of their own."""
        gap = {n: b - a for n, a, b in zip(NAMES, was, vector(act), strict=True)}
        out = dict.fromkeys(NAMES, 0.0)
        for n, part, most in (("lean", 0.24, 5.0), ("x", 0.24, 8.0), ("nod", 0.4, 6.0), ("rise", 0.25, 4.0), ("sink", 0.16, 6.0), ("duck", 0.2, 4.0)):
            out[n] = -max(-most, min(most, part * gap[n]))
        much = min(1.0, (abs(gap["lean"]) + abs(gap["x"]) / 2 + abs(gap["drop"]) / 2) / 14)
        if not act.hop and self.legs_:
            out["drop"] = (max(-9.0, -0.16 * gap["drop"]) if gap["drop"] > 14 else 9 * much) * self.r
            out["sink"] += 4 * much if gap["drop"] <= 14 else 0.0
        return tuple(self.life * v for v in out.values())

    # -- the jumps ---------------------------------------------------------------
    def _hops(self, a: Act, at: float, until: float) -> list[float]:
        if not a.hop or a.times and at <= 0:                                   # what is done once was done before the picture began
            return []
        one, out, t = CROUCH + fly(a.hop) + LAND, [], at
        if self.repeats and at <= 0 and until == math.inf and self.span:
            n = max(1, round(self.span / (one + 0.12)))
            return [k * self.span / n for k in range(n)] if self.span / n >= one - 0.05 else [k * self.span / max(1, n - 1) for k in range(max(1, n - 1))]
        last = min(until, max(self.span, at + 1) + 30)
        while t + one <= last + 0.05 and (not a.times or len(out) < a.times) and len(out) < 80:
            if not any(m.at < t + one and t < m.until for m in self.moves):    # not while they walk or sit
                out.append(t)
            t += one + (0.0 if len(out) % 2 else 0.34)                         # two and a breath
        return out

    @staticmethod
    def _jumping(r: _Row, t: float) -> tuple[float, float]:
        """How high, and how bent, at t."""
        for h in reversed(r.hops):
            if t < h:
                continue
            u, long = t - h, fly(r.act.hop)
            if u < CROUCH:
                return 0.0, ease(u / 0.17) if u < 0.17 else 1 - ease((u - 0.17) / 0.09)
            if u < CROUCH + long:
                k = (u - CROUCH) / long
                return 4 * r.act.hop * k * (1 - k), 0.0
            k = u - CROUCH - long
            return 0.0, 0.85 * (ease(k / 0.08) if k < 0.08 else 1 - ease((k - 0.08) / (LAND - 0.08)))
        return 0.0, 0.0

    # -- the pose of the body -----------------------------------------------------
    def _value(self, t: float) -> tuple[tuple[float, ...], float, float]:
        """The numbers of `NAMES`, how high they are, and how bent for a jump."""
        now = next((k for k in reversed(range(len(self.rows))) if t >= self.rows[k].at), 0)
        r, after = self.rows[now], self.rows[now + 1] if now + 1 < len(self.rows) else None
        goal, first = vector(r.act), r is self.rows[0] and r.at <= 0
        u = t - r.at
        v = list(goal)
        if not first and u < 1.2:
            s = _spring(u)
            v = [a + (b - a) * (_spring(u - self.life * ARRIVES[n]) if n in ARRIVES else s) for n, a, b in zip(NAMES, r.was, goal, strict=True)]
            for side, late in ((AT["lx"], 0.0), (AT["rx"], 0.07)):             # the feet do not swing: they step
                k = max(0.0, min(1.0, (u - late) / 0.27))
                go, lift = ease(k), min(1.0, abs(goal[side] - r.was[side]) / 14) * 15 * self.r * math.sin(math.pi * k)
                for n in range(3):
                    v[side + n] = r.was[side + n] + (goal[side + n] - r.was[side + n]) * go
                v[side + 1] += lift
        if r.act.beat:
            every, much = r.act.beat
            if self.repeats and self.span:
                every = self.span / max(1, round(self.span / every))
            on = 1.0 if first else ease((u - 0.3) / 0.5)
            wave = math.sin(2 * math.pi * u / every) * on
            for k, a in much.items():
                v[AT[k]] += a * (max(0.0, wave) if k in ("lt", "rt") else wave)          # a foot that taps
        if after and after.early and t > after.at - after.early:               # what comes is being prepared
            w = ease((t - after.at + after.early) / after.early)
            v = [a + b * w for a, b in zip(v, after.wind, strict=True)]
        up, bend = self._jumping(r, t)
        if up:
            w = ease(up / (0.45 * r.act.hop))
            for side, air in ((AT["lx"], r.act.air[0]), (AT["rx"], r.act.air[1])):
                for n in range(3):
                    v[side + n] += air[n] * w
        v[AT["sink"]] += 9 * bend
        return tuple(v), up, bend

    def _busy(self, t: float) -> float:
        """How much of the legs belongs to a walk, a seat or a jump that was asked for."""
        out = 0.0
        for m in self.moves:
            if m.kind == "walk" and m.v["spot"]:
                out = max(out, 1 - ease((t - m.until) / 0.24))
            else:
                out = max(out, ease((t - m.at + 0.2) / 0.3) * (1 - ease((t - min(m.until, 1e8)) / 0.4)))
        return out

    def body(self, t: float) -> tuple[tuple[float, ...], float, float]:
        t = max(0.0, t)
        if t not in self._seen:
            if len(self._seen) > 60:
                self._seen.clear()
            self._seen[t] = self._value(t)
        return self._seen[t]

    def of(self, name: str, t: float) -> float:
        return self.body(t)[0][AT[name]]

    def state(self, t: float) -> State:
        if self._last and self._last[0] == t:
            return self._last[1]
        s = super().state(t)
        if self.acts:
            (v, up, bend), free = self.body(t), 1 - self._busy(t)
            g = lambda n: v[AT[n]]
            feet = []
            for n, side, (x, h, tip) in ((0, "l", s.feet[0]), (1, "r", s.feet[1])):
                out, heel = 1 if n else -1, g(f"{side}t")
                lift = g(f"{side}h") + (40 * self.r ** 0.5 * math.sin(math.radians(max(0.0, min(80.0, heel)))) if g(f"{side}h") < 20 else 0) + up
                feet.append((x + out * g(f"{side}x") * free, h + lift * free, tip + (1 if self.side else out) * heel * free))
            x, drop = s.x + g("x") * free, s.drop + (g("drop") + 40 * self.r * bend - up) * free
            if free > 0:                                                       # no leg is longer than it is: the hip comes down to it
                for n, (fx, fh, _) in enumerate(feet):
                    dx = fx - x - (1 if n else -1) * self.hip
                    drop = max(drop, self.long - fh - math.sqrt(max(1.0, (self.long - 0.1) ** 2 - dx * dx)))
            s = State(x, drop, s.lean + g("lean") * (0.4 + 0.6 * free), s.swing, s.bent, s.knees or int(self.side), tuple(feet))
        self._last = (t, s)
        return s

    def toe(self, n: int, t: float) -> float:
        """Where a foot points, seen from the front: 1 outwards, and less than 0 inwards, as the knees do."""
        s = self.state(t)
        return 1.0 if not self.acts or s.knees else 1 - 1.85 * ease((-self.of("kr" if n else "kl", t) - 0.15) / 0.4)

    def joints(self, n: int, hip: float, t: float) -> tuple[float, float, float, float, float]:
        """As `leg`, and how long thigh and shin are seen: a knee that comes to us makes both shorter."""
        s = self.state(t)
        k = self.of("kr" if n else "kl", t) if self.acts and not s.knees else 1.0
        if abs(k) > 0.995 and (k > 0 or s.knees):
            return (*self.leg(n, hip, t), 1.0, 1.0)
        x, up, tip = s.feet[n]
        dx, dy = x - s.x - hip, self.long - s.drop - up
        d = max(abs(self.thigh - self.shin) + 1, min(self.long - 0.05, math.hypot(dx, dy)))
        a = (self.thigh ** 2 + d * d - self.shin ** 2) / (2 * d)               # along the leg, to under the knee
        side = 1 if n else -1
        b = math.sqrt(max(0.0, self.thigh ** 2 - a * a)) * k * side            # and how far the knee is out of the line
        if k < 0:                                                              # two knees that meet do not go one through the other
            b = side * max(side * b, min(0.0, max(13.0, 0.85 * self.wide) - self.hip - side * dx * a / max(1.0, self.long)))
        ux, uy = dx / max(1e-6, math.hypot(dx, dy)), dy / max(1e-6, math.hypot(dx, dy))
        kx, ky = ux * a + uy * b, uy * a - ux * b
        ex, ey = ux * d - kx, uy * d - ky
        one, two = math.degrees(math.atan2(-kx, ky)), math.degrees(math.atan2(-ex, ey))
        return one, (two - one + 180) % 360 - 180, tip * self.toe(n, t) - two, math.hypot(kx, ky) / self.thigh, math.hypot(ex, ey) / self.shin


def acts_of(poses: Sequence[tuple[float, Any]], feelings: Sequence[tuple[float, str]]) -> list[tuple[float, Act]]:
    """The body of each moment: that of the pose, and in who has the arms down, that of the feeling. poses: (since when, an Act or None)."""
    times = sorted({0.0, *(max(0.0, t) for t, _ in poses), *(max(0.0, t) for t, _ in feelings)})
    out: list[tuple[float, Act]] = []
    for t in times:
        last = lambda rows, t=t: next((v for at, v in sorted(rows, key=lambda r: r[0])[::-1] if max(0.0, at) <= t), None)
        act = last(poses) or STILL
        if act == STILL:
            act = MOODS.get(last(feelings) or "", STILL)
        if not out or out[-1][1] != act:
            out.append((t, act))
    return out


def flipped(a: Act) -> Act:
    """The same act to the other side."""
    turn = {"lt": "rt", "rt": "lt"}
    beat = (a.beat[0], {turn.get(n, n): -v if n in ("lean", "x", "nod") else v for n, v in a.beat[1].items()}) if a.beat else None
    return replace(a, lean=-a.lean, x=-a.x, nod=-a.nod, left=a.right, right=a.left, knees=a.knees[::-1], air=a.air[::-1], beat=beat)


__all__ = ["ACTS", "MOODS", "VIGOUR", "Act", "Acting", "acts_of", "apex", "flipped", "fly"]
