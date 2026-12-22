"""VectorFrames element system: lineless vector shapes with animatable transforms.

Every element is drawn around its own local origin (0, 0), which is also its pivot.
It is placed with `x`, `y` and transformed with `rotation` (deg), `scale_x`,
`scale_y` and `opacity`. Each of these accepts a number or an `Anim`.
SVG transform order: translate(x, y) rotate(r) scale(sx, sy) -> pivot is always correct.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, ClassVar
from xml.sax.saxutils import escape

from vectorframes.animation import Anim
from vectorframes.colour import Colours
from vectorframes.pathmath import blend, longest, matched

ANIMATABLE = ("x", "y", "rotation", "scale_x", "scale_y", "opacity")
_DEFAULTS = {"x": 0.0, "y": 0.0, "rotation": 0.0, "scale_x": 1.0, "scale_y": 1.0, "opacity": 1.0}


def _n(v: float) -> str:
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


@dataclass
class Gradient:
    """Paint for `fill` or `stroke`: Gradient(("#0b1d3a", "#489fff"), angle=90) or Gradient(stops, radial=True).

    stops: colours, or (position 0-1, colour) or (position, colour, opacity). angle: 0 = left to right, 90 = top to bottom.
    A radial gradient starts at the centre of the shape; `center` moves it (fractions of the shape's box).
    """

    stops: tuple
    angle: float = 90.0
    radial: bool = False
    center: tuple[float, float] = (0.5, 0.5)

    def svg(self, gid: str) -> str:
        n = max(1, len(self.stops) - 1)
        rows = [(i / n, s, 1.0) if isinstance(s, str) else (s[0], s[1], s[2] if len(s) > 2 else 1.0) for i, s in enumerate(self.stops)]
        body = "".join(f'<stop offset="{_n(o)}" stop-color="{c}"' + (f' stop-opacity="{_n(a)}"' if a < 1 else "") + "/>" for o, c, a in rows)
        if self.radial:
            return f'<radialGradient id="{gid}" cx="{_n(self.center[0])}" cy="{_n(self.center[1])}" r="0.5">{body}</radialGradient>'
        return f'<linearGradient id="{gid}" gradientTransform="rotate({_n(self.angle)} 0.5 0.5)">{body}</linearGradient>'


@dataclass
class Element:
    id: str
    x: Any = 0.0
    y: Any = 0.0
    rotation: Any = 0.0
    scale_x: Any = 1.0
    scale_y: Any = 1.0
    opacity: Any = 1.0
    fill: str | Gradient | Colours | None = "#000000"
    stroke: str | Gradient | Colours | None = None  # lineless by default
    stroke_width: float = 0.0
    blur: float = 0.0  # static Gaussian blur in px: haze, glow, depth of field, soft shadow

    _cap: ClassVar[str] = "round"
    _join: ClassVar[str] = "round"

    def __post_init__(self) -> None:
        if not self.id or not str(self.id).replace("_", "").replace("-", "").isalnum():
            raise ValueError(f"element id must be alphanumeric/_/-, got {self.id!r}")

    # -- animation -----------------------------------------------------------
    def scale(self, s: Any) -> Element:
        """Uniform scale shortcut (same Anim drives both axes)."""
        self.scale_x = s
        self.scale_y = s
        return self

    def animated_props(self) -> list[str]:
        return [p for p in ANIMATABLE if isinstance(getattr(self, p), Anim)]

    def prop(self, name: str, t: float) -> float:
        v = getattr(self, name)
        return v.value(t) if isinstance(v, Anim) else float(v)

    def transform_at(self, t: float) -> str:
        x, y, r = self.prop("x", t), self.prop("y", t), self.prop("rotation", t)
        sx, sy = self.prop("scale_x", t), self.prop("scale_y", t)
        return f"translate({_n(x)} {_n(y)}) rotate({_n(r)}) scale({_n(sx)} {_n(sy)})"

    # -- svg -----------------------------------------------------------------
    def _defs(self, prefix: str) -> str:
        out = "".join(p.svg(f"{prefix}{self.id}_{k}") for k, p in (("fill", self.fill), ("stroke", self.stroke)) if isinstance(p, Gradient))
        if self.blur > 0:
            out += (f'<filter id="{prefix}{self.id}_blur" x="-100%" y="-100%" width="300%" height="300%">'
                    f'<feGaussianBlur stdDeviation="{_n(self.blur)}"/></filter>')
        return f"<defs>{out}</defs>" if out else ""

    def _paint(self, prefix: str = "", t: float = 0.0) -> str:
        ref = lambda paint, k: f"url(#{prefix}{self.id}_{k})" if isinstance(paint, Gradient) else paint.at(t) if isinstance(paint, Colours) else paint
        out = f' fill="{ref(self.fill, "fill") or "none"}"'
        if self.stroke and self.stroke_width > 0:
            out += f' stroke="{ref(self.stroke, "stroke")}" stroke-width="{_n(self.stroke_width)}" stroke-linecap="{self._cap}" stroke-linejoin="{self._join}"'
        return out

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:  # pragma: no cover - abstract
        raise NotImplementedError

    def to_svg(self, t: float, prefix: str = "") -> str:
        op = self.prop("opacity", t)
        attrs = "" if abs(op - 1.0) < 1e-6 else f' opacity="{_n(max(0.0, min(1.0, op)))}"'
        if self.blur > 0:
            attrs += f' filter="url(#{prefix}{self.id}_blur)"'
        return f'<g id="{prefix}{self.id}" transform="{self.transform_at(t)}"{attrs}>{self._defs(prefix)}{self._shape(t, prefix)}</g>'

    def iter(self):
        yield self


@dataclass
class Rect(Element):
    w: float = 100.0
    h: float = 100.0
    r: float = 0.0  # corner radius
    anchor: str = "center"  # center | top_left | bottom

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        ox = {"center": -self.w / 2, "top_left": 0.0, "bottom": -self.w / 2}[self.anchor]
        oy = {"center": -self.h / 2, "top_left": 0.0, "bottom": -self.h}[self.anchor]
        return f'<rect x="{_n(ox)}" y="{_n(oy)}" width="{_n(self.w)}" height="{_n(self.h)}" rx="{_n(self.r)}"{self._paint(prefix, t)}/>'


@dataclass
class Ellipse(Element):
    rx: float = 50.0
    ry: float | None = None

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        ry = self.rx if self.ry is None else self.ry
        return f'<ellipse cx="0" cy="0" rx="{_n(self.rx)}" ry="{_n(ry)}"{self._paint(prefix, t)}/>'


@dataclass
class Path(Element):
    d: str = "M0 0"
    draw: Any = 1.0  # visible fraction of the stroke, 0-1 (number or Anim): lines, routes and beams that draw themselves
    to: str | None = None  # a second shape; `morph` (0 = d, 1 = to, number or Anim) turns one into the other
    morph: Any = 0.0
    rule: str = "nonzero"  # "evenodd": overlapping subpaths leave a hole
    cap: str = "round"  # round | butt | square
    join: str = "round"  # round | miter | bevel

    def __post_init__(self) -> None:
        super().__post_init__()
        self._cap, self._join = self.cap, self.join
        if self.to is not None and self.draws():
            raise ValueError(f"{self.id!r}: a path cannot draw itself and morph at once; use two paths")

    def morphs(self) -> bool:
        return self.to is not None and isinstance(self.morph, Anim)

    def d_at(self, t: float) -> str:
        """The outline at time t. The ends are the exact paths; in between, both are resampled and interpolated."""
        if self.to is None:
            return self.d
        v = max(0.0, min(1.0, self.prop("morph", t)))
        return self.d if v <= 0 else self.to if v >= 1 else blend(*matched(self.d, self.to), round(v, 4))

    def draws(self) -> bool:
        return isinstance(self.draw, Anim) or self.draw < 1

    def length(self) -> float:
        return longest(self.d)

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        dash = ""
        if self.draws():
            n, v = self.length(), max(0.0, min(1.0, self.prop("draw", t)))
            # the extra 50 px keep the round cap of an undrawn line off screen
            dash = f' stroke-dasharray="{_n(n)} {_n(n + 100)}" stroke-dashoffset="{_n(n * (1 - v) + (50 if v <= 0 else 0))}"'
        rule = ' fill-rule="evenodd" clip-rule="evenodd"' if self.rule == "evenodd" else ""
        return f'<path d="{escape(self.d_at(t))}"{rule}{self._paint(prefix, t)}{dash}/>'


@dataclass
class Text(Element):
    text: str = ""
    size: float = 64.0
    weight: int = 800
    family: str = "Inter, 'Helvetica Neue', Arial, sans-serif"
    align: str = "middle"  # start | middle | end
    letter_spacing: float = 0.0

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        ls = f' letter-spacing="{_n(self.letter_spacing)}"' if self.letter_spacing else ""
        return (
            f'<text x="0" y="0" text-anchor="{self.align}" dominant-baseline="central" font-family="{escape(self.family)}" '
            f'font-size="{_n(self.size)}" font-weight="{self.weight}"{ls}{self._paint(prefix, t)}>{escape(self.text)}</text>'
        )


@dataclass
class Group(Element):
    children: list[Element] = field(default_factory=list)
    fill: str | None = None
    clip: Element | None = None  # a Rect, Ellipse or Path (not animated): children only show inside it

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.clip is not None and (isinstance(self.clip, (Group, Text)) or self.clip.animated_props()):
            raise ValueError(f"clip of {self.id!r} must be a still Rect, Ellipse or Path; move the children or the group instead")

    def add(self, *els: Element) -> Group:
        self.children.extend(els)
        return self

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        inner = "".join(c.to_svg(t, prefix) for c in self.children)
        if self.clip is None:
            return inner
        cid = f"{prefix}{self.id}_clip"
        shape = self.clip._shape(0.0, prefix).replace(" ", f' transform="{self.clip.transform_at(0.0)}" ', 1)
        return f'<defs><clipPath id="{cid}">{shape}</clipPath></defs><g clip-path="url(#{cid})">{inner}</g>'

    def iter(self):
        yield self
        for c in self.children:
            yield from c.iter()
