"""The bodies of the ShapeGuys: plain shapes and everyday things, each with the place of its face.

A body is about 200 units tall: y = 0 is where it rests and -200 its top, x = 0 its middle. `ShapeGuy(size=)` scales it.
A new one is a row of `BODIES`: its parts from back to front, where the eyes go and how large they are.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

from vectorframes import colour
from vectorframes.drawing import curve, leaf, soft
from vectorframes.elements import Element, Group, Path
from vectorframes.pathmath import bounds, place
from vectorframes.shapeguys_face import heart, star


@dataclass(frozen=True)
class Part:
    d: str
    paint: str = "main"                        # a name of the body's colours, or #rrggbb
    shade: float = 0.0                         # the width of the darker edge on the right, in units
    sway: float = 0.0                          # hangs or grows from `pivot` and swings when the body moves; 1 is much, negative the other way
    pivot: tuple[float, float] = (0.0, 0.0)
    line: float = 0.0                          # drawn as a line this thick


@dataclass(frozen=True)
class Body:
    parts: tuple[Part, ...]
    colors: dict[str, str]
    face: tuple[float, float, float] = (0.0, -112.0, 25.0)   # middle of the eyes and radius of each one
    roam: tuple[float, float] = (22.0, 14.0)                 # how far the face travels over the body when it looks to a side
    hips: float = 26.0                                       # each leg hangs this far from the middle
    seat: float = 0.0                                        # the height at which the legs come out (negative: higher)
    limbs: str = ""                                          # the colour of the legs; without it, a darker one than the body
    skin: str = "main"                                       # the colour that is under the face


def dot(x: float, y: float, r: float, ry: float | None = None) -> str:
    ry = r if ry is None else ry
    return f"M{x - r:g} {y:g}A{r:g} {ry:g} 0 1 1 {x + r:g} {y:g}A{r:g} {ry:g} 0 1 1 {x - r:g} {y:g}Z"


def box(x0: float, y0: float, x1: float, y1: float, r: float = 10) -> str:
    """A rectangle with round corners, by its corners."""
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    return (f"M{x0 + r:g} {y0:g}H{x1 - r:g}A{r:g} {r:g} 0 0 1 {x1:g} {y0 + r:g}V{y1 - r:g}A{r:g} {r:g} 0 0 1 {x1 - r:g} {y1:g}"
            f"H{x0 + r:g}A{r:g} {r:g} 0 0 1 {x0:g} {y1 - r:g}V{y0 + r:g}A{r:g} {r:g} 0 0 1 {x0 + r:g} {y0:g}Z")


def _flower(n: int, r: float, lobe: float, y: float) -> str:
    return "".join(dot(r * math.cos(v), y + r * math.sin(v), lobe) for v in (math.tau * k / n - math.pi / 2 for k in range(n))) + dot(0, y, r)


P = Part
_CARROT = curve([(-58, -160), (-30, -178), (0, -174), (30, -178), (58, -160), (56, -112), (30, -44), (10, -6), (-4, -2), (-16, -14), (-40, -70), (-60, -122)])
_TREE = dot(0, -148, 58) + dot(-46, -112, 44) + dot(46, -112, 44) + dot(0, -100, 52) + dot(-24, -168, 34) + dot(32, -164, 32)
_BULB = "M0 -200C48 -200 78 -166 78 -124C78 -86 50 -76 40 -44H-40C-50 -76 -78 -86 -78 -124C-78 -166 -48 -200 0 -200Z"

BODIES: dict[str, Body] = {
    # -- plain shapes
    "circle": Body((P(dot(0, -100, 100), shade=18),), {"main": "#ff6a3d"}, (0, -112, 28), (34, 24)),
    "square": Body((P(box(-90, -180, 90, 0, 34), shade=18),), {"main": "#2f7bf6"}, (0, -104, 27), (30, 22)),
    "triangle": Body((P(soft([(0, -206), (116, 0), (-116, 0)], 46), shade=18),), {"main": "#ffc22e"}, (0, -76, 25), (18, 14), 34),
    "star": Body((P(place(star(118, 0.56, round_=0.34), 0, -85), shade=16),), {"main": "#ffb21a"}, (0, -87, 23), (15, 12), 28, -21),
    "hexagon": Body((P(soft([(0, -200), (92, -150), (92, -50), (0, 0), (-92, -50), (-92, -150)], 26), shade=18),), {"main": "#19b98a"}, (0, -108, 27), (28, 22), 24, -12),
    "diamond": Body((P(soft([(0, -216), (112, -101), (0, 14), (-112, -101)], 40), shade=18),), {"main": "#9b5cf6"}, (0, -108, 26), (20, 18), 18, -4),
    "pill": Body((P(box(-58, -200, 58, 0, 58), shade=14),), {"main": "#ff5c8a"}, (0, -142, 24), (14, 22), 22),
    "dome": Body((P("M-108 -16V-76A108 104 0 0 1 108 -76V-16Q108 0 92 0H-92Q-108 0 -108 -16Z", shade=18),), {"main": "#12a5b5"}, (0, -86, 28), (36, 16), 34),
    "drop": Body((P("M0 -206C10 -170 86 -128 86 -74A86 78 0 0 1 -86 -74C-86 -128 -10 -170 0 -206Z", shade=16),), {"main": "#35a7ff"}, (0, -78, 26), (24, 14)),
    "heart": Body((P(place(heart(108), 0, -98), shade=16),), {"main": "#f0364f"}, (0, -114, 25), (28, 14), 18, -26),
    "cloud": Body((P(dot(-58, -52, 52) + dot(58, -50, 50) + dot(-16, -96, 58) + dot(40, -88, 44) + box(-64, -70, 64, 0, 10), shade=16),), {"main": "#8fb8ff"}, (0, -68, 26), (30, 14), 30),
    "flower": Body((P(_flower(7, 62, 38, -100), shade=14), P(dot(0, -100, 62), "heart")), {"main": "#ff7ab8", "heart": "#ffd23f"}, (0, -102, 22), (15, 12), 20, -12, skin="heart"),
    "burst": Body((P(place(star(110, 0.84, 12, round_=0.2), 0, -102), shade=16),), {"main": "#ff4b3e"}, (0, -106, 27), (24, 20), 26, -10),
    "bolt": Body((P(soft([(26, -206), (-74, -88), (-14, -88), (-34, 4), (76, -122), (14, -122), (62, -206)], 14), shade=10),), {"main": "#ffd029"}, (-2, -116, 19), (12, 10), 4, -34),
    "plus": Body((P(soft([(-40, -200), (40, -200), (40, -140), (100, -140), (100, -60), (40, -60), (40, 0), (-40, 0), (-40, -60), (-100, -60), (-100, -140), (-40, -140)], 24), shade=14),), {"main": "#00b37a"}, (0, -102, 25), (28, 14), 20),
    "bean": Body((P(curve([(-20, -200), (50, -186), (72, -130), (58, -84), (76, -36), (40, -2), (-30, -2), (-74, -36), (-62, -96), (-78, -152)]), shade=15),), {"main": "#7ac943"}, (0, -136, 25), (18, 18), 26),
    # -- things
    "carrot": Body((P(place(leaf(62, 26), 0, -166, -46), "leaf", sway=1.1, pivot=(0, -168)), P(place(leaf(62, 26), 0, -166, 46), "leaf", sway=1.1, pivot=(0, -168)), P(place(leaf(74, 30), 0, -162, 0), "leaf2", sway=0.8, pivot=(0, -168)),
                    P(_CARROT, shade=12), P("M-58 -98Q-44 -92 -34 -95M50 -84Q38 -79 28 -83M-38 -52Q-28 -47 -18 -51", "mark", line=6)), {"main": "#ff8126", "leaf": "#2fa84f", "leaf2": "#45c264", "mark": "#db5f0e"}, (0, -130, 24), (12, 10), 13, -36),
    "bag": Body((P("M-42 -122V-150A42 44 0 0 1 42 -150V-122", "strap", line=15, sway=0.5, pivot=(0, -122)), P(soft([(-78, -132, 22), (78, -132, 22), (98, 0, 26), (-98, 0, 26)]), shade=16), P(soft([(-80, -134, 18), (80, -134, 18), (86, -100, 10), (-86, -100, 10)]), "flap"),
                 P(box(-14, -126, 14, -104, 7), "gold")), {"main": "#d6336c", "flap": "#b3214f", "strap": "#8f1a41", "gold": "#ffcf4a"}, (0, -50, 25), (26, 10), 34),
    "tree": Body((P(soft([(-17, -84), (17, -84), (24, 0), (-24, 0)], 8), "trunk", shade=10), P(_TREE, shade=16, sway=0.35, pivot=(0, -60))), {"main": "#2fa862", "trunk": "#8a5a3b"}, (0, -122, 25), (22, 12), 12, limbs="trunk"),
    "pine": Body((P(box(-15, -40, 15, 0, 5), "trunk", shade=8), P(soft([(0, -116), (86, -28), (-86, -28)], 20), shade=14, sway=0.12, pivot=(0, -30)), P(soft([(0, -164), (70, -76), (-70, -76)], 20), "mid", shade=12, sway=0.25, pivot=(0, -60)),
                  P(soft([(0, -206), (52, -124), (-52, -124)], 18), "tip", shade=10, sway=0.42, pivot=(0, -90))), {"main": "#14704a", "mid": "#1b8a5b", "tip": "#25a46d", "trunk": "#7b4a2d"}, (0, -92, 21), (14, 8), 9, limbs="trunk"),
    "pencil": Body((P(box(-40, -204, 40, -160, 20), "rubber", shade=9), P(box(-42, -176, 42, -152, 4), "metal", shade=9), P("M-42 -154H42V-54H-42Z", shade=0), P("M16 -154H42V-54H16Z", "side"), P("M-42 -56Q-28 -66 -14 -56Q0 -66 15 -56Q28 -66 42 -56L9 -8Q0 2 -9 -8Z", "wood"), P("M-16.5 -19H16.5L9 -8Q0 2 -9 -8Z", "lead")),
                   {"main": "#ffc62b", "side": "#efa414", "rubber": "#ff7f93", "metal": "#b9c4d0", "wood": "#f6d7a7", "lead": "#33343d"}, (0, -112, 20.5), (6, 14), 13, -36, limbs="#4a4b57"),
    "book": Body((P(box(-78, -196, 84, 0, 12), "cover2"), P(box(-68, -188, 78, -10, 4), "page"), P(box(-84, -200, 70, -10, 12), shade=0), P("M-84 -188A12 12 0 0 1 -72 -200H-58V-10H-72A12 12 0 0 1 -84 -22Z", "cover2"), P(box(-40, -184, 52, -170, 6), "band")),
                 {"main": "#3b6df0", "cover2": "#2349b5", "page": "#f4efe2", "band": "#ffd25c"}, (8, -100, 25), (18, 18), 28),
    "mug": Body((P("M66 -138H88A34 38 0 0 1 88 -52H66", "main", line=20), P(box(-82, -172, 72, 0, 24), shade=16), P(dot(-5, -170, 77, 15), "rim"), P(dot(-5, -168, 63, 10), "coffee")), {"main": "#f25c4c", "rim": "#ff8a78", "coffee": "#5b3324"}, (-5, -88, 26), (22, 14), 28),
    "phone": Body((P(box(-62, -204, 62, 0, 24), "case"), P(box(-53, -194, 53, -10, 16)), P(box(-17, -187, 17, -178, 5), "case"), P(dot(30, -40, 11) + dot(0, -40, 11) + dot(-30, -40, 11), "app")), {"main": "#4c7dff", "case": "#1c2136", "app": "#8fb0ff"}, (0, -116, 24), (11, 22), 24, limbs="case"),
    "bulb": Body((P(box(-34, -26, 34, -4, 8) + box(-22, -10, 22, 4, 7), "base"), P(box(-37, -46, 37, -26, 8), "ring"), P(_BULB, shade=14), P("M-48 -146Q-40 -172 -16 -180", "gleam", line=9)), {"main": "#ffd43b", "ring": "#c2cad6", "base": "#8d97a8", "gleam": "#fff3b8"}, (0, -116, 25), (20, 14), 14, limbs="base"),
    "gift": Body((P("M0 -150C-14 -196 -62 -206 -64 -176C-65 -154 -30 -148 0 -150ZM0 -150C14 -196 62 -206 64 -176C65 -154 30 -148 0 -150Z", "bow", sway=0.5, pivot=(0, -150)), P(box(-78, -120, 78, 0, 12), shade=15), P(box(-15, -120, 15, 0, 0), "ribbon"), P(box(-90, -152, 90, -112, 10), "lid", shade=14), P(box(-15, -152, 15, -112, 0), "bow")),
                 {"main": "#7a5cf0", "lid": "#9478ff", "ribbon": "#ffc62b", "bow": "#ffd75e"}, (0, -62, 25), (24, 10), 28),
    "cactus": Body((P("M-38 -78H-52Q-74 -78 -74 -100V-122", "main", line=30, sway=0.2, pivot=(-38, -78)), P("M38 -58H50Q72 -58 72 -80V-112", "arm", line=28, sway=0.2, pivot=(38, -58)), P(box(-46, -194, 46, 0, 46), shade=13), P(_flower(5, 9, 9, -196), "bloom", sway=0.4, pivot=(0, -186)),
                    P("M-24 -66V-54M0 -50V-38M22 -72V-60M-10 -24V-14M20 -34V-23", "thorn", line=5)), {"main": "#38a169", "arm": "#2e8a59", "bloom": "#ff6f91", "thorn": "#c9f0d2"}, (0, -132, 23), (11, 14), 20),
    "document": Body((P("M-74 -184Q-74 -200 -58 -200H26L74 -152V-16Q74 0 58 0H-58Q-74 0 -74 -16Z", shade=0), P("M26 -200L74 -152H38Q26 -152 26 -164Z", "fold"), P("M-46 -48H46M-46 -28H14", "line", line=9)), {"main": "#f4f6fb", "fold": "#c3cee2", "line": "#b8c4dc"}, (0, -108, 25), (18, 18), 26, limbs="#6f7d99"),
    "folder": Body((P(box(-100, -150, -8, -90, 16) + box(-100, -132, 100, -4, 16), "back"), P(box(-84, -124, 84, -40, 6), "page"), P(box(-104, -106, 104, 0, 18), shade=16)), {"main": "#ffb72e", "back": "#e08f0c", "page": "#fff8e6"}, (0, -54, 25), (32, 8), 34),
    "battery": Body((P(box(-22, -204, 22, -180, 7), "cap"), P(box(-62, -188, 62, 0, 20), "case"), P(box(-50, -176, 50, -12, 11)), P("M-50 -58H50V-23A11 11 0 0 1 39 -12H-39A11 11 0 0 1 -50 -23Z", "low")), {"main": "#3ecf6b", "low": "#29a853", "case": "#27303f", "cap": "#98a4b5"}, (0, -120, 24), (12, 16), 24, limbs="case"),
    "coin": Body((P(dot(9, -100, 92, 100), "edge"), P(dot(-5, -100, 92, 100)), P(dot(-5, -100, 74, 81), "inner")), {"main": "#ffd04a", "edge": "#c98a10", "inner": "#f7b92a"}, (-5, -106, 26), (24, 20), 26, skin="inner"),
    "gamepad": Body((P("M-60 -140H60C104 -140 122 -64 118 -26C116 2 84 6 66 -18L52 -38H-52L-66 -18C-84 6 -116 2 -118 -26C-122 -64 -104 -140 -60 -140Z", shade=14), P("M-84 -98H-60M-72 -110V-86", "button", line=11), P(dot(68, -106, 8) + dot(84, -92, 8), "a"), P(dot(68, -80, 8) + dot(52, -94, 8), "b")),
                    {"main": "#5b4be0", "button": "#241c70", "a": "#ff5d73", "b": "#ffd23f"}, (0, -86, 22), (7, 8), 30, -36),
    "cartridge": Body((P("M-84 -184Q-84 -196 -72 -196H72Q84 -196 84 -184V-30H66V0H-66V-30H-84Z", shade=14), P(box(-62, -170, 62, -52, 10), "label"), P("M-40 -20V-6M-20 -20V-6M0 -20V-6M20 -20V-6M40 -20V-6", "pin", line=7)), {"main": "#6c7488", "label": "#ff5a5f", "pin": "#ffd166"}, (0, -112, 26), (20, 14), 32, skin="label"),
    "cursor": Body((P(soft([(-66, -206, 20), (84, -72, 18), (22, -64, 6), (50, -10, 14), (12, 8, 14), (-16, -48, 6), (-66, -8, 20)]), shade=12),), {"main": "#22242e"}, (-12, -98, 21), (8, 10), 16, -40, limbs="#3a3d4d"),
    "rocket": Body((P("M-40 -70C-78 -58 -84 -26 -80 -2L-36 -22ZM40 -70C78 -58 84 -26 80 -2L36 -22Z", "fin"), P(box(-22, -24, 22, 0, 6), "jet"), P("M0 -208C44 -174 56 -122 50 -72Q47 -36 36 -14H-36Q-47 -36 -50 -72C-56 -122 -44 -174 0 -208Z", shade=13), P("M0 -208C22 -191 36 -170 44 -146H-44C-36 -170 -22 -191 0 -208Z", "fin")),
                   {"main": "#eef2f9", "fin": "#ff4f4f", "jet": "#59647a"}, (0, -102, 23), (11, 14), 16, limbs="jet"),
    "apple": Body((P("M0 -160Q2 -186 14 -200", "stem", line=10, sway=0.4, pivot=(0, -160)), P(place(leaf(54, 26), 6, -176, 62), "leaf", sway=0.9, pivot=(6, -178)), P("M0 -156C24 -182 96 -174 96 -98C96 -40 58 4 28 2Q12 0 0 -6Q-12 0 -28 2C-58 4 -96 -40 -96 -98C-96 -174 -24 -182 0 -156Z", shade=16)), {"main": "#e8323c", "stem": "#6b4226", "leaf": "#4cbb5e"}, (0, -90, 26), (26, 16), 24),
    "clock": Body((P(place(dot(0, 0, 30), -58, -178) + place(dot(0, 0, 30), 58, -178), "bell", sway=0.2, pivot=(0, -100)), P(dot(0, -92, 92), shade=0), P(dot(0, -92, 74), "dial"), P("M0 -157V-148M0 -36V-27M-65 -92H-57M57 -92H65", "tick", line=7)), {"main": "#ff5470", "bell": "#ffc23d", "dial": "#fff6e9", "tick": "#e8b9a8"}, (0, -98, 24), (14, 14), 30, -8, skin="dial"),
    "milk": Body((P(soft([(-40, -204, 6), (40, -204, 6), (40, -180, 4), (-40, -180, 4)]), "blue"), P(soft([(-40, -184, 4), (40, -184, 4), (62, -140, 6), (-62, -140, 6)]), "roof"), P(box(-62, -144, 62, 0, 8), shade=14), P("M-62 -48Q-42 -64 -20 -50T22 -50T62 -52V-8Q62 0 54 0H-54Q-62 0 -62 -8Z", "blue")), {"main": "#f3f6ff", "roof": "#d3def5", "blue": "#3f8cff"}, (0, -98, 24), (14, 10), 24, limbs="#2f6fd0"),
    "pizza": Body((P(soft([(-88, -168, 20), (88, -168, 20), (0, 4, 16)]), shade=0), P(dot(-46, -132, 15) + dot(52, -136, 13) + dot(2, -36, 12), "salami"), P(box(-102, -196, 102, -156, 20), "crust", shade=11)), {"main": "#ffc94d", "crust": "#d98a3a", "salami": "#e0452f"}, (0, -104, 22), (10, 10), 9, -34),
    "mushroom": Body((P("M-36 -92H36C32 -60 44 -30 48 -14Q50 0 36 0H-36Q-50 0 -48 -14C-44 -30 -32 -60 -36 -92Z", "stalk", shade=11), P("M-104 -96C-104 -160 -58 -200 0 -200S104 -160 104 -96Q104 -78 84 -78H-84Q-104 -78 -104 -96Z", shade=16, sway=0.12, pivot=(0, -60)), P(dot(-56, -132, 16) + dot(4, -172, 15) + dot(62, -140, 18), "spot", sway=0.12, pivot=(0, -60))),
                     {"main": "#ef4136", "stalk": "#fbe9d3", "spot": "#fff4e6"}, (0, -46, 20), (8, 6), 20, limbs="#c9a27a", skin="stalk"),
}
SPANISH = {"circulo": "circle", "cuadrado": "square", "triangulo": "triangle", "estrella": "star", "hexagono": "hexagon", "rombo": "diamond", "pastilla": "pill", "domo": "dome", "gota": "drop", "corazon": "heart", "nube": "cloud", "flor": "flower",
           "estallido": "burst", "rayo": "bolt", "mas": "plus", "frijol": "bean", "zanahoria": "carrot", "bolso": "bag", "arbol": "tree", "pino": "pine", "lapiz": "pencil", "libro": "book", "taza": "mug", "telefono": "phone", "celular": "phone", "bombilla": "bulb", "foco": "bulb",
           "regalo": "gift", "documento": "document", "carpeta": "folder", "bateria": "battery", "pila": "battery", "moneda": "coin", "mando": "gamepad", "control": "gamepad", "cartucho": "cartridge", "cohete": "rocket", "manzana": "apple", "reloj": "clock", "leche": "milk",
           "hongo": "mushroom", "seta": "mushroom"}


def pick(name: str) -> Body:
    from vectorframes.styles import words

    key = words(name)
    key = SPANISH.get(key, key)
    if key not in BODIES:
        raise ValueError(f"no body {name!r}: use {', '.join(BODIES)}; or your own: ShapeGuy(id, own(d, face=(x, y, radius)))")
    return BODIES[key]


def own(d: str | Element | tuple[Part, ...] | list[Part], *, face: tuple[float, float, float] | None = None, color: str = "#ff6a3d", roam: tuple[float, float] = (18.0, 12.0), hips: float | None = None, seat: float = 0.0, shade: float = 14.0, **colors: str) -> Body:
    """A body of your own, of any size: an outline ("M..."), a list of `Part`, or the path of a letter (`outline.text_path`). It is scaled to 200 units and stood on y = 0.

    face: the middle of the eyes and the radius of one, in the units of your drawing; without it, a little above the middle.
    """
    if isinstance(d, Element):
        raise TypeError("give the outline of the drawing (its `d`) or a list of Part; an element that is finished goes in `ShapeGuy(..., body=element, box=(x0, y0, x1, y1))`")
    parts = (Part(d, shade=shade),) if isinstance(d, str) else tuple(d)
    boxes = [bounds(p.d) for p in parts]
    x0, y0, x1, y1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
    k = 200 / max(y1 - y0, (x1 - x0) * 0.8)
    mx = (x0 + x1) / 2
    put = lambda x, y: ((x - mx) * k, (y - y1) * k)
    fitted = tuple(Part(place(p.d, -mx * k, -y1 * k, sx=k), p.paint, p.shade, p.sway, put(*p.pivot), p.line * k) for p in parts)
    wide = (x1 - x0) * k
    fx, fy, fr = (*put(face[0], face[1]), face[2] * k) if face else (0.0, -(y1 - y0) * k * 0.56, min(27.0, wide * 0.17))
    return Body(fitted, {"main": color, **colors}, (fx, fy, fr), roam, wide * 0.16 if hips is None else hips * k, seat * k)


def draw(id: str, body: Body, paint: Callable[[str], str], swing: Callable[[float, tuple[float, float], int], object] | None = None) -> list[Element]:
    """The parts as elements, in units. `swing(amount, pivot, n)` gives the rotation of the nth part that swings."""
    out: list[Element] = []
    for n, p in enumerate(body.parts):
        c, i = paint(p.paint), f"{id}_p{n}"
        (px, py), d = p.pivot, p.d
        if p.sway:
            d = place(d, -px, -py)
        if p.line:
            el: Element = Path(i, d=d, fill=None, stroke=c, stroke_width=p.line)
        elif p.shade:
            el = Group(i, clip=Path(f"{i}_c", d=d), children=[Path(f"{i}_d", d=d, fill=dark(c)), Path(f"{i}_l", d=d, x=-p.shade, y=-p.shade * 0.45, fill=c)])
        else:
            el = Path(i, d=d, fill=c)
        if p.sway:
            el.x, el.y = px, py
            if swing:
                el.rotation = swing(p.sway, p.pivot, n)
        out.append(el)
    return out


def dark(c: str) -> str:
    return colour.adjust(colour.shadow(c, 0.24), chroma=1.04)
