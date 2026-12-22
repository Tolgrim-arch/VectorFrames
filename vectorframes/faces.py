"""Faces and bodies that differ: independent pieces (eyes, iris, lashes, brows, nose, mouth, skull, body) shared by the two styles of people.

    Painted("ana", body="woman_curvy", face=Face(eyes="cat", lashes="both", brows="thin", nose="button", mouth="full", iris="#c98a2e", lid="#8a5a86"))
    Character("leo", body="man")                                    # what is not said is chosen from the id: always the same for the same person

`check_people` finds them; `draw`, `look`, `boards` and `critique` warn when two in one picture could be the same person.
"""

from __future__ import annotations

import math
import random
import zlib
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, Key, Layered
from vectorframes.drawing import curve, place, soft, tube
from vectorframes.elements import Element, Ellipse, Group, Path, Rect


# ----------------------------------------------------------------------------- numbers that may move
def one_of(v: str, known: Iterable[str], what: str) -> str:
    if v not in known:
        raise ValueError(f"no {what} {v!r}: use {', '.join(known)}")
    return v


class _Scaled(Anim):
    def __init__(self, a: Anim, k: float, plus: float) -> None:
        super().__init__([])
        self.a, self.k, self.plus = a, k, plus

    def value(self, t: float) -> float:
        return self.a.value(t) * self.k + self.plus


class _Limit(Anim):
    def __init__(self, a: Anim, lo: float, hi: float) -> None:
        super().__init__([])
        self.a, self.lo, self.hi = a, lo, hi

    def value(self, t: float) -> float:
        return max(self.lo, min(self.hi, self.a.value(t)))


def scaled(a: Any, k: float, plus: float = 0.0) -> Any:
    return _Scaled(a, k, plus) if isinstance(a, Anim) else a * k + plus


def limit(a: Any, lo: float, hi: float) -> Any:
    return _Limit(a, lo, hi) if isinstance(a, Anim) else max(lo, min(hi, a))


def total(base: Any, *more: Any) -> Any:
    """Add numbers and animations; it stays a plain number when nothing moves."""
    moving = [a for a in (base, *more) if isinstance(a, Anim)]
    still = sum(a for a in (base, *more) if not isinstance(a, Anim))
    return Layered(still, *moving) if moving else still


class _Cycle(Anim):
    """f of the phase, 0 to 1, that starts again every `period` seconds."""

    def __init__(self, period: float, phase: float, f: Any) -> None:
        super().__init__([])
        self.period, self.phase, self.f = period, phase, f

    def value(self, t: float) -> float:
        return self.f((t / self.period + self.phase) % 1.0)


def switch(rows: list[tuple[float, str]], name: str) -> Anim | float:
    """Opacity of one drawing among several that take turns: rows are (time, which one), in order."""
    ks = [Key(max(0.0, t), 1 if n == name else 0, "hold") for t, n in rows]
    return Anim(ks) if len({k.value for k in ks}) > 1 else ks[0].value


# ----------------------------------------------------------------------------- the pieces
Q = "corner"
# The eye on the right of the screen, around its centre, +x towards the temple; the other one is its mirror. top runs from the nose to the temple and
# bottom back. ex: distance from the axis of the face. iris: its half width and height. line: thickness of the upper contour. dy: how much it goes up.
EYES: dict[str, dict[str, Any]] = {
    "round": {"top": [(-27, 2), (-19, -19), (0, -23.5), (19, -19), (27, 2)], "bottom": [(17, 20), (0, 23.5), (-17, 20)], "ex": 35, "iris": (18, 19.5), "line": 6},
    "small": {"top": [(-15.5, 1), (-9.5, -16.5), (0, -19), (10, -16), (15.5, 1)], "bottom": [(10, 16), (0, 19), (-10, 16)], "ex": 33, "iris": (11.6, 13), "line": 5},
    "oval": {"top": [(-16, 0), (-11, -21), (0, -28), (11, -21), (16, 0)], "bottom": [(11, 21), (0, 27), (-11, 21)], "ex": 27, "iris": (10, 16), "line": 5.5},
    "joined": {"top": [(-20, 3), (-16, -17), (0, -26), (15.5, -18), (20, 1)], "bottom": [(14.5, 17), (0, 22), (-15, 17)], "ex": 18.5, "iris": (8.5, 12.5), "line": 0, "dy": -2},
    "almond": {"top": [(-27, 8, Q), (-13, -12), (5, -17), (21, -9), (31, -2, Q)], "bottom": [(17, 13), (-3, 16), (-18, 13)], "ex": 35, "iris": (14, 15.5), "line": 6},
    "sharp": {"top": [(-28, 7, Q), (-6, -8), (16, -13), (35, -12, Q)], "bottom": [(20, 5), (0, 10)], "ex": 36, "iris": (10.5, 12), "line": 6.5},
    "cat": {"top": [(-26, 11, Q), (-15, -12), (4, -21), (22, -19), (35, -18, Q)], "bottom": [(27, 5), (7, 17), (-12, 17)], "ex": 35, "iris": (14.5, 17.5), "line": 8},
    "droopy": {"top": [(-26, -4, Q), (-11, -18), (8, -17), (23, -5), (31, 10, Q)], "bottom": [(14, 17), (-6, 16), (-20, 8)], "ex": 35, "iris": (14, 16), "line": 5.5},
    "half": {"top": [(-28, -8, Q), (0, -10), (29, -8, Q)], "bottom": [(23, 11), (0, 20), (-22, 11)], "ex": 35, "iris": (14, 15), "line": 8},
    "angular": {"top": [(-27, 13, Q), (-20, -12, Q), (3, -26, Q), (31, -5, Q)], "bottom": [(17, 21, Q), (-11, 23, Q)], "ex": 35, "iris": (14.5, 18.5), "line": 5},
    "ringed": {"top": [(-20.5, 0), (-14.5, -14.5), (0, -20.5), (14.5, -14.5), (20.5, 0)], "bottom": [(14.5, 14.5), (0, 20.5), (-14.5, 14.5)], "ex": 32, "iris": (12, 14), "line": 3, "full": True},
    "dot": {"top": [(-7, 0), (-5, -9), (0, -12), (5, -9), (7, 0)], "bottom": [(5, 9), (0, 12), (-5, 9)], "ex": 31, "iris": (7, 12), "line": 0, "solid": True},
}
IRISES = ("ring", "soft", "soft_white", "flat", "split", "split_white", "slit", "bar", "pupil", "blank")
BLUSHES = ("none", "soft", "circles", "dots", "lines", "band")
LASHES = ("none", "flick", "upper", "lower", "both", "wing", "long")
BROWS: dict[str, tuple[list[tuple[float, float]], tuple[float, ...]]] = {      # from the nose to the temple, and how thick along it
    "soft": ([(-19, 0), (2, -5), (22, 3)], (6.5, 6, 2)), "thin": ([(-19, 1), (1, -5), (23, 4)], (2.4, 3.2, 1.4)), "arched": ([(-17, 5), (3, -9), (22, 6)], (3.4, 5, 2.4)),
    "round": ([(-15, 2), (0, -6), (15, 2)], (8, 9, 8)), "straight": ([(-20, 0), (0, -1), (22, 0)], (7, 7.5, 6)), "thick": ([(-21, 1), (0, -4), (25, 3)], (12, 13, 5)),
    "wedge": ([(-20, 3), (4, -6), (27, -5)], (12, 8, 1.5)), "bushy": ([], ()), "short": ([(-9, 0), (0, -2), (9, 0)], (9, 11, 8)),
}
NOSES = ("triangle", "pointed", "line", "upturned", "button", "wide", "aquiline", "plane", "nostrils", "none")
MOUTH_STYLES: dict[str, dict[str, float]] = {                                  # w: how wide. t: how thick its line. lips: how full, 0 = a line
    "line": {"w": 1.0, "t": 0.66, "lips": 0}, "brush": {"w": 1.0, "t": 1.0, "lips": 0}, "small": {"w": 0.6, "t": 0.9, "lips": 0}, "broad": {"w": 1.34, "t": 0.95, "lips": 0},
    "lips": {"w": 0.92, "t": 0.7, "lips": 0.62}, "full": {"w": 1.06, "t": 0.7, "lips": 1.0}, "pout": {"w": 0.64, "t": 0.7, "lips": 0.95},
}
UNPAINTED = {"lips": "brush", "full": "broad", "pout": "small"}                  # the line of a man who was given painted lips
# the lower half of the head, from the cheekbone to the chin: (x, y, radius)
SKULLS: dict[str, list[tuple[float, float, float]]] = {
    "oval": [(82, -14, 34), (66, 48, 30), (22, 78, 26)], "round": [(85, -6, 44), (76, 52, 36), (32, 79, 34)], "square": [(81, -14, 26), (76, 52, 18), (44, 82, 14)], "long": [(78, -14, 34), (62, 60, 30), (20, 95, 20)],
    "heart": [(84, -18, 34), (56, 42, 34), (9, 85, 12)], "wide": [(84, -14, 30), (94, 40, 34), (46, 83, 32)],
}
IRIS_COLORS = ("#33231f", "#6b3f2a", "#a8662c", "#c98a2e", "#6f7f45", "#4f7f74", "#4f7390", "#5c5f6a", "#7a5a86", "#a34f4c")                                         # the last two only if asked for
SKINS = ("#f3cdb0", "#f0c0a0", "#e6ab84", "#d99e78", "#c98d68", "#a8714e", "#8a573d", "#6b4032")
HAIR_COLORS = ("#2b2a30", "#3a2a26", "#54423c", "#6d4a36", "#8a4a2c", "#b0633a", "#c4a060", "#8d8780", "#4a3a44")


@dataclass
class Face:
    """Every piece is optional: what is None is chosen from the id of the person, and stays the same in all scenes."""

    eyes: str | None = None
    iris_style: str | None = None      # ring: contour, iris and pupil. soft: a lighter base. split: shaded above. _white: with a white pupil. slit, bar: vertical. pupil: no iris. blank: nothing
    iris: str | None = None
    iris_ring: str | None = None       # contour of the iris
    pupil: str | None = None
    white: str = "#fffaf0"
    lashes: str | None = None          # upper, lower, both; flick: two short ones at the temple; wing: a painted tail; long: a few thin strokes
    lash_color: str | None = None      # lashes and contour of the eye
    liner: float = 1.0                 # thickness of the contour: 0 none, 2 heavy make-up
    lid: str | None = None             # colour of the eyelid, also above the open eye; "none": nothing is seen above it
    brows: str | None = None
    brow_color: str | None = None
    nose: str | None = None
    nose_color: str | None = None
    mouth: str | None = None
    lips: str | None = None            # colour of the lips (only women have them painted), or of the line of the mouth
    skull: str | None = None
    eye_size: float | None = None      # 0.8 to 1.2
    spacing: float | None = None       # px that each eye moves away from the nose, -6 to 6
    blush: float | None = None         # 0 to 1, what is always there; an expression adds its own
    blush_style: str | None = None
    blush_color: str | None = None

    def __post_init__(self) -> None:
        for name, known in (("eyes", EYES), ("iris_style", IRISES), ("lashes", LASHES), ("brows", BROWS), ("nose", NOSES), ("mouth", MOUTH_STYLES), ("skull", SKULLS), ("blush_style", BLUSHES)):
            if (v := getattr(self, name)) is not None:
                one_of(v, known, name.replace("_", " "))


# ----------------------------------------------------------------------------- bodies
@dataclass(frozen=True)
class Body:
    """Half widths in px of a figure about 700 px tall. arm, leg, neck: thickness, 1 is ordinary. bust, belly: 0 to 1. With `curve`, hip is the widest part, where the thighs begin."""

    shoulder: float
    chest: float
    waist: float
    hip: float
    arm: float = 1.0
    leg: float = 1.0
    neck: float = 1.0
    tall: float = 1.0
    bust: float = 0.0
    belly: float = 0.0
    open: float = 0.0                  # degrees that the arms hang away from the body
    curve: float = 0.0                 # 0 straight sides and legs; 1 an hourglass: bust, waist and hips in the outline, round thighs and calves


BODIES: dict[str, Body] = {
    "man_slim": Body(55, 48, 39, 38, 0.85, 0.82, 1.0, 1.06),
    "man_average": Body(65, 59, 50, 46, 1.1, 1.05, 1.25),
    "man_strong": Body(92, 84, 58, 53, 2.1, 1.55, 2.5, 1.02, open=11),
    "man_big": Body(82, 94, 112, 92, 1.95, 1.95, 2.6, 0.9, belly=1.0, open=14),
    "woman_slim": Body(46, 42, 29, 49, 0.75, 0.84, 0.85, 1.06, bust=0.4, open=2, curve=0.5),
    "woman_average": Body(52, 50, 34, 66, 0.9, 1.1, 0.95, bust=0.65, open=5, curve=0.75),
    "woman_curvy": Body(57, 64, 38, 92, 1.05, 1.7, 1.05, bust=1.0, open=11, curve=1.0),
    "woman_big": Body(68, 88, 72, 134, 1.6, 2.6, 1.7, 0.94, bust=1.0, belly=0.3, open=17, curve=1.0),
}


def rng_of(id: str, seed: int, what: str = "") -> random.Random:
    return random.Random(zlib.crc32(f"{id}/{seed}/{what}".encode()))


def pick_body(body: str | Body | None, id: str, seed: int, *, man: bool = False, woman: bool = False) -> tuple[Body, str]:
    """A name of BODIES, "man" or "woman" for any of the four, or a Body of your own. Returns it with its name."""
    if isinstance(body, Body):
        return body, "own"
    if body in ("man", "woman") or body is None:
        known = [n for n in BODIES if n.startswith(body or ("man" if man else "woman" if woman else ""))]
        body = rng_of(id, seed, "body").choice(known)
    return BODIES[one_of(body, (*BODIES, "man", "woman"), "body")], body


def pick_hair_color(id: str, seed: int, skin: str) -> str:
    return rng_of(id, seed, "hair_color").choice(HAIR_COLORS if colour.lch(skin)[0] > 0.66 else HAIR_COLORS[:4])


def pick_hair(id: str, seed: int, body: str, extra: bool = False) -> str:
    """extra: also the cuts that only the painted style has."""
    known = ["bob", "long", "bun", "curly", *(["blunt", "shag", "parted", "ponytail", "pigtails", "pigtails_ball", "braid", "braid_shoulder"] if extra else ["tail"])] if body.startswith("woman") else ["short", "spiky", "curly", "none", *(["quiff", "crew", "bowl"] if extra else ["side", "short"])]
    return rng_of(id, seed, "hair").choice(known)


def pick_fringe(id: str, seed: int, hair: str) -> str | None:
    """A front for a cut that nobody chose, or None for its own. The ones that hide the eyes have to be asked for."""
    if hair in ("none", "quiff", "crew", "bowl", "curly"):
        return None
    known = ["messy", "pointed", "middle", "swept"] if hair in ("short", "spiky") else ["messy", "middle", "curtain", "straight", "hime", "uneven", "swept", "wisps"]
    return rng_of(id, seed, "fringe").choice([*known, None, None])


def eyelid(skin: str) -> str:
    """The skin in a darker and warmer tone: an eyelid is told apart by its colour, never by a line."""
    return colour.shadow(skin, 0.5, warm=True)


def pick_face(face: Face | dict | None, id: str, seed: int, body: str, skin: str, *, iris: str | None = None) -> Face:
    """Fill what was not said. Each piece has its own dice, so asking for one does not change the others."""
    f = Face(**face) if isinstance(face, dict) else face or Face()
    woman, man = body.startswith("woman"), body.startswith("man")
    dice = lambda what: rng_of(id, seed, what)
    pick = lambda what, options: dice(what).choice(options)
    eyes = f.eyes or pick("eyes", ["round", "small", "oval", "almond", "cat", "droopy", "angular", "ringed", "half"] if woman else ["round", "small", "oval", "joined", "almond", "sharp", "droopy", "half", "angular", "dot"])
    lashes = f.lashes or pick("lashes", ["flick", "upper", "both", "wing", "long"] if woman else ["none"] if man else ["none", "flick", "upper"])
    if eyes == "dot" and f.lashes is None:
        lashes = pick("lashes", ["flick", "none"]) if woman else "none"
    mouth = f.mouth or pick("mouth", ["brush", "small", "lips", "full", "pout", "lips"] if woman else ["line", "brush", "broad", "small", "line"])
    if man and mouth in UNPAINTED:                                             # painted lips are for women
        mouth, f = UNPAINTED[mouth], replace(f, lips=None)
    lips = f.lips or (colour.mix(skin, pick("lips", ["#b8433f", "#c0506a", "#8f3a44", "#cf6a4a"]), 0.68) if MOUTH_STYLES[mouth]["lips"] else pick("lips", ["#6f3a30", "#7d4436", "#5f322c"] if man else ["#a8483f", "#7d3a35", "#93454a"]))
    r = dice("size")
    return replace(
        f, eyes=eyes, lashes=lashes, mouth=mouth, lips=lips, iris=f.iris or iris or pick("iris", IRIS_COLORS[:8]), iris_style=f.iris_style or pick("style", ["ring", "ring", "soft", "split", "bar", "pupil", "split_white"]),
        brows=f.brows or pick("brows", ["thin", "arched", "soft", "round", "thin"] if woman else ["thick", "straight", "bushy", "wedge", "short", "soft"]),
        nose=f.nose or pick("nose", ["triangle", "upturned", "button", "line", "pointed", "nostrils"] if woman else ["triangle", "pointed", "line", "wide", "aquiline", "plane"]),
        skull=f.skull or ("wide" if body.endswith("_big") and dice("skull").random() < 0.6 else pick("skull", ["oval", "round", "heart", "long"] if woman else ["oval", "square", "long", "round"])),
        lid=None if f.lid == "none" else f.lid or (eyelid(skin) if woman else None), blush_style=f.blush_style or pick("blush_style", ["soft", "soft", "circles", "lines", "none"]),
        eye_size=f.eye_size if f.eye_size is not None else 0.92 + 0.16 * r.random(), spacing=f.spacing if f.spacing is not None else r.uniform(-2, 4), blush=f.blush if f.blush is not None else r.choice([0.0, 0.35, 0.75]))


# ----------------------------------------------------------------------------- telling people apart
def alike(a: dict[str, Any], b: dict[str, Any]) -> list[str]:
    """What makes two people look the same person, or nothing if they are different enough. a, b: the `person` of what `element()` returns."""
    if "tells" in a and "tells" in b:                                          # a style in which all have the same face: the rest has to tell them apart
        differ = [k for k in a["tells"] if a["tells"][k] != b["tells"][k]]
        return [] if len(differ) >= 2 or {"kind", "age", "hair"} & set(differ) else [k for k in a["tells"] if k not in differ]
    face = [k for k in ("eyes", "brows", "nose", "mouth", "skull") if a[k] == b[k]]
    near = lambda k, d: math.dist(*[(c[0], c[1] * math.cos(math.radians(c[2])), c[1] * math.sin(math.radians(c[2]))) for c in (colour.lch(a[k]), colour.lch(b[k]))]) < d
    rest = [k for k in ("body", "hair") if a[k] == b[k]] + [n for k, n, d in (("skin", "skin", 0.03), ("hair_color", "hair colour", 0.06)) if near(k, d)]
    if "eyes" in face and len(face) >= 3:
        return face
    return [*face, *rest] if len(face) + len(rest) >= 6 or (len(rest) >= 3 and len(face) >= 2) else []


def check_people(*pictures: Iterable[Element]) -> list[str]:
    """What confuses about the people of one or several scenes: two that look alike, or one that changes its face from scene to scene."""
    found: dict[str, dict[str, Any]] = {}
    out: list[str] = []

    def walk(e: Element) -> None:
        if p := getattr(e, "person", None):
            changed = [k for k in ("eyes", "brows", "nose", "mouth", "skull", "body") if found.setdefault(e.id, p)[k] != p[k]]
            line = f"{e.id!r} is not the same person in all scenes: another {', '.join(changed)}. Create it with one function in look.py"
            if changed and line not in out:
                out.append(line)
        else:
            for c in getattr(e, "children", ()):
                walk(c)

    for picture in pictures:
        for e in picture:
            walk(e)
    ids = list(found)
    return out + [f"{a!r} and {b!r} look like the same person: same {', '.join(same)}. Change `face=`, `body=`, `hair=` or `seed=` of one"
                  for n, a in enumerate(ids) for b in ids[n + 1:] if found[a]["style"] == found[b]["style"] and (same := alike(found[a], found[b]))]


# ----------------------------------------------------------------------------- the mouth
MOUTHS = ("calm", "smile", "laugh", "frown", "wavy", "snarl", "o", "teeth", "side", "smirk", "flat", "a", "e", "m", "wail", "tongue", "yuck")
_LINES = {"calm": [(-0.62, -1), (0, 3.5), (0.62, -1)], "smile": [(-1, -6), (0, 9), (1, -6)], "frown": [(-0.8, 8), (0, -4), (0.8, 8)], "wavy": [(-0.85, 5), (-0.3, -2), (0.25, 4), (0.85, 0)],
          "side": [(-0.45, 4), (0.2, 2), (0.85, -5)], "smirk": [(-0.7, 2), (0.15, 6), (0.95, -8)], "flat": [(-0.6, 1), (0, 0), (0.6, 1)], "m": [(-0.6, 1), (0, 0), (0.6, 1)],
          "tongue": [(-0.9, -3), (0, 5), (0.9, -5)], "yuck": [(-0.9, 7), (-0.3, -3), (0.3, 1), (0.9, 6)]}
# open mouths: how wide, height of the corners, middle of the upper edge, middle of the lower edge, how square
_OPEN = {"laugh": (1.0, -8, -4, 29, 0.36), "o": (0.42, 2, -11, 17, 0.5), "teeth": (0.95, 1, -9, 11, 0.22), "a": (0.6, 5, -8, 21, 0.5), "e": (0.85, 2, -6, 12, 0.5), "snarl": (0.8, 9, -8, 6, 0.42), "wail": (0.85, 17, -10, 21, 0.4)}


def _through(pts: Sequence[tuple[float, float]], u: float) -> tuple[float, float]:
    """A point of a smooth line that crosses all of them (Lagrange: they are three or four)."""
    n = len(pts) - 1
    w = [math.prod((u * n - j) / (k - j) for j in range(n + 1) if j != k) for k in range(n + 1)]
    return sum(a * p[0] for a, p in zip(w, pts, strict=True)), sum(a * p[1] for a, p in zip(w, pts, strict=True))


def mouth(id: str, kind: str, w: float, ink: str, inside: str, lip: float, full: float = 0.0, lips: str = "#b8433f") -> Element:
    """w: half its width. Lines are drawn as shapes with thin ends, open mouths with teeth and tongue. full: thickness of the lips, painted with `lips`."""
    if kind in _LINES:
        k = 1.45 if full and kind in ("calm", "flat", "m") else 1                    # lips are wider than the line of a quiet mouth
        pts = [(x * w * k, y) for x, y in _LINES[kind]]
        line = Path(f"{id}_li" if full or kind in ("tongue", "yuck") else id, d=tube(pts, (2.2 * lip / 5.4, lip, 2.2 * lip / 5.4)), fill=ink)
        tongue: list[Element] = []
        if kind in ("tongue", "yuck"):
            x, y = _through(pts, 0.62)
            size = max(w, 14) / 19
            tongue = [Path(f"{id}_to", x=x, y=y - 1, d=curve([(-8.5 * size, 0, Q), (-9 * size, 12), (0, 21 * size), (9 * size, 12), (8.5 * size, 0, Q)]), fill="#e2746c"), Path(f"{id}_tm", x=x, y=y, d=tube([(0, 2), (0, 11 * size)], (2.6, 1.4)), fill="#b9504e")]
        if not full:
            return Group(id, children=[*tongue, line]) if tongue else line
        steps = [k / 12 for k in range(13)]
        mid = [_through(pts, u) for u in steps]
        up = [(x, y - 9.5 * full * max(0.0, math.sin(math.pi * u)) ** 0.7 * (1 - 0.34 * math.exp(-(((u - 0.5) / 0.09) ** 2)))) for u, (x, y) in zip(steps, mid, strict=True)]
        low = [(x, y + 11.5 * full * max(0.0, math.sin(math.pi * u)) ** 0.6) for u, (x, y) in zip(steps, mid, strict=True)]
        ends = lambda row: [(*row[0], Q), *row[1:-1], (*row[-1], Q)]
        return Group(id, children=[Path(f"{id}_up", d=curve([*ends(up), *reversed(mid[1:-1])]), fill=colour.shadow(lips, 0.3)), Path(f"{id}_lo", d=curve([*ends(low), *reversed(mid[1:-1])]), fill=lips), *tongue, line])
    wide, corner, top, low, square = _OPEN[kind]
    hw = w * wide
    steps = [k / 14 for k in range(15)]
    bend = lambda u, a: max(0.0, math.sin(math.pi * u)) ** a
    upper = [(-hw + 2 * hw * u, corner + (top - corner) * bend(u, square)) for u in steps]
    under = [(-hw + 2 * hw * u, corner + (low - corner) * bend(u, square)) for u in steps]
    d = curve([(*upper[0], Q), *upper[1:-1], (*upper[-1], Q), *reversed(under[1:-1])])
    high = min(top, corner)
    parts: list[Element] = [Rect(f"{id}_in", y=(high + low) / 2, w=2.4 * w, h=90, fill=inside)]
    if kind in ("laugh", "a", "wail"):
        parts.append(Ellipse(f"{id}_to", y=low + 1, rx=hw * 0.62, ry=(low - high) * 0.34, fill="#e2746c"))
    if kind in ("laugh", "e", "a", "wail"):
        parts.append(Rect(f"{id}_te", y=high + (4 if kind == "laugh" else 0), w=2.4 * w, h=13 if kind == "laugh" else 9, fill="#fffaf2"))
    if kind in ("teeth", "snarl"):
        parts += [Rect(f"{id}_te", y=(high + low) / 2, w=2.4 * w, h=60, fill="#fffaf2"), Path(f"{id}_tl", d=tube([(x, (a + b) / 2) for (x, a), (_, b) in zip(upper[1:-1:3], under[1:-1:3], strict=True)], 2.4), fill=colour.mix("#fffaf2", ink, 0.45))]
    if not full:
        return Group(id, children=parts, clip=Path(f"{id}_c", d=d))
    # full in the middle and nothing at the corners, or the lips would be a ring around the mouth
    over = [(x, y - 8.5 * full * bend(u, 0.95) * (1 - 0.3 * math.exp(-(((u - 0.5) / 0.08) ** 2)))) for u, (x, y) in zip(steps, upper, strict=True)]
    below = [(x, y + 10 * full * bend(u, 1.1)) for u, (x, y) in zip(steps, under, strict=True)]
    lip = lambda n, outer, inner, c: Path(f"{id}_{n}", d=curve([(outer[0][0] - 1.5, outer[0][1], Q), *outer[1:-1], (outer[-1][0] + 1.5, outer[-1][1], Q), *reversed(inner[1:-1])]), fill=c)
    return Group(id, children=[lip("up", over, upper, colour.shadow(lips, 0.3)), lip("lo", below, under, lips), Group(f"{id}_op", children=parts, clip=Path(f"{id}_c", d=d))])


# ----------------------------------------------------------------------------- the nose
def nose(id: str, kind: str, fill: Any, side: float = 1.0) -> Element | None:
    """Around (0, 0), its base; side: where it points, 1 right and -1 left. fill: a shade of the skin."""
    line = lambda *pts, w=4.6: tube(pts, (w * 0.5, w, w * 0.6))
    d = {
        "triangle": lambda: soft([(-1, -8), (9, 5), (-8, 6)], 3),
        "pointed": lambda: soft([(-3, -26), (15, 5), (-6, 7)], 2),
        "line": lambda: line((1, -28), (2, -10), (0, 6)),
        "upturned": lambda: line((-5, -18), (-1, -5), (10, -3)) + line((10, -3), (7, 5), (-2, 6)),
        "button": lambda: curve([(-10, 0), (0, -9), (10, 0), (0, 8)]),
        "wide": lambda: curve([(-17, 1), (-10, -5), (0, -8), (10, -5), (17, 1), (11, 7), (5, 4), (0, 8), (-5, 4), (-11, 7)]),
        "aquiline": lambda: line((-4, -30), (9, -13), (11, 1), w=5) + line((11, 1), (3, 7), (-6, 4), w=5),
        "plane": lambda: soft([(1, -34), (6, -33), (17, 3), (9, 9), (0, 7)], 3),
        "nostrils": lambda: line((-8, 1), (-6, -2), (-3, 1), w=4.4) + line((3, 1), (6, -2), (8, 1), w=4.4),
        "none": lambda: "",
    }[one_of(kind, NOSES, "nose")]()
    return Path(id, d=place(d, 0, 0, sx=-1 if side < 0 else 1, sy=1), fill=fill) if d else None


# ----------------------------------------------------------------------------- the whole face
def _brow(kind: str, s: int, far: float) -> str:
    if kind == "bushy":
        d = curve([(-22, 6, Q), (-21, -5), (-8, -9), (6, -13), (17, -13, Q), (14, -8, Q), (27, -8, Q), (22, -3, Q), (33, 1, Q), (14, 3), (0, 1), (-12, 4)])
        return place(d, 0, 0, sx=s * far, sy=1)
    pts, widths = BROWS[kind]
    return tube([(s * x * far, y) for x, y in pts], widths)


def draw_face(p: Any, duration: float, *, nose_y: float = 27, mouth_y: float = 49, mouth_w: float = 19, glint: bool = False) -> Group:
    """The face of a `Character` or `Painted` that is directed with feel, gaze and talk."""
    f: Face = p.face
    i, turn, rows, look_ = f"{p.id}_face", p.turn, p._rows(), EYES[f.eyes]
    shut, gx, gy = p._eyes(rows, duration)
    lash = f.lash_color or colour.mix(colour.shadow(p.skin, 0.9), "#1a1012", 0.72)
    iris_c, ring = f.iris, f.iris_ring or colour.shadow(f.iris, 0.5)
    pupil = f.pupil or colour.mix(ring, "#140c10", 0.78)
    beard = "beard" in p.extras
    k = f.eye_size
    g = Group(i, x=turn * 15)
    skin = lambda change: p._tinted(rows, change)                              # what has the colour of the skin blushes with it
    modes = [[(t, _mode(r, side)) for t, r in rows] for side in (0, 1)]
    wide = p._track(rows, "open", 1.0)
    looks = [(t, {"x": r.get("look", (0, 0))[0], "y": r.get("look", (0, 0))[1]}) for t, r in rows]
    ey = look_.get("dy", 0)
    xs = [pt[0] for pt in look_["top"]]
    ys = [pt[1] for pt in (*look_["top"], *look_["bottom"])]
    rx, up, down = (max(xs) - min(xs)) / 2 * k, -min(ys) * k, max(ys) * k
    solid_ = look_.get("solid", False)

    sides = []
    for s, side in ((-1, 0), (1, 1)):
        far = (1 - 0.2 * max(0.0, turn * s)) * k
        flip = lambda pts, s=s, far=far: [(q[0] * s * far, q[1] * k, *q[2:]) for q in pts]
        top, bottom = flip(look_["top"]), flip(look_["bottom"])
        ex = s * (look_["ex"] * (k if f.eyes == "joined" else 1) + (0 if f.eyes == "joined" else f.spacing)) * (1 - 0.08 * max(0.0, turn * s))
        sides.append((s, side, far, top, bottom, curve([*top, *bottom]), ex))
    thick = look_["line"] * (f.liner if f.liner < 1 else 1 + 0.7 * (f.liner - 1))
    lid_color = f.lid if f.lid and f.lid != eyelid(p.skin) else skin(eyelid)
    cheek = 7 if f.skull in ("heart", "long") else 14
    g.add(*_cheeks(p, f, rows, [(s, side, ex + s * cheek) for s, side, _, _, _, _, ex in sides], nose_y + 7))
    for s, side, far, top, bottom, outline, ex in sides:
        e = f"{i}_e{side}"
        ball: list[Element] = []
        if solid_:
            blink = scaled(shut, -0.86, 1) if shut else 1.0
            ball += [Path(f"{e}_k{n}", d=d, fill=lash) for n, d in enumerate(_lashes(f.lashes, top, bottom, s, True)[0])]
            ball += [Path(f"{e}_dot", d=outline, fill=f.pupil or lash, scale_y=blink, x=total(scaled(gx, 4), scaled(p._track(looks, "x", 0), 4), turn * 2), y=total(scaled(gy, 4), scaled(p._track(looks, "y", 0), 4)))]
        else:
            px = total(s * -1.5 + turn * 3, scaled(gx, rx * 0.34), scaled(p._track(looks, "x", 0), rx * 0.34))
            py = total((down - up) / 2 + 0.5, scaled(gy, up * 0.22), scaled(p._track(looks, "y", 0), up * 0.22))
            iris = Group(f"{e}_iris", x=px, y=py, children=_iris(e, f, look_["iris"][0] * far, look_["iris"][1] * k, iris_c, ring, pupil, glint)).scale(p._track(rows, "iris", 1.0))
            h = up + down
            fall = total(p._track(rows, "lid", 0.04, side), *([shut] if shut else []))        # 0 open, 1 shut
            upper = Group(f"{e}_lid", y=limit(scaled(fall, h * 0.96, -up - h * 0.55), -up - h * 0.55, down - h * 0.45), rotation=scaled(p._track(rows, "slant", 0, side), -s), children=[Rect(f"{e}_ls", w=rx * 4, h=h * 1.06, fill=lid_color)])
            low = 0.0 if look_.get("full") else p._track(rows, "low", 0, side)    # inside a ring the cheek does not push
            lower = Ellipse(f"{e}_low", y=scaled(low, -h, down + h * 0.5 + 1), rx=rx * 1.9, ry=h * 0.5, fill=skin(lambda c: c))
            # the contour is the eye itself and stays; the eyelid moves inside it as flat colour, with no line of its own
            whole = [Group(f"{e}_ball", clip=Path(f"{e}_c", d=outline), children=[Rect(f"{e}_w", w=rx * 5, h=h * 2.4, fill=f.white), iris, upper, lower])]
            if f.lid and f.eyes != "joined":                                   # also above the eye, as far as the crease
                ball.append(Path(f"{e}_shade", d=curve([*top, *[(q[0] * 1.06, q[1] - 10 * (1 - 0.5 * abs(n / (len(top) - 1) * 2 - 1))) for n, q in reversed(list(enumerate(top)))]]), fill=lid_color))
            hairs, under = _lashes(f.lashes, top, bottom, s, False)
            ball += [Path(f"{e}_k{n}", d=d, fill=lash) for n, d in enumerate(hairs)]
            ball += [Path(f"{e}_j{n}", d=d, fill=lash) for n, d in enumerate(under)]
            if look_.get("full") and thick:                                    # a ring, behind the eye
                ball.append(Path(f"{e}_ring", d=outline, fill=lash, stroke=lash, stroke_width=thick * 1.7))
            ball += whole
            if thick and not look_.get("full"):
                n = len(top)
                ball.append(Path(f"{e}_line", d=tube([q[:2] for q in top], [thick * (0.4 + 0.75 * math.sin(math.pi * min(1.0, 0.12 + 0.62 * m / (n - 1)))) for m in range(n)]), fill=lash))
                if f.liner > 1.2:
                    ball.append(Path(f"{e}_under", d=tube([top[-1][:2], *[q[:2] for q in bottom], top[0][:2]], (thick * 0.45, thick * 0.5, thick * 0.2)), fill=lash))
        eye = Group(f"{e}_eye", scale_x=wide, scale_y=wide, opacity=switch(modes[side], "open"), children=ball)
        others = [_other_eye(f"{e}_{m}", m, s, 16 if solid_ else rx, lash, f, switch(modes[side], m)) for m in dict.fromkeys(m for _, m in modes[side]) if m != "open"]
        g.add(Group(e, x=ex, y=ey, children=[eye, *others]))
        if f.eyes != "joined":
            g.add(_make_brow(p, f, rows, s, side, far / k, ex, -max(up, 15) - 15 + ey, i))
    if f.eyes == "joined":                                                     # above both globes, or the second would cover the brow of the first
        g.add(*[_make_brow(p, f, rows, s, side, far / k, ex, -up - 11 + ey, i) for s, side, far, _, _, _, ex in sides])
    low_eyes = max(0.0, down + ey - 24) * 0.8
    if n := nose(f"{i}_nose", f.nose, f.nose_color or skin(lambda c: colour.shadow(c, 0.3 if f.nose == "plane" else 0.55)), -1 if turn < 0 else 1):
        n.x, n.y = turn * 7, nose_y + low_eyes + (3 if f.nose in ("line", "pointed", "plane", "aquiline") else 0)
        g.add(n)
    m = MOUTH_STYLES[f.mouth]
    says = p._says(rows)
    chin = max(q[1] for q in SKULLS[f.skull]) - 78
    ink = f.lips if not m["lips"] else colour.shadow(f.lips, 0.75)
    if not m["lips"] and abs(colour.lch(ink)[0] - colour.lch(p.skin)[0]) < 0.17:  # a line that can be seen on this skin
        ink = colour.shadow(p.skin, 1.0)
    for name in dict.fromkeys(q for _, q in says):
        g.add(Group(f"{i}_m_{name}", x=turn * 4, y=mouth_y + low_eyes * 0.6 + max(0, chin) * 0.4, opacity=switch(says, name), children=[mouth(f"{i}_mm_{name}", name, mouth_w * m["w"], "#5a2422" if beard and not m["lips"] else ink, "#6b2a2c", 5.2 * m["t"], m["lips"], f.lips)]))
    if "freckles" in p.extras:
        g.add(*[Ellipse(f"{i}_fr{n}", x=x, y=nose_y + y, rx=2.2, fill=colour.shadow(p.skin, 0.6)) for n, (x, y) in enumerate([(-48, 1), (-40, 6), (-55, 7), (48, 1), (40, 6), (55, 7)])])
    if "mole" in p.extras:
        g.add(Ellipse(f"{i}_mole", x=34, y=mouth_y - 6, rx=2.9, fill=colour.shadow(p.skin, 0.9)))
    return g


def _make_brow(p: Any, f: Face, rows: list, s: int, side: int, far: float, ex: float, y: float, i: str) -> Path:
    c = f.brow_color or (colour.shadow(p.hair_color, 0.3) if p.hair != "none" or "beard" in p.extras else colour.shadow(p.skin, 0.8))
    return Path(f"{i}_e{side}_brow", x=ex + s * (10 if f.eyes == "joined" else 2), y=total(y, p._track(rows, "brow", 0, side)), rotation=scaled(p._track(rows, "angle", 0, side), -s if s > 0 else 1), d=_brow(f.brows, s, far), fill=c)


def _iris(e: str, f: Face, rx: float, ry: float, c: str, ring: str, pupil: str, glint: bool) -> list[Element]:
    whole = lambda n, k, fill, y=0.0: Ellipse(f"{e}_{n}", y=y, rx=rx * k, ry=ry * k, fill=fill)
    style = f.iris_style
    center = (f.pupil or f.white) if style.endswith("_white") else pupil
    if style == "blank":
        return []
    if style == "pupil":
        out = [whole("pu", 0.5, pupil)]
    elif style == "flat":
        out = [whole("i", 1, c)]
    elif style == "bar":
        bar = lambda n, w, h, fill: Path(f"{e}_{n}", d=soft([(-rx * w, -ry * h), (rx * w, -ry * h), (rx * w, ry * h), (-rx * w, ry * h)], rx * w * 0.5), fill=fill)
        out = [bar("i", 0.66, 1, c), bar("pu", 0.26, 0.56, pupil)]
    elif style in ("soft", "soft_white"):
        out = [whole("i", 1, ring if f.iris_ring else c), Ellipse(f"{e}_in", y=ry * 0.32, rx=rx * 0.66, ry=ry * 0.52, fill=colour.light(c, 0.22)), whole("pu", 0.4, center)]
    elif style in ("split", "split_white"):                                                     # the lid throws a shade on the upper half
        out = [Group(f"{e}_i", clip=Ellipse(f"{e}_ic", rx=rx, ry=ry), children=[Rect(f"{e}_ia", w=rx * 3, h=ry * 3, fill=c), Rect(f"{e}_ib", y=-ry * 0.85, w=rx * 3, h=ry * 1.7, fill=ring)]), whole("pu", 0.4, center)]
    else:
        out = [whole("r", 1, ring), whole("i", 0.8, c), whole("pu", 0.42, pupil) if style == "ring" else Ellipse(f"{e}_pu", rx=rx * 0.2, ry=ry * 0.72, fill=pupil)]
    if glint:
        out += [Ellipse(f"{e}_g", x=-rx * 0.33, y=-ry * 0.36, rx=rx * 0.28, ry=rx * 0.31, fill="#ffffff"), Ellipse(f"{e}_g2", x=rx * 0.36, y=ry * 0.4, rx=rx * 0.14, fill="#ffffff", opacity=0.7)]
    return out


def _lashes(kind: str, top: list, bottom: list, s: int, small: bool) -> tuple[list[str], list[str]]:
    """Outlines of the upper and of the lower ones."""
    if kind == "none":
        return [], []

    def hair(pts: list, u: float, long: float, dx: float, dy: float, w: float = 4.6) -> str:
        m = min(int(u * (len(pts) - 1)), len(pts) - 2)
        r = u * (len(pts) - 1) - m
        x, y = (pts[m][c] + (pts[m + 1][c] - pts[m][c]) * r for c in (0, 1))
        n = math.hypot(dx, dy)
        start, long = 5, long * 1.15 + 2                                       # they leave from under the eye, which is drawn on top
        return tube([(x - s * dx / n * start, y - dy / n * start), (x + s * dx / n * long, y + dy / n * long)], (w, 1.3))

    under = [top[-1], *bottom, top[0]]
    if small:
        return [hair(top, 0.8, 9, 1, -0.6, 3.6), hair(top, 1, 9, 1, -0.05, 3.6)], []
    out: list[str] = []
    low: list[str] = []
    if kind == "flick":
        out = [hair(top, 0.88, 11, 1, -0.55), hair(top, 1, 10, 1, -0.1)]
    if kind in ("upper", "both"):
        out = [hair(top, 0.66, 11, 0.5, -1), hair(top, 0.83, 13, 0.9, -0.85), hair(top, 1, 13, 1, -0.35)]
    if kind in ("lower", "both"):
        low = [hair(under, u, 7.5, dx, 1, 3.4) for u, dx in ((0.22, 0.6), (0.38, 0.3), (0.54, 0.1))]
    if kind == "wing":
        x, y = top[-1][:2]
        out = [curve([(x - s * 12, y - 5, Q), (x + s * 6, y - 7), (x + s * 19, y - 17, Q), (x + s * 9, y + 2), (x - s * 4, y + 5, Q)])]
    if kind == "long":
        out = [hair(top, u, 17, dx, -1, 3) for u, dx in ((0.4, -0.1), (0.6, 0.3), (0.82, 0.8))]
        low = [hair(under, u, 8, dx, 1, 2.6) for u, dx in ((0.3, 0.5), (0.48, 0.15))]
    return out, low


# ----------------------------------------------------------------------------- closed, dizzy or knocked out
EYE_MODES = ("open", "happy", "asleep", "tight", "cross", "spiral")


def _mode(row: dict[str, Any], side: int) -> str:
    m = row.get("eyes", "happy" if row.get("closed") else "open")
    return one_of(m[side] if isinstance(m, tuple) else m, EYE_MODES, "eyes of a feeling")


def _other_eye(id: str, mode: str, s: int, rx: float, ink: str, f: Face, seen: Any) -> Element:
    """What replaces the eye: an arc, a cross, a spiral. s: 1 for the eye on the right."""
    r = min(rx, 22)
    if mode == "spiral":
        turns = [(r * 0.78 * u * math.cos(u * 4.6 * math.pi), r * 0.78 * u * math.sin(u * 4.6 * math.pi)) for u in (k / 30 for k in range(31))]
        return Group(id, opacity=seen, children=[Ellipse(f"{id}_w", rx=r, ry=r * 1.06, fill=f.white), Path(f"{id}_s", d=curve(turns, closed=False), fill=None, stroke=ink, stroke_width=3.6, rotation=_Cycle(1.8, 0, lambda u: 360 * s * u))])
    strokes = {"happy": [[(-rx * 0.95, 4), (0, -12), (rx * 0.95, 4)]], "asleep": [[(-rx * 0.9, 0), (0, 10), (rx * 0.9, 0)]], "tight": [[(s * r * 0.75, -13), (-s * r * 0.6, 0)], [(-s * r * 0.6, 0), (s * r * 0.75, 13)]],
               "cross": [[(-r * 0.6, -r * 0.6), (r * 0.6, r * 0.6)], [(r * 0.6, -r * 0.6), (-r * 0.6, r * 0.6)]]}[mode]
    d = "".join(tube(q, (3, 7, 3) if len(q) == 3 else (6, 6.5)) for q in strokes)
    if mode == "asleep" and f.lashes != "none":
        d += "".join(tube([(s * rx * a, b), (s * (rx * a + 7), b + 8)], (4, 1.3)) for a, b in ((0.88, 0), (0.52, 6)))
    return Path(id, d=d, fill=ink, opacity=seen)


def _cheeks(p: Any, f: Face, rows: list, at: list[tuple[int, int, float]], y: float) -> list[Element]:
    """The blush that is always there plus the one of the expression, which is also seen in a face without blush."""
    if "beard" in p.extras:
        at = [(s, side, x + s * 4) for s, side, x in at]
        y -= 8
    kind = f.blush_style
    c = f.blush_color or colour.mix(p.skin, "#dd4f4a", 0.58)
    felt = scaled(p._track(rows, "blush", 0.0), 0.85)
    much = limit(total(0 if kind == "none" else f.blush * 0.75, felt), 0, 1)
    if kind == "circles":                                                      # they are big: inside the edge of a narrow face
        heart = f.skull == "heart"
        at, y = [(s, side, x - s * (8 if heart else 3)) for s, side, x in at], y - 3 * heart
    if kind == "band":
        return [Path(f"{p.id}_face_band", y=y - 5, d=curve([(-62, 0), (-40, -8), (0, -11), (40, -8), (62, 0), (40, 8), (0, 5), (-40, 8)]), fill=c, opacity=much)]
    d = {"circles": lambda s: curve([(-17.5, 5), (0, -12.5), (17.5, 5), (0, 22.5)]), "dots": lambda s: curve([(-9, 0), (-5, -4), (-1, 0), (-5, 4)]) + curve([(3, 4), (7, 0), (11, 4), (7, 8)]),
         "lines": lambda s: "".join(tube([(x + 4, -6), (x - 4, 6)], (2, 4, 2)) for x in (-9, 0, 9))}.get(kind, lambda s: curve([(-15, 0), (-8, -7), (8, -7), (15, 0), (7, 7), (-8, 7)]))
    return [Path(f"{p.id}_face_e{side}_ck", x=x, y=y, d=d(s), fill=c, opacity=much) for s, side, x in at]


# ----------------------------------------------------------------------------- what comes out of a head
EFFECTS = ("tears", "sweat", "zzz", "question", "steam", "stars")


def draw_effects(p: Any) -> list[Element]:
    """The signs around the head that the expressions ask for with `fx`, in front of the hair."""
    rows = [(t, r.get("fx", "")) for t, r in p._rows()]
    i, water = f"{p.id}_fx", "#8fc7dc"
    drop = "M0 -11C5 -3 8 1 8 6A8 8 0 0 1 -8 6C-8 1 -5 -3 0 -11Z"
    fade = lambda u: min(1.0, 5 * u, 2.5 * (1 - u))
    ex, x0 = EYES[p.face.eyes]["ex"], p.turn * 15
    star = soft([(math.sin(k * math.pi / 5) * (13 if k % 2 == 0 else 6), -math.cos(k * math.pi / 5) * (13 if k % 2 == 0 else 6)) for k in range(10)], 2)
    make = {
        "tears": lambda: [e for s in (-1, 1) for e in (Path(f"{i}_ts{s + 1}", x=x0 + s * ex, d=tube([(0, 8), (s * 7, 34), (s * 6, 62)], (5, 11, 8)), fill=water, opacity=0.9),
                                                       Path(f"{i}_td{s + 1}", x=x0 + s * (ex + 7), y=_Cycle(0.8, 0.25 + 0.25 * s, lambda u: 60 + 62 * u * u), d=drop, fill=water, opacity=_Cycle(0.8, 0.25 + 0.25 * s, fade)))],
        "sweat": lambda: [Path(f"{i}_sw", x=x0 + 66, y=_Cycle(1.8, 0, lambda u: -44 + 30 * u), d=drop, fill=water, opacity=_Cycle(1.8, 0, fade))],
        "zzz": lambda: [Path(f"{i}_z{n}", x=_Cycle(3, n / 3, lambda u: 78 + 56 * u + 6 * math.sin(9 * u)), y=_Cycle(3, n / 3, lambda u: -84 - 84 * u), d="M-12 -13H12V-7L-3 7H12V13H-12V7L3 -7H-12Z", fill="#6f8fa6", opacity=_Cycle(3, n / 3, fade)).scale(_Cycle(3, n / 3, lambda u: 0.55 + 0.75 * u)) for n in range(3)],
        "question": lambda: [Group(f"{i}_q", x=108, y=-106, rotation=_Cycle(1.6, 0, lambda u: 10 + 7 * math.sin(2 * math.pi * u)), children=[Path(f"{i}_q1", d=tube([(-15, -20), (-4, -35), (13, -28), (11, -12), (0, -2), (0, 10)], (8, 10, 11, 10, 9)), fill="#dc9a3c"), Ellipse(f"{i}_q2", y=25, rx=6, ry=6, fill="#dc9a3c")])],
        "steam": lambda: [Path(f"{i}_p{s + 1}{n}", x=_Cycle(0.9, n / 3, lambda u, s=s: s * (88 + 52 * u)), y=_Cycle(0.9, n / 3, lambda u: 2 - 34 * u), d=curve([(-15, 3), (-9, -11), (4, -14), (15, -3), (11, 11), (-6, 12)]), fill="#f4ece2", opacity=_Cycle(0.9, n / 3, fade)).scale(_Cycle(0.9, n / 3, lambda u: 0.45 + 0.75 * u))
                          for s in (-1, 1) for n in range(3)],
        "stars": lambda: [Path(f"{i}_s{n}", x=_Cycle(2.2, n / 4, lambda u: 84 * math.cos(2 * math.pi * u)), y=_Cycle(2.2, n / 4, lambda u: -126 + 17 * math.sin(2 * math.pi * u)), d=star, fill="#e8b04a").scale(_Cycle(2.2, n / 4, lambda u: 0.85 + 0.25 * math.sin(2 * math.pi * u))) for n in range(4)],
    }
    return [Group(f"{i}_{name}", opacity=switch(rows, name), children=make[one_of(name, EFFECTS, "fx")]()) for name in dict.fromkeys(n for _, n in rows if n)]


__all__ = ["BLUSHES", "BODIES", "BROWS", "EYES", "IRISES", "LASHES", "MOUTH_STYLES", "NOSES", "SKULLS", "Body", "Face", "alike", "check_people", "draw_effects", "draw_face"]
