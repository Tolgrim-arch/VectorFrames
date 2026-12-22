"""Colour by how it looks: OKLCH mixing, shadows that shift hue, distance haze, palettes, and colours that change over time.

    from vectorframes.colour import colours, mix, ramp, shadow, light, haze, palette
    sky.fill = colours((0, "#f6c28b"), (2.5, "#1c2a4a", "smooth"))      # any `fill` or `stroke`

Every function takes and returns `#rrggbb`. OKLCH is lightness (0-1), chroma (0 to about 0.35) and hue in degrees.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from vectorframes.animation import Anim, keys


def rgb(color: str) -> tuple[float, float, float]:
    """#rgb or #rrggbb as three numbers from 0 to 1."""
    c = color.strip().lstrip("#")
    c = "".join(2 * x for x in c) if len(c) == 3 else c
    try:
        if len(c) != 6:
            raise ValueError
        return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]
    except ValueError:
        raise ValueError(f"{color!r} is not a colour: write it as #rrggbb") from None


def _hex(c: Sequence[float]) -> str:
    return "#" + "".join(f"{max(0, min(255, round(v * 255))):02x}" for v in c)


def oklab(color: str) -> tuple[float, float, float]:
    r, g, b = (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb(color))
    m = [(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3), (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3),
         (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)]
    return (0.2104542553 * m[0] + 0.7936177850 * m[1] - 0.0040720468 * m[2], 1.9779984951 * m[0] - 2.4285922050 * m[1] + 0.4505937099 * m[2],
            0.0259040371 * m[0] + 0.7827717662 * m[1] - 0.8086757660 * m[2])


def _linear(L: float, a: float, b: float) -> list[float]:
    x, y, z = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return [4.0767416621 * x - 3.3077115913 * y + 0.2309699292 * z, -1.2684380046 * x + 2.6097574011 * y - 0.3413193965 * z,
            -0.0041960863 * x - 0.7034186147 * y + 1.7076147010 * z]


def from_oklab(L: float, a: float, b: float) -> str:
    lin = [max(0.0, v) for v in _linear(L, a, b)]
    return _hex([12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055 for v in lin])


def lch(color: str) -> tuple[float, float, float]:
    """(lightness, chroma, hue) of a colour."""
    L, a, b = oklab(color)
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def from_lch(L: float, c: float, h: float) -> str:
    """The colour; when the screen cannot show it, the same lightness and hue with as much chroma as fits."""
    L = max(0.0, min(1.0, L))
    ca, sa = math.cos(math.radians(h)), math.sin(math.radians(h))
    fits = lambda k: all(-1e-4 <= v <= 1.0001 for v in _linear(L, k * ca, k * sa))
    if not fits(c):
        lo, hi = 0.0, c
        for _ in range(18):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if fits(mid) else (lo, mid)
        c = lo
    return from_oklab(L, c * ca, c * sa)


def mix(a: str, b: str, u: float) -> str:
    """Between two colours as the eye sees it (0 = a, 1 = b): no grey or muddy middle."""
    if u <= 0 or u >= 1:
        return _hex(rgb(a if u <= 0 else b))
    return from_oklab(*(p + (q - p) * u for p, q in zip(oklab(a), oklab(b), strict=True)))


def adjust(color: str, light: float = 0.0, chroma: float = 1.0, hue: float = 0.0) -> str:
    """Add `light` (-1 to 1), multiply the chroma, turn the hue in degrees."""
    L, c, h = lch(color)
    return from_lch(L + light, c * chroma, h + hue)


def _toward(h: float, target: float, degrees: float) -> float:
    d = (target - h + 180) % 360 - 180
    return h + max(-degrees, min(degrees, d))


def shadow(color: str, amount: float = 0.5, warm: bool = False) -> str:
    """The same material out of the light: darker and turned towards blue (`warm`: towards red, for scenes lit by something cold)."""
    L, c, h = lch(color)
    return from_lch(L * (1 - 0.4 * amount), c * (1 - 0.14 * amount) + 0.01 * amount, _toward(h, 20 if warm else 285, 22 * amount))


def light(color: str, amount: float = 0.5, cold: bool = False) -> str:
    """The same material in the light: lighter and turned towards yellow (`cold`: towards blue)."""
    L, c, h = lch(color)
    return from_lch(L + (1 - L) * 0.55 * amount, c * (1 - 0.18 * amount), _toward(h, 230 if cold else 90, 18 * amount))


def ramp(color: str, n: int = 5) -> list[str]:
    """n tones of one material, darkest first, with `color` in the middle."""
    if n < 2:
        return [_hex(rgb(color))]
    return [shadow(color, -2 * k) if k < 0 else light(color, 2 * k) if k > 0 else _hex(rgb(color)) for k in (i / (n - 1) - 0.5 for i in range(n))]


def haze(color: str, air: str, distance: float) -> str:
    """A thing seen through air: distance 0 (here) to 1 (lost in the colour of the sky)."""
    return mix(color, air, 1 - (1 - max(0.0, min(1.0, distance))) ** 1.3)


SCHEMES = {"near": (-32, 34), "opposite": (180, 180), "split": (150, 210), "triad": (120, 240)}


def palette(base: str, scheme: str = "split", dark: bool = False) -> dict[str, str]:
    """A starting point, not an answer: field, field2, ink, main, second and accent around one colour of the subject."""
    if scheme not in SCHEMES:
        raise ValueError(f"unknown scheme {scheme!r}: use {', '.join(SCHEMES)}")
    L, c, h = lch(base)
    a, b = SCHEMES[scheme]
    field = from_lch(0.24 if dark else 0.94, 0.035 if dark else 0.022, h)
    return {"field": field, "field2": adjust(field, 0.08 if dark else -0.07, 1.4), "ink": from_lch(0.94 if dark else 0.24, 0.03, h + a / 6),
            "main": _hex(rgb(base)), "second": from_lch(0.8 - L * 0.25, c * 0.55, h + a), "accent": from_lch(0.68, max(0.17, c), h + b)}


def grey(color: str) -> float:
    """How light it looks, 0 to 1: two masses that touch need at least 0.1 between them."""
    return oklab(color)[0]


class Colours:
    """A colour that changes over time. Made with `colours`."""

    def __init__(self, pairs: Sequence[Sequence[Any]]) -> None:
        if not pairs:
            raise ValueError("colours needs at least one (time, colour)")
        rows = sorted(pairs, key=lambda p: p[0])
        self.stops = [_hex(rgb(p[1])) for p in rows]
        self.place: Anim = keys(*[(p[0], i, *p[2:]) for i, p in enumerate(rows)])

    def at(self, t: float) -> str:
        v = max(0.0, min(len(self.stops) - 1.0, self.place.value(t)))
        i = min(int(v), max(0, len(self.stops) - 2))
        return self.stops[0] if len(self.stops) == 1 else mix(self.stops[i], self.stops[i + 1], v - i)


def colours(*pairs: Sequence[Any]) -> Colours:
    """colours((t, "#a"), (t, "#b", ease), ...) for `fill` or `stroke`. The ease "hold" changes it from one frame to the next."""
    return Colours(pairs)
