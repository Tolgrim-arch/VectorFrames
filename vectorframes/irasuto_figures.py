"""What makes one person of `irasuto.py` different from another: the shape of the head, the body, the eyes, the brows, the nose, and the marks of a life.

    boss = Irasuto("boss", figure="heavy", face="pear", eyes="sharp", brows="thick", nose="big", hair="bald", top="suit", mood="cross")
    nana = Irasuto("nana", age="elder", hair="bun", woman=True)                    # an age brings its own head, body, eyes and wrinkles; each can be changed

Everything combines with everything, and hair, hats and clothes follow the shape: they are drawn once, for the head and the body "classic", and bent here.
A new row of a table is a new option: the sheets of styles/vector-irasutoya/images.py show it.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from itertools import pairwise
from typing import Any

from vectorframes import colour
from vectorframes.drawing import curve, tube
from vectorframes.elements import Element, Ellipse, Group, Path
from vectorframes.pathmath import segments, write

Q = "corner"
Bend = Callable[[float, float], tuple[float, float]]


# ----------------------------------------------------------------------------- the head
@dataclass(frozen=True)
class Head:
    """How wide the head is at six heights, as a part of the classic one: crown, temples, eyes, cheeks, jaw and chin. The rest in px of the head, around the middle of the eyes."""

    w: tuple[float, float, float, float, float, float] = (1.0, 1.0, 1.0, 1.0, 1.0, 1.0)
    chin: float = 121.0       # how low the chin is
    top: float = 1.0          # how high the crown is
    eyes: float = 0.0         # how much lower the eyes, with all the face, are
    gap: float = 44.0         # from the middle to each eye
    near: float = 0.0         # how much closer to the eyes the mouth is
    cheeks: float = 1.0


FACES: dict[str, Head] = {
    "classic": Head(),
    "round": Head((1.0, 1.03, 1.05, 1.08, 1.1, 1.12), 117, gap=43),
    "oval": Head((0.97, 0.94, 0.92, 0.89, 0.8, 0.7), 129, gap=41),
    "heart": Head((1.04, 1.0, 0.96, 0.87, 0.66, 0.4), 127, gap=43),                # wide above, and a small chin
    "slim": Head((0.9, 0.86, 0.83, 0.82, 0.84, 0.86), 134, 1.03, gap=38),
    "square": Head((1.22, 0.97, 0.92, 0.94, 1.12, 1.42), 126, 0.97, gap=41),       # a flat top and a jaw
    "pear": Head((0.94, 0.83, 0.86, 1.05, 1.3, 1.75), 131, 0.96, gap=37),          # narrow above, jowls below
    "gaunt": Head((1.0, 0.94, 0.89, 0.83, 0.82, 0.98), 131, gap=39),
    "kid": Head((1.02, 1.03, 1.05, 1.07, 1.02, 0.94), 113, eyes=9, gap=46, near=5),
    "baby": Head((1.0, 1.04, 1.1, 1.18, 1.18, 1.06), 108, eyes=19, gap=48, near=13, cheeks=1.1),
}
_SKULL = ((0.0, -152.0), (68.0, -134.0), (108.0, -80.0), (120.0, -4.0), (119.0, 46.0), (96.0, 94.0), (46.0, 117.0), (0.0, 121.0))      # half of the classic one
_HEIGHTS = (-134.0, -80.0, -4.0, 46.0, 94.0, 117.0)


def _between(rows: Sequence[tuple[float, float]], y: float) -> float:
    """The value at `y` of a line that goes softly through (y, value)."""
    if y <= rows[0][0]:
        return rows[0][1]
    for (a, v), (b, w) in pairwise(rows):
        if y <= b:
            u = (y - a) / (b - a)
            return v + (w - v) * u * u * (3 - 2 * u)
    return rows[-1][1]


def head_bend(face: Head, skin: bool = False, close: bool = False) -> Bend:
    """Takes a point of the classic head to this one. Hair does not follow the jaw: under the cheeks it falls straight. skin: it does (a beard). close: it is cut to the skull."""
    rows = list(zip(_HEIGHTS, face.w, strict=True))[:None if skin else 4]
    if not skin and not close:                                                               # a flat skull does not open the hair like a pot
        rows[0] = (rows[0][0], min(face.w[0], face.w[1] * 1.08))

    def at(x: float, y: float) -> tuple[float, float]:
        k = _between(rows, y)
        if y < -80:
            return x * k, -80 + (y + 80) * face.top
        return x * k, y + ((face.chin - 121) * min(1.0, (y - 30) / 70) if y > 30 else 0.0)

    return at


def skull(face: Head) -> str:
    at = head_bend(face, True)
    half = [at(x, y) for x, y in _SKULL]
    return curve([*half, *[(-x, y) for x, y in half[-2:0:-1]]])


# ----------------------------------------------------------------------------- the body
@dataclass(frozen=True)
class Figure:
    """A body in px at size 1, around its axis, with the waist at y 0 and the shoulders at -192. Half widths, always."""

    trunk: tuple[tuple[float, float], ...]        # (half width, y) from the shoulder to the waist
    hem: float                                    # where a shirt ends; longer clothes open from there
    neck: float = 1.0                             # times the classic one
    shoulder: float = 50.0                        # where the arm is born
    arm: float = 22.0
    wrist: float = 0.86                           # as a part of `arm`
    bulge: float = 0.0                            # muscle: how much wider the arm is in the middle
    thigh: float = 25.0
    ankle: float = 0.92                           # as a part of `thigh`
    stand: float = 27.0                           # from the axis to each foot
    foot: float = 1.0
    legs: float = 1.0
    head: float = 1.0
    rest: tuple[float, float] = (14.0, 5.0)       # the arms that hang
    detail: str = ""                              # what the body draws on the clothes: belly, muscle


_KID = ((41, -192), (48, -160), (52, -110), (54, -56))
FIGURES: dict[str, Figure | None] = {
    "classic": None,
    "slim": Figure(((38, -192), (47, -160), (49, -110), (46, -50)), 49, 0.86, 43, 18, 0.86, thigh=20, stand=22, legs=1.08, head=0.94),
    "feminine": Figure(((36, -194), (46, -166), (52, -134), (42, -88), (37, -60), (48, -18)), 59, 0.8, 42, 16.5, 0.82, thigh=22, ankle=0.7, stand=23, foot=0.86, legs=1.1, head=0.92),
    "curvy": Figure(((46, -194), (64, -164), (78, -130), (68, -90), (66, -60), (84, -16)), 96, 0.92, 56, 26, 0.74, thigh=42, ankle=0.58, stand=39, foot=0.96, legs=1.0, head=0.92, rest=(22, 0)),
    "pregnant": Figure(((38, -194), (47, -166), (54, -134), (64, -92), (72, -44), (68, -8)), 62, 0.8, 43, 17.5, 0.82, thigh=23, ankle=0.74, stand=24, foot=0.88, legs=1.06, head=0.93, rest=(26, 0), detail="bump"),
    "heavy": Figure(((78, -200), (112, -172), (140, -124), (160, -72), (162, -24)), 118, 1.6, 98, 39, 0.76, thigh=57, ankle=0.72, stand=61, foot=1.22, legs=0.94, head=0.9, rest=(32, -4), detail="belly"),
    "sturdy": Figure(((82, -202), (112, -174), (122, -128), (118, -76), (108, -30)), 104, 1.6, 94, 38, 0.82, thigh=47, ankle=0.76, stand=49, foot=1.18, legs=1.0, head=0.9, rest=(19, -4)),       # wide and thick from top to bottom
    "muscular": Figure(((74, -204), (112, -178), (120, -146), (98, -98), (70, -44)), 66, 1.6, 92, 32, 0.78, 10.0, thigh=38, ankle=0.7, stand=38, foot=1.08, legs=1.12, head=0.84, rest=(26, -4), detail="muscle"),
    "bony": Figure(((37, -190), (46, -158), (50, -108), (49, -50)), 51, 0.84, 43, 17.5, 0.9, thigh=20, stand=22, head=0.98),
    "stout": Figure(((46, -192), (62, -162), (74, -118), (78, -70), (76, -24)), 78, 1.0, 56, 24, 0.8, thigh=33, ankle=0.72, stand=34, foot=0.98, head=0.98, rest=(20, 0)),                      # small and wide: grandmothers
    "kid": Figure(_KID, 58, 0.9, 43, 20, 0.84, thigh=25, ankle=0.84, stand=26, foot=0.96),
    "toddler": Figure(((52, -190), (66, -156), (76, -104), (78, -50)), 78, 1.05, 54, 27, 0.8, thigh=36, ankle=0.82, stand=37, foot=1.1, rest=(26, 6)),
    "baby": Figure(((62, -188), (82, -152), (98, -100), (106, -46)), 104, 1.3, 68, 36, 0.76, thigh=52, ankle=0.7, stand=52, foot=1.1, rest=(46, 24)),
}
FOR_KIDS = ("kid", "toddler", "baby")
HEMS = {"coat": 1.36, "robe": 1.5, "dress": 0.96, "suit": 1.04}                             # how a long garment opens, as a part of the hem


def body_bend(f: Figure) -> Bend:
    """Takes the details of the clothes (lapels, collars, pockets), drawn for the classic trunk, to this one."""
    chest, low = next(w for w, y in f.trunk if y >= -172) / 57, f.trunk[-1][0] / 57
    rows = [(-186.0, f.neck), (-150.0, 1 + (chest - 1) * 0.8), (-60.0, low)]
    return lambda x, y: (x * _between(rows, y), y)


# ----------------------------------------------------------------------------- an age is a head, a body and a way of standing
@dataclass(frozen=True)
class Age:
    head: float                # times the head of size 1
    legs: float                # times the legs
    whole: float = 1.0         # how tall the person is beside an adult, with the same `size`
    stoop: float = 0.0         # 0 straight, 1 bent
    face: str = "classic"
    figure: str = "classic"
    eyes: str = "dot"
    brows: str = "thin"
    nose: str = "dot"
    marks: tuple[str, ...] = ()


AGES: dict[str, Age] = {
    "adult": Age(0.92, 1.0),
    "baby": Age(1.62, 0.36, 0.5, 0, "baby", "baby", "round", "tiny", "button"),
    "toddler": Age(1.42, 0.5, 0.6, 0, "baby", "toddler", "round", "tiny", "button"),
    "child": Age(1.2, 0.74, 0.75, 0, "kid", "kid", "tall", "short"),
    "teen": Age(1.0, 0.98, 0.93, 0, "classic", "slim"),
    "elder": Age(0.98, 0.84, 0.94, 0.8, "gaunt", "bony", "bead", "bushy", "round", ("wrinkles",)),
}


# ----------------------------------------------------------------------------- bending what is already drawn
def bent(els: Iterable[Element], at: Bend, skip: Callable[[Element], bool] = lambda e: False) -> list[Element]:
    """The same elements with every point of their outlines taken by `at`. What has a place of its own (x, y) is moved whole."""
    out = list(els)
    for e in out:
        if skip(e):
            continue
        own = any(isinstance(v, (int, float)) and v for v in (e.x, e.y))
        if isinstance(e, Ellipse) or own:
            if all(isinstance(v, (int, float)) for v in (e.x, e.y)):
                e.x, e.y = at(e.x, e.y)
        elif isinstance(e, Path):
            e.d = bent_path(e.d, at)
        elif isinstance(e, Group):
            bent(e.children, at, skip)
            if isinstance(e.clip, Path):
                e.clip.d = bent_path(e.clip.d, at)
    return out


def bent_path(d: str, at: Bend) -> str:
    return write((k, tuple(at(x, y) for x, y in pts)) for k, pts in segments(d))


# ----------------------------------------------------------------------------- the eyes at rest, around their middle. s: 1 for the one on the right of the screen
def _line(id: str, d: str, c: str, w: float) -> Path:
    return Path(id, d=d, fill=None, stroke=c, stroke_width=w)


DARK = "#1c1416"


def _iris(c: str) -> str:
    """The colour of the eye, where it is seen: brown, if nobody said another."""
    return "#7b4a2c" if c == DARK else c


Look = Callable[[str, int, str, bool], list[Element]]
_flick = lambda i, s, c, x, y, dx, dy, w=5.0, n=0: _line(f"{i}_la{n or ''}", f"M{s * x} {y}L{s * (x + dx)} {y + dy}", c, w)
_lash = lambda i, s, c, woman, y=-11: [_flick(i, s, c, 2, y, 4, -9)] if woman else []
_wink = lambda i, s, c, woman, x, y: [_flick(i, s, c, x, y, 9, -4, 4.5), _flick(i, s, c, x + 1.5, y + 7, 9, 0, 4.5, 1)] if woman else []          # two short ones at the side: over a large eye, one on top frowns
# No white in any of them: a glint is a feeling (`shiny`, `awed`, `pleading` of irasuto.py), never how an eye is at rest.
# name: (the drawing, how large the eye is in the expressions that have another one)
EYES: dict[str, tuple[Look, float]] = {
    "dot": (lambda i, s, c, w: [Ellipse(f"{i}_d", rx=10, ry=13, fill=c), *_lash(i, s, c, w)], 1.0),
    "bead": (lambda i, s, c, w: [Ellipse(f"{i}_d", rx=7.5, ry=8.5, fill=c), *_lash(i, s, c, w, -7)], 0.84),
    "tall": (lambda i, s, c, w: [Ellipse(f"{i}_d", rx=10, ry=17, fill=c), *_wink(i, s, c, w, 8, -10)], 1.0),
    "round": (lambda i, s, c, w: [Ellipse(f"{i}_d", rx=12.5, ry=14, fill=c), *_wink(i, s, c, w, 10.5, -7)], 1.06),
    # a heavy upper line that ends in two lashes
    "lashes": (lambda i, s, c, w: [Ellipse(f"{i}_d", y=1, rx=11, ry=15, fill=c), _line(f"{i}_l", f"M{s * -15} -8C{s * -8} -19 {s * 9} -20 {s * 18} -7", DARK, 6.5), _flick(i, s, DARK, 11, -14, 9, -7, 5), _flick(i, s, DARK, 17, -8, 9, -3, 5, 1)], 1.04),
    # an eye with its colour, for who is remembered by it
    "iris": (lambda i, s, c, w: [Ellipse(f"{i}_d", y=2, rx=14, ry=15.5, fill=_iris(c)), Ellipse(f"{i}_p", y=2, rx=6.5, ry=7.5, fill=DARK), _line(f"{i}_l", f"M{s * -19} -7C{s * -9} -19 {s * 10} -19 {s * 20} -10", DARK, 7), *([_flick(i, s, DARK, 16, -13, 9, -8, 5.5)] if w else [])], 1.04),
    # like a cat: the outer corner is higher
    "almond": (lambda i, s, c, w: [Path(f"{i}_d", d=curve([(s * -14, 6, Q), (s * -3, -11), (s * 20, -12, Q), (s * 12, 8), (s * -2, 12)]), fill=c), *([_flick(i, s, c, 16, -10, 10, -7, 5.5)] if w else [])], 1.0),
    # the outer corner falls: sweet, or sleepy
    "droopy": (lambda i, s, c, w: [Ellipse(f"{i}_d", y=3, rx=10, ry=12.5, fill=c), _line(f"{i}_l", f"M{s * -14} -11C{s * -2} -16 {s * 12} -11 {s * 20} 1", c, 5.5), *([_flick(i, s, c, 19, 0, 8, 3, 5)] if w else [])], 1.0),
    # a straight lid that falls to the nose
    "sharp": (lambda i, s, c, w: [Path(f"{i}_d", d=f"M{s * -11} -2L{s * 12} -9C{s * 14} 4 {s * 8} 11 0 11C{s * -7} 11 {s * -11} 5 {s * -11} -2Z", fill=c), _line(f"{i}_l", f"M{s * -17} 0L{s * 18} -11", c, 6.5), *([_flick(i, s, c, 17, -11, 9, -5, 5)] if w else [])], 0.95),
    "narrow": (lambda i, s, c, w: [_line(f"{i}_d", f"M{s * -14} 3Q{s * 1} -4 {s * 15} -2", c, 9), *_lash(i, s, c, w, -5)], 0.92),
    "sleepy": (lambda i, s, c, w: [Path(f"{i}_d", d="M-10 -1H10C11 8 6 13 0 13C-6 13 -11 8 -10 -1Z", fill=c), _line(f"{i}_l", "M-17 -2Q0 -6 17 -2", c, 5.5), *_lash(i, s, c, w, -4)], 1.0),
    # shut by a smile that never leaves
    "smiling": (lambda i, s, c, w: [_line(f"{i}_d", "M-16 5C-11 -9 11 -9 16 5", c, 7), *_lash(i, s, c, w, -6)], 0.95),
}
# the brows, around their middle, from the nose (-) to the temple (+) of the right one: (outline, how much higher than the classic ones)
BROWS: dict[str, tuple[Callable[[int], str], float]] = {
    "thin": (lambda s: tube([(-s * 15, 1), (0, -3.5), (s * 16, 2)], (5.5, 6.5, 3.5)), 0.0),
    "flat": (lambda s: tube([(-s * 16, 1), (s * 1, -1), (s * 18, 0)], (8, 8, 5)), 0.0),
    "arched": (lambda s: tube([(-s * 15, 5), (s * 6, -7), (s * 20, 3)], (5, 6, 2.5)), -4.0),
    "short": (lambda s: tube([(-s * 7, 0), (s * 1, -2), (s * 8, 1)], (6.5, 7, 6)), -4.0),
    "tiny": (lambda s: tube([(-s * 5, 0), (0, -1.5), (s * 5, 0)], (5, 5.5, 5)), -8.0),
    "thick": (lambda s: tube([(-s * 19, 3), (s * 0, -3), (s * 21, 0)], (13, 14.5, 9)), -3.0),
    "bushy": (lambda s: curve([(-s * 19, 6, Q), (-s * 21, -4), (-s * 12, -7), (-s * 8, -12, Q), (-s * 1, -8), (s * 6, -12, Q), (s * 12, -6), (s * 24, -5, Q), (s * 21, 3), (s * 26, 11, Q), (s * 10, 5), (-s * 6, 5)]), -3.0),
    "none": (lambda s: "M0 0Z", 0.0),
}


# ----------------------------------------------------------------------------- the nose, between the eyes and the mouth, at y 32
def _bulb(i: str, skin: str, line: Any, w: float, h: float) -> list[Element]:
    flesh = colour.mix(skin, "#e8705a", 0.26)
    return [Path(f"{i}_n", d=curve([(0, 22), (w * 0.62, 25), (w, 34), (w * 0.62, 41), (0, h + 32), (-w * 0.62, 41), (-w, 34), (-w * 0.62, 25)]), fill=flesh), _line(f"{i}_nl", f"M{-w:.1f} 36Q{-w * 0.7:.1f} {h + 31:.1f} 0 {h + 32:.1f}Q{w * 0.7:.1f} {h + 31:.1f} {w:.1f} 36", line, 4)]


NOSES: dict[str, Callable[[str, str, Any], list[Element]] | None] = {
    "dot": None, "triangle": None,                                             # the two of always are drawn in irasuto.py
    "button": lambda i, skin, line: [_line(f"{i}_n", "M-7 30Q0 38 7 30", line, 5)],
    "long": lambda i, skin, line: [_line(f"{i}_n", "M-5 13C-5 22 -11 28 -9 34C-7 39.5 7 39.5 9 34C11 28 5 22 5 13", line, 4.5)],          # from the front, the same on both sides
    "round": lambda i, skin, line: _bulb(i, skin, line, 13, 11),
    "big": lambda i, skin, line: _bulb(i, skin, line, 20, 14),
}
LONG_ASIDE = "M1 13C4 21 13 29 11 34C9 39 0 39 -5 36"                         # in three quarters, for who looks to the right: the point goes ahead, to where the face looks, and the wing is behind
MARKS = ("wrinkles", "smile_lines", "bags", "jowls", "stubble", "freckles", "mole", "scar", "shine")


def marks(i: str, who: Sequence[str], skin: str, line: Any, gap: float, mouth: float) -> list[Element]:
    """What the years and the life leave on a face, in the px of the features. The jowls and the stubble are of the skull: `on_skull`."""
    out: list[Element] = []
    soft_ = colour.mix(skin, "#8a4a3a", 0.42)
    for s in (-1, 1):
        n = s + 1
        if "wrinkles" in who:
            out += [_line(f"{i}_wa{n}", f"M{s * (gap + 22)} -4L{s * (gap + 33)} -9M{s * (gap + 22)} 4L{s * (gap + 34)} 5", line, 3.6), _line(f"{i}_wb{n}", f"M{s * gap - 15} 21Q{s * gap} 29 {s * gap + 15} 21", line, 3.8)]
        if "bags" in who and "wrinkles" not in who:
            out.append(_line(f"{i}_wb{n}", f"M{s * gap - 15} 20Q{s * gap} 29 {s * gap + 15} 20", soft_, 4))
        if {"wrinkles", "smile_lines"} & set(who):
            out.append(_line(f"{i}_wc{n}", f"M{s * 25} {mouth - 24}Q{s * 38} {mouth - 14} {s * 35} {mouth + 4}", line, 4.2))
        if "freckles" in who:
            out += [Ellipse(f"{i}_fr{n}{k}", x=s * (gap + dx), y=32 + dy, rx=3, fill=soft_) for k, (dx, dy) in enumerate(((-10, 0), (2, -5), (14, 1), (-3, 9), (9, 11)))]
    if "wrinkles" in who:
        out += [_line(f"{i}_wd0", "M-30 -66Q0 -73 30 -66", line, 4), _line(f"{i}_wd1", "M-20 -80Q0 -86 20 -80", line, 4)]
    if "mole" in who:
        out.append(Ellipse(f"{i}_mo", x=25, y=mouth + 8, rx=3.6, fill="#5a3630"))
    if "scar" in who:
        out.append(_line(f"{i}_sc", f"M{gap + 24} 8L{gap + 8} 46M{gap + 8} 20L{gap + 22} 27M{gap + 4} 32L{gap + 17} 39", colour.mix(skin, "#a5553f", 0.6), 4.4))
    return out


def on_skull(i: str, who: Sequence[str], face: Head, skin: str, line: Any, turn: float = 0.0, down: float = 0.0) -> list[Element]:
    """The marks that belong to the head and not to the features: they stay inside its outline."""
    out: list[Element] = []
    at, k = head_bend(face, True), turn * 14
    if "stubble" in who:
        back = 14 if turn >= 1 else -84 if turn > 0.45 else -140               # from the side, the hair behind the ear has none
        edge = lambda y, x: curve([(back, y - 20, Q), (40, y - 8), (104, y - 20), (140, y - 46, Q), (140, 140, Q), (back, 140, Q)]) if back > -140 else curve([(-140, y - 46, Q), (-104, y - 20), (-x, y - 4), (0, y - 12), (x, y - 4), (104, y - 20), (140, y - 46, Q), (140, 140, Q), (-140, 140, Q)])          # two tones: no hard edge
        out.append(Group(f"{i}_stubble", clip=Path(f"{i}_stubblec", d=skull(face)), children=[Path(f"{i}_stub{n}", x=k, d=edge(y + down, x), fill=colour.mix(skin, "#5d6470", grey)) for n, (y, x, grey) in enumerate(((50, 58, 0.08), (63, 50, 0.16)))]))
    if "jowls" in who:                                                         # the fold under the mouth, and what hangs at each side
        c = face.chin
        w = at(46, 117)[0]
        out += [_line(f"{i}_jw", f"M{-w * 0.62 + k:.1f} {c - 13:.1f}Q{k:.1f} {c - 1:.1f} {w * 0.62 + k:.1f} {c - 13:.1f}", line, 4.5)]
    if "shine" in who:                                                         # of a bald head
        x, y = at(-52, -112)
        out.append(Path(f"{i}_shine", d=tube([(x - 14, y + 20), (x - 2, y + 2), (x + 20, y - 10)], (10, 13, 9)), fill=colour.light(skin, 0.6)))
    return out


# ----------------------------------------------------------------------------- who somebody is when nobody says it: `Irasuto(..., vary=True)`
SOME: dict[str, dict[str, tuple[str, ...]]] = {
    "woman": {"face": ("oval", "heart", "heart", "round", "classic"), "figure": ("feminine", "feminine", "feminine", "curvy", "slim"), "eyes": ("lashes", "iris", "round", "droopy", "tall", "dot"), "brows": ("thin", "arched", "flat"), "nose": ("dot", "dot", "button")},
    "man": {"face": ("classic", "square", "slim", "round", "oval"), "figure": ("classic", "classic", "slim", "sturdy"), "eyes": ("dot", "bead", "narrow", "droopy", "sharp", "sleepy"), "brows": ("thin", "flat", "thick"), "nose": ("dot", "button", "long", "round")},
    "child": {"face": ("kid", "kid", "round"), "eyes": ("tall", "round", "dot", "droopy"), "brows": ("short", "thin"), "nose": ("dot", "button")},
    "elder": {"face": ("gaunt", "oval", "round", "square"), "figure": ("bony", "stout"), "eyes": ("bead", "smiling", "narrow", "droopy"), "brows": ("bushy", "thin"), "nose": ("round", "long", "button")},
}

__all__ = ["AGES", "BROWS", "EYES", "FACES", "FIGURES", "FOR_KIDS", "HEMS", "MARKS", "NOSES", "SOME", "Age", "Figure", "Head", "bent", "bent_path", "body_bend", "head_bend", "marks", "on_skull", "skull"]
