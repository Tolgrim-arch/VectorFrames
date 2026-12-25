"""Things with real dimensions: isometric solids, exploded views, dimension lines and leaders, phones, windows and terminals.

An object explains better than boxes with labels, if it is built the way the real one is: parts that sit on other parts, one light, and measures
that come from the source. Nothing here invents a value: labels are what you pass.
"""

from __future__ import annotations

import math
from typing import Any

from vectorframes.animation import Anim, keys
from vectorframes.captions import measure
from vectorframes.elements import Element, Ellipse, Group, Path, Rect, Text, _n
from vectorframes.pathmath import flatten

Point = tuple[float, float]
MONO = "JetBrains Mono"


def shade(color: str, k: float) -> str:
    """Lighter (k > 0) or darker (k < 0) version of a #rrggbb colour; k from -1 to 1. Shadows lean a little to blue."""
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    if k >= 0:
        out = [c + (255 - c) * k for c in (r, g, b)]
    else:
        out = [r * (1 + k), g * (1 + k), b * (1 + k * 0.86)]
    return "#" + "".join(f"{max(0, min(255, round(c))):02x}" for c in out)


def _poly(pts: list[Point]) -> str:
    return "M" + "L".join(f"{_n(x)} {_n(y)}" for x, y in pts) + "Z"


class Iso:
    """An axonometric camera without vanishing point: x goes down-right, y down-left, z up, in units of `scale` px.

        iso = Iso(x=540, y=1100, scale=4)
        base  = iso.box("base", 0, 0, 0, 120, 80, 10, "#c9c2b4")
        chip  = iso.box("chip", 30, 20, 10, 40, 40, 6, "#2f4858")
        chip.y = keys((1, 0), (1.8, iso.lift(60), "smooth"))     # exploded view: the part rises 60 units
        return [base, chip]                                      # from back to front, from bottom to top

    Elements are already placed: their own x and y start at 0 and are only for moving them.
    """

    def __init__(self, x: float = 540, y: float = 960, *, scale: float = 1.0, azimuth: float = 45, elevation: float = 30, light: float = 200) -> None:
        self.x, self.y, self.scale = x, y, scale
        a, e = math.radians(azimuth), math.radians(elevation)
        self._ca, self._sa, self._se, self._ce = math.cos(a), math.sin(a), math.sin(e), math.cos(e)
        self._light = math.radians(light)

    def at(self, x: float, y: float, z: float = 0.0) -> Point:
        """Where a point of the world falls in the frame."""
        u = x * self._ca - y * self._sa
        v = x * self._sa + y * self._ca
        return self.x + u * self.scale, self.y + (v * self._se - z * self._ce) * self.scale

    def lift(self, dz: float) -> float:
        """Vertical displacement in px (negative = up) of something that rises dz units."""
        return -dz * self._ce * self.scale

    def slide(self, dx: float, dy: float) -> Point:
        """Displacement in px of something that moves over the floor."""
        a, b = self.at(0, 0), self.at(dx, dy)
        return b[0] - a[0], b[1] - a[1]

    def prism(self, id: str, plan: list[Point], z: float, h: float, color: str, *, top: str | None = None, smooth: bool = False, **kw: Any) -> Group:
        """A solid with a CONVEX plan (points on the floor, in order): each side takes its tone from where it faces."""
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(plan, plan[1:] + plan[:1], strict=True))
        pts = plan if area > 0 else plan[::-1]
        g, sides = Group(id, **kw), []
        for a, b in zip(pts, pts[1:] + pts[:1], strict=True):
            nx, ny = b[1] - a[1], a[0] - b[0]
            if nx * self._sa + ny * self._ca <= 1e-9:
                continue  # it looks away from the camera
            size = math.hypot(nx, ny)
            lit = (nx * math.cos(self._light) + ny * math.sin(self._light)) / size  # -1 .. 1
            sides.append((a, b, shade(color, -0.32 + 0.2 * lit)))
        if h > 0:
            for i, (a, b, tone) in enumerate(sides):
                # neighbouring faces overlap by a hair: antialiasing would show the background between them
                quad = [self.at(*a, z), self.at(*b, z), self.at(*b, z + h), self.at(*a, z + h)]
                g.add(Path(f"{id}_s{i}", d=_poly(quad), fill=tone, stroke=tone, stroke_width=0.0 if not smooth else 1.0))
        g.add(Path(f"{id}_top", d=_poly([self.at(*p, z + h) for p in pts]), fill=top or shade(color, 0.12)))
        return g

    def box(self, id: str, x: float, y: float, z: float, w: float, d: float, h: float, color: str, *, r: float = 0.0, **kw: Any) -> Group:
        """w along x, d along y, h up; `r` rounds the vertical edges."""
        if r <= 0:
            return self.prism(id, [(x, y), (x + w, y), (x + w, y + d), (x, y + d)], z, h, color, **kw)
        r = min(r, w / 2, d / 2)
        plan = [(cx + r * math.cos(math.radians(q + k * 15)), cy + r * math.sin(math.radians(q + k * 15)))
                for cx, cy, q in ((x + w - r, y + d - r, 0), (x + r, y + d - r, 90), (x + r, y + r, 180), (x + w - r, y + r, 270)) for k in range(7)]
        return self.prism(id, plan, z, h, color, smooth=True, **kw)

    def cylinder(self, id: str, x: float, y: float, z: float, r: float, h: float, color: str, **kw: Any) -> Group:
        return self.prism(id, [(x + r * math.cos(k * math.tau / 48), y + r * math.sin(k * math.tau / 48)) for k in range(48)], z, h, color, smooth=True, **kw)

    def on(self, id: str, d: str, *, face: str = "floor", at: float = 0.0, **kw: Any) -> Path:
        """Any drawing (path in world units) laid on a plane: floor (x, y; at = height), "x" (the right-hand wall: y, z; at = x) or "y" (the left-hand wall: x, z; at = y)."""
        place = {"floor": lambda u, v: self.at(u, v, at), "x": lambda u, v: self.at(at, u, v), "y": lambda u, v: self.at(u, at, v)}
        if face not in place:
            raise ValueError("face must be floor, x or y")
        out = []
        for sub in flatten(d):
            pts = [place[face](u, v) for u, v in sub]
            out.append(_poly(pts[:-1]) if math.dist(sub[0], sub[-1]) < 1e-6 else _poly(pts)[:-1])
        return Path(id, d="".join(out), **kw)

    def wire(self, id: str, pts: list[tuple[float, float, float]], **kw: Any) -> Path:
        """A line through points of the world: cables, routes, guides of an exploded view."""
        return Path(id, d=_poly([self.at(*p) for p in pts])[:-1], fill=None, **kw)


# ----------------------------------------------------------------------------- dimension drawing
def _appear(t: float | None) -> Any:
    return 1.0 if t is None else keys((t, 0), (t + 0.18, 1, "out"))


def _line(id: str, a: Point, b: Point, color: str, w: float, t: float | None, dur: float = 0.35) -> Path:
    return Path(id, d=f"M{_n(a[0])} {_n(a[1])}L{_n(b[0])} {_n(b[1])}", fill=None, stroke=color, stroke_width=w,
                draw=1.0 if t is None else keys((t, 0), (t + dur, 1, "smooth")))


def dimension(id: str, a: Point, b: Point, label: str, *, off: float = 60, color: str = "#1c1b19", size: float = 40, family: str = MONO, weight: int = 500,
              line: float = 2.5, t: float | None = None, plate: str | None = None) -> Group:
    """The measure between two points of a drawing: extension lines, line with ticks and label. off: distance to the object (its sign chooses the side).

    With `t` it draws itself then: extensions, line, label. A measure comes after the thing it measures. plate: colour behind the label (that of the background).
    """
    ln = math.dist(a, b)
    if ln <= 0:
        raise ValueError(f"{id!r}: the two points are the same")
    ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    nx, ny = uy, -ux
    s = 1 if off >= 0 else -1
    p, q = (a[0] + nx * off, a[1] + ny * off), (b[0] + nx * off, b[1] + ny * off)
    g = Group(id)
    later = lambda k: None if t is None else t + k
    for i, (u, v) in enumerate(((a, p), (b, q))):
        g.add(_line(f"{id}_e{i}", (u[0] + nx * 8 * s, u[1] + ny * 8 * s), (v[0] + nx * 12 * s, v[1] + ny * 12 * s), color, line * 0.6, later(0), 0.2))
        k = 11
        tick = ((ux + nx) * k, (uy + ny) * k)
        g.add(Path(f"{id}_t{i}", d=f"M{_n(v[0] - tick[0])} {_n(v[1] - tick[1])}L{_n(v[0] + tick[0])} {_n(v[1] + tick[1])}", fill=None, stroke=color,
                   stroke_width=line * 1.5, opacity=_appear(later(0.4))))
    g.add(_line(f"{id}_l", p, q, color, line, later(0.12)))
    w = measure(label, size, weight, family)
    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    out = 0.0 if plate else (abs(nx) * w / 2 + abs(ny) * size * 0.4 + 18) * s  # the upright label clears a line at any angle
    x, y = m[0] + nx * out, m[1] + ny * out
    if plate:
        g.add(Rect(f"{id}_p", x=x, y=y, w=w + 28, h=size * 1.3, fill=plate, opacity=_appear(later(0.4))))
    return g.add(Text(f"{id}_x", text=label, x=x, y=y, size=size, weight=weight, family=family, fill=color, opacity=_appear(later(0.45))))


def leader(id: str, point: Point, elbow: Point, label: str, *, color: str = "#1c1b19", size: float = 44, family: str = "Inter", weight: int = 500,
           line: float = 2.5, t: float | None = None) -> Group:
    """A dot on the part, a line that leaves it and a horizontal shoulder where the name rests. It points left or right according to the elbow."""
    d = 1 if elbow[0] >= point[0] else -1
    end = (elbow[0] + d * (measure(label, size, weight, family) + 24), elbow[1])
    g = Group(id, children=[Ellipse(f"{id}_d", x=point[0], y=point[1], rx=line * 3, fill=color, opacity=_appear(t))])
    g.add(Path(f"{id}_l", d=f"M{_n(point[0])} {_n(point[1])}L{_n(elbow[0])} {_n(elbow[1])}L{_n(end[0])} {_n(end[1])}", fill=None, stroke=color,
               stroke_width=line, draw=1.0 if t is None else keys((t, 0), (t + 0.45, 1, "smooth"))))
    return g.add(Text(f"{id}_x", text=label, x=elbow[0] + d * 12, y=elbow[1] - size * 0.62, size=size, weight=weight, family=family, fill=color,
                      align="start" if d > 0 else "end", opacity=_appear(None if t is None else t + 0.35)))


# ----------------------------------------------------------------------------- devices
def phone(id: str, w: float = 620, *, screen: list[Element] | None = None, body: str = "#24262b", glass: str = "#f4f2ee", ratio: float = 2.05, **kw: Any) -> Group:
    """A frontal phone with its real structure: frame, bezel, screen with concentric corners, island and side buttons. Origin: the centre.

    `screen` is drawn inside the glass, clipped, with (0, 0) in its top left corner; `screen_size(w)` says how much room there is.
    """
    h, edge, bezel = w * ratio, w * 0.018, w * 0.03
    r = w * 0.155
    sw, sh = screen_size(w, ratio)
    g = Group(id, **kw)
    for i, (side, y, n) in enumerate(((-1, -0.27, 0.05), (-1, -0.17, 0.085), (-1, -0.06, 0.085), (1, -0.14, 0.13))):
        g.add(Rect(f"{id}_b{i}", x=side * (w / 2 + edge * 0.35), y=h * y, w=edge * 1.5, h=h * n, r=edge * 0.5, fill=shade(body, -0.35)))
    g.add(Rect(f"{id}_frame", w=w, h=h, r=r, fill=shade(body, 0.28)),
          Rect(f"{id}_bezel", w=w - 2 * edge, h=h - 2 * edge, r=r - edge, fill=shade(body, -0.55)))
    inner = Group(f"{id}_screen", x=-sw / 2, y=-sh / 2, clip=Rect(f"{id}_glassc", x=sw / 2, y=sh / 2, w=sw, h=sh, r=r - edge - bezel))
    inner.add(Rect(f"{id}_glass", x=sw / 2, y=sh / 2, w=sw, h=sh, fill=glass), *(screen or []))
    g.add(inner)
    return g.add(Rect(f"{id}_island", y=-sh / 2 + w * 0.075, w=w * 0.27, h=w * 0.075, r=w * 0.0375, fill="#08090a"))


def screen_size(w: float = 620, ratio: float = 2.05) -> tuple[float, float]:
    inset = 2 * (w * 0.018 + w * 0.03)
    return w - inset, w * ratio - inset


def window(id: str, w: float = 940, h: float = 700, *, title: str = "", content: list[Element] | None = None, paper: str = "#fbfaf7", ink: str = "#24262b",
           r: float = 22, **kw: Any) -> Group:
    """A window with its bar. `content` is clipped, with (0, 0) in the top left corner under the bar; its height is h - 72."""
    bar = 72.0
    g = Group(id, clip=Rect(f"{id}_c", w=w, h=h, r=r), **kw)
    g.add(Rect(f"{id}_bg", w=w, h=h, fill=paper), Rect(f"{id}_bar", y=-h / 2 + bar / 2, w=w, h=bar, fill=shade(paper, -0.07) if _light(paper) else shade(paper, 0.1)))
    for i in range(3):
        g.add(Ellipse(f"{id}_o{i}", x=-w / 2 + 38 + i * 32, y=-h / 2 + bar / 2, rx=9, fill=ink, opacity=0.28))
    if title:
        g.add(Text(f"{id}_title", text=title, y=-h / 2 + bar / 2, size=34, weight=500, fill=ink, opacity=0.8))
    return g.add(Group(f"{id}_in", x=-w / 2, y=-h / 2 + bar, children=list(content or [])))


def _light(c: str) -> bool:
    return sum(int(c[i:i + 2], 16) for i in (1, 3, 5)) > 384


def terminal(id: str, lines: list[str | tuple[str, str]], *, w: float = 960, title: str = "", paper: str = "#1d1f21", ink: str = "#e8e6df", colors: dict[str, str] | None = None,
             times: list[float] | None = None, cps: float = 22, largest: float = 56, **kw: Any) -> Group:
    """Commands and their output, as large as the longest line allows. Copy real output: do not invent it.

    lines: "text", or (kind, "text") with kind in `colors`. A line that starts with "$ " (a command) or "> " (what is asked to an assistant) is typed at `cps`; the others appear at once.
    times: when each line starts (for example with s.T); without it everything is already there. Raises if the type would be unreadable on a phone.
    """
    rows = [("", x) if isinstance(x, str) else x for x in lines]
    longest = max((len(x) for _, x in rows), default=1) or 1
    advance = measure("0" * 20, 100, 500, MONO) / 2000
    size = min(largest, (w - 80) / (longest * advance))
    if size < 30:
        raise ValueError(f"{id!r}: a line of {longest} characters gives type of {size:.0f} px, unreadable on a phone: "
                         f"split it or trim it to {int((w - 80) / (30 * advance))} characters")
    if times is not None and len(times) != len(rows):
        raise ValueError(f"{id!r}: {len(times)} times for {len(rows)} lines")
    lead, tone = size * 1.55, {"": ink, "ok": "#8fbf7f", "error": "#e2725b", "dim": "#8d8f8c", **(colors or {})}
    body: list[Element] = []
    for i, (kind, text) in enumerate(rows):
        y, t = 44 + lead * (i + 0.5), None if times is None else times[i]
        for a, chunk in enumerate(_typed(text, cps) if t is not None and text.startswith(("$ ", "> ")) else [(0.0, 0, text)]):
            at, col, s = chunk
            op: Any = 1.0 if t is None else Anim(keys((0, 0), (max(t + at, 1e-3), 0, "hold"), (max(t + at, 1e-3) + 0.001, 1, "hold")).keys)
            body.append(Text(f"{id}_{i}_{a}", text=s, x=40 + col * advance * size, y=y, size=size, weight=500, family=MONO, align="start",
                             fill=tone.get(kind, ink), opacity=op))
    return window(id, w, 72 + 88 + lead * len(rows), title=title, content=body, paper=paper, ink=ink, **kw)


def _typed(text: str, cps: float) -> list[tuple[float, int, str]]:
    """(delay, column, piece): the prompt is there, and the command arrives letter by letter."""
    return [(0.0, 0, text[0])] + [(0.25 + k / cps, k + 2, c) for k, c in enumerate(text[2:]) if c != " "]
