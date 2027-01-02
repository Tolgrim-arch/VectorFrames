"""The wardrobe of `irasuto.py`: what tells a trade or a taste at first sight. Hats, gear over the clothes, patterns, emblems and shoes.

    Irasuto("doc", top="coat", top_color="#ffffff", extras=("stethoscope", "mask"), shoes="sneakers")
    Irasuto("leo", top="tee", pattern="stripes", emblem="bolt", extras=("cap", "glasses"), colors={"cap": "#3f7fc4"})      # each extra may have its own colour

Everything is drawn here for the four views. A new hat: a row of HATS. A new pattern: a branch of `printed`. The sheet: `python styles/vector-irasutoya/images.py wardrobe`.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import replace
from typing import TYPE_CHECKING

from vectorframes import colour
from vectorframes.drawing import curve, place, soft
from vectorframes.elements import Element, Ellipse, Group, Path, Text
from vectorframes.gait import Fn
from vectorframes.irasuto_figures import Head

if TYPE_CHECKING:
    from vectorframes.irasuto import Irasuto

Q = "corner"
FONT = "'Rounded Mplus 1c', 'M PLUS Rounded 1c', Nunito, 'Arial Rounded MT Bold', Inter, sans-serif"
GREY = "#b9b4b0"                                                               # the contour of white things
PATTERNS = ("none", "stripes", "pinstripes", "dots", "checks", "stars")
SHOES = ("plain", "sneakers", "boots")


def _star(r: float, inner: float = 0.45) -> str:
    return soft([(r * k * math.sin(a), -r * k * math.cos(a)) for n in range(10) for k, a in ((1 if n % 2 == 0 else inner, n * math.pi / 5),)], r * 0.06)


EMBLEMS: dict[str, str] = {                                                    # around (0, 0), some 50 px wide
    "star": _star(30), "heart": "M0 26C-40 -2 -30 -28 -12 -26C-4 -25 0 -18 0 -14C0 -18 4 -25 12 -26C30 -28 40 -2 0 26Z",
    "bolt": soft([(8, -32), (-20, 6), (-3, 6), (-9, 32), (20, -8), (3, -8)], 2),
    "code": "M-15 -19L-33 0L-15 19L-10 13L-22 0L-10 -13ZM15 -19L33 0L15 19L10 13L22 0L10 -13ZM4 -23L10 -21L-4 23L-10 21Z",
}
# the colour of each extra if neither `colors` nor anything else says it: what is not here takes the accent
OWN = {"chef_hat": "#ffffff", "police_cap": "#34465e", "hard_hat": "#f6c544", "fire_helmet": "#d9443a", "grad_cap": "#3a3640", "straw_hat": "#efcf86", "mask": "#cfe6ee", "stethoscope": "#4d5a66", "badge": "#5f94c4", "vest": "#f28a3c", "headset": "#4a4a58"}


# ----------------------------------------------------------------------------- patterns
def printed(id: str, kind: str, base: str, other: str | None, x: float, y0: float, y1: float) -> list[Element]:
    """A pattern from -x to x and from y0 to y1, to be cut with a garment."""
    if kind == "none":
        return []
    c = other or (colour.shadow(base, 0.32) if colour.lch(base)[0] > 0.7 else colour.light(base, 0.55))
    down = [y0 + 38 * n for n in range(math.ceil((y1 - y0) / 38))]
    across = [34 * n for n in range(-math.ceil(x / 34), math.ceil(x / 34) + 1)]
    bar = lambda a, b, u, v: f"M{a:g} {b:g}H{u:g}V{v:g}H{a:g}Z"
    if kind == "stripes":
        return [Path(f"{id}_pr0", d="".join(bar(-x, y + 11, x, y + 28) for y in down), fill=c)]
    if kind == "pinstripes":
        return [Path(f"{id}_pr0", d="".join(bar(a / 2 - 1.5, y0, a / 2 + 1.5, y1) for a in across), fill=c)]
    if kind == "checks":                                                       # where two bands cross, it is darker
        return [Path(f"{id}_pr0", d="".join(bar(-x, y + 9, x, y + 27) for y in down), fill=c + "90"), Path(f"{id}_pr1", d="".join(bar(a - 8, y0, a + 8, y1) for a in across), fill=c + "90")]
    one = curve([(0, -7), (7, 0), (0, 7), (-7, 0)], ease=1.05) if kind == "dots" else _star(11)
    return [Path(f"{id}_pr0", d="".join(place(one, a + 17 * (n % 2), y + 19) for n, y in enumerate(down) for a in across), fill=c)]


# ----------------------------------------------------------------------------- hats, around the middle of the eyes of the classic head
def _white(who: Irasuto, name: str, d: str, c: str) -> list[Element]:
    return [*([Path(f"{who.id}_{name}w", d=d, fill=GREY, stroke=GREY, stroke_width=7)] if colour.lch(c)[0] > 0.93 else []), who._p(name, d, c)]


def _visor(view: str, fx: float) -> str:
    if view == "profile":
        return curve([(52, -92, Q), (120, -86), (172, -62, Q), (150, -48), (92, -54), (54, -62, Q)])
    return place(curve([(-86, -84, Q), (0, -94), (86, -84, Q), (100, -50), (60, -40), (0, -46), (-60, -40), (-100, -50)]), fx * 1.3, 0)


def _dome(top: float = -200) -> str:
    return curve([(-126, -66, Q), (-120, -130), (-66, top + 12), (0, top), (66, top + 12), (120, -130), (126, -66, Q)])


def _chef(who: Irasuto, view: str, fx: float, c: str) -> list[Element]:
    puff = curve([(-112, -120, Q), (-152, -172), (-122, -224), (-62, -232), (0, -262), (62, -232), (122, -224), (152, -172), (112, -120, Q)])
    return [*_white(who, "ht0", puff, c), *[who._line(f"htl{k + 1}", f"M{k * 42} -134Q{k * 50} -164 {k * 42} -192", colour.shadow(c, 0.22), 4.5) for k in (-1, 0, 1)], *_white(who, "ht1", soft([(-119, -134), (119, -134), (124, -70), (-124, -70)], 12), c)]


def _police(who: Irasuto, view: str, fx: float, c: str) -> list[Element]:
    top = curve([(-122, -104, Q), (-154, -158), (-92, -198), (0, -210), (92, -198), (154, -158), (122, -104, Q)])
    badge = [who._p("htb", place(_star(23), 84 if view == "profile" else fx * 1.3, -148), "#f6c544")] if view != "back" else []
    return [who._p("ht0", top, c), who._p("ht1", soft([(-124, -116), (124, -116), (127, -68), (-127, -68)], 10), colour.shadow(c, 0.5)), *([who._p("ht2", _visor(view, fx), colour.shadow(c, 0.85))] if view != "back" else []), *badge]


def _hard(who: Irasuto, view: str, fx: float, c: str) -> list[Element]:
    line = colour.shadow(c, 0.3)
    ridge = {"profile": ["M-88 -150Q-10 -214 84 -152"], "back": ["M0 -198V-76"]}.get(view, [f"M{fx * 0.7 + k * 26:g} -{196 - abs(k) * 5}Q{fx + k * 36:g} -140 {fx + k * 34:g} -80" for k in (-1, 1)])
    brim = soft([(-134, -82), (172 if view == "profile" else 138, -82), (176 if view == "profile" else 142, -60), (-138, -60)], 11)
    return [*_white(who, "ht0", _dome(-206), c), *[who._line(f"htl{n}", d, line, 6) for n, d in enumerate(ridge)], who._p("ht1", brim, line)]


def _fire(who: Irasuto, view: str, fx: float, c: str) -> list[Element]:
    shield = [who._p("htb", place(curve([(0, -34, Q), (30, -24, Q), (27, 14), (0, 36, Q), (-27, 14), (-30, -24, Q)]), fx * 1.3, -128), "#f6c544")] if view in ("front", "quarter") else []
    return [*_hard(who, view, fx, c)[:1], who._line("htl0", "M-112 -112Q0 -136 112 -112", colour.light(c, 0.5), 9), *_hard(who, view, fx, c)[-1:], *shield]


def _grad(who: Irasuto, view: str, fx: float, c: str) -> list[Element]:
    gold, side = "#f0b93a", -1 if view == "back" else 1
    return [who._p("ht1", soft([(-112, -150), (112, -150), (125, -68), (-125, -68)], 14), colour.shadow(c, 0.3)), who._p("ht0", soft([(0, -232), (188, -180), (0, -128), (-188, -180)], 8), c),
            who._line("htl0", f"M0 -182L{side * 132} -170V-112", gold, 6), who._p("htb", soft([(side * 132 - 9, -114), (side * 132 + 9, -114), (side * 132 + 13, -66), (side * 132 - 13, -66)], 4), gold)]


def _straw(who: Irasuto, view: str, fx: float, c: str) -> list[Element]:
    band = who.colors.get("ribbon", "#c65b4f")
    return [who._p("ht1", curve([(-196, -78), (-120, -108), (0, -114), (120, -108), (196, -78), (110, -52), (0, -46), (-110, -52)]), c), who._line("htl1", "M-176 -76Q0 -40 176 -76", colour.shadow(c, 0.22), 4.5),
            who._p("ht0", curve([(-112, -88, Q), (-106, -160), (-60, -196), (0, -200), (60, -196), (106, -160), (112, -88, Q), (0, -74)]), c), who._p("htb", curve([(-112, -118, Q), (0, -104), (112, -118, Q), (112, -88, Q), (0, -74), (-112, -88, Q)]), band)]


def _hood(who: Irasuto, view: str, fx: float, c: str) -> list[Element]:
    """Up, over the hair: the face looks out of it."""
    edge = colour.shadow(c, 0.45)
    outer = curve([(-96, 128, Q), (-142, 70), (-150, -30), (-118, -132), (-54, -180), (8, -192), (70, -176), (124, -126), (150, -30), (142, 70), (96, 128, Q)])
    if view == "back":
        return [who._p("ht0", place(outer, 0, 0, sx=1.06, sy=1), c), who._line("htl0", "M0 -186V112", edge, 4.5)]
    hole = {"profile": curve([(190, -128, Q), (70, -128), (22, -78), (14, 10), (34, 92), (80, 140, Q), (190, 150, Q)])}.get(view) or place(curve([(0, -126), (78, -100), (112, -24), (102, 62), (58, 116), (0, 130), (-58, 116), (-102, 62), (-112, -24), (-78, -100)]), fx * 0.7, 0)
    if view == "profile":
        outer = curve([(40, 128, Q), (-70, 128), (-138, 70), (-148, -30), (-116, -132), (-50, -180), (14, -188), (78, -166, Q), (62, -110, Q), (26, -70), (16, 10), (34, 90)])
        return [who._p("ht0", outer, c), who._line("htl0", "M72 -160Q16 -90 14 10Q16 80 38 122", edge, 9)]
    return [Path(f"{who.id}_ht0", d=outer + hole, fill=c, rule="evenodd"), who._line("htl0", hole, edge, 9)]


HATS: dict[str, Callable[[Irasuto, str, float, str], list[Element]]] = {"chef_hat": _chef, "police_cap": _police, "hard_hat": _hard, "fire_helmet": _fire, "grad_cap": _grad, "straw_hat": _straw, "hood": _hood}
COVERS = {"cap", "beanie", *HATS}                                              # under these no hair stands up
GEAR = ("goatee", "headset", "mask", "stethoscope", "badge", "vest")
MORE = (*HATS, *GEAR)


def headgear(who: Irasuto, view: str, fx: float) -> list[Element]:
    """The hats of this person, from the side that is drawn."""
    return [e for name, draw in HATS.items() if name in who.extras for e in draw(who, view, fx, who.tint(name))]


def mic(who: Irasuto, view: str, ear: tuple[float, float]) -> list[Element]:
    """The arm of a headset, from the ear to the mouth."""
    c = colour.shadow(who.tint("headset"), 0.4)
    x0, y0, x1, y1 = {"profile": (ear[0], ear[1] + 30, 92, 92), "quarter": (ear[0], ear[1] + 30, -28, 98)}.get(view, (-130, 56, -58, 98))
    return [who._line("hm0", f"M{x0:g} {y0:g}Q{x0 + 6:g} {y1 + 6:g} {x1:g} {y1:g}", c, 7), Ellipse(f"{who.id}_hm1", x=x1, y=y1, rx=13, ry=10, fill=c)]


def mask(who: Irasuto, i: str) -> list[Element]:
    """Over the nose and the mouth, in the px of the features."""
    c = who.tint("mask")
    w, line = 66 * who.head_shape.w[3], colour.shadow(c, 0.3)
    d = curve([(0, 24), (w * 0.72, 32, Q), (w, 52), (w * 0.72, 88, Q), (0, 100), (-w * 0.72, 88, Q), (-w, 52), (-w * 0.72, 32, Q)])
    return [Group(f"{i}_msk", children=[who._line("mk1", f"M{-w * 0.7:g} 36L{-w - 46:g} 14M{w * 0.7:g} 36L{w + 46:g} 14", line, 4), Path(f"{i}_mk0", d=d, fill=c, stroke=line, stroke_width=4), who._line("mk2", f"M{-w * 0.6:g} 54Q0 48 {w * 0.6:g} 54M{-w * 0.6:g} 70Q0 72 {w * 0.6:g} 70", line, 3.5)])]


# ----------------------------------------------------------------------------- over the clothes, around the waist, for the classic trunk
def vest(who: Irasuto, low: float, behind: bool = False) -> list[Element]:
    """A safety vest, cut by the outline of the chest: two fronts, or the whole back, with bands that shine."""
    c, shine = who.tint("vest"), "#fff6c8"
    sides = [f"M-210 -230H210V{low + 30}H-210Z"] if behind else [f"M{k * 210} -230H{k * 26}L{k * 14} -130V{low + 30}H{k * 210}Z" for k in (-1, 1)]
    bands = [f"M-210 {y}H210V{y + 15}H-210Z" if behind else f"M{k * 210} {y}H{k * 14}V{y + 15}H{k * 210}Z" for k in ((1,) if behind else (-1, 1)) for y in (-104, -58)]
    return [*[who._p(f"vs{n}", d, c) for n, d in enumerate(sides)], who._p("vsb", "".join(bands), shine)]


def gear(who: Irasuto) -> list[Element]:
    """What hangs from the neck."""
    out: list[Element] = []
    if "badge" in who.extras:
        c = who.tint("badge")
        out += [who._line("bd0", "M-30 -206L0 -112L30 -206", c, 6), Path(f"{who.id}_bd1", d=soft([(-19, -114), (19, -114), (19, -62), (-19, -62)], 5), fill="#ffffff", stroke=GREY, stroke_width=3.5), who._p("bd2", "M-11 -104H11V-86H-11Z", c), who._line("bd3", "M-10 -77H10", GREY, 4)]
    if "stethoscope" in who.extras:
        c = who.tint("stethoscope")
        out += [who._line("stt", "M-40 -204Q-44 -128 -4 -122Q42 -126 40 -204M-4 -122Q-2 -92 24 -84", c, 7.5), Ellipse(f"{who.id}_std", x=32, y=-76, rx=14, ry=14, fill="#dfe5ea", stroke=c, stroke_width=6)]
    return out


def emblem(who: Irasuto, wide: float) -> list[Element]:
    """A drawing, or a short word, on the chest."""
    if not who.emblem:
        return []
    c = who.colors.get("emblem") or ("#ffffff" if colour.lch(who.top_color)[0] < 0.78 else who.accent)
    k = max(0.85, min(1.5, wide / 57))
    if who.emblem not in EMBLEMS:
        size = min(40.0, 1.5 * wide / max(1, len(who.emblem)) * 1.15)
        return [Text(f"{who.id}_emb", text=who.emblem, x=0, y=-96, size=size, weight=900, family=FONT, fill=c)]
    return [who._p("emb", place(EMBLEMS[who.emblem], 0, -100, sx=-k if who._mirrored else k, sy=k), c)]


def legible(who: Irasuto, els: list[Element]) -> list[Element]:
    """Who looks to the left is drawn in a mirror: a word on the chest is turned back."""
    return [Group(f"{e.id}_g", x=e.x, scale_x=-1, children=[replace(e, x=0)]) if who._mirrored and isinstance(e, Text) else e for e in els]


# ----------------------------------------------------------------------------- what only one person has: `drawn=`
WHERE = ("head", "behind", "chest")


def own(who: Irasuto, where: str, view: str, fx: float = 0.0) -> list[Element]:
    """The pieces of `drawn`, {"d", "fill", "where", "stroke", "width", "views"}: a lock, a hat, a logo that the tables do not have. Around the middle of the eyes of the classic head, or around the waist (chest).
    Drawn for the front; `views` has the outline for another side ("profile", "back", "quarter"), and without it the front one is moved or narrowed."""
    out: list[Element] = []
    for n, piece in enumerate(who.drawn):
        if piece.get("where", "head") != where:
            continue
        d = piece.get("views", {}).get(view)
        if d is None:
            if view == "back" and where != "behind":
                continue
            d = place(piece["d"], 22, 0, sx=0.62, sy=1) if view == "profile" and where != "chest" else place(piece["d"], fx * 0.6, 0) if view == "quarter" and where == "head" else piece["d"]
        line = {"stroke": piece["stroke"], "stroke_width": piece.get("width", 5)} if piece.get("stroke") else {}
        out.append(Path(f"{who.id}_own{n}", d=d, fill=piece.get("fill"), **line))
    return out


# ----------------------------------------------------------------------------- somebody whose face nobody knows
def unknown_tone(c: str) -> str:
    """Any colour in the dull blue of who is not known: only its light is left."""
    alpha, base = c[7:9] if len(c) == 9 else "", c[:7]
    return colour.from_lch(0.34 + 0.5 * colour.lch(base)[0], 0.042, 250) + alpha


def unknown_all(figure: Element, skip: set[str]) -> None:
    """Paint a whole figure in those tones, but not the things in its hands."""
    if figure.id in skip or figure.id.endswith("_ask"):
        return
    for k in ("fill", "stroke"):
        v = getattr(figure, k, None)
        if isinstance(v, str) and v.startswith("#"):
            setattr(figure, k, unknown_tone(v))
    for e in getattr(figure, "children", ()):
        unknown_all(e, skip)


def question(who: Irasuto, view: str, fx: float, i: str) -> list[Element]:
    """The sign that is there instead of a face; it beats while they talk."""
    if view == "back":
        return []
    x, narrow = {"profile": (58, 0.6), "quarter": (fx, 0.9)}.get(view, (fx, 1.0))
    talks = lambda t: any(a <= t < b for a, b in who.speech)
    size = Fn(lambda t: 1 + 0.09 * abs(math.sin(t * 9)) * talks(t)) if who.speech else 1.0
    sign = curve([(-46, -36, Q), (-44, -66), (0, -92), (46, -62), (40, -18), (12, 8), (11, 28, Q), (-14, 28, Q), (-13, -4), (12, -28), (18, -50), (0, -64), (-18, -52), (-20, -36, Q)]) + place(curve([(0, -16), (16, 0), (0, 16), (-16, 0)], ease=1.05), 0, 58)
    return [Group(f"{i}_ask", x=x, y=14, scale_x=narrow * (-1 if who._mirrored else 1), scale_y=size, children=[who._p("what", sign, "#edf3f9")])]


# ----------------------------------------------------------------------------- how far one trait goes: a caricature
TRAITS = ("eyes", "gap", "brows", "nose", "mouth", "forehead", "cheeks", "jaw", "chin", "long")


def exaggerated(head: Head, more: dict[str, float]) -> Head:
    """The same skull with what is said taken further: 1 is as it was."""
    g = lambda k: more.get(k, 1.0)
    w = (*head.w[:3], head.w[3] * g("cheeks"), head.w[4] * g("jaw"), head.w[5] * g("chin"))
    return replace(head, w=w, top=head.top * g("forehead"), chin=head.chin * g("long"), gap=head.gap * g("gap"))


# ----------------------------------------------------------------------------- shoes, around the ankle
def shoes(who: Irasuto, n: int, point: int, c: str) -> list[Element]:
    """Sneakers, with their white sole, or the foot of a boot."""
    top, sole = [(-22, -4), (-23, 14, Q), (38, 14, Q), (35, 2), (16, -8), (-6, -12)], [(-25, 10), (40, 10), (41, 22), (-25, 22)]
    put = lambda d: place(d, 0, 0, sx=point, sy=1)
    if who.shoes == "sneakers":
        return [who._p(f"ft{n}", put(curve(top)), c), Path(f"{who.id}_so{n}", d=put(soft(sole, 5)), fill="#ffffff", stroke=GREY, stroke_width=3), who._line(f"la{n}", put("M6 -9L2 0M15 -6L11 3"), "#ffffff", 4)]
    return [who._p(f"ft{n}", put(curve([(-25, -10), (-25, 14, Q), (40, 14, Q), (37, 0), (20, -10)])), c), who._p(f"so{n}", put(soft(sole, 3)), colour.shadow(c, 0.5))]


__all__ = ["COVERS", "EMBLEMS", "GEAR", "HATS", "MORE", "OWN", "PATTERNS", "SHOES", "TRAITS", "WHERE", "emblem", "exaggerated", "gear", "headgear", "legible", "mask", "mic", "own", "printed", "question", "shoes", "unknown_all", "unknown_tone", "vest"]
