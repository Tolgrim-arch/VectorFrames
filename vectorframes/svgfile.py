"""SVG files in and out: logos and drawings as elements that can be animated, and drawings or whole videos as one .svg that moves on its own.

    mark = load_svg("mark", "projects/x/assets/godot.svg", w=420, x=540, y=800)
    mark.parts[0].scale(pop_in(0.4));  mark.part("eye").opacity = keys(...)
    save_svg(composition, "drawing.svg", at=1.0)        # still
    save_svg(composition, "loop.svg")                   # animated, with nothing else: no script, no fonts embedded
"""

from __future__ import annotations

import copy
import math
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path as File
from typing import Any

from vectorframes.animation import Anim
from vectorframes.colour import Colours, rgb
from vectorframes.composition import Composition, Scene
from vectorframes.elements import Element, Gradient, Group, Path, Text, _n, drawn
from vectorframes.pathmath import Matrix, blend, bounds, matched, transform

_ID: Matrix = (1, 0, 0, 1, 0, 0)
_NAMES = {"black": "#000000", "white": "#ffffff", "red": "#ff0000", "green": "#008000", "blue": "#0000ff", "yellow": "#ffff00", "orange": "#ffa500", "gray": "#808080",
          "grey": "#808080", "silver": "#c0c0c0", "navy": "#000080", "purple": "#800080", "teal": "#008080", "gold": "#ffd700", "pink": "#ffc0cb", "brown": "#a52a2a",
          "cyan": "#00ffff", "magenta": "#ff00ff", "lime": "#00ff00", "maroon": "#800000", "tomato": "#ff6347", "crimson": "#dc143c"}
_INHERITED = ("fill", "stroke", "stroke-width", "fill-rule", "fill-opacity", "stroke-opacity", "stroke-linecap", "stroke-linejoin", "color", "visibility")
_SHAPES = ("path", "rect", "circle", "ellipse", "line", "polyline", "polygon")
_SKIP = ("defs", "symbol", "title", "desc", "metadata", "style", "clipPath", "linearGradient", "radialGradient", "namedview", "script")


def _mul(m: Matrix, n: Matrix) -> Matrix:
    a, b, c, d, e, f = m
    g, h, i, j, k, o = n
    return a * g + c * h, b * g + d * h, a * i + c * j, b * i + d * j, a * k + c * o + e, b * k + d * o + f


def _matrix(text: str) -> Matrix:
    m = _ID
    for name, raw in re.findall(r"(\w+)\s*\(([^)]*)\)", text or ""):
        v = [float(x) for x in re.findall(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", raw)]
        if name == "matrix":
            n = tuple(v)
        elif name == "translate":
            n = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale":
            n = (v[0], 0, 0, v[-1], 0, 0)
        elif name == "rotate":
            c, s = math.cos(math.radians(v[0])), math.sin(math.radians(v[0]))
            n = (c, s, -s, c, 0, 0)
            if len(v) == 3:
                n = _mul(_mul((1, 0, 0, 1, v[1], v[2]), n), (1, 0, 0, 1, -v[1], -v[2]))
        elif name in ("skewX", "skewY"):
            k = math.tan(math.radians(v[0]))
            n = (1, 0, k, 1, 0, 0) if name == "skewX" else (1, k, 0, 1, 0, 0)
        else:
            continue
        m = _mul(m, n)  # type: ignore[arg-type]
    return m


def _len(v: str | None, whole: float = 0.0, default: float = 0.0) -> float:
    m = re.match(r"\s*([-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?)\s*(%|[a-z]*)", v or "")
    if not m:
        return default
    return float(m.group(1)) * {"%": whole / 100, "pt": 4 / 3, "pc": 16, "mm": 96 / 25.4, "cm": 96 / 2.54, "in": 96, "em": 16, "rem": 16}.get(m.group(2), 1)


def _colour(v: str) -> tuple[str, float]:
    """(#rrggbb, opacity) of a CSS colour."""
    v = v.strip().lower()
    if m := re.match(r"rgba?\(([^)]*)\)", v):
        n = re.findall(r"[\d.]+%?", m.group(1))
        c = [round(float(x[:-1]) * 2.55) if x.endswith("%") else round(float(x)) for x in n[:3]]
        a = (float(n[3][:-1]) / 100 if n[3].endswith("%") else float(n[3])) if len(n) > 3 else 1.0
        return "#" + "".join(f"{min(255, x):02x}" for x in c), a
    if re.fullmatch(r"#[0-9a-f]{8}|#[0-9a-f]{4}", v):
        k = (len(v) - 1) // 4
        return v[:-k], int(v[-k:] * (3 - k), 16) / 255
    v = _NAMES.get(v, v)
    rgb(v)
    return v, 1.0


@dataclass
class PlacedGradient(Gradient):
    """A gradient of a file, in the coordinates of its shape."""

    coords: str = ""

    def svg(self, gid: str) -> str:
        tag = "radialGradient" if self.radial else "linearGradient"
        body = "".join(f'<stop offset="{_n(o)}" stop-color="{c}"' + (f' stop-opacity="{_n(a)}"' if a < 1 else "") + "/>" for o, c, a in self.stops)
        return f'<{tag} id="{gid}" gradientUnits="userSpaceOnUse" {self.coords}>{body}</{tag}>'


@dataclass
class Drawing(Group):
    """An imported file. `.parts`: its shapes from back to front, each turning and scaling around its own centre."""

    parts: list[Element] = field(default_factory=list)
    names: dict[str, list[Element]] = field(default_factory=dict)
    missing: list[str] = field(default_factory=list)  # what the file has and this engine does not draw
    size: tuple[float, float] = (0.0, 0.0)

    def part(self, name: str) -> Element:
        """The shape that the file calls `name`; if that is a group of several, use `named`."""
        found = self.named(name)
        if len(found) > 1:
            raise ValueError(f"{name!r} has {len(found)} shapes: use .named({name!r})")
        return found[0]

    def named(self, name: str) -> list[Element]:
        if name not in self.names:
            raise ValueError(f"{self.id!r} has no part {name!r}: " + (", ".join(self.names) or "the file names none; use .parts[i]"))
        return self.names[name]

    def recolour(self, **swap: str) -> Drawing:
        """recolour(all="#ffffff") for one ink. A logo that belongs to somebody keeps its colours or goes in one ink; it is not repainted."""
        for p in self.parts:
            for e in p.iter():
                if isinstance(e, Path):
                    e.fill, e.stroke = swap["all"] if e.fill else e.fill, swap["all"] if e.stroke else e.stroke
        return self


class _Reader:
    def __init__(self, id: str, root: ET.Element) -> None:
        self.id, self.root = id, root
        for e in root.iter():
            e.tag = str(e.tag).rsplit("}", 1)[-1]
            for k in [k for k in e.attrib if "}" in k]:
                e.attrib.setdefault(k.rsplit("}", 1)[-1], e.attrib.pop(k))
        self.ids = {e.get("id"): e for e in root.iter() if e.get("id")}
        self.rules = [(sel.strip(), self._decl(body)) for e in root.iter("style")
                      for sels, body in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", e.text or "", flags=re.DOTALL)) for sel in sels.split(",")]
        self.parts: list[Element] = []
        self.names: dict[str, list[Element]] = {}
        self.missing: set[str] = set()

    @staticmethod
    def _decl(text: str) -> dict[str, str]:
        return {k.strip(): v.replace("!important", "").strip() for k, _, v in (x.partition(":") for x in text.split(";")) if v}

    def style(self, e: ET.Element, up: dict[str, str]) -> dict[str, str]:
        out = {k: v for k, v in up.items() if k in _INHERITED}
        own = {k: v for k, v in e.attrib.items() if k in (*_INHERITED, "opacity", "display", "clip-path", "mask", "filter", "stop-color", "stop-opacity", "offset")}
        for sel, decl in self.rules:
            if sel in ("*", e.tag, f"#{e.get('id')}") or sel.lstrip(e.tag if sel.startswith(f"{e.tag}.") else "").startswith(".") and sel.split(".")[-1] in (e.get("class") or "").split():
                own.update(decl)
        own.update(self._decl(e.get("style") or ""))
        return {**out, **{k: v for k, v in own.items() if v != "inherit"}}

    def ref(self, v: str | None) -> ET.Element | None:
        m = re.search(r"#([^)\"']+)", v or "")
        return self.ids.get(m.group(1)) if m else None

    @staticmethod
    def outline(e: ET.Element, box: tuple[float, float]) -> str:
        w, h = box
        g = lambda k, whole=w: _len(e.get(k), whole)
        if e.tag == "path":
            return e.get("d") or ""
        if e.tag == "rect":
            x, y, rw, rh = g("x"), g("y", h), g("width"), g("height", h)
            rx, ry = _len(e.get("rx"), w, -1), _len(e.get("ry"), h, -1)
            rx, ry = min(rw / 2, max(0, rx if rx >= 0 else ry)), min(rh / 2, max(0, ry if ry >= 0 else rx))
            if rw <= 0 or rh <= 0:
                return ""
            if not rx or not ry:
                return f"M{x} {y}h{rw}v{rh}h{-rw}Z"
            a = lambda dx, dy: f"a{rx} {ry} 0 0 1 {dx} {dy}"
            return f"M{x + rx} {y}h{rw - 2 * rx}{a(rx, ry)}v{rh - 2 * ry}{a(-rx, ry)}h{2 * rx - rw}{a(-rx, -ry)}v{2 * ry - rh}{a(rx, -ry)}Z"
        if e.tag in ("circle", "ellipse"):
            rx, ry = (g("r"), g("r")) if e.tag == "circle" else (g("rx"), g("ry", h))
            return f"M{g('cx') - rx} {g('cy', h)}a{rx} {ry} 0 1 1 {2 * rx} 0a{rx} {ry} 0 1 1 {-2 * rx} 0Z" if rx > 0 and ry > 0 else ""
        if e.tag == "line":
            return f"M{g('x1')} {g('y1', h)}L{g('x2')} {g('y2', h)}"
        n = re.findall(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", e.get("points") or "")
        return "M" + " ".join(n) + ("Z" if e.tag == "polygon" else "") if len(n) > 3 else ""

    def gradient(self, g: ET.Element, m: Matrix, d: str) -> tuple[Gradient | str | None, float]:
        """m: from the shape's own coordinates to the finished ones."""
        chain, seen = [g], set()
        while (nxt := self.ref(chain[-1].get("href"))) is not None and id(nxt) not in seen:
            seen.add(id(nxt))
            chain.append(nxt)
        get = lambda k, default: next((e.get(k) for e in chain if e.get(k) is not None), default)
        rows = next(([s for s in e if s.tag == "stop"] for e in chain if any(s.tag == "stop" for s in e)), [])
        stops = []
        for s in rows:
            st = self.style(s, {})
            c, a = _colour(st.get("stop-color", "black"))
            stops.append((max(0.0, min(1.0, _len(s.get("offset"), 1))), c, a * _len(st.get("stop-opacity"), 1, 1)))
        if not stops:
            return None, 1.0
        if len(stops) == 1:
            return stops[0][1], stops[0][2]
        units = get("gradientUnits", "objectBoundingBox")
        if units == "objectBoundingBox":
            x0, y0, x1, y1 = bounds(d)
            m = _mul(m, (x1 - x0, 0, 0, y1 - y0, x0, y0))
        m = _mul(m, _matrix(get("gradientTransform", "")))
        whole = 1.0 if units == "objectBoundingBox" else self.box[0]
        radial = g.tag == "radialGradient"
        base = {"cx": "50%", "cy": "50%", "r": "50%"} if radial else {"x1": "0%", "y1": "0%", "x2": "100%", "y2": "0%"}
        keys_ = (*base, "fx", "fy") if radial else tuple(base)
        c = " ".join(f'{k}="{_len(v, whole):.10g}"' for k in keys_ if (v := get(k, base.get(k))) is not None)
        spread = get("spreadMethod", "pad")
        t = " ".join(f"{v:.10g}" for v in m)
        return PlacedGradient(tuple(stops), radial=radial, coords=f'{c} gradientTransform="matrix({t})"' + (f' spreadMethod="{spread}"' if spread != "pad" else "")), 1.0

    def shape(self, e: ET.Element, m: Matrix, st: dict[str, str], opacity: float, names: list[str], clips: list[tuple[str, str]]) -> None:
        d = self.outline(e, self.box)
        try:
            box = bounds(transform(d, m, 4))
        except ValueError:
            return
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        own = _mul((1, 0, 0, 1, -cx, -cy), m)
        paint: dict[str, Any] = {"fill": None, "stroke": None}
        alpha = {"fill": 1.0, "stroke": 1.0}
        for k, default in (("fill", "black"), ("stroke", "none")):
            v = st.get(k, default)
            v = st.get("color", "black") if v.lower() == "currentcolor" else v
            if v in ("none", "transparent"):
                continue
            if v.startswith("url("):
                g = self.ref(v)
                if g is None or "Gradient" not in g.tag:
                    self.missing.add(g.tag if g is not None else f"paint {v}")
                    continue
                paint[k], alpha[k] = self.gradient(g, own, d)
            else:
                try:
                    paint[k], alpha[k] = _colour(v)
                except ValueError:
                    self.missing.add(f"colour {v}")
                    paint[k] = "#000000"
            alpha[k] *= _len(st.get(f"{k}-opacity"), 1, 1)
        width = _len(st.get("stroke-width"), self.box[0], 1) * math.sqrt(abs(own[0] * own[3] - own[1] * own[2]))
        if width <= 0:
            paint["stroke"] = None
        if not paint["fill"] and not paint["stroke"]:
            return
        n = len(self.parts)
        kw = {"d": transform(d, own, 3), "rule": st.get("fill-rule", "nonzero"), "cap": st.get("stroke-linecap", "butt"), "join": st.get("stroke-linejoin", "miter").replace("arcs", "miter")}
        if paint["fill"] and paint["stroke"] and abs(alpha["fill"] - alpha["stroke"]) > 0.01:
            el: Element = Group(f"{self.id}_p{n}", x=cx, y=cy, opacity=opacity, children=[
                Path(f"{self.id}_p{n}_f", fill=paint["fill"], opacity=alpha["fill"], **kw),
                Path(f"{self.id}_p{n}_s", fill=None, stroke=paint["stroke"], stroke_width=width, opacity=alpha["stroke"], **kw)])
        else:
            el = Path(f"{self.id}_p{n}", x=cx, y=cy, fill=paint["fill"], stroke=paint["stroke"], stroke_width=width if paint["stroke"] else 0,
                      opacity=opacity * alpha["fill" if paint["fill"] else "stroke"], **kw)
        for k, (c, rule) in enumerate(clips):
            el = Group(f"{self.id}_p{n}_c{k}", x=0, y=0, children=[el], clip=Path(f"{self.id}_p{n}_k{k}", d=c, rule=rule))
        self.parts.append(el)
        for name in names:
            self.names.setdefault(name, []).append(el)

    def walk(self, e: ET.Element, m: Matrix, up: dict[str, str], opacity: float, names: list[str], clips: list[tuple[str, str]], depth: int = 0) -> None:
        if depth > 60 or e.tag in _SKIP and depth:
            return
        st = self.style(e, up)
        if st.get("display") == "none" or st.get("visibility") in ("hidden", "collapse"):
            return
        opacity *= _len(st.get("opacity"), 1, 1)
        if depth:
            m = _mul(m, _matrix(e.get("transform", "")))
        label = e.get("label") or e.get("id")
        names = [*names, label] if label and depth else names
        self.missing |= {k for k in ("mask", "filter") if st.get(k, "none") != "none"}
        if st.get("clip-path", "none") != "none" and (c := self.ref(st["clip-path"])) is not None:
            if c.get("clipPathUnits") == "objectBoundingBox":
                self.missing.add("clip in box units")
            else:
                cm = _mul(m, _matrix(c.get("transform", "")))
                shapes = []
                for s in c.iter():
                    sm = _mul(cm, _matrix(s.get("transform", "")))
                    if s.tag == "use" and (r := self.ref(s.get("href"))) is not None:
                        sm, s = _mul(_mul(sm, (1, 0, 0, 1, _len(s.get("x")), _len(s.get("y")))), _matrix(r.get("transform", ""))), r
                    if s.tag in _SHAPES and (o := self.outline(s, self.box)):
                        shapes.append((s, transform(o, sm, 3)))
                d = "".join(o for _, o in shapes)
                rule = next((s.get("clip-rule") for s, _ in shapes if s.get("clip-rule")), "nonzero")
                clips = [*clips, (d or "M0 0Z", rule)]
        if e.tag in _SHAPES:
            self.shape(e, m, st, opacity, names, clips)
        elif e.tag == "use":
            if (r := self.ref(e.get("href"))) is not None:
                m = _mul(m, (1, 0, 0, 1, _len(e.get("x")), _len(e.get("y"))))
                if r.tag == "symbol":
                    box = [float(v) for v in re.findall(r"[-+.\deE]+", r.get("viewBox") or "")]
                    if len(box) == 4 and e.get("width"):
                        k = min(_len(e.get("width"), self.box[0]) / box[2], _len(e.get("height") or e.get("width"), self.box[1]) / box[3])
                        m = _mul(m, (k, 0, 0, k, -box[0] * k, -box[1] * k))
                    for c in r:
                        self.walk(c, m, self.style(r, st), opacity, names, clips, depth + 1)
                else:
                    self.walk(r, m, st, opacity, names, clips, depth + 1)
        elif e.tag in ("svg", "g", "a", "switch"):
            if e.tag == "svg" and depth:
                m = _mul(m, (1, 0, 0, 1, _len(e.get("x")), _len(e.get("y"))))
            for c in e:
                self.walk(c, m, st, opacity, names, clips, depth + 1)
        elif e.tag in ("text", "image", "foreignObject", "animate", "animateTransform", "tspan"):
            self.missing.add(e.tag)

    def read(self) -> tuple[float, float, float, float]:
        v = [float(x) for x in re.findall(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", self.root.get("viewBox") or "")]
        if len(v) != 4 or v[2] <= 0 or v[3] <= 0:
            v = [0, 0, _len(self.root.get("width"), 300, 300), _len(self.root.get("height"), 150, 150)]
        self.box = (v[2], v[3])
        return v[0], v[1], v[2], v[3]


def load_svg(id: str, source: str | File, w: float | None = None, h: float | None = None, *, fit: str = "drawing", strict: bool = True, **kw: Any) -> Drawing:
    """An SVG file (or its text) as a `Drawing` centred on (x, y) and `w` px wide or `h` px high (both: it fits inside).

    fit: "drawing" measures what is drawn, "page" the whole canvas of the file. Text, images, masks and filters are not drawn: `strict` stops there
    and says so (convert text to outlines in the file), strict=False leaves them out and lists them in `.missing`."""
    text = str(source)
    if "<svg" not in text:
        f = File(source)
        if not f.is_file():
            raise FileNotFoundError(f"{f} not found: save the .svg inside the project (assets/) and commit it")
        text = f.read_text(encoding="utf-8-sig")
    if re.search(r"<!ENTITY", text, re.IGNORECASE):
        raise ValueError("the SVG declares entities, which are not read: open it in an editor and save it as plain SVG")
    try:
        root = ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", text, flags=re.IGNORECASE))
    except ET.ParseError as exc:
        raise ValueError(f"not a valid SVG ({exc}): was a web page saved instead of the file?") from None

    def run(m: Matrix) -> _Reader:
        r = _Reader(id, copy.deepcopy(root))
        r.read()
        r.walk(r.root, m, {}, 1.0, [], [])
        return r

    first = _Reader(id, copy.deepcopy(root))
    x0, y0, bw, bh = first.read()
    if fit == "drawing":
        first.walk(first.root, _ID, {}, 1.0, [], [])
        boxes = [(b, e.x if isinstance(e, Path) else 0, e.y if isinstance(e, Path) else 0) for p in first.parts for e in p.iter() if isinstance(e, Path) for b in [bounds(e.d)]]
        if boxes:
            ax, ay = max(x0, min(b[0] + x for b, x, _ in boxes)), max(y0, min(b[1] + y for b, _, y in boxes))
            bw, bh = min(x0 + bw, max(b[2] + x for b, x, _ in boxes)) - ax, min(y0 + bh, max(b[3] + y for b, _, y in boxes)) - ay
            x0, y0 = ax, ay
    if bw <= 0 or bh <= 0:
        raise ValueError(f"{id!r}: the file draws nothing inside its canvas")
    k = min(w / bw if w else math.inf, h / bh if h else math.inf)
    k = 1.0 if k == math.inf else k
    r = run((k, 0, 0, k, -(x0 + bw / 2) * k, -(y0 + bh / 2) * k))
    if not r.parts:
        raise ValueError(f"{id!r}: no shapes to draw" + (f" (it only has {', '.join(sorted(r.missing))})" if r.missing else ""))
    if r.missing and strict:
        raise ValueError(f"{id!r}: this engine does not draw {', '.join(sorted(r.missing))} of the file. Convert text to outlines and simplify it, or pass strict=False and look at the result")
    return Drawing(id, children=list(r.parts), parts=r.parts, names=r.names, missing=sorted(r.missing), size=(bw * k, bh * k), **kw)


# ----------------------------------------------------------------------------- writing
def _reduce(rows: list[tuple[float, ...]], tol: tuple[float, ...]) -> list[int]:
    """Indexes to keep so that straight lines between them stay within `tol` of every row."""
    keep, stack = {0, len(rows) - 1}, [(0, len(rows) - 1)]
    while stack:
        a, b = stack.pop()
        worst, at = 1.0, -1
        for i in range(a + 1, b):
            u = (i - a) / (b - a)
            e = max(abs(rows[a][k] + (rows[b][k] - rows[a][k]) * u - rows[i][k]) / tol[k] for k in range(len(tol)))
            if e > worst:
                worst, at = e, i
        if at > 0:
            keep.add(at)
            stack += [(a, at), (at, b)]
    return sorted(keep)


def _unmatrix(text: str) -> tuple[str, str, str, str]:
    """A transform as the four that SMIL can animate: translate, rotate, skewX and scale."""
    a, b, c, d, e, f = _matrix(text)
    sx = math.hypot(a, b) or 1e-9
    r = math.atan2(b, a)
    shear, sy = c * math.cos(r) + d * math.sin(r), d * math.cos(r) - c * math.sin(r)
    return f"{_n(e)} {_n(f)}", _n(math.degrees(r)), _n(math.degrees(math.atan(shear / (sy or 1e-9)))), f"{_n(sx)} {_n(sy)}"


class _Writer:
    def __init__(self, comp: Composition, fps: int, repeat: bool) -> None:
        self.comp, self.fps, self.total = comp, fps, comp.duration
        self.end = 'repeatCount="indefinite"' if repeat else 'fill="freeze"'

    def animate(self, name: str, times: list[float], values: list[str], *, kind: str = "", steps: bool = False) -> str:
        """One SMIL animation over the whole piece; `times` in seconds of the piece."""
        if len(set(values)) < 2:
            return ""
        t, v = [x / self.total for x in times], list(values)
        if t[0] > 0:
            t, v = [0.0, *t], [v[0], *v]
        if t[-1] < 1:
            t, v = [*t, 1.0], [*v, v[-1]]
        t[0], t[-1] = 0.0, 1.0
        tag = f'animateTransform attributeName="transform" type="{kind}" additive="{"replace" if kind == "translate" else "sum"}"' if kind else f'animate attributeName="{name}"'
        mode = ' calcMode="discrete"' if steps else ""
        times_ = ";".join(f"{x:.5f}".rstrip("0").rstrip(".") for x in t)
        return f'<{tag} values="{";".join(v)}" keyTimes="{times_}" dur="{self.total:g}s"{mode} {self.end}/>'

    def tracks(self, start: float, dur: float) -> list[float]:
        f0 = round(start * self.fps)
        n = max(1, round((start + dur) * self.fps) - f0)
        return [(f0 + f) / self.fps - start for f in range(n + 1)]

    def element(self, e: Element, prefix: str, start: float, dur: float) -> str:
        ts = self.tracks(start, dur)
        whole = lambda t: min(self.total, t + start)

        def line(props: tuple[str, ...], tol: tuple[float, ...]) -> tuple[list[float], list[tuple[float, ...]]]:
            rows = [tuple(e.prop(p, t) for p in props) for t in ts]
            idx = _reduce(rows, tol)
            return [whole(ts[i]) for i in idx], [rows[i] for i in idx]

        out = e.to_svg(0.0, prefix) if not isinstance(e, Group) else None
        move = ""
        if any(isinstance(getattr(e, p), Anim) for p in ("x", "y", "rotation", "scale_x", "scale_y")):
            for kind, props, tol in (("translate", ("x", "y"), (0.35, 0.35)), ("rotate", ("rotation",), (0.12,)), ("scale", ("scale_x", "scale_y"), (0.002, 0.002))):
                t, rows = line(props, tol)
                values = [" ".join(_n(v) for v in r) for r in rows]
                if kind == "translate" and len(set(values)) < 2:                 # the first one replaces the attribute, so it always has to be there
                    values = [values[0], values[0] + " "]
                    t = [0.0, self.total]
                elif len(set(values)) < 2:
                    if values[0] in ("0", "1 1"):
                        continue
                    values, t = [values[0], values[0] + " "], [0.0, self.total]
                move += self.animate("transform", t, values, kind=kind)
        if isinstance(e.opacity, Anim):
            t, rows = line(("opacity",), (0.008,))
            move += self.animate("opacity", t, [_n(max(0.0, min(1.0, r[0]))) for r in rows])
        if isinstance(e, Group):
            head, inside = _hollow(e)
            head = self.boil(e, self.vary(e, head.to_svg(0.0, prefix), prefix, ts, whole), ts, whole).replace(">", ">" + move, 1)
            for i, c in enumerate(inside):
                head = head.replace(f"<!--{i}-->", self.element(c, prefix, start, dur), 1)
            return head
        assert out is not None
        own = ""
        if isinstance(e, Path) and isinstance(e.draw, Anim):
            n = e.length()
            rows = [(n * (1 - max(0.0, min(1.0, e.prop("draw", t)))) + (50 if e.prop("draw", t) <= 0 else 0),) for t in ts]
            idx = _reduce(rows, (max(0.5, n * 0.002),))
            own += self.animate("stroke-dashoffset", [whole(ts[i]) for i in idx], [_n(rows[i][0]) for i in idx])
        if isinstance(e, Path) and e.morphs():
            a, b, closed = matched(e.d, e.to)
            rows = [(max(0.0, min(1.0, e.prop("morph", t))),) for t in ts]
            idx = _reduce(rows, (0.01,))
            own += self.animate("d", [whole(ts[i]) for i in idx], [blend(a, b, closed, rows[i][0]) for i in idx])
            out = out.replace(f'd="{e.d_at(0.0)}"', f'd="{blend(a, b, closed, rows[0][0])}"', 1)
        if isinstance(e, Path) and e.bends():
            shapes = [e.d_at(t) for t in ts]
            rows = [tuple(float(n) for n in re.findall(r"-?[\d.]+", d)) for d in shapes]
            same = len({re.sub(r"[-\d. ]+", " ", d) for d in shapes}) == 1 and len({len(r) for r in rows}) == 1
            idx = _reduce(rows, (0.8,) * len(rows[0])) if same else [i for i in range(len(ts)) if i == 0 or shapes[i] != shapes[i - 1]]
            own += self.animate("d", [whole(ts[i]) for i in idx], [shapes[i] for i in idx], steps=not same)
        for k in ("fill", "stroke"):
            if isinstance(c := getattr(e, k), Colours):
                rows = [tuple(255 * v for v in rgb(c.at(t))) for t in ts]
                idx = _reduce(rows, (2.0, 2.0, 2.0))
                own += self.animate(k, [whole(ts[i]) for i in idx], [c.at(ts[i]) for i in idx])
        if own and isinstance(e, Text):
            out = out.replace("</text>", own + "</text>", 1)
        elif own:
            tag = re.findall(r"<(path|rect|ellipse)\b", out)[-1]
            out = re.sub(r"/>((?:</g>)+)$", lambda m: f">{own}</{tag}>{m[1]}", out)
        out = self.boil(e, self.vary(e, out, prefix, ts, whole), ts, whole)
        return out.replace(">", ">" + move, 1)

    def boil(self, e: Element, text: str, ts: list[float], whole: Any) -> str:
        """The noise of a finish that trembles takes another seed several times per second."""
        if not (e.finish and e.finish.boils):
            return text
        seeds = [e.finish.seed_at(t) for t in ts]
        idx = [i for i in range(len(ts)) if i == 0 or seeds[i] != seeds[i - 1]]
        own = text.index("</filter>")
        moving = re.sub(r'(<feTurbulence [^>]*seed=")(\d+)("[^>]*)/>', lambda m: f"{m[1]}{m[2]}{m[3]}>" + self.animate("seed", [whole(ts[i]) for i in idx], [str(seeds[i] + int(m[2]) - seeds[0]) for i in idx], steps=True) + "</feTurbulence>", text[:own])
        return moving + text[own:]

    def vary(self, e: Element, text: str, prefix: str, ts: list[float], whole: Any) -> str:
        """The attributes of `Element.vary`, from one value to the next without steps in between: they are matrices, references and numbers of filters."""
        rows = [e.vary(t) for t in ts] if e.vary(0.0) else []
        for key in rows[0] if rows else ():
            values = [r[key] for r in rows]
            if len(set(values)) < 2:
                continue
            suffix, name = key.split("|")
            idx = [i for i in range(len(ts)) if i == 0 or values[i] != values[i - 1]]
            t, v = [whole(ts[i]) for i in idx], [values[i] for i in idx]
            if name == "transform":
                parts = list(zip(*(_unmatrix(x) for x in v), strict=True))
                own = "".join(self.animate(name, t, list(p), kind=k, steps=True) or self.animate(name, [0.0, self.total], [p[0], p[0] + " "], kind=k, steps=True)
                              for k, p in zip(("translate", "rotate", "skewX", "scale"), parts, strict=True))
            else:
                own = self.animate(name, t, v, steps=True)
            m = re.search(rf'<(\w+)[^>]*? id="{re.escape(prefix + e.id + suffix)}"[^>]*>', text)
            if not m:
                raise ValueError(f"{e.id!r} varies {key!r}, but it writes no node with that id")
            tag = m.group(0)
            text = text.replace(tag, f"{tag[:-2]}>{own}</{m[1]}>" if tag.endswith("/>") else tag + own, 1)
        return text

    def scene(self, sc: Scene, prefix: str, start: float) -> str:
        return "".join(self.element(e, prefix, start, sc.duration) for e in sc.elements)


def _hollow(g: Group) -> tuple[Group, list[Element]]:
    """The group with a mark in the place of each element inside it (children, and what a subclass names in `_inside`), and those elements."""
    h, inside = copy.copy(g), []

    def mark(e: Element) -> _Mark:
        inside.append(e)
        return _Mark(len(inside) - 1, e)

    h.children = [mark(c) for c in g.children]
    for name in g._inside:
        if (one := getattr(g, name)) is not None:
            setattr(h, name, mark(one))
    return h, inside


class _Mark(Element):
    def __init__(self, i: int, of: Element) -> None:
        self.id, self.i, self.of = f"mark{i}", i, of

    def to_svg(self, t: float, prefix: str = "") -> str:
        return f"<!--{self.i}-->"

    def _outer_box(self) -> Any:                                               # the region of a filter or of a mask is measured on what is inside
        return self.of._outer_box()


def svg_text(comp: Composition, at: float | None = None, *, transparent: bool = False, repeat: bool = True, fps: int = 30) -> str:
    """The composition as SVG: the frame at `at` seconds, or all of it moving (SMIL: plays in any browser, also inside <img>)."""
    w, h = comp.width, comp.height
    head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
    back = lambda sc: "" if transparent or sc.background == "none" else f'<rect width="{w}" height="{h}" fill="{sc.background}"/>'
    if at is not None:
        i, lt = comp.scene_at(at)
        return head + back(comp.scenes[i]) + "".join(e.to_svg(lt) for e in comp.scenes[i].elements) + "".join(e.to_svg(at, "ov_") for e in comp.overlays) + "</svg>"
    k = _Writer(comp, fps, repeat)
    out, many = [head], len(comp.scenes) > 1
    for i, (sc, (a, b)) in enumerate(zip(comp.scenes, comp.windows(), strict=True)):
        sc.check_ids()
        turn = ""
        if many:
            rows = [(0.0, "inline" if a <= 0 else "none"), *([(a, "inline")] if a > 0 else []), *([(b, "none")] if b < comp.duration else [])]
            turn = k.animate("display", [t for t, _ in rows], [v for _, v in rows], steps=True)
        out.append(f'<g display="{"inline" if i == 0 else "none"}">{turn}{back(sc)}{k.scene(sc, f"s{i}_", a)}</g>' if many else back(sc) + k.scene(sc, "", 0.0))
    if comp.overlays:
        ov = comp.overlay_scene()
        ov.check_ids()
        out.append(k.scene(ov, "ov_", 0.0))
    return "".join(out) + "</svg>"


def moves(comp: Composition) -> bool:
    """Does anything change from one moment to another?"""
    if len(comp.scenes) > 1:
        return True
    return any(e.animated_props() or isinstance(e, Path) and (isinstance(e.draw, Anim) or e.morphs() or e.bends()) or isinstance(e.fill, Colours) or isinstance(e.stroke, Colours) or (e.finish is not None and e.finish.boils) or bool(e.vary(0.0))
               for e in [*(x for s in comp.scenes for x in s.all_elements()), *(x for o in comp.overlays for x in o.iter())])


def save_svg(comp: Composition, path: str | File, at: float | None = None, **kw: Any) -> File:
    """Write `svg_text`. Without `at`, a composition in which nothing moves is written still."""
    p = File(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(svg_text(comp, 0.0 if at is None and not moves(comp) else at, **kw), encoding="utf-8")
    return p


def illustration(*elements: Any, width: int = 1080, height: int = 1350, background: str = "#f4efe6", duration: float = 1.0) -> Composition:
    """A picture on its own, without a video: `composition = illustration(sky, tree, ...)` in a file, then `python -m vectorframes draw file.py`, or `gif`.
    A person, an animal or a map can go as it is, without `.element(duration)`."""
    return Composition(width, height, 30, [Scene("picture", duration, background=background, elements=drawn(elements, duration, repeats=True))])
