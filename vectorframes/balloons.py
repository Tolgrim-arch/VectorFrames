"""How a balloon looks. Where it goes is decided by speech.py; `style=` chooses one of these, and everything else is the same.

    leo.say("¡Pero si lo pagué!", at=1, to=ana, style="comic")          v.balloons = "comic"          # all those of a video on the beat

    suave     white and round, with a soft shadow                    any style, any subject
    papel     cream paper with a brown pencil contour, the name on a label of their colour      the usual one, for any subject
    color     filled with the colour of whoever speaks               two or more who talk: whose is it is seen without reading
    comic     yellow, thick ink, a hard shadow, letters of a comic   news, humour, a blow
    manga     a white oval drawn with a pen of two thicknesses       drama, a dispute
    juego     the box of dialogue of a videogame, with the name, that types      videogames, retro
    nombre    white, with the name on a plate of their colour        serious or not: business, news, interviews
    ficha     a white card with a bar of their colour, the name over what they say, all to the left      business, data, statements
    sobrio    dark blue with a thin line and the name in their colour             money, law, night, a grave subject

Body, tail and contour are one shape: the edge of both is painted first and the inside of both over it. The tail bends and follows the head; the words come one after another.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from vectorframes import colour
from vectorframes.animation import Fn
from vectorframes.elements import Element, Group, Outline, Path, Rect, Text

Point = tuple[float, float]
ROUND = "'Rounded Mplus 1c', 'M PLUS Rounded 1c', Nunito, Inter, sans-serif"
COMIC, PIXEL, PLAIN = f"Bangers, {ROUND}", f"'Jersey 10', {ROUND}", "Inter, 'Helvetica Neue', Arial, sans-serif"
TONES = ("#2f7fc1", "#d9534f", "#2e8b6a", "#8a5cc2", "#c9721f", "#c2478d")       # for whoever has no colour of their own


@dataclass(frozen=True)
class Look:
    """size, row: of the letters, and from one line to the next. pad: air at each side and above, in letters. power: 0, a box with corners of `round` letters; else the exponent of an oval (2 an ellipse, 5 nearly a box).
    edge: px of contour. shadow: (x, y, blur, colour, opacity). tail: width of its root in px, and how much it bends.
    plate: where the name of who speaks goes: "tab" over the edge, "head" inside, over the words, "" nowhere. left: words from the left and not in the middle."""

    size: float
    pad: tuple[float, float]
    fill: str
    ink: str
    line: str = ""
    edge: float = 0.0
    round: float = 0.9
    power: float = 0.0
    row: float = 1.2
    family: str = ""                                                            # "": the letters of the video
    weight: int = 800
    shadow: tuple[float, float, float, str, float] | None = None
    tail: tuple[float, float] = (46.0, 0.22)
    tilt: float = 0.0
    capitals: bool = False
    plate: str = ""
    left: bool = False


LOOKS: dict[str, Look] = {
    "suave": Look(52, (0.82, 0.55), "#ffffff", "#2b2540", "#dfdbe8", 3, 1.05, shadow=(0, 12, 13, "#2b2540", 0.24)),
    "papel": Look(52, (0.95, 0.62), "#fffcf3", "#54433c", "#8b7468", 5.5, power=4.2, tail=(44, 0.3), plate="tab"),
    "color": Look(52, (0.8, 0.52), "#2f7fc1", "#ffffff", round=0.72, tail=(50, 0.2)),
    "comic": Look(66, (0.62, 0.4), "#ffe04a", "#17101f", "#17101f", 8, round=0.16, row=1.06, family=COMIC, weight=400, shadow=(13, 14, 0, "#17101f", 1.0), tail=(62, 0.12), tilt=-2.2, capitals=True),
    "manga": Look(52, (1.25, 1.0), "#ffffff", "#14111a", "#14111a", 4, power=2.5, row=1.16, tail=(36, 0.4)),
    "juego": Look(70, (0.62, 0.42), "#1d1b45", "#ffffff", "#ffffff", 7, round=0.0, row=0.98, family=PIXEL, weight=400, shadow=(0, 12, 0, "#0c0b22", 0.55), tail=(44, 0.0), plate="tab"),
    "nombre": Look(50, (0.8, 0.56), "#ffffff", "#1f2433", "#d5d9e2", 3, round=0.5, family=PLAIN, weight=700, shadow=(0, 11, 13, "#1f2433", 0.24), tail=(44, 0.16), plate="tab"),
    "ficha": Look(49, (0.8, 0.5), "#ffffff", "#1f2433", "#d5d9e2", 3, round=0.28, family=PLAIN, weight=700, shadow=(0, 11, 13, "#1f2433", 0.24), tail=(40, 0.1), plate="head", left=True),
    "sobrio": Look(49, (0.82, 0.52), "#182235", "#f6f7fa", "#8d9ab3", 2.5, round=0.36, family=PLAIN, weight=700, shadow=(0, 11, 14, "#0b1220", 0.34), tail=(42, 0.14), plate="head"),
}
STYLES = ("classic", *LOOKS)                                                    # classic: callouts.balloon
DEFAULT = "papel"                                                               # chosen by the user for its style, with the name (2026-12-26): not changed without asking
UNNAMED = frozenset(["anchor", "bodyguard", "boss", "boy", "crowd", "dad", "dev", "doc", "doctor", "employee", "executive", "extra", "father", "friend", "gamer", "girl", "grandfather", "grandmother", "guy", "host", "kid", "man", "manager", "mom", "mother", "narrator", "nurse", "person", "player", "teenager", "toddler", "user", "woman", "worker"])   # what agents call people in code, not in the video
NAME = 38                                                                       # letters of a name inside the box


def style_of(name: str | None) -> str:
    name = (name or DEFAULT).strip().lower()
    if name not in STYLES:
        raise ValueError(f"no balloon {name!r}: use {', '.join(STYLES)}")
    return name


def _wide(text: str, size: float, look: Look, family: str) -> float:
    from vectorframes.captions import measure

    return measure(text, size, look.weight, look.family or family)


def _rows(text: str, look: Look) -> list[str]:
    return (text.upper() if look.capitals else text).split("\n")


def _tab(style: str, name: str, k: float, family: str) -> Point:
    """Width and height of the name with its plate."""
    look = LOOKS[style]
    if not (look.plate and name):
        return 0.0, 0.0
    size, side, tall = (50, 44, 56) if style == "juego" else (36, 44, 58) if look.plate == "tab" else (NAME, 0, 50)
    return _wide(name, size * k, look, family) + side * k, tall * k


def _rise(style: str, tab: Point) -> float:
    """How much of the plate is over the box."""
    return tab[1] * (0.62 if style == "juego" else 0.5) if LOOKS[style].plate == "tab" else 0.0


def size_of(style: str, text: str, size: float, family: str, name: str = "") -> Point:
    """Width and height of all of it, to find a place for it. size: 50 is the usual one of every style."""
    look, k = LOOKS[style], size / 50
    s, rows = look.size * k, _rows(text, look)
    tab = _tab(style, name, k, family)
    w = max(max(_wide(r, s, look, family) for r in rows) + 2 * look.pad[0] * s, tab[0] + (2 * look.pad[0] * s if look.plate == "head" else 120 * k if look.power else 60 * k))
    return w, s * look.row * len(rows) + 2 * look.pad[1] * s + (_rise(style, tab) if look.plate == "tab" else tab[1])


# ----------------------------------------------------------------------------- whose it is
def readable(tone: str, on: str = "#ffffff", least: float = 4.6) -> str:
    """The same hue, dark enough for white letters."""
    def light(c: str) -> float:
        lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in colour.rgb(c)]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    L, c, h = colour.lch(tone)
    while L > 0.2 and (light(on) + 0.05) / (light(tone) + 0.05) < least:
        L -= 0.01
        tone = colour.from_lch(L, c, h)
    return tone


def tones(people: Sequence[tuple[str, Sequence[str]]]) -> dict[str, str]:
    """A colour for each of those who are in a scene: one that they wear, unless it is grey or somebody before them has one alike. people: (id, their colours, the most visible first)."""
    out: dict[str, str] = {}

    def free(c: str) -> bool:
        _, chroma, hue = colour.lch(c)
        return chroma > 0.035 and all(abs((hue - colour.lch(o)[2] + 180) % 360 - 180) > 38 for o in out.values())
    for who, own in people:
        pick = next((c for c in (*own, *TONES) if c and c.startswith("#") and free(c)), TONES[len(out) % len(TONES)])
        L, c, h = colour.lch(pick)
        out[who] = readable(colour.from_lch(min(0.62, max(0.45, L)), max(0.11, c), h))
    return out


def _bright(tone: str) -> str:
    """The same hue on a dark ground."""
    _, c, h = colour.lch(tone)
    return colour.from_lch(0.82, min(c, 0.11), h)


def title(who: str) -> str:
    """The name that the plate shows for an id: "ana" is Ana; "p1", "extra_2" or "boss" are not a name."""
    return who[:1].upper() + who[1:] if len(who) > 2 and who.isalpha() and who.lower() not in UNNAMED else ""


# ----------------------------------------------------------------------------- the shape
def _oval(w: float, h: float, n: float, dx: float = 0.0, dy: float = 0.0, grow: float = 0.0) -> str:
    a, b, pts = w / 2 + grow, h / 2 + grow, []
    for k in range(72):
        t = math.tau * k / 72
        c, s = math.cos(t), math.sin(t)
        pts.append((dx + a * math.copysign(abs(c) ** (2 / n), c), dy + b * math.copysign(abs(s) ** (2 / n), s)))
    # a smooth curve through the points
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for k in range(72):
        p, q, r, u = pts[k - 1], pts[k], pts[(k + 1) % 72], pts[(k + 2) % 72]
        d += f"C{q[0] + (r[0] - p[0]) / 6:.1f} {q[1] + (r[1] - p[1]) / 6:.1f} {r[0] - (u[0] - q[0]) / 6:.1f} {r[1] - (u[1] - q[1]) / 6:.1f} {r[0]:.1f} {r[1]:.1f}"
    return d + "Z"


def _box(w: float, h: float, r: float) -> str:
    a, b, k = w / 2, h / 2, 0.42 * r                                            # a corner that starts softer than an arc
    r = min(r * 1.15, a, b)
    return (f"M{-a + r:.1f} {-b:.1f}H{a - r:.1f}C{a - k:.1f} {-b:.1f} {a:.1f} {-b + k:.1f} {a:.1f} {-b + r:.1f}V{b - r:.1f}C{a:.1f} {b - k:.1f} {a - k:.1f} {b:.1f} {a - r:.1f} {b:.1f}"
            f"H{-a + r:.1f}C{-a + k:.1f} {b:.1f} {-a:.1f} {b - k:.1f} {-a:.1f} {b - r:.1f}V{-b + r:.1f}C{-a:.1f} {-b + k:.1f} {-a + k:.1f} {-b:.1f} {-a + r:.1f} {-b:.1f}Z")


def _slab(w: float, h: float) -> str:
    """The box of a comic: no side is parallel to another, and all of them swell a little."""
    a, b = w / 2, h / 2
    p = [(-a - 4, -b + 5), (a + 7, -b - 5), (a - 2, b + 3), (-a + 5, b - 2)]
    return (f"M{p[0][0]:.1f} {p[0][1]:.1f}Q0 {-b - 9:.1f} {p[1][0]:.1f} {p[1][1]:.1f}Q{a + 10:.1f} 0 {p[2][0]:.1f} {p[2][1]:.1f}Q0 {b + 10:.1f} {p[3][0]:.1f} {p[3][1]:.1f}Q{-a - 8:.1f} 0 {p[0][0]:.1f} {p[0][1]:.1f}Z")


def _steps(w: float, h: float, u: float) -> str:
    """A box with corners of pixels, two steps of `u`."""
    a, b = w / 2, h / 2
    q = [(a, b - 2 * u), (a - u, b - 2 * u), (a - u, b - u), (a - 2 * u, b - u), (a - 2 * u, b)]
    pts = [*q, *((-x, y) for x, y in reversed(q)), *((-x, -y) for x, y in q), *((x, -y) for x, y in reversed(q))]
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


def _tail(w: float, h: float, look: Look, k: float, tip: Point, round_: float) -> str:
    """The tail to `tip`, everything from the middle of the box. It is born wide and tangent to the side, bends and ends in a point."""
    a, b, wide = w / 2, h / 2, look.tail[0] * k
    n = look.power

    def field(x: float, y: float) -> float:                                     # under 0 inside the box
        if n:
            return (abs(x) / a) ** n + (abs(y) / b) ** n - 1
        r = min(round_, a, b)
        qx, qy = abs(x) - a + r, abs(y) - b + r
        return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r
    tx, ty = tip
    if field(tx, ty) <= 0:
        return "M0 0C0 0 0 0 0 0C0 0 0 0 0 0L0 0Z"
    corner = max(round_, 0.2 * min(a, b)) + 0.7 * wide
    in_x, in_y = max(0.0, a - corner), max(0.0, b - corner)
    rx, ry = min(in_x, max(-in_x, tx * 0.72)), min(in_y, max(-in_y, ty * 0.72))   # it leaves from nearer to the middle than where it goes: it leans
    lo, hi = 0.0, 1.0
    for _ in range(24):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if field(rx + (tx - rx) * m, ry + (ty - ry) * m) < 0 else (lo, m)
    cx, cy = rx + (tx - rx) * lo, ry + (ty - ry) * lo
    gx, gy = field(cx + 0.5, cy) - field(cx - 0.5, cy), field(cx, cy + 0.5) - field(cx, cy - 0.5)
    g = math.hypot(gx, gy) or 1.0
    nx, ny = gx / g, gy / g                                                     # out of the box
    sx, sy = -ny, nx                                                            # along its side
    long = math.hypot(tx - cx, ty - cy)
    half = min(wide / 2, 0.3 * long + 0.2 * wide)
    bend = look.tail[1] * long * (1 if tx <= 0 else -1) * (1 if ny >= 0 else -1)
    deep = 0.45 * wide

    def side(way: float) -> list[Point]:
        flare = 0.55 if look.tail[1] else 0.0
        out = (cx + sx * way * half * (1 + flare) - nx * 1.5, cy + sy * way * half * (1 + flare) - ny * 1.5)
        c1 = (cx + sx * way * half * 0.8 + nx * 0.12 * long, cy + sy * way * half * 0.8 + ny * 0.12 * long)
        c2 = (cx + (tx - cx) * 0.55 + sx * (way * half * 0.34 + bend), cy + (ty - cy) * 0.55 + sy * (way * half * 0.34 + bend))
        if not look.tail[1]:                                                    # straight
            c1, c2 = out, tip
        return [out, c1, c2]
    p, q = side(1), side(-1)
    f = lambda z: f"{z[0]:.1f} {z[1]:.1f}"
    return f"M{f(p[0])}C{f(p[1])} {f(p[2])} {f(tip)}C{f(q[2])} {f(q[1])} {f(q[0])}L{f((q[0][0] - nx * deep, q[0][1] - ny * deep))}L{f((p[0][0] - nx * deep, p[0][1] - ny * deep))}Z"


# ----------------------------------------------------------------------------- how it comes and goes
def _spring(u: float, speed: float, swing: float) -> float:
    return 0.0 if u <= 0 else 1 - math.exp(-speed * u) * math.cos(swing * u)


def _soft(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


COMES: dict[str, Callable[[float], float]] = {
    "suave": lambda u: _spring(u + 0.02, 15, 15), "papel": lambda u: _spring(u + 0.02, 13, 17), "color": lambda u: _spring(u + 0.02, 15, 18),
    "comic": lambda u: 0.0 if u < 0 else 1 + 0.45 * math.exp(-u / 0.045) * math.cos(26 * u), "manga": lambda u: _spring(u + 0.02, 22, 14), "juego": lambda u: 1.0,
    **dict.fromkeys(("nombre", "ficha", "sobrio"), lambda u: 0.88 + 0.12 * _soft(u / 0.22) if u >= 0 else 0.0),     # without a bounce
}
LEAVES = 0.13                                                                    # seconds


def draw(id: str, style: str, text: str, where: Callable[[float], Point], middle: Callable[[float], Point], *, start: float, end: float, size: float = 50, family: str = ROUND,
         tone: str = "", name: str = "") -> Group:
    """where: the end of the tail; middle: of the box, from there. Its origin is the end of the tail: it grows out of whoever speaks and goes back to them.
    tone: the colour of who speaks. Who only knows it later calls `.dye(tone)` on what this returns."""
    look, k = LOOKS[style], size / 50
    s = look.size * k
    rows, tab = _rows(text, look), _tab(style, name, k, family)
    W, H = size_of(style, text, size, family, name)
    top = _rise(style, tab)                                                         # what the plate rises over the box
    w, h = W, H - top
    off = top / 2
    r = min(look.round * s, h / 2)
    mine, fill = tone or TONES[sum(map(ord, id)) % len(TONES)], look.fill
    dyed: list[tuple[Element, str, Callable[[str], str]]] = []                  # what has the colour of who speaks
    body = _oval(w, h, look.power) if look.power else _slab(w, h) if style == "comic" else _steps(w, h, 8 * k) if style == "juego" else _box(w, h, r)

    def tip(t: float) -> Point:
        x, y = middle(t)
        return float(round(-x)), float(round(-y - off))
    kept: dict[Point, str] = {}

    def horn(t: float) -> str:
        p = tip(t)
        if p not in kept:
            kept[p] = _tail(w, h, look, k, p, r)
        return kept[p]

    def both(n: str, paint: dict[str, Any], **kw: Any) -> list[Element]:
        return [Path(f"{id}_{n}t", d=Outline(horn), join="round", **paint, **kw), Path(f"{id}_{n}b", d=body, join="miter" if style == "juego" else "round", **paint, **kw)]
    out: list[Element] = []
    line = {"fill": look.line, "stroke": look.line, "stroke_width": 2 * look.edge * k}
    if look.shadow:
        x, y, blur, shade, much = look.shadow
        hard = {"fill": shade, "stroke": shade, "stroke_width": 2 * look.edge * k} if not blur else {"fill": shade}
        out.append(Group(f"{id}_sh", x=x * k, y=y * k, opacity=much, children=both("s", hard, **({"blur": blur * k} if blur else {}))))
    if style == "color":                                                        # a darker lip under it
        lip, front = Path(f"{id}_lipb", d=body), both("f", {"fill": fill})
        dyed += [(lip, "fill", lambda c: colour.shadow(c, 0.28)), *((e, "fill", str) for e in front)]
        out += [Group(f"{id}_lip", y=9 * k, children=[lip]), *front]
    elif style == "manga":                                                      # thin above, thick below, as a pen that presses
        out += [Path(f"{id}_et", d=Outline(horn), **line), Path(f"{id}_eb", d=_oval(w, h, look.power, 2.5 * k, 4 * k, 6.5 * k), fill=look.line), *both("f", {"fill": fill})]
    else:
        out += [*both("e", line), *both("f", {"fill": fill})]
    if style == "comic":                                                        # printed dots that fade towards the middle
        step, dots = 17 * k, []
        for i in range(math.ceil(w / step) + 1):
            for j in range(4):
                x, y = -w / 2 + i * step + (j % 2) * step / 2, h / 2 - j * step * 0.8 + 2
                far = max(0.0, 1 - j / 4) * min(1.0, max(0.0, (x + w * 0.12) / (w * 0.5)))
                if far > 0.12:
                    q = 7.4 * k * math.sqrt(far)
                    dots.append(f"M{x - q:.1f} {y:.1f}a{q:.1f} {q:.1f} 0 1 0 {2 * q:.1f} 0a{q:.1f} {q:.1f} 0 1 0 {-2 * q:.1f} 0Z")
        if dots:
            out.append(Group(f"{id}_dots", clip=Path(f"{id}_dotc", d=body), children=[Path(f"{id}_dotp", d="".join(dots), fill="#ffb02e")]))
    if style == "juego":
        inner = Path(f"{id}_in", d=_steps(w - 20 * k, h - 20 * k, 6 * k), fill=None, stroke=mine, stroke_width=4 * k, join="miter")
        dyed.append((inner, "stroke", lambda c: colour.mix(look.fill, c, 0.75)))
        out.append(inner)
        if tab[0]:
            tx, ty = -w / 2 + 26 * k + tab[0] / 2, -h / 2 - tab[1] * 0.12
            plate = Path(f"{id}_tabb", d=_steps(*tab, 6 * k), fill=mine, join="miter")
            dyed.append((plate, "fill", str))
            out.append(Group(f"{id}_tab", x=tx, y=ty, children=[Path(f"{id}_tabe", d=_steps(tab[0] + 10 * k, tab[1] + 10 * k, 6 * k), fill=look.line, join="miter"), plate,
                                                              Text(f"{id}_tabt", text=name, size=50 * k, weight=look.weight, family=look.family or family, fill="#ffffff")]))
    if style in ("nombre", "papel") and tab[0]:
        paper = {"stroke": look.line, "stroke_width": look.edge * k} if style == "papel" else {}      # a label with the same pencil line
        plate = Path(f"{id}_tabb", d=_box(*tab, tab[1] * (0.42 if paper else 0.3)), fill=mine, **paper)
        left = 56 * k if paper else 30 * k                                      # after the curve of the corner
        sinks = h / 2 * (1 - (1 - min(1.0, abs(1 - 2 * (left + tab[0] / 2) / w)) ** look.power) ** (1 / look.power)) if paper else 0.0
        dyed.append((plate, "fill", str))
        out.append(Group(f"{id}_tab", x=-w / 2 + left + tab[0] / 2, y=-h / 2 + sinks, children=[plate, Text(f"{id}_tabt", text=name, size=36 * k, weight=look.weight, family=look.family or family, fill="#ffffff")]))
    if look.plate == "head":
        bar = Rect(f"{id}_bar", x=-w / 2 + 6 * k, w=12 * k, h=h, fill=mine)
        if style == "ficha":
            dyed.append((bar, "fill", str))
            out.append(Group(f"{id}_bars", clip=Path(f"{id}_barc", d=body), children=[bar]))
        if tab[0]:
            wide = max(_wide(q, s, look, family) for q in rows)
            title_ = Text(f"{id}_tabt", text=name, x=-max(wide, tab[0]) / 2 + 4 * k if look.left else 0.0, y=-h / 2 + look.pad[1] * s + tab[1] * 0.36, size=NAME * k, weight=look.weight, family=look.family or family, fill=mine, align="start" if look.left else "middle")
            dyed.append((title_, "fill", str if style == "ficha" else _bright))
            out.append(title_)
    down = off * 0.3 if style == "juego" and tab[0] else 0.12 * tab[1] if look.plate == "tab" else tab[1] / 2
    out.append(_words(id, style, look, rows, s, k, family, w, h, start, end, down))
    comes, last, calm = COMES[style], end - LEAVES, style in ("nombre", "ficha", "sobrio")

    def grow(t: float) -> float:
        return max(0.0, comes(t - start)) * (1 - 0.35 * _soft((t - last) / LEAVES))
    tall = (lambda t: grow(t) * _soft((t - start + 0.02) / 0.14)) if style == "juego" else grow
    whole = Group(id, x=Fn(lambda t: where(t)[0]), y=Fn(lambda t: where(t)[1]), scale_x=Fn(grow), scale_y=Fn(tall), opacity=Fn(lambda t: min(1.0, max(0.0, end - t) / 0.09, (t - start + 0.02) / 0.1 if calm else 1.0) if t >= start - 1e-6 else 0.0),
                 children=[Group(f"{id}_box", x=Fn(lambda t: middle(t)[0]), y=Fn(lambda t: middle(t)[1] + off), children=out)])

    def dye(c: str) -> None:
        for e, what, f in dyed:
            setattr(e, what, f(c))
    dye(mine)
    whole.dye = dye                                                             # type: ignore[attr-defined]
    return whole


def _words(id: str, style: str, look: Look, rows: list[str], s: float, k: float, family: str, w: float, h: float, start: float, end: float, down: float) -> Group:
    """The letters. They come in the order in which they are read, and all of them are there long before the balloon leaves."""
    font, kids = look.family or family, []
    y0 = -(len(rows) - 1) / 2 * s * look.row + down
    many = sum(len(r.split()) for r in rows)
    pace, n = min(0.055, 0.35 / max(1, many)), 0
    letters = sum(map(len, rows))
    fast, done = min(0.028, min(0.9, 0.4 * (end - start)) / max(1, letters)), 0
    for i, row in enumerate(rows):
        long, y = _wide(row, s, look, family), y0 + i * s * look.row
        paint = {"size": s, "weight": look.weight, "family": font, "fill": look.ink, "align": "start"}
        if style == "juego":                                                    # it types: a window that opens letter by letter
            stops = [_wide(row[:c], s, look, family) for c in range(len(row) + 1)]
            since = start + 0.12 + done * fast
            shown = lambda t, stops=stops, since=since: stops[min(len(stops) - 1, max(0, int((t - since) / fast) + 1 if t >= since else 0))]
            parts, x = [], 0.0
            for j, part in enumerate(p for p in re.split("(¡)", row) if p):       # in letters of pixels a "¡" on the line is read as an i: it hangs lower
                parts.append(Text(f"{id}_t{i}_{j}", text=part, x=x, y=0.13 * s if part == "¡" else 0.0, **paint))
                x += _wide(part, s, look, family)
            kids.append(Group(f"{id}_g{i}", x=-long / 2, y=y, children=parts,
                              mask=Group(f"{id}_m{i}", children=[Rect(f"{id}_mr{i}", x=Fn(lambda t, f=shown: f(t) / 2), w=1, h=s * 1.3, scale_x=Fn(shown), fill="#ffffff")])))
            done += len(row)
            continue
        x, long = 0.0, max(_wide(r, s, look, family) for r in rows) - 8 * k if look.left else long
        for word in row.split(" "):
            since = start + (0.03 if style == "comic" else 0.07) + n * pace
            seen = lambda t, since=since: _soft((t - since) / 0.13)
            kids.append(Text(f"{id}_t{i}_{n}", text=word, x=x - long / 2, y=Fn(lambda t, y=y, f=seen: y + (1 - f(t)) * 0.28 * s), opacity=Fn(seen), **paint))
            x += _wide(word + " ", s, look, family)
            n += 1
    if style == "juego":                                                        # it is all said: press to go on
        after = start + 0.3 + done * fast
        kids.append(Path(f"{id}_go", d="M-11 -7H11L0 8Z", x=w / 2 - 34 * k, y=Fn(lambda t: h / 2 - 27 * k + (4 * k if (t - after) % 0.7 > 0.35 else 0)), fill="#ffd65a", join="miter", opacity=Fn(lambda t: float(t >= after))).scale(k))
    return Group(f"{id}_words", rotation=look.tilt, children=kids)


__all__ = ["DEFAULT", "LOOKS", "STYLES", "Look", "draw", "readable", "size_of", "style_of", "title", "tones"]
