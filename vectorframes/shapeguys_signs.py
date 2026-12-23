"""What appears beside a ShapeGuy when a feeling is not enough: sweat, an idea, Zs, hearts. Flat, few and short.

The origin is the middle of its forehead; `s` is the size of the character and `w` half its width.
"""

from __future__ import annotations

import math
from collections.abc import Callable

from vectorframes.animation import Anim
from vectorframes.elements import Element, Group, Path
from vectorframes.gait import Fn, ease
from vectorframes.irasuto import WATER, WHITE_LINE
from vectorframes.pathmath import place
from vectorframes.shapeguys_face import heart, star

# those of the signs of vector-irasutoya
INK, BLUE, RED, GOLD, AMBER, ASK, ROSE, SLEEP = "#4a4048", WATER, "#e2453c", "#fbc93d", "#f2a33a", "#5b9bd5", "#f2738c", "#8a78c2"


def _drop(r: float) -> str:
    return f"M0 {-r * 1.5:.1f}C{r * .3:.1f} {-r * .8:.1f} {r:.1f} {-r * .3:.1f} {r:.1f} {r * .25:.1f}A{r:.1f} {r:.1f} 0 0 1 {-r:.1f} {r * .25:.1f}C{-r:.1f} {-r * .3:.1f} {-r * .3:.1f} {-r * .8:.1f} 0 {-r * 1.5:.1f}Z"


def _pop(at: float, end: float) -> Anim:
    """It grows past its size, stays, and shrinks."""
    def f(t: float) -> float:
        if t <= at or t >= end:
            return 0.0
        u = min(1.0, (t - at) / 0.26)
        return (1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2) * (1 - ease((t - end + 0.16) / 0.16))
    return Fn(f)


def _put(id: str, el: Element, x: float, y: float, at: float, end: float, rotation: float = 0.0, move: Callable[[float], tuple[float, float, float]] | None = None) -> Group:
    size = _pop(at, end)
    go = move or (lambda _u: (0.0, 0.0, 0.0))
    return Group(id, x=Fn(lambda t: x + go(max(0.0, t - at))[0]), y=Fn(lambda t: y + go(max(0.0, t - at))[1]), rotation=Fn(lambda t: rotation + go(max(0.0, t - at))[2]), scale_x=size, scale_y=size, children=[el])


def _sweat(i, at, end, s, w):
    fall = lambda u: (0.0, s * 0.16 * ease(u / 0.9), 0.0)
    return [_put(f"{i}_a", Path(f"{i}_a1", d=_drop(s * 0.042), fill=BLUE), w * 0.86 + s * 0.05, -s * 0.02, at, end, 0, fall), _put(f"{i}_b", Path(f"{i}_b1", d=_drop(s * 0.028), fill=BLUE), -w * 0.86 - s * 0.05, s * 0.02, at + 0.16, end, 0, fall)]


def _tears(i, at, end, s, w):
    out, beat = [], 0.78
    for k in range(6):
        side, t0 = (-1, 1)[k % 2], at + 0.13 * k
        u = lambda t, t0=t0: ((t - t0) / beat) % 1.0
        on = lambda t, t0=t0: 1.0 if t0 < t < end else 0.0
        out.append(Path(f"{i}_{k}", d=_drop(s * 0.034), fill=BLUE, x=Fn(lambda t, u=u, side=side: side * (w * 0.9 + s * 0.24 * u(t))), y=Fn(lambda t, u=u: s * (0.02 - 0.5 * u(t) + 1.0 * u(t) ** 2)), rotation=Fn(lambda t, u=u, side=side: -side * (60 - 95 * u(t))),
                        scale_x=Fn(lambda t, u=u, on=on: on(t) * min(1, 6 * u(t)) * min(1, 4 * (1 - u(t)))), scale_y=Fn(lambda t, u=u, on=on: on(t) * min(1, 6 * u(t)) * min(1, 4 * (1 - u(t))))))
    return out


def _idea(i, at, end, s, w):
    out, r0 = [], s * 0.3
    for k, a in enumerate((-56, -20, 20, 56)):
        v = math.radians(a - 90)
        reach = lambda t, k=k: 0.3 + 0.7 * ease((t - at - 0.03 * k) / 0.2) + 0.05 * math.sin((t - at) * 9 + k)
        out.append(Path(f"{i}_{k}", d=f"M0 0L{s * 0.095 * math.cos(v):.1f} {s * 0.095 * math.sin(v):.1f}", fill=None, stroke=AMBER, stroke_width=s * 0.036, x=Fn(lambda t, v=v, reach=reach: r0 * math.cos(v) * reach(t)), y=Fn(lambda t, v=v, reach=reach: s * 0.1 + r0 * math.sin(v) * reach(t)),
                        opacity=Fn(lambda t, k=k: 1.0 if at + 0.03 * k < t < end else 0.0)))
    return out


def _anger(i, at, end, s, w):
    k = s * 0.062
    d = "".join(place(f"M{-k * 0.95:.1f} {-k * 0.28:.1f}Q{-k * 0.28:.1f} {-k * 0.28:.1f} {-k * 0.28:.1f} {-k * 0.95:.1f}", rotation=90 * q) for q in range(4))
    return [_put(f"{i}_a", Path(f"{i}_a1", d=d, fill=None, stroke=RED, stroke_width=s * 0.03), w * 0.62 + s * 0.08, -s * 0.12, at, end, 8, lambda u: (0, 0, 5 * math.sin(u * 13)))]


def _steam(i, at, end, s, w):
    out = []
    for k in range(6):
        side, t0 = (-1, 1)[k % 2], at + 0.11 * k
        u = lambda t, t0=t0: ((t - t0) / 0.66) % 1.0
        size = lambda t, u=u, t0=t0: (math.sin(math.pi * u(t)) ** 0.7 * (0.5 + 0.6 * u(t))) if t0 < t < end else 0.0
        r = s * 0.055
        out.append(Path(f"{i}_{k}", d=f"M{-r:.1f} 0A{r:.1f} {r:.1f} 0 1 1 {r:.1f} 0A{r:.1f} {r:.1f} 0 1 1 {-r:.1f} 0Z", fill="#ffffff", stroke=WHITE_LINE, stroke_width=s * 0.014, x=Fn(lambda t, u=u, side=side: side * (w * 0.7 + s * 0.24 * u(t))), y=Fn(lambda t, u=u: s * (0.02 - 0.2 * u(t))), scale_x=Fn(size), scale_y=Fn(size)))
    return out


def _zzz(i, at, end, s, w):
    out = []
    for k in range(3):
        t0, z = at + 0.7 * k, s * (0.042 + 0.01 * k)
        u = lambda t, t0=t0: ((t - t0) / 2.1) % 1.0
        size = lambda t, u=u, t0=t0: ease(u(t) / 0.2) * (0.6 + 0.7 * u(t)) * (1 - ease((u(t) - 0.8) / 0.2)) if t0 < t < end else 0.0
        out.append(Path(f"{i}_{k}", d=f"M{-z:.1f} {-z:.1f}H{z:.1f}L{-z:.1f} {z:.1f}H{z:.1f}", fill=None, stroke=SLEEP, stroke_width=s * 0.03, join="round", x=Fn(lambda t, u=u: w * 0.5 + s * (0.05 + 0.4 * u(t) + 0.02 * math.sin(u(t) * 9))), y=Fn(lambda t, u=u: s * (0.02 - 0.52 * u(t))),
                        rotation=Fn(lambda t, u=u: 12 * math.sin(u(t) * 8)), scale_x=Fn(size), scale_y=Fn(size)))
    return out


def _hearts(i, at, end, s, w):
    out = []
    for k in range(5):
        t0, side = at + 0.2 * k, (1, -1, 0.35, -0.6, 0.8)[k]
        u = lambda t, t0=t0: ((t - t0) / 1.1) % 1.0
        size = lambda t, u=u, t0=t0: ease(u(t) / 0.2) * (1 - ease((u(t) - 0.75) / 0.25)) if t0 < t < end else 0.0
        out.append(Path(f"{i}_{k}", d=heart(s * (0.05 + 0.014 * (k % 3))), fill=ROSE, x=Fn(lambda t, u=u, side=side: side * (w * 0.8 + s * 0.05) + s * 0.03 * math.sin(u(t) * 7)), y=Fn(lambda t, u=u: s * (0.05 - 0.4 * u(t))), rotation=Fn(lambda t, u=u, side=side: 14 * side * math.cos(u(t) * 6)),
                        scale_x=Fn(size), scale_y=Fn(size)))
    return out


def _stars(i, at, end, s, w):
    """Around the head, behind and in front."""
    out = []
    for k in range(4):
        v = lambda t, k=k: (t - at) * 4.4 + k * math.pi / 2
        size = lambda t, v=v: _pop(at, end).value(t) * (0.78 + 0.3 * math.sin(v(t)))
        out.append(Path(f"{i}_{k}", d=star(s * 0.052, 0.48), fill=GOLD, x=Fn(lambda t, v=v: math.cos(v(t)) * (w * 0.6 + s * 0.14)), y=Fn(lambda t, v=v: -s * 0.2 + math.sin(v(t)) * s * 0.055), rotation=Fn(lambda t: (t - at) * 90), scale_x=Fn(size), scale_y=Fn(size)))
    return out


def _question(i, at, end, s, w):
    k = s * 0.075
    d = f"M{-k * .62:.1f} {-k * .75:.1f}C{-k * .6:.1f} {-k * 1.75:.1f} {k * .85:.1f} {-k * 1.7:.1f} {k * .78:.1f} {-k * .75:.1f}C{k * .72:.1f} {-k * .15:.1f} {k * .02:.1f} {-k * .1:.1f} 0 {k * .5:.1f}M0 {k * 1.32:.1f}V{k * 1.36:.1f}"
    return [_put(f"{i}_a", Path(f"{i}_a1", d=d, fill=None, stroke=ASK, stroke_width=s * 0.046), w * 0.66 + s * 0.12, -s * 0.16, at, end, 12, lambda u: (0, s * 0.012 * math.sin(u * 5), 6 * math.sin(u * 4)))]


def _exclaim(i, at, end, s, w):
    k = s * 0.08
    one = lambda n: Path(f"{i}_{n}", d=f"M0 {-k * 1.5:.1f}V{k * .35:.1f}M0 {k * 1.28:.1f}V{k * 1.32:.1f}", fill=None, stroke=AMBER, stroke_width=s * 0.05)
    return [_put(f"{i}_a", one("a1"), w * 0.6 + s * 0.12, -s * 0.16, at, end, 14), _put(f"{i}_b", one("b1"), w * 0.6 + s * 0.23, -s * 0.11, at + 0.05, end, 24)]


def _sparkle(i, at, end, s, w):
    out = []
    for k, (x, y, r) in enumerate(((w + s * 0.1, -s * 0.06, 0.07), (-w - s * 0.09, s * 0.06, 0.052), (w * 0.72 + s * 0.02, -s * 0.24, 0.04), (-w * 0.66, -s * 0.2, 0.06))):
        q = s * r
        d = f"M0 {-q:.1f}Q{q * .16:.1f} {-q * .16:.1f} {q:.1f} 0Q{q * .16:.1f} {q * .16:.1f} 0 {q:.1f}Q{-q * .16:.1f} {q * .16:.1f} {-q:.1f} 0Q{-q * .16:.1f} {-q * .16:.1f} 0 {-q:.1f}Z"
        t0 = at + 0.09 * k
        size = lambda t, t0=t0: abs(math.sin((t - t0) * math.pi / 0.7)) if t0 < t < end - 0.02 else 0.0
        out.append(Path(f"{i}_{k}", d=d, x=x, y=y, fill=GOLD, scale_x=Fn(size), scale_y=Fn(size)))
    return out


def _dots(i, at, end, s, w):
    """Three dots that arrive one after the other: it is thinking."""
    r = s * 0.03
    ball = f"M{-r:.1f} 0A{r:.1f} {r:.1f} 0 1 1 {r:.1f} 0A{r:.1f} {r:.1f} 0 1 1 {-r:.1f} 0Z"
    return [_put(f"{i}_{k}", Path(f"{i}_{k}1", d=ball, fill=INK), w * 0.62 + s * (0.1 + 0.1 * k), -s * (0.15 + 0.02 * k), at + 0.18 * k, end, 0, lambda u, k=k: (0, -s * 0.03 * max(0.0, math.sin(u * 6 - k * 0.2)), 0)) for k in range(3)]


def _notes(i, at, end, s, w):
    out, q = [], s * 0.05
    d = f"M{-q * .2:.1f} {q:.1f}V{-q * 1.2:.1f}Q{q * .9:.1f} {-q * 1.1:.1f} {q:.1f} {-q * .2:.1f}"
    for k in range(4):
        t0, side = at + 0.3 * k, (1, -1)[k % 2]
        u = lambda t, t0=t0: ((t - t0) / 1.3) % 1.0
        size = lambda t, u=u, t0=t0: ease(u(t) / 0.2) * (1 - ease((u(t) - 0.75) / 0.25)) if t0 < t < end else 0.0
        head = f"M{-q * 1.3:.1f} {q:.1f}A{q * .56:.1f} {q * .45:.1f} -18 1 1 {-q * .2:.1f} {q:.1f}A{q * .56:.1f} {q * .45:.1f} -18 1 1 {-q * 1.3:.1f} {q:.1f}Z"
        out.append(Group(f"{i}_{k}", x=Fn(lambda t, u=u, side=side: side * (w * 0.75 + s * (0.05 + 0.12 * u(t)))), y=Fn(lambda t, u=u: s * (0.04 - 0.38 * u(t))), rotation=Fn(lambda t, u=u: 14 * math.sin(u(t) * 9)), scale_x=Fn(size), scale_y=Fn(size),
                         children=[Path(f"{i}_{k}s", d=d, fill=None, stroke=(ASK, ROSE)[k % 2], stroke_width=q * 0.32), Path(f"{i}_{k}h", d=head, fill=(ASK, ROSE)[k % 2])]))
    return out


SIGNS: dict[str, Callable[..., list[Element]]] = {"sweat": _sweat, "tears": _tears, "idea": _idea, "anger": _anger, "steam": _steam, "zzz": _zzz, "hearts": _hearts, "stars": _stars, "question": _question, "exclaim": _exclaim, "sparkle": _sparkle, "dots": _dots, "notes": _notes}


def sign(id: str, name: str, at: float, dur: float, s: float, w: float) -> Group:
    return Group(id, children=SIGNS[name](id, at, at + dur, s, w))
