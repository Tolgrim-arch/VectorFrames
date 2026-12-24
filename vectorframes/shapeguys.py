"""ShapeGuys: shapes and things with a personality. Two eyes, two pupils and two brows; sometimes two legs, hardly ever a mouth.

    zana = ShapeGuy("zana", "carrot", x=300, y=1500, size=460, legs=True)
    zana.walk(760, at=0.4).feel("curious", at=2.2).look(gift, at=2.2).feel("joyful", at=3).act("jump", at=3.1)
    scene.add(zana.element(D))

You give orders with a second. The rest comes by itself: it blinks, breathes, glances around, looks where it goes, leans when it speeds up and overshoots
when it stops, its leaves swing late, its feet stay on the floor. `y` is always the floor under it, whether it stands, floats or flies.
"""

from __future__ import annotations

import math
import random
from bisect import bisect_right
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, keys
from vectorframes.easing import cubic_bezier, spring
from vectorframes.elements import Element, Ellipse, Group, Outline, Path
from vectorframes.finish import Finish, as_finish
from vectorframes.gait import Fn, ease
from vectorframes.irasuto import CRIMSON, STICK, ink
from vectorframes.pathmath import bounds, point_at
from vectorframes.shapeguys_bodies import BODIES, Body, brow_tone, crossed, draw, known_by, pick, seen_in, signature, tone
from vectorframes.shapeguys_brows import BROWS, brow, filled, joined
from vectorframes.shapeguys_face import (
    KINDS,
    MOODS,
    MOUTHS,
    NOTHING,
    Eye,
    Face,
    between,
    lid_line,
    mouth,
    pupil,
    special,
    still,
    white,
)
from vectorframes.shapeguys_signs import SIGNS, sign

SIDES = {"camera": (0, 0), "left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1), "up-left": (-0.75, -0.7), "up-right": (0.75, -0.7), "down-left": (-0.75, 0.7), "down-right": (0.75, 0.7)}
STEP = 1 / 120
SYLLABLES = 5.4                                                                 # per second

# Channels: h height (in sizes), x to the side (in sizes), r degrees, e stretch (+0.2 = 20 % taller and narrower), k size, b brows up (eye radii), o eyelids (added to `open`).
# (dt, value, ease). 0 is the instant of the blow, the one that goes on the word: the preparation has negative times.
ACTS: dict[str, dict[str, list[tuple]]] = {
    "jump": {"h": [(0, 0), (0.26, 0.5, "out"), (0.5, 0, "in")], "e": [(-0.24, 0), (-0.05, -0.22, "out"), (0.05, 0.2, "out"), (0.26, 0.02), (0.47, 0.12, "in"), (0.55, -0.24, "out"), (0.72, 0.08, "smooth"), (0.9, 0, "smooth")],
             "b": [(-0.2, 0), (-0.05, -0.2), (0.12, 0.35, "out"), (0.5, 0.1), (0.7, 0, "smooth")]},
    "hops": {"h": [(0, 0), (0.12, 0.16, "out"), (0.24, 0, "in"), (0.36, 0.16, "out"), (0.48, 0, "in"), (0.6, 0.1, "out"), (0.7, 0, "in")],
             "e": [(-0.1, 0), (0, -0.12), (0.1, 0.09), (0.25, -0.13), (0.35, 0.09), (0.49, -0.13), (0.6, 0.06), (0.72, -0.09), (0.9, 0, "smooth")]},
    "nod": {"r": [(0, 0), (0.12, 7, "out"), (0.26, -1, "smooth"), (0.4, 6, "smooth"), (0.6, 0, "smooth")], "e": [(0, 0), (0.12, -0.08, "out"), (0.26, 0.02, "smooth"), (0.4, -0.06, "smooth"), (0.6, 0, "smooth")]},
    "no": {"r": [(0, 0), (0.1, -9, "out"), (0.25, 9, "smooth"), (0.4, -7, "smooth"), (0.54, 5, "smooth"), (0.7, 0, "smooth")], "x": [(0, 0), (0.1, -0.04, "out"), (0.25, 0.04, "smooth"), (0.4, -0.03, "smooth"), (0.7, 0, "smooth")], "o": [(0, 0), (0.1, -0.3), (0.55, -0.3), (0.75, 0)]},
    "spin": {"r": [(-0.2, 0), (0, -16, "smooth"), (0.5, 372, "smooth"), (0.72, 360, "smooth"), (0.7201, 0, "linear")], "h": [(-0.02, 0), (0.22, 0.3, "out"), (0.48, 0, "in")], "e": [(-0.2, 0), (0, -0.13, "out"), (0.12, 0.12), (0.4, 0.05), (0.52, -0.16, "out"), (0.8, 0, "elastic_out")]},
    "startle": {"h": [(0, 0), (0.09, 0.2, "out"), (0.24, 0, "in")], "e": [(-0.02, 0), (0.07, 0.24, "out"), (0.24, 0.06), (0.32, -0.1), (0.6, 0, "smooth")], "b": [(0, 0), (0.07, 0.5, "out"), (0.8, 0, "smooth")], "x": [(0, 0), (0.1, 0.0)]},
    "shiver": {"x": [(0, 0), *((0.045 * i, 0.018 * (-1) ** i * (1 - i / 18), "linear") for i in range(1, 17)), (0.78, 0)], "e": [(0, 0), (0.12, -0.05), (0.6, -0.05), (0.85, 0, "smooth")]},
    "squash": {"e": [(-0.03, 0), (0.05, -0.42, "out"), (0.2, -0.3), (0.75, 0, "elastic_out")], "o": [(-0.02, 0), (0.05, -1, "out"), (0.24, -1), (0.4, 0, "out")]},
    "puff": {"k": [(-0.12, 0), (0, -0.07, "smooth"), (0.22, 0.17, "back_out"), (1.0, 0.15), (1.3, 0, "smooth")], "r": [(0, 0), (0.22, -4, "out"), (1.0, -4), (1.3, 0, "smooth")], "b": [(0, 0), (0.2, 0.3, "out"), (1.0, 0.3), (1.3, 0, "smooth")]},
    "sigh": {"e": [(0, 0), (0.5, 0.09, "smooth"), (0.62, 0.09), (1.15, -0.15, "smooth"), (2.0, 0, "smooth")], "b": [(0, 0), (0.5, 0.35, "smooth"), (1.1, -0.1, "smooth"), (2, 0, "smooth")], "o": [(0.5, 0), (1.0, -0.5, "smooth"), (1.4, -0.5), (1.9, 0, "smooth")]},
    "stomp": {"h": [(-0.2, 0), (-0.09, 0.13, "out"), (0, 0, "in")], "e": [(-0.2, 0), (-0.09, 0.08), (0.03, -0.17, "out"), (0.3, 0, "back_out")], "b": [(-0.2, 0), (0, -0.25), (0.6, 0, "smooth")]},
    "wiggle": {"r": [(0, 0), *((0.13 * i, 8 * (-1) ** i * (1 - i / 9), "sine_in_out") for i in range(1, 8)), (1.05, 0, "smooth")]},
    "bow": {"r": [(0, 0), (0.35, 20, "smooth"), (0.75, 20), (1.1, 0, "smooth")], "e": [(0, 0), (0.35, -0.08, "smooth"), (0.75, -0.08), (1.1, 0, "smooth")], "o": [(0.1, 0), (0.35, -1, "smooth"), (0.75, -1), (1.0, 0, "smooth")]},
    "brows": {"b": [(0, 0), (0.09, 0.55, "out"), (0.2, 0, "smooth"), (0.31, 0.55, "out"), (0.45, 0, "smooth")]},
    "blow": {"x": [(-0.01, 0), (0.06, 0.16, "out"), (0.5, 0, "back_out")], "r": [(-0.01, 0), (0.06, 17, "out"), (0.6, 0, "elastic_out")], "o": [(-0.01, 0), (0.03, -1), (0.2, -1), (0.35, 0, "out")]},
    "present": {"r": [(-0.1, 0), (0.05, -5, "smooth"), (0.3, 13, "back_out"), (1.1, 13), (1.45, 0, "smooth")], "x": [(0, 0), (0.3, 0.07, "out"), (1.1, 0.07), (1.45, 0, "smooth")], "b": [(0, 0), (0.2, 0.45, "out"), (0.35, 0.1), (0.5, 0.45, "out"), (1.1, 0.2), (1.4, 0, "smooth")]},
}
# what each action sounds like: (seconds from the blow, preset of `sfx`, gain, what falls on that second)
HEARD: dict[str, tuple[tuple[float, str, float, str], ...]] = {
    "jump": ((0, "jump", 0.45, "start"), (0.5, "landing", 0.45, "start")), "hops": ((0, "jump", 0.25, "start"), (0.24, "jump", 0.25, "start"), (0.7, "landing", 0.3, "start")), "spin": ((0.2, "swish", 0.5, "peak"), (0.5, "landing", 0.35, "start")),
    "startle": ((0, "jump", 0.4, "start"),), "squash": ((0, "thud", 0.5, "start"),), "puff": ((0, "sweep-up", 0.3, "start"),), "stomp": ((0, "thud", 0.6, "start"),), "blow": ((0, "punch", 0.6, "start"),), "present": ((0.05, "swish", 0.35, "peak"),),
    "no": ((0.1, "swish", 0.25, "peak"), (0.25, "swish", 0.25, "peak")), "brows": ((0.05, "tick", 0.3, "start"), (0.27, "tick", 0.3, "start")),
}
SIDED = ("r", "x")                                                              # what `side="left"` mirrors
WALKS: dict[str, dict[str, float]] = {
    # speed: sizes per second; stride: legs per cycle; plant: share of the cycle on the floor; lift: of the free foot, in legs; bob: of the body; roll and lean in degrees; low: how bent the legs are
    "walk": {"speed": 0.62, "stride": 2.1, "plant": 0.58, "lift": 0.26, "bob": 0.09, "roll": 4.0, "lean": 3.0, "low": 0.05},
    "strut": {"speed": 0.55, "stride": 2.5, "plant": 0.56, "lift": 0.34, "bob": 0.16, "roll": 7.5, "lean": -6.0, "low": 0.06},
    "sneak": {"speed": 0.36, "stride": 2.3, "plant": 0.62, "lift": 0.52, "bob": 0.14, "roll": 3.0, "lean": 10.0, "low": 0.32},
    "drag": {"speed": 0.3, "stride": 1.3, "plant": 0.7, "lift": 0.05, "bob": 0.04, "roll": 5.0, "lean": 8.0, "low": 0.16},
    "march": {"speed": 0.7, "stride": 1.9, "plant": 0.55, "lift": 0.6, "bob": 0.1, "roll": 2.5, "lean": -2.0, "low": 0.02},
    "run": {"speed": 1.7, "stride": 3.6, "plant": 0.36, "lift": 0.62, "bob": 0.2, "roll": 4.0, "lean": 13.0, "low": 0.14},
}
_FLY, _SETTLE, _LIGHT = cubic_bezier(0.55, -0.14, 0.25, 1.03), spring(0.12), spring(0.3)


@dataclass
class _Trip:
    kind: str
    at: float
    until: float
    a: tuple[float, float]
    b: tuple[float, float]
    v: dict[str, Any]


class ShapeGuy:
    def __init__(self, id: str, body: str | Body | Element = "circle", *, x: float = 540, y: float = 1200, size: float = 420, color: str | None = None, colors: dict[str, str] | None = None, legs: bool | float = False, hover: float | None = None,
                 eyes: str = "white", count: int = 2, brows: bool | str = True, eye_size: float = 1.0, ink: str = "#17161c", brow_color: str | None = None, leg_color: str | None = None, shoe_color: str | None = None, shadow: float = 0.13, floor: float | None = None, finish: str | Finish | None = "soft_chalk",
                 box: tuple[float, float, float, float] | None = None, face: tuple[float, float, float] | None = None, idle: float = 1.0, frame: tuple[float, float] = (1080, 1920), seed: int | None = None) -> None:
        """body: a name of `shapeguys_bodies.BODIES`, `own(...)`, or any finished element with its `box` (and `face`) in its own coordinates.
        y: the floor under it. size: its height in px without the legs. legs: True, or their length in sizes. hover: how far it floats over y, in sizes (0 = it rests on the floor).
        eyes: "white" (white with a dark pupil), "tone" (a light tint of the body, for one-colour drawings) or "square". count: 2, or 1 for a cyclops. shadow: its darkness, 0 for none; floor: where it falls, if it is not y.
        brows: their shape, which is half of a character: a name of `shapeguys_brows.BROWS` (thick, thin, bushy, pointed...). True, the one that suits the body; False, none.
        brow_color: without it, the colour by which the body is known, 10 % darker and warmer. finish: its chalk, as in vector-irasutoya; None for a clean edge. idle: how much it moves by itself, 0 for none."""
        if eyes not in ("white", "tone", "square"):
            raise ValueError(f"unknown eyes {eyes!r}; choose from white, tone, square")
        if count not in (1, 2):
            raise ValueError("count is 1 or 2 eyes")
        if isinstance(brows, str) and brows not in BROWS:
            raise ValueError(f"unknown brows {brows!r}; choose from {', '.join(BROWS)}")
        self.id, self.x, self.y, self.size, self.eyes, self.count, self.brows, self.ink = id, x, y, size, eyes, count, brows, ink
        self.made: Element | None = None
        if isinstance(body, Element):
            if box is None:
                raise ValueError(f"{id!r}: a finished element needs box=(x0, y0, x1, y1), what it covers in its own coordinates")
            self.made, body = body, self._around(box, face, signature(seen_in(body)))
            self.box = box
        elif face is not None or box is not None:
            raise ValueError(f"{id!r}: face= and box= are for a finished element; for an outline use own(d, face=...)")
        self.looks: list[tuple[float, Body, dict[str, str]]] = [(0.0, *self._dressed(body, color, colors))]
        self.eye_size = eye_size
        self.leg = (0.34 if legs is True else float(legs)) * size
        self.hover, self._floats = (0.0 if self.leg else 0.2) if hover is None else hover, hover is None
        self.leg_color, self.shoe_color, self.shadow, self.floor = leg_color, shoe_color, shadow, y if floor is None else floor
        self.idle, self.frame, self.brow_color, self.finish = idle, frame, brow_color, as_finish(finish)
        self.seed = sum(ord(c) * (i + 3) for i, c in enumerate(id)) if seed is None else seed
        self.moods: list[tuple[float, float, Face]] = []
        self.gazes: list[tuple[float, Any, float, bool]] = []
        self.acts: list[tuple[str, Anim]] = []
        self.heard: list[tuple[float, str, float, str]] = []
        self.trips: list[_Trip] = []
        self.beats: list[tuple[float, float, float, float]] = []
        self.talks: list[tuple[float, float, bool]] = []
        self.mouths: list[tuple[float, tuple[float, float, float] | None]] = []
        self.signs: list[tuple[str, float, float]] = []
        self.shuts: list[float] = []
        self.shown: tuple[float, float] = (-1.0, 1e9)
        self.trails: list[tuple[float, float]] = []
        self._sim: list[tuple[float, float, float]] | None = None
        self._cache: dict[str, tuple[float, Any]] = {}

    @staticmethod
    def _around(box: tuple[float, float, float, float], face: tuple[float, float, float] | None, main: str) -> Body:
        x0, y0, x1, y1 = box
        k = 200 / (y1 - y0)
        fx, fy, fr = face or ((x0 + x1) / 2, y0 + (y1 - y0) * 0.42, min((y1 - y0) * 0.13, (x1 - x0) * 0.17))
        w = (x1 - x0) * k
        return Body((), {"main": main}, ((fx - (x0 + x1) / 2) * k, (fy - y1) * k, fr * k), (w * 0.1, 12), w * 0.16)

    @staticmethod
    def _dressed(body: str | Body, color: str | None, colors: dict[str, str] | None) -> tuple[Body, dict[str, str]]:
        b = pick(body) if isinstance(body, str) else body
        if unknown := set(colors or {}) - set(b.colors):
            raise ValueError(f"this body has no colour {min(unknown)!r}: it has {', '.join(b.colors)}")
        return b, {**b.colors, **({"main": color} if color else {}), **(colors or {})}

    # -- orders: the face -------------------------------------------------------
    def feel(self, mood: str, at: float = 0.0, *, dur: float = 0.24, sign: bool | str = False, mouth: str | None = None, **change: Any) -> ShapeGuy:
        """A feeling, with the whole body. sign=True puts beside it what goes with the feeling (sweat, a bulb, Zs...), or give its name.
        mouth: only for the moments that need one. change: any number of `Mood`, as in feel("sad", open=0.4, look=(1, 0))."""
        if mood not in MOODS:
            raise ValueError(f"unknown mood {mood!r}; choose from {', '.join(MOODS)}")
        from dataclasses import replace

        try:
            m = replace(MOODS[mood], **change)
        except TypeError as exc:
            raise ValueError(f"{exc}: a mood has {', '.join(MOODS['neutral'].__dataclass_fields__)}") from exc
        if m.kind and m.kind not in KINDS:
            raise ValueError(f"unknown kind {m.kind!r}; choose from {', '.join(KINDS)}")
        self.moods.append((at, dur, still(m)))
        self.mouths.append((at, self._lips(mouth) if mouth else None))
        if sign and (name := sign if isinstance(sign, str) else m.sign):
            self.sign(name, at + dur * 0.5)
        return self

    @staticmethod
    def _lips(name: str) -> tuple[float, float, float]:
        if name not in MOUTHS:
            raise ValueError(f"unknown mouth {name!r}; choose from {', '.join(MOUTHS)}")
        return MOUTHS[name]

    def look(self, where: Any, at: float = 0.0, *, dur: float = 0.14) -> ShapeGuy:
        """where: "camera", "left", "up-right"..., a point (x, y) of the scene, or another ShapeGuy, which is followed while it moves. Eyes first, then the face."""
        if isinstance(where, str) and where not in SIDES:
            raise ValueError(f"cannot look at {where!r}; use {', '.join(SIDES)}, a point (x, y) or another ShapeGuy")
        self.gazes.append((at, where, dur, False))
        return self

    def blink(self, at: float, times: int = 1) -> ShapeGuy:
        self.shuts += [at + 0.22 * i for i in range(times)]
        return self

    def talk(self, at: float, until: float, *, mouth: bool = False) -> ShapeGuy:
        """It speaks with the body and the brows; with mouth=True, also with a small mouth."""
        self.talks.append((at, until, mouth))
        return self

    def sign(self, name: str, at: float, dur: float = 1.4) -> ShapeGuy:
        if name not in SIGNS:
            raise ValueError(f"unknown sign {name!r}; choose from {', '.join(SIGNS)}")
        self.signs.append((name, at, dur))
        if name in ("idea", "sparkle", "hearts", "exclaim"):
            self.heard.append((at, {"idea": "confirm", "exclaim": "blip"}.get(name, "sparkle"), 0.3, "start"))
        return self

    # -- orders: the body -------------------------------------------------------
    def act(self, name: str, at: float, *, amount: float = 1.0, side: str = "right") -> ShapeGuy:
        """An action whose blow falls at `at`: the jump leaves the floor there, the preparation comes before."""
        if name not in ACTS:
            raise ValueError(f"unknown act {name!r}; choose from {', '.join(ACTS)}")
        if name == "spin":
            amount = 1.0
        self.heard += [(at + dt, what, gain * min(1.0, amount), how) for dt, what, gain, how in HEARD.get(name, ())]
        for ch, ks in ACTS[name].items():
            k = amount * (-1 if side == "left" and ch in SIDED else 1)
            self.acts.append((ch, keys(*((at + q[0], q[1] * k, *(q[2:] or ("smooth",))) for q in ks))))
        return self

    def dance(self, at: float, until: float, *, bpm: float = 120, amount: float = 1.0) -> ShapeGuy:
        """From side to side, one beat on each side."""
        self.beats.append((at, until, 60 / bpm, amount))
        return self

    def become(self, body: str | Body, at: float, *, color: str | None = None, colors: dict[str, str] | None = None) -> ShapeGuy:
        """It turns into another shape in the middle of a squash; the face stays."""
        if self.made is not None:
            raise ValueError(f"{self.id!r} wears a finished element: only drawn bodies can become another")
        self.looks.append((at, *self._dressed(body, color, colors)))
        self.looks.sort(key=lambda v: v[0])
        self.acts += [("e", keys((at - 0.16, 0), (at - 0.03, 0.3, "in"), (at + 0.03, -0.34, "linear"), (at + 0.55, 0, "elastic_out"))), ("k", keys((at - 0.16, 0), (at, -0.32, "in"), (at + 0.22, 0.06, "out"), (at + 0.4, 0, "smooth")))]
        self.shuts.append(at)
        self.heard.append((at, "teleport", 0.4, "start"))
        return self

    # -- orders: going somewhere ------------------------------------------------
    def _place(self) -> tuple[float, float]:
        return self.trips[-1].b if self.trips else (self.x, self.y)

    def _trip(self, kind: str, at: float, dur: float, b: tuple[float, float], **v: Any) -> ShapeGuy:
        if self.trips and at < self.trips[-1].until - 1e-6:
            p = self.trips[-1]
            raise ValueError(f"{self.id!r}: {kind} at {at:g} s begins before {p.kind} ends, at {p.until:.2f} s")
        a = self._place()
        self.trips.append(_Trip(kind, at, at + dur, a, b, v))
        dx, dy = b[0] - a[0], b[1] - a[1]
        if (far := math.hypot(dx, dy)) > 1:
            self.gazes += [(at - 0.08, (("dir",), dx / far, dy / far * 0.8), 0.14, True), (at + dur - 0.04, "camera", 0.2, True)]
        return self

    def fly(self, x: float | None = None, y: float | None = None, at: float = 0.0, *, dur: float | None = None, arc: float = 0.12, path: str | None = None, trail: bool = False) -> ShapeGuy:
        """Through the air to (x, y), y being the floor under it. arc: how curved the way is. path: an SVG path to follow, instead of x and y. trail: it leaves a wake."""
        a = self._place()
        if path:
            pts = [point_at(path, u) for u in (0, 1)]
            if math.dist(pts[0][:2], a) > 2:
                raise ValueError(f"{self.id!r}: the path begins at ({pts[0][0]:g}, {pts[0][1]:g}) and it is at ({a[0]:g}, {a[1]:g})")
            b = pts[1][:2]
        else:
            b = (a[0] if x is None else x, a[1] if y is None else y)
        if dur is None:
            dur = max(0.45, min(1.5, 0.35 + math.dist(a, b) / 1300)) if not path else 1.6
        if trail:
            self.trails.append((at, at + dur))
        return self._trip("fly", at, dur, b, arc=arc, path=path)

    def walk(self, x: float, at: float = 0.0, *, how: str = "walk", dur: float | None = None) -> ShapeGuy:
        """On its two legs, along the floor. how: walk, strut, sneak, drag, march or run."""
        if not self.leg:
            raise ValueError(f"{self.id!r} has no legs: ShapeGuy(..., legs=True), or move it with hop() or fly()")
        if how not in WALKS:
            raise ValueError(f"unknown walk {how!r}; choose from {', '.join(WALKS)}")
        a, w = self._place(), WALKS[how]
        go = abs(x - a[0])
        if go < 1:
            raise ValueError(f"{self.id!r} is already at x={x:g}")
        if dur is None:
            dur = go / (w["speed"] * self.size) + 0.25
        cycles = max(1, round(2 * go / (w["stride"] * self.leg))) / 2           # it always ends with the feet together
        return self._trip("walk", at, dur, (x, a[1]), how=how, cycles=cycles)

    def hop(self, x: float, at: float = 0.0, *, hops: int | None = None, height: float = 0.22) -> ShapeGuy:
        """In little jumps along the floor, for whoever has no legs (or has them). It then rests on the floor during the whole scene."""
        a = self._place()
        if self._floats:                                                       # whoever hops touches the floor, unless hover= was given
            self.hover = 0.0
        n = hops or max(1, round(abs(x - a[0]) / (0.62 * self.size)))
        return self._trip("hop", at, n * 0.38, (x, a[1]), n=n, height=height)

    def enter(self, side: str = "left", at: float = 0.0, *, how: str = "", dur: float | None = None) -> ShapeGuy:
        """From outside the picture to its place. sides: left, right, top, bottom; "pop" grows on the spot. how: a walk, "hop" or "fly";
        without it, whoever has legs walks, whoever rests on the floor (hover=0) hops and the others fly. at may be negative: it is already coming when the scene begins."""
        if self.trips:
            raise ValueError(f"{self.id!r}: enter() is the first movement")
        if side == "pop":
            self.shown = (at, self.shown[1])
            return self
        home = (self.x, self.y)
        self.x, self.y = self._outside(side)
        return self._cross(side, home, at, how, dur or 0.8, dur)

    def leave(self, side: str = "right", at: float = 0.0, *, how: str = "", dur: float | None = None) -> ShapeGuy:
        if side == "pop":
            self.shown = (self.shown[0], at)
            return self
        return self._cross(side, self._outside(side), at, how, dur or 0.7, dur)

    def _cross(self, side: str, to: tuple[float, float], at: float, how: str, flight: float, dur: float | None) -> ShapeGuy:
        how = how or ("walk" if self.leg else "fly" if self.hover else "hop")
        if side in ("top", "bottom") or how == "fly":
            return self.fly(*to, at, dur=flight)
        return self.hop(to[0], at) if how == "hop" else self.walk(to[0], at, how=how, dur=dur)

    def _outside(self, side: str) -> tuple[float, float]:
        (w, h), (x, y), s = self.frame, self._place(), self.size
        ways = {"left": (-0.8 * s, y), "right": (w + 0.8 * s, y), "top": (x, -0.3 * s), "bottom": (x, h + 1.9 * s + self.leg)}
        if side not in ways:
            raise ValueError(f"unknown side {side!r}; choose from {', '.join(ways)} or pop")
        return ways[side]

    def sounds(self, design: Any, at: float = 0.0, *, gain: float = 1.0, voice: bool = True) -> ShapeGuy:
        """Puts in a `SoundDesign` what it does: steps, jumps, landings, flights, blows, and a small voice without words while it talks. at: when its scene begins."""
        out = list(self.heard)
        for m in self.trips:
            n = m.until - m.at
            if m.kind == "fly":
                out.append((m.at + n * 0.45, "whoosh" if n > 0.7 else "swish", 0.4, "peak"))
            elif m.kind == "hop":
                out += [(m.at + n / m.v["n"] * (k + 0.86), "landing", 0.3, "start") for k in range(m.v["n"])]
            else:
                w, last = WALKS[m.v["how"]], None
                for i in range(int(n / STEP) + 1):                              # each time a heel comes down
                    p = int(2 * (m.v["cycles"] * _steady(i * STEP, n) + w["plant"] / 2))
                    if last is not None and p != last:
                        out.append((m.at + i * STEP, "footstep", 0.34, "start"))
                    last = p
        if self.shown[0] >= 0:
            out.append((self.shown[0], "pop", 0.55, "start"))
        if self.shown[1] < 1e8:
            out.append((self.shown[1] + 0.1, "pop", 0.4, "start"))
        for n, (t, what, g, how) in enumerate(sorted(out)):
            if at + t >= 0:
                design.add(at + t, what, gain=g * gain, align=how, pan=design.pan_from_x(self.where(t)[0], self.frame[0]), pitch=((n * 5) % 7 - 3) * 0.35)
        for a, z, _ in self.talks if voice else ():
            high = max(-6.0, min(9.0, 12 * math.log2(400 / self.size)))         # small ones speak higher
            for k in range(int((z - a) * SYLLABLES)):
                if (v := _syllable((k + 0.5) / SYLLABLES, self.seed)) > 0:
                    design.add(at + a + k / SYLLABLES, "blip", gain=0.16 * v * gain, pan=design.pan_from_x(self.where(a)[0], self.frame[0]), pitch=high + random.Random(self.seed + k).choice((-3, 0, 0, 2, 4, 5)))
        return self

    # -- where it is ------------------------------------------------------------
    def where(self, t: float) -> tuple[float, float]:
        """The point of the floor under it."""
        now = (self.x, self.y)
        for m in self.trips:
            if t < m.at:
                break
            now = m.b if t >= m.until else self._on_the_way(m, t)
        return now

    def _on_the_way(self, m: _Trip, t: float) -> tuple[float, float]:
        n = m.until - m.at
        u = (t - m.at) / n
        if m.kind == "walk":
            u = _steady(t - m.at, n)
        elif m.kind == "hop":
            k = min(m.v["n"] - 1, int(u * m.v["n"]))
            f = u * m.v["n"] - k
            u = (k + ease((f - 0.22) / 0.62)) / m.v["n"]
        else:
            u = _FLY(u)
        (ax, ay), (bx, by) = m.a, m.b
        if m.v.get("path"):
            p = point_at(m.v["path"], ease((t - m.at) / n))
            return p[0], p[1]
        x, y = ax + (bx - ax) * u, ay + (by - ay) * u
        if bend := m.v.get("arc"):
            k = 4 * u * (1 - u) * bend
            x, y = x + (by - ay) * k * (1 if bx >= ax else -1), y - abs(bx - ax) * k
        return x, y

    def _hopping(self, t: float) -> tuple[float, float]:
        """Height (in sizes) and stretch of `hop`."""
        for m in self.trips:
            if m.kind == "hop" and m.at <= t < m.until + 0.2:
                n = m.v["n"]
                u = (t - m.at) / (m.until - m.at) * n
                f = u - int(u) if u < n else 1.0
                if u >= n:
                    return 0.0, -0.13 * (1 - ease((t - m.until) / 0.2))
                up = max(0.0, min(1.0, (f - 0.22) / 0.62))
                first = 0.0 if u < 1 else -0.13
                return m.v["height"] * 4 * up * (1 - up), (first + (-0.17 - first) * ease(f / 0.12) if f < 0.12 else -0.17 + 0.28 * ease((f - 0.12) / 0.16)) if f < 0.28 else 0.11 - 0.24 * ease((f - 0.5) / 0.4)
        return 0.0, 0.0

    def _channel(self, name: str, t: float) -> float:
        return sum(a.value(t) for ch, a in self.acts if ch == name)

    def _once(self, name: str, t: float, make: Callable[[float], Any]) -> Any:
        if (c := self._cache.get(name)) and c[0] == t:
            return c[1]
        v = make(t)
        self._cache[name] = (t, v)
        return v

    # -- the face in time -------------------------------------------------------
    def face_at(self, t: float) -> Face:
        return self._once("face", t, self._face)

    def _face(self, t: float) -> Face:
        f = still(MOODS["neutral"])
        for at, dur, to in self.moods:
            if at <= 0:
                f = to
            elif t > at:
                u = min(1.0, (t - at) / dur)
                f = between(f, to, ease(u), _LIGHT(min(1.0, (t - at) / (dur * 1.9))))
        return f

    def _shut(self, t: float) -> float:
        """1 while a blink is shut."""
        out = 0.0
        for b in self.shuts:
            if -0.07 < t - b < 0.15:
                out = max(out, ease((t - b + 0.07) / 0.07) if t < b + 0.02 else 1 - ease((t - b - 0.02) / 0.13))
        return out

    def gaze(self, t: float, lazy: bool = False) -> tuple[float, float]:
        """Where the eyes look, -1 to 1 on each axis. lazy: the face, which follows later and slower."""
        x, y = self.face_at(t).look
        given = 0.0
        for at, to, dur, _ in self.gazes:
            at, dur = (at + 0.05, dur * 2.6) if lazy else (at, dur)
            u = 1.0 if at <= 0 else ease((t - at) / dur)
            if u <= 0:
                continue
            gx, gy = self._toward(to, t)
            if to == "camera":                                                 # back to what the feeling does by itself
                gx, gy = self.face_at(t).look
            x, y, given = x + (gx - x) * u, y + (gy - y) * u, 1.0 if to != "camera" else 0.0
        if self.idle and not given:
            dx, dy = self._glance(t - (0.06 if lazy else 0))
            x, y = x + dx * self.idle, y + dy * self.idle
        return max(-1.0, min(1.0, x)), max(-1.0, min(1.0, y))

    def _glance(self, t: float) -> tuple[float, float]:
        """Small jumps of the eyes: nobody looks at the same point for three seconds."""
        out, last = (0.0, 0.0), (0.0, 0.0)
        for at, to in self._glances:
            if t < at:
                break
            last, out = out, to
            u = ease((t - at) / 0.09)
            out = (last[0] + (to[0] - last[0]) * u, last[1] + (to[1] - last[1]) * u)
        return out

    def _toward(self, to: Any, t: float) -> tuple[float, float]:
        if isinstance(to, str):
            return SIDES[to]
        if isinstance(to, tuple) and isinstance(to[0], tuple):
            return to[1], to[2]
        at = to._head(t) if isinstance(to, ShapeGuy) else to
        x, y = self._head(t)
        dx, dy = at[0] - x, at[1] - y
        far = math.hypot(dx, dy)
        k = min(1.0, far / (0.9 * self.size)) / max(far, 1e-6)
        return dx * k, dy * k

    def _head(self, t: float) -> tuple[float, float]:
        """The middle of the eyes, without the small movements: what the others look at."""
        (x, y), b, s = self.where(t), self._body(t), self.size / 200
        return x + b.face[0] * s, y - self.leg - self.hover * self.size + b.face[1] * s - (self._hopping(t)[0] + self._channel("h", t)) * self.size

    def _body(self, t: float) -> Body:
        return self.looks[max(0, bisect_right([v[0] for v in self.looks], t) - 1)][1]

    # -- the body in time -------------------------------------------------------
    def _drive(self, t: float) -> dict[str, float]:
        """What the orders say, before the springs: place, height, turn, stretch, size."""
        return self._once("drive", t, self._driven)

    def _driven(self, t: float) -> dict[str, float]:
        f, (x, y), (hh, he) = self.face_at(t), self.where(t), self._hopping(t)
        h, e = hh + self._channel("h", t), he + self._channel("e", t)
        r, dx, k = self._channel("r", t) + f.lean, self._channel("x", t), 1 + self._channel("k", t)
        e -= f.sink
        if f.shake:
            dx += 0.011 * f.shake * math.sin(t * 71) * math.sin(t * 13.7 + 1)
            r += 0.9 * f.shake * math.sin(t * 63 + 2)
        live = self.idle * min(1.6, 0.35 + 0.65 * f.energy)
        ph = (self.seed % 97) / 97 * math.tau
        turn = self._energy_phase(t)
        calm = 1 - self._busy(t)
        if self.hover and not self.leg:
            h += (0.035 * math.sin(turn * 2.1 + ph) + 0.012 * math.sin(turn * 3.4 + 2 * ph)) * live
            r += 2.6 * math.sin(turn * 1.35 + ph * 1.7) * live
            e += 0.014 * math.sin(turn * 2.1 + ph + 1.4) * live
        else:
            e += 0.02 * math.sin(turn * 2.6 + ph) * live * calm
            r += 1.1 * math.sin(turn * 1.1 + ph) * live * calm
        for a, z, beat, amount in self.beats:
            w = ease((t - a) / 0.2) * ease((z - t) / 0.2) * amount
            if w > 0:
                b = (t - a) / beat
                r += 9 * math.sin(math.pi * b) * w
                dx += 0.05 * math.sin(math.pi * b) * w
                e += (-0.09 * math.cos(math.tau * b) ** 3 if math.cos(math.tau * b) > 0 else 0.05 * -math.cos(math.tau * b)) * w
        for a, z, _ in self.talks:
            w = ease((t - a) / 0.12) * ease((z - t) / 0.12)
            if w > 0:
                v = _syllable(t - a, self.seed)
                e, r = e + (0.075 * v - 0.02) * w, r + 2.2 * math.sin((t - a) * 5.1 + ph) * w
        return {"x": x + dx * self.size, "y": y, "h": h * self.size, "r": r, "e": e, "k": max(0.0, k * self._presence(t))}

    def _energy_phase(self, t: float) -> float:
        """The clock of the idle movement: it runs faster with more energy, without jumps when the feeling changes."""
        out, last = 0.0, 0.0
        points = [(max(0.0, at), f.energy) for at, _, f in self.moods] or [(0.0, 1.0)]
        rate = 1.0 if points[0][0] > 0 else points[0][1]
        for at, e in points:
            if at > t:
                break
            out += (at - last) * (0.55 + 0.45 * rate)
            last, rate = at, e
        return out + (t - last) * (0.55 + 0.45 * rate)

    def _presence(self, t: float) -> float:
        a, z = self.shown
        if t < a or t >= z + 0.26:
            return 0.0
        u = 1.0 if a < 0 else _LIGHT(min(1.0, (t - a) / 0.6))
        return u * (1.0 if t < z else (1 + 0.5 * ((t - z) / 0.08) * 0.25 if t < z + 0.08 else 1.125 * (1 - ease((t - z - 0.08) / 0.18))))

    def _busy(self, t: float) -> float:
        return max((min(ease((t - m.at) / 0.2), ease((m.until - t) / 0.2 + 0.0)) for m in self.trips if m.at < t < m.until), default=0.0)

    def _springs(self, duration: float) -> None:
        """Inertia. The lean, the jelly and what hangs are springs pulled by the movement; solved once, at 120 steps per second, always the same."""
        n, s, out = math.ceil((duration + 0.2) / STEP) + 2, self.size, []
        air = 0.0 if self.leg else 1.0
        lean = lv = jelly = jv = swing = sv = 0.0
        px = py = vx = vy = 0.0
        for i in range(n):
            t = i * STEP
            d = self._drive(t)
            hx, hy = d["x"] + math.sin(math.radians(d["r"] % 360 if abs(d["r"]) < 180 else 0)) * s * 0.7, d["y"] - d["h"]
            nvx, nvy = ((hx - px) / STEP, (hy - py) / STEP) if i else (0.0, 0.0)
            ax = max(-90.0, min(90.0, (nvx - vx) / STEP / s)) if i > 1 else 0.0
            px, py = hx, hy
            vx, vy = nvx, nvy
            flying = air or any(m.kind == "fly" and m.at <= t < m.until for m in self.trips)
            want = 15 * math.tanh(vx / s / 2.6) if flying else 0.0
            lv += (90 * (want - lean) - 8.5 * lv) * STEP
            lean += lv * STEP
            pull = 0.17 * (math.tanh(abs(vy) / s / 3.2) - math.tanh(abs(vx) / s / 3.4)) if flying else 0.0
            jv += (260 * (pull - jelly) - 11 * jv) * STEP
            jelly += jv * STEP
            sv += (150 * (max(-34.0, min(34.0, -ax * 1.5)) - swing) - 6.5 * sv) * STEP
            swing += sv * STEP
            out.append((lean, jelly, max(-40.0, min(40.0, swing))))
        self._sim = out

    def _spring(self, t: float) -> tuple[float, float, float]:
        assert self._sim is not None
        i = max(0.0, min(len(self._sim) - 1.001, t / STEP))
        a, b, u = self._sim[int(i)], self._sim[int(i) + 1], i - int(i)
        return tuple(p + (q - p) * u for p, q in zip(a, b, strict=True))

    def pose(self, t: float) -> dict[str, float]:
        """Everything about the body at t, in px of the scene: x, floor (its y), low (the lowest point of the body over the floor), r, sx, sy."""
        return self._once("pose", t, self._posed)

    def _posed(self, t: float) -> dict[str, float]:
        d, (lean, jelly, _) = self._drive(t), self._spring(t)
        e = max(-0.55, min(0.6, d["e"] + jelly))
        step = self._step(t)
        # a person with legs bends them first; only what is left squashes the body
        bend = 0.0
        if self.leg:
            bend = min(0.5, max(0.0, -e) * 1.7) * self.leg
            e = e * 0.6 if e < 0 else e
        sy = 1 + e
        low = self.leg - bend - step["drop"] * self.leg + self.hover * self.size + d["h"]
        return {"x": d["x"] + step["x"] * self.leg, "floor": d["y"], "h": d["h"], "low": low * min(1.0, d["k"]), "r": d["r"] + lean + step["r"], "sx": d["k"] / math.sqrt(sy) if e > 0 else d["k"] * (1 - e * 0.85), "sy": d["k"] * sy, "k": d["k"]}

    # -- the legs ---------------------------------------------------------------
    def _step(self, t: float) -> dict[str, Any]:
        return self._once("step", t, self._stepped)

    def _stepped(self, t: float) -> dict[str, Any]:
        """What the legs do: each foot (x from the body, height, pitch), and what the body does because of it."""
        b, s = self._body(t), self.size / 200
        wide = b.hips * s
        apart = max(wide * 1.12, 0.12 * self.size)
        rest = [(-apart, 0.0, 0.0), (apart, 0.0, 0.0)]
        out = {"feet": rest, "drop": 0.03, "x": 0.0, "r": 0.0, "face": 0.0}
        if not self.leg:
            return out
        for m in self.trips:
            if m.kind != "walk" or not m.at - 0.12 < t < m.until + 0.16:
                continue
            w, n, side = WALKS[m.v["how"]], m.until - m.at, 1 if m.b[0] > m.a[0] else -1
            u = _steady(min(max(t - m.at, 0.0), n), n)
            into = min(ease((t - m.at) / 0.16), ease((m.until - t) / 0.16))
            phase, go = m.v["cycles"] * u, abs(m.b[0] - m.a[0]) / m.v["cycles"]
            reach, p0 = go * w["plant"] / 2, w["plant"] / 2
            feet = []
            for k in (0, 1):
                p = (phase + p0 + 0.5 * k) % 1.0
                if p < w["plant"]:                                             # on the floor: it goes back as fast as the body goes forward
                    q = p / w["plant"]
                    fx, up, tip = reach * (1 - 2 * q), 0.0, -16 * max(0.0, 1 - q * 6) + 30 * max(0.0, q - 0.76) / 0.24
                else:
                    q = (p - w["plant"]) / (1 - w["plant"])
                    fx, up, tip = -reach * math.cos(math.pi * q), w["lift"] * self.leg * math.sin(math.pi * q ** 0.85), 30 + (-16 - 30) * ease(q)
                x0 = rest[k][0] * (1 - 0.55 * into)
                tip *= into                                                    # the foot turns on its toe or on its heel, which stay on the floor
                feet.append((x0 + side * fx * into, up * into + self.size * (0.17 if tip > 0 else 0.05) * abs(math.sin(math.radians(tip))), side * tip))
            wave = math.cos(4 * math.pi * phase + (math.pi if w["plant"] < 0.5 else 0))   # lowest when both feet are apart, highest when they pass; a run is the other way round
            out = {"feet": feet, "drop": 0.03 + (w["low"] + w["bob"] * (0.5 - 0.5 * wave) * 0.0 + w["bob"] * (0.5 + 0.5 * wave)) * into, "x": 0.0, "r": (side * w["lean"] + w["roll"] * math.sin(math.tau * phase)) * into,
                   "face": side * ease((t - m.at + 0.12) / 0.16) * ease((m.until + 0.16 - t) / 0.16)}
        for a, z, beat, amount in self.beats:                                   # dancing: the free heel goes up
            if a < t < z:
                v = math.sin(math.pi * (t - a) / beat) * min(1.0, amount) * ease((t - a) / 0.2) * ease((z - t) / 0.2)
                out = {**out, "feet": [(f[0], f[1] + self.leg * 0.2 * max(0.0, v if k == 0 else -v), f[2] + (16 if k == 0 else -16) * max(0.0, v if k == 0 else -v)) for k, f in enumerate(out["feet"])]}
        return out

    def _foot(self, k: int, t: float) -> tuple[float, float, float]:
        """Sole of a foot, from the point of the floor under the body: x, y, turn. In the air the feet go with the body."""
        p, step = self.pose(t), self._step(t)
        x, up, tip = step["feet"][k]
        air = p["h"] + self.hover * self.size
        fly = ease(air / (0.12 * self.size))
        r = math.radians(p["r"])
        rise = air - 0.12 * self.leg * fly
        if fly > 0:                                                            # they hang under the body, whatever way it turns
            hx, hy = x * 0.9, -p["low"] + self.leg * 0.86
            c, s = math.cos(r), math.sin(r)
            ax, ay = hx * c - (self.leg * 0.86) * s, hy - self.leg * 0.86 + (hx * s + self.leg * 0.86 * c)
            mixed = fly if abs(p["r"]) > 25 else fly * 0.5
            return (x + (ax - x) * mixed) * p["k"], (-up - rise) + (ay + up + rise) * mixed, tip + ((18 if k else -18) + (p["r"] if mixed > 0.5 else 0)) * fly
        return x * p["k"], (-up - rise) * min(1.0, p["k"]), tip

    def _hip(self, k: int, t: float) -> tuple[float, float]:
        p, b, s = self.pose(t), self._body(t), self.size / 200
        x, y, r = (b.hips if k else -b.hips) * s * p["sx"], (b.seat - 6) * s * p["sy"], math.radians(p["r"])
        dx = p["x"] - self.where(t)[0]
        return dx + x * math.cos(r) - y * math.sin(r), -p["low"] + x * math.sin(r) + y * math.cos(r)

    def _leg_at(self, k: int, t: float) -> tuple[float, float, float]:
        """Its hip and the angle from there to the ankle: the leg is drawn from them, so that its chalk goes with it."""
        (hx, hy), (ax, ay) = self._hip(k, t), self._ankle(k, t)
        return hx, hy, math.degrees(math.atan2(ay - hy, ax - hx)) - 90

    def _ankle(self, k: int, t: float) -> tuple[float, float]:
        fx, fy, tip = self._foot(k, t)
        a, up = math.radians(tip), self.size * 0.05
        return fx + up * math.sin(a), fy - up * math.cos(a)

    def _leg_d(self, k: int, t: float) -> str:
        """From the hip at (0, 0) straight down to the ankle, with the knee to a side."""
        (hx, hy), (ax, ay) = self._hip(k, t), self._ankle(k, t)
        far, long = math.dist((hx, hy), (ax, ay)), self.leg - self._body(t).seat * self.size / 200
        out = math.sqrt(max(0.0, (long * 0.5) ** 2 - (min(far, long) * 0.5) ** 2))
        side = self._step(t)["face"] or (0.8 if k else -0.8)
        if ay < hy:                                               # the knee bends to where it goes, also when the leg is upside down
            side = -side
        mx = side * out * 1.25
        return f"M0 0C{mx * 0.9:.1f} {far * 0.45:.1f} {mx * 0.9:.1f} {far * 0.55:.1f} 0 {far:.1f}"

    def _shoe_d(self, k: int, t: float) -> str:
        """A half dome with the sole flat. It turns by changing how long it is on each side of the ankle."""
        s, f = self.size, self._step(t)["face"]
        own = 1 if k else -1
        to = f + own * (1 - abs(f)) * 0.75                                     # -1 to 1: where the toe points
        a, b, h = s * (0.105 - 0.052 * to), s * (0.105 + 0.075 * to), s * 0.088
        if to < 0:
            a, b = s * (0.105 - 0.075 * to), s * (0.105 + 0.052 * to)
        return f"M{-a:.1f} 0C{-a:.1f} {-h * 0.8:.1f} {-a * 0.62:.1f} {-h:.1f} 0 {-h * 1.04:.1f}C{b * 0.62:.1f} {-h:.1f} {b:.1f} {-h * 0.8:.1f} {b:.1f} 0Q{b:.1f} {h * 0.07:.1f} {b * 0.9:.1f} {h * 0.07:.1f}H{-a * 0.9:.1f}Q{-a:.1f} {h * 0.07:.1f} {-a:.1f} 0Z"

    # -- the drawing ------------------------------------------------------------
    def _chalk(self, n: int, thin: bool = False) -> Finish | None:
        """The grain of one piece, with the same stick for all: its marks measure the same on the screen whatever the size. thin: a leg or a brow, without patches of paint."""
        f = self.finish
        return f and Finish(f.kind, seed=f.seed + self.seed % 5000 + 31 * n, **{**f.v, **{k: f.v[k] * STICK for k in ("edge", "scale", "speck")}, "wash": 0.0 if thin else f.v["wash"]})

    def _eye(self, k: int, t: float) -> Eye:
        return self._once(f"eye{k}", t, lambda t: self._eye_now(k, t))

    def _eye_now(self, k: int, t: float) -> Eye:
        from dataclasses import replace

        e = self.face_at(t).eyes[k]
        lift = self._channel("b", t)
        for a, z, _ in self.talks:
            lift += 0.22 * _syllable(t - a, self.seed + 5) * ease((t - a) / 0.12) * ease((z - t) / 0.12)
        shut = self._shut(t)
        o = max(0.0, min(1.0, e.open + min(0.0, self._channel("o", t)))) * (1 - shut)
        up = -0.22 * self.gaze(t)[1]                                            # brows go with the eyes
        return replace(e, open=o, brow=e.brow + lift + up - 0.12 * shut)

    def _turned(self, t: float) -> tuple[float, float]:
        """How much the face is turned to a side and up."""
        x, y = self.gaze(t, lazy=True)
        f = self._step(t)["face"]
        return max(-1.0, min(1.0, x * 0.75 + f * 0.45)), max(-1.0, min(1.0, y * 0.8))

    def _colour_of(self, n: int) -> dict[str, str]:
        """The colours of the face over the nth body: whites, pupils and lines that are seen."""
        main = self.looks[n][2][self.looks[n][1].skin]
        g = colour.grey(main)
        brow = self.brow_color or brow_tone(known_by(*self.looks[n][1:]), main, crossed(*self.looks[n][1:]), BROWS[self._brows() or "round"].read)
        lips = CRIMSON if _apart(main, CRIMSON) > 0.2 else colour.adjust(CRIMSON, -0.2)
        if self.eyes == "tone":
            tint = colour.mix(main, "#ffffff", 0.74) if g < 0.62 else colour.shadow(main, 0.85)
            return {"white": tint, "pupil": main, "line": tint, "ring": "", "heart": tint, "star": tint, "brow": brow, "lips": tint}
        first = lambda far, *options: next((c for c in options if _apart(c, main) > far), options[-1])
        return {"white": "#ffffff", "pupil": self.ink, "line": "#ffffff" if g < 0.3 else self.ink, "ring": self.ink if g > 0.9 else "", "heart": first(0.16, "#ff2f55", "#ffffff"), "star": first(0.24, "#ffe14d", "#ffffff", "#f5317f"), "brow": brow, "lips": lips}

    def _brows(self) -> str:
        """The shape of its brows, or nothing. If it becomes another thing it keeps them: they are who it is."""
        name = (self.brows if isinstance(self.brows, str) else self.looks[0][1].brow) if self.brows else ""
        return "thick" if name == "joined" and self.count == 1 else name

    def _hair(self, t: float) -> float:
        """Where the hair of the brows goes, -1 to 1: it is late, like all that hangs."""
        return max(-1.0, min(1.0, self._spring(t)[2] / 24))

    def _drawn_face(self, n: int, duration: float) -> Group:
        i, c, square = f"{self.id}_{n}", self._colour_of(n), self.eyes == "square"
        r = self.looks[n][1].face[2] * self.size / 200 * self.eye_size * (1.45 if self.count == 1 else 1)
        b, s = self.looks[n][1], self.size / 200
        roam = lambda axis: Fn(lambda t: (b.face[axis] + b.roam[axis] * self._turned(t)[axis]) * s)
        face = Group(f"{i}_face", x=roam(0), y=roam(1))
        brows = self._brows()
        kinds = sorted({k for _, _, f in self.moods for k in f.kinds})
        plain = lambda t: 1 - sum(self.face_at(t).kinds.values())
        swell = lambda t: 0.25 + 0.75 * max(0.0, plain(t))
        ring = {"stroke": c["ring"], "stroke_width": r * 0.15} if c["ring"] else {}
        seen, places = r * (0.92 if ring else 1), []
        for k in range(self.count):
            m, side, p = bool(k) and self.count == 2, 1 if k else -1, f"{i}_{'lr'[k]}"
            gap = 1.1 * r * side if self.count == 2 else 0.0
            # the eye on the far side narrows and comes nearer to the other one: that is all the perspective there is
            near = lambda t, side=side: 1 - 0.16 * max(0.0, -side * self._turned(t)[0])
            eye = Group(p, x=Fn(lambda t, gap=gap, near=near: gap * (0.5 + 0.5 * self._eye(0, t).size) * (0.35 + 0.65 * near(t))))
            ball = Group(f"{p}_ball", scale_x=Fn(lambda t, k=k, near=near: self._eye(k, t).size * near(t) * swell(t)), scale_y=Fn(lambda t, k=k: self._eye(k, t).size * self._eye(k, t).tall * swell(t)),
                         opacity=Fn(lambda t, k=k: 1.0 if self._eye(k, t).open >= 0.1 and plain(t) > 0.5 else 0.0))
            ball.add(Path(f"{p}_white", d=Outline(lambda t, k=k, m=m: white(self._eye(k, t), r, m, square)), fill=c["white"], **ring),
                     Path(f"{p}_pupil", d=Outline(lambda t, k=k, m=m: pupil(self._eye(k, t), seen, self.gaze(t), m, square)), fill=c["pupil"]))
            eye.add(ball, Path(f"{p}_lid", d=Outline(lambda t, k=k: lid_line(self._eye(k, t), r)), fill=None, stroke=c["line"], stroke_width=r * 0.3, scale_x=Fn(near), opacity=Fn(lambda t, k=k: 1.0 if self._eye(k, t).open < 0.1 and plain(t) > 0.5 else 0.0)))
            for name in kinds:
                d, line = special(name, r, m)
                beat = lambda t, name=name: _swell(self.face_at(t).kinds.get(name, 0.0)) * (1 + (0.09 * math.sin(t * 11) if name == "heart" else 0))
                eye.add(Path(f"{p}_{name}", d=d, fill=None if line else c[name], stroke=c["line"] if line else None, stroke_width=r * 0.3 if line else 0, scale_x=Fn(beat), scale_y=Fn(beat), rotation=Fn(lambda t, name=name: 9 * math.sin(t * 5) if name == "star" else 0.0),
                             opacity=Fn(lambda t, name=name: 1.0 if self.face_at(t).kinds.get(name, 0.0) > 0.5 else 0.0)))
            if brows and brows != "joined":
                paint = {"fill": c["brow"]} if filled(brows) else {"fill": None, "stroke": c["brow"], "stroke_width": r * BROWS[brows].thick, "cap": BROWS[brows].cap}
                eye.add(Path(f"{p}_brow", d=Outline(lambda t, k=k, m=m: brow(brows, self._eye(k, t), r, m, self._hair(t))), **paint, finish=self._chalk(90 + k, thin=True)))
            places.append(eye.x)
            face.add(eye)
        if brows == "joined":
            face.add(Path(f"{i}_brow", d=Outline(lambda t: joined(self._eye(0, t), self._eye(1, t), r, (places[0].value(t), places[1].value(t)))), fill=None, stroke=c["brow"], stroke_width=r * BROWS[brows].thick, finish=self._chalk(90, thin=True)))
        if any(q for _, q in self.mouths) or any(q for *_, q in self.talks):
            face.add(Path(f"{i}_mouth", y=r * 1.75, d=Outline(lambda t: self._mouth_d(t, r)), fill=c["lips"], stroke=c["lips"], stroke_width=r * 0.26, scale_x=Fn(lambda t: _swell(self._lips_at(t)[1])), scale_y=Fn(lambda t: _swell(self._lips_at(t)[1])),
                          opacity=Fn(lambda t: 1.0 if self._lips_at(t)[1] > 0.05 else 0.0)))
        return face

    def _lips_at(self, t: float) -> tuple[tuple[float, float, float], float]:
        """The shape of the mouth and how much of it there is."""
        shape, much = MOUTHS["small"], 0.0
        for at, to in self.mouths:
            u = 1.0 if at <= 0 else ease((t - at) / 0.18)
            if u <= 0:
                continue
            if to is None:
                much *= 1 - u
            else:
                shape = tuple(p + (q - p) * (u if much > 0.05 else 1) for p, q in zip(shape, to, strict=True))
                much += (1 - much) * u
        for a, z, lips in self.talks:
            w = ease((t - a) / 0.1) * ease((z - t) / 0.1)
            if lips and w > 0:
                v = _syllable(t - a, self.seed)
                shape = tuple(p + (q - p) * w for p, q in zip(shape, (0.34 - 0.1 * v, 0.06, 0.12 + 0.75 * v), strict=True))
                much = max(much, w)
        return shape, much

    def _mouth_d(self, t: float, r: float) -> str:
        shape, much = self._lips_at(t)
        return mouth(shape, r) if much > 0.05 else mouth(MOUTHS["small"], r)

    def _wake(self, t: float, a: float, z: float) -> str:
        """The wake of a flight: the places where the body has just been, thinner the older they are."""
        if not a < t < z + 0.3:
            return NOTHING
        s, n, left, right = self.size, 9, [], []
        back = [max(a, t - 0.3 * i / n) for i in range(n + 1)]
        pts = [(self.where(q)[0], self.where(q)[1] - (self.hover + 0.5) * s - self._drive(q)["h"]) for q in back]
        if math.dist(pts[0], pts[-1]) < s * 0.3:
            return NOTHING
        for i, (x, y) in enumerate(pts):
            p, q = pts[max(0, i - 1)], pts[min(n, i + 1)]
            far = math.dist(p, q) or 1.0
            nx, ny = (q[1] - p[1]) / far, -(q[0] - p[0]) / far
            w = s * 0.34 * (1 - i / n) ** 0.8
            left.append((x + nx * w, y + ny * w))
            right.append((x - nx * w, y - ny * w))
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (*left, *reversed(right))) + "Z"

    def _prepare(self, duration: float) -> None:
        self.moods.sort(key=lambda m: m[0])
        self.mouths.sort(key=lambda m: m[0])
        said = [g[0] for g in self.gazes if not g[3]]
        self.gazes = sorted((g for g in self.gazes if not g[3] or not any(-0.35 < g[0] - s < 0.2 for s in said)), key=lambda g: g[0])
        rng = random.Random(self.seed * 7919 + 1)
        self._glances, t = [], 0.7 + rng.random()
        while t < duration:
            self._glances.append((t, (0.0, 0.0) if rng.random() < 0.45 else (rng.uniform(-0.3, 0.3), rng.uniform(-0.16, 0.16))))
            t += 0.7 + rng.random() * 1.5
        busy = [m[0] for m in self.moods] + list(self.shuts)
        self.shuts += [at + 0.05 for at, _, f in self.moods if at > 0 and f.eyes[0].size < 1.1 and not f.kinds]            # the eyes change behind a blink, unless they open in surprise
        t = 1.0 + rng.random() * 1.2
        while t < duration - 0.2:
            if all(abs(t - b) > 0.45 for b in busy):
                self.shuts.append(t)
                if rng.random() < 0.2:
                    self.shuts.append(t + 0.24)
            t += 1.6 + rng.random() * 2.2

    def element(self, duration: float) -> Group:
        """The character as one group, in the time of its scene. Call it once, after the last order."""
        if self._sim is not None:
            raise ValueError(f"{self.id!r}: element() was already called; give all the orders first and make a new ShapeGuy for another scene")
        self._prepare(duration)
        self._springs(duration)
        i, s = self.id, self.size / 200
        out = Group(i)
        first = self.looks[0][2]["main"]
        here = lambda k: Fn(lambda t: self.pose(t)[k])
        if self.shadow:
            wide = self._width(self.looks[0][1]) * (0.3 if self.hover and not self.leg else 0.42) if self.made is None else (self.box[2] - self.box[0]) / (self.box[3] - self.box[1]) * self.size * 0.4
            wide = max(wide, self.size * 0.2 + (self.looks[0][1].hips * s if self.leg else 0))
            high = lambda t: max(0.0, self.floor - self.where(t)[1] + self.pose(t)["h"]) / self.size
            out.add(Ellipse(f"{i}_shadow", x=here("x"), y=self.floor, rx=wide, ry=wide * 0.14, fill="#0b0b1a", scale_x=Fn(lambda t: self.pose(t)["k"] * max(0.35, 1 - 0.45 * high(t))), scale_y=Fn(lambda t: self.pose(t)["k"] * max(0.35, 1 - 0.45 * high(t))),
                            opacity=Fn(lambda t: self.shadow * max(0.0, 1 - 0.75 * high(t)) * max(0.0, 1 - 2 * max(0.0, self.where(t)[1] - self.floor) / self.size))))
        for n, (a, z) in enumerate(self.trails):
            out.add(Path(f"{i}_wake{n}", d=Outline(lambda t, a=a, z=z: self._wake(t, a, z)), fill=first, opacity=0.24))
        if self.leg:
            limbs = self.looks[0][1].limbs
            tone_ = self.leg_color or (tone(limbs, self.looks[0][2]) if limbs else colour.adjust(ink(first), light=-0.03))
            shoe = self.shoe_color or tone_
            legs = Group(f"{i}_legs", x=Fn(lambda t: self.where(t)[0]), y=here("floor"), opacity=Fn(lambda t: 1.0 if self.pose(t)["k"] > 0.12 else 0.0))
            def limb(k: int, name: str, c: str, sole: str) -> list[Element]:
                at = lambda f, j: Fn(lambda t: f(k, t)[j])
                return [Path(f"{i}_{name}leg{k}", d=Outline(lambda t: self._leg_d(k, t)), fill=None, stroke=c, stroke_width=self.size * 0.085, cap="butt", x=at(self._leg_at, 0), y=at(self._leg_at, 1), rotation=at(self._leg_at, 2), finish=self._chalk(80 + k, thin=True)),
                        Path(f"{i}_{name}shoe{k}", d=Outline(lambda t: self._shoe_d(k, t)), x=at(self._foot, 0), y=at(self._foot, 1), rotation=at(self._foot, 2), fill=sole, finish=self._chalk(82 + k, thin=True))]
            for k in (0, 1):
                legs.add(*limb(k, "", tone_, shoe))
                if k == 0 and any(m.kind == "walk" for m in self.trips):        # seen from the side, the far leg is in shadow: that keeps the two apart when they cross
                    legs.add(Group(f"{i}_shade", opacity=Fn(lambda t: 0.2 * abs(self._step(t)["face"])), children=limb(0, "far", "#0b0b1a", "#0b0b1a")))
            out.add(legs)
        half = 0.5 * self.size if self.hover and not self.leg else 0.0          # what floats turns around its middle; what stands, around its base
        rig = Group(f"{i}_rig", x=here("x"), y=Fn(lambda t: self.pose(t)["floor"] - self.pose(t)["low"] - half), rotation=here("r"), scale_x=here("sx"), scale_y=here("sy"))
        for n, (at, body, colors) in enumerate(self.looks):
            until = self.looks[n + 1][0] if n + 1 < len(self.looks) else None
            on = 1.0 if at <= 0 and until is None else Fn(lambda t, at=at, until=until: 1.0 if (at <= 0 or t >= at) and (until is None or t < until) else 0.0)
            wear = Group(f"{i}_look{n}", y=half, opacity=on)
            if self.made is not None:
                x0, y0, x1, y1 = self.box
                k = self.size / (y1 - y0)
                wear.add(Group(f"{i}_made", scale_x=k, scale_y=k, x=-(x0 + x1) / 2 * k, y=-y1 * k, children=[self.made]))
            else:
                swing = lambda amount, _pivot, q: Fn(lambda t: amount * self._spring(max(0.0, t - 0.02 * q))[2])
                wear.add(Group(f"{i}_body{n}", children=draw(f"{i}_{n}", body, colors, s, swing, lambda q, n=n: self._chalk(20 * n + q))))
            rig.add(wear.add(self._drawn_face(n, duration)))
        out.add(rig)
        for n, (name, at, dur) in enumerate(self.signs):
            b = self._body(at)
            at_face, wide = name == "tears", self._width(b) / 2
            if at_face:                                                        # they come out of the eyes, wherever these are
                up, wide = b.face[1] * s, 2.1 * b.face[2] * s * self.eye_size
            else:
                up = -0.95 * (self._height(b))
            spot = lambda axis, up=up, at_face=at_face: Fn(lambda t: self._spot(t, up, at_face)[axis])
            out.add(Group(f"{i}_sign{n}", x=spot(0), y=spot(1), children=[drawn := sign(f"{i}_s{n}", name, at, dur, self.size, wide)]))
            for q, e in enumerate(e for e in drawn.iter() if not isinstance(e, Group)):
                e.finish = self._chalk(100 + 10 * n + q, thin=True)
        return out

    def _spot(self, t: float, up: float, turned: bool) -> tuple[float, float]:
        """A point of the axis of the body, `up` px over its base."""
        p = self.pose(t)
        y, r = up * p["sy"], math.radians(p["r"] if turned else 0)
        return p["x"] - y * math.sin(r) + (self._turned(t)[0] * self._body(t).roam[0] * self.size / 200 if turned else 0), p["floor"] - p["low"] + y * math.cos(r)

    def _height(self, b: Body) -> float:
        return -min((bounds(p.d)[1] for p in b.parts), default=-200.0) * self.size / 200

    def _width(self, b: Body) -> float:
        """Of the body, in px."""
        if not b.parts:
            return (self.box[2] - self.box[0]) / (self.box[3] - self.box[1]) * self.size
        boxes = [bounds(p.d) for p in b.parts]
        return (max(q[2] for q in boxes) - min(q[0] for q in boxes)) * self.size / 200


# ----------------------------------------------------------------------------- small functions of time
def _steady(t: float, n: float) -> float:
    """0 to 1 in n seconds: soft at both ends and the same speed in between, so that feet do not slide."""
    a = min(0.22, n / 3)
    u = min(max(t, 0.0), n)
    return (u * u / (2 * a) if u < a else u - a / 2 if u < n - a else n - a - (n - u) ** 2 / (2 * a)) / (n - a)


def _syllable(t: float, seed: int) -> float:
    """0 to 1: the rhythm of somebody speaking, some 5 syllables per second of different strength, with a pause now and then."""
    if t < 0:
        return 0.0
    k = int(t * SYLLABLES)
    r = random.Random(seed * 131 + k).random()
    return 0.0 if r < 0.12 else (0.45 + 0.55 * r) * math.sin(math.pi * (t * SYLLABLES - k)) ** 1.4


def _swell(u: float) -> float:
    """From nothing to full size going a little beyond."""
    return 0.0 if u <= 0 else 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2


def _apart(a: str, b: str) -> float:
    return math.dist(colour.oklab(a), colour.oklab(b))


def names() -> Sequence[str]:
    return tuple(BODIES)
