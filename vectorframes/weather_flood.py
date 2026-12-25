"""Water in a flat scene, what falls into it, and things that float. In a lit place the water is real: `p.flood(level)` in place_water.py. Used by `weather("flood")`, and alone:

    tide("sea", keys((0, 1700), (3, 1250, "smooth")))                          # its surface rises to y = 1250: put it over the things that it covers
    dropped(word, at=1.4, surface=1250)                                        # the word falls into the water, splashes and floats: do not add it to the scene again
    stall.afloat(duck("d"), x=0.7, z=3.6, tall=0.3)                            # duck, crate, paper_boat, lifebuoy: 200 px high, their origin at the middle of the base
"""

from __future__ import annotations

import copy
import math
import random
from collections.abc import Callable
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim
from vectorframes.colour import mix
from vectorframes.elements import Element, Ellipse, Gradient, Group, Outline, Path, Rect
from vectorframes.pathmath import place as put
from vectorframes.place_water import RIVER
from vectorframes.weather import CROWN, RIPPLE, H, W, _Of

TAU = math.tau


def _val(v: Any, t: float) -> float:
    return v.value(t) if isinstance(v, Anim) else v(t) if callable(v) else float(v)


def _wave(x: float, t: float, k: int) -> float:
    return 0.55 * math.sin(x / (150 + 34 * k) + 1.7 * t + 1.9 * k) + 0.3 * math.sin(x / (83 + 13 * k) - 1.2 * t + k) + 0.15 * math.sin(x / 47 + 2.6 * t + 2 * k)


def tide(id: str, level: Any, *, w: float = W, h: float = H, color: str = RIVER, foam: str = "#f4fbfb", swell: float = 15, clear: float = 0.2, rows: int = 3, more: float = 60, seed: int = 1, **kw: Any) -> Group:
    """A body of water seen from the side. level: y of its surface, which can be an `Anim`. swell: px of its waves. clear: 0 to 1, how much is seen of what is under it. rows: waves one before another, the nearest lower and darker."""
    r, g = random.Random(seed), Group(id, **kw)
    deep, n = colour.shadow(color, 0.42), 30

    def line(k: int, t: float, up: float = 0.0) -> list[tuple[float, float]]:
        y = _val(level, t) + 40 * k * (0.7 + 0.3 * k)
        return [(x, y + up + swell * (1 + 0.3 * k) * _wave(x + 37 * k, t, k)) for x in (-more + (w + 2 * more) * i / n for i in range(n + 1))]

    def body(k: int) -> Callable[[float], str]:
        return lambda t: "M" + "L".join(f"{x:.0f} {y:.1f}" for x, y in line(k, t)) + f"L{w + more:.0f} {h + 80:.0f}L{-more:.0f} {h + 80:.0f}Z"

    def crest(k: int, thick: float) -> Callable[[float], str]:
        def d(t: float) -> str:                                                # a thread of foam, thicker where the wave is high
            a = line(k, t)
            b = [(x, y + thick * (0.35 + 0.65 * max(0.0, -_wave(x + 37 * k, t, k)) * 1.6)) for x, y in a]
            return "M" + "L".join(f"{x:.0f} {y:.1f}" for x, y in (*a, *reversed(b))) + "Z"
        return d

    for k in range(rows):
        tone = mix(mix(color, "#ffffff", 0.12), deep, k / max(1, rows - 1) * 0.62)
        g.add(Path(f"{id}_{k}", d=Outline(body(k)), fill=tone, opacity=1 - clear if k == 0 else 0.55), Path(f"{id}_{k}f", d=Outline(crest(k, 13 - 3 * k)), fill=mix(foam, tone, 0.2 * k), opacity=0.9 - 0.2 * k))
    for i in range(13):                                                        # light on its waves, longer the nearer
        u, x0, v, ph = (i + r.random()) / 13, r.uniform(0, w), r.uniform(14, 46), r.uniform(0, TAU)
        L = 60 + 190 * u
        g.add(Path(f"{id}_s{i}", d=f"M{-L:.0f} 0Q{-L * .3:.0f} {-9 - 7 * u:.0f} {L * .2:.0f} {-3:.0f}T{L:.0f} 0Q{L * .4:.0f} {5 + 5 * u:.0f} {-L * .1:.0f} {4 + 3 * u:.0f}T{-L:.0f} 0Z", fill=foam, x=_Of(lambda t, x0=x0, v=v, L=L: (x0 + v * t + L) % (w + 2 * L) - L),
                   y=_Of(lambda t, u=u, ph=ph: _val(level, t) + 70 + u * 620 + 7 * math.sin(1.3 * t + ph)), opacity=_Of(lambda t, u=u, ph=ph: 0.12 + 0.3 * max(0.0, math.sin(0.9 * t + ph)) * (1 - 0.4 * u)), scale_x=_Of(lambda t, ph=ph: 0.85 + 0.15 * math.sin(1.7 * t + ph))))
    g.add(Rect(f"{id}_d", x=w / 2, y=_Of(lambda t: _val(level, t) + 160 + (h - _val(level, t)) / 2), w=w + 2 * more, h=h, fill=Gradient(((0, deep, 0), (1, deep, 0.6)))))
    return g


class _Drop(Group):
    """What `dropped` returns: it knows at which second it touches the water."""

    hit: float = 0.0


def dropped(el: Element, at: float, surface: Any, *, x: float | None = None, color: str = RIVER, foam: str = "#f4fbfb", under: float = 0.3, drift: float = 14, size: float = 1.0) -> Group:
    """An element comes loose, falls into the water, goes under and comes up to float: `surface` is the y of the water there, a number, an `Anim` or a function of t. under: how much of it stays below. x: where it ends, by itself where it was.
    drift: px per second with the current. size: how large it is when it floats. Do not add the element to the scene again."""
    if el.x is None or isinstance(el.x, Anim) or isinstance(el.y, Anim):
        raise ValueError(f"{el.id!r} moves by itself: put it in a Group that stands still, Group('box', x=..., y=..., children=[...]), and give the group")
    x0, y0 = float(el.x), float(el.y)
    box = el._outer_box() or (x0 - 100, y0 - 50, x0 + 100, y0 + 50)
    tall, wide, low = (box[3] - box[1]) * size, (box[2] - box[0]) * size, box[3] - y0
    x1, pull = x0 if x is None else x, 4200.0
    fall = math.sqrt(2 * max(1.0, _val(surface, at + 0.5) - y0 - low) / pull)
    hit = at + fall

    def go(t: float) -> tuple[float, float, float, float]:
        """x, y of its middle, degrees, size."""
        if t < at:
            k = max(0.0, (t - at + 0.45) / 0.45)
            return x0 + 4 * k * math.sin(66 * t), y0, 3.2 * k * k + 1.4 * k * math.sin(51 * t), 1.0
        if t < hit:
            u = t - at
            return x0 + (x1 - x0) * 0.5 * u / fall, y0 + pull * u * u / 2, 3.2 + 7 * u / fall, 1 + (size - 1) * u / fall
        v = t - hit
        rest = tall * (under - 0.5)                                            # its middle when it floats, over the surface
        dive = (tall * 0.9 + 60) * math.exp(-2.6 * v) * math.cos(5.2 * v)
        s = _val(surface, t)
        start = _val(surface, hit) - low * size
        y = s + rest + dive + 7 * math.sin(1.8 * v)
        k = min(1.0, v / 0.16)
        return x0 + (x1 - x0) * (0.5 + 0.5 * (1 - math.exp(-1.6 * v))) + drift * v, start + (y - start) * k, 10.2 * math.exp(-1.1 * v) * math.cos(4.1 * v) + 3.4 * math.sin(1.5 * v), size

    times = [at - 0.45, at, hit, hit + 0.3, hit + 0.6]
    g = _Drop(f"{el.id}_drop")
    g.hit = hit
    big = max(900.0, wide)

    def half(tag: str, clip: str, opacity: Any) -> Group:
        """What is over the surface, or under it: the cut goes with the water and the element moves inside."""
        twin = copy.deepcopy(el)
        for e in twin.iter():
            e.id = f"{e.id}{tag}"
        twin.x = twin.y = 0.0
        inner = Group(f"{el.id}_m{tag}", x=_Of(lambda t: go(t)[0], times), y=_Of(lambda t: go(t)[1] - _val(surface, t), times), rotation=_Of(lambda t: go(t)[2], times), children=[twin]).scale(_Of(lambda t: go(t)[3], times))
        return Group(f"{el.id}_h{tag}", y=_Of(lambda t: _val(surface, t), times), clip=Path(f"{el.id}_c{tag}", d=clip), children=[inner], opacity=opacity)

    k = max(1.0, wide / 260)
    ring = _Of(lambda t: go(t)[0], times)
    for i in range(4):                                                         # rings: a wide one at once, then those of its rocking
        born, trip = hit + (0, 0.16, 0.9, 1.7)[i], (1.3, 1.5, 2.0, 2.2)[i]
        age = lambda t, born=born, trip=trip, i=i: (t - born) / trip if i < 2 or t < born else ((t - born) / trip) % 1.0
        g.add(Path(f"{el.id}_r{i}", d=RIPPLE, rule="evenodd", fill=foam, x=ring, y=_Of(lambda t: _val(surface, t) + 4, times), opacity=_Of(lambda t, age=age: 0.8 * (1 - age(t)) ** 1.4 if 0 <= age(t) < 1 else 0.0, times), scale_x=_Of(lambda t, age=age, i=i: k * (1.3 + (3.6 if i < 2 else 1.4) * max(0.0, min(1.0, age(t))) ** 0.6), times),
                   scale_y=_Of(lambda t, age=age, i=i: k * (0.8 + (2.4 if i < 2 else 0.8) * max(0.0, min(1.0, age(t))) ** 0.6), times)))
    wavy = "".join(f"Q{x + 45:.0f} {7 if i % 2 else -7} {x + 90:.0f} 0" for i, x in enumerate(range(-int(big), int(W + big), 90)))
    g.add(half("_u", f"M{-big:.0f} 0{wavy}V900H{-big:.0f}Z", _Of(lambda t: 0.0 if t < hit else 0.3, times)), half("_o", f"M{-big:.0f} -4000V0{wavy}V-4000Z", 1.0))
    for i, (dx, s, late) in enumerate(((-0.42, 2.7, 0.03), (0.4, 3.0, 0.0), (0.0, 3.9, 0.05))):
        u = lambda t, late=late: (t - hit - late) / 0.62
        g.add(Path(f"{el.id}_s{i}", d=CROWN, fill=mix(foam, color, 0.12 if i < 2 else 0.0), x=x0 + (x1 - x0) * 0.5 + dx * wide, y=_Of(lambda t: _val(surface, t) + 6, times), scale_x=_Of(lambda t, u=u, s=s: s * (0.55 + 0.6 * max(0.0, min(1.0, u(t)))), times), scale_y=_Of(lambda t, u=u, s=s: s * 1.5 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, u(t)) ** 0.7))), times),
                   opacity=_Of(lambda t, u=u: 0.95 if 0 < u(t) < 1 else 0.0, times)))
    r = random.Random(4)
    for i in range(12):                                                        # drops that jump
        vx, vy, s = r.uniform(-1, 1) * (260 + wide * 0.7), r.uniform(620, 1280), r.uniform(5, 13)
        g.add(Ellipse(f"{el.id}_d{i}", rx=s, ry=s * 1.2, fill=mix(foam, color, r.uniform(0, 0.35)), x=_Of(lambda t, vx=vx: x0 + (x1 - x0) * 0.5 + vx * max(0.0, t - hit), times), y=_Of(lambda t, vy=vy: _val(surface, t) - vy * max(0.0, t - hit) + 1700 * max(0.0, t - hit) ** 2, times),
                      opacity=_Of(lambda t, vy=vy: 1.0 if 0 < t - hit < vy / 1700 else 0.0, times)))
    return g


# ----------------------------------------------------------------------------- things that float: 200 px high, on their base
def duck(id: str, color: str = "#f6c544", beak: str = "#ef8a3c", **kw: Any) -> Group:
    """A rubber duck that looks to the right."""
    dark, pale = mix(color, "#d9822f", 0.5), mix(color, "#fff6cf", 0.55)
    body = "M-104 -92C-122 -78 -118 -30 -84 -10C-54 6 46 8 76 -12C112 -36 108 -84 84 -100C66 -112 44 -108 28 -96C-6 -74 -54 -72 -78 -96C-90 -108 -100 -104 -104 -92Z"
    return Group(id, children=[
        Path(f"{id}_b", d=body, fill=color), Path(f"{id}_bs", d="M-114 -58C-112 -34 -102 -20 -84 -10C-54 6 46 8 76 -12C94 -23 101 -39 102 -56C84 -30 52 -24 14 -24C-40 -23 -88 -28 -114 -58Z", fill=dark, opacity=0.6),
        Path(f"{id}_h", d="M92 -146C92 -116 70 -94 40 -94C10 -94 -12 -116 -12 -146C-12 -176 10 -200 40 -200C70 -200 92 -176 92 -146Z", fill=color), Path(f"{id}_hl", d="M-2 -150C-2 -174 16 -191 40 -191C52 -191 62 -187 70 -180C48 -184 14 -176 8 -140C2 -138 -2 -142 -2 -150Z", fill=pale),
        Path(f"{id}_k", d="M82 -150C98 -156 118 -152 126 -142C118 -132 100 -126 80 -130C76 -138 76 -146 82 -150Z", fill=beak), Path(f"{id}_kl", d="M80 -139C98 -136 112 -138 126 -142C118 -132 100 -126 80 -130Z", fill=mix(beak, "#8a3a22", 0.35)),
        Path(f"{id}_w", d="M-58 -66C-34 -74 6 -72 26 -56C12 -34 -30 -28 -52 -38C-66 -44 -70 -60 -58 -66Z", fill=dark), Path(f"{id}_wl", d="M-54 -66C-34 -73 2 -71 22 -58C4 -52 -36 -48 -60 -58C-60 -62 -58 -65 -54 -66Z", fill=pale, opacity=0.75),
        Ellipse(f"{id}_e", x=58, y=-158, rx=9, ry=11, fill="#3b3346"), Ellipse(f"{id}_ei", x=61, y=-162, rx=3.2, fill="#ffffff")], **kw)


def crate(id: str, color: str = "#c98f5e", **kw: Any) -> Group:
    """A wooden box, with a mark that says which side is up."""
    dark, pale = mix(color, "#6b4038", 0.45), mix(color, "#fff0d0", 0.35)
    boards = [Path(f"{id}_p{i}", d=f"M{-108 + (i % 2)} {-196 + 49 * i}H{108 - (i % 2)}V{-152 + 49 * i}H{-108}Z", fill=mix(color, pale if i % 2 else dark, 0.16 + 0.07 * i)) for i in range(4)]
    return Group(id, children=[
        Path(f"{id}_b", d="M-112 -200H112V0H-112Z", fill=dark), *boards, Path(f"{id}_x", d="M-86 -168L-60 -176L88 -32L62 -24Z", fill=mix(color, dark, 0.35)),
        Path(f"{id}_f", d="M-116 -204H-84V4H-116ZM84 -204H116V4H84ZM-116 -204H116V-176H-116ZM-116 -24H116V4H-116Z", fill=pale), Path(f"{id}_fs", d="M-84 -176H84V-168H-84ZM-116 -4H116V4H-116ZM108 -204H116V4H108Z", fill=dark, opacity=0.5),
        Path(f"{id}_n", d="".join(put("M-4 0a4 4 0 1 1 8 0a4 4 0 1 1 -8 0Z", x, y) for x in (-100, 100) for y in (-190, -10)), fill=dark),
        Path(f"{id}_a", d="M-34 -72V-104H-46L-26 -132L-6 -104H-18V-72ZM18 -72V-104H6L26 -132L46 -104H34V-72Z", fill="#5b3b3a", opacity=0.75)], **kw)


def paper_boat(id: str, color: str = "#fbf6ea", shade: str = "#b9c4dc", **kw: Any) -> Group:
    """A boat of folded paper."""
    return Group(id, children=[
        Path(f"{id}_s", d="M0 -200L66 -84H-66Z", fill=color), Path(f"{id}_sd", d="M0 -200L66 -84H4Z", fill=shade),
        Path(f"{id}_h", d="M-168 -104L-92 -84L0 -112L92 -84L168 -104L104 0H-104Z", fill=color), Path(f"{id}_hd", d="M0 -112L92 -84L168 -104L104 0H34Z", fill=mix(color, shade, 0.62)), Path(f"{id}_hl", d="M-168 -104L-92 -84L-104 0Z", fill=mix(color, shade, 0.4)), Path(f"{id}_f", d="M-92 -84L0 -112L34 0H-104Z", fill=color)], **kw)


def lifebuoy(id: str, color: str = "#e0604f", pale: str = "#fbf3e4", **kw: Any) -> Group:
    """A ring of rescue, upright."""
    ring = lambda a, b: f"M{100 * math.cos(a):.1f} {-100 + 100 * math.sin(a):.1f}A100 100 0 0 1 {100 * math.cos(b):.1f} {-100 + 100 * math.sin(b):.1f}L{52 * math.cos(b):.1f} {-100 + 52 * math.sin(b):.1f}A52 52 0 0 0 {52 * math.cos(a):.1f} {-100 + 52 * math.sin(a):.1f}Z"
    whole = "M-100 -100A100 100 0 1 1 100 -100A100 100 0 1 1 -100 -100ZM-52 -100A52 52 0 1 0 52 -100A52 52 0 1 0 -52 -100Z"
    return Group(id, children=[Path(f"{id}_w", d=whole, rule="evenodd", fill=pale), Path(f"{id}_r", d="".join(ring(TAU * k / 4 + 0.46, TAU * k / 4 + 1.11) for k in range(4)), fill=color),
                               Path(f"{id}_d", d="M-100 -100A100 100 0 0 0 100 -100A104 88 0 0 1 -100 -100ZM-52 -100A52 52 0 0 1 52 -100A54 42 0 0 0 -52 -100Z", fill="#7a4a5c", opacity=0.3), Path(f"{id}_l", d="M-84 -128A90 90 0 0 1 -30 -184", fill=None, stroke="#ffffff", stroke_width=8, opacity=0.7)], **kw)


FLOATS = {"duck": duck, "crate": crate, "paper-boat": paper_boat, "lifebuoy": lifebuoy}

__all__ = ["FLOATS", "crate", "dropped", "duck", "lifebuoy", "paper_boat", "tide"]
