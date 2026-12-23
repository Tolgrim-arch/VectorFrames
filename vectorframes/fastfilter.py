"""The filters of a frame, computed with numpy instead of resvg, which takes 5 to 20 times longer in finishes and shaders.

`flatten(svg, zoom)` returns the same drawing in which each filtered element is already a picture in its place, for resvg to put together. The element is drawn alone
and without its filter, the primitives are applied to it, and the result is kept: what does not move is not computed again in the next frame.

What this module does not know (lights, component transfer, linear colour, sizes in percent) stays in the SVG and resvg does it, as before. Without numpy, everything does.
"""

from __future__ import annotations

import base64
import io
import math
import re
from collections import OrderedDict
from collections.abc import Callable
from functools import lru_cache
from typing import Any

from vectorframes.crop import _APART, _ATTR, _TAG, _matrix
from vectorframes.outline import Matrix, mul

try:
    import numpy as np
    from PIL import Image, ImageFilter
except ImportError:                                                             # pragma: no cover
    np = None

_PRIM = re.compile(r"<(fe\w+)((?:[^<>\"]|\"[^\"]*\")*?)(?:/>|>(.*?)</\1>)", re.DOTALL)
_PAIR = re.compile(r'([\w:-]+)="([^"]*)"')
_REF = re.compile(r'(?:url\(#([^)]+)\)|href="#([^"]+)")')
_KEEP = 80_000_000                                                              # bytes of pictures that each process remembers


class _Unknown(Exception):
    """A filter that resvg has to do."""


class _Shelf:
    """What was computed last, up to a number of bytes."""

    def __init__(self, room: int) -> None:
        self.room, self.used, self.d = room, 0, OrderedDict()

    def get(self, key: Any, size: Callable[[Any], int], make: Callable[[], Any]) -> Any:
        if key in self.d:
            self.d.move_to_end(key)
            return self.d[key]
        v = make()
        self.d[key] = v
        self.used += size(v)
        while self.used > self.room and len(self.d) > 1:
            self.used -= size(self.d.popitem(last=False)[1])
        return v


_done, _drawn, _noises = _Shelf(_KEEP), _Shelf(_KEEP), _Shelf(_KEEP)


# ----------------------------------------------------------------------------- the noise of feTurbulence
@lru_cache(512)                                                                # a person has about 15 parts with 3 noises each
def _lattice(seed: int):
    """The tables of the SVG specification: a permutation, and a gradient for each channel and cell."""
    s = seed
    s = -(s % 2147483646) + 1 if s <= 0 else min(s, 2147483646)
    perm, grad = list(range(256)), np.zeros((4, 256, 2))

    def turn(s: int) -> int:
        r = 16807 * (s % 127773) - 2836 * (s // 127773)
        return r + 2147483647 if r <= 0 else r

    for k in range(4):
        for i in range(256):
            for j in range(2):
                s = turn(s)
                grad[k, i, j] = (s % 512 - 256) / 256
            grad[k, i] /= math.hypot(*grad[k, i]) or 1.0
    for i in range(255, 0, -1):
        s = turn(s)
        j = s % 256
        perm[i], perm[j] = perm[j], perm[i]
    return np.array(perm), grad.astype("f4")


def _noise(kind: str, fx: float, fy: float, octaves: int, seed: int, ch: int, xs: Any, ys: Any):
    """One channel, 0 to 1. The grid is straight, so each cell is mixed first by rows and then by columns: no work is repeated for each pixel."""
    perm, grad = _lattice(seed)
    total: Any = 0.0
    for o in range(octaves):
        def side(p: Any, f: float, o: int = o) -> tuple:
            t = p * f * 2**o + 4096.0
            i = np.floor(t).astype(int)
            d = (t - i).astype("f4")
            return i, d, d * d * (3 - 2 * d)

        ix, dx, wx = side(xs, fx)
        iy, dy, wy = side(ys, fy)
        cols = np.arange(ix[0], ix[-1] + 2)
        rows = np.arange(iy[0], iy[-1] + 2)
        table = grad[ch, perm[(perm[cols & 255][None] + (rows & 255)[:, None]) & 255]]           # rows x cells x 2
        up, low = table[iy - iy[0]], table[iy - iy[0] + 1]
        a, b, w = dy[:, None], dy[:, None] - 1, wy[:, None]
        p = up[..., 0] * (1 - w) + low[..., 0] * w                             # what multiplies dx, for each row and cell
        q = up[..., 1] * a * (1 - w) + low[..., 1] * b * w
        at = ix - ix[0]
        n = np.take(p, at, 1) * (dx * (1 - wx)) + np.take(q, at, 1) * (1 - wx) + np.take(p, at + 1, 1) * ((dx - 1) * wx) + np.take(q, at + 1, 1) * wx
        total = total + (n if kind == "fractalNoise" else np.abs(n)) / 2**o
    return np.clip((total + 1) / 2 if kind == "fractalNoise" else total, 0, 1)


# ----------------------------------------------------------------------------- a picture between two primitives
class _Pic:
    """Colour and opacity, 0 to 1; each plane is an array or one number. solid: the colour is multiplied by the opacity."""

    def __init__(self, rgb: list, a: Any, solid: bool) -> None:
        self.rgb, self.a, self.solid = rgb, a, solid

    def times(self) -> list:
        return self.rgb if self.solid else [c * self.a for c in self.rgb]

    def plain(self, k: int) -> Any:
        """One channel without its opacity."""
        if k == 3:
            return self.a
        if not self.solid:
            return self.rgb[k]
        a = np.asarray(self.a, "f4")
        return np.where(a > 0, self.rgb[k] / np.maximum(a, 1e-6), 0).astype("f4")

    def each(self, f: Callable[[Any], Any]) -> _Pic:
        """The same movement for all planes; what is one flat colour only moves its opacity."""
        if not self.solid and not any(isinstance(c, np.ndarray) for c in self.rgb):
            return _Pic(self.rgb, f(self.a), False)
        return _Pic([f(c) for c in self.times()], f(self.a), True)


def _over(i: _Pic, j: _Pic) -> _Pic:
    k = 1 - i.a
    return _Pic([a + b * k for a, b in zip(i.times(), j.times(), strict=True)], i.a + j.a * k, True)


def _inside(i: _Pic, a: Any) -> _Pic:
    return _Pic([c * a for c in i.rgb] if i.solid else i.rgb, i.a * a, i.solid)


def _slide(x: Any, dx: int, dy: int) -> Any:
    out = np.zeros_like(x)
    h, w = x.shape
    if abs(dx) < w and abs(dy) < h:
        out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = x[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return out


def _soft(x: Any, sx: float, sy: float) -> Any:
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + 0.5).astype("u1"))
    return np.asarray(im.filter(ImageFilter.GaussianBlur((sx, sy)))).astype("f4") / 255


def _spread(x: Any, rx: float, ry: float, grow: bool) -> Any:
    """The highest (or lowest) value in a window of 2r. What is outside the region does not count, or a drawing that fills it would get a border."""
    pick, rest = (np.maximum, 0.0) if grow else (np.minimum, 1.0)
    for axis, r in ((1, math.ceil(rx)), (0, math.ceil(ry))):
        if r < 1:
            continue
        wide = np.pad(x, [(r, r) if k == axis else (0, 0) for k in (0, 1)], constant_values=rest)
        cut = lambda y, a, b, ax=axis: y[:, a:b] if ax else y[a:b]
        n, size = 1, wide.shape[axis]
        while n < 2 * r:                                                        # windows that double: 2, 4, 8... and the last one overlaps
            step = min(n, 2 * r - n)
            wide = pick(cut(wide, 0, size - step), cut(wide, step, size))
            size, n = size - step, n + step
        x = cut(wide, 0, x.shape[axis])
    return x


# ----------------------------------------------------------------------------- the primitives
def _numbers(text: str) -> list[float]:
    return [float(v) for v in re.split(r"[\s,]+", text.strip())]


def _pair(text: str) -> tuple[float, float]:
    v = _numbers(text)
    return v[0], v[-1]


_KNOWN = {"feOffset", "feColorMatrix", "feComposite", "feTurbulence", "feMerge", "feFlood", "feGaussianBlur", "feMorphology", "feDisplacementMap", "feBlend"}
_BLENDS = {"normal", "screen", "multiply", "difference", "lighten", "darken"}


@lru_cache(512)
def _steps(text: str) -> tuple:
    """The primitives of a filter: name, attributes and, of a merge, its layers. Raises what has to be left to resvg."""
    head = text[:text.index(">")]
    if 'color-interpolation-filters="sRGB"' not in head or 'filterUnits="userSpaceOnUse"' not in head or "primitiveUnits" in head:
        raise _Unknown
    out = []
    for name, attrs, inner in _PRIM.findall(text):
        a = dict(_PAIR.findall(attrs))
        if name not in _KNOWN or a.get("mode", "normal") not in _BLENDS or "%" in attrs or a.get("type", "matrix") not in ("matrix", "fractalNoise", "turbulence") or "stitchTiles" in a:
            raise _Unknown
        if a.get("edgeMode") or any(a.get(k, "") in ("SourceAlpha", "BackgroundImage", "FillPaint", "StrokePaint") for k in ("in", "in2")) or "SourceAlpha" in inner:
            raise _Unknown
        if name == "feFlood" and not re.fullmatch(r"#[0-9a-fA-F]{6}", a.get("flood-color", "#000000")):
            raise _Unknown
        if name == "feComposite" and a.get("operator", "over") not in ("over", "in", "out", "atop", "arithmetic"):
            raise _Unknown
        out.append((name, a, tuple(re.findall(r'<feMergeNode[^>]*?in="([^"]+)"', inner))))
    return tuple(out)


def _reach(steps: tuple) -> float:
    """Px of the element that the result can paint outside the drawing; inf if it paints where there is no drawing."""
    far, far_of = {"SourceGraphic": 0.0}, 0.0
    last = "SourceGraphic"
    for k, (name, a, layers) in enumerate(steps):
        i, j = far.get(a.get("in", last), 0.0), far.get(a.get("in2", last), 0.0)
        if name in ("feFlood", "feTurbulence"):
            r = math.inf
        elif name == "feColorMatrix":
            v = _numbers(a["values"])
            r = math.inf if v[19] > 0 or max(v[15:18]) > 0 and i == math.inf else i
        elif name == "feComposite":
            op = a.get("operator", "over")
            r = min(i, j) if op == "in" else i if op == "out" else j if op == "atop" else max(i, j)
            if op == "arithmetic" and float(a.get("k4", 0)) > 0:
                r = math.inf
        elif name == "feMerge":
            r = max((far.get(x, 0.0) for x in layers), default=0.0)
        elif name == "feBlend":
            r = max(i, j)
        elif name == "feOffset":
            r = i + max(abs(float(a.get("dx", 0))), abs(float(a.get("dy", 0))))
        elif name == "feGaussianBlur":
            r = i + 3.2 * max(_pair(a.get("stdDeviation", "0")))
        elif name == "feMorphology":
            r = i + max(_pair(a.get("radius", "0")))
        else:
            r = i + abs(float(a.get("scale", 0))) / 2
        if r == math.inf and name in ("feOffset", "feGaussianBlur", "feMorphology", "feDisplacementMap"):
            return r                                                            # a pattern that moves brings pixels from any part of the region
        last = a.get("result", f"_{k}")
        far[last] = far_of = r
    return far_of


def _apply(steps: tuple, source: _Pic, box: tuple[int, int, int, int], m: Matrix) -> _Pic:
    """box: x, y, w, h of the picture in the frame. m: from the units of the element to the frame."""
    x0, y0, w, h = box
    sx, sy = math.hypot(m[0], m[1]), math.hypot(m[2], m[3])
    got = {"SourceGraphic": source}
    now = source
    for k, (name, a, layers) in enumerate(steps):
        find = lambda key, a=a, now=now: got.get(a[key], now) if key in a else now
        i = find("in")
        if name == "feOffset":
            dx, dy = int(float(a.get("dx", 0)) * sx), int(float(a.get("dy", 0)) * sy)     # whole pixels, cut as resvg does: rounded, a shift of 0.6 is a fringe
            r = i if dx == dy == 0 else i.each(lambda p, dx=dx, dy=dy: _slide(_full(p, h, w), dx, dy))
        elif name == "feColorMatrix":
            v = _numbers(a["values"])
            planes = []
            for row in range(4):
                c = v[row * 5: row * 5 + 5]
                p: Any = c[4]
                for ch in range(4):
                    if c[ch]:
                        p = p + (i.plain(ch) if c[ch] == 1 else i.plain(ch) * c[ch])
                planes.append(np.clip(p, 0, 1) if isinstance(p, np.ndarray) else min(1.0, max(0.0, float(p))))
            r = _Pic(planes[:3], planes[3], False)
        elif name == "feComposite":
            j, op = find("in2"), a.get("operator", "over")
            if op == "over":
                r = _over(i, j)
            elif op == "in":
                r = _inside(i, j.a)
            elif op == "out":
                r = _inside(i, 1 - j.a)
            elif op == "atop":
                r = _over(_inside(i, j.a), _inside(j, 1.0))
                r = _Pic(r.rgb, j.a, True)
            else:
                k1, k2, k3, k4 = (float(a.get(f"k{n}", 0)) for n in (1, 2, 3, 4))
                mix = lambda p, q, k1=k1, k2=k2, k3=k3, k4=k4: (p * q * k1 if k1 else 0.0) + p * k2 + q * k3 + k4
                alpha = np.clip(mix(i.a, j.a), 0, 1)
                r = _Pic([np.clip(mix(p, q), 0, alpha) for p, q in zip(i.times(), j.times(), strict=True)], alpha, True)
        elif name == "feTurbulence":
            r = _Turbulence(a, x0, y0, w, h, m, sx, sy)
        elif name == "feMerge":
            r = got.get(layers[0], now)
            for x in layers[1:]:
                r = _over(got.get(x, now), r)
        elif name == "feFlood":
            c = a.get("flood-color", "#000000")
            r = _Pic([int(c[n:n + 2], 16) / 255 for n in (1, 3, 5)], float(a.get("flood-opacity", 1)), False)
        elif name == "feGaussianBlur":
            s = _pair(a.get("stdDeviation", "0"))
            r = i if max(s) <= 0 else i.each(lambda p, s=s: _soft(_full(p, h, w), s[0] * sx, s[1] * sy))
        elif name == "feMorphology":
            s, grow = _pair(a.get("radius", "0")), a.get("operator") == "dilate"
            r = i.each(lambda p, s=s, grow=grow: _spread(_full(p, h, w), s[0] * sx, s[1] * sy, grow))
        elif name == "feDisplacementMap":
            j, s = find("in2"), float(a.get("scale", 0))
            r = i if s == 0 else _push(i, j, s * sx, s * sy, a, h, w)
        else:
            r = _blend(i, find("in2"), a.get("mode", "normal"))
        if name != "feTurbulence" and any(n in a for n in ("x", "y", "width", "height")):
            r = _only(r, a, x0, y0, w, h, m)
        got[a.get("result", f"_{k}")] = now = r
    return now


def _full(p: Any, h: int, w: int) -> Any:
    return p if isinstance(p, np.ndarray) and p.shape == (h, w) else np.full((h, w), p, "f4")


class _Turbulence(_Pic):
    """Noise that only computes the channels that somebody asks for."""

    def __init__(self, a: dict, x0: int, y0: int, w: int, h: int, m: Matrix, sx: float, sy: float) -> None:
        self.solid = False
        fx, fy = _pair(a.get("baseFrequency", "0"))
        # the noise belongs to the element: it moves with it, and does not turn with it
        self.key = (a.get("type", "turbulence"), fx, fy, int(a.get("numOctaves", 1)), round(float(a.get("seed", 0))))
        self.place = (round(x0 - m[4], 3), round(y0 - m[5], 3), w, h, round(sx, 5), round(sy, 5))

    def channel(self, ch: int) -> Any:
        px, py, w, h, sx, sy = self.place
        return _noises.get((self.key, ch, self.place), lambda p: p.nbytes, lambda: _noise(*self.key, ch, (np.arange(w) + px) / sx, (np.arange(h) + py) / sy).astype("f4"))

    def plain(self, k: int) -> Any:
        return self.channel(k)

    rgb = property(lambda self: [self.channel(k) for k in range(3)])
    a = property(lambda self: self.channel(3))


def _push(i: _Pic, j: _Pic, sx: float, sy: float, a: dict, h: int, w: int) -> _Pic:
    ch = lambda key: _full(j.plain("RGBA".index(a.get(key, "A"))), h, w)
    x = np.floor((ch("xChannelSelector") - 0.5) * sx + 0.5 + np.arange(w, dtype="f4")).astype("i4")
    y = np.floor((ch("yChannelSelector") - 0.5) * sy + 0.5 + np.arange(h, dtype="f4")[:, None]).astype("i4")
    out = (x < 0) | (x >= w) | (y < 0) | (y >= h)
    at = np.where(out, w * h, y * w + x)                                        # one more pixel, empty, for what comes from outside
    return i.each(lambda p: np.append(_full(p, h, w).ravel(), np.float32(0)).take(at))


def _blend(i: _Pic, j: _Pic, mode: str) -> _Pic:
    if mode == "normal":
        return _over(i, j)
    sa, da = i.a, j.a
    f = {"screen": lambda s, d: s + d - s * d, "multiply": lambda s, d: s * (1 - da) + d * (1 - sa) + s * d, "difference": lambda s, d: s + d - 2 * np.minimum(s * da, d * sa),
         "lighten": lambda s, d: np.maximum(s + d * (1 - sa), d + s * (1 - da)), "darken": lambda s, d: np.minimum(s + d * (1 - sa), d + s * (1 - da))}[mode]
    return _Pic([f(s, d) for s, d in zip(i.times(), j.times(), strict=True)], sa + da - sa * da, True)


def _only(p: _Pic, a: dict, x0: int, y0: int, w: int, h: int, m: Matrix) -> _Pic:
    """A primitive with a rectangle of its own."""
    if m[1] or m[2]:
        raise _Unknown
    lo = lambda v, k, o, n: 0 if v is None else min(n, max(0, math.floor(float(v) * m[k] + m[4 + k // 3] + 1e-3) - o))
    x, y = lo(a.get("x"), 0, x0, w), lo(a.get("y"), 3, y0, h)
    end = lambda v, s, k, o, n: n if s is None else min(n, max(0, math.floor((float(v or 0) + float(s)) * m[k] + m[4 + k // 3] + 1e-3) - o))
    x1, y1 = end(a.get("x"), a.get("width"), 0, x0, w), end(a.get("y"), a.get("height"), 3, y0, h)
    if x == y == 0 and x1 == w and y1 == h:
        return p
    mask = np.zeros((h, w), "f4")
    mask[y:y1, x:x1] = 1
    return _inside(p, mask)


# ----------------------------------------------------------------------------- the drawing
class _Node:
    __slots__ = ("attrs", "busy", "close", "end", "kids", "m", "name", "open", "start")

    def __init__(self, name: str, attrs: str, start: int, open: int, m: Matrix | None) -> None:
        self.name, self.attrs, self.start, self.open, self.m = name, attrs, start, open, m
        self.close = self.end = open
        self.kids: list[_Node] = []
        self.busy = False                                                       # it has a filter, or something inside has


def _page(attrs: str, zoom: float) -> Matrix | None:
    """From the units of the drawing to the pixels of the picture. A window that starts at -400 -720 moves everything half a pixel or more."""
    a = dict(_PAIR.findall(attrs))
    try:
        x, y, w, h = _numbers(a["viewBox"]) if "viewBox" in a else (0.0, 0.0, float(a["width"]), float(a["height"]))
        k, other = float(a.get("width", w)) / w, float(a.get("height", h)) / h
    except (KeyError, ValueError, ZeroDivisionError):
        return None
    k *= zoom
    return (k, 0.0, 0.0, k, -x * k, -y * k) if abs(k - other * zoom) < 1e-6 else None


def _tree(svg: str, zoom: float) -> tuple[_Node, dict[str, str]]:
    top = _Node("", "", 0, 0, (zoom, 0.0, 0.0, zoom, 0.0, 0.0))
    top.close = top.end = len(svg)
    stack, ids = [top], {}
    again = {x[1:] for x in re.findall(r'<use[^>]*?href="(#[^"]+)"', svg)}                  # drawn in several places: it stays as it was
    for tag in _TAG.finditer(svg):
        close, name, attrs, empty = tag.groups()
        if close:
            n = stack.pop()
            n.close, n.end = tag.start(), tag.end()
        else:
            up = stack[-1]
            m = _page(attrs, zoom) if name == "svg" and up is top else None if name in _APART or name == "svg" else up.m
            if m is not None and "transform=" in attrs and (move := _ATTR["transform"].search(attrs)):
                t = _matrix(move[1])
                m = None if t is None else mul(m, t)
            if again and m is not None and (own := _ATTR["id"].search(attrs)) and own[1] in again:
                m = None
            n = _Node(name, attrs, tag.start(), tag.end(), m)
            up.kids.append(n)
            if not empty:
                stack.append(n)
            if "filter=" in attrs and m is not None and _ATTR["filter"].search(attrs):
                for x in (*stack, n):
                    x.busy = True
        if (close or empty) and " id=" in n.attrs and (own := _ATTR["id"].search(n.attrs)):
            ids[own[1]] = n
    return top, ids


_OUTER = re.compile(r'\s(?:filter|opacity|mask|clip-path|transform|style)="[^"]*"')


class _Work:
    def __init__(self, svg: str, zoom: float) -> None:
        self.svg, self.zoom = svg, zoom
        self.top, self.ids = _tree(svg, zoom)

    def text(self, n: _Node) -> str:
        """An element with its filters already done."""
        if not n.busy:
            return self.svg[n.start:n.end]
        if "filter=" in n.attrs and n.m is not None and (f := _ATTR["filter"].search(n.attrs)):
            try:
                return self.done(n, f[1].removeprefix("url(#").removesuffix(")"))
            except _Unknown:
                pass
        return self.svg[n.start:n.open] + self.inside(n) + self.svg[n.close:n.end]

    def inside(self, n: _Node) -> str:
        out, at = [], n.open
        for k in n.kids:
            if k.busy:
                out += [self.svg[at:k.start], self.text(k)]
                at = k.end
        return "".join([*out, self.svg[at:n.close]])

    def needs(self, text: str) -> str:
        """The gradients, clips and other pieces that a drawing names and does not bring."""
        seen, out, todo = set(), [], [text]
        while todo:
            t = todo.pop()
            for pair in _REF.findall(t):
                id = pair[0] or pair[1]
                if id not in seen and f'id="{id}"' not in text:
                    seen.add(id)
                    if (d := self.ids.get(id)) is not None:
                        out.append(self.svg[d.start:d.end])
                        todo.append(out[-1])
        return f"<defs>{''.join(out)}</defs>" if out else ""

    def done(self, n: _Node, id: str) -> str:
        m, f = n.m, self.ids.get(id)
        det = m[0] * m[3] - m[1] * m[2]
        if f is None or abs(det) < 1e-6:
            raise _Unknown
        filter = self.svg[f.start:f.end]
        steps = _steps(filter)
        head = dict(_PAIR.findall(f.attrs))
        x, y, w, h = (float(head[k]) for k in ("x", "y", "width", "height"))
        ps = [(m[0] * a + m[2] * b + m[4], m[1] * a + m[3] * b + m[5]) for a in (x, x + w) for b in (y, y + h)]
        x0, y0 = math.floor(min(p[0] for p in ps)), math.floor(min(p[1] for p in ps))
        box = (x0, y0, max(1, math.ceil(max(p[0] for p in ps)) - x0), max(1, math.ceil(max(p[1] for p in ps)) - y0))
        if box[2] * box[3] > 40e6:
            raise _Unknown
        body = self.inside(n) if n.name == "g" else f"<{n.name}{_OUTER.sub('', n.attrs)}{'/>' if n.close == n.open == n.end else '>' + self.inside(n) + f'</{n.name}>'}"
        body = self.needs(body) + body
        shift = (*(round(v, 6) for v in m[:4]), round(m[4] - box[0], 4), round(m[5] - box[1], 4))
        drawing = (body, shift, box[2:])
        picture = _done.get((filter[filter.index(">"):], drawing), lambda v: len(v[0]), lambda: self.paint(steps, body, shift, box, m))
        attrs = re.sub(r'\sfilter="[^"]*"', "", n.attrs) if n.name == "g" else "".join(f' {k}="{v}"' for k, v in _PAIR.findall(n.attrs) if k in ("id", "opacity", "mask", "clip-path", "transform", "style"))
        if not picture[0]:
            return f"<g{attrs}/>"
        data, px, py, pw, ph = picture
        back = (m[3] / det, -m[1] / det, -m[2] / det, m[0] / det)
        ox, oy = box[0] + px - m[4], box[1] + py - m[5]
        place = " ".join(f"{v:.9g}" for v in (*back, back[0] * ox + back[2] * oy, back[1] * ox + back[3] * oy))
        return f'<g{attrs}><image transform="matrix({place})" width="{pw}" height="{ph}" preserveAspectRatio="none" style="image-rendering:pixelated" href="data:image/png;base64,{data}"/></g>'

    def paint(self, steps: tuple, body: str, shift: tuple, box: tuple, m: Matrix) -> tuple:
        """The filtered drawing as a PNG, and its place in the box."""
        import resvg_py

        def draw() -> Any:
            w, h = box[2:]
            text = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g transform="matrix({" ".join(map(str, shift))})">{body}</g></svg>'
            return np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=text)))).convert("RGBA"))

        px = _drawn.get((body, shift, box[2:]), lambda p: p.nbytes, draw)
        reach = _reach(steps)
        x, y, x1, y1 = 0, 0, box[2], box[3]
        if reach < math.inf:                                                    # only where there will be something
            r = math.ceil(reach * max(math.hypot(m[0], m[1]), math.hypot(m[2], m[3]))) + 2
            cols, rows = np.flatnonzero(px[..., 3].any(0)), np.flatnonzero(px[..., 3].any(1))
            if not len(cols):
                return "", 0, 0, 0, 0
            x, y, x1, y1 = max(0, int(cols[0]) - r), max(0, int(rows[0]) - r), min(x1, int(cols[-1]) + r + 1), min(y1, int(rows[-1]) + r + 1)
        px = px[y:y1, x:x1]
        a = px[..., 3].astype("f4") / 255
        got = _apply(steps, _Pic([px[..., k] * (a / 255) for k in range(3)], a, True), (box[0] + x, box[1] + y, x1 - x, y1 - y), m)
        a = _full(got.a, y1 - y, x1 - x)
        out = np.empty((y1 - y, x1 - x, 4), "u1")
        for k in range(4):
            out[..., k] = np.clip(got.plain(k), 0, 1) * 255 + 0.5
        data = io.BytesIO()
        Image.fromarray(out).save(data, "PNG", compress_level=1)
        return base64.b64encode(data.getvalue()).decode(), x, y, x1 - x, y1 - y


def flatten(svg: str, zoom: float = 1.0) -> str:
    """The same drawing, with the filters of its elements already painted for this zoom."""
    if np is None or "<filter" not in svg:
        return svg
    work = _Work(svg, zoom)
    return work.inside(work.top) if work.top.busy else svg


__all__ = ["flatten"]
