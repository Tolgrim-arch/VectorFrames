"""VectorFrames element system: lineless vector shapes with animatable transforms.

Every element is drawn around its own local origin (0, 0), which is also its pivot.
It is placed with `x`, `y` and transformed with `rotation` (deg), `scale_x`,
`scale_y` and `opacity`. Each of these accepts a number or an `Anim`.
SVG transform order: translate(x, y) rotate(r) scale(sx, sy) -> pivot is always correct.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from xml.sax.saxutils import escape

from vectorframes.animation import Anim

ANIMATABLE = ("x", "y", "rotation", "scale_x", "scale_y", "opacity")
_DEFAULTS = {"x": 0.0, "y": 0.0, "rotation": 0.0, "scale_x": 1.0, "scale_y": 1.0, "opacity": 1.0}


def _n(v: float) -> str:
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


@dataclass
class Element:
    id: str
    x: Any = 0.0
    y: Any = 0.0
    rotation: Any = 0.0
    scale_x: Any = 1.0
    scale_y: Any = 1.0
    opacity: Any = 1.0
    fill: str | None = "#000000"
    stroke: str | None = None  # lineless by default
    stroke_width: float = 0.0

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
    def _paint(self) -> str:
        out = f' fill="{self.fill or "none"}"'
        if self.stroke and self.stroke_width > 0:
            out += f' stroke="{self.stroke}" stroke-width="{_n(self.stroke_width)}" stroke-linecap="round" stroke-linejoin="round"'
        return out

    def _shape(self) -> str:  # pragma: no cover - abstract
        raise NotImplementedError

    def to_svg(self, t: float, prefix: str = "") -> str:
        op = self.prop("opacity", t)
        op_attr = "" if abs(op - 1.0) < 1e-6 else f' opacity="{_n(max(0.0, min(1.0, op)))}"'
        return f'<g id="{prefix}{self.id}" transform="{self.transform_at(t)}"{op_attr}>{self._shape()}</g>'

    def iter(self):
        yield self


@dataclass
class Rect(Element):
    w: float = 100.0
    h: float = 100.0
    r: float = 0.0  # corner radius
    anchor: str = "center"  # center | top_left | bottom

    def _shape(self) -> str:
        ox = {"center": -self.w / 2, "top_left": 0.0, "bottom": -self.w / 2}[self.anchor]
        oy = {"center": -self.h / 2, "top_left": 0.0, "bottom": -self.h}[self.anchor]
        return f'<rect x="{_n(ox)}" y="{_n(oy)}" width="{_n(self.w)}" height="{_n(self.h)}" rx="{_n(self.r)}"{self._paint()}/>'


@dataclass
class Ellipse(Element):
    rx: float = 50.0
    ry: float | None = None

    def _shape(self) -> str:
        ry = self.rx if self.ry is None else self.ry
        return f'<ellipse cx="0" cy="0" rx="{_n(self.rx)}" ry="{_n(ry)}"{self._paint()}/>'


@dataclass
class Path(Element):
    d: str = "M0 0"

    def _shape(self) -> str:
        return f'<path d="{escape(self.d)}"{self._paint()}/>'


@dataclass
class Text(Element):
    text: str = ""
    size: float = 64.0
    weight: int = 800
    family: str = "Inter, 'Helvetica Neue', Arial, sans-serif"
    align: str = "middle"  # start | middle | end
    letter_spacing: float = 0.0

    def _shape(self) -> str:
        ls = f' letter-spacing="{_n(self.letter_spacing)}"' if self.letter_spacing else ""
        return (
            f'<text x="0" y="0" text-anchor="{self.align}" dominant-baseline="central" font-family="{escape(self.family)}" '
            f'font-size="{_n(self.size)}" font-weight="{self.weight}"{ls}{self._paint()}>{escape(self.text)}</text>'
        )


@dataclass
class Group(Element):
    children: list[Element] = field(default_factory=list)
    fill: str | None = None

    def add(self, *els: Element) -> Group:
        self.children.extend(els)
        return self

    def _shape(self) -> str:  # children rendered by to_svg
        return ""

    def to_svg(self, t: float, prefix: str = "") -> str:
        op = self.prop("opacity", t)
        op_attr = "" if abs(op - 1.0) < 1e-6 else f' opacity="{_n(max(0.0, min(1.0, op)))}"'
        inner = "".join(c.to_svg(t, prefix) for c in self.children)
        return f'<g id="{prefix}{self.id}" transform="{self.transform_at(t)}"{op_attr}>{inner}</g>'

    def iter(self):
        yield self
        for c in self.children:
            yield from c.iter()
