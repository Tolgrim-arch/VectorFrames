"""What a medical short needs outside the body, in the drawing of vector-irasutoya: a drip, a plaster, drops of water and cards that say yes or no to a thing."""

from __future__ import annotations

import math

from vectorframes.elements import Element, Ellipse, Group, Path, Rect, Text
from vectorframes.irasuto_props import FONT
from vectorframes.pulse.film import Beat

SKIN, EDGE, INK = "#fcc99c", "#e9a36c", "#4a4048"


def drip(id: str, drops: list[float], *, tall: float = 900, medicine: str = "#a4ecff", **kw) -> Group:
    """The stand with its bag of medicine. (x, y) is the floor under it; drops: seconds on which one falls. Its tube starts 62 px to the left and `tall` - 325 above the floor."""
    steel, dark, up = "#b8c4cc", "#8a98a4", -tall
    beat = Beat(lambda t: 1 + 0.05 * math.exp(-min((t - d for d in drops if t >= d - 1e-6), default=9) / 0.1))
    fall = lambda t: min(((t - d + 0.3) / 0.3 for d in drops if d - 0.3 <= t <= d), default=-1)
    return Group(id, children=[
        Path(f"{id}_pole", d=f"M0 0V{up}M-70 {up + 26}V{up}H70V{up + 26}", fill=None, stroke=steel, stroke_width=16),
        Path(f"{id}_foot", d="M-90 0Q0 -44 90 0", fill=None, stroke=dark, stroke_width=18),
        Group(f"{id}_bag", x=-62, y=up + 30, scale_x=beat, children=[
            Rect(f"{id}_b0", x=0, y=108, w=136, h=200, r=26, fill="#eef9ff", stroke="#9fc4d6", stroke_width=6), Path(f"{id}_b1", d="M-58 70Q-20 56 0 70T58 70V176Q58 198 36 198H-36Q-58 198 -58 176Z", fill=medicine),
            Rect(f"{id}_b2", x=0, y=122, w=78, h=54, r=8, fill="#ffffff"), Path(f"{id}_b3", d="M0 104V140M-18 122H18", fill=None, stroke="#e2453c", stroke_width=12)]),
        Rect(f"{id}_ch", x=-62, y=up + 274, w=40, h=74, r=14, fill="#f4fcff", stroke="#9fc4d6", stroke_width=5),
        Ellipse(f"{id}_dp", x=-62, y=Beat(lambda t: up + 250 + 46 * max(0.0, fall(t)) ** 2), rx=9, ry=12, fill="#2b9fdc", opacity=Beat(lambda t: float(fall(t) >= 0))),
    ], **kw)


def plaster(id: str, w: float = 150, *, at: float | None = None, **kw) -> Group:
    """A sticking plaster round (x, y). at: the second on which it lands."""
    h = w * 0.36
    holes = [Ellipse(f"{id}_h{i}{j}", x=w * (0.05 * i), y=h * 0.17 * j, rx=w * 0.012, fill="#c98a5c") for i in (-2, 0, 2) for j in (-1, 1)]
    if at is not None:
        kw |= {"scale_x": (k := Beat(lambda t: 0.0 if t < at - 0.12 else 1 + 1.2 * max(0.0, (at - t) / 0.12) if t < at else 1 - 0.18 * math.exp(-(t - at) / 0.07) * math.cos(28 * (t - at)))), "scale_y": k}
    return Group(id, children=[Rect(f"{id}_b", w=w, h=h, r=h / 2, fill="#eeb486", stroke="#c98a5c", stroke_width=w * 0.025), Rect(f"{id}_p", w=w * 0.34, h=h * 0.86, r=6, fill="#fbdcbc"), *holes], **kw)


def splash(id: str, at: float, *, reach: float = 110, color: str = "#7fd0f5", **kw) -> Group:
    """A drop that falls on (x, y) at `at` seconds and breaks into five."""
    u = lambda t: (t - at) / 0.4
    kids: list[Element] = [Path(f"{id}_d", d="M0 -46C22 -14 28 0 0 14C-28 0 -22 -14 0 -46Z", fill=color, stroke="#3f9ccb", stroke_width=4, y=Beat(lambda t: -420 * max(0.0, (at - t) / 0.28)), opacity=Beat(lambda t: float(at - 0.28 <= t < at)))]
    for k in range(5):
        a = math.radians(-150 + 30 * k)
        kids.append(Ellipse(f"{id}_s{k}", x=Beat(lambda t, a=a: reach * math.cos(a) * max(0.0, u(t))), y=Beat(lambda t, a=a: reach * (math.sin(a) * max(0.0, u(t)) + 1.1 * max(0.0, u(t)) ** 2)), rx=13 - 2 * abs(k - 2), fill=color, stroke="#3f9ccb", stroke_width=3,
                            opacity=Beat(lambda t: float(0 <= u(t) < 1))))
    return Group(id, children=kids, **kw)


def _icon(id: str, kind: str) -> list[Element]:
    p = lambda n, d, **kw: Path(f"{id}_{n}", d=d, **kw)
    if kind == "tie":
        return [p("l", "M-34 -96V92H34V-96Z", fill=SKIN, stroke=EDGE, stroke_width=5), Rect(f"{id}_b", x=0, y=-14, w=88, h=30, r=8, fill="#9b5a34"), Rect(f"{id}_k", x=4, y=-14, w=30, h=40, r=6, fill=None, stroke="#f2c14e", stroke_width=8), p("e", "M44 -22L92 -44L96 -18L46 -4Z", fill="#9b5a34")]
    if kind == "cut":
        return [p("h", "M-78 74L4 -8L24 12L-58 94Z", fill="#5b7fa6"), p("s", "M4 -8L70 -84Q92 -52 62 -22L24 12Z", fill="#dfe8ee", stroke="#9fb0bc", stroke_width=5)]
    if kind == "suck":
        return [p("a", "M-88 -8Q-46 -58 -18 -36Q0 -24 18 -36Q46 -58 88 -8Q46 52 0 52Q-46 52 -88 -8Z", fill="#e8606a"), Ellipse(f"{id}_o", x=0, y=2, rx=40, ry=24, fill="#6a1c30"), p("d", "M0 66C16 88 18 96 0 104C-18 96 -16 88 0 66Z", fill="#7cc46a")]
    if kind == "wash":
        return [p("t", "M-90 -84H10Q52 -84 52 -42V-24H16V-40Q16 -50 6 -50H-90Z", fill="#b8c4cc", stroke="#8a98a4", stroke_width=5), Rect(f"{id}_k", x=-30, y=-98, w=60, h=20, r=8, fill="#8a98a4"),
                *[p(f"d{i}", f"M{x} {y}C{x + 18} {y + 28} {x + 22} {y + 40} {x} {y + 48}C{x - 22} {y + 40} {x - 18} {y + 28} {x} {y}Z", fill="#7fd0f5", stroke="#3f9ccb", stroke_width=4) for i, (x, y) in enumerate(((34, -10), (4, 40), (62, 40)))]]
    if kind == "dry":
        return [p("a", "M-76 -84H76V70Q38 92 0 70T-76 70Z", fill="#fff3d6", stroke="#d8b98a", stroke_width=6), p("b", "M-76 -48H76M-76 30H76", fill=None, stroke="#8fd0c4", stroke_width=14)]
    if kind == "cover":
        return [plaster(f"{id}_pl", 190, rotation=-28)]
    raise ValueError(f"no icon {kind!r}: use tie, cut, suck, wash, dry, cover, or give a list of elements drawn round (0, 0) within 200 px")


def card(id: str, icon: str | list[Element], name: str, at: float, *, ok: bool = False, w: float = 270, **kw) -> Group:
    """A thing to do (ok=True: a green tick) or not to do (a prohibition sign), with its name. It is seen a quarter of a second first and judged at `at`.

    icon: tie, cut, suck, wash, dry, cover, or your own elements round (0, 0), within 200 px. Three of 270 fit in the frame, at x = 215, 540, 865."""
    born, bounce = at - 0.25, lambda q: 1 + 0.14 * math.exp(-q / 0.08) * math.cos(26 * q)
    grow = Beat(lambda t: 0 if t < born - 0.1 else min(1.0, (t - born + 0.1) / 0.1) * bounce(max(0.0, t - born)))
    late = Beat(lambda t: 1.7 - 0.7 * min(1.0, max(0.0, (t - at + 0.08) / 0.08)))
    if ok:
        judged = [Ellipse(f"{id}_nr", x=92, y=-112, rx=46, fill="#3fae5a", stroke="#ffffff", stroke_width=8), Path(f"{id}_nx", d="M70 -112L86 -94L114 -128", fill=None, stroke="#ffffff", stroke_width=13)]
    else:
        judged = [Ellipse(f"{id}_nr", rx=104, fill=None, stroke="#e2352c", stroke_width=20), Path(f"{id}_nx", d="M-72 -72L72 72", fill=None, stroke="#e2352c", stroke_width=20)]
    mark = Group(f"{id}_no", y=-22, opacity=Beat(lambda t: float(t >= at - 0.08)), scale_x=late, scale_y=late, children=judged)
    size = min(46.0, 46 * 9 / max(1, len(name)))
    return Group(id, scale_x=grow, scale_y=grow, children=[Rect(f"{id}_p", y=16, w=w, h=w + 40, r=44, fill="#ffffff", stroke=INK, stroke_width=8), Group(f"{id}_i", y=-22, scale_x=0.9, scale_y=0.9, children=_icon(id, icon) if isinstance(icon, str) else icon),
                                                          mark, Text(f"{id}_name", text=name, y=130, size=size, weight=800, family=FONT, fill=INK)], **kw)


__all__ = ["card", "drip", "plaster", "splash"]
