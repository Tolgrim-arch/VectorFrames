"""VectorFrames element system: lineless vector shapes with animatable transforms.

Every element is drawn around its own local origin (0, 0), which is also its pivot.
It is placed with `x`, `y` and transformed with `rotation` (deg), `scale_x`,
`scale_y` and `opacity`. Each of these accepts a number or an `Anim`.
SVG transform order: translate(x, y) rotate(r) scale(sx, sy) -> pivot is always correct.
"""

from __future__ import annotations

import functools
import inspect
import math
from collections.abc import Callable, Iterable, Sequence
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any, ClassVar
from xml.sax.saxutils import escape

from vectorframes.animation import Anim
from vectorframes.colour import Colours
from vectorframes.finish import as_finish
from vectorframes.pathmath import blend, bounds, longest, matched

ANIMATABLE = ("x", "y", "rotation", "scale_x", "scale_y", "opacity")
Extent = tuple[float, float, float, float]  # x0, y0, x1, y1
_DEFAULTS = {"x": 0.0, "y": 0.0, "rotation": 0.0, "scale_x": 1.0, "scale_y": 1.0, "opacity": 1.0}


PAGE: ContextVar[Any] = ContextVar("PAGE", default=None)                       # while an HTML page is written: the `Page` that collects the scripts its elements need


@dataclass
class Page:
    scripts: dict[str, str] = field(default_factory=dict)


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


def moments(moving: Iterable[Any]) -> list[float]:
    """The seconds at which a movement is measured: a grid over the first nine, and the keys of its animations, where the extremes are."""
    out = {i * 0.3 for i in range(30)}
    todo, done = list(moving), set()
    while todo:
        if id(a := todo.pop()) in done:
            continue
        done.add(id(a))
        out.update(k.t for k in a.keys)
        todo += [x for v in vars(a).values() for x in (v if isinstance(v, (list, tuple)) else (v,)) if isinstance(x, Anim)]
    return sorted(out)


def union(boxes: Sequence[Extent]) -> Extent | None:
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)) if boxes else None


# names that other libraries (SVG, CSS, canvas) give to the same thing: whoever writes them means this
_COMMON = {"cx": "x", "cy": "y", "rotate": "rotation", "angle": "rotation", "color": "fill", "colour": "fill", "strokeWidth": "stroke_width", "line_width": "stroke_width"}
_ALIASES: dict[str, dict[str, str]] = {
    "Rect": {"width": "w", "height": "h", "rx": "r", "ry": "r", "radius": "r", "corner_radius": "r"}, "Ellipse": {"r": "rx", "radius": "rx"},
    "Text": {"font_size": "size", "fontSize": "size", "font_weight": "weight", "font_family": "family", "font": "family", "content": "text", "anchor": "align", "text_anchor": "align"}, "Path": {"path": "d"},
}


# what comes after the id when it is written without names. Any other class: x, y
_ORDER = {"Rect": ("x", "y", "w", "h", "r"), "Ellipse": ("x", "y", "rx", "ry"), "Text": ("x", "y", "text", "size"), "Path": ("x", "y", "d")}


@functools.cache
def _takes(cls: type) -> tuple[frozenset[str], bool]:
    """The arguments of a class, and whether it passes on the ones it does not know."""
    ps = inspect.signature(cls.__init__).parameters
    return frozenset(ps) - {"self"}, any(p.kind is p.VAR_KEYWORD for p in ps.values())


class _Named(type):
    """It understands the names of `_ALIASES`, and `scale=` for both axes; a name it does not know is answered with the right ones."""

    def __call__(cls, *args: Any, **kw: Any) -> Any:
        if len(args) > 1 and (order := _ORDER.get(cls.__name__)):                # Rect("r", 0, 0, 300, 200), Text("t", "Hello", 0, 0, 60): as everybody writes them
            if cls.__name__ in ("Text", "Path") and isinstance(args[1], str):
                order = (order[-1], *order[:-1]) if cls.__name__ == "Path" else ("text", "x", "y", "size")
            if len(args) - 1 > len(order):
                raise TypeError(f"{cls.__name__}(id, {', '.join(order)}) and the rest by its name (fill=, opacity=...): {len(args)} arguments came without a name")
            if twice := [k for k in order[:len(args) - 1] if k in kw]:
                raise TypeError(f"{cls.__name__}: {twice[0]} is given twice, by its place and by its name. The order is (id, {', '.join(order)})")
            args, kw = args[:1], {**dict(zip(order, args[1:], strict=False)), **kw}
        names, more = _takes(cls)
        if more or kw.keys() <= names:
            return super().__call__(*args, **kw)
        if "scale" in kw and "scale" not in names and "scale_x" in names:
            s = kw.pop("scale")
            kw = {"scale_x": s, "scale_y": s, **kw}
        also = {**_COMMON, **{k: v for c in reversed(cls.__mro__) for k, v in _ALIASES.get(c.__name__, {}).items()}}
        for k in [k for k in kw if k not in names]:
            to = also.get(k)
            if to not in names:
                raise TypeError(f"{cls.__name__} has no {k!r}; it takes {', '.join(p for p in inspect.signature(cls.__init__).parameters if p != 'self')}")
            v = kw.pop(k)
            if to in kw and kw[to] != v:
                raise TypeError(f"{cls.__name__}: {k!r} is {to!r} here, and it was given twice")
            kw[to] = v
        return super().__call__(*args, **kw)


def drawn(things: Iterable[Any], duration: float, repeats: bool = False) -> list[Any]:
    """People, animals, maps and hands given as they are, without `.element(duration)`, become their drawing. repeats: in a picture that begins again, those who know how close their breath."""

    def one(e: Any) -> Any:
        if isinstance(e, Element) or not callable(getattr(e, "element", None)):
            return e
        return e.element(duration, repeats=True) if repeats and "repeats" in inspect.signature(e.element).parameters else e.element(duration)

    return [one(e) for e in things]


def _child(owner: str, e: Any) -> None:
    if isinstance(e, Element):
        return
    if callable(getattr(e, "element", None)):
        raise TypeError(f"{owner!r} was given a {type(e).__name__} that is not drawn yet: call .element(duration) and put here what it returns")
    raise TypeError(f"{owner!r} holds elements, not {type(e).__name__}" + (": put a * before the list" if isinstance(e, (list, tuple)) else ""))


@dataclass
class Element(metaclass=_Named):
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
    finish: Any = field(default=None, kw_only=True)  # "gouache" | "cutout" | "chalk" | "handmade" or a finish.Finish: ragged edges and grain

    _area: ClassVar[Any] = None
    _live: ClassVar[bool] = False
    _cap: ClassVar[str] = "round"
    _join: ClassVar[str] = "round"

    def __post_init__(self) -> None:
        if not self.id or not str(self.id).replace("_", "").replace("-", "").isalnum():
            raise ValueError(f"element id must be alphanumeric/_/-, got {self.id!r}")
        for k in ("x", "y"):
            if isinstance(v := getattr(self, k), str):
                raise TypeError(f"{type(self).__name__} {self.id!r}: {k} is a number of pixels, not {v!r}. Give the arguments by their name (x=, y=, fill=...)")
        self.finish = as_finish(self.finish)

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

    def vary(self, t: float) -> dict[str, str]:
        """Attributes that change with time besides the ones above: {"suffix|attribute": value} of the node whose id is this element's plus `suffix`.
        The keys are the same at every t, and `_shape(t)` writes the same values: shaders, matrices and masks are built on this."""
        return {}

    # -- svg -----------------------------------------------------------------
    def _defs(self, prefix: str, t: float = 0.0) -> str:
        out = "".join(p.svg(f"{prefix}{self.id}_{k}") for k, p in (("fill", self.fill), ("stroke", self.stroke)) if isinstance(p, Gradient))
        if self.blur > 0:
            out += (f'<filter id="{prefix}{self.id}_blur" x="-100%" y="-100%" width="300%" height="300%">'
                    f'<feGaussianBlur stdDeviation="{_n(self.blur)}"/></filter>')
        if self.finish:
            out = self.finish.svg(f"{prefix}{self.id}_finish", t, self._finish_box(t)) + out
        return f"<defs>{out}</defs>" if out else ""

    # -- extent --------------------------------------------------------------
    def _local_box(self) -> Extent | None:
        """What it covers around its own origin, whatever happens in time; None if it draws nothing."""
        return None

    def _outer_box(self) -> Extent | None:
        """The same in the coordinates of its parent, over the first seconds of its movement."""
        box = self._local_box()
        if box is None:
            return None
        moving = [getattr(self, p) for p in self.animated_props()]
        return union([self._carried(box, t) for t in (moments(moving) if moving else (0.0,))])

    def _carried(self, box: Extent, t: float) -> Extent:
        """A box around its origin, in the coordinates of its parent at t."""
        x, y, r, sx, sy = (self.prop(p, t) for p in ANIMATABLE[:5])
        c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
        ps = [(x + px * sx * c - py * sy * s, y + px * sx * s + py * sy * c) for px, py in ((box[0], box[1]), (box[2], box[1]), (box[0], box[3]), (box[2], box[3]))]
        return min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)

    def _box_at(self, t: float) -> Extent | None:
        """What it covers around its own origin at t, exactly."""
        return self._local_box()

    def _changes(self) -> bool:
        """Whether what it covers around its own origin depends on the time."""
        return False

    def _finish_box(self, t: float = 0.0) -> tuple[float, float, float, float] | None:
        """Where the filter works: what is covered over the first seconds, and what is covered at t, which can be more for an instant (a blow, a stretch).
        The browser's own measure ignores clips (a `solid` would need a canvas 9 times larger) and loses lines without area."""
        m = 12 + self.stroke_width + 2 * self.finish.v["edge"]
        if self._area is None and (box := self._local_box()) is not None:
            self._area = (box[0] - m, box[1] - m, box[2] - box[0] + 2 * m, box[3] - box[1] + 2 * m)
            self._live = self._changes()
        if self._area is None or not self._live or (now := self._box_at(t)) is None:
            return self._area
        x, y, w, h = self._area
        if now[0] >= x and now[1] >= y and now[2] <= x + w and now[3] <= y + h:
            return self._area
        x0, y0, x1, y1 = union([(x, y, x + w, y + h), (now[0] - m, now[1] - m, now[2] + m, now[3] + m)])
        return x0, y0, x1 - x0, y1 - y0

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
        shape = f'<g filter="url(#{prefix}{self.id}_finish)">{self._shape(t, prefix)}</g>' if self.finish else self._shape(t, prefix)
        return f'<g id="{prefix}{self.id}" transform="{self.transform_at(t)}"{attrs}>{self._defs(prefix, t)}{shape}</g>'

    def iter(self):
        yield self


@dataclass
class _Sized(Element):
    """A shape whose measures may move as well: `Ellipse(rx=keys((0, 0), (0.3, 400, "out")))`."""

    _sizes: ClassVar[tuple[str, ...]] = ()

    def _grows(self) -> bool:
        return any(isinstance(getattr(self, k), Anim) for k in self._sizes)

    _changes = _grows

    def _node(self, t: float) -> dict[str, str]:  # pragma: no cover - abstract
        """The attributes of its node that come from its measures."""
        raise NotImplementedError

    def vary(self, t: float) -> dict[str, str]:
        return {f"_n|{k}": v for k, v in self._node(t).items()} if self._grows() else {}

    def _written(self, t: float, prefix: str) -> str:
        return (f' id="{prefix}{self.id}_n"' if self._grows() else "") + "".join(f' {k}="{v}"' for k, v in self._node(t).items())

    def _local_box(self) -> Extent | None:
        moving = [v for k in self._sizes if isinstance(v := getattr(self, k), Anim)]
        return union([self._box_at(t) for t in (moments(moving) if moving else (0.0,))])


@dataclass
class Rect(_Sized):
    w: Any = 100.0
    h: Any = 100.0
    r: Any = 0.0  # corner radius
    anchor: str = "center"  # center | top_left | bottom
    _sizes: ClassVar[tuple[str, ...]] = ("w", "h", "r")

    def corner(self, t: float = 0.0) -> tuple[float, float]:
        """Its top left corner, from its own origin."""
        w, h = self.prop("w", t), self.prop("h", t)
        return (0.0 if self.anchor == "top_left" else -w / 2), {"center": -h / 2, "top_left": 0.0, "bottom": -h}[self.anchor]

    def _node(self, t: float) -> dict[str, str]:
        x, y = self.corner(t)
        return {"x": _n(x), "y": _n(y), "width": _n(max(0.0, self.prop("w", t))), "height": _n(max(0.0, self.prop("h", t))), "rx": _n(max(0.0, self.prop("r", t)))}

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        return f"<rect{self._written(t, prefix)}{self._paint(prefix, t)}/>"

    def _box_at(self, t: float) -> Extent:
        s, (x, y) = self.stroke_width / 2, self.corner(t)
        return x - s, y - s, x + self.prop("w", t) + s, y + self.prop("h", t) + s


@dataclass
class Ellipse(_Sized):
    rx: Any = 50.0
    ry: Any = None  # the same as rx
    _sizes: ClassVar[tuple[str, ...]] = ("rx", "ry")

    def radii(self, t: float = 0.0) -> tuple[float, float]:
        a = max(0.0, self.prop("rx", t))
        return a, a if self.ry is None else max(0.0, self.prop("ry", t))

    def _node(self, t: float) -> dict[str, str]:
        a, b = self.radii(t)
        return {"rx": _n(a), "ry": _n(b)}

    def _box_at(self, t: float) -> Extent:
        s, (a, b) = self.stroke_width / 2, self.radii(t)
        return -a - s, -b - s, a + s, b + s

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        still = "" if self._grows() else ' cx="0" cy="0"'
        return f"<ellipse{still}{self._written(t, prefix)}{self._paint(prefix, t)}/>"


Circle = Ellipse                                                               # Circle("sun", r=60)


class Outline:
    """An outline that is drawn anew at every moment, for limbs that bend: `Path(d=Outline(lambda t: "M..."))`.

    The function depends only on t and always writes the same commands, so that an animated SVG can go from one to the next.
    What does not bend should stay a fixed `d`: every different outline is stored in the video."""

    def __init__(self, fn: Callable[[float], str], times: tuple[float, ...] = ()) -> None:
        """times: seconds at which it reaches an extreme, if they are known: its box is measured there too."""
        self.fn, self._made, self.times = fn, {}, times

    def at(self, t: float) -> str:
        t = round(t, 5)
        if t not in self._made:
            self._made[t] = self.fn(t)
        return self._made[t]


@dataclass
class Path(Element):
    d: str | Outline = "M0 0"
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
        if self.bends() and (self.to is not None or self.draws()):
            raise ValueError(f"{self.id!r}: an Outline already changes with time; it takes neither `to` nor `draw`")

    def bends(self) -> bool:
        return isinstance(self.d, Outline)

    def morphs(self) -> bool:
        return self.to is not None and isinstance(self.morph, Anim)

    def d_at(self, t: float) -> str:
        """The outline at time t. The ends are the exact paths; in between, both are resampled and interpolated."""
        if self.bends():
            return self.d.at(t)
        if self.to is None:
            return self.d
        v = max(0.0, min(1.0, self.prop("morph", t)))
        return self.d if v <= 0 else self.to if v >= 1 else blend(*matched(self.d, self.to), round(v, 4))

    def draws(self) -> bool:
        return isinstance(self.draw, Anim) or self.draw < 1

    def length(self) -> float:
        return longest(self.d)

    def _local_box(self) -> Extent | None:
        if self.d == "M0 0":                                                   # nothing to draw
            return None
        shapes = {self.d.at(t) for t in (*moments(()), *self.d.times)} if self.bends() else {d for d in (self.d, self.to) if d}
        boxes, w = [bounds(d) for d in shapes if d != "M0 0"], self.stroke_width / 2
        if not boxes:
            return None
        return min(b[0] for b in boxes) - w, min(b[1] for b in boxes) - w, max(b[2] for b in boxes) + w, max(b[3] for b in boxes) + w

    def _changes(self) -> bool:
        return self.bends()

    def _box_at(self, t: float) -> Extent | None:
        if not self.bends():
            return self._local_box()
        d, w = self.d.at(t), self.stroke_width / 2
        if d == "M0 0":
            return None
        b = bounds(d)
        return b[0] - w, b[1] - w, b[2] + w, b[3] + w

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

    def __post_init__(self) -> None:
        super().__post_init__()
        self.text = str(self.text)                                             # Text("n", text=7) writes 7

    def _local_box(self) -> Extent:
        w = len(self.text) * (self.size * 0.85 + self.letter_spacing)          # generous: the exact measure needs the fonts
        x = {"start": 0.0, "middle": -w / 2, "end": -w}[self.align]
        return x, -self.size, x + w, self.size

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
    _inside: ClassVar[tuple[str, ...]] = ("mask", "hole")  # attributes that hold one more element each; a subclass may add its own (a matte)
    clip: Element | None = None  # a Rect, Ellipse or Path (not animated): children only show inside it
    mask: Element | None = None  # any element, which may move or draw itself: children only show where it is; its colours do not matter
    hole: Element | None = None  # the same the other way round: children are gone where it is

    def __post_init__(self) -> None:
        super().__post_init__()
        if isinstance(self.x, (list, tuple)):
            raise TypeError(f"Group({self.id!r}, [...]): write children=[...]")
        for c in self.children:
            _child(self.id, c)
        if self.mask is not None and self.hole is not None:
            raise ValueError(f"{self.id!r} has a mask and a hole: put one group inside another")
        for el, ink in ((self.mask, "#ffffff"), (self.hole, "#000000")):
            for e in el.iter() if el is not None else ():
                e.fill, e.stroke = ink if e.fill else None, ink if e.stroke else None
        if self.clip is not None and (isinstance(self.clip, (Group, Text)) or self.clip.animated_props() or self.clip._changes()):
            raise ValueError(f"clip of {self.id!r} must be a still Rect, Ellipse or Path; move the children or the group instead")

    def _local_box(self) -> Extent | None:
        return union([b for c in ([self.clip] if self.clip is not None else self.children) if (b := c._outer_box()) is not None])

    def _changes(self) -> bool:
        return self.clip is None and any(c.animated_props() or c._changes() for c in self.children)

    def _box_at(self, t: float) -> Extent | None:
        if self.clip is not None:
            return self._local_box()
        return union([c._carried(b, t) for c in self.children if (b := c._box_at(t)) is not None])

    def add(self, *els: Element) -> Group:
        for e in els:
            _child(self.id, e)
        self.children.extend(els)
        return self

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        inner = "".join(c.to_svg(t, prefix) for c in self.children)
        if (cut := self.mask or self.hole) is not None:
            all_ = '<rect x="-9999" y="-9999" width="19998" height="19998" fill="#ffffff"/>' if self.hole is not None else ""
            mid = f"{prefix}{self.id}_mask"
            inner = (f'<defs><mask id="{mid}" maskUnits="userSpaceOnUse" x="-9999" y="-9999" width="19998" height="19998">{all_}{cut.to_svg(t, prefix)}</mask></defs>'
                     f'<g mask="url(#{mid})">{inner}</g>')
        if self.clip is None:
            return inner
        cid = f"{prefix}{self.id}_clip"
        shape = self.clip._shape(0.0, prefix).replace(" ", f' transform="{self.clip.transform_at(0.0)}" ', 1)
        return f'<defs><clipPath id="{cid}">{shape}</clipPath></defs><g clip-path="url(#{cid})">{inner}</g>'

    def iter(self):
        yield self
        for c in (*self.children, *(m for m in (self.mask, self.hole) if m is not None)):
            yield from c.iter()
