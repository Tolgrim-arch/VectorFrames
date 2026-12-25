"""Easing curves: named presets plus After-Effects-style cubic-bezier (graph editor) curves.

All easing is evaluated in Python only; the HyperFrames runtime plays baked values.
"""

from __future__ import annotations

import difflib
import math
import re
from collections.abc import Callable

EaseFn = Callable[[float], float]


def cubic_bezier(x1: float, y1: float, x2: float, y2: float) -> EaseFn:
    """CSS/After-Effects style bezier easing (P0=(0,0), P3=(1,1)). y may overshoot (0..1 not required)."""
    if not (0.0 <= x1 <= 1.0 and 0.0 <= x2 <= 1.0):
        raise ValueError("bezier x control points must be within [0, 1]")

    def bx(t: float) -> float:
        return 3 * x1 * t * (1 - t) ** 2 + 3 * x2 * t * t * (1 - t) + t**3

    def by(t: float) -> float:
        return 3 * y1 * t * (1 - t) ** 2 + 3 * y2 * t * t * (1 - t) + t**3

    def dbx(t: float) -> float:
        return 3 * x1 * (1 - t) ** 2 + 6 * (x2 - x1) * t * (1 - t) + 3 * (1 - x2) * t * t

    def ease(u: float) -> float:
        if u <= 0.0:
            return 0.0
        if u >= 1.0:
            return 1.0
        t = u
        for _ in range(8):  # Newton
            d = dbx(t)
            if abs(d) < 1e-7:
                break
            t -= (bx(t) - u) / d
            t = min(1.0, max(0.0, t))
        lo, hi = 0.0, 1.0
        for _ in range(30):  # bisection refine (robust for flat segments)
            if abs(bx(t) - u) < 1e-7:
                break
            if bx(t) < u:
                lo = t
            else:
                hi = t
            t = (lo + hi) / 2
        return by(t)

    return ease


def _back_out(u: float, s: float = 1.70158) -> float:
    u -= 1
    return u * u * ((s + 1) * u + s) + 1


def _elastic_out(u: float) -> float:
    if u in (0.0, 1.0):
        return u
    return 2 ** (-10 * u) * math.sin((u * 10 - 0.75) * (2 * math.pi / 3)) + 1


def _bounce_out(u: float) -> float:
    n, d = 7.5625, 2.75
    if u < 1 / d:
        return n * u * u
    if u < 2 / d:
        u -= 1.5 / d
        return n * u * u + 0.75
    if u < 2.5 / d:
        u -= 2.25 / d
        return n * u * u + 0.9375
    u -= 2.625 / d
    return n * u * u + 0.984375


def spring(bounce: float = 0.0) -> EaseFn:
    """A damped spring that has settled at the end of the key. bounce 0 = no overshoot, 0.2 = alive, 0.5 = rubber."""
    if not 0.0 <= bounce < 0.95:
        raise ValueError("bounce goes from 0 to 0.95")
    zeta = 1.0 - bounce
    w0 = 7.0 / zeta
    wd = w0 * math.sqrt(max(0.0, 1.0 - zeta * zeta))

    def ease(u: float) -> float:
        if u <= 0.0 or u >= 1.0:
            return 0.0 if u <= 0.0 else 1.0
        decay = math.exp(-zeta * w0 * u)
        if wd < 1e-6:
            return 1.0 - decay * (1.0 + w0 * u)
        return 1.0 - decay * (math.cos(wd * u) + zeta * w0 / wd * math.sin(wd * u))

    return ease


def steps(n: int) -> EaseFn:
    """n equal jumps: a clock hand, a counter, a typewriter, pixel art."""
    if n < 1:
        raise ValueError("steps needs n >= 1")
    return lambda u: 1.0 if u >= 1.0 else max(0.0, math.floor(u * n) / n)


EASINGS: dict[str, EaseFn] = {
    "linear": lambda u: u,
    "hold": lambda u: 0.0 if u < 1.0 else 1.0,
    "in": lambda u: u**3,
    "out": lambda u: 1 - (1 - u) ** 3,
    "in_out": lambda u: 4 * u**3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2,
    "sine_in_out": lambda u: 0.5 - math.cos(math.pi * u) / 2,  # breath, tide, slow camera
    "expo_in": lambda u: 0.0 if u <= 0 else 2 ** (10 * u - 10),
    "expo_out": lambda u: 1.0 if u >= 1 else 1 - 2 ** (-10 * u),  # nearly instant, then a very long landing
    "expo_in_out": lambda u: u if u in (0.0, 1.0) else (2 ** (20 * u - 10) / 2 if u < 0.5 else 1 - 2 ** (10 - 20 * u) / 2),
    "circ_out": lambda u: math.sqrt(max(0.0, 1 - (u - 1) ** 2)),
    "back_out": _back_out,
    "elastic_out": _elastic_out,
    "bounce_out": _bounce_out,
    # motion-design staples (graph-editor curves)
    "snappy": cubic_bezier(0.2, 0.9, 0.1, 1.0),  # fast start, long soft landing
    "punch": cubic_bezier(0.3, 1.45, 0.45, 1.0),  # overshoot pop
    "smooth": cubic_bezier(0.65, 0.0, 0.35, 1.0),  # strong ease in-out
    "spring": spring(0.18),  # arrives with life and settles
    "anticipate": cubic_bezier(0.6, -0.35, 0.7, 1.0),  # pulls back before moving
}


# the names of CSS, GSAP and other tools: "ease_in_out", "easeOutCubic", "back.out", "power2.inOut". What has no curve of its own takes the general one
_GENERAL = {"", "ease", "quad", "cubic", "quart", "quint", "power1", "power2", "power3", "power4"}


def known_name(name: str) -> str | None:
    """The preset that a name from elsewhere means, or None."""
    if name in EASINGS:
        return name
    parts = [p for p in re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower().replace("-", "_").replace(".", "_").split("_") if p]
    ways = [p for p in parts if p in ("in", "out")]
    way, family = "_".join(ways), "_".join(p for p in parts if p not in ("in", "out", "ease"))
    if not way:
        return {"": "smooth", "none": "linear"}.get(family, family if family in EASINGS else None)
    if way not in ("in", "out", "in_out"):
        return None
    if family in _GENERAL:
        return way
    return next((n for n in (f"{family}_{way}", way if family in ("sine", "circ") else "") if n in EASINGS), None)


def resolve(ease: str | tuple[float, float, float, float] | EaseFn) -> EaseFn:
    """Accept a preset name, a (x1, y1, x2, y2) bezier tuple, or a callable."""
    if callable(ease):
        return ease
    if isinstance(ease, (tuple, list)):
        if len(ease) != 4:
            raise ValueError("bezier easing needs 4 numbers (x1, y1, x2, y2)")
        return cubic_bezier(*ease)
    name = known_name(ease) if isinstance(ease, str) else None
    if name is None:
        near = difflib.get_close_matches(str(ease), EASINGS, 1)
        raise ValueError(f"unknown easing {ease!r}" + (f" (did you mean {near[0]!r}?)" if near else "") + f"; choose from {sorted(EASINGS)} or pass a bezier tuple")
    return EASINGS[name]
