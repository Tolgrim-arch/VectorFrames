"""What an advertisement needs and nothing else here had: a product that is built before the eyes, a bite, a price that falls, a seal and bands of running words.

    big = burger("big", 760, x=540, y=1240, lands=[0.1, 0.5, 0.9, 1.3, 1.7, 2.1])      # each layer lands on its second, and those below give way
    bites("b", [(0.9, 830, 560, 190), (1.3, 690, 900, 230)], RED)                      # over a word or a product: pieces that somebody eats, in the colour of the background
    price("p", "$9.980", "$4.990", at=0.2, cut=1.0, now=1.9)                           # the old one, crossed out, and the new one that throws it down
    seal("s", ["-50%", "HOY"], 0.4)                                                    # a notched seal that turns behind its words
    marquee("m", "2 X 1", y=300, angle=-5)                                             # a band that never stops

All of it strikes and is heard (`kinetic.Hit`), so `score` and `over_song` give it its sound. A drink that fills is `tricks.Glass`; a can, `irasuto_drinks.can`. Skill: vf-promo.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, Fn, keys
from vectorframes.captions import measure
from vectorframes.drawing import curve
from vectorframes.elements import Element, Ellipse, Gradient, Group, Path, Rect, Text
from vectorframes.kinetic import Hit, W, _shown, heard

Q = "corner"
FAMILY = "Inter"
BUN, MEAT, CHEESE, TOMATO, LETTUCE, ONION = "#e99a3c", "#6a3018", "#ffc21a", "#e3321f", "#6fb52c", "#fff4ea"


# ----------------------------------------------------------------------------- the burger, in units of a width of 100; each layer stands on y = 0
def _bottom(i: str) -> list[Element]:
    d = "M-44 -11H44Q47 0 33 0H-33Q-47 0 -44 -11Z"
    return [Path(f"{i}a", d=d, fill=Gradient((colour.light(BUN, 0.18), BUN, colour.shadow(BUN, 0.35, warm=True)))), Rect(f"{i}b", y=-11, w=88, h=3.4, r=1.7, fill="#ffe0a3"), Path(f"{i}c", d="M-36 -5Q-20 -3 -6 -3.400", fill=None, stroke="#ffd08a", stroke_width=1.5, opacity=0.8)]


def _patty(i: str) -> list[Element]:
    rng = random.Random(4)
    top = [(-46 + 92 * k / 9, -13 + rng.uniform(-1.1, 1.1)) for k in range(10)]
    low = [(44 - 88 * k / 8, rng.uniform(-0.8, 1.2)) for k in range(9)]
    d = curve([(-49, -7), *top, (49, -7), *low])
    crumbs = [Ellipse(f"{i}k{k}", x=rng.uniform(-43, 43), y=rng.uniform(-10, -2), rx=rng.uniform(0.9, 2.3), ry=rng.uniform(0.6, 1.2), fill=rng.choice(("#8d4a28", "#3f1a0c", "#a65b31"))) for k in range(34)]
    shine = [Path(f"{i}s{k}", d=f"M{x} -10.500q{w / 2} -1.600 {w} 0", fill=None, stroke="#e6a06a", stroke_width=1.5, opacity=0.85) for k, (x, w) in enumerate(((-40, 15), (-18, 6), (14, 19)))]
    return [Path(f"{i}a", d=d, fill=Gradient(("#8a4424", MEAT, "#3d180b"))), *crumbs, *shine]


def _cheese(i: str) -> list[Element]:
    d = "M-48 -5H48Q50 -3 46 -1.500L38 0Q34 1 32 6Q30 12 27 6Q25 1 18 0.500L8 0Q2 1 -1 9Q-4 17 -8 9Q-10 1 -17 0.500L-27 0Q-31 1 -33 5Q-35.500 10 -38 4Q-40 0 -46 -1.500Q-50 -3 -48 -5Z"
    return [Path(f"{i}a", d=d, fill=Gradient(("#ffd94d", CHEESE, "#f5a300"))), Path(f"{i}b", d="M-43 -3.400H-8M-2 -3.400H12", fill=None, stroke="#fff0a6", stroke_width=1.5), Path(f"{i}c", d="M-5.500 3Q-5.800 8 -4.600 10.500", fill=None, stroke="#fff0a6", stroke_width=1.3)]


def _tomato(i: str) -> list[Element]:
    out: list[Element] = []
    for k, x in enumerate((-25, 24, 0)):
        out += [Rect(f"{i}a{k}", x=x, y=-4, w=43, h=8, r=4, fill=colour.shadow(TOMATO, 0.18)), Rect(f"{i}b{k}", x=x, y=-4.9, w=41, h=5.6, r=2.8, fill=TOMATO), Rect(f"{i}c{k}", x=x - 7, y=-6, w=19, h=1.4, r=0.7, fill="#ff9a84")]
    return out


def _lettuce(i: str) -> list[Element]:
    def frill(n: int, deep: float, phase: float) -> str:
        low = [(52 - 104 * k / n, deep * (0.5 + 0.5 * math.cos(math.pi * k + phase)) + 0.8 * math.sin(k * 2.3)) for k in range(n + 1)]
        return curve([(-50, -6), (-20, -8), (20, -8), (50, -6), *low])
    return [Path(f"{i}a", d=frill(17, 5.5, 0.0), fill=colour.shadow(LETTUCE, 0.28)), Path(f"{i}b", d=frill(13, 3.6, math.pi), fill=LETTUCE),
            Path(f"{i}c", d="".join(f"M{x} -5Q{x + 1.5} -2 {x - 1} 1" for x in range(-42, 46, 12)), fill=None, stroke="#a9dd5c", stroke_width=1.3)]


def _onion(i: str) -> list[Element]:
    return [e for k, x in enumerate((-27, 2, 29)) for e in (Rect(f"{i}a{k}", x=x, y=-2.4, w=33, h=4.8, r=2.4, fill=ONION), Rect(f"{i}b{k}", x=x, y=-1.5, w=27, h=1.5, r=0.75, fill="#dcb6d6"))]


def _top(i: str) -> list[Element]:
    d = curve([(-47, 0, Q), (-48.5, -8), (-42, -23), (-22, -35), (0, -37.5), (22, -35), (42, -23), (48.5, -8), (47, 0, Q)])
    seeds = [Group(f"{i}g{k}", x=x, y=y, rotation=r, children=[Ellipse(f"{i}d{k}", x=0.35, y=0.5, rx=2.3, ry=1.45, fill="#b8651c"), Ellipse(f"{i}e{k}", rx=2.2, ry=1.35, fill="#fff3cf")])
             for k, (x, y, r) in enumerate(((-28, -23, -35), (-15, -30, -20), (-17, -19, 10), (-3, -26, 5), (-4, -34, 0), (11, -31, 20), (8, -19, -10), (21, -24, 30), (32, -17, 40), (-35, -13, -30), (24, -12, 15), (-24, -10, 0)))]
    return [Path(f"{i}a", d=d, fill=Gradient(("#ffc56b", BUN, "#c46a1a"))), Path(f"{i}b", d="M-41 -15Q-36 -27 -21 -31", fill=None, stroke="#ffe7b5", stroke_width=3.2, opacity=0.9), Rect(f"{i}c", y=-1.3, w=94, h=2.6, r=1.3, fill="#ffdf9e"), *seeds]


LAYERS = {"bottom": (_bottom, 11.0), "patty": (_patty, 12.0), "cheese": (_cheese, 4.0), "onion": (_onion, 4.4), "tomato": (_tomato, 7.4), "lettuce": (_lettuce, 6.0), "top": (_top, 37.0)}       # the drawing, and how much it raises what is over it
STACK = ("bottom", "patty", "cheese", "tomato", "lettuce", "top")


def tall(w: float, stack: Sequence[str] = STACK) -> float:
    """Height in px of a burger of that width."""
    return sum(LAYERS[k][1] for k in stack) * w / 100


def burger(id: str, w: float = 700, *, lands: Sequence[float] | None = None, stack: Sequence[str] = STACK, apart: Any = 0.0, high: float = 1500, **kw: Any) -> Group:
    """A burger that stands on (x, y). stack: the layers from below, of bottom, patty, cheese, onion, tomato, lettuce, top; they can be repeated.

    lands: the second in which each layer lands, from `high` px above; those below are flattened by it and spring back. Without it, it is already built.
    apart: 0 closed; a number or an animation that opens it, each layer floating over the one before (1 is the thickness of a patty)."""
    if bad := [k for k in stack if k not in LAYERS]:
        raise ValueError(f"no layer {bad[0]!r}: use {', '.join(LAYERS)}")
    if lands is not None and len(lands) != len(stack):
        raise ValueError(f"{len(stack)} layers need {len(stack)} seconds in lands=, not {len(lands)}")
    u, g, y, sounds = w / 100, Group(id, **kw), 0.0, []
    blows = list(lands or ())
    of = lambda v, t: v.value(t) if isinstance(v, Anim) else float(v)

    def press(t: float, i: int) -> float:
        """How flat layer i is: its own blow, and less those that fall on it."""
        return sum((0.30 if k == i else 0.17 * 0.75 ** (k - i - 1)) * math.exp(-9 * (t - b)) * math.cos(21 * (t - b)) for k, b in enumerate(blows) if k >= i and 0 <= t - b < 1.2)

    for i, k in enumerate(stack):
        draw, thick = LAYERS[k]
        rest = y

        def place(t: float, i: int = i, rest: float = rest) -> float:
            sunk = sum(LAYERS[s][1] * press(t, j) for j, s in enumerate(stack[:i]))            # what is below is thinner, and it comes down with it
            v = -(rest - sunk + 13 * i * of(apart, t) + of(apart, t) * 2 * math.sin(2.4 * t + i)) * u
            if blows and t < blows[i]:
                v -= high * min(1.0, (blows[i] - t) / 0.26) ** 1.5
            return v

        flat = Fn(lambda t, i=i: 1 - press(t, i))
        part = Group(f"{id}_{i}{k}", y=Fn(place), scale_y=flat, scale_x=Fn(lambda t, i=i: (1 - press(t, i)) ** -0.45), children=[Group(f"{id}_{i}u", children=draw(f"{id}_{i}")).scale(u)])
        if blows:
            part.opacity = _shown(max(0.0, blows[i] - 0.27))
            sounds.append(Hit(blows[i], "slam" if i == len(stack) - 1 else "thump", gain=1.0 if k in ("patty", "top") else 0.75))
        g.add(part)
        y += thick
    return heard(g, *sounds) if sounds else g


# ----------------------------------------------------------------------------- bites
def bites(id: str, them: Sequence[tuple[float, float, float, float]], color: str, *, crumb: Sequence[str] = ("#ffc21a", "#ffffff"), seed: int = 1, sound: str = "clack", **kw: Any) -> Group:
    """Mouthfuls: (second, x, y, radius), in the colour of what is behind, over a word, a logo or a product. Each one is an edge of teeth that appears at once, and crumbs that fall. Crumbs are of the colours of what is bitten."""
    rng, g = random.Random(seed), Group(id, **kw)
    for k, (at, x, y, r) in enumerate(them):
        teeth = [(0.34 * r, r * 0.84 * math.cos(a), r * 0.84 * math.sin(a)) for a in (math.tau * j / 11 + k for j in range(11))]
        d = f"M{-r * 0.9:.1f} 0A{r * 0.9:.1f} {r * 0.9:.1f} 0 1 1 {r * 0.9:.1f} 0A{r * 0.9:.1f} {r * 0.9:.1f} 0 1 1 {-r * 0.9:.1f} 0Z" + "".join(f"M{px - q:.1f} {py:.1f}A{q:.1f} {q:.1f} 0 1 1 {px + q:.1f} {py:.1f}A{q:.1f} {q:.1f} 0 1 1 {px - q:.1f} {py:.1f}Z" for q, px, py in teeth)
        hole = Path(f"{id}_{k}", d=d, fill=color, x=x, y=y, opacity=_shown(at))
        hole.scale(keys((at, 0.55), (at + 0.07, 1.06, "out"), (at + 0.2, 1, "in_out")))
        g.add(hole)
        for j in range(12):
            a, v, s = rng.uniform(0, math.tau), rng.uniform(0.5, 1.5) * r * 4, rng.uniform(0.05, 0.13) * r
            g.add(Ellipse(f"{id}_{k}c{j}", rx=s, ry=s * 0.8, fill=crumb[j % len(crumb)], opacity=Fn(lambda t, b=at: float(b <= t < b + 0.9)),
                          x=Fn(lambda t, b=at, a=a, v=v, x=x: x + v * math.cos(a) * max(0.0, t - b)), y=Fn(lambda t, b=at, a=a, v=v, y=y: y + v * math.sin(a) * max(0.0, t - b) + 1900 * max(0.0, t - b) ** 2)))
    return heard(g, *(Hit(at, sound, x, 1.3) for at, x, *_ in them))


# ----------------------------------------------------------------------------- the offer
def price(id: str, before: str, after: str, *, at: float, cut: float, now: float, label: str = "ANTES", size: float = 330, x: float = W / 2, y: float = 760, ink: str = "#ffffff", hot: str = "#ffc21a", line: str = "#ffffff", width: float = 900) -> Group:
    """The price of before (`at`), a stroke that crosses it out (`cut`) and the new one, larger, that falls on it and throws it down (`now`). Both are read: leave 0.7 s between each.
    line: colour of the stroke. The new one stays in (x, y)."""
    if not at < cut < now:
        raise ValueError("price: at < cut < now, in seconds")
    fit = lambda s, top, room: min(top, top * room / measure(s, top, 900, FAMILY))
    small, big = fit(before, size * 0.8, width * 0.84), fit(after, size, width)
    half = measure(before, small, 900, FAMILY) / 2
    drop = lambda t: max(0.0, t - now)
    old = Group(f"{id}_old", x=Fn(lambda t: x - 260 * drop(t)), y=Fn(lambda t: y - 500 * drop(t) + 4200 * drop(t) ** 2), rotation=Fn(lambda t: -75 * drop(t)), opacity=keys((0, 1), (now + 0.9, 1, "hold"), (now + 0.91, 0, "hold")), children=[
        Group(f"{id}_os", children=[Text(f"{id}_l", text=label, y=-small * 0.78, size=small * 0.34, weight=900, family=FAMILY, fill=ink), Text(f"{id}_o", text=before, size=small, weight=900, family=FAMILY, fill=ink)]).scale(keys((at - 0.12, 0), (at + 0.3, 1, "punch"))),
        Path(f"{id}_x", d=f"M{-half - 40:.0f} {small * 0.2:.0f}L{half + 40:.0f} {-small * 0.2:.0f}", fill=None, stroke=line, stroke_width=small * 0.13, draw=keys((cut - 0.1, 0), (cut + 0.06, 1, "out")), opacity=_shown(cut - 0.1))])
    new = Group(f"{id}_new", x=x, y=y, opacity=_shown(now - 0.14), children=[Text(f"{id}_n", text=after, size=big, weight=900, family=FAMILY, fill=hot)])
    new.scale(keys((now - 0.14, 2.6), (now, 0.9, "in"), (now + 0.12, 1.07, "out"), (now + 0.4, 1, "in_out")))
    return heard(Group(id, children=[old, new]), Hit(at, "pop", x), Hit(cut, "clack", x, 1.2), Hit(now, "slam", x, 1.2))


def seal(id: str, lines: Sequence[str], at: float, *, r: float = 190, color: str = "#e1251b", ink: str = "#ffffff", edge: str | None = "#ffffff", teeth: int = 18, turn: float = 26, tilt: float = -10, beats: Sequence[float] = (), **kw: Any) -> Group:
    """A notched seal that is stamped at its second: its edge goes on turning and its words (the first line is the large one) stay straight. beats: seconds in which it swells."""
    star = lambda q: "M" + "L".join(f"{(q if k % 2 else q * 0.87) * math.cos(math.pi * k / teeth):.1f} {(q if k % 2 else q * 0.87) * math.sin(math.pi * k / teeth):.1f}" for k in range(2 * teeth)) + "Z"
    spin = Fn(lambda t: turn * t)
    g = Group(id, **kw)
    if edge:
        g.add(Path(f"{id}_e", d=star(r * 1.09), fill=edge, rotation=spin))
    g.add(Path(f"{id}_s", d=star(r), fill=color, rotation=spin))
    top = [min(r * (0.66 if k == 0 else 0.3), r * 1.42 / measure(s, 1.0, 900, FAMILY)) for k, s in enumerate(lines)]
    y = -sum(top) * 0.5
    words = Group(f"{id}_w", rotation=tilt)
    for k, (s, h) in enumerate(zip(lines, top, strict=True)):
        words.add(Text(f"{id}_t{k}", text=s, y=y + h / 2, size=h, weight=900, family=FAMILY, fill=ink))
        y += h
    g.add(words)
    land = keys((at - 0.12, 2.4), (at, 0.86, "in"), (at + 0.14, 1.08, "out"), (at + 0.36, 1, "in_out"))
    g.scale(Fn(lambda t: land.value(t) * (1 + 0.09 * sum(math.exp(-9 * (t - b)) for b in beats if 0 <= t - b < 0.7))))
    g.opacity = _shown(max(0.0, at - 0.12))
    g.beaten = list(beats)
    return heard(g, Hit(at, "thump", g.x if isinstance(g.x, int | float) else W / 2, 1.1))


def marquee(id: str, text: str, y: float, *, h: float = 120, angle: float = 0.0, speed: float = 260, color: str = "#ffc21a", ink: str = "#e1251b", mark: str = "★", at: float | None = None) -> Group:
    """A band across the frame with a phrase that runs without end. speed: px per second, negative to the right. at: the second in which it shoots in from its side; without it, it is there from the start.
    It is scenery: what has to be read calmly does not go here."""
    size = h * 0.62
    wide = measure(text, size, 900, FAMILY) + size * 2.9
    n = math.ceil(1500 / wide) + 2
    run = Group(f"{id}_r", x=Fn(lambda t: -750 - (speed * t) % wide))
    for k in range(n):
        run.add(Text(f"{id}_{k}", text=text, x=k * wide, size=size, weight=900, family=FAMILY, fill=ink, align="start"), Text(f"{id}_{k}m", text=mark, x=(k + 1) * wide - size * 1.45, size=size * 0.8, weight=900, family=FAMILY, fill=ink))
    g = Group(id, x=W / 2, y=y, rotation=angle, children=[Rect(f"{id}_b", w=1500, h=h, fill=color), run])
    if at is not None:
        way = 1 if speed >= 0 else -1
        g.x = keys((at, W / 2 + way * 1500), (at + 0.34, W / 2, "expo_out"))
        heard(g, Hit(at + 0.1, "whoosh", W / 2, 0.5, 0.4, -way))
    return g


__all__ = ["LAYERS", "STACK", "bites", "burger", "marquee", "price", "seal", "tall"]
