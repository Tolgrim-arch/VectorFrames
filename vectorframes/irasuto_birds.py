"""Birds for the style vector-irasutoya: pigeons, crows, gulls, eagles, hawks, sparrows, hens, ducks and geese, seen from the side.

    paz = Bird("paz", "white_pigeon", x=200, y=1500, size=3).walk(600, at=0.3).peck(2.2).fly(1200, 500, at=4, until=6)
    rey = Bird("rey", "golden_eagle", x=-200, y=400, air=True).glide(1300, 500, until=5)
    cua = Bird("cua", "mallard", x=200, y=1300, size=2).swim(800, until=5).dabble(5.2)

(x, y) is the floor (or the branch, or the surface of the water) under its feet and `side` where it looks (1 right, -1 left). At the same `size` it has the real scale
next to an `Irasuto`, so a sparrow needs size 4 or more to be the main character. Feelings, gaze and talk are those of `Irasuto`: with them the beak opens.
Every breed is a row of BIRDS and every body a row of FRAMES: a new bird is data, not code.

How it works: the body is a rigid drop, the neck a chain of discs, and each open wing two flat pieces that are projected as they beat: the outer one goes later.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass
from functools import partial
from typing import Any

from vectorframes import colour
from vectorframes.drawing import curve, soft, tube
from vectorframes.elements import Element, Ellipse, Gradient, Group, Path, Rect
from vectorframes.faces import one_of, switch
from vectorframes.finish import Finish
from vectorframes.gait import Fn, ease
from vectorframes.irasuto import EYE, EYES3, WHITE_LINE, Irasuto, ink, pale
from vectorframes.irasuto_pets import TAU, Beast, Pet, Pose, Q, _joint, _mix

SKULL = curve([(0, -98), (66, -80), (98, -18), (88, 44), (44, 90), (-10, 98), (-70, 72), (-99, 6), (-76, -64)])
NECK = 7                                                                      # pieces of the neck


@dataclass(frozen=True)
class Frame:
    """A body in its own drawing units; `k` takes them to the scale of a person. Heights are negative."""

    k: float
    length: float                        # half of the body, along it
    r: float                             # half of its thickness
    y: float                             # height of the middle of the body, standing
    pitch: float                         # how much the breast is raised, in degrees
    head: tuple[float, float, float]     # from the middle of the body, standing, and its radius
    neck: tuple[float, float]            # radius at the body and at the head
    leg: tuple[float, float, float]      # above and below the ankle, and thickness
    tail: tuple[float, float, float]     # length, width, degrees above the back
    wing: tuple[float, float, float]     # inner and outer length, and width
    tip: str = "round"                   # pointed round fingers
    folded: float = 1.2                  # how far back the closed wing goes, in halves of the body
    beat: float = 4.0                    # wing beats per second
    bursts: bool = False                 # it beats for a while and glides for another
    step: float = 60.0
    speed: tuple[float, float] = (90.0, 300.0)   # walking and running, px per second at size 1
    bob: float = 0.3                     # how much the head goes back and forth when it walks
    thigh: float = 0.0
    toes: str = "toes"                   # toes web
    air: tuple[float, float] = (1.28, -0.3)      # where the head goes in flight, in lengths and thicknesses of the body


FRAMES: dict[str, Frame] = {
    "pigeon": Frame(0.44, 92, 57, -112, 24, (74, -88, 37), (47, 31), (30, 48, 5.5), (74, 26, -6), (78, 104, 84), "pointed", 1.34, 5.0, False, 62, (74, 230), 1.0),
    "crow": Frame(0.6, 98, 53, -124, 20, (84, -66, 42), (46, 36), (36, 54, 6), (78, 28, -4), (92, 116, 96), "fingers", 1.42, 3.2, False, 74, (110, 300), 0.4, 26),
    "gull": Frame(0.6, 104, 51, -118, 9, (86, -74, 39), (44, 33), (35, 53, 5.5), (62, 26, -2), (126, 176, 68), "pointed", 1.5, 2.6, True, 66, (110, 300), 0.25, 0, "web"),
    "eagle": Frame(0.8, 108, 66, -146, 50, (54, -118, 43), (58, 40), (48, 60, 8.5), (88, 40, -8), (162, 186, 122), "fingers", 1.24, 2.0, True, 78, (130, 330), 0.15, 42),
    "hawk": Frame(0.6, 96, 54, -138, 52, (46, -100, 38), (46, 34), (48, 63, 7), (84, 26, -6), (118, 160, 86), "pointed", 1.4, 3.4, True, 66, (110, 300), 0.15, 30),
    "sparrow": Frame(0.3, 72, 55, -82, 26, (50, -56, 43), (48, 38), (24, 38, 5), (66, 19, 4), (52, 62, 66), "round", 1.16, 6.0, False, 64, (110, 220), 0.0),
    "hen": Frame(0.6, 92, 66, -134, 10, (74, -100, 32), (48, 24), (40, 56, 6.5), (56, 50, 46), (66, 62, 84), "round", 0.8, 5.0, False, 74, (110, 330), 0.9, 32),
    "rooster": Frame(0.68, 90, 62, -150, 18, (64, -126, 32), (50, 24), (50, 70, 7), (96, 40, 50), (70, 66, 84), "round", 0.84, 4.6, False, 88, (120, 360), 0.8, 32),
    "chick": Frame(0.35, 50, 47, -66, 12, (26, -54, 41), (40, 36), (20, 28, 4.5), (18, 15, 20), (24, 20, 30), "round", 0.6, 6.0, False, 46, (90, 210), 0.35),
    "duck": Frame(0.6, 108, 56, -88, 6, (86, -92, 39), (44, 30), (23, 35, 7), (44, 26, 20), (90, 108, 74), "pointed", 1.08, 5.0, False, 56, (100, 250), 0.3, 0, "web", (1.6, -0.35)),
    "goose": Frame(0.63, 122, 65, -126, 9, (104, -196, 35), (46, 23), (37, 54, 8), (48, 30, 16), (118, 132, 88), "pointed", 1.08, 3.6, False, 74, (110, 320), 0.3, 0, "web", (2.1, -0.4)),
}
_GULL, _RED = {"kind": "gull", "coat": "#ffffff", "wing": "#b9c3cc", "quill": "#b9c3cc", "tips": "#474247", "beak": "gull", "bill": "#f2b134", "legs": "#eea54a"}, "#e4483f"
# coat, belly, wing and quill (the long feathers of the wing and the tail) are colours; `beak` is a shape and `bill` its colour
BIRDS: dict[str, dict[str, Any]] = {
    "pigeon": {"kind": "pigeon", "coat": "#a9b2bd", "hood": "#7e8a99", "sheen": ("#6fa58f", "#a98bb5"), "wing": "#bcc4cd", "quill": "#6d7683", "bars": "#5b6270", "beak": "thin", "bill": "#6b6468", "legs": "#ea7d72", "iris": "#f0995a"},
    "white_pigeon": {"kind": "pigeon", "coat": "#ffffff", "beak": "thin", "bill": "#f0a9a0", "legs": "#ee8f86"},
    "crow": {"kind": "crow", "coat": "#4a4852", "wing": "#3c3a45", "quill": "#33313c", "beak": "crow", "bill": "#2f2c34", "legs": "#3a363d"},
    "seagull": _GULL,
    "eagle": {"kind": "eagle", "coat": "#6b4a3a", "hood": "#ffffff", "wing": "#5c3f32", "quill": "#4a332a", "tail": "#ffffff", "beak": "hook", "bill": "#f5b82e", "legs": "#f5b82e", "iris": "#f8dd7a", "stern": 1},
    "golden_eagle": {"kind": "eagle", "coat": "#85593a", "hood": "#c08a4c", "wing": "#704a31", "quill": "#523628", "tail": "#523628", "beak": "hook", "bill": "#5d5358", "cere": "#f5c33e", "legs": "#f5c33e", "iris": "#f3c052", "stern": 1},
    "falcon": {"kind": "hawk", "coat": "#6f7f92", "belly": "#f7ecd9", "barred": "#8d8078", "wing": "#5f6f83", "quill": "#48566a", "hood": "#4d5a6d", "face": "#f7ecd9", "beak": "hook", "bill": "#4d5058", "cere": "#f5c33e", "legs": "#f5c33e", "iris": "#f8dd7a", "stern": 1},
    "hawk": {"kind": "hawk", "coat": "#a9774a", "belly": "#fbeed8", "barred": "#b98a5c", "wing": "#8f603b", "quill": "#6b472e", "tailbars": "#6b472e", "beak": "hook", "bill": "#5d5358", "cere": "#f5c33e", "legs": "#f5c33e", "iris": "#f8dd7a", "stern": 1},
    "sparrow": {"kind": "sparrow", "coat": "#c79a6b", "belly": "#fbf1e2", "wing": "#a9713f", "quill": "#7b5132", "bars": "#fbf1e2", "cap": "#9a5c33", "face": "#fffaf0", "spot": "#54423c", "bib": "#54423c", "beak": "cone", "bill": "#54474a", "legs": "#d99a72"},
    "hen": {"kind": "hen", "coat": "#ffffff", "comb": _RED, "beak": "hen", "bill": "#f5b82e", "legs": "#f0a93a"},
    "brown_hen": {"kind": "hen", "coat": "#c8783f", "wing": "#b5672f", "quill": "#8a4c28", "tail": "#8a4c28", "comb": _RED, "beak": "hen", "bill": "#f5c45a", "legs": "#f0b04a"},
    "rooster": {"kind": "rooster", "coat": "#c4642f", "hood": "#f0a93c", "belly": "#7c3a2b", "wing": "#a84a2b", "quill": "#2f6a60", "plumes": ("#2f6a60", "#3f8474", "#275650"), "comb": _RED, "beak": "hen", "bill": "#f5c45a", "legs": "#f0b04a"},
    "white_rooster": {"kind": "rooster", "coat": "#ffffff", "plumes": ("#ffffff", "#ffffff", "#ffffff"), "comb": _RED, "beak": "hen", "bill": "#f5b82e", "legs": "#f0a93a"},
    "chick": {"kind": "chick", "coat": "#fddc62", "wing": "#f8cc42", "beak": "cone", "bill": "#f39a3c", "legs": "#f39a3c"},
    "duck": {"kind": "duck", "coat": "#ffffff", "beak": "flat", "bill": "#f6b234", "legs": "#f39a3c"},
    "mallard": {"kind": "duck", "coat": "#c9c3bb", "hood": "#2f7d5c", "ring": "#ffffff", "breast": "#8a5238", "wing": "#a3988c", "quill": "#6f635c", "speculum": "#4a78c8", "tail": "#ffffff", "beak": "flat", "bill": "#f0c33c", "legs": "#f08c3c"},
    "brown_duck": {"kind": "duck", "coat": "#c49a6c", "wing": "#a97c50", "quill": "#7d5a3c", "speculum": "#4a78c8", "beak": "flat", "bill": "#e59a4a", "legs": "#ea8c4c"},
    "goose": {"kind": "goose", "coat": "#ffffff", "beak": "goose", "bill": "#f39a3c", "legs": "#f39a3c"},
    "grey_goose": {"kind": "goose", "coat": "#a99c90", "belly": "#f1ebe2", "wing": "#8f8277", "quill": "#6b6059", "beak": "goose", "bill": "#f0a07a", "legs": "#ee9a86"},
}
FIRST_BIRD = {"gull": "seagull", "dove": "white_pigeon", "bald_eagle": "eagle"}
STANCES = ("stand", "sit", "sleep", "swim", "dabble")
DEEDS = ("peck", "preen", "call", "flap")
WATER = ("duck", "goose", "gull")
EXTRA2 = ("scarf", "bow", "crown", "cap")
FEET2 = ("fn", "ff")
BEAKS: dict[str, tuple[list, list]] = {                                        # above and below, for a head of radius 100
    "cone": ([(70, -28), (112, -18), (150, 10, Q), (70, 14)], [(72, 8, Q), (142, 10, Q), (108, 32), (72, 38)]),
    "thin": ([(82, -12), (116, -13), (148, 2), (150, 22, Q), (82, 14)], [(80, 10, Q), (142, 15, Q), (110, 29), (80, 30)]),
    "crow": ([(62, -46), (124, -42), (176, -10), (196, 24, Q), (68, 16)], [(70, 10, Q), (182, 20, Q), (120, 42), (70, 48)]),
    "gull": ([(74, -26), (140, -23), (178, -12), (184, 28, Q), (164, 14), (76, 14)], [(76, 10, Q), (166, 14, Q), (150, 38), (76, 38)]),
    "hook": ([(68, -36), (106, -40), (143, -14), (139, 46, Q), (121, 18), (70, 20)], [(74, 12, Q), (118, 16, Q), (102, 38), (76, 38)]),
    "hen": ([(76, -24), (118, -18), (146, 10), (142, 26, Q), (78, 16)], [(78, 10, Q), (132, 16, Q), (106, 36), (78, 38)]),
    "flat": ([(66, -26), (112, -6), (164, -4), (194, 6), (190, 24), (134, 26), (68, 30)], [(70, 22, Q), (180, 22, Q), (150, 42), (72, 48)]),
    "goose": ([(62, -46), (112, -26), (164, 6), (166, 26), (110, 30), (66, 30)], [(70, 24, Q), (156, 26, Q), (120, 48), (72, 50)]),
}
GAPE = {"laugh": 20, "gasp": 24, "shout": 32, "wail": 28, "teeth": 12, "tongue": 16, "guffaw": 26, "awe": 28, "droop": 6, "o": 10, "a": 22, "e": 12, "m": 0}   # how much each mouth opens a beak


def _affine(ux: float, uy: float, vx: float, vy: float) -> tuple[float, float, float, float]:
    """The matrix that takes (1, 0) to u and (0, 1) to v, as a turn, two scales and another turn."""
    e, f, g, h = (ux + vy) / 2, (ux - vy) / 2, (uy + vx) / 2, (uy - vx) / 2
    q, r = math.hypot(e, h), math.hypot(f, g)
    a, b = math.atan2(g, f), math.atan2(h, e)
    sy = q - r
    return math.degrees((b + a) / 2), q + r, sy if abs(sy) > 0.02 else math.copysign(0.02, sy), math.degrees((b - a) / 2)


def _turn(x: float, y: float, pitch: float) -> tuple[float, float]:
    """A point of the body when its breast goes up `pitch` degrees."""
    c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    return x * c + y * s, y * c - x * s


class Bird(Beast):
    known = tuple(FRAMES)

    def __init__(self, id: str, breed: str = "pigeon", *, x: Any = 540, y: float = 1500, size: float = 1.0, side: int = 1, coat: str | None = None, extras: Sequence[str] = (), accent: str = "#e0566a", eye_color: str | None = None,
                 head_size: float = 1.0, air: bool = False, carry: Element | None = None, shadow: bool = True, facing: Any = None, finish: str | Finish | None = "soft_chalk", seed: int = 1, **look: Any) -> None:
        """breed: one of BIRDS. coat: another main colour. `look`: any other value of a breed (belly, wing, quill, hood, bill, legs, tail...). air: it is already flying when the scene begins.
        carry: an element in the beak, drawn around the point where it is held, in px of the scene."""
        breed = FIRST_BIRD.get(breed, breed)
        self.breed, row = breed, BIRDS[one_of(breed, BIRDS, "breed")]
        known = sorted({k for r in BIRDS.values() for k in r})
        if unknown := set(look) - set(known):
            raise ValueError(f"a bird has no {', '.join(sorted(unknown))}: use {', '.join(known)}")
        self.look = {**row, **look, **({"coat": coat} if coat else {})}
        fur, over = self.look["coat"], self.look.get("face") or self.look.get("hood") or self.look["coat"]
        super().__init__(id, x=x, y=y, size=size, kind=self.look["kind"], skin=fur, eye_color=eye_color or ("#f6ead2" if self._dark(over) and not self.look.get("iris") else EYE), accent=accent, turn=0.8, shadow=shadow, finish=finish, seed=seed)
        self.extras, self.side, self.carry, self.air = tuple(one_of(e, EXTRA2, "extra") for e in extras), 1 if side >= 0 else -1, carry, air
        self.f = FRAMES[self.kind]
        self.k, self.hr = size * self.f.k, self.f.head[2] * head_size
        self.edge = 3.2 * self.f.k ** -0.25                                     # the grey contour does not get thin in the small ones
        self.sits: list[tuple[float, str]] = [(0.0, "stand")]
        self.trips: list[dict[str, Any]] = []
        self.flights: list[dict[str, Any]] = []
        self.acts: list[tuple[str, float, float]] = []
        self.turns: list[tuple[float, int]] = [(-1.0, self.side)]
        self._seen: dict[float, Pose] = {}
        if facing is not None:
            self.facing(facing)

    # -- direction --------------------------------------------------------------
    def _sized(self, size: float) -> None:
        self.k *= size / self.size
        self.size = size

    def _can(self, name: str) -> None:
        if name in ("swim", "dabble") and self.kind not in WATER:
            raise ValueError(f"a {self.kind} does not {name}: use {', '.join(n for n, r in BIRDS.items() if r['kind'] in WATER)}")

    def _to(self, name: str, at: float) -> Bird:
        self._can(name)
        self.sits.append((at, name))
        return self

    def stand(self, at: float = 0.0) -> Bird:
        """On its feet. It also ends any other posture."""
        return self._to("stand", at)

    def sit(self, at: float = 0.0) -> Bird:
        """The body over the feet: on its nest, or resting."""
        return self._to("sit", at)

    def sleep(self, at: float = 0.0) -> Bird:
        """Seated, with the head sunk in the feathers and the eyes closed."""
        self.feel("asleep", at)
        return self._to("sleep", at)

    def dabble(self, at: float = 0.0) -> Bird:
        """Head down in the water and tail up, until another posture."""
        return self._to("dabble", at)

    def peck(self, at: float, until: float | None = None) -> Bird:
        """The beak on the floor, again and again: it eats what is ahead."""
        return self._act("peck", at, until, 1.6)

    eat = graze = peck

    def preen(self, at: float, until: float | None = None) -> Bird:
        """Tidies the feathers of its back with the beak."""
        return self._act("preen", at, until, 1.8)

    def call(self, at: float, until: float | None = None) -> Bird:
        """Head up and beak open: it crows, caws, quacks or honks."""
        return self._act("call", at, until, 1.3)

    def flap(self, at: float, until: float | None = None) -> Bird:
        """Opens and beats its wings without leaving the floor."""
        return self._act("flap", at, until, 1.2)

    def _posture(self, at: float) -> str:
        return [n for t, n in sorted(self.sits, key=lambda r: r[0]) if t <= at][-1]

    def _where(self) -> tuple[float, float]:
        """Where the last movement leaves it, in the scene."""
        x = self.x.value(0) if hasattr(self.x, "value") else self.x
        return float(x) + sum(m["go"] for m in (*self.trips, *self.flights) if not m["spot"]), float(self.y) + sum(m["rise"] for m in self.flights)

    def _free(self, name: str, at: float, until: float) -> None:
        for m in (*self.trips, *self.flights):
            if at < m["until"] - 1e-6 and until > m["at"] + 1e-6:
                raise ValueError(f"{name} at {at:g} s begins before the movement that ends at {m['until']:.2f} s")

    def _aloft(self, at: float) -> bool:
        """Whether it is in the air just before `at`."""
        before = [m for m in self.flights if m["until"] <= at + 1e-6]
        return not max(before, key=lambda m: m["until"])["land"] if before else self.air

    def _trip(self, gait: str, to: float | None, at: float, until: float | None, speed: float | None, usual: float) -> Bird:
        if self._aloft(at):
            raise ValueError(f"{self.id!r} is in the air at {at:g} s: end the flight with land=True before it moves on the floor")
        k = self.size
        go = None
        if to is not None:
            go = to - self._where()[0]
            if abs(go) < 1:
                raise ValueError(f"{gait}({to:g}): {self.id!r} is already there")
            v = abs(speed) if speed else abs(go) / max(0.05, until - at - 0.25) if until else usual * k
        elif until is None:
            raise ValueError(f"{gait} on the spot needs `until`, the end of the scene")
        else:
            v = abs(speed) if speed else usual * k
            go = v * (until - at) * (1 if (speed or self.side) > 0 else -1)
        until = until or at + abs(go) / v + 0.25
        self._free(f"a {gait}", at, until)
        quick = min(1.7, max(1.0, v / k / self.f.speed[0]) ** 0.5)
        step = self.f.step * self.k * quick * (1.15 if gait == "hop" else 1)
        n = max(1, round(abs(go) / step))
        self.trips.append({"at": at, "until": until, "go": go, "spot": to is None, "gait": gait, "n": n, "step": abs(go) / n / self.k})
        want = "swim" if gait == "swim" else "stand"
        if self._posture(at) != want:
            self._to(want, at)
        return self._face_to(1 if go > 0 else -1, at)

    def walk(self, to: float | None = None, at: float = 0.0, until: float | None = None, *, speed: float | None = None, run: bool = False) -> Bird:
        """To x = `to`, or on the spot for a background that goes back. A sparrow hops, a pigeon and a hen move the head, a duck and a goose waddle."""
        return self._trip("hop" if self.kind == "sparrow" else "walk", to, at, until, speed, self.f.speed[1 if run else 0])

    def hop(self, to: float | None = None, at: float = 0.0, until: float | None = None, *, speed: float | None = None) -> Bird:
        """With both feet at once, as a sparrow or a crow in a hurry."""
        return self._trip("hop", to, at, until, speed, self.f.speed[0] * 1.3)

    def swim(self, to: float | None = None, at: float = 0.0, until: float | None = None, *, speed: float | None = None) -> Bird:
        """On the water, whose surface is `y`. Without `to` nor `until` it only floats."""
        self._can("swim")
        if to is None and until is None:
            return self._to("swim", at)
        return self._trip("swim", to, at, until, speed, 90.0)

    def _go(self, how: str, to: float | None, y: float | None, at: float, until: float | None, land: bool, high: float | None, perch: bool, speed: float) -> Bird:
        x0, y0 = self._where()
        go, rise = 0.0 if to is None else to - x0, 0.0 if y is None else y - y0
        up = self._aloft(at)
        far = math.hypot(go, rise)
        if to is None and y is None:
            if until is None:
                raise ValueError("a flight on the spot needs `until`, the end of the scene")
            land, up = land and not (up or at <= 0), up or at <= 0
            self.air = self.air or at <= 0
        until = until or at + max(0.7, far / (speed * self.size ** 0.5) + (0 if up else 0.3) + (0.35 if land else 0))
        self._free(f"a {how}", at, until)
        high = high if high is not None else 0.0 if up and not land else (0.2 * abs(go) + 40 * self.k) * (1.0 if not up else 0.3)
        self.flights.append({"at": at, "until": until, "go": go, "rise": rise, "spot": to is None, "how": how, "land": land, "up": up, "high": high, "perch": perch})
        if go:
            self._face_to(1 if go > 0 else -1, at)
        now = self._posture(at)
        if now != "stand" and not up:
            self._to("stand", at)
        return self

    def fly(self, to: float | None = None, y: float | None = None, at: float = 0.0, until: float | None = None, *, land: bool | None = None, high: float | None = None, perch: bool = False) -> Bird:
        """Beating its wings to (to, y): it takes off if it was on the floor, and lands there. land=False: it stays in the air, or leaves the frame. Without `to` nor `y` it flies on the spot, for a sky that goes back.
        high: px of the scene that the path rises over the straight line. perch: it ends on something thin (a branch, a wire), without a shadow."""
        return self._go("fly", to, y, at, until, land if land is not None else to is not None or y is not None, high, perch, 620)

    def glide(self, to: float | None = None, y: float | None = None, at: float = 0.0, until: float | None = None, *, land: bool = False, high: float | None = None, perch: bool = False) -> Bird:
        """With the wings open and still."""
        return self._go("glide", to, y, at, until, land, high, perch, 520)

    def dive(self, to: float, y: float, at: float = 0.0, until: float | None = None) -> Bird:
        """Falls on its prey with the wings half closed, faster and faster. Follow it with a `fly` or a `glide` that takes it up."""
        return self._go("dive", to, y, at, until, False, 0.0, False, 1500)

    @property
    def traits(self) -> dict[str, Any]:
        return {**Irasuto.traits.fget(self), "style": "Bird", "tells": {"breed": self.breed, "colour": self.skin, "extras": self.extras}}   # type: ignore[attr-defined]

    # -- time -------------------------------------------------------------------
    def _way(self, m: dict[str, Any], t: float) -> float:
        """The part of a flight that is done: it leaves and arrives slowly if there is a floor there."""
        wait = 0.0 if m["up"] else 0.13
        u = min(1.0, max(0.0, (t - m["at"] - wait) / (m["until"] - m["at"] - wait)))
        if m["how"] == "dive":
            return u ** 1.7
        a, z = 0.0 if m["up"] else 0.3, 0.42 if m["land"] else 0.0
        full = 1 - a / 2 - z / 2
        if u < a:
            return u * u / (2 * a) / full
        if u > 1 - z:
            return 1 - (1 - u) ** 2 / (2 * z) / full
        return (u - a / 2) / full

    def _turned(self, m: dict[str, Any], t: float) -> float:
        c = Pet._gone(m, t) * m["n"]
        if m["gait"] != "hop":
            return c
        n = math.floor(c + 1e-9)
        return n + min(1.0, (c - n) / 0.62)

    def place(self, t: float) -> tuple[float, float]:
        """How far its feet are from where it began, in px of the scene."""
        x = sum(m["go"] * self._turned(m, t) / m["n"] for m in self.trips if not m["spot"] and t > m["at"])
        y = 0.0
        for m in self.flights:
            if t > m["at"]:
                u = self._way(m, t)
                x += m["go"] * u
                y += m["rise"] * u - m["high"] * 4 * u * (1 - u)
        return x, y

    def _flight(self, t: float) -> tuple[float, float, float, float, float]:
        """How much it flies, glides, dives, takes off and lands at one moment, each from 0 to 1."""
        air = glide = dive = off = down = 0.0
        if self.air and not any(m["at"] <= t for m in self.flights):
            air = 1.0
        for m in sorted(self.flights, key=lambda m: m["at"]):
            if t < m["at"]:
                break
            u, left = t - m["at"], m["until"] - t
            air = 1.0 if m["up"] else ease((u - 0.1) / 0.12)
            if m["land"]:
                air = min(air, ease((left + 0.05) / 0.16))
                down = ease(1 - left / 0.5) if left > 0 else ease(1 + left / 0.18)
            else:
                down = 0.0
            off = 0.0 if m["up"] else ease(u / 0.12) * (1 - ease((u - 0.35) / 0.4))
            glide = self._blend(glide, m["how"] == "glide", u) * (1 - down)
            dive = self._blend(dive, m["how"] == "dive", u)
        return air, glide, dive, off, down

    @staticmethod
    def _blend(before: float, on: bool, u: float) -> float:
        return before + (float(on) - before) * ease(u / 0.3)

    def _pose(self, name: str) -> Pose:
        """The body (x, y, pitch), the head from it, and the feet."""
        f = self.f
        hx, hy, _ = f.head
        p: Pose = {"x": 0, "y": f.y, "pitch": f.pitch, "hx": hx, "hy": hy, "nod": 0, "tail": f.tail[2], "back": 1.0, "wet": 0.0}
        for n, foot in enumerate(FEET2):
            p |= {f"{foot}x": 4 + (-9 if n == 0 else 11), f"{foot}y": 0, f"{foot}a": 0}
        if name in ("sit", "sleep"):
            p |= {"y": -f.r * 0.94, "pitch": min(f.pitch, 14), "hx": hx * 0.94 + 6, "hy": hy * 0.94}
        if name == "sleep":
            p |= {"hx": f.length * 0.62, "hy": -f.r * 0.5 - self.hr * 0.62, "nod": 12}
        elif name == "swim":
            p |= {"y": -f.r * 0.42, "pitch": 5, "wet": 1.0, "tail": f.tail[2] + 6}
        elif name == "dabble":
            p |= {"y": -f.r * 0.06, "pitch": -66, "hx": f.length * 0.5, "hy": f.length * 1.05, "nod": 60, "wet": 1.0, "tail": f.tail[2] + 10}
        return p

    def _stride(self, m: dict[str, Any], t: float, base: Pose) -> Pose:
        f, p, c = self.f, dict(base), self._turned(m, t)
        gait, water = m["gait"], self.toes_web
        if gait == "swim":
            p["y"] += 1.5 * math.sin(TAU * c)
            p["hx"] += 3 * math.sin(TAU * c)
            return p
        if gait == "hop":
            raw = Pet._gone(m, t) * m["n"]
            q = raw - math.floor(raw + 1e-9)
            fly = math.sin(math.pi * q / 0.62) if q < 0.62 else 0.0
            sink = math.sin(math.pi * (q - 0.62) / 0.38) if q >= 0.62 else 0.0
            up = min(30.0, m["step"] * 0.42) * fly
            p["y"] += 9 * sink - up
            p["pitch"] += 9 * math.cos(math.pi * q / 0.62) * (fly > 0) - 6 * sink
            for foot in FEET2:
                p[f"{foot}y"] += up * 0.92
                p[f"{foot}a"] += 34 * fly
            return p
        stay, high = 0.6, 15.0 + (6 if water else 4)
        w = m["step"] * stay
        for foot, land in zip(FEET2, (0.0, 0.5), strict=True):
            q = (c - land) % 1.0
            if q < stay:
                u = q / stay
                x, y, a = w * (0.5 - u), 0.0, 36 * max(0.0, u - 0.8) / 0.2
            else:
                u = (q - stay) / (1 - stay)
                x, y, a = -(w / 2) * math.cos(math.pi * u), high * math.sin(math.pi * u), 44 * (1 - ease(u * 1.1))
            p[f"{foot}x"] += x
            p[f"{foot}y"] += y
            p[f"{foot}a"] += a
        beat = TAU * c
        p["y"] += 2.5 + 2.5 * math.cos(2 * beat)
        if water:                                                              # it leans on each foot
            p["pitch"] += 4.5 * math.sin(beat)
            p["y"] += 2 * math.cos(beat)
            p["tail"] += 9 * math.sin(beat + 0.7)
            p["nod"] -= 4 * math.sin(beat)
        # the head stays in its place while the body goes on, and then it catches up
        q = (2 * c + 0.1) % 1.0
        go = 1 - 2 * q / 0.62 if q < 0.62 else -1 + 2 * ease((q - 0.62) / 0.38)
        p["hx"] += f.bob * m["step"] * 0.155 * go
        p["hy"] += f.bob * 2.5 * go
        return p

    @property
    def toes_web(self) -> bool:
        return self.f.toes == "web"

    def _doing(self, name: str, p: Pose, u: float, w: float) -> Pose:
        f, q, r = self.f, dict(p), self.hr
        if name == "peck":
            tap = max(0.0, math.sin(TAU * 2.1 * u)) ** 0.7
            y = p["y"] + f.r * 0.1
            floor = -r * {"flat": 1.72, "goose": 1.58, "crow": 1.68, "gull": 1.6}.get(self.look["beak"], 1.36) - y
            q |= {"y": y, "pitch": -10 if f.pitch < 40 else 6, "hx": f.length * 1.02 + r * 0.25, "hy": floor - r * 0.75 * tap if p["wet"] < 0.5 else floor + r * 0.4, "nod": 60 - 12 * tap, "tail": p["tail"] + 6}
        elif name == "preen":
            q |= {"hx": -f.length * 0.02, "hy": p["hy"] * 0.62 - f.r * 0.45 - 3 * math.sin(TAU * 3 * u), "nod": 40 + 7 * math.sin(TAU * 3 * u), "back": -1.0}
        elif name == "call":
            q |= {"pitch": p["pitch"] + 8, "hx": p["hx"] * 0.96, "hy": p["hy"] - r * 0.34 - 2 * math.sin(TAU * 7 * u), "nod": -24}
        elif name == "flap":
            q |= {"pitch": p["pitch"] + 14, "y": p["y"] - 6, "hy": p["hy"] - 5}
        return _mix(p, q, w)

    def state(self, t: float) -> Pose:
        key = round(t, 4)
        if key in self._seen:
            return self._seen[key]
        f = self.f
        p = self._poses["stand"]
        for at, name in sorted(self.sits, key=lambda r: r[0]):
            p = _mix(p, self._poses[name], ease((t - at) / (0.35 if name != "sleep" else 0.8)) if at > 0 else 1.0)
        for m in self.trips:
            if m["spot"] or m["at"] <= t <= m["until"]:
                w = 1.0 if m["spot"] or m["gait"] == "hop" else min(ease((t - m["at"]) / 0.18), ease((m["until"] - t) / 0.18))
                p = _mix(p, self._stride(m, t, p), w)
        air, glide, dive, off, down = self._flight(t)
        busy = 0.0
        for name, a, z in self.acts:
            if a <= t <= z:
                w = min(ease((t - a) / 0.16), ease((z - t) / 0.18))
                busy = max(busy, w)
                p = self._doing(name, p, t - a, w)
        out = dict(p)
        psi = TAU * f.beat * t
        flapping = max((min(ease((t - a) / 0.16), ease((z - t) / 0.18)) for n, a, z in self.acts if n == "flap" and a <= t <= z), default=0.0)
        power = (1 - glide) * (1 - dive)
        if f.bursts and not off and not down:                                  # beats for a while, glides for another
            power *= 1 - 0.92 * ease((((t + 0.4) % 2.6) - 1.5) / 0.25) * (1 - ease((((t + 0.4) % 2.6) - 2.3) / 0.25))
        if air or off:
            (x0, y0), (x1, y1) = self.place(t - 0.1), self.place(t + 0.1)
            climb = math.degrees(math.atan2(y0 - y1, max(abs(x1 - x0), 1e-6))) if math.hypot(x1 - x0, y1 - y0) > 1 else 0.0
            tilt = max(-72.0, min(48.0, climb)) * (0.55 + 0.45 * dive) + 5 + 24 * off + 36 * down
            fx, fy = f.air
            up: Pose = {**out, "y": f.y + 7 * power * math.cos(psi), "pitch": tilt, "nod": -tilt * (0.45 if not dive else 0.8), "tail": -2 - 10 * down, "wet": 0.0, "back": 1.0}
            up["hx"], up["hy"] = _turn(f.length * fx * (1 - 0.18 * down), f.r * fy - 8 * down, tilt * (1 - 0.35 * down))
            lx, ly = _turn(-f.length * 0.42, f.r * 0.6, tilt)
            for n, foot in enumerate(FEET2):
                lie = (lx - 26 - 5 * n, f.y + ly + 4)
                reach_ = (22 + 13 * n, -6.0)
                k = max(down, off * 0.6)
                up |= {f"{foot}x": lie[0] + (reach_[0] - lie[0]) * k, f"{foot}y": -(lie[1] + (reach_[1] - lie[1]) * k), f"{foot}a": 62 * (1 - k) - 24 * down}
            out = _mix(out, up, air)
        if off and air < 1:                                                    # it bends before the jump
            dip = 14 * math.sin(math.pi * min(1.0, off)) * (1 - air)
            out["y"] += dip
            out["hy"] += dip * 0.3
        self._still(out, t, (1 - air) * (1 - busy))
        out["open"] = max(air, flapping)
        self._wings(out, t, psi, max(power, flapping if not air else 0.0), glide, dive, down)
        self._seen[key] = p = self._solve(out, t, air)
        return p

    def _still(self, p: Pose, t: float, w: float) -> None:
        """Birds look around in small quick turns of the head."""
        if self.f.toes == "web" or self._posture(t) == "sleep":
            p["hy"] += 1.4 * math.sin(TAU * t / 3) * w
            return
        beat = 0.85
        n = math.floor(t / beat)

        def at(j: int) -> tuple[float, float, float]:
            r = random.Random(self.seed * 977 + j * 31 + len(self.id))
            return r.choice((-9, -4, 0, 0, 5, 8)), r.choice((-4, 0, 0, 4)), r.choice((-3, 0, 0, 2))

        a, z, u = at(n - 1), at(n), ease((t / beat - n) * beat / 0.09)
        for key, i, k in (("nod", 0, 1.0), ("hx", 1, 1.0), ("hy", 2, 1.0)):
            p[key] += (a[i] + (z[i] - a[i]) * u) * w * k * (self.hr / 40)

    def _wings(self, p: Pose, t: float, psi: float, power: float, glide: float, dive: float, down: float) -> None:
        """Where the two pieces of each wing go. The outer one goes later, and closes a little on the way up."""
        f = self.f
        size = 1.0 + 0.12 * down
        still = (10.0, 0.0) if f.tip == "pointed" else (-2.0, 5.0)
        one = still[0] + (10 + 48 * size * math.cos(psi) - still[0]) * power
        two = still[1] + (12 + 60 * size * math.cos(psi - 0.85) - still[1]) * power + 1.5 * math.sin(TAU * t / 1.7) * (1 - power)
        closing = 0.26 * power * max(0.0, -math.sin(psi - 0.5))
        lean = p["pitch"] * 0.75
        ux, uy = math.cos(math.radians(lean)), -math.sin(math.radians(lean))
        for n, s in (("wn", 1), ("wf", -1)):
            def to(a: float, back: float, s: int = s) -> tuple[float, float]:
                x, y = back + (0.0 if s > 0 else 0.2), -(math.sin(math.radians(a)) * 0.92 - s * math.cos(math.radians(a)) * 0.48)
                return x, y
            v1, v2 = to(one, -0.2), to(two, -0.42 - closing)
            v2 = (v2[0], v2[1] * (1 - closing))
            fold = (-0.9, 0.12 if s > 0 else -0.1)
            w = max(0.72 * dive, 1 - ease(p["open"]))
            v1, v2 = (tuple(a + (b - a) * k for a, b in zip(v, fold, strict=True)) for v, k in ((v1, w * 0.8), (v2, w)))
            v1, v2 = _turn(*v1, lean * 0.8), _turn(*v2, lean * 0.8)
            sx, sy = _turn(f.length * (0.34 if s > 0 else 0.42), -f.r * (0.38 if s > 0 else 0.62), p["pitch"])
            x, y = p["x"] + sx, p["y"] + sy
            for j, (vx, vy) in enumerate((v1, v2)):
                p[f"{n}{j}x"], p[f"{n}{j}y"] = x, y
                p[f"{n}{j}a"], p[f"{n}{j}p"], p[f"{n}{j}q"], p[f"{n}{j}b"] = _affine(ux, uy, vx, vy)
                x, y = x + f.wing[0] * vx, y + f.wing[0] * vy

    def _solve(self, p: Pose, t: float, air: float) -> Pose:
        f, out = self.f, p
        breath = math.sin(TAU * t / 2.6)
        out["y"] -= 0.8 * breath * (1 - air)
        out["headx"], out["heady"] = out["x"] + out["hx"], out["y"] + out["hy"]
        # the neck, a curve from the breast to the back of the skull
        ax, ay = _turn(f.length * 0.5, -f.r * 0.22, out["pitch"])
        ax, ay = out["x"] + ax, out["y"] + ay
        zx, zy = out["headx"] - self.hr * 0.12 * out["back"], out["heady"] + self.hr * 0.2
        far = math.hypot(zx - ax, zy - ay)
        dx, dy = _turn(far * 0.55, 0, out["pitch"] + 18)
        bx, by = ax + dx, ay + dy
        for j in range(NECK):
            u = j / (NECK - 1)
            out[f"k{j}x"], out[f"k{j}y"] = (1 - u) ** 2 * ax + 2 * u * (1 - u) * bx + u * u * zx, (1 - u) ** 2 * ay + 2 * u * (1 - u) * by + u * u * zy
            sx, sy = 2 * (1 - u) * (bx - ax) + 2 * u * (zx - bx), 2 * (1 - u) * (by - ay) + 2 * u * (zy - by)
            out[f"k{j}r"] = math.degrees(math.atan2(sy, sx))
        a, b, w = f.leg
        for n, foot in enumerate(FEET2):
            ox, oy = _turn(-f.length * 0.16 + 9 * n, f.r * 0.52, out["pitch"])
            top = (out["x"] + ox, out["y"] + oy)
            tx, ty = out[f"{foot}x"], -out[f"{foot}y"] - w * 0.9
            ankle, end = _joint(top, (tx, ty), a, b, -1)
            for j, (x, y) in enumerate((top, ankle, end)):
                out[f"{foot}{j}x"], out[f"{foot}{j}y"] = x, y
        low = self._mood(t)[1]
        out["tail"] += low * 0.12 + 0.35 * self._wagging(t)
        out["fan"] = 1.0 + 0.7 * self._flight(t)[4] + 0.25 * air
        return out

    # -- drawing ----------------------------------------------------------------
    def _far(self, c: str) -> str:
        return colour.mix(c, "#9a8f94", 0.2) if pale(c) else colour.shadow(c, 0.18)

    def _drop(self) -> str:
        """The body, along its axis, around its middle."""
        a, r = self.f.length, self.f.r
        return curve([(a, -r * 0.1), (a * 0.72, -r * 0.8), (0, -r), (-a * 0.7, -r * 0.62), (-a * 1.04, -r * 0.12), (-a * 0.84, r * 0.4), (-a * 0.1, r), (a * 0.7, r * 0.86)])

    def _tail2(self) -> list[Element]:
        """Its feathers, drawn backwards from the rump."""
        l, i = self.look, f"{self.id}_tail"
        n, w, _ = self.f.tail
        c = l.get("tail") or l.get("quill") or self.skin
        if plumes := l.get("plumes"):
            out: list[Element] = []
            for j, (a, long, bend) in enumerate(((58, 1.0, 1.1), (32, 1.12, 1.0), (4, 1.0, 0.9), (76, 0.8, 1.1), (-20, 0.8, 0.7))):
                m = n * long
                d = tube([(8, 0), (-m * 0.5, -m * 0.22 * bend), (-m, -m * 0.02), (-m * 1.22, m * 0.4 * bend)], (15, 17, 13, 3))
                c = plumes[j % len(plumes)]
                out.append(Path(f"{i}{j}", d=d, fill=c, rotation=a - 40, stroke=ink(c), stroke_width=3))
            return out[::-1]
        if self.kind == "hen":
            d = curve([(14, -30), (-n * 0.5, -w * 1.05), (-n * 1.05, -w * 0.92, Q), (-n * 1.18, -w * 0.3), (-n * 1.02, w * 0.24, Q), (-n * 0.4, w * 0.6), (14, 26)])
        else:
            d = curve([(16, -w * 0.72), (-n * 0.6, -w * 0.84), (-n, -w * 0.8, Q), (-n * 1.08, 0), (-n, w * 0.8, Q), (-n * 0.6, w * 0.84), (16, w * 0.72)]) if n > 40 else curve([(10, -w), (-n, -w * 0.3), (-n * 1.1, w * 0.2), (-n * 0.6, w * 0.7), (10, w)])
        kids: list[Element] = []
        if bars := l.get("tailbars"):
            kids = [Rect(f"{i}_b{j}", x=-n * v, y=0, w=9, h=3 * w, fill=bars) for j, v in enumerate((0.32, 0.6, 0.88))]
        elif l.get("bars") and self.kind == "pigeon":
            kids = [Rect(f"{i}_b", x=-n * 0.92, y=0, w=20, h=3 * w, fill=l["bars"])]
        lines = [Path(f"{i}_l{j}", d=f"M{-n * 0.5:.0f} {w * v * 0.7:.1f}L{-n * 0.94:.0f} {w * v:.1f}", fill=None, stroke=ink(c), stroke_width=2.6) for j, v in enumerate((-0.3, 0.3))] if n > 40 else []
        return [self._cut("tail_c", d, c, *kids, *lines)] if not pale(c) else [Path(f"{i}_o", d=d, fill=WHITE_LINE, stroke=WHITE_LINE, stroke_width=2 * self.edge), self._cut("tail_c", d, c, *kids, *lines)]

    def _closed(self) -> list[Element]:
        """The folded wing, over the body."""
        f, l, i = self.f, self.look, f"{self.id}_shut"
        a, r, far = f.length, f.r, f.folded
        c = l.get("wing") or self.skin
        tip = 0.02 if far > 1 else -0.1
        d = curve([(a * 0.56, -r * 0.26), (a * 0.3, -r * 0.72), (-a * 0.3, -r * 0.74), (-a * far * 0.8, -r * 0.34), (-a * far, r * tip, Q), (-a * far * 0.62, r * 0.32), (-a * 0.05, r * 0.52), (a * 0.42, r * 0.3)])
        kids: list[Element] = []
        if q := l.get("quill"):
            kids.append(Path(f"{i}_q", d=curve([(-a * 0.1, r * 0.16), (-a * 0.62, -r * 0.18), (-a * far - 9, -r * 0.5), (-a * far - 9, r), (-a * 0.1, r)]), fill=l.get("tips") or q))
        if tips := l.get("tips"):
            kids[-1:] = [Path(f"{i}_q", d=curve([(-a * 0.78, -r), (-a * 0.7, 0), (-a * 0.84, r), (-a * far - 9, r), (-a * far - 9, -r)]), fill=tips)]
        if sp := l.get("speculum"):
            kids.append(Path(f"{i}_s", d=soft([(-a * 0.52, r * 0.02), (-a * 0.14, r * 0.14), (-a * 0.16, r * 0.4), (-a * 0.54, r * 0.26)], 6), fill=sp, stroke="#ffffff", stroke_width=4))
        if bars := l.get("bars"):
            kids += [Path(f"{i}_b{j}", d=f"M{a * x:.0f} {-r * 0.62:.0f}Q{a * (x - 0.16):.0f} {-r * 0.1:.0f} {a * (x - 0.02):.0f} {r * 0.5:.0f}", fill=None, stroke=bars, stroke_width=9 if self.kind == "pigeon" else 6) for j, x in enumerate((-0.18, -0.52))]
        line = ink(l.get("quill") or c)
        kids += [Path(f"{i}_l{j}", d=f"M{a * x:.0f} {r * y:.1f}Q{-a * far * 0.6:.0f} {r * (y - 0.1):.1f} {-a * far * z:.0f} {r * (y - 0.24):.1f}", fill=None, stroke=line, stroke_width=3) for j, (x, y, z) in enumerate(((-0.3, 0.16, 0.86), (-0.12, 0.34, 0.68)))] if self.kind != "chick" else []
        return [Path(f"{i}_e", d=d, fill=ink(c), stroke=ink(c), stroke_width=3.4 if not pale(c) else self.edge * 1.6), self._cut("shut_c", d, c, *kids)]

    def _panel(self, n: int, name: str, c: str, far: bool, line: bool) -> list[Element]:
        """One flat piece of the open wing: x ahead, y towards its tip."""
        f, l, i = self.f, self.look, f"{self.id}_{name}{n}{'o' if line else ''}"
        one, two, w = f.wing
        shade = self._far if far else (lambda v: v)
        fill, quill, tips = shade(c), shade(l.get("quill") or c), l.get("tips")
        if n == 0:
            shapes = [curve([(w * 0.34, 0), (w * 0.44, one * 0.5), (w * 0.48, one + 2, Q), (-w * 0.56, one + 2, Q), (-w * 0.68, one * 0.45), (-w * 0.56, 0), (-w * 0.1, -w * 0.16)])]
            back = curve([(-w * 0.16, -w, Q), (-w * 0.14, one + 9, Q), (-w * 2, one + 9, Q), (-w * 2, -w, Q)])
        elif f.tip == "fingers":
            shapes = [curve([(w * 0.48, -9, Q), (w * 0.44, two * 0.4), (w * 0.24, two * 0.66), (-w * 0.34, two * 0.6), (-w * 0.6, two * 0.3), (-w * 0.56, -9, Q)])]
            shapes += [tube([(w * a, two * 0.4), (w * (a * 1.05 - 0.04), two * 0.7), (w * (a * 1.15 - 0.12), two * z)], (w * 0.13, w * 0.13, w * 0.085)) for a, z in ((0.36, 0.98), (0.17, 1.04), (-0.03, 1.0), (-0.23, 0.9), (-0.42, 0.76))]
            back = curve([(w, two * 0.58, Q), (0, two * 0.44), (-w * 0.14, -9, Q), (-w * 2, -9, Q), (-w * 2, two * 1.3, Q), (w, two * 1.3, Q)])
        elif f.tip == "pointed":
            shapes = [curve([(w * 0.48, -9, Q), (w * 0.42, two * 0.5), (0, two, Q), (-w * 0.42, two * 0.56), (-w * 0.56, -9, Q)])]
            back = curve([(-w * 0.14, -9, Q), (w * 0.12, two, Q), (-w * 2, two, Q), (-w * 2, -9, Q)])
        else:
            shapes = [curve([(w * 0.48, -9, Q), (w * 0.44, two * 0.5), (w * 0.2, two * 0.96), (-w * 0.2, two * 0.92), (-w * 0.56, two * 0.46), (-w * 0.56, -9, Q)])]
            back = curve([(-w * 0.14, -9, Q), (w * 0.04, two, Q), (-w * 2, two, Q), (-w * 2, -9, Q)])
        if line:
            return [Path(f"{i}_{j}", d=d, fill=WHITE_LINE, stroke=WHITE_LINE, stroke_width=2 * self.edge) for j, d in enumerate(shapes)]
        out: list[Element] = []
        for j, d in enumerate(shapes[::-1]):
            kids: list[Element] = [Path(f"{i}_q{j}", d=back, fill=quill)] if quill != fill else []
            if tips and n:
                kids.append(Path(f"{i}_t{j}", d=curve([(w, two * 0.6, Q), (-w, two * 0.44, Q), (-w, two * 1.2, Q), (w, two * 1.2, Q)]), fill=shade(tips)))
            if self.look.get("bars") and self.kind == "pigeon" and n == 0:
                kids += [Path(f"{i}_b{m}", d=f"M{-w * x:.0f} -30V{one + 9:.0f}", fill=None, stroke=shade(self.look["bars"]), stroke_width=9) for m, x in enumerate((0.22, 0.42))]
            if (sp := l.get("speculum")) and n == 0:
                kids.append(Path(f"{i}_s", d=soft([(-w * 0.24, one * 0.2), (-w * 0.5, one * 0.2), (-w * 0.5, one), (-w * 0.24, one)], 5), fill=shade(sp), stroke="#ffffff", stroke_width=4))
            if len(shapes) == 1 and self.kind != "chick":                      # the feathers
                kids += [Path(f"{i}_f{m}", d=f"M{-w * 0.34:.0f} {(one if n == 0 else two) * v:.0f}L{-w * 0.8:.0f} {(one if n == 0 else two) * (v + (0.04 if n == 0 else 0.1)):.0f}", fill=None, stroke=colour.shadow(quill, 0.3) if not pale(quill) else WHITE_LINE, stroke_width=2.8) for m, v in enumerate((0.2, 0.45, 0.7))]
            out.append(self._cut(f"{name}{n}_{j}", d, fill, *kids))
        return out

    def _open(self, name: str) -> Group:
        """An open wing. Its two pieces are drawn flat and turned in space by `_wings`."""
        far, c = name == "wf", self.look.get("wing") or self.skin
        kids: list[Element] = []
        for line in ([True, False] if pale(self._far(c) if far else c) or pale(c) else [False]):
            for n in (1, 0):
                kids.append(self._spread(f"{name}{n}", "o" if line else "", self._panel(n, name, c, far, line)))
        return Group(f"{self.id}_{name}", children=kids, opacity=self._is(lambda p: 1.0 if p["open"] > 0.12 else 0.0))

    def _spread(self, key: str, tail: str, shapes: list[Element]) -> Group:
        i = f"{self.id}_{key}{tail}"
        flat = Group(f"{i}_in3", rotation=self._is(lambda p: p[f"{key}b"]), children=shapes)
        two = Group(f"{i}_in2", scale_x=self._is(lambda p: p[f"{key}p"]), scale_y=self._is(lambda p: p[f"{key}q"]), children=[flat])
        return Group(i, x=self._is(lambda p: p[f"{key}x"]), y=self._is(lambda p: p[f"{key}y"]), rotation=self._is(lambda p: p[f"{key}a"]), children=[two])

    def _leg2(self, foot: str) -> list[Element]:
        f, far, i = self.f, foot == "ff", f"{self.id}_{foot}"
        c, w = self.look["legs"], f.leg[2]
        c = self._far(c) if far else c
        s = w / 6
        at = {"x": self._is(lambda p: p[f"{foot}2x"]), "y": self._is(lambda p: p[f"{foot}2y"]), "rotation": self._is(lambda p: p[f"{foot}a"])}
        if self.toes_web:
            pad: list[Element] = [Path(f"{i}_foot", d=curve([(-8 * s, 0), (4 * s, -5 * s), (34 * s, 2 * s, Q), (36 * s, 6 * s, Q), (14 * s, 7 * s), (-8 * s, 6 * s)]), fill=c, stroke=c, stroke_width=2, **at)]
        else:
            pad = [Path(f"{i}_foot", d=f"M{-15 * s:.1f} {4 * s:.1f}L0 0L{27 * s:.1f} {1 * s:.1f}M0 0L{20 * s:.1f} {7 * s:.1f}", fill=None, stroke=c, stroke_width=w * 0.86, **at)]
        els = [*self._chain(f"{foot}_", [f"{foot}{j}" for j in range(3)], (w * 0.62, w * 0.56, w * 0.5), c), *pad]
        if f.thigh:                                                            # its feathered trousers
            coat = self._far(self.skin) if far else self.skin
            t = f.thigh
            d = curve([(-t * 0.8, -t * 0.5), (t * 0.8, -t * 0.5), (t * 0.62, t * 0.5), (0, t * 1.12), (-t * 0.6, t * 0.5)])
            put = {"x": self._is(lambda p: p[f"{foot}0x"]), "y": self._is(lambda p: p[f"{foot}0y"]), "rotation": self._is(lambda p: math.degrees(math.atan2(p[f"{foot}1y"] - p[f"{foot}0y"], p[f"{foot}1x"] - p[f"{foot}0x"])) - 90)}
            els += [*([Path(f"{i}_tho", d=d, fill=WHITE_LINE, stroke=WHITE_LINE, stroke_width=2 * self.edge, **put)] if pale(coat) or pale(self.skin) else []), Path(f"{i}_th", d=d, fill=coat, **put)]
        return els

    def _axis(self, name: str, kids: list[Element], **kw: Any) -> Group:
        """What turns with the body."""
        return Group(f"{self.id}_{name}", x=self._is(lambda p: p["x"]), y=self._is(lambda p: p["y"]), rotation=self._is(lambda p: -p["pitch"]), children=kids, **kw)

    def _torso(self) -> list[Element]:
        f, l, i = self.f, self.look, self.id
        a, r, c = f.length, f.r, self.skin
        d = self._drop()
        inside: list[Element] = []
        if belly := l.get("belly"):
            inside.append(Path(f"{i}_belly", d=curve([(a * 1.2, -r * 0.5), (a * 0.7, r * 0.05), (0, r * 0.42), (-a * 0.8, r * 0.36), (-a, r * 1.3), (a * 1.2, r * 1.3)]), fill=belly))
        if barred := l.get("barred"):
            inside += [Path(f"{i}_bar{n}", d=f"M{a * x - 10:.0f} {r * y - 6:.0f}q10 9 20 0", fill=None, stroke=barred, stroke_width=4.5) for n, (x, y) in enumerate(((0.72, 0.2), (0.46, 0.36), (0.78, 0.5), (0.5, 0.66), (0.2, 0.56), (0.22, 0.84), (-0.08, 0.72)))]
        if breast := l.get("breast"):
            inside.append(Path(f"{i}_breast", d=curve([(a * 0.4, -r * 1.2), (a * 0.24, 0), (a * 0.46, r * 1.2), (a * 1.4, r * 1.2), (a * 1.4, -r * 1.2)]), fill=breast))
        neck = [f"k{j}" for j in range(NECK)]
        b, z = f.neck
        radii = [b + (z - b) * ease(j / (NECK - 1)) ** 0.8 for j in range(NECK)]
        hood, coat = l.get("hood"), l.get("breast") or c
        white = pale(c) or pale(hood or c)
        under = [self._axis("bodyo", [Path(f"{i}_bodyo_", d=d, fill=WHITE_LINE, stroke=WHITE_LINE, stroke_width=2 * self.edge)])] if pale(c) else []
        under += self._chain("necko", neck if pale(c) else neck[3:], [v + self.edge for v in (radii if pale(c) else radii[3:])], WHITE_LINE) if white else []
        if pale(hood or c):                                                    # one contour for the head, the neck and the body
            under.append(Path(f"{i}_heado", d=SKULL, fill=WHITE_LINE, stroke=WHITE_LINE, stroke_width=2 * self.edge / (self.hr / 100), x=self._is(lambda p: p["headx"]), y=self._is(lambda p: p["heady"]), opacity=self._is(lambda p: 1.0 if p["back"] >= 0.6 else 0.0)).scale(self.hr / 100))
        els = [self._axis("body", [self._cut("body_c", d, c, *inside)])]
        els += self._chain("neck", neck, radii, coat)
        if belly and not hood:
            els += self._chain("bib", neck, [v * 0.62 for v in radii], belly, off=[v * 0.248 for v in radii])
        if sheen := l.get("sheen"):
            els += [*self._chain("sheen0", neck[:4], [v + 0.4 for v in radii[:4]], sheen[1]), *self._chain("sheen1", neck[2:], [v + 0.4 for v in radii[2:]], sheen[0])]
        if hood:
            first = 5 if sheen else 2 if self.kind == "duck" else 1
            els += self._chain("hood", neck[first:], [v + 0.5 for v in radii[first:]], hood)
            if ring := l.get("ring"):
                v = radii[first] + 0.8
                els.append(Path(f"{i}_ring", d=f"M0 {-v:.1f}V{v:.1f}", fill=None, stroke=ring, stroke_width=9, cap="butt", x=self._is(lambda p: p[f"k{first}x"]), y=self._is(lambda p: p[f"k{first}y"]), rotation=self._is(lambda p: p[f"k{first}r"])))
            elif self.kind == "rooster":                                       # the long feathers of its neck
                els += [Path(f"{i}_hk{n}", d=curve([(-13, -8), (13, -8), (0, 40, Q)]), fill=hood, x=self._is(lambda p, u=u: p["k0x"] + u * (b - 4)), y=self._is(lambda p, u=u: p["k0y"] + 14 - abs(u) * 8), rotation=self._is(lambda p, u=u: -u * 30 - p["pitch"] * 0.4 + 12)) for n, u in enumerate((-0.8, -0.3, 0.2, 0.7))]
        shut = self._axis("shut", self._closed(), opacity=self._is(lambda p: 0.0 if p["open"] > 0.12 else 1.0))
        return [*under, *els, shut]

    def _head2(self, duration: float) -> Group:
        """The head in profile, drawn with a radius of 100."""
        i, l, rows = f"{self.id}_head", self.look, self._rows()
        k = self.hr / 100
        base = l.get("hood") or self.skin
        skin = self._tinted(rows) if base == self.skin else base
        d = SKULL
        comb = l.get("comb")
        crest: list[Element] = []
        if comb:
            tall = 1.5 if self.kind == "rooster" else 1.0
            crest = [self._p("comb", curve([(-62, -62), (-78, -96 - 26 * tall), (-40, -104 - 12 * tall), (-22, -126 - 34 * tall), (8, -112 - 12 * tall), (32, -122 - 26 * tall), (54, -100 - 6 * tall), (76, -96 - 8 * tall), (70, -56), (0, -70)]), comb)]
        edge = [self._p("skullo", d, WHITE_LINE, stroke=WHITE_LINE, stroke_width=2 * self.edge / k, opacity=self._is(lambda p: 1.0 if p["back"] < 0.6 else 0.0))] if pale(base) else []
        marks: list[Element] = []
        if face := l.get("face"):
            marks.append(Path(f"{i}_face", d=curve([(120, -22), (52, 4), (0, 6), (-60, 26), (-90, 120), (120, 120)]) if self.kind != "sparrow" else curve([(120, -26), (20, -36), (-120, -20), (-120, 120), (120, 120)]), fill=face))
            if self.kind == "hawk":                                            # the moustache of a falcon
                marks.append(Path(f"{i}_mou", d=curve([(16, -20), (58, -10), (52, 40), (34, 72, Q), (14, 30)]), fill=base))
        if cap := l.get("cap"):
            marks.append(Path(f"{i}_cap", d=curve([(130, -34), (40, -36), (-40, -24), (-80, 30), (-130, 20), (-120, -130), (130, -130)]), fill=cap))
        if bib := l.get("bib"):
            marks.append(Path(f"{i}_bib", d=curve([(66, 44), (110, 30), (110, 120), (20, 120), (36, 78)]), fill=bib))
        if spot := l.get("spot"):
            marks.append(Ellipse(f"{i}_spot", x=-26, y=34, rx=20, ry=17, fill=spot))
        mass: list[Element] = [*crest, *edge, self._p("skull", d, skin) if not marks else self._cut("skull", d, skin, *marks)]
        # the beak: both halves turn on the corner of the mouth
        gape = self._gape(rows)
        up, low = BEAKS[l["beak"]]
        bill, dark = l["bill"], colour.shadow(l["bill"], 0.18)
        hinge = (74, 14)
        half = lambda n, pts, c, way: Group(f"{i}_{n}", x=hinge[0], y=hinge[1], rotation=Fn(lambda t: way * gape(t)), children=[Path(f"{i}_{n}_", d=curve([(x - hinge[0], y - hinge[1], *q) for x, y, *q in pts]), fill=c)])
        upper = half("up", up, bill, -0.3)
        if cere := l.get("cere"):
            upper.children.append(Path(f"{i}_cere", d=curve([(66 - hinge[0], -36 - hinge[1]), (94 - hinge[0], -40 - hinge[1]), (99 - hinge[0], -10 - hinge[1]), (92 - hinge[0], 20 - hinge[1], Q), (68 - hinge[0], 20 - hinge[1])]), fill=cere))
        elif l["beak"] == "thin":
            c = "#f3efec" if not pale(self.skin) else "#f7cfc8"
            upper.children.append(Ellipse(f"{i}_cere", x=94 - hinge[0], y=-12 - hinge[1], rx=17, ry=10, fill=c, rotation=12))
        elif l["beak"] in ("flat", "goose", "gull"):
            upper.children.append(Ellipse(f"{i}_nos", x=(116 if l["beak"] != "goose" else 122) - hinge[0], y=(8 if l["beak"] != "gull" else -4) - hinge[1], rx=8, ry=4, fill=ink(bill), rotation=10))
        lower = half("low", low, dark, 1.0)
        if l["beak"] == "gull":
            lower.children.append(Ellipse(f"{i}_red", x=146 - hinge[0], y=26 - hinge[1], rx=10, ry=8, fill="#e4584a"))
        beak = [lower, upper]
        if comb:
            t = 1.35 if self.kind == "rooster" else 1.0
            beak.insert(0, Path(f"{i}_wat", d=curve([(70, 24), (92, 30), (98, 34 + 40 * t), (78, 38 + 56 * t), (58, 30 + 36 * t)]), fill=comb, rotation=self._is(lambda p: -0.5 * p["nod"])))
        if self.carry is not None:
            tip = {"flat": 150, "goose": 136, "crow": 150, "gull": 146}.get(l["beak"], 126)
            beak.insert(1, Group(f"{i}_carry", x=tip, y=22, rotation=self._is(lambda p: -p["nod"]), children=[self.carry]).scale(1 / (k * self.k)))
        kids = [Group(f"{i}_mass", children=[*mass, *beak], finish=self._brush(1)), self._eye2(duration, rows, base), *self._wear(i)]
        fxs = self._effects(rows)
        if fxs:
            kids.append(Group(f"{i}_signs", scale_x=Fn(lambda t: 1 if self._flip(t) * self.state(t)["back"] > 0 else -1), children=fxs).scale(0.86))
        inner = Group(f"{i}_side", scale_x=self._is(lambda p: p["back"] if abs(p["back"]) > 0.06 else 0.06), children=kids)
        tilt = self._track(rows, "tilt", 0.0)
        tilt_ = tilt.value if hasattr(tilt, "value") else (lambda t: tilt)
        return Group(i, x=self._is(lambda p: p["headx"]), y=self._is(lambda p: p["heady"]), rotation=Fn(lambda t: tilt_(t) + (self.state(t)["nod"] if self.state(t)["back"] > 0 else -self.state(t)["nod"])), children=[inner]).scale(k)

    def _gape(self, rows: list) -> Any:
        """How open the beak is, in degrees."""
        says = [(t, GAPE.get(m, 0)) for t, m in self._says(rows)]

        def value(t: float) -> float:
            out = float(says[0][1])
            for at, v in says[1:]:
                if t < at:
                    break
                out += (v - out) * ease((t - at) / 0.07)
            for n, a, z in self.acts:
                if a <= t <= z and n == "call":
                    out = max(out, 30 * ease((t - a - 0.12) / 0.1) * ease((z - t - 0.1) / 0.1) * (0.72 + 0.28 * math.cos(TAU * 3.2 * (t - a))))
                elif a <= t <= z and n in ("peck", "preen"):
                    out = max(out, 8 * max(0.0, math.sin(TAU * 4 * (t - a))))
            return out

        return value

    def _eye2(self, duration: float, rows: list, base: str) -> Group:
        i, l = f"{self.id}_face", self.look
        shut, gx, gy = self._eyes(rows, duration)
        read = lambda v: v.value if hasattr(v, "value") else (lambda t: v)
        lx, ly = read(gx), read(gy)
        g = Group(i, finish=self._brush(2, 0.5))
        over = l.get("face") or base
        red = colour.mix(over, "#f2524a", 0.72)
        much = read(self._track(rows, "blush", 0.0))
        if not l.get("spot"):
            g.add(Ellipse(f"{i}_ck", x=8, y=44, rx=36, ry=30, fill=Gradient(((0, red, 0.95), (0.45, red, 0.6), (1, red, 0)), radial=True), opacity=Fn(lambda t: max(0.0, 0.42 + much(t)))))
        modes = [(t, m[1] if isinstance(m := r.get("eyes", "dot"), tuple) else m) for t, r in rows]
        eye = Group(f"{i}_e", x=Fn(lambda t: 34 + 7 * lx(t)), y=Fn(lambda t: -16 + 6 * ly(t)))
        light = self._dark(over) and not l.get("iris")
        for m in dict.fromkeys(m for _, m in modes):
            kids = EYES3[m](f"{i}_e_{m}", 1, self.eye_color, False)
            if m in ("dot", "shiny", "wide", "half") and (light or l.get("iris")):
                if light:
                    kids[0].rx, kids[0].ry = 14, 15                            # type: ignore[attr-defined]
                    kids.append(Ellipse(f"{i}_pu_{m}", rx=7.5, ry=9, fill=EYE))
                else:
                    kids.insert(0, Ellipse(f"{i}_ir_{m}", rx=17, ry=18, fill=l["iris"]))
            one = Group(f"{i}_e_{m}", opacity=switch(modes, m), children=kids).scale(1.45)
            if shut is not None and m in ("dot", "wide", "shiny", "half", "lidded", "awed", "pleading"):
                blink = read(shut)
                one.scale_y = Fn(lambda t, b=blink: 1.45 * (1 - 0.88 * b(t)))
            eye.add(one)
        g.add(eye)
        up, turn = read(self._track(rows, "brow", 0.0, 1)), read(self._track(rows, "angle", 0.0, 1))
        stern = l.get("stern")
        told = [(t, "y" if stern or r.get("angle") else "n") for t, r in rows]
        c = colour.shadow(over, 1.0) if not self._dark(over) else colour.adjust(over, light=0.2) if not stern else "#33231f"
        if stern and not pale(over) and not l.get("face"):
            c = colour.shadow(base, 0.9)
        g.add(Path(f"{i}_b", x=36, y=Fn(lambda t: -50 + up(t) + (6 if stern else 0)), rotation=Fn(lambda t: 1.1 * turn(t) + (13 if stern else 0)), d=tube([(-26, -1), (0, -5), (27, 3)], (6, 8.5, 5)), fill=c, opacity=switch(told, "y")))
        return g

    def _wear(self, i: str) -> list[Element]:
        a, out = self.accent, []
        if "cap" in self.extras:
            out.append(self._p("capx", curve([(-84, -50, Q), (-74, -112), (-10, -142), (58, -118), (82, -58, Q), (142, -44), (134, -30, Q), (0, -44)]), a))
        if "crown" in self.extras:
            out.append(self._p("crown", soft([(-56, -78), (-68, -158), (-32, -124), (0, -170), (32, -124), (66, -158), (56, -78)], 7), "#f6c544"))
        if "bow" in self.extras:
            wing = lambda s: curve([(0, 0, Q), (s * 30, -40), (s * 68, -38), (s * 66, 30), (s * 30, 26)])
            out.append(Group(f"{i}_bow", x=-30, y=-92, rotation=-18, children=[self._p("bow1", wing(1), a), self._p("bow2", wing(-1), a), Ellipse(f"{i}_bowk", rx=16, ry=18, fill=ink(a))]))
        return out

    def _scarf(self) -> list[Element]:
        if "scarf" not in self.extras:
            return []
        i, a, r = f"{self.id}_scarf", self.accent, sum(self.f.neck) / 2 + 6
        kids: list[Element] = [Path(f"{i}_e", d=curve([(-r * 0.5, 0, Q), (-r * 1.2, r * 0.3), (-r * 2.1, r * 0.1, Q), (-r * 2.2, r * 0.7, Q), (-r * 1.1, r * 0.9), (-r * 0.3, r * 0.5, Q)]), fill=ink(a)), Path(f"{i}_b", d=soft([(-r, -13), (r, -13), (r, 13), (-r, 13)], 12), fill=a)]
        return [Group(i, x=self._is(lambda p: p["k2x"]), y=self._is(lambda p: p["k2y"]), rotation=self._is(lambda p: p["k2r"] + 90), children=kids)]

    def _ripples(self) -> list[Element]:
        """The rings of the water around it."""
        a, i = self.f.length, f"{self.id}_rip"
        out: list[Element] = []
        for n in range(3):
            u = lambda t, n=n: (t / 2.1 + n / 3) % 1.0
            e = Ellipse(f"{i}{n}", y=2, rx=a * 0.98, ry=a * 0.15, fill=None, stroke="#ffffff", stroke_width=5)
            e.x = Fn(lambda t, u=u: self._flip(t) * -16 * u(t))
            e.scale(Fn(lambda t, u=u: 0.92 + 0.62 * u(t)))
            e.opacity = Fn(lambda t, u=u: 0.85 * math.sin(math.pi * u(t)) ** 0.8 * self._floats(t))
            out.append(e)
        return out

    def _floats(self, t: float) -> float:
        return self.state(t)["wet"]

    def element(self, duration: float) -> Group:
        """The finished bird, in local time of the scene."""
        i, f = self.id, self.f
        self.__dict__.setdefault("_names", {})
        self._poses = {n: self._pose(n) for n in {"stand", *(n for _, n in self.sits)}}
        self._seen = {}
        opens = bool(self.flights) or self.air or any(n == "flap" for n, _, _ in self.acts)
        body = lambda p: (p["x"], p["y"], -p["pitch"])
        far = (f.wing[0] + f.wing[1] + f.length if opens else f.length * 1.9 + f.tail[0]) + 60
        trunk = f.length * 1.9 + f.tail[0] - f.head[1] * 0.5 + 60

        def wing(name: str, key: str, brush: int) -> Group:
            return self._part(name, [self._open(key)], brush, lambda p: (p[f"{key}0x"], p[f"{key}0y"], p[f"{key}0a"]), far)

        def leg(foot: str, brush: int) -> Group:                               # thin: a whole edge would leave it knotty
            turn = lambda p: math.degrees(math.atan2(p[f"{foot}2y"] - p[f"{foot}0y"], p[f"{foot}2x"] - p[f"{foot}0x"]))
            return self._part(f"{foot}_part", self._leg2(foot), brush, lambda p: (p[f"{foot}0x"], p[f"{foot}0y"], turn(p)), sum(f.leg[:2]) + f.thigh * 1.2 + 60, 0.45)

        tail = self._axis("tailg", [Group(f"{i}_tailr", x=-f.length * 0.84, y=-f.r * (0.1 if self.kind not in ("hen", "rooster") else 0.24), rotation=self._is(lambda p: p["tail"]), scale_y=self._is(lambda p: p["fan"]), children=self._tail2())])
        kids: list[Element] = [wing("wing_far", "wf", 5)] if opens else []
        kids += [self._part("back", [tail], 4, body, trunk), leg("ff", 20), leg("fn", 21), self._part("trunk", [*self._torso(), *self._scarf()], 6, body, trunk)]
        kids += [wing("wing_near", "wn", 7)] if opens else []
        kids.append(self._head2(duration))
        flip = Group(f"{i}_flip", scale_x=Fn(self._flip) if len(self.turns) > 1 else float(self.turns[0][1]), children=kids)
        wet = any(n in ("swim", "dabble") for _, n in self.sits)
        k = self.k
        moves = bool(self.trips or self.flights)
        start = self.x.value if hasattr(self.x, "value") else (lambda t: self.x)
        g = Group(i, x=Fn(lambda t: start(t) + self.place(t)[0]) if moves else self.x, y=self.y, children=[])
        if not wet:
            flip.y = Fn(lambda t: self.place(t)[1] / k) if self.flights else 0.0
            g.children = [*self._floor(), flip]
        else:                                                                  # what is under the water is cut; out of it, the cut goes far below
            deep = lambda t: self.place(t)[1] / k + (0.0 if self._floats(t) > 0.35 and self._flight(t)[0] < 0.5 else 4000.0)
            flip.y = Fn(lambda t: self.place(t)[1] / k - deep(t))
            cut = Group(f"{i}_water", y=Fn(deep), children=[flip], clip=Rect(f"{i}_waterc", x=0, y=-9997, w=20000, h=20000))
            rings = Group(f"{i}_rings", y=Fn(lambda t: self.place(t)[1] / k), children=self._ripples())
            g.children = [*self._floor(), cut, rings]
        g.scale(k)
        g.person = self.traits
        return g

    def _floor(self) -> list[Element]:
        if not self.shadow:
            return []
        f, k = self.f, self.k
        base = Ellipse(f"{self.id}_floor", y=3, rx=f.length * 0.86, ry=9, fill="#5a4a5a", opacity=0.13)
        base.x = Fn(lambda t: self._flip(t) * self.state(t)["x"] * 0.5)
        flights = sorted(self.flights, key=lambda m: m["at"])

        def ground(t: float) -> tuple[float, bool]:
            """The floor under it, from its first one, and whether there is one."""
            y, there = 0.0, not self.air
            for m in flights:
                if t < m["at"]:
                    break
                if t < m["until"] and m["land"] and not m["perch"]:
                    u = self._way(m, t)
                    return y + m["rise"] * u, there or u > 0.5
                y, there = y + m["rise"], there if t < m["until"] and not m["up"] else m["land"] and not m["perch"]
            return y, there

        if flights or self.air or any(n in ("swim", "dabble") for _, n in self.sits):
            base.y = Fn(lambda t: 3 + ground(t)[0] / k)
            high = lambda t: min(1.0, max(0.0, (ground(t)[0] - self.place(t)[1]) / k / 420))
            base.scale(Fn(lambda t: 1 - 0.45 * high(t)))
            base.opacity = Fn(lambda t: 0.13 * (1 - high(t)) * ground(t)[1] * (1 - self._floats(t)))
        return [base]


pigeon, crow, seagull, eagle, falcon, sparrow, hen, rooster, chick, duck, goose = (partial(Bird, breed=k) for k in ("pigeon", "crow", "seagull", "eagle", "falcon", "sparrow", "hen", "rooster", "chick", "duck", "goose"))
__all__ = ["BEAKS", "BIRDS", "DEEDS", "FRAMES", "STANCES", "WATER", "Bird", "Frame", "chick", "crow", "duck", "eagle", "falcon", "goose", "hen", "pigeon", "rooster", "seagull", "sparrow"]
