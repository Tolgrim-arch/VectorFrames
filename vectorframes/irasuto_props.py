"""Things and places for the style vector-irasutoya: flat colour, one darker line of the same colour inside, a grey contour only around what is white.

    screen = laptop("pc", 420, x=540, y=1200, screen=[Text(...)])
    talk = bubble("b1", 620, 260, "¿Otra vez?", x=540, y=420, tail=(-120, 190))

`id` first and the width in px second; (x, y) is the middle of what floats and the floor under what stands. All of them accept rotation, scale and opacity.
Real logos and interfaces are not drawn here: load the official file (`svgfile.load_svg`) and put it in `screen=` or on a `sign`.
"""

from __future__ import annotations

import math
import random
from typing import Any

from vectorframes import colour
from vectorframes.animation import loop
from vectorframes.drawing import curve, place, soft, tube
from vectorframes.elements import Element, Ellipse, Gradient, Group, Path, Rect, Text
from vectorframes.faces import _Cycle
from vectorframes.irasuto import WHITE_LINE, _twinkle, ink, pale, sparkle

Q = "corner"
FONT = "'Rounded Mplus 1c', 'M PLUS Rounded 1c', Nunito, 'Arial Rounded MT Bold', Inter, sans-serif"
YELLOW, STEEL, PAPER, WOOD, GREEN = "#fbc93d", "#8d99a6", "#ffffff", "#c89058", "#7fb86a"


class _Kit:
    """Draws the parts of one thing in units of a width of 100, with their ids."""

    def __init__(self, id: str, w: float, **kw: Any) -> None:
        self.id, self.k, self.kw, self.els, self.n = id, w / 100, kw, [], 0

    def _name(self) -> str:
        self.n += 1
        return f"{self.id}_{self.n}"

    def fill(self, d: str, c: str, edge: bool | None = None) -> _Kit:
        """edge: the grey contour; by default, only when the colour is almost white."""
        line = {"stroke": WHITE_LINE if pale(c) else ink(c), "stroke_width": 2.2} if (pale(c) if edge is None else edge) else {}
        self.els.append(Path(self._name(), d=d, fill=c, **line))
        return self

    def box(self, x: float, y: float, w: float, h: float, c: str, r: float = 3, edge: bool | None = None) -> _Kit:
        """x, y: its middle."""
        return self.fill(soft([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], r), c, edge)

    def dot(self, x: float, y: float, r: float, c: str, ry: float | None = None) -> _Kit:
        self.els.append(Ellipse(self._name(), x=x, y=y, rx=r, ry=ry, fill=c, **({"stroke": WHITE_LINE, "stroke_width": 2.2} if pale(c) else {})))
        return self

    def line(self, d: str, c: str, w: float = 2.4) -> _Kit:
        self.els.append(Path(self._name(), d=d, fill=None, stroke=c, stroke_width=w))
        return self

    def add(self, *els: Element) -> _Kit:
        """Elements in px, not in units of the thing."""
        self.els.append(Group(self._name(), children=list(els)).scale(1 / self.k))
        return self

    def done(self, grip: str = "", **held: Any) -> Group:
        """grip and what follows: how a hand takes it, as in `Irasuto.hold`; mirror=True if the other hand needs it turned round."""
        g = Group(self.id, children=[Group(f"{self.id}_in", children=self.els).scale(self.k)], **self.kw)
        if grip:
            g.held = {"grip": grip, **held}
        return g


def _on(screen: Any) -> list[Element]:
    return [] if screen is None else [screen] if isinstance(screen, Element) else list(screen)


# ----------------------------------------------------------------------------- machines
def laptop(id: str, w: float = 360, color: str = STEEL, *, back: bool = False, screen: Any = None, **kw: Any) -> Group:
    """On the floor of (x, y). back: seen from behind, for somebody who works at it. screen: elements in px around the middle of the screen, about 0.78 x 0.46 of w."""
    k = _Kit(id, w, **kw)
    if back:
        return k.box(0, -31, 88, 58, color, 6).dot(0, -32, 5, colour.light(color, 0.6)).box(0, -2, 100, 5, ink(color), 2).done()
    k.box(0, -35, 88, 60, color, 6).box(0, -35, 80, 51, "#eaf4fa", 3, False)
    return k.add(*[Group(f"{id}_scr", y=-35 * k.k, children=_on(screen))]).fill(soft([(-44, -5), (44, -5), (54, 3), (-54, 3)], 2.5), colour.light(color, 0.25)).line("M-40 -1H40", ink(color), 2).done()


def monitor(id: str, w: float = 420, color: str = "#4c5560", *, screen: Any = None, glass: str = "#eaf4fa", **kw: Any) -> Group:
    """On the floor of (x, y). The middle of the screen is 0.5 w above it."""
    k = _Kit(id, w, **kw)
    k.fill(soft([(-9, -22), (9, -22), (12, -3), (-12, -3)], 2), ink(color)).box(0, -2, 40, 5, color, 2.5).box(0, -50, 100, 64, color, 5).box(0, -50, 91, 54, glass, 2.5, False)
    return k.add(Group(f"{id}_scr", y=-50 * k.k, children=_on(screen))).done()


def phone(id: str, w: float = 90, color: str = "#4c5560", *, screen: Any = None, glass: str = "#eaf4fa", **kw: Any) -> Group:
    k = _Kit(id, w, **kw).box(0, 0, 100, 188, color, 16).box(0, -2, 86, 158, glass, 5, False)
    return k.add(*_on(screen)).done("card")


def server(id: str, w: float = 220, color: str = "#6b7885", *, n: int = 4, alarm: bool = False, **kw: Any) -> Group:
    """A rack on the floor of (x, y), about 1.9 w tall with four units. alarm: its lights are red."""
    h = 42
    k = _Kit(id, w, **kw).box(0, -(n * h + 12) / 2, 100, n * h + 12, color, 6)
    for j in range(n):
        y = -(n * h + 6) + h * j + h / 2
        k.box(0, y, 88, h - 7, colour.light(color, 0.55), 4).line(f"M-34 {y - 6}H4M-34 {y + 3}H4", ink(color), 3)
        for q, c in enumerate(("#e2453c",) * 2 if alarm else ("#7cc46a", YELLOW)):
            k.els.append(Ellipse(f"{id}_l{j}{q}", x=20 + 15 * q, y=y - 1, rx=4.6, fill=c, opacity=loop((0, 1), (0.25 + 0.13 * ((j * 2 + q) % 4), 0.35, "hold"), (0.55 + 0.17 * ((j + q) % 3), 1, "hold"))))
    return k.done()


def gamepad(id: str, w: float = 260, color: str = "#6fa8d6", **kw: Any) -> Group:
    k = _Kit(id, w, **kw).fill(curve([(-30, -28), (0, -25), (30, -28), (46, -8), (50, 24), (38, 32), (22, 12), (0, 10), (-22, 12), (-38, 32), (-50, 24), (-46, -8)]), color)
    k.fill(soft([(-31, -18), (-24, -18), (-24, -11), (-17, -11), (-17, -4), (-24, -4), (-24, 3), (-31, 3), (-31, -4), (-38, -4), (-38, -11), (-31, -11)], 1.5), ink(color))
    for x, y, c in ((28, -16, "#e8606a"), (36, -8, YELLOW), (20, -8, "#7cc46a"), (28, 0, "#ffffff")):
        k.els.append(Ellipse(k._name(), x=x, y=y, rx=4.4, fill=c))
    return k.line("M-6 -12H-1M4 -12H9", ink(color), 3).done("pad", to=(0, -92))


def console(id: str, w: float = 300, color: str = "#4c5560", **kw: Any) -> Group:
    """A box under a television, on the floor of (x, y)."""
    return _Kit(id, w, **kw).box(0, -13, 100, 26, color, 5).line("M-40 -13H-6", ink(color), 3).dot(34, -13, 4, "#7cc46a").box(12, -13, 22, 6, ink(color), 2).done()


# ----------------------------------------------------------------------------- paper, money, tools
def sheet(id: str, w: float = 200, *, lines: int = 5, color: str = PAPER, title: str = "", **kw: Any) -> Group:
    k = _Kit(id, w, **kw).fill(soft([(-50, -66), (30, -66), (50, -46), (50, 66), (-50, 66)], 3), color, True).fill("M30 -66V-46H50Z", colour.mix(WHITE_LINE, "#ffffff", 0.5), False)
    if title:
        k.els.append(Text(f"{id}_t", text=title, x=-2, y=-44, size=15, weight=800, family=FONT, fill="#4a4a52"))
    for j in range(lines):
        k.line(f"M-36 {-20 + 15 * j}H{36 if j % 3 != 2 else 8}", WHITE_LINE, 3)
    return k.done("sheet")


def folder(id: str, w: float = 240, color: str = "#f5c65a", **kw: Any) -> Group:
    return _Kit(id, w, **kw).fill(soft([(-50, -36), (-14, -36), (-6, -27), (50, -27), (50, 36), (-50, 36)], 4), ink(color)).box(0, 7, 100, 58, color, 4).done("sheet")


def parcel(id: str, w: float = 260, color: str = "#d3a26a", *, label: str = "", open: bool = False, **kw: Any) -> Group:
    """A cardboard box on the floor of (x, y)."""
    k = _Kit(id, w, **kw)
    if open:
        k.fill("M-44 -58L-60 -78L-14 -72L0 -58ZM44 -58L60 -78L14 -72L0 -58Z", colour.light(color, 0.3)).box(0, -54, 88, 10, ink(color), 1)
    k.box(0, -29, 92, 58, color, 2)
    if not open:
        k.box(0, -29, 14, 58, colour.light(color, 0.5), 0.5)
    if label:
        k.box(0, -24, 64, 24, "#fff6e2", 2, False).els.append(Text(f"{id}_t", text=label, y=-24, size=min(16, 98 / max(4, len(label))), weight=800, family=FONT, fill="#5a4632"))
    return k.done("edge")


def coin(id: str, w: float = 110, sign: str = "$", **kw: Any) -> Group:
    k = _Kit(id, w, **kw).dot(0, 0, 50, "#dfa52a").dot(0, 0, 41, YELLOW)
    k.els.append(Text(f"{id}_t", text=sign, y=2, size=54, weight=800, family=FONT, fill="#c98a1c"))
    return k.done("pinch")


def bill(id: str, w: float = 220, color: str = "#a9cf9a", sign: str = "$", **kw: Any) -> Group:
    k = _Kit(id, w, **kw).box(0, 0, 100, 48, color, 3).box(0, 0, 90, 38, colour.light(color, 0.5), 2).dot(0, 0, 14, color)
    k.els.append(Text(f"{id}_t", text=sign, y=1, size=20, weight=800, family=FONT, fill=ink(ink(color))))
    return k.done("pinch", by=(0.84, 0.9))


def magnifier(id: str, w: float = 200, color: str = "#6b7885", **kw: Any) -> Group:
    return _Kit(id, w, **kw).line("M20 20L56 56", "#a8683c", 13).line("M20 20L27 27", ink(color), 11).dot(-8, -8, 36, color).dot(-8, -8, 28, "#dff0fa").line("M-26 -12Q-23 -25 -10 -27", "#ffffff", 5).done("grip", by=(0.87, 0.87), angle=33, mirror=True)


def bulb(id: str, w: float = 150, *, lit: bool = True, **kw: Any) -> Group:
    k = _Kit(id, w, **kw)
    if lit:
        k.line("".join(f"M{math.sin(a) * 56:.1f} {-12 - math.cos(a) * 56:.1f}L{math.sin(a) * 70:.1f} {-12 - math.cos(a) * 70:.1f}" for a in (math.radians(v) for v in (-90, -45, 0, 45, 90))), "#f2a33a", 6)
    k.fill(curve([(0, -52), (34, -36), (38, -4), (20, 22), (15, 36, Q), (-15, 36, Q), (-20, 22), (-38, -4), (-34, -36)]), "#ffe27a" if lit else "#e6e9ec").line("M-9 34L-11 6L0 14L11 6L9 34", "#d99a2a" if lit else WHITE_LINE, 3)
    return k.box(0, 44, 28, 16, STEEL, 4).line("M-12 44H12", ink(STEEL), 2.5).done()


def trophy(id: str, w: float = 200, color: str = YELLOW, **kw: Any) -> Group:
    """On the floor of (x, y)."""
    k = _Kit(id, w, **kw).line("M-28 -96C-58 -96 -50 -56 -22 -58M28 -96C58 -96 50 -56 22 -58", ink(color), 7).fill(curve([(-32, -104, Q), (32, -104, Q), (28, -66), (0, -44), (-28, -66)]), color).box(0, -36, 12, 20, ink(color), 2)
    return k.box(0, -22, 38, 9, color, 3).box(0, -9, 50, 18, "#8a5a3a", 3).line("M-20 -94Q-20 -74 -12 -64", "#fff3c0", 5).done("tray")


def lock(id: str, w: float = 150, color: str = YELLOW, *, open: bool = False, **kw: Any) -> Group:
    return _Kit(id, w, **kw).line("M-24 -6V-30C-24 -62 24 -62 24 -30" + ("V-26" if open else "V-6"), STEEL, 11).box(0, 22, 78, 60, color, 9).dot(0, 16, 8, ink(ink(color))).line("M0 18V36", ink(ink(color)), 6).done()


def clock(id: str, w: float = 200, color: str = "#e8606a", *, minute: Any = 0, hour: Any = 90, **kw: Any) -> Group:
    """minute, hour: degrees of each hand from the twelve, numbers or animations."""
    k = _Kit(id, w, **kw).dot(0, 0, 50, color).dot(0, 0, 41, PAPER)
    k.line("".join(f"M{math.sin(a) * 35:.1f} {-math.cos(a) * 35:.1f}L{math.sin(a) * 31:.1f} {-math.cos(a) * 31:.1f}" for a in (math.tau * n / 12 for n in range(12))), "#8a8f96", 2.6)
    k.els += [Path(f"{id}_h", d="M0 0V-17", fill=None, stroke="#4a4a52", stroke_width=5.5, rotation=hour), Path(f"{id}_m", d="M0 0V-28", fill=None, stroke="#4a4a52", stroke_width=4, rotation=minute)]
    return k.dot(0, 0, 3.6, "#4a4a52").done()


def bug(id: str, w: float = 120, color: str = "#e2453c", **kw: Any) -> Group:
    """An insect with six legs that move: the error in a program."""
    k = _Kit(id, w, **kw)
    for n, s in enumerate((-1, 1)):
        k.els.append(Path(f"{id}_g{n}", d="".join(f"M{s * 24} {y}L{s * 44} {y + dy}L{s * 50} {y + dy + 12}" for y, dy in ((-10, -12), (8, 0), (24, 10))), fill=None, stroke="#3a2a2e", stroke_width=5, rotation=loop((0, -5 * s), (0.12, 5 * s), (0.24, -5 * s))))
    k.line("M-8 -38Q-12 -52 -22 -54M8 -38Q12 -52 22 -54", "#3a2a2e", 4).dot(0, -28, 19, "#3a2a2e", 15).fill(curve([(0, -28), (28, -12), (32, 14), (0, 42), (-32, 14), (-28, -12)]), color).line("M0 -26V40", "#3a2a2e", 3.5)
    for x, y in ((-15, -4), (15, -4), (-14, 17), (14, 17)):
        k.dot(x, y, 5.5, "#3a2a2e")
    return k.done()


def fire(id: str, w: float = 160, **kw: Any) -> Group:
    """On the floor of (x, y)."""
    k = _Kit(id, w, **kw)
    big, small = curve([(0, -118, Q), (22, -78), (34, -88, Q), (48, -40), (32, -4), (0, 0), (-32, -4), (-48, -40), (-34, -70, Q), (-22, -62)]), curve([(4, -66, Q), (22, -32), (16, -5), (0, 0), (-16, -5), (-22, -30)])
    k.els += [Path(f"{id}_a", d=big, fill="#f0713a", scale_y=loop((0, 1), (0.18, 1.07), (0.36, 0.97), (0.5, 1)), rotation=loop((0, -2), (0.25, 2), (0.5, -2))), Path(f"{id}_b", d=small, fill="#ffd04a", scale_y=loop((0, 1), (0.15, 0.9), (0.33, 1.1), (0.5, 1)))]
    return k.done()


# ----------------------------------------------------------------------------- for the animals of irasuto_pets
def ball(id: str, w: float = 70, color: str = "#e8606a", **kw: Any) -> Group:
    """Around its middle, so it can roll: rotation=."""
    return _Kit(id, w, **kw).dot(0, 0, 50, color).line("M-46 -20C-18 -4 -18 26 -34 37M46 20C18 4 18 -26 34 -37", "#ffffff", 7).done()


def yarn(id: str, w: float = 90, color: str = "#e88aa6", **kw: Any) -> Group:
    """A ball of wool, around its middle."""
    return _Kit(id, w, **kw).dot(0, 0, 50, color).line("M-38 -30C-8 -34 30 -10 40 26M-48 -8C-20 -14 18 10 26 40M-10 -48C18 -44 44 -24 48 2M-40 28C-20 40 6 34 22 12", ink(color), 3.4).done()


def bone(id: str, w: float = 90, color: str = "#fff6e6", **kw: Any) -> Group:
    """Around its middle."""
    d = curve([(-30, -9, Q), (30, -9, Q), (34, -21), (47, -18), (48, -5), (42, 0), (48, 5), (47, 18), (34, 21), (30, 9, Q), (-30, 9, Q), (-34, 21), (-47, 18), (-48, 5), (-42, 0), (-48, -5), (-47, -18), (-34, -21)])
    return _Kit(id, w, **kw).fill(d, color, True).done()


def carrot(id: str, w: float = 110, color: str = "#f08a3c", **kw: Any) -> Group:
    """Lying, with its leaves on the left; around its middle."""
    k = _Kit(id, w, **kw)
    for y, a in ((-10, -14), (0, 0), (10, 14)):
        k.fill(curve([(-26, 0), (-42, y - 5), (-54, y + a * 0.4), (-42, y + 5)]), GREEN)
    return k.fill(curve([(-28, -14), (0, -11), (52, 0), (0, 12), (-28, 14), (-34, 0)]), color).line("M-14 -12Q-10 -6 -12 0M4 10Q7 5 5 -1M22 -6Q24 -2 22 2", ink(color), 2.6).done()


def bowl(id: str, w: float = 130, color: str = "#6fa8d6", *, food: str = "#a9713c", **kw: Any) -> Group:
    """On the floor of (x, y)."""
    return _Kit(id, w, **kw).fill(curve([(-34, -30), (-14, -42), (14, -42), (34, -30), (0, -24)]), food).fill(soft([(-38, -32), (38, -32), (50, 0), (-50, 0)], 7), color).line("M-37 -31H37", ink(color), 4).done()


def cup(id: str, w: float = 70, color: str = "#ffffff", **kw: Any) -> Group:
    """On the table of (x, y)."""
    return _Kit(id, w, **kw).line("M33 -68C74 -71 74 -13 31 -17", WHITE_LINE if pale(color) else ink(color), 9).fill(soft([(-40, -84), (36, -84), (32, 0), (-36, 0)], 9), color).done("handle", by=(0.955, 0.5), mirror=True)


# ----------------------------------------------------------------------------- furniture and outdoors, on the floor of (x, y)
def desk(id: str, w: float = 700, color: str = WOOD, *, h: float = 0.36, panel: bool = True, **kw: Any) -> Group:
    """h: its height as a part of w. panel: closed in front, so whoever sits behind needs no legs."""
    k = _Kit(id, w, **kw)
    t = 100 * h
    if panel:
        k.box(0, -t / 2, 92, t, colour.shadow(color, 0.5, warm=True), 1)
    else:
        k.box(-43, -t / 2, 4, t, colour.shadow(color, 0.5, warm=True), 1).box(43, -t / 2, 4, t, colour.shadow(color, 0.5, warm=True), 1)
    return k.box(0, -t, 100, 5, color, 1.4).done()


def chair(id: str, w: float = 170, color: str = "#6fa8d6", *, side: int = 1, **kw: Any) -> Group:
    """Its seat is 0.62 w above the floor. side: where the knees of who sits point."""
    k = _Kit(id, w, **kw).line(f"M{-30 * side} -58L{-34 * side} -3M{28 * side} -58L{32 * side} -3", STEEL, 7).line(f"M{-34 * side} -58L{-40 * side} -124", STEEL, 7)
    return k.box(0, -62, 82, 13, color, 6).fill(place(soft([(-8, -36), (7, -36), (8, 34), (-7, 34)], 7), -41 * side, -112, rotation=-5 * side), color).done()


def bench(id: str, w: float = 520, color: str = WOOD, **kw: Any) -> Group:
    """Its seat is 0.24 w above the floor."""
    return _Kit(id, w, **kw).box(-36, -11, 4, 22, STEEL, 1).box(36, -11, 4, 22, STEEL, 1).box(0, -24, 100, 6, color, 2).box(0, -42, 100, 7, color, 2).box(0, -52, 100, 7, color, 2).line("M-36 -26V-54M36 -26V-54", STEEL, 3).done()


def plant(id: str, w: float = 150, **kw: Any) -> Group:
    k = _Kit(id, w, **kw)
    leafy = lambda a, L: place(curve([(0, 0, Q), (-13, -L * 0.45), (0, -L, Q), (13, -L * 0.45)]), 0, -36, rotation=a)
    for a, L in ((-58, 58), (58, 56), (-30, 76), (30, 78), (0, 90)):
        k.fill(leafy(a, L), GREEN if abs(a) != 30 else ink(GREEN))
    return k.fill(soft([(-26, -40), (26, -40), (20, 0), (-20, 0)], 3), "#d98a5a").box(0, -39, 58, 9, ink("#d98a5a"), 3).done()


def tree(id: str, w: float = 260, color: str = GREEN, *, seed: int = 1, **kw: Any) -> Group:
    r = random.Random(seed)
    pts = [(math.cos(a) * 46 * r.uniform(0.94, 1.08), -100 + math.sin(a) * 50 * r.uniform(0.94, 1.08)) for a in (math.tau * n / 8 for n in range(8))]
    return _Kit(id, w, **kw).fill(soft([(-8, -62), (8, -62), (11, 0), (-11, 0)], 2), "#a8764a").fill(curve(pts), color).line("M-20 -106Q-14 -98 -6 -104M10 -86Q17 -78 24 -85M2 -128Q9 -121 16 -127", ink(color), 3.4).done()


def building(id: str, w: float = 320, h: float = 2.0, color: str = "#b9c9d8", *, sign: str = "", sign_color: str = "#e8606a", glass: str = "#eaf6fd", **kw: Any) -> Group:
    """h: its height in widths. sign: a name over the door (for a real logo, put its file over it)."""
    t = 100 * h
    k = _Kit(id, w, **kw).box(0, -t / 2, 100, t, color, 2).box(0, -t, 106, 7, ink(color), 1.5)
    y = -t + 20
    while y < -62:
        for x in (-31, 0, 31):
            k.box(x, y + 4, 19, 17, glass, 1.5, False)
        y += 30
    k.box(0, -15, 28, 30, "#7f94a8", 1.5).line("M0 -29V-1", "#eaf6fd", 2)
    if sign:
        k.box(0, -42, 84, 17, sign_color, 3).els.append(Text(f"{id}_t", text=sign, y=-41.5, size=min(12, 118 / max(5, len(sign))), weight=800, family=FONT, fill="#ffffff"))
    return k.done()


def cloud(id: str, w: float = 260, color: str = "#ffffff", **kw: Any) -> Group:
    return _Kit(id, w, **kw).fill("M-32 18A17 17 0 0 1 -34 -15A20 20 0 0 1 -6 -24A22 22 0 0 1 28 -14A16 16 0 0 1 32 18Z", color, False).done()


def sun(id: str, w: float = 200, **kw: Any) -> Group:
    k = _Kit(id, w, **kw)
    k.els.append(Path(f"{id}_r", d="".join(f"M{math.cos(a) * 36:.1f} {math.sin(a) * 36:.1f}L{math.cos(a) * 48:.1f} {math.sin(a) * 48:.1f}" for a in (math.tau * n / 10 for n in range(10))), fill=None, stroke="#f79a4a", stroke_width=6, rotation=loop((0, 0), (12, 360, "linear"))))
    return k.dot(0, 0, 28, "#f9804a").done()


def flower(id: str, w: float = 90, color: str = "#f28bab", **kw: Any) -> Group:
    k = _Kit(id, w, **kw)
    for n in range(5):
        a = math.radians(72 * n - 90)
        k.dot(math.cos(a) * 26, math.sin(a) * 26, 22, color)
    return k.dot(0, 0, 13, "#fff1c4" if not pale(color) else YELLOW).done()


# ----------------------------------------------------------------------------- words and signs
def envelope(id: str, w: float = 120, color: str = PAPER, *, seal: str = "#e8606a", **kw: Any) -> Group:
    """A letter. In the beak of a pigeon: `carry=envelope("e", 60, y=20)`."""
    a, b = w / 2, w * 0.33
    return Group(id, children=[Rect(f"{id}_b", w=w, h=2 * b, r=w * 0.03, fill=color, stroke=WHITE_LINE, stroke_width=max(2.0, w * 0.025)), Path(f"{id}_f", d=f"M{-a} {-b}L0 {b * 0.24:.1f}L{a} {-b}", fill=None, stroke=WHITE_LINE, stroke_width=max(2.0, w * 0.025)), Ellipse(f"{id}_s", y=b * 0.16, rx=w * 0.085, fill=seal)], **kw)


# ----------------------------------------------------------------------------- for a hand: `ana.hold(mic("m", 44))`
def mic(id: str, w: float = 46, color: str = "#4a5560", **kw: Any) -> Group:
    """`hold(mic("m"))` takes it to the mouth."""
    return _Kit(id, w, **kw).fill(soft([(-24, -34), (24, -34), (15, 120), (-15, 120)], 10), color).dot(0, -66, 46, "#c3cbd2").line("M-34 -86Q0 -72 34 -86M-43 -62Q0 -46 43 -62", "#97a2ab", 6).box(0, -28, 60, 18, YELLOW, 7).done("grip", by=(0.5, 0.66), angle=-16, to="mouth")


def pen(id: str, w: float = 118, color: str = "#3f8fc4", **kw: Any) -> Group:
    """Its tip looks down and to the left. `hold(pen("p"))` takes it as to write."""
    return _Kit(id, w, **kw).fill("M-50 50L-40 24L-24 40Z", "#f3dcc0").fill("M-50 50L-46.500 41L-41 46.500Z", "#3a3236").fill("M-40 24L32 -48L48 -32L-24 40Z", color).fill("M22 -38L32 -48L48 -32L38 -22Z", ink(color)).done("pen", by=(0.36, 0.64), mirror=True)


def book(id: str, w: float = 130, color: str = "#d9606a", *, open: bool = False, **kw: Any) -> Group:
    """Shut, or `open=True` with its pages to us: `hold(book("b", open=True))`."""
    if open:
        page = lambda s: f"M0 -26Q{s * 24} -40 {s * 47} -30V32Q{s * 24} 24 0 36Z"
        k = _Kit(id, w, **kw).fill("M-52 -30Q-24 -38 0 -26Q24 -38 52 -30V40Q24 32 0 42Q-24 32 -52 40Z", color)
        return k.fill(page(-1), PAPER, True).fill(page(1), PAPER, True).line("".join(f"M{x} {y}Q{x + 14} {y - 4} {x + 28} {y}" for x in (-39, 11) for y in (-14, 0, 14)), WHITE_LINE, 3).done("sheet")
    k = _Kit(id, w, **kw).fill(soft([(-40, -54), (40, -54), (40, 54), (-40, 54)], 5), color).box(0, 47, 74, 9, PAPER, 2).box(-33, 0, 10, 108, ink(color), 3)
    return k.box(6, -20, 46, 24, colour.light(color, 0.6), 3).done("sheet")


def cane(id: str, h: float = 158, color: str = WOOD, **kw: Any) -> Group:
    """A walking stick of h px: `hold(cane("c"))` puts its foot on the floor and the hand on top."""
    dark = ink(color)
    return _Kit(id, h / 1.58, **kw).line("M0 -4V139", color, 9).line("M-26 -2Q0 -13 27 -1", dark, 14).box(0, 14, 13, 8, YELLOW, 2).box(0, 141, 14, 10, "#4a4048", 3).done("grip", by=(0.5, 0.03), stands=True)


def bottle(id: str, w: float = 52, color: str = "#f0b95a", *, milk: float = 0.7, **kw: Any) -> Group:
    """A baby's bottle, held round the middle. milk: how full it is, from 0 to 1. `to="mouth"` for who drinks it."""
    top = 92 - 118 * max(0.0, min(1.0, milk))
    k = _Kit(id, w, **kw).fill(curve([(-13, -62), (-15, -84), (-7, -106), (0, -112), (7, -106), (15, -84), (13, -62)]), "#f3b7a0").fill(soft([(-42, -34), (42, -34), (46, 100), (-46, 100)], 16), "#eef8fd")
    if milk > 0:
        k.fill(soft([(-34, top), (34, top), (37, 91), (-37, 91)], 9), "#fffaf0", False)
    return k.box(0, -48, 94, 30, color, 8).line("M14 -4H34M20 20H35M14 44H36M20 68H36", "#9fc4d6", 5).done("wrap", by=(0.93, 0.7), angle=-10, mirror=True)


def swaddle(id: str, w: float = 190, color: str = "#fbd3dc", *, skin: str = "#ffd2ab", hair_color: str = "#4a342c", awake: bool = False, **kw: Any) -> Group:
    """A newborn in its blanket: `mum.hold(swaddle("bebe"))` carries it in both arms. On the floor of (x, y), so it can also lie in a cot."""
    line, k = ink(color), _Kit(id, w, **kw)
    k.fill(curve([(-49, -30), (-44, -52), (-26, -61), (-4, -55), (22, -44), (44, -30), (50, -15), (42, -3), (14, 0), (-22, 0), (-43, -8)]), color)
    k.dot(-23, -32, 21.5, skin, 20).line("M-26 -50Q-19 -58 -16 -51Q-18 -46 -22 -49", hair_color, 1.8)
    if awake:
        k.dot(-31, -31, 1.9, "#2a2024", 2.5).dot(-15, -31, 1.9, "#2a2024", 2.5)
    else:
        k.line("M-34.5 -31Q-31 -28 -27.5 -31M-18.5 -31Q-15 -28 -11.5 -31", "#2a2024", 1.6)
    k.dot(-36, -24.5, 3.6, colour.mix(skin, "#f2705f", 0.42)).dot(-10, -24.5, 3.6, colour.mix(skin, "#f2705f", 0.42)).line("M-26 -23Q-23 -20 -20 -23", "#c4405a", 1.5)
    k.fill(curve([(-46, -13), (-34, -10), (-22, -11), (-6, -20), (2, -36), (6, -50, Q), (30, -40), (46, -28), (50, -15), (42, -3), (14, 0), (-22, 0), (-43, -7)]), colour.light(color, 0.35))
    return k.line("M4 -46C-2 -22 -16 -10 -42 -12M8 -30Q22 -14 44 -13", line, 1.8).done("edge", by=(0.9, 0.86), to=(0, -92))


def bag(id: str, w: float = 120, color: str = "#e7b04f", **kw: Any) -> Group:
    """A shopping bag that hangs from the hand: (x, y) is its handle. `hold(bag("b"))`."""
    return _Kit(id, w, **kw).line("M-20 34C-20 -10 20 -10 20 34", ink(color), 7).fill(soft([(-44, 30), (44, 30), (50, 130), (-50, 130)], 6), color).fill("M-44 30H44L45 44H-45Z", ink(color)).done("hang")


def flag(id: str, w: float = 150, color: str = "#e8606a", **kw: Any) -> Group:
    """A small one, to wave: `hold(flag("f"))`."""
    return _Kit(id, w, **kw).line("M-46 -60V78", "#a8683c", 7).fill(curve([(-46, -60, Q), (-14, -68), (18, -56), (50, -64, Q), (50, -4, Q), (18, 4), (-14, -8), (-46, 0, Q)]), color).dot(-46, -63, 6, YELLOW).done("grip", by=(0.045, 0.82), angle=6, mirror=True)


def egg(id: str, w: float = 60, color: str = "#fff3e2", **kw: Any) -> Group:
    """It stands on (x, y)."""
    d = curve([(0, -w * 1.26), (w * 0.4, -w * 0.78), (w * 0.46, -w * 0.32), (0, 0), (-w * 0.46, -w * 0.32), (-w * 0.4, -w * 0.78)])
    return Group(id, children=[Path(f"{id}_b", d=d, fill=color, stroke=ink(color), stroke_width=max(2.0, w * 0.045))], **kw)


def hay(id: str, w: float = 260, color: str = "#eccb6b", **kw: Any) -> Group:
    """A heap of hay on (x, y). `eggs` in it make a nest."""
    a = w / 2
    d = curve([(-a, 0, Q), (-a * 0.94, -a * 0.34), (-a * 0.5, -a * 0.66), (0, -a * 0.78), (a * 0.52, -a * 0.62), (a * 0.95, -a * 0.3), (a, 0, Q)])
    r = random.Random(len(id) + round(w))
    straw = "".join(f"M{x:.0f} {y:.0f}l{r.uniform(-0.2, 0.2) * a:.0f} {r.uniform(-0.12, 0.12) * a:.0f}" for x, y in ((r.uniform(-0.75, 0.75) * a, -r.uniform(0.1, 0.5) * a) for _ in range(16)))
    ends = "".join(f"M{x * a:.0f} {y * a:.0f}l{dx * a:.0f} {dy * a:.0f}" for x, y, dx, dy in ((-0.6, -0.55, -0.1, -0.12), (-0.2, -0.72, -0.05, -0.14), (0.25, -0.7, 0.08, -0.13), (0.7, -0.45, 0.13, -0.09), (-0.9, -0.2, -0.13, -0.04), (0.92, -0.18, 0.12, -0.03)))
    return Group(id, children=[Path(f"{id}_e", d=ends, fill=None, stroke=color, stroke_width=w * 0.022), Path(f"{id}_b", d=d, fill=color), Path(f"{id}_s", d=straw, fill=None, stroke=ink(color), stroke_width=w * 0.014)], **kw)


def fence(id: str, w: float = 1080, h: float = 190, color: str = "#fffdf8", *, gap: float = 150, **kw: Any) -> Group:
    """Posts and two rails, on (x, y). A bird stands on the upper rail at y - 0.82 h."""
    line = {"fill": color, "stroke": ink(color), "stroke_width": 3.5}
    n = max(2, round(w / gap) + 1)
    post = lambda x: soft([(x - h * 0.09, 0), (x - h * 0.09, -h * 0.9), (x, -h), (x + h * 0.09, -h * 0.9), (x + h * 0.09, 0)], h * 0.03)
    rails = [Rect(f"{id}_r{k}", y=-h * v, w=w, h=h * 0.13, r=h * 0.03, **line) for k, v in enumerate((0.755, 0.36))]
    return Group(id, children=[*rails, *[Path(f"{id}_p{k}", d=post(-w / 2 + w * (k + 0.5) / n), **line) for k in range(n)]], **kw)


def branch(id: str, w: float = 700, color: str = "#a9794f", *, side: int = 1, leaf: str = GREEN, **kw: Any) -> Group:
    """A branch that enters from one side of the frame, (x, y) its free end; birds stand on it at that height. side 1: it comes from the right."""
    d = tube([(0, 6), (side * w * 0.3, 12), (side * w * 0.65, 8), (side * w, 30)], (w * 0.012, w * 0.022, w * 0.03, w * 0.045))
    twigs = "".join(f"M{side * w * a:.0f} 10Q{side * w * (a - 0.03):.0f} {-s * w * 0.05:.0f} {side * w * (a - 0.09):.0f} {-s * w * 0.075:.0f}" for a, s in ((0.26, -1), (0.56, 1), (0.82, -1)))
    leaves = [(-0.01, 0.0, 200), (0.03, 0.03, 120), (0.16, 0.085, 150), (0.19, 0.06, 95), (0.46, -0.08, 215), (0.49, -0.055, 285), (0.72, 0.085, 150), (0.76, 0.055, 80)]
    shape = curve([(0, 0, Q), (w * 0.028, -w * 0.02), (w * 0.075, 0, Q), (w * 0.028, w * 0.02)])
    sway = lambda a, k: loop((0, a - 4), (1.3 + 0.1 * k, a + 4, "sine_in_out"), (2.6 + 0.2 * k, a - 4, "sine_in_out"))
    return Group(id, children=[Path(f"{id}_t", d=twigs, fill=None, stroke=color, stroke_width=w * 0.014), Path(f"{id}_b", d=d, fill=color), *[Path(f"{id}_l{k}", d=shape, x=side * w * x, y=w * y + 6, rotation=sway(a if side > 0 else 180 - a, k), fill=leaf if k % 2 else colour.shadow(leaf, 0.14)) for k, (x, y, a) in enumerate(leaves)]], **kw)


def barn(id: str, w: float = 420, color: str = "#d6564c", *, roof: str = "#8a5a48", **kw: Any) -> Group:
    """A red barn with its white cross door, on (x, y)."""
    a, h = w / 2, w * 0.56
    wall = [(-a * 0.9, 0), (-a * 0.9, -h), (-a * 0.56, -h * 1.45), (0, -h * 1.7), (a * 0.56, -h * 1.45), (a * 0.9, -h), (a * 0.9, 0)]
    line = {"fill": None, "stroke": "#fff7ee", "stroke_width": w * 0.022}
    top = [(-a * 1.02, -h * 0.94), (-a * 0.6, -h * 1.5), (0, -h * 1.78), (a * 0.6, -h * 1.5), (a * 1.02, -h * 0.94)]
    d, t = w * 0.19, h * 0.86
    planks = "".join(f"M{x * a:.0f} 0V{-h * (0.98 + 0.5 * (1 - abs(x))):.0f}" for x in (-0.7, -0.5, 0.5, 0.7))
    return Group(id, children=[Path(f"{id}_w", d=soft(wall, 4), fill=color), Path(f"{id}_p", d=planks, fill=None, stroke=ink(color), stroke_width=w * 0.008, opacity=0.6), Rect(f"{id}_d", y=-t / 2, w=2 * d, h=t, fill=ink(color)),
                               Path(f"{id}_x", d=f"M{-d:.1f} 0V{-t:.1f}H{d:.1f}V0M{-d:.1f} 0L{d:.1f} {-t:.1f}M{d:.1f} 0L{-d:.1f} {-t:.1f}", **line), Path(f"{id}_o", d=place("M-1 0V-1A1 1 0 0 1 1 -1V0Z", 0, -h * 1.12, sx=w * 0.075, sy=w * 0.075), fill="#5a3a38", stroke="#fff7ee", stroke_width=w * 0.018),
                               Path(f"{id}_r", d="M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in top), fill=None, stroke=roof, stroke_width=w * 0.05)], **kw)


def title(id: str, text: str, size: float = 110, color: str = "#e8606a", *, edge: str = "#ffffff", halo: float = 0.2, **kw: Any) -> Group:
    """Rounded letters with a wide pale border, as on a hand-made poster. One line per `\\n`."""
    rows, out = text.split("\n"), []
    for layer, more in (("e", {"fill": edge, "stroke": edge, "stroke_width": size * halo}), ("f", {"fill": color})):
        out += [Text(f"{id}_{layer}{n}", text=row, y=(n - (len(rows) - 1) / 2) * size * 1.16, size=size, weight=800, family=FONT, **more) for n, row in enumerate(rows)]
    return Group(id, children=out, **kw)


def bubble(id: str, w: float = 520, h: float = 240, text: str = "", *, kind: str = "speech", tail: tuple[float, float] | None = None, size: float = 60, color: str = "#4a4048", inside: Any = None, **kw: Any) -> Group:
    """kind: speech, thought (a cloud with little circles) or shout (spikes). tail: the point, from the middle of the bubble, to which it goes."""
    if kind not in ("speech", "thought", "shout"):
        raise ValueError(f"no bubble {kind!r}: use speech, thought, shout")
    a, b = w / 2, h / 2
    line = {"fill": "#ffffff", "stroke": WHITE_LINE, "stroke_width": 7}
    tx, ty = tail or (0, 0)
    out: list[Element] = []
    if kind == "speech":
        n = 40
        ring = [(a * math.copysign(abs(math.cos(t)) ** 0.62, math.cos(t)), b * math.copysign(abs(math.sin(t)) ** 0.62, math.sin(t))) for t in (math.tau * k / n for k in range(n))]
        if tail:
            near = min(range(n), key=lambda k: math.dist((ring[k][0] / a, ring[k][1] / b), _unit(tx / a, ty / b)))
            ring[near] = (tx, ty, Q)
            for k in (-1, 1):
                ring[(near + k) % n] = (*ring[(near + k) % n], Q)
        out.append(Path(f"{id}_b", d=curve(ring), **line))
    elif kind == "shout":
        n = 26
        out.append(Path(f"{id}_b", d=soft([(math.cos(t) * a * (1.0 if k % 2 else 1.24), math.sin(t) * b * (1.0 if k % 2 else 1.34)) for k, t in ((k, math.tau * k / n) for k in range(n))], 5), **line))
    else:
        # round lobes along an ellipse, one arc for each
        n = max(8, round((a + b) / 58))
        pts = [(math.cos(math.tau * k / n + 0.2) * a, math.sin(math.tau * k / n + 0.2) * b) for k in range(n)]
        d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        for k in range(n):
            p, q = pts[k], pts[(k + 1) % n]
            r = math.dist(p, q) * 0.56
            d += f"A{r:.1f} {r:.1f} 0 0 1 {q[0]:.1f} {q[1]:.1f}"
        out.append(Path(f"{id}_b", d=d + "Z", **line))
        if tail:
            ux, uy = _unit(tx / a, ty / b)
            sx, sy = ux * a * 1.12, uy * b * 1.2
            out += [Ellipse(f"{id}_o{k}", x=sx + (tx - sx) * u, y=sy + (ty - sy) * u, rx=r, **line) for k, (u, r) in enumerate(((0.25, 24), (0.65, 16), (1.0, 10)))]
    if text:
        rows = text.split("\n")
        out += [Text(f"{id}_t{n}", text=row, y=(n - (len(rows) - 1) / 2) * size * 1.18, size=size, weight=800, family=FONT, fill=color) for n, row in enumerate(rows)]
    return Group(id, children=[*out, *_on(inside)], **kw)


def _unit(x: float, y: float) -> tuple[float, float]:
    n = math.hypot(x, y) or 1.0
    return x / n, y / n


def sparkles(id: str, w: float = 600, h: float = 400, n: int = 6, color: str = YELLOW, *, seed: int = 1, **kw: Any) -> Group:
    """Stars that light up by turns around the edge of a box."""
    r, out = random.Random(seed), []
    for k in range(n):
        a = math.tau * (k + r.uniform(-0.2, 0.2)) / n
        out.append(Path(f"{id}_s{k}", x=math.cos(a) * w / 2, y=math.sin(a) * h / 2, d=sparkle(r.uniform(22, 44)), fill=color).scale(_Cycle(1.6, r.random(), lambda u: 0.3 + 0.8 * _twinkle(u))))
    return Group(id, children=out, **kw)


def petals(id: str, w: float = 1080, h: float = 1920, n: int = 14, color: str = "#f7b0c6", *, seed: int = 1, period: float = 7.0, **kw: Any) -> Group:
    """Petals that fall slowly over a box; the loop closes every `period` seconds."""
    r, out = random.Random(seed), []
    d = curve([(0, 17, Q), (-13, 0), (-5, -16), (0, -10, Q), (5, -16), (13, 0)])
    for k in range(n):
        x, sway, turn = r.uniform(-w / 2, w / 2), r.uniform(20, 60), r.uniform(-180, 180)
        out.append(Path(f"{id}_p{k}", x=_Cycle(period, r.random(), lambda u, x=x, s=sway: x + s * math.sin(4 * math.pi * u) - 60 * u), y=0, rotation=_Cycle(period, 0, lambda u, t=turn: t + 360 * u), d=d, fill=color).scale(r.uniform(0.8, 1.5)))
        out[-1].y = _Cycle(period, out[-1].x.phase, lambda u: -h / 2 - 40 + (h + 80) * u)
    return Group(id, children=out, **kw)


# ----------------------------------------------------------------------------- places, 1080 x 1920 by default
def stage(id: str = "stage", color: str = "#fdeef0", floor: str | None = None, *, y: float = 1410, w: float = 1080, h: float = 1920, dots: bool = True) -> Group:
    """One pale colour with big faint dots and, if `floor` is given, a floor: the page on which the figures stand."""
    out: list[Element] = [Rect(f"{id}_bg", x=w / 2, y=h / 2, w=w, h=h, fill=color)]
    if dots:
        d = "".join(f"M{x + (75 if n % 2 else 0) - 13} {yy}a13 13 0 1 0 26 0a13 13 0 1 0 -26 0Z" for n, yy in enumerate(range(60, int(h), 130)) for x in range(0, int(w) + 80, 150))
        out.append(Path(f"{id}_dots", d=d, fill="#ffffff", opacity=0.6))
    if floor:
        out.append(Rect(f"{id}_fl", x=w / 2, y=(y + h) / 2, w=w, h=h - y, fill=floor))
    return Group(id, children=out)


def room(id: str = "room", wall: str = "#fdf3dd", floor: str = "#e3bd8c", *, y: float = 1410, w: float = 1080, h: float = 1920, window: bool = True, night: bool = False) -> Group:
    """Wall, boards and a window with curtains."""
    out: list[Element] = [Rect(f"{id}_wall", x=w / 2, y=y / 2, w=w, h=y, fill=wall), Rect(f"{id}_fl", x=w / 2, y=(y + h) / 2, w=w, h=h - y, fill=floor), Rect(f"{id}_sk", x=w / 2, y=y - 12, w=w, h=24, fill=ink(wall)),
                          Path(f"{id}_bo", d="".join(f"M0 {y + 90 + 110 * n}H{w}M{(170 + 430 * n) % w:.0f} {y + (90 + 110 * (n - 1) if n else 0)}V{y + 90 + 110 * n}" for n in range(int((h - y) / 110) + 1)), fill=None, stroke=ink(floor), stroke_width=4, opacity=0.6)]
    if window:
        x, top, a, b = w * 0.72, y - 860, 200, 190
        sky = Gradient(("#2f3f6f", "#5a6aa0") if night else ("#a8dbf5", "#e2f4fc"), angle=90)
        out += [Rect(f"{id}_wf", x=x, y=top, w=2 * a + 40, h=2 * b + 40, r=10, fill="#ffffff", stroke=WHITE_LINE, stroke_width=6), Rect(f"{id}_wo", x=x, y=top, w=2 * a, h=2 * b, fill=sky),
                *([Ellipse(f"{id}_moon", x=x + 90, y=top - 80, rx=38, fill="#fff0b8")] if night else [cloud(f"{id}_cl", 190, x=x - 60, y=top - 40)]), Path(f"{id}_wx", d=f"M{x} {top - b}V{top + b}M{x - a} {top}H{x + a}", fill=None, stroke="#ffffff", stroke_width=12)]
        cur = "#f5a9b8"
        side = lambda s: curve([(x + s * (a + 46), top - b - 40, Q), (x + s * 96, top - b - 40, Q), (x + s * 130, top - 20), (x + s * (a - 8), top + b + 20, Q), (x + s * (a + 46), top + b + 20, Q)])
        out += [Path(f"{id}_c{s + 1}", d=side(s), fill=cur) for s in (-1, 1)] + [Path(f"{id}_cl{s + 1}", d=f"M{x + s * (a + 14)} {top - b - 30}V{top + b + 8}M{x + s * 160} {top - b - 30}Q{x + s * 176} {top} {x + s * (a - 4)} {top + b * 0.6}", fill=None, stroke=ink(cur), stroke_width=5) for s in (-1, 1)]
        out.append(Rect(f"{id}_rod", x=x, y=top - b - 44, w=2 * a + 150, h=16, r=8, fill="#b98252"))
    return Group(id, children=out)


def town(id: str = "town", sky: str = "#cdeafa", *, y: float = 1410, w: float = 1080, h: float = 1920, seed: int = 1, night: bool = False) -> Group:
    """Sky, clouds that drift, a row of houses, trees and a pavement."""
    r, sky = random.Random(seed), "#3d4a7a" if night else sky
    out: list[Element] = [Rect(f"{id}_sky", x=w / 2, y=h / 2, w=w, h=h, fill=sky)]
    out += [cloud(f"{id}_c{n}", s, "#ffffff" if not night else "#5f6c9c", x=loop((0, x), (9, x + 34, "sine_in_out"), (18, x, "sine_in_out")), y=yy) for n, (x, yy, s) in enumerate(((190, 300, 300), (850, 190, 360), (620, 520, 230)))]
    far, colors, x, n = colour.mix(sky, "#8fb0c8", 0.5), ("#f6cfae", "#bcd6e6", "#f4e2a0", "#cfe0b4", "#efbcc0"), -70.0, 0
    out.append(Path(f"{id}_far", d=curve([(-50, y - 260, Q), (170, y - 420), (430, y - 330), (720, y - 470), (1010, y - 350), (w + 60, y - 420, Q), (w + 60, y, Q), (-50, y, Q)]), fill=far))
    while x < w:
        b = r.uniform(210, 280)
        c = colors[(n + seed) % len(colors)]
        c = colour.mix(c, sky, 0.6) if night else colour.mix(c, sky, 0.12)
        out.append(building(f"{id}_b{n}", b, r.uniform(1.4, 2.5), c, x=x + b / 2, y=y - 34, glass="#ffe08a" if night else "#eaf6fd"))
        x, n = x + b + r.uniform(18, 70), n + 1
    out += [tree(f"{id}_t{k}", 170, GREEN if not night else "#4a6f6a", seed=k + seed, x=tx, y=y - 24) for k, tx in enumerate((120, 560, 985))]
    ground = "#e9dcc6" if not night else "#8a86a0"
    out += [Rect(f"{id}_g", x=w / 2, y=(y - 34 + h) / 2, w=w, h=h - y + 34, fill=ground), Rect(f"{id}_k", x=w / 2, y=y - 28, w=w, h=12, fill=ink(ground))]
    return Group(id, children=out)


def field(id: str = "field", sky: str = "#dff2fb", grass: str = "#bfe0a0", *, y: float = 1410, w: float = 1080, h: float = 1920, farm: bool = True, seed: int = 1) -> Group:
    """Sky, clouds, soft hills and grass, for the animals of the country. farm: a barn and a white fence behind."""
    r = random.Random(seed)
    out: list[Element] = [Rect(f"{id}_sky", x=w / 2, y=h / 2, w=w, h=h, fill=sky)]
    out += [cloud(f"{id}_c{n}", s, x=loop((0, x), (9, x + 34, "sine_in_out"), (18, x, "sine_in_out")), y=yy) for n, (x, yy, s) in enumerate(((w * 0.2, y * 0.2, 280), (w * 0.8, y * 0.13, 340), (w * 0.52, y * 0.36, 220)))]
    top = y - 210
    hill = lambda pts, c, n: Path(f"{id}_h{n}", d=curve([(-60, y, Q), *pts, (w + 60, y, Q)]), fill=c)
    out += [hill([(-60, top - 90, Q), (w * 0.2, top - 190), (w * 0.52, top - 80), (w * 0.82, top - 230), (w + 60, top - 130, Q)], colour.mix(grass, sky, 0.62), 0), hill([(-60, top - 10, Q), (w * 0.3, top - 50), (w * 0.68, top + 6), (w + 60, top - 60, Q)], colour.mix(grass, sky, 0.3), 1)]
    if farm:
        out += [tree(f"{id}_t", 210, x=w * 0.92, y=top + 26, seed=seed), barn(f"{id}_barn", 380, x=w * 0.24, y=top + 24)]
    out.append(Rect(f"{id}_g", x=w / 2, y=(top + h) / 2, w=w, h=h - top, fill=grass))
    if farm:
        out.append(fence(f"{id}_f", w + 80, 130, x=w / 2, y=top + 62))
    blades = "".join(f"M{bx:.0f} {by:.0f}l-7 -20M{bx + 8:.0f} {by:.0f}v-25M{bx + 16:.0f} {by:.0f}l7 -19" for bx, by in ((r.uniform(20, w - 40), top + 110 + (h - top - 130) * (k + r.random()) / 16) for k in range(16)))
    out.append(Path(f"{id}_bl", d=blades, fill=None, stroke=colour.shadow(grass, 0.22), stroke_width=5))
    return Group(id, children=out)


def pond(id: str = "pond", water: str = "#a5d9ea", *, y: float = 1300, w: float = 1080, h: float = 1920, sky: str = "#e3f4fb", shore: str = "#bfe0a0") -> Group:
    """Water from the middle of the picture to its bottom, with a green shore behind. `y` is the surface under the animal that swims: use the same `y` for it."""
    top = y - 170
    out: list[Element] = [Rect(f"{id}_sky", x=w / 2, y=h / 2, w=w, h=h, fill=sky), cloud(f"{id}_c0", 300, x=loop((0, w * 0.24), (9, w * 0.24 + 34, "sine_in_out"), (18, w * 0.24, "sine_in_out")), y=y * 0.2), cloud(f"{id}_c1", 230, x=loop((0, w * 0.78), (9, w * 0.78 + 28, "sine_in_out"), (18, w * 0.78, "sine_in_out")), y=y * 0.32)]
    out += [Path(f"{id}_far", d=curve([(-60, top, Q), (-60, top - 190, Q), (w * 0.25, top - 250), (w * 0.6, top - 160), (w * 0.86, top - 230), (w + 60, top - 170, Q), (w + 60, top, Q)]), fill=colour.mix(shore, sky, 0.5)), Rect(f"{id}_sh", x=w / 2, y=top - 40, w=w, h=150, fill=shore), Rect(f"{id}_w", x=w / 2, y=(top + h) / 2, w=w, h=h - top, fill=water)]
    reeds = [(w * a, top + 14, t) for a, t in ((0.05, 190), (0.09, 240), (0.13, 170), (0.9, 220), (0.95, 180))]
    for k, (x, yy, tall) in enumerate(reeds):
        out.append(Group(f"{id}_r{k}", x=x, y=yy, rotation=loop((0, -2.5), (1.6 + 0.2 * k, 2.5, "sine_in_out"), (3.2 + 0.4 * k, -2.5, "sine_in_out")), children=[Path(f"{id}_r{k}s", d=f"M0 0V{-tall}M0 -10Q-14 {-tall * 0.4:.0f} -34 {-tall * 0.62:.0f}", fill=None, stroke="#7fae6a", stroke_width=7), Rect(f"{id}_r{k}h", y=-tall + 6, w=19, h=62, r=9, fill="#96643f")]))
    glint = lambda n, x, yy, a: Path(f"{id}_g{n}", d=f"M{-a} 0Q{-a / 2} -9 0 0T{a} 0", fill=None, stroke="#ffffff", stroke_width=6, opacity=0.6, y=yy, x=loop((0, x - 12), (1.7 + 0.2 * n, x + 12, "sine_in_out"), (3.4 + 0.4 * n, x - 12, "sine_in_out")))
    out += [glint(n, w * x, top + (h - top) * v, 46) for n, (x, v) in enumerate(((0.22, 0.12), (0.7, 0.09), (0.86, 0.36), (0.14, 0.52), (0.55, 0.66), (0.3, 0.86), (0.82, 0.84)))]
    return Group(id, children=out)


__all__ = ["bag", "ball", "barn", "bench", "bill", "bone", "book", "bottle", "bowl", "branch", "bubble", "bug", "building", "bulb", "cane", "carrot", "chair", "clock", "cloud", "coin", "console", "cup", "desk", "egg", "envelope", "fence", "field", "fire", "flag", "flower", "folder", "gamepad", "hay", "laptop", "lock", "magnifier", "mic", "monitor", "parcel", "pen", "petals", "phone", "plant", "pond", "room", "server", "sheet", "sparkles", "stage", "sun", "swaddle", "title", "town", "tree", "trophy", "yarn"]
