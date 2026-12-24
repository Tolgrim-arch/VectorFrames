"""The bodies of the ShapeGuys: plain shapes and everyday things, each with the place of its face.

A body is about 200 units tall: y = 0 is where it rests and -200 its top, x = 0 its middle. `ShapeGuy(size=)` scales it.
A new one is a row of `BODIES`: its parts from back to front, where the eyes go and how large they are.

They are drawn like the things of vector-irasutoya: flat soft colours, a few lines in a darker tone of the same colour, a grey contour only around what is
white, and a fine chalk that sticks to each piece. No shadows on the body, no black outlines.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from vectorframes import colour
from vectorframes.drawing import curve, leaf, soft
from vectorframes.elements import Element, Gradient, Group, Path
from vectorframes.finish import Finish
from vectorframes.irasuto import WHITE_LINE, ink, pale
from vectorframes.pathmath import bounds, flatten, place
from vectorframes.shapeguys_brows import BROWS
from vectorframes.shapeguys_face import heart, star


@dataclass(frozen=True)
class Part:
    d: str
    paint: str = "main"                        # a name of the body's colours, "ink" (the darker line of main), "ink:leaf" (that of another one), "light", "light:leaf", or #rrggbb
    sway: float = 0.0                          # hangs or grows from `pivot` and swings when the body moves; 1 is much, negative the other way
    pivot: tuple[float, float] = (0.0, 0.0)
    line: float = 0.0                          # drawn as a line this thick
    edge: bool | None = None                   # the grey contour; by itself, only around what is almost white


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
    brow: str = "round"                                      # the brows that suit it: a name of `shapeguys_brows.BROWS`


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

CORAL, ORANGE, YELLOW, LEAF, GREEN, TEAL, SKY, BLUE, LILAC, PINK = "#e8606a", "#f08a3c", "#fbc93d", "#8cc474", "#6fae62", "#5fb9b0", "#7cbbe6", "#5f9bd1", "#a78bc4", "#f28bab"
STEEL, NIGHT, WOOD, CREAM, WHITE, GLASS = "#8d99a6", "#4c5560", "#a8764a", "#fff3e2", "#ffffff", "#eaf4fa"
_SPRIG = curve([(0, 0, "corner"), (-13, -26), (-9, -50), (0, -62, "corner"), (9, -50), (13, -26)])

BODIES: dict[str, Body] = {
    # -- plain shapes
    "circle": Body((P(dot(0, -100, 100)),), {"main": ORANGE}, (0, -112, 28), (34, 24)),
    "square": Body((P(box(-90, -180, 90, 0, 30)),), {"main": BLUE}, (0, -104, 27), (30, 22), brow="thick"),
    "triangle": Body((P(soft([(0, -206), (116, 0), (-116, 0)], 46)),), {"main": YELLOW}, (0, -76, 25), (18, 14), 34, brow="angular"),
    "star": Body((P(place(star(118, 0.56, round_=0.34), 0, -85)),), {"main": YELLOW}, (0, -87, 23), (15, 12), 28, -21, brow="arched"),
    "hexagon": Body((P(soft([(0, -200), (92, -150), (92, -50), (0, 0), (-92, -50), (-92, -150)], 26)),), {"main": TEAL}, (0, -108, 27), (28, 22), 24, -12, brow="split"),
    "diamond": Body((P(soft([(0, -216), (112, -101), (0, 14), (-112, -101)], 40)),), {"main": LILAC}, (0, -108, 26), (20, 18), 18, -4, brow="pointed"),
    "pill": Body((P(box(-58, -200, 58, 0, 58)), P("M-58 -78H58V-58A58 58 0 0 1 -58 -58Z", "low")), {"main": PINK, "low": "#fdeef0"}, (0, -142, 24), (14, 18), 22, brow="short"),
    "dome": Body((P("M-108 -16V-76A108 104 0 0 1 108 -76V-16Q108 0 92 0H-92Q-108 0 -108 -16Z"),), {"main": TEAL}, (0, -86, 28), (36, 16), 34, brow="joined"),
    "drop": Body((P("M0 -206C10 -170 86 -128 86 -74A86 78 0 0 1 -86 -74C-86 -128 -10 -170 0 -206Z"), P("M-60 -48Q-52 -26 -30 -16", "light", line=9)), {"main": SKY}, (0, -82, 26), (22, 12), brow="wavy"),
    "heart": Body((P(place(heart(108), 0, -98)),), {"main": CORAL}, (0, -114, 25), (28, 14), 18, -26),
    "cloud": Body((P(dot(-58, -52, 52) + dot(58, -50, 50) + dot(-16, -96, 58) + dot(40, -88, 44) + box(-64, -70, 64, 0, 10)),), {"main": "#a9d3ee"}, (0, -68, 26), (30, 14), 30, brow="bushy"),
    "flower": Body((P(_flower(6, 60, 42, -100)), P(dot(0, -100, 62), "heart")), {"main": PINK, "heart": "#ffd873"}, (0, -102, 22), (15, 12), 20, -12, skin="heart", brow="thin"),
    "burst": Body((P(place(star(110, 0.84, 12, round_=0.2), 0, -102)),), {"main": CORAL}, (0, -106, 27), (24, 20), 26, -10, brow="angular"),
    "bolt": Body((P(soft([(26, -206), (-74, -88), (-14, -88), (-34, 4), (76, -122), (14, -122), (62, -206)], 14)),), {"main": YELLOW}, (-2, -116, 19), (12, 10), 4, -34, brow="pointed"),
    "plus": Body((P(soft([(-40, -200), (40, -200), (40, -140), (100, -140), (100, -60), (40, -60), (40, 0), (-40, 0), (-40, -60), (-100, -60), (-100, -140), (-40, -140)], 24)),), {"main": LEAF}, (0, -102, 25), (28, 14), 20, brow="thick"),
    "bean": Body((P(curve([(-20, -200), (50, -186), (72, -130), (58, -84), (76, -36), (40, -2), (-30, -2), (-74, -36), (-62, -96), (-78, -152)])),), {"main": LEAF}, (0, -136, 25), (18, 18), 26, brow="short"),
    # -- things
    "carrot": Body((P(place(_SPRIG, -8, -164, -40), "ink:leaf", sway=1.1, pivot=(0, -168)), P(place(_SPRIG, 8, -164, 40), "ink:leaf", sway=1.1, pivot=(0, -168)), P(place(_SPRIG, 0, -164, 0, 1.12), "leaf", sway=0.8, pivot=(0, -168)),
                    P(_CARROT), P("M-49 -98Q-38 -91 -27 -95M42 -84Q32 -78 22 -83M-28 -54Q-20 -48 -10 -53M18 -48Q11 -43 3 -47", "ink", line=5)), {"main": ORANGE, "leaf": LEAF}, (0, -132, 24), (12, 10), 13, -36),
    "bag": Body((P("M-42 -122V-150A42 44 0 0 1 42 -150V-122", "ink", line=13, sway=0.5, pivot=(0, -122)), P(soft([(-78, -132, 22), (78, -132, 22), (98, 0, 26), (-98, 0, 26)])), P(soft([(-80, -134, 18), (80, -134, 18), (86, -100, 10), (-86, -100, 10)]), "light"),
                 P(box(-14, -126, 14, -104, 7), "gold")), {"main": CORAL, "gold": YELLOW}, (0, -50, 25), (26, 10), 34, brow="arched"),
    "tree": Body((P(soft([(-17, -84), (17, -84), (24, 0), (-24, 0)], 6), "trunk"), P(_TREE, sway=0.35, pivot=(0, -60)), P("M-72 -106Q-62 -94 -50 -103M-46 -166Q-37 -155 -26 -163M44 -76Q54 -65 66 -74M30 -176Q40 -165 51 -173", "ink", line=5, sway=0.35, pivot=(0, -60))),
                 {"main": LEAF, "trunk": WOOD}, (0, -124, 25), (18, 10), 12, limbs="trunk", brow="bushy"),
    "pine": Body((P(box(-15, -40, 15, 0, 5), "trunk"), P(soft([(0, -116), (86, -28), (-86, -28)], 20), "ink", sway=0.12, pivot=(0, -30)), P(soft([(0, -164), (70, -76), (-70, -76)], 20), sway=0.25, pivot=(0, -60)),
                  P(soft([(0, -206), (52, -124), (-52, -124)], 18), "tip", sway=0.42, pivot=(0, -90))), {"main": GREEN, "tip": LEAF, "trunk": WOOD}, (0, -92, 21), (14, 8), 9, limbs="trunk", brow="pointed"),
    "pencil": Body((P(box(-40, -204, 40, -160, 20), "rubber"), P(box(-42, -176, 42, -152, 4), "metal"), P("M-42 -154H42V-54H-42Z"), P("M-14 -152V-62M14 -152V-62", "ink", line=4), P("M-42 -56Q-28 -66 -14 -56Q0 -66 15 -56Q28 -66 42 -56L9 -8Q0 2 -9 -8Z", "wood"), P("M-16.5 -19H16.5L9 -8Q0 2 -9 -8Z", "lead")),
                   {"main": YELLOW, "rubber": PINK, "metal": "#b9c4cf", "wood": "#f3dcc0", "lead": NIGHT}, (0, -112, 20.5), (6, 12), 13, -36, limbs="lead", brow="angular"),
    "book": Body((P(box(-84, -200, 82, 0, 9)), P(box(-60, -20, 76, -7, 4), "page", edge=True), P("M-75 -200H-58V0H-75A9 9 0 0 1 -84 -9V-191A9 9 0 0 1 -75 -200Z", "ink"), P(box(-36, -186, 60, -158, 6), "light")),
                 {"main": BLUE, "page": WHITE}, (12, -92, 25), (18, 14), 28, brow="thin"),
    "mug": Body((P("M66 -138H88A34 38 0 0 1 88 -52H66", "ink", line=18), P(box(-82, -172, 72, 0, 24)), P(dot(-5, -170, 77, 15), "light"), P(dot(-5, -168, 63, 10), "coffee")), {"main": CORAL, "coffee": "#8a5a3a"}, (-5, -88, 26), (22, 14), 28, brow="thick"),
    "phone": Body((P(box(-62, -204, 62, 0, 20), "case"), P(box(-52, -190, 52, -18, 6)), P(box(-15, -200, 15, -194, 3), "ink:case"), P(dot(30, -40, 11) + dot(0, -40, 11) + dot(-30, -40, 11), "light")), {"main": SKY, "case": NIGHT}, (0, -116, 24), (11, 20), 24, limbs="case", brow="split"),
    "bulb": Body((P(box(-34, -26, 34, -4, 8) + box(-22, -10, 22, 4, 7), "base"), P("M-30 -15H30", "ink:base", line=5), P(box(-37, -46, 37, -26, 8), "base"), P(_BULB), P("M-22 -46L-26 -74L-9 -62L9 -62L26 -74L22 -46", "wire", line=5)), {"main": "#fdd458", "base": STEEL, "wire": "#e2a52e"}, (0, -122, 25), (20, 12), 14, limbs="base", brow="wavy"),
    "gift": Body((P("M0 -150C-14 -196 -62 -206 -64 -176C-65 -154 -30 -148 0 -150ZM0 -150C14 -196 62 -206 64 -176C65 -154 30 -148 0 -150Z", "ribbon", sway=0.5, pivot=(0, -150)), P(box(-78, -120, 78, 0, 6)), P(box(-15, -120, 15, 0, 0), "ribbon"), P(box(-90, -152, 90, -112, 6), "light"), P(box(-15, -152, 15, -112, 0), "ribbon")),
                 {"main": LILAC, "ribbon": YELLOW}, (0, -62, 25), (24, 10), 28),
    "cactus": Body((P("M-38 -78H-52Q-74 -78 -74 -100V-122", "ink", line=30, sway=0.2, pivot=(-38, -78)), P("M38 -58H50Q72 -58 72 -80V-112", "ink", line=28, sway=0.2, pivot=(38, -58)), P(box(-46, -194, 46, 0, 46)), P(_flower(5, 9, 9, -196), "bloom", sway=0.4, pivot=(0, -186)),
                    P("M-24 -66V-54M0 -50V-38M22 -72V-60M-10 -24V-14M20 -34V-23", "ink", line=5)), {"main": LEAF, "bloom": PINK}, (0, -132, 23), (11, 14), 20, brow="angular"),
    "document": Body((P("M-74 -188Q-74 -200 -62 -200H26L74 -152V-12Q74 0 62 0H-62Q-74 0 -74 -12Z"), P("M26 -200L74 -152H32Q26 -152 26 -158Z", "fold", edge=True), P("M-46 -48H46M-46 -28H14", "line", line=7)), {"main": WHITE, "fold": "#d9dde1", "line": "#a9afb5"}, (0, -108, 25), (18, 16), 26, limbs="#7c8894", brow="thin"),
    "folder": Body((P(box(-100, -150, -8, -90, 12) + box(-100, -132, 100, -4, 12), "ink"), P(box(-86, -122, 86, -40, 4), "page", edge=False), P(box(-104, -106, 104, 0, 12))), {"main": "#f5c65a", "page": WHITE}, (0, -54, 25), (32, 8), 34, brow="joined"),
    "battery": Body((P(box(-22, -204, 22, -180, 6), "cap"), P(box(-62, -188, 62, 0, 16), "case"), P(box(-50, -176, 50, -12, 8)), P("M-50 -58H50V-20A8 8 0 0 1 42 -12H-42A8 8 0 0 1 -50 -20Z", "ink")), {"main": LEAF, "case": NIGHT, "cap": STEEL}, (0, -120, 24), (12, 16), 24, limbs="case", brow="thick"),
    "coin": Body((P(dot(0, -100, 100), "edge"), P(dot(0, -100, 82))), {"main": YELLOW, "edge": "#dfa52a"}, (0, -108, 27), (22, 18), 26, brow="arched"),
    "gamepad": Body((P("M-60 -140H60C104 -140 122 -64 118 -26C116 2 84 6 66 -18L52 -38H-52L-66 -18C-84 6 -116 2 -118 -26C-122 -64 -104 -140 -60 -140Z"), P("M-84 -98H-60M-72 -110V-86", "ink", line=11), P(dot(76, -114, 7.5), "a"), P(dot(90, -100, 7.5), "b"), P(dot(76, -86, 7.5), "c"), P(dot(62, -100, 7.5), "d", edge=False)),
                    {"main": SKY, "a": CORAL, "b": YELLOW, "c": "#7cc46a", "d": WHITE}, (-2, -84, 22), (6, 8), 30, -36, brow="split"),
    "cartridge": Body((P("M-84 -188Q-84 -196 -76 -196H76Q84 -196 84 -188V-30H66V0H-66V-30H-84Z"), P(box(-62, -174, 62, -52, 6), "label"), P("M-40 -20V-6M-20 -20V-6M0 -20V-6M20 -20V-6M40 -20V-6", "pin", line=7)), {"main": STEEL, "label": CORAL, "pin": YELLOW}, (0, -112, 26), (20, 14), 32, skin="label", brow="thick"),
    "cursor": Body((P(soft([(-66, -206, 20), (84, -72, 18), (22, -64, 6), (50, -10, 14), (12, 8, 14), (-16, -48, 6), (-66, -8, 20)])),), {"main": NIGHT}, (-12, -98, 21), (8, 10), 16, -40, brow="pointed"),
    "rocket": Body((P("M-40 -70C-78 -58 -84 -26 -80 -2L-36 -22ZM40 -70C78 -58 84 -26 80 -2L36 -22Z", "fin"), P(box(-22, -24, 22, 0, 6), "jet"), P("M0 -208C44 -174 56 -122 50 -72Q47 -36 36 -14H-36Q-47 -36 -50 -72C-56 -122 -44 -174 0 -208Z"), P("M0 -208C22 -191 36 -170 44 -146H-44C-36 -170 -22 -191 0 -208Z", "fin"), P("M-40 -30H40", "line", line=5)),
                   {"main": WHITE, "fin": CORAL, "jet": STEEL, "line": "#a9afb5"}, (0, -102, 23), (11, 14), 16, limbs="jet", brow="pointed"),
    "apple": Body((P("M0 -160Q2 -186 14 -200", "stem", line=10, sway=0.4, pivot=(0, -160)), P(place(leaf(54, 26), 6, -176, 62), "leaf", sway=0.9, pivot=(6, -178)), P("M0 -156C24 -182 96 -174 96 -98C96 -40 58 4 28 2Q12 0 0 -6Q-12 0 -28 2C-58 4 -96 -40 -96 -98C-96 -174 -24 -182 0 -156Z")), {"main": "#e2554f", "stem": WOOD, "leaf": LEAF}, (0, -88, 26), (26, 14), 24),
    "clock": Body((P(place(dot(0, 0, 30), -58, -178) + place(dot(0, 0, 30), 58, -178), "bell", sway=0.2, pivot=(0, -100)), P(dot(0, -92, 92)), P(dot(0, -92, 74), "dial", edge=False), P("M0 -157V-148M0 -36V-27M-65 -92H-57M57 -92H65", "tick", line=6)), {"main": CORAL, "bell": YELLOW, "dial": WHITE, "tick": "#8a8f96"}, (0, -98, 24), (14, 14), 30, -8, skin="dial", brow="bushy"),
    "milk": Body((P(soft([(-40, -184, 4), (40, -184, 4), (62, -140, 6), (-62, -140, 6)]), "roof", edge=True), P(soft([(-40, -204, 6), (40, -204, 6), (40, -180, 4), (-40, -180, 4)]), "blue"), P(box(-62, -144, 62, 0, 6)), P("M-62 -48Q-42 -64 -20 -50T22 -50T62 -52V-6Q62 0 56 0H-56Q-62 0 -62 -6Z", "blue")), {"main": WHITE, "roof": "#e3e8ec", "blue": BLUE}, (0, -98, 24), (14, 10), 24, limbs="ink:blue", brow="short"),
    "pizza": Body((P(soft([(-88, -168, 20), (88, -168, 20), (0, 4, 16)])), P(dot(-50, -138, 15) + dot(54, -136, 14) + dot(2, -36, 12), "salami"), P(box(-102, -196, 102, -156, 20), "crust")), {"main": "#fbd160", "crust": "#d3985a", "salami": "#e2664f"}, (0, -100, 22), (9, 8), 9, -34, brow="wavy"),
    "mushroom": Body((P("M-36 -92H36C32 -60 44 -30 48 -14Q50 0 36 0H-36Q-50 0 -48 -14C-44 -30 -32 -60 -36 -92Z", "stalk"), P("M-104 -96C-104 -160 -58 -200 0 -200S104 -160 104 -96Q104 -78 84 -78H-84Q-104 -78 -104 -96Z", sway=0.12, pivot=(0, -60)), P(dot(-56, -132, 16) + dot(4, -172, 15) + dot(62, -140, 18), "spot", sway=0.12, pivot=(0, -60), edge=False)),
                     {"main": CORAL, "stalk": "#f6e2c4", "spot": CREAM}, (0, -46, 20), (8, 6), 20, limbs="#c9a27a", skin="stalk", brow="short"),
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


def own(d: str | Element | tuple[Part, ...] | list[Part], *, face: tuple[float, float, float] | None = None, color: str = ORANGE, roam: tuple[float, float] = (18.0, 12.0), hips: float | None = None, seat: float = 0.0, brow: str = "round", **colors: str) -> Body:
    """A body of your own, of any size: an outline ("M..."), a list of `Part`, or the path of a letter (`outline.text_path`). It is scaled to 200 units and stood on y = 0.

    face: the middle of the eyes and the radius of one, in the units of your drawing; without it, a little above the middle.
    """
    if isinstance(d, Element):
        raise TypeError("give the outline of the drawing (its `d`) or a list of Part; an element that is finished goes in `ShapeGuy(..., body=element, box=(x0, y0, x1, y1))`")
    if brow not in BROWS:
        raise ValueError(f"unknown brow {brow!r}; choose from {', '.join(BROWS)}")
    parts = (Part(d),) if isinstance(d, str) else tuple(d)
    boxes = [bounds(p.d) for p in parts]
    x0, y0, x1, y1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
    k = 200 / max(y1 - y0, (x1 - x0) * 0.8)
    mx = (x0 + x1) / 2
    put = lambda x, y: ((x - mx) * k, (y - y1) * k)
    fitted = tuple(Part(place(p.d, -mx * k, -y1 * k, sx=k), p.paint, p.sway, put(*p.pivot), p.line * k, p.edge) for p in parts)
    wide = (x1 - x0) * k
    fx, fy, fr = (*put(face[0], face[1]), face[2] * k) if face else (0.0, -(y1 - y0) * k * 0.56, min(27.0, wide * 0.17))
    return Body(fitted, {"main": color, **colors}, (fx, fy, fr), roam, wide * 0.16 if hips is None else hips * k, seat * k, brow=brow)


def draw(id: str, body: Body, colors: dict[str, str], scale: float = 1.0, swing: Callable[[float, tuple[float, float], int], object] | None = None, finish: Callable[[int], Finish | None] = lambda n: None) -> list[Element]:
    """The parts as elements, in px. `swing(amount, pivot, n)` gives the rotation of the nth part that swings; `finish(n)` its chalk, which moves with it."""
    out: list[Element] = []
    fixed: Group | None = None                                                 # what does not swing by itself shares one chalk
    for n, p in enumerate(body.parts):
        c, i, px, py = tone(p.paint, colors), f"{id}_p{n}", p.pivot[0] * scale, p.pivot[1] * scale
        d = place(p.d, *((-px, -py) if p.sway else (0, 0)), sx=scale)
        line = {"stroke": WHITE_LINE, "stroke_width": 4.4 * scale} if (pale(c) if p.edge is None else p.edge) and not p.line else {}
        el = Path(i, d=d, fill=None, stroke=c, stroke_width=p.line * scale) if p.line else Path(i, d=d, fill=c, **line)
        if p.sway:
            fixed, el.x, el.y, el.finish = None, px, py, finish(n)
            if swing:
                el.rotation = swing(p.sway, p.pivot, n)
            out.append(el)
            continue
        if fixed is None:
            fixed = Group(f"{id}_g{n}", finish=finish(n))
            out.append(fixed)
        fixed.add(el)
    return out


# ----------------------------------------------------------------------------- colours that follow from the others
def tone(paint: str, colors: dict[str, str]) -> str:
    """The colour of a part: a name, #rrggbb, or "ink" and "light", the darker and the paler tone of `main` or of the name after the colon."""
    name, _, of = paint.partition(":")
    if paint in colors or name not in ("ink", "light"):
        return colors.get(paint, paint)
    c = colors[of or "main"]
    return ink(c) if name == "ink" else colour.light(c, 0.75)


def _area(d: str) -> float:
    return sum(abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(s, s[1:] + s[:1], strict=True))) / 2 for s in map(list, flatten(d)))


def signature(paints: list[tuple[str, float]], default: str = ORANGE) -> str:
    """The colour by which a thing is remembered, from (colour, area): large and vivid. The red of a white rocket, the blue of a carton of milk."""
    sums: dict[str, float] = {}
    for c, area in paints:
        sums[c] = sums.get(c, 0.0) + area
    return max(sums, key=lambda c: math.sqrt(sums[c]) * (colour.lch(c)[1] + 0.004), default=default)


def known_by(body: Body, colors: dict[str, str]) -> str:
    """The colour that a body calls `main`, if it is one; of what is white or grey, the most vivid that it wears."""
    if colour.lch(colors["main"])[1] > 0.06 and any(p.paint == "main" for p in body.parts) or not body.parts:
        return colors["main"]
    return signature([(tone(p.paint, colors), _area(p.d)) for p in body.parts if not p.line], colors["main"])


def seen_in(el: Element) -> list[tuple[str, float]]:
    """(colour, area) of what a finished drawing is made of."""
    out = []
    for e in el.iter():
        fill = getattr(e, "fill", None)
        if isinstance(fill, Gradient):
            stop = fill.stops[len(fill.stops) // 2]
            fill = stop if isinstance(stop, str) else stop[1]
        if isinstance(fill, str) and fill.startswith("#") and not isinstance(e, Group) and (b := e._local_box()):
            out.append((fill, (b[2] - b[0]) * (b[3] - b[1]) * abs(e.prop("scale_x", 0) * e.prop("scale_y", 0))))
    return out


def crossed(body: Body, colors: dict[str, str]) -> list[str]:
    """The colours of the parts over which the brows go when they move."""
    x, y, r = body.face
    zone = x - 2 * r - body.roam[0] / 2, y - 2.7 * r - body.roam[1] / 2, x + 2 * r + body.roam[0] / 2, y - r
    boxes = [(p, bounds(p.d)) for p in body.parts if not p.line]
    return [tone(p.paint, colors) for p, b in boxes if min(b[2], zone[2]) - max(b[0], zone[0]) > r / 2 and min(b[3], zone[3]) - max(b[1], zone[1]) > r / 4]


WARM, READ = 42.0, 0.078                                                       # the hue of a warm shade (terracotta), and how far apart two colours have to be (OKLab) to be told from each other


def brow_tone(c: str, skin: str, others: Sequence[str] = (), read: float = READ) -> str:
    """The colour of the brows: `c` 10 % darker, and warm: its hue turns up to 14 degrees towards terracotta, less the nearer it already is, so that a green goes to olive and a blue to
    periwinkle without turning grey. On what is almost black they are lighter instead. If they would be lost on the skin or on another part that they cross (`crossed`), they go on until they are read: `read` is more for a thin shape."""
    light, chroma, hue = colour.lch("#b5a89d" if pale(c) else c)
    far = (WARM - hue + 180) % 360 - 180
    hue += math.copysign(14 * min(1.0, abs(far) / 60), far)
    dark = colour.grey(skin) < 0.46
    out = max(light, colour.grey(skin)) + 0.24 if dark else light * 0.9
    brow = colour.from_lch(out, chroma * 1.12, hue)
    while 0.24 < out < 0.96 and any(math.dist(colour.oklab(brow), colour.oklab(o)) < read for o in (skin, *others)):
        out += 0.015 if dark else -0.015
        brow = colour.from_lch(out, chroma * 1.12, hue)
    return brow
