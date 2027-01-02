"""The people of `irasuto.py` seen from other sides: three quarters, in profile and from behind.

    leo.facing("left")                                     # three quarters to the left, from the beginning
    ana.facing("profile_right", at=1.2).facing("back", at=3)
    boss.facing(leo, profile=True, mutual=True)            # two people who argue look at each other
    ana.talk(1, 3, to=leo)                                 # who talks to somebody turns to them, and is looked at

A person is drawn in every view with the same pieces: heads, cuts, clothes and bodies are written once, for the front, and here are the maps that take their points to each view.
Everything is made for who looks to the RIGHT; who looks to the left is the same drawing in a mirror, and what they hold is turned back so that it can be read.
Rules of the user: the ears are behind the face and never cover a cheek; the eyes have no white glint.
"""

from __future__ import annotations

import math
import re
import unicodedata
from collections.abc import Callable, Sequence
from dataclasses import replace
from itertools import pairwise
from typing import TYPE_CHECKING, Any

from vectorframes import colour
from vectorframes import irasuto_wardrobe as wardrobe
from vectorframes.drawing import curve, place, soft, tube
from vectorframes.elements import Element, Group, Path
from vectorframes.faces import scaled, total
from vectorframes.gait import Gait
from vectorframes.irasuto_figures import LONG_ASIDE, _between, bent, bent_path, head_bend

if TYPE_CHECKING:
    from vectorframes.irasuto import Irasuto

Q = "corner"
# name: (what is drawn, whether it is seen in a mirror)
VIEWS: dict[str, tuple[str, bool]] = {"front": ("front", False), "right": ("quarter", False), "left": ("quarter", True), "profile_right": ("profile", False), "profile_left": ("profile", True), "back": ("back", False)}
_SAID = {
    "left": "left izquierda izquierdo izq", "right": "right derecha derecho der", "profile": "profile perfil side sideways lado lateral",
    "back": "back backwards behind espalda espaldas away rear atras detras", "front": "front frontal frente camera camara us viewer forward forwards adelante",
    "": "quarter quarters three 3/4 3 4 tres cuarto cuartos view vista de del la el a al hacia to the from of en facing mirando looking",
}


def view_of(said: str, now: str = "front") -> str:
    """The name of a view for the words that people use: "de espaldas", "perfil izquierdo", "side", "3/4". Without a side, the one to which they already look, or the right."""
    if said in VIEWS:
        return said
    words = re.findall(r"3/4|[a-z0-9]+", "".join(c for c in unicodedata.normalize("NFD", said.lower().replace("_", " ")) if not unicodedata.combining(c)))
    means = {k for w in words for k, v in _SAID.items() if w in v.split()}
    if words and all(any(w in v.split() for v in _SAID.values()) for w in words) and not {"left", "right"} <= means:
        side = "left" if "left" in means else "right" if "right" in means else "left" if now.endswith("left") else "right"
        kind = [k for k in ("back", "front", "profile") if k in means]
        if len(kind) == 1:
            return f"profile_{side}" if kind == ["profile"] else kind[0]
        if not kind and (means & {"left", "right"} or {"3/4", "quarter", "quarters", "cuartos"} & set(words)):
            return side
    raise ValueError(f"no view {said!r}: use {', '.join(VIEWS)}, or give who they look at")


def x_of(thing: Any) -> Callable[[float], float]:
    """Where somebody or something is at each second: a person who walks, an animal, an element, a point or an x."""
    if isinstance(thing, (tuple, list)):
        thing = thing[0]
    if isinstance(thing, (int, float)):
        return lambda t: float(thing)
    if not hasattr(thing, "x"):
        raise TypeError(f"facing() takes a side, somebody, something with an x, or an x of the scene, not {type(thing).__name__}")
    base = thing.x if hasattr(thing.x, "value") else None
    still = 0.0 if base else float(thing.x)
    if trips := [*getattr(thing, "trips", ()), *getattr(thing, "leaps", ()), *getattr(thing, "flights", ())]:
        gone = lambda t: sum(m.get("go", 0.0) * min(1.0, max(0.0, (t - m["at"]) / max(1e-6, m["until"] - m["at"]))) for m in trips if not m.get("spot"))
    elif any(m.kind == "walk" for m in getattr(thing, "moves", ())):
        gone = lambda t: sum(m.v["go"] * Gait._gone(m, t) for m in thing.moves if m.kind == "walk" and not m.v["spot"])
    else:
        gone = lambda t: 0.0
    return lambda t: (base.value(t) if base else still) + gone(t)


def follow(who: Irasuto, target: Any, profile: bool, start: float, end: float, first: str) -> list[tuple[float, str]]:
    """The views of who looks at somebody that moves: they turn when the other one goes past. While they walk they look ahead, and after it to the other one again."""
    mine, other = x_of(who), x_of(target)
    walks = [(m.at, m.until, m.side) for m in who.moves if m.kind == "walk"]
    moved = [m.until for m in (*who.moves, *getattr(target, "moves", ())) if m.kind == "walk"] + [m["until"] for k in ("trips", "leaps", "flights") for m in getattr(target, k, ())]
    last = max([who._span if any(hasattr(p.x, "value") for p in (who, target) if hasattr(p, "x")) else 0.0, *(u + 0.2 for u in moved if u < 1e6)])
    way, rows = 0, []
    for n in range(max(0, int((min(end, last) - start) * 10)) + 1):
        t = start + n / 10
        if t >= end:
            break
        ahead = next((side for a, b, side in walks if a <= t < b), 0)
        gap = other(t) - mine(t)
        new = ahead or (way if way and abs(gap) < 20 else 1 if gap >= 0 else -1)
        if new != way:
            way = new
            rows.append((t, ("profile_" if profile else "") + ("right" if way > 0 else "left")))
    return rows or [(start, first)]


FX = {"front": 0.0, "quarter": 34.0, "profile": 0.0, "back": 0.0}              # how far the middle of the face goes
EYE, LIPS, EAR = 66.0, 92.0, {"quarter": (-99.0, 28.0), "profile": (-28.0, 30.0)}
BUSTS = {"feminine": 9.0, "curvy": 15.0, "pregnant": 9.0, "stout": 9.0}

# the head without its hair: the face, whose edge covers the root of the ear, and what is behind the ear
_FACE: dict[str, list[tuple]] = {
    "quarter": [(8, -152), (74, -134), (109, -84), (117, -34), (114, -6), (121, 34), (112, 76), (82, 107), (40, 121), (-14, 114), (-60, 90), (-85, 50), (-88, 4), (-94, -60), (-62, -130)],
    "profile": [(16, -152), (70, -132), (104, -86), (114, -40), (110, -10), (113, 8), (122, 27), (113, 40), (114, 62), (110, 88), (92, 111), (52, 120), (8, 112), (-20, 84), (-28, 40), (-26, 0), (-34, -60), (-28, -136)],
}
_NOSE = {"dot": 0.0, "triangle": 0.0, "button": 3.0, "long": 13.0, "round": 9.0, "big": 17.0}
_CRANIUM: dict[str, list[tuple]] = {
    "quarter": [(20, -150), (-68, -138), (-115, -84), (-125, -16), (-118, 38), (-94, 82), (-50, 104), (10, 100), (40, 0)],
    "profile": [(20, -152), (-66, -142), (-114, -90), (-127, -20), (-119, 36), (-96, 78), (-58, 101), (-14, 104), (20, 70), (20, -20)],
}
_FRONT = [(-153.0, 16.0), (-134.0, 68.0), (-112.0, 90.0), (-86.0, 105.0), (-60.0, 112.0), (-36.0, 113.0), (30.0, 113.0)]          # where the forehead of the profile is at each height

_TEMPLE = [(-146.0, 42.0), (-136.0, 54.0), (-112.0, 86.0), (-84.0, 106.0), (-60.0, 110.0)]          # how far the edge of the hair may go on the far side at each height: past it, a high forehead left a hole


def shape(who: Irasuto) -> Any:
    """The proportions of this head in this view: a wide jaw is not a long one."""
    k = {"quarter": 0.85, "profile": 0.45}.get(who._view, 1.0)
    return replace(who.head_shape, w=tuple(1 + (v - 1) * k for v in who.head_shape.w)) if k != 1 else who.head_shape


def _own(who: Irasuto, d: str) -> str:
    return d if who.face_name == "classic" else bent_path(d, head_bend(shape(who), True))


def face(who: Irasuto) -> str:
    pts = list(_FACE[who._view])
    if who._view == "profile":
        out = _NOSE[who.nose]
        pts = [(x + out * {8: 0.25, 27: 1.0, 40: 0.15}.get(y, 0.0), y + out * (0.25 if y == 27 else 0)) for x, y in pts]
    return _own(who, curve(pts))


def cranium(who: Irasuto, back: bool = False) -> str:
    """back: written in the other direction, that of the face: two outlines of one path that go opposite ways leave a hole where they cross."""
    pts = _CRANIUM[who._view]
    return _own(who, curve(pts[::-1] if back else pts))


def ear(who: Irasuto) -> tuple[float, float]:
    x, y = EAR[who._view]
    return head_bend(shape(who))(x, y)


# ----------------------------------------------------------------------------- the hair
def _round(x: float) -> float:
    """A point on the front of a head that turns 17 degrees."""
    a = math.asin(max(-1.0, min(1.0, x / 126))) + math.radians(17)
    return 126 * math.sin(min(math.pi / 2, a)) + min(0.0, x + 126)


def _cap(view: str, outline: Sequence[tuple], inner: Sequence[tuple]) -> str:
    """The hair on the head: the outline of the cut, and its edge on the forehead, that comes from the right temple to the left one."""
    if view == "back":
        top = list(outline)
        return curve([*top, (118, 34), (104, 80), (66, 102), (0, 108), (-66, 102), (-104, 80), (-118, 34)])
    if view == "quarter":
        top = [(x * 1.02 - 2 if x < 0 else x, y, *r) for x, y, *r in outline]
        edge = [(min(_between(_TEMPLE, y), _round(x)), y, *r) for x, y, *r in inner]
        edge = [a for a, b in pairwise([*edge, (-999.0, 0.0)]) if a[0] == edge[0][0] or a[0] > b[0] or a[0] < 40]      # two that were pushed together would make a curl
        return curve([(-122, 5, Q), *top, (122, 6, Q), *edge, (-82, 5, Q)])
    # in profile the left half of the edge is seen, whole; the hair ends in front where the middle of it was
    (ax, ay), (bx, by) = next(((a[:2], b[:2]) for a, b in pairwise(inner) if a[0] >= 0 >= b[0]), ((1, -100), (-1, -100)))
    low = min(-22.0, ay + (by - ay) * (ax / max(1e-6, ax - bx)))
    edge = [(118 + 0.92 * x, y, *r) for x, y, *r in inner if x < -8]
    tip = _between(_FRONT, low) + 5
    edge = [(min(x, _between(_FRONT, y) + 3), y, *r) for x, y, *r in edge]
    top = [(x * 1.02 - 2 if x < 0 else x * 0.98, y, *r) for x, y, *r in outline if x < 0 or y < low - 16]
    return curve([(-124, 6, Q), *top, (tip, low, Q), *edge, (14, 6, Q)])


_NEAR = {"twintails": 74.0, "drills": 84.0, "odango": 40.0}
_CREST = {"quarter": None, "profile": [(70, -126), (100, -172, Q), (56, -160), (54, -216, Q), (12, -172), (-6, -226, Q), (-36, -168), (-72, -206, Q), (-80, -144), (-130, -158, Q), (-114, -104), (-60, -130), (0, -144)]}


def hair(who: Irasuto) -> tuple[list[Element], list[Element], list[Element]]:
    """What hangs behind the head, what is behind the ear (the back of the head) and what is on the face."""
    view, cap, c, skin = who._view, who.dome, who.hair_color, who.skin
    mix = lambda k: colour.mix(c, skin, k)
    seen = view != "back"
    bone = [who._p("skullc", curve(_CRANIUM[view]), skin)] if seen else []
    if cap == "none":
        return [], bone, []
    if cap in ("sides", "combover", "wisp"):
        patch = {"quarter": [(-68, -62, Q), (-74, -20), (-80, 4, Q), (-100, 52), (-118, 34), (-128, -20), (-116, -58)], "profile": [(12, -50, Q), (4, -16), (0, 4, Q), (-40, 26), (-66, 70), (-98, 72), (-122, 28), (-130, -20), (-116, -62), (-60, -44)],
                 "back": [(-128, 8), (-131, -22), (-119, -54), (-76, -34), (0, -22), (76, -34), (119, -54), (131, -22), (128, 8), (104, 70), (0, 92), (-104, 70)]}[view]
        if cap == "wisp":
            down = {"quarter": [(-90, -84, Q), (-66, -134), (4, -153), (74, -132), (108, -84, Q), (74, -108), (34, -92, Q), (-20, -106)], "profile": [(-112, -70, Q), (-70, -140), (10, -153), (72, -130), (98, -96, Q), (40, -104), (-20, -84, Q), (-70, -84)], "back": [(-116, -40), (-70, -133), (0, -153), (70, -133), (116, -40), (60, 10), (0, 30), (-60, 10)]}[view]
            return [], bone, [who._p("hairs", curve(down), mix(0.84)), who._line("hairf", place("M-26 -138C-8 -178 34 -176 26 -152C20 -138 0 -146 8 -158", FX[view] * 0.6, 0), c, 10)]
        few = [] if cap == "sides" or view == "back" else [who._p(f"hairf{k}", tube([(-104 + 4 * k, -62 - 6 * k), (-58, -128 - 7 * k), (18, -139 - 7 * k), (78, -110 - 7 * k)], (17, 13, 9, 3)), c) for k in range(3)]
        on = [who._p("side0", curve(patch), c)]
        return [], [*bone, *(on if seen else [])], [*(on if not seen else []), *few]
    outline, inner = ([], []) if cap == "mohawk" else (who._outline(), who._inner())
    if view != "back" and who._mirrored:                                        # a parting stays on its side of the head
        inner = [(-x, *r) for x, *r in reversed(inner)]
    if cap == "mohawk":
        outline, inner = [(-119, -20), (-113, -80), (-70, -138), (0, -154), (70, -138), (113, -80), (119, -20)], [(103, -10), (92, -62), (54, -104), (0, -116), (-54, -104), (-92, -62), (-103, -10)]
        crest = curve(_CREST["profile"]) if view == "profile" else place(who._crest(), 22 if seen else 0, 0)
        shade = mix(0.45)
        return [], [who._p("hairc", curve(_CRANIUM[view]), shade)] if seen else [], [who._p("hairs", _cap(view, outline, inner), shade), who._mane("hairf", crest)]
    d = _cap(view, outline, inner)
    if cap == "buzz":
        return [], [who._p("hairc", curve(_CRANIUM[view]), mix(0.25))] if seen else [], [who._p("hairf", d, mix(0.25))]
    behind = who._backs()
    over: list[Element] = [who._mane("hairf", d)]
    low = falls(who)
    back = who.back
    tail = who._thin_tail() if back == "low_tail" and view != "back" else None
    if tail is not None:
        behind.append(tail)
    if view == "quarter":
        behind = bent(behind, lambda x, y: (x * 0.97 - 12, y), _stripe)
    elif view == "profile":
        if back in _NEAR:                                                      # of two, the near one is before the ear, and hides the other
            near = [e for e in behind if re.search(r"(hairb0|tie0|hairl0)", e.id)]
            over += bent(near, lambda x, y: (x + _NEAR[back], y), _stripe)
            behind = [e for e in behind if e.id.endswith("hairn")]
        if back in ("ponytail", "high_ponytail"):
            behind = bent(behind, lambda x, y: (x - (16 if back == "ponytail" else 48), y), _stripe)
        elif back in ("bun", "half_up"):
            top = [e for e in behind if e.id.endswith(("hairb", "hairn", "tie0", "tie2")) and (back == "bun") == e.id.endswith("hairb") or "tie" in e.id]
            rest = [e for e in behind if e not in top]
            behind = [*bent(top, lambda x, y: (x * 0.9 - 46, y + 14), _stripe), *bent(rest, _deep, _stripe)]
        elif back == "afro":
            behind = bent(behind, lambda x, y: (x * 0.92 - 18, y), _stripe)
        else:
            behind = bent(behind, _deep, _stripe)
    else:
        if back in ("ponytail", "high_ponytail", "low_tail"):                  # it falls down the middle
            y0 = {"ponytail": -84, "high_ponytail": -128, "low_tail": 70}[back]
            w = 40 if back == "low_tail" else 88
            d = tube([(0, y0), (6, y0 + 90), (-4, y0 + 190), (4, y0 + (330 if back == "high_ponytail" else 268))], (30, w, w * 0.9, 16), "round")
            over.append(who._line("hairbl", d, colour.shadow(c, 0.45), 7))      # it is told from the head by its edge
            tail = who._mane("hairb", d)
            return [], [], [*over, tail, who._p("tie", soft([(-22, y0 - 12), (22, y0 - 12), (22, y0 + 12), (-22, y0 + 12)], 9), who.accent)]
        if back in ("bun", "half_up"):
            knot = [e for e in behind if "tie" in e.id or e.id.endswith("hairb" if back == "bun" else "hairn")]
            for e in knot:                                                     # it is on this side of the head
                down = 62 if "tie" in e.id and back == "half_up" else 34
                over += bent([e], lambda x, y, down=down: (x, y + down), _stripe)
            if back == "bun":
                over.append(who._line("hairbl", "M-40 -122Q0 -92 40 -122", colour.shadow(c, 0.45), 6))
            behind = [e for e in behind if e not in knot]
        return [], [], [*behind, *over, *low]                                  # it falls over the back, and over the nape
    return behind, [who._mane("hairc", curve(_CRANIUM[view]))] if seen else [], [*over, *low]


def falls(who: Irasuto) -> list[Element]:
    """The hair before the ears and over the shoulders."""
    low = [*(who._locks() if who._view != "back" else []), *who._falls()]
    if who._view == "quarter":
        return bent(low, lambda x, y: (_round(max(-126, min(126, x))) + (x + 126 if x < -126 else max(0, x - 126)), y), _stripe)
    if who._view == "profile":
        near = [e for e in low if re.search(r"_(lock0|fallt?0|falll0\d|fall0\d|tie0)$", e.id)]
        return [f for e in near for f in bent([e], (lambda x, y: (118 + 0.92 * x, y)) if "lock" in e.id else (lambda x, y: (x + 66, y)), _stripe)]
    return low


_stripe = lambda e: bool(re.search(r"_b\d$", e.id))


def _deep(x: float, y: float) -> tuple[float, float]:
    """What hangs behind the head, from the side."""
    return x * 0.58 - 54, y


# ----------------------------------------------------------------------------- the face
def features(who: Irasuto, g: Group, gap: float) -> None:
    """Takes a face drawn from the front to this view."""
    out: list[Element] = []
    for e in g.children:
        n = re.sub(rf"^{re.escape(who.id)}_(face_)?", "", e.id)
        side = 1 if re.match(r"(e|b|bb)1$|(ck|bagb|bag|gl|sg|gls|sgs|wa|wb|wc)2$|(hc|fr)2", n) else 0 if re.match(r"(e|b|bb)0$|(ck|bagb|bag|gl|sg|gls|sgs|wa|wb|wc|hc|fr)0", n) else None
        if who._view == "quarter":
            if n in ("gls0", "gls2", "sgs0", "sgs2"):
                w = 34 if n[0] == "g" else 36
                y = -4 if n[0] == "g" else -14
                wide = shape(who).w[2]
                x0, x1 = (-gap - w, -80 * wide - FX["quarter"]) if side == 0 else (gap - 5 + w * 0.9, 109 * wide - FX["quarter"])
                e.d = f"M{x0:g} {y}L{x1:g} {y - 1}"
            elif side == 1:
                e.x = total(e.x, -5)
                if re.match(r"(e|gl|sg|b|bb)\d$", n):
                    e.scale_x = scaled(e.scale_x, 0.9)
                if n == "ck2":
                    e.x = total(e.x, -4)
            elif n == "ck0":
                e.x = total(e.x, 8)
            elif side is None:
                if n == "nose" and who.nose == "long":
                    e.children[0].d = LONG_ASIDE
                e.x = total(e.x, 11 if n in ("n", "nl", "nose") else 6)
            out.append(e)
            continue
        if side == 1 or n in ("n", "sc", "mo") or n == "nose" and who.nose != "triangle":
            continue
        if n in ("gls0", "sgs0"):
            y = -4 if n[0] == "g" else -12
            e.d = f"M{EYE - 26:g} {y}L{EAR['profile'][0] + 14:g} {y + 4}"
        elif n in ("glb", "sgb"):
            e.x = total(e.x, EYE + 38)
        elif n in ("gl0", "sg0"):
            e.x, e.scale_x = EYE + 2, 0.78
        elif n == "ck0":
            e.x = 50
        elif n == "wc0":
            e.x = total(e.x, LIPS + 4)
        elif side == 0:
            e.x = total(e.x, EYE + gap)
            if n == "e0":
                e.scale_x = scaled(e.scale_x, 0.86)
        elif n == "nose":
            e.x = 108
        elif n == "rosy":
            e.x, e.scale_x = 62, 0.5
        elif n.startswith(("cr", "wd")):
            e.x, e.scale_x = 88, 0.5
        elif n in ("mous", "gt"):
            e.x, e.scale_x = LIPS - 6, 0.66
        elif n.startswith(("pc", "pr", "pk")):
            e.x, e.scale_x = 108, 0.6
        elif n == "msk":
            e.x, e.scale_x = 84, 0.56
            e = Group(f"{e.id}_cut", clip=Path(f"{e.id}_cutc", d=place(face(who), 0, -who.head_shape.eyes)), children=[e])
        elif n.startswith("m_"):
            e.x, e.scale_x = LIPS, 0.64
            e = Group(f"{e.id}_cut", clip=Path(f"{e.id}_cutc", d=place(face(who), 0, -who.head_shape.eyes)), children=[e])
        out.append(e)
    g.children = out


def extras(who: Irasuto, els: list[Element]) -> list[Element]:
    """Hats, ribbons and the rest of what is on the head."""
    view, i, out = who._view, f"{who.id}_", []
    ex, ey = EAR.get(view, (0, 0))
    for e in els:
        n = e.id.removeprefix(i).removeprefix("head_")
        if view == "back":
            if n not in ("capv",):
                out.append(e)
            continue
        side = view == "profile"
        if n == "capv":
            e.d = curve([(52, -92, Q), (120, -86), (176, -66, Q), (150, -48), (92, -54), (54, -62, Q)]) if side else place(curve([(-86, -84, Q), (0, -98), (86, -84, Q), (104, -48), (60, -38), (0, -46), (-60, -38), (-104, -48)]), 44, 2)
        elif n == "beard":
            e.d = curve([(-24, 14, Q), (-24, 62), (4, 116), (58, 142), (102, 130), (117, 94), (110, 78, Q), (90, 52), (48, 50), (4, 38)]) if side else bent_path(e.d, lambda x, y: (_round(x), y))
        elif n in ("hp2", "er2"):
            continue
        elif n == "hpb":
            e.d = f"M{ex} 0C{ex - 14} -90 {ex - 8} -160 {ex + 16} -184" if side else f"M{ex - 6} 6C-126 -204 128 -214 122 -20"
        elif n == "hp0":
            e.d = soft([(ex - 27, ey - 42), (ex + 25, ey - 42), (ex + 25, ey + 42), (ex - 27, ey + 42)], 24)
        elif n == "er0":
            e.x, e.y = ex - 3, ey + 32
        elif n == "hbd":
            e.d = "M-16 -14C-26 -92 -10 -148 8 -166" if side else "M-92 -10C-112 -196 112 -196 124 -52"
        elif n == "bow":
            e.x, e.y = (-34, -148) if side else (88, -132)
        elif n == "flw":
            e.x, e.y = (12, -110) if side else (-62, -112)
        out.append(e)
    if view == "back" and "cap" in who.extras:
        out.append(who._p("capb2", soft([(-54, -92), (54, -92), (50, -70), (-50, -70)], 10), colour.shadow(who.tint("cap"), 0.5)))
    return out


# ----------------------------------------------------------------------------- the body
def front_of(who: Irasuto, y: float, half: float) -> float:
    """How far the chest or the belly comes forward at a height, in profile."""
    f = who.fig
    more = 0.0
    if f:
        more = {"belly": 0.24 * half, "bump": 34.0, "muscle": 8.0}.get(f.detail, 0.0) * math.exp(-((y + (52 if f.detail != "muscle" else 140)) / 52) ** 2)
    if who.woman and who.age not in ("child", "toddler", "baby"):
        more += BUSTS.get(who.figure_name, 7.0) * math.exp(-((y + 132) / 24) ** 2)
    return more


def _half(who: Irasuto, y: float) -> float:
    rows = [(yy, w * who.build) for w, yy in who.fig.trunk] if who.fig else [(-192.0, 46.0 * who.build), (-160.0, 57.0 * who.build), (-90.0, 58.0 * who.build), (10.0, 59.0 * who.build)]
    return _between(rows, y)


def trunk(who: Irasuto, x: float, y: float) -> tuple[float, float]:
    """The outline of the body."""
    neck = max(0.0, min(1.0, (y + 208) / 22))                                  # the neck stays under the head
    if who._view == "quarter":
        return x * (0.93 if x > 0 else 0.9) + (0.7 * front_of(who, y, abs(x)) * (x > 0) + 3) * neck, y
    if who._view == "profile":
        return (x * (0.66 if x > 0 else 0.62) + 2 + (front_of(who, y, abs(x)) if x > 0 else 0.0)) * (0.55 + 0.45 * neck), y
    return x, y


def details(who: Irasuto, x: float, y: float) -> tuple[float, float]:
    """What is drawn on the clothes."""
    half = _half(who, y)
    if who._view == "quarter":
        u = max(-1.0, min(1.0, x / half))
        return x * 0.93 + 0.27 * half * (1 - u * u) * max(0.35, min(1.0, (y + 230) / 80)) + 0.4 * front_of(who, y, half) * (1 - u * u), y
    if who._view == "profile":
        edge = trunk(who, half, y)[0] if y > -190 else 0.34 * half + 6
        return edge + (0.82 * x if x < 0 else min(3.0, 0.05 * x)), y
    return x, y


_FAR = re.compile(r"_(co|t_l|t_p|su|st|aps|fl_c)2$|_fl_p[23]$|_fl_a2\d$|_nk[5-8]$|_t_s2$|_vs1$")


def dressed(who: Irasuto, els: list[Element]) -> list[Element]:
    """The details of the clothes in this view, without those of the other side."""
    if who._view == "profile":
        els = [e for e in els if not _FAR.search(e.id)]
    if who._view == "quarter":                                                 # an apron goes round the front: its near edge is seen from the side
        aps = [e for e in els if re.search(r"_ap[a-z]?\d?$", e.id)]
        bent(aps, lambda x, y: (x * 0.8 + 0.17 * _half(who, y), y))
        bent([e for e in els if e not in aps], lambda x, y: details(who, x, y))
        return els
    return bent(els, lambda x, y: details(who, x, y))


def behind_clothes(who: Irasuto, low: float, line: str) -> tuple[list[Element], list[Element]]:
    """What the clothes have at the back, inside their outline and over it."""
    s = lambda name, d, w=4.5, c=None: who._line(name, d, c or line, w)
    top, f = who.top, who.fig
    n = f.neck if f else 1.0
    inside: list[Element] = []
    over: list[Element] = [s("t_nl", f"M{-36 * n:.0f} -201Q0 -184 {36 * n:.0f} -201", 5)] if top not in ("none", "hoodie", "tank") else []
    if top in ("suit", "coat", "robe"):
        inside = [s("t_f", f"M0 {-20 if top == 'suit' else -60}V{low}", 4.5)]
        if top == "robe":
            inside = [s(f"t_l{k + 1}", f"M{k * 34 * n:.0f} -150Q{k * 32 * n:.0f} -20 {k * 50 * n:.0f} {low}") for k in (-1, 1)]
        if top == "coat":
            inside.append(s("t_p", f"M{-30 * n:.0f} -62H{30 * n:.0f}", 5))
    elif top in ("shirt", "uniform"):
        inside = [s("t_f", f"M{-52 * n:.0f} -158Q0 -146 {52 * n:.0f} -158", 4)]
    elif top == "sweater":
        inside = [s("t_hem", f"M-190 {low - 13}H190", 4)]
    elif top == "hoodie":
        over = [who._p("t_hd", curve([(-50 * n, -206), (0, -212), (50 * n, -206), (46 * n, -160), (0, -120), (-46 * n, -160)]), line), s("t_hl", f"M{-24 * n:.0f} -186Q0 -150 {24 * n:.0f} -186", 4.5, colour.shadow(line, 0.3))]
    elif top == "tank":
        inside = [Path(f"{who.id}_t_tk", d=curve([(-30 * n, -214, Q), (-42 * n, -214, Q), (-30 * n, -150), (-120, -96, Q), (-150, 70, Q), (150, 70, Q), (120, -96, Q), (30 * n, -150), (42 * n, -214, Q), (30 * n, -214, Q), (0, -168)]), fill=who.top_color)]
    if f and f.detail == "muscle" and top in ("tee", "tank", "none", "polo"):
        inside += [s("fl_m", "M0 -128V-24", 4.5), *[s(f"fl_c{k + 1}", f"M{k * 62} -152Q{k * 44} -118 {k * 16} -112", 4.5) for k in (-1, 1)]]
    if "suspenders" in who.extras:
        inside += [who._line("su1", f"M0 -110V60M{-36 * n:.0f} -214L0 -110L{36 * n:.0f} -214", who.tint("suspenders"), 11)]
    if "scarf" in who.extras:
        over.append(who._p("sc1", soft([(-56, -214), (56, -214), (58, -178), (0, -168), (-58, -178)], 18), who.tint("scarf")))
    if "apron" in who.extras:
        knot = curve([(0, 0, Q), (26, -20), (48, -8), (44, 16), (22, 12)])
        w = _half(who, -50) + 4
        ink_ = colour.shadow(who.tint("apron"), 0.8)
        over += [who._line("apx", f"M{-32 * n:.0f} -204L{30 * n:.0f} -120M{32 * n:.0f} -204L{-30 * n:.0f} -120", ink_, 9), who._line("apw", f"M{-w:.0f} -52Q0 -42 {w:.0f} -52", ink_, 9), who._p("apk", place(knot, 0, -47) + place(knot, 0, -47, sx=-1, sy=1), ink_), who._line("apt", "M-4 -44L-14 6M4 -44L16 2", ink_, 9)]
    if "backpack" in who.extras:
        over += [who._p("bag", soft([(-70, -186), (70, -186), (80, -26), (-80, -26)], 30), who.tint("backpack")), who._p("bagp", soft([(-52, -96), (52, -96), (56, -40), (-56, -40)], 16), colour.shadow(who.tint("backpack"), 0.35)), who._line("bagl", "M-58 -132H58", colour.shadow(who.tint("backpack"), 0.6), 5)]
    if "vest" in who.extras:
        inside += wardrobe.vest(who, low, True)
    return inside, over


def neck(who: Irasuto) -> str:
    if who._view == "profile":
        return curve([(-20, -230, Q), (26, -230, Q), (28, -198), (34, -186, Q), (8, -170), (-30, -188, Q), (-24, -206)])
    return curve([(-20, -226, Q), (30, -226, Q), (36, -196, Q), (10, -176), (-26, -196, Q)])


# ----------------------------------------------------------------------------- the arms
def born(who: Irasuto, n: int) -> float:
    """Where the shoulder is on the screen, for the arm n in the drawing (0 the near one, 1 the far one)."""
    b = who.broad * 50
    if who._view == "quarter":
        return -0.84 * b if n == 0 else 0.84 * b
    return -0.06 * b - 2 if n == 0 else 0.1 * b + 2


def touches(name: str | None, free: Sequence[str]) -> bool:
    return name is not None and name not in free


def goes(who: Irasuto, name: str | None, x: float, y: float) -> float:
    """Where a hand that touches the body goes, on the screen: x from the axis in the front view, towards the right."""
    k = who.head_size
    if who._view == "quarter":
        return x + (30 * k + 4 if y < -192 else 10) + (18 * k if name in ("phone", "scratch_head") else 0)
    if name in ("phone", "scratch_head"):                                      # the ear and the nape
        return (-16 if name == "phone" else -66) * k
    if name == "shush":
        return (LIPS + 44) * k
    if name == "hold1" and y < -192 and abs(x) > 118 * k:                      # up, in the air: before the face
        return 132 * k
    if y < -192:
        return (102 - 0.74 * abs(x) / k) * k + 8
    half = _half(who, y)
    ahead = {"hold": 58.0, "type": 58.0, "offer": 62.0, "hold1": 40.0, "hold2": 44.0}.get(name or "", 10.0)
    return trunk(who, half, y)[0] + ahead - (0.8 * abs(x) if ahead < 20 else 0.0)


__all__ = ["VIEWS", "behind_clothes", "born", "cranium", "details", "dressed", "ear", "extras", "face", "falls", "features", "goes", "hair", "neck", "shape", "touches", "trunk"]
