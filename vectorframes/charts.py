"""Data and structure drawn true to the numbers: bars from zero, shares that add up, lines, gauges, graphs with traffic, and git histories.

They grow from `at` seconds in `dur`; at=None gives them finished. Say one thing: `focus` is the bar, line or slice in `color`, the rest goes in `muted`.
Everything hangs from its top left corner (0, 0) with the size you give, except gauge and share, which are centred.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, along, keys, pop_in
from vectorframes.captions import measure
from vectorframes.elements import Element, Ellipse, Group, Path, Rect, Text
from vectorframes.motion import counter

FONT = Text.family
Form = Callable[[float], str]


def short(v: float) -> str:
    """12400 -> 12.4k: how a figure is read on a phone."""
    for k, s in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if abs(v) >= k:
            return f"{v / k:.1f}".rstrip("0").rstrip(".") + s
    return f"{v:g}"


def _go(at: float | None, dur: float, a: float, b: float, delay: float = 0.0, ease: Any = "expo_out") -> Any:
    return b if at is None else keys((0, a), (at + delay, a), (at + delay + dur, b, ease)) if at + delay > 0 else keys((0, a), (dur, b, ease))


def _show(at: float | None, delay: float) -> Any:
    return _go(at, 0.2, 0, 1, delay)


def _value(id: str, v: float, form: Form, at: float | None, dur: float, delay: float, **kw: Any) -> Element:
    if at is None:
        return Text(id, text=form(v), **kw)
    places = len(f"{v:.6f}".rstrip("0").split(".")[1])                         # on its way to 13.5 it says 9.2, not 9.2374
    return counter(id, 0, v, at + delay, dur, form=lambda x: form(v if x == v else round(x, places)), **kw)


def _need(data: Mapping[str, float], what: str) -> None:
    if not data:
        raise ValueError(f"{what} needs at least one value")
    bad = [k for k, v in data.items() if v < 0 or not math.isfinite(v)]
    if bad:
        raise ValueError(f"{what} draws amounts from zero up, and {', '.join(bad)} is not one: use line() for changes below zero")


def bars(id: str, data: Mapping[str, float], *, w: float = 900, h: float = 700, focus: str | None = None, color: str = "#d9573f", muted: str = "#9aa3ad", ink: str = "#23262d", form: Form = short,
         size: float = 44, family: str = FONT, at: float | None = 0.0, dur: float = 0.8, step: float = 0.08, flat: bool = True, **kw: Any) -> Group:
    """Compare amounts. flat: horizontal bars with the name above, which is what fits in a vertical video; up to 6. The length is always proportional: there is no option to cut the axis."""
    _need(data, "bars")
    if focus is not None and focus not in data:
        raise ValueError(f"no bar {focus!r}: use {', '.join(data)}")
    g, top, n = Group(id, **kw), max(data.values()) or 1, len(data)
    room = max(measure(form(v), size * 1.1, 800) for v in data.values()) + 24
    for i, (name, v) in enumerate(data.items()):
        c, d = color if focus in (None, name) else muted, i * step
        if flat:
            row = h / n
            th, y, full = min(row * 0.44, 110), row * i, max(2.0, (w - room) * v / top)
            g.add(Text(f"{id}_n{i}", text=name, x=0, y=y + size * 0.6, size=size, weight=600, family=family, align="start", fill=ink, opacity=_show(at, d)),
                  Rect(f"{id}_b{i}", y=y + size * 1.25, w=full, h=th, r=min(8, th / 5), anchor="top_left", fill=c, scale_x=_go(at, dur, 0, 1, d)),
                  Group(f"{id}_vg{i}", x=_go(at, dur, 18, full + 18, d), y=y + size * 1.25 + th / 2, children=[_value(f"{id}_v{i}", v, form, at, dur * 0.7, d, size=size * 1.1, weight=800, family=family, align="start", fill=ink)]))
        else:
            col = w / n
            tall = (h - size * 3) * v / top
            x, y = col * (i + 0.5), h - size * 1.4
            g.add(Text(f"{id}_n{i}", text=name, x=x, y=h - size * 0.5, size=size * 0.8, weight=600, family=family, fill=ink, opacity=_show(at, d)),
                  Rect(f"{id}_b{i}", x=x, y=y, w=col * 0.62, h=max(2.0, tall), anchor="bottom", fill=c, scale_y=_go(at, dur, 0, 1, d)),
                  Group(f"{id}_vg{i}", x=x, y=_go(at, dur, y - size * 0.7, y - tall - size * 0.7, d), children=[_value(f"{id}_v{i}", v, form, at, dur * 0.7, d, size=size, weight=800, family=family, fill=ink)]))
    return g


def line(id: str, points: Sequence[tuple[float, float]], *, w: float = 900, h: float = 560, color: str = "#d9573f", ink: str = "#23262d", form: Form = short, marks: Mapping[float, str] | None = None, area: bool = True,
         zero: bool = True, size: float = 38, family: str = FONT, at: float | None = 0.0, dur: float = 1.6, **kw: Any) -> Group:
    """How something changes: straight between the data, never smoothed. marks: x value -> label of the moment worth naming; the last value is always written.

    zero=False starts the axis at the smallest value; say so in the picture, because it exaggerates the change."""
    pts = sorted(points)
    if len(pts) < 2 or pts[0][0] == pts[-1][0]:
        raise ValueError("line needs at least two moments")
    lo, hi = min(y for _, y in pts), max(y for _, y in pts)
    lo = min(0.0, lo) if zero else lo
    fx = lambda x: w * (x - pts[0][0]) / (pts[-1][0] - pts[0][0])
    fy = lambda y: h * (1 - (y - lo) / ((hi - lo) or 1))
    route = "M" + "L".join(f"{fx(x):.1f} {fy(y):.1f}" for x, y in pts)
    base = fy(max(lo, min(0.0, hi)))
    g = Group(id, **kw)
    if area and zero:
        under = Path(f"{id}_a", d=f"{route}V{base:.1f}H0Z", fill=color, opacity=_go(at, 0.5, 0, 0.16, dur * 0.8))
        g.add(under)
    g.add(Path(f"{id}_z", d=f"M0 {base:.1f}H{w}", fill=None, stroke=ink, stroke_width=3, opacity=0.5), Path(f"{id}_l", d=route, fill=None, stroke=color, stroke_width=11, draw=_go(at, dur, 0, 1, ease="smooth")))
    if at is None:
        px, py = fx(pts[-1][0]), fy(pts[-1][1])
    else:
        px, py, _ = along(route, (0, 0), (max(at, 0.001), 0), (at + dur, 1, "smooth"))
    g.add(Ellipse(f"{id}_p", x=px, y=py, rx=17, fill=color))
    lookup = dict(pts)
    for i, (x, label) in enumerate((marks or {}).items()):
        if x not in lookup:
            raise ValueError(f"no data at {x} for the mark {label!r}")
        t = dur * fx(x) / w
        k = pts.index((x, lookup[x]))
        before, after = lookup[x] - pts[max(0, k - 1)][1], pts[min(len(pts) - 1, k + 1)][1] - lookup[x]
        up = not (before < 0 < after) or fy(lookup[x]) + size * 1.8 > base                                          # the label goes where the line does not pass: under a valley, behind a climb
        end = "start" if fx(x) < w * 0.25 or up and after < 0 and before <= 0 else "end" if fx(x) > w * 0.75 or up and after > 0 else "middle"
        g.add(Group(f"{id}_m{i}", x=fx(x), y=fy(lookup[x]), opacity=_show(at, t), children=[Ellipse(f"{id}_mo{i}", rx=12, fill="#ffffff", stroke=color, stroke_width=7), Text(f"{id}_mt{i}", text=label, y=-size * 1.2 if up else size * 1.2, size=size, weight=600, family=family, align=end, fill=ink)]))
    if pts[-1][0] not in (marks or {}):
        g.add(Text(f"{id}_v", text=form(pts[-1][1]), x=w, y=fy(pts[-1][1]) - size * 1.4, size=size * 1.5, weight=800, family=family, align="end", fill=ink, opacity=_show(at, dur * 0.9)))
    return g


def _arc(r: float, a0: float, a1: float) -> str:
    """Clockwise from a0 to a1, degrees from 12 o'clock."""
    p = lambda a: f"{r * math.sin(math.radians(a)):.2f} {-r * math.cos(math.radians(a)):.2f}"
    mid = (a0 + a1) / 2
    return f"M{p(a0)}A{r} {r} 0 0 1 {p(mid)}A{r} {r} 0 0 1 {p(a1)}"


def share(id: str, part: float, *, r: float = 260, color: str = "#d9573f", muted: str = "#c9cdd2", ink: str = "#23262d", label: str = "", size: float = 150, family: str = FONT, thick: float = 0.3,
          at: float | None = 0.0, dur: float = 1.1, **kw: Any) -> Group:
    """One part of a whole (0 to 1) as a ring with its percentage. For several parts, `bars`: angles are hard to compare."""
    if not 0 <= part <= 1:
        raise ValueError(f"a share goes from 0 to 1, not {part}")
    m, t = r * (1 - thick / 2), r * thick
    g = Group(id, children=[Ellipse(f"{id}_o", rx=m, fill=None, stroke=muted, stroke_width=t)], **kw)
    if part > 0:
        g.add(Path(f"{id}_p", d=_arc(m, 0, 360 * part - (0.01 if part == 1 else 0)), fill=None, stroke=color, stroke_width=t, cap="butt", draw=_go(at, dur, 0, 1, ease="smooth")))
    g.add(_value(f"{id}_v", part * 100, lambda v: f"{v:.0f}%", at, dur, 0, y=-size * 0.12 if label else 0, size=size, weight=800, family=family, fill=ink))
    return g.add(Text(f"{id}_t", text=label, y=size * 0.62, size=size * 0.27, weight=600, family=family, fill=ink)) if label else g


def gauge(id: str, value: float, *, r: float = 300, zones: Sequence[tuple[float, str]] = ((0.5, "#5f9a63"), (0.8, "#e0a030"), (1.0, "#cf4436")), ink: str = "#23262d", at: float | None = 0.0, dur: float = 0.9, **kw: Any) -> Group:
    """A needle between 0 and 1 over coloured zones (end of the zone, colour): risk, load, temperature. The needle overshoots and settles."""
    if not 0 <= value <= 1:
        raise ValueError(f"a gauge goes from 0 to 1, not {value}")
    g, a = Group(id, **kw), 0.0
    for i, (b, c) in enumerate(zones):
        g.add(Path(f"{id}_z{i}", d=_arc(r * 0.86, -100 + 200 * a, -100 + 200 * b - (0 if b >= 1 else 1.5)), fill=None, stroke=c, stroke_width=r * 0.24, cap="butt"))
        a = b
    g.add(Path(f"{id}_k", d="".join(f"M{math.sin(q) * r * 0.62:.1f} {-math.cos(q) * r * 0.62:.1f}L{math.sin(q) * r * 0.69:.1f} {-math.cos(q) * r * 0.69:.1f}" for q in (math.radians(-100 + 20 * i) for i in range(11))), fill=None, stroke=ink, stroke_width=5))
    needle = Path(f"{id}_n", d=f"M{-r * 0.045:.1f} 0L0 {-r * 0.8:.1f}L{r * 0.045:.1f} 0Z", fill=ink, rotation=_go(at, dur, -100, -100 + 200 * value, ease=(0.3, 1.35, 0.5, 1)))
    return g.add(needle, Ellipse(f"{id}_h", rx=r * 0.1, fill=ink), Ellipse(f"{id}_h2", rx=r * 0.04, fill=colour.light(ink, 0.7)))


def pictogram(id: str, count: int, of: int, make: Callable[[str, str], Element], *, cols: int = 10, gap: float = 88, color: str = "#d9573f", muted: str = "#c2c7cd", at: float | None = 0.0, step: float = 0.05, **kw: Any) -> Group:
    """"3 of every 10" with things, not with a slice. make(id, color) draws one of them around (0, 0)."""
    if not 0 <= count <= of:
        raise ValueError(f"{count} of {of} is not possible")
    g = Group(id, **kw)
    for i in range(of):
        spot = {"x": gap * (i % cols), "y": gap * (i // cols)}
        g.add(Group(f"{id}_g{i}", **spot, children=[make(f"{id}_a{i}", muted)]))
        if i < count:
            g.add(Group(f"{id}_h{i}", **spot, children=[make(f"{id}_b{i}", color)]).scale(1 if at is None else pop_in(at + i * step, dur=0.3)))
    return g


# ----------------------------------------------------------------------------- structure
def graph(id: str, nodes: Mapping[str, Sequence[Any]], edges: Sequence[Sequence[Any]], *, color: str = "#2f5d7c", ink: str = "#ffffff", wire: str = "#8593a0", packet: str = "#e0a030", size: float = 38, family: str = FONT,
          at: float | None = 0.0, step: float = 0.14, flow: float = 1.3, until: float = 30.0, **kw: Any) -> Group:
    """Boxes joined by wires with traffic: architectures, requests, who depends on whom.

    nodes: name -> (x, y) or (x, y, colour) or (x, y, Element) to use your own drawing. edges: (from, to) or (from, to, "label"). flow: seconds a packet takes, 0 = no traffic."""
    g, wires, boxes, order = Group(id, **kw), [], [], list(nodes)
    half: dict[str, tuple[float, float]] = {}
    for n, spec in nodes.items():
        half[n] = (90.0, 90.0) if len(spec) > 2 and isinstance(spec[2], Element) else (measure(n, size, 700) / 2 + size * 0.8, size * 1.15)
    begin = 0.0 if at is None else at
    for i, e in enumerate(edges):
        for n in e[:2]:
            if n not in nodes:
                raise ValueError(f"the edge {e[0]} to {e[1]} uses {n!r}, which is not a node: {', '.join(order)}")
        (ax, ay), (bx, by) = nodes[e[0]][:2], nodes[e[1]][:2]
        dx, dy = bx - ax, by - ay
        far = math.hypot(dx, dy) or 1

        def edge_of(n: str, dx: float = dx, dy: float = dy, far: float = far) -> float:
            """How far the centre is from the border of its box in this direction."""
            w, h = half[n]
            return min(w / abs(dx / far) if dx else 1e9, h / abs(dy / far) if dy else 1e9)

        s, t = edge_of(e[0]) + 8, far - edge_of(e[1]) - 14
        p, q = (ax + dx / far * s, ay + dy / far * s), (ax + dx / far * t, ay + dy / far * t)
        d = f"M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}"
        born = begin + step * (max(order.index(e[0]), order.index(e[1])) + 1)
        wires.append(Path(f"{id}_e{i}", d=d, fill=None, stroke=wire, stroke_width=6, draw=1.0 if at is None else keys((0, 0), (born, 0), (born + 0.3, 1, "smooth"))))
        head = Path(f"{id}_a{i}", d="M8 0L-16 -13L-10 0L-16 13Z", x=q[0], y=q[1], rotation=math.degrees(math.atan2(dy, dx)), fill=wire, opacity=1 if at is None else _show(born + 0.2, 0))
        wires.append(head)
        if flow and at is not None:
            u, live = _every(born + 0.4 + i * 0.21, flow, until)
            wires.append(Ellipse(f"{id}_f{i}", x=_Lerp(u, p[0], q[0]), y=_Lerp(u, p[1], q[1]), rx=11, fill=packet, opacity=live))
        if len(e) > 2:
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            side = (measure(e[2], size * 0.75, 600) / 2 + 24, 0) if abs(dy) > abs(dx) else (0, -size * 0.8)
            wires.append(Text(f"{id}_t{i}", text=e[2], x=mx + side[0], y=my + side[1], size=size * 0.75, weight=600, family=family, fill=wire, opacity=1 if at is None else _show(born + 0.2, 0)))
    for i, (n, spec) in enumerate(nodes.items()):
        own = spec[2] if len(spec) > 2 else color
        inner = [own] if isinstance(own, Element) else [Rect(f"{id}_r{i}", w=half[n][0] * 2, h=half[n][1] * 2, r=16, fill=own), Text(f"{id}_n{i}", text=n, size=size, weight=700, family=family, fill=ink)]
        boxes.append(Group(f"{id}_b{i}", x=spec[0], y=spec[1], children=inner).scale(1 if at is None else pop_in(begin + step * i, dur=0.35)))
    return g.add(*wires, *boxes)


class _Lerp(Anim):
    def __init__(self, u: Anim, a: float, b: float) -> None:
        super().__init__([])
        self.u, self.a, self.b = u, a, b

    def value(self, t: float) -> float:
        return self.a + (self.b - self.a) * self.u.value(t)


class _Trip(Anim):
    """0 to 1 again and again from `start`, resting a third of the time; `seen` gives its opacity instead."""

    def __init__(self, start: float, dur: float, until: float, seen: bool) -> None:
        super().__init__([])
        self.start, self.dur, self.until, self.seen = start, dur, until, seen

    def value(self, t: float) -> float:
        u = ((t - self.start) / self.dur) % 1.35
        if t < self.start or t > self.until or u > 1:
            return 0.0
        return min(1.0, u * 8, (1 - u) * 8) if self.seen else u


def _every(start: float, dur: float, until: float) -> tuple[Anim, Anim]:
    return _Trip(start, dur, until, False), _Trip(start, dur, until, True)


def git_tree(id: str, commits: Sequence[Sequence[Any]], *, gap: float = 150, lane: float = 150, colors: Sequence[str] = ("#2f5d7c", "#d9573f", "#5f9a63", "#e0a030"), ink: str = "#23262d", size: float = 38, family: str = FONT,
             at: float | None = 0.0, step: float = 0.25, **kw: Any) -> Group:
    """A history that grows upwards from (0, 0). commits, oldest first: (name, lane, [parents], "label"); parents and label are optional and the default parent is the previous commit of its lane.

    git_tree("g", [("a", 0), ("b", 0), ("c", 1, ["b"], "feature"), ("d", 0), ("m", 0, ["d", "c"], "merge")])"""
    g, dots, spot, last = Group(id, **kw), [], {}, {}
    wide = max(int(c[1]) for c in commits) * lane + 60
    for i, c in enumerate(commits):
        name, ln = c[0], int(c[1])
        parents = list(c[2]) if len(c) > 2 and c[2] is not None else [last[ln]] if ln in last else []
        x, y, t = ln * lane, -i * gap, None if at is None else at + i * step
        for k, p in enumerate(parents):
            if p not in spot:
                raise ValueError(f"commit {name!r} comes from {p!r}, which is not before it")
            px, py, pl = spot[p]
            d = f"M{px} {py}V{y}" if px == x else f"M{px} {py}C{px} {py - gap * 0.6:.1f} {x} {py - gap * 0.4:.1f} {x} {py - gap}V{y}" if ln > pl else f"M{px} {py}V{y + gap}C{px} {y + gap * 0.4:.1f} {x} {y + gap * 0.6:.1f} {x} {y}"
            g.add(Path(f"{id}_{i}_{k}", d=d, fill=None, stroke=colors[max(ln, pl) % len(colors)], stroke_width=13, draw=1 if t is None else keys((0, 0), (max(t, 0.001), 0), (max(t, 0.001) + step, 1, "smooth"))))
        dots.append(Group(f"{id}_d{i}", x=x, y=y, children=[Ellipse(f"{id}_do{i}", rx=27, fill=colors[ln % len(colors)]), Ellipse(f"{id}_di{i}", rx=11, fill="#ffffff")]).scale(1 if t is None else pop_in(t + step * 0.7, dur=0.3)))
        if len(c) > 3 and c[3]:
            dots.append(Text(f"{id}_t{i}", text=c[3], x=wide, y=y, size=size, weight=600, family=family, align="start", fill=ink, opacity=1 if t is None else _show(t + step, 0)))
        spot[name], last[ln] = (x, y, ln), name
    return g.add(*dots)
