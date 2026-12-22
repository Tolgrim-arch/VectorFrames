"""Maps and a globe that move: countries that light up, flights between cities, pins, and a camera that travels over the real outlines of the Earth.

    m = WorldMap("map", view="América del Sur").country("Chile", at=0.6, label=True).fly("Chile", at=1.6)
    g = Globe("globe", r=430).route(["Santiago", "Tokio"], at=0.8, dur=2.4)
    scene.add(m.element(s.duration))

Places go by their name in Spanish or English, or as (longitude, latitude). Orders chain: without `at`, each one starts when the one before ends.
The data is in `vectorframes.geo`; it is real, so a route or a border on screen is a fact and not an ornament."""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from itertools import pairwise
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, keys
from vectorframes.captions import measure
from vectorframes.easing import resolve
from vectorframes.elements import Element, Ellipse, Gradient, Group, Outline, Path, Rect, Text
from vectorframes.geo import RAD, Country, Place, Ring, along, angle, countries, data, lonlat, place, vector

__all__ = ["PALETTES", "VEHICLES", "Globe", "WorldMap"]
COARSE, SPECK = 1.6, 2.4                                                         # detail that is left out: a corner of COARSE px, an island of SPECK px
State = tuple[float, float, float]                                              # of the camera: map, centre x and y and px per radian; globe, longitude, latitude and radius
XY = tuple[float, float]

PALETTES: dict[str, dict[str, str]] = {
    "earth": {"ocean": "#3f8fc4", "land": "#8dbb76", "border": "#6f9f5e", "accent": "#f2b632", "route": "#ffffff", "label": "#ffffff", "ink": "#1d3246"},
    "day": {"ocean": "#a9d3e2", "land": "#f6eedd", "border": "#cfc0a2", "accent": "#d9553f", "route": "#22304a", "label": "#22304a", "ink": "#ffffff"},
    "night": {"ocean": "#17264a", "land": "#41639a", "border": "#22365f", "accent": "#f2c14e", "route": "#ff7d5c", "label": "#f5efe2", "ink": "#101b33"},
    "paper": {"ocean": "#eadfc6", "land": "#c8b48a", "border": "#a48f64", "accent": "#a8352a", "route": "#3c3226", "label": "#3c3226", "ink": "#f6efdd"},
}
# Seen from above, or from the side; the front looks to the right. (colour of the part, path): "body", "dark" and "light" follow the colour of the vehicle.
VEHICLES: dict[str, dict[str, Any]] = {
    "plane": {"turns": True, "parts": [("body", "M46 0C46 -5 38 -8 28 -8L10 -8L-10 -42L-20 -42L-10 -8L-28 -7L-37 -19L-44 -19L-39 0L-44 19L-37 19L-28 7L-10 8L-20 42L-10 42L10 8L28 8C38 8 46 5 46 0Z")]},
    "ship": {"turns": False, "parts": [("light", "M-24 -4V-22H14V-4Z"), ("dark", "M-14 -22V-38H-2V-22Z"), ("body", "M-46 -5H46L34 20H-36Z")]},
    "car": {"turns": False, "parts": [("light", "M-22 -8L-13 -26H12L24 -8Z"), ("body", "M-42 12V-4C-42 -9 -38 -11 -32 -11H28C38 -10 44 -5 44 2V12Z"), ("dark", "M-34 12a10 10 0 1 0 20 0a10 10 0 1 0 -20 0ZM14 12a10 10 0 1 0 20 0a10 10 0 1 0 -20 0Z")]},
    "train": {"turns": False, "parts": [("body", "M-48 12V-20H20C36 -20 48 -4 48 12Z"), ("light", "M-40 -12H-26V-1H-40ZM-19 -12H-5V-1H-19ZM2 -12H16V-1H2ZM24 -12C32 -11 37 -6 40 -1H24Z"), ("dark", "M-48 12H48V18H-48Z")]},
}
PIN = "M0 0C-9 -22 -30 -36 -30 -62A30 30 0 1 1 30 -62C30 -36 9 -22 0 0Z"


class _Of(Anim):
    """An animation from a function of time."""

    def __init__(self, fn: Callable[[float], float]) -> None:
        super().__init__([])
        self.fn = fn

    def value(self, t: float) -> float:
        return self.fn(t)


def _still(fn: Callable[[float], float], times: Sequence[float]) -> Any:
    """The number itself when it never changes, so that nothing is stored for every frame."""
    first = fn(times[0])
    return first if all(abs(fn(t) - first) < 1e-3 for t in times) else _Of(fn)


def _path(lines: Sequence[Sequence[XY]], closed: bool) -> str:
    """Path data with one decimal, written as steps from the point before: half as long as with whole coordinates."""
    out = []
    for pts in lines:
        x, y = round(pts[0][0] * 10), round(pts[0][1] * 10)
        steps = []
        for p in pts[1:]:
            a, b = round(p[0] * 10), round(p[1] * 10)
            if a != x or b != y:
                steps.append(f"{(a - x) / 10:g} {(b - y) / 10:g}")
                x, y = a, b
        if len(steps) > (1 if closed else 0):
            out.append(f"M{pts[0][0]:.1f} {pts[0][1]:.1f}l{' '.join(steps)}{'z' if closed else ''}")
    return "".join(out) or "M-9999 -9999l0 0.1"


@dataclass
class _Move:
    start: float
    end: float
    at: Callable[[float], State]                                                # from the fraction of time


@dataclass
class _Paint:
    who: list[Country]
    at: float
    until: float
    fill: Any
    label: str | None
    lift: float
    name: str
    few: bool                                                                   # a ring is drawn around it if it would be a speck


@dataclass
class _Pin:
    where: Place
    at: float
    until: float
    label: str | None
    kind: str | None
    fill: str
    side: str | None
    size: float
    name: str


@dataclass
class _Route:
    legs: list[tuple[float, float, list[Any]]]                                  # start, end, points (plane, or on the sphere with their height)
    until: float
    width: float
    style: str
    fill: str
    vehicle: Any
    size: float
    ease: Any
    name: str
    high: bool = False
    lengths: list[float] = field(default_factory=list)


class _World:
    """What the map and the globe share: the orders, the camera and the marks above the land."""

    w: float
    h: float

    def __init__(self, id: str, x: float, y: float, view: Any, zoom: float, colors: str | dict[str, str], family: str, scale: float, finish: Any) -> None:
        base = PALETTES["earth"]
        if isinstance(colors, str):
            if colors not in PALETTES:
                raise ValueError(f"unknown colors {colors!r}: choose from {', '.join(PALETTES)}, or give a dict with some of {', '.join(base)}, like")
            self.c = dict(PALETTES[colors])
        else:
            if wrong := set(colors) - {*base, "like"}:
                raise ValueError(f"colors has {', '.join(base)} and like (a palette to start from); not {', '.join(sorted(wrong))}")
            self.c = {**PALETTES[colors.get("like", "day")], **{k: v for k, v in colors.items() if k != "like"}}
        self.id, self.x, self.y, self.family, self.k, self.finish = id, x, y, family, scale, finish
        self._moves: list[_Move] = []
        self._paints: list[_Paint] = []
        self._pins: list[_Pin] = []
        self._routes: list[_Route] = []
        self._seen: list[Place] = []
        self._home: State | None = None if view is None else self._fit(view, zoom)
        self._home_zoom = zoom
        self._last = 0.0
        self._n = 0
        self._drawn: dict[Any, str] = {}
        self._above: list[Element] = []                                          # vehicles, which pass over the marks

    # -- camera -----------------------------------------------------------------
    @property
    def end(self) -> float:
        """When the last order finishes."""
        return self._last

    def _start(self) -> State:
        """Where the camera is before it moves: `view`, or what shows every place that is named."""
        if self._home is None:
            return self._fit(self._seen or "mundo", self._home_zoom)
        return self._home

    def camera(self, t: float) -> State:
        """The state of the camera at a moment."""
        now = None
        for m in self._moves:
            if t >= m.start:
                now = m
        if now is None:
            return self._start()
        return now.at(min(1.0, (t - now.start) / (now.end - now.start)))

    def _free(self, at: float | None, dur: float, what: str) -> float:
        start = self._last if at is None else at
        if dur < 0.05:
            raise ValueError(f"{self.id!r}: {what} needs a `dur` of at least 0.05 s")
        if self._moves and start < self._moves[-1].end - 1e-6:
            raise ValueError(f"{self.id!r}: {what} starts at {start:.2f} s and the camera is moving until {self._moves[-1].end:.2f} s; start it later or shorten the movement before")
        self._last = max(self._last, start + dur)
        return start

    def fly(self, where: Any, at: float | None = None, dur: float = 1.2, zoom: float | None = None, ease: Any = "smooth") -> Any:
        """Take the camera to a country, a city, a region, a list of places or (longitude, latitude). See `zoom` in each class."""
        start = self._free(at, dur, "this flight")
        if self._home is None:
            self._home = self._start()
        a, b, f = self.camera(start), self._fit(where, zoom, self.camera(start)), resolve(ease)
        way = self._way(a, b)
        self._moves.append(_Move(start, start + dur, lambda u: way(f(u))))
        return self

    # -- marks --------------------------------------------------------------------
    def _mark(self, at: float | None, dur: float) -> tuple[float, str]:
        start = self._last if at is None else at
        self._last = max(self._last, start + dur)
        self._n += 1
        return start, f"{self.id}_{self._n}"

    def country(self, who: str | Sequence[str], at: float | None = None, fill: Any = None, label: bool | str = False, lift: float | None = None, step: float = 0.0, until: float = math.inf) -> Any:
        """Light up a country, a group ("Unión Europea", "América del Sur") or a list of them, which rise a little from the map.

        label: True writes its name, or give your text ("19 M"). lift: px that it rises, 0 flat. step: seconds between one and the next."""
        found = countries(who)
        if isinstance(label, str) and len(found) > 1:
            raise ValueError(f"{self.id!r}: one label for {len(found)} countries; call `country` once for each, or use `data`")
        one = [found] if step == 0 and not label else [[c] for c in found]
        first = self._last if at is None else at
        for k, group in enumerate(one):
            t, name = self._mark(first + k * step, 0.45)
            said = None if not label else label if isinstance(label, str) else group[0].names[0]
            self._paints.append(_Paint(group, t, until, fill or self.c["accent"], said, (12 * self.k if len(found) < 12 else 0) if lift is None else lift, name, len(found) < 4))
        if len(found) < 40:
            self._seen += [Place(c.names[0], c.lon, c.lat, c.box, c.id) for c in found]
        return self

    def data(self, values: dict[str, float], at: float | None = None, colors: tuple[str, str] | None = None, step: float = 0.06, label: bool | Callable[[float], str] = False, lift: float = 0.0, until: float = math.inf) -> Any:
        """A figure for each country as a colour, from the lowest to the highest: `data({"Chile": 19.6, "Perú": 34.2})`. label: True writes the figures, or give the function that writes them."""
        if not values:
            raise ValueError(f"{self.id!r}: `data` needs at least one country with its value")
        low, high = min(values.values()), max(values.values())
        a, b = colors or (colour.mix(self.c["land"], self.c["accent"], 0.25), self.c["accent"])
        first = self._last if at is None else at
        for k, (who, v) in enumerate(sorted(values.items(), key=lambda p: p[1])):
            said = f"{v:g}" if label is True else label(v) if label else False
            self.country(who, first + k * step, colour.mix(a, b, (v - low) / (high - low) if high > low else 1.0), said, lift, until=until)
        return self

    def pin(self, where: Any, at: float | None = None, label: bool | str = True, fill: str | None = None, kind: str = "pin", side: str | None = None, size: float = 1.0, until: float = math.inf) -> Any:
        """Drop a pin on a city or on (longitude, latitude). label: your text, or the name as you wrote it. kind: "pin" or "dot".

        side: "right" "left" "top" "bottom" for the label; without it, the one that is free."""
        if kind not in ("pin", "dot"):
            raise ValueError(f"kind={kind!r}: choose pin or dot")
        if side not in (None, "right", "left", "top", "bottom"):
            raise ValueError(f"side={side!r}: choose right, left, top or bottom")
        p = place(where)
        t, name = self._mark(at, 0.45)
        self._pins.append(_Pin(p, t, until, _said(where, p, label), kind, fill or self.c["accent"], side, size, name))
        self._seen.append(p)
        return self

    def route(self, stops: Sequence[Any], at: float | None = None, dur: float = 1.6, vehicle: str | Element | None = "plane", how: str = "arc", style: str = "solid", fill: str | None = None, width: float = 7,
              labels: bool | Sequence[str] = True, follow: bool | None = None, pause: float = 0.2, size: float = 1.0, bend: float = 0.2, ease: Any = "smooth", until: float = math.inf) -> Any:
        """A journey through two or more places, drawn while the vehicle travels it. `dur` is for all of it; each stop waits `pause`.

        vehicle: "plane" "ship" "car" "train", None, or an element of yours that looks to the right. style: "solid" "dashed" "dotted".
        how: "arc" bends upwards · "great" the shortest way over the Earth · "line" straight · "curve" one soft line through every stop: with
        (longitude, latitude) among the stops, a ship goes around the coast. On the globe every way follows the surface; a plane rises above it.
        labels: names of the stops, or a list with yours ("" for none). follow: the camera goes with it."""
        if len(stops) < 2:
            raise ValueError(f"{self.id!r}: a route needs at least two stops")
        if how not in ("arc", "great", "line", "curve"):
            raise ValueError(f"how={how!r}: choose arc, great, line or curve")
        if style not in ("solid", "dashed", "dotted"):
            raise ValueError(f"style={style!r}: choose solid, dashed or dotted")
        if isinstance(vehicle, str) and vehicle not in VEHICLES:
            raise ValueError(f"vehicle={vehicle!r}: choose {', '.join(VEHICLES)}, None, or an element of yours")
        if not isinstance(labels, bool) and len(labels) != len(stops):
            raise ValueError(f"{self.id!r}: {len(labels)} labels for {len(stops)} stops; write \"\" where there is none")
        found = [place(s) for s in stops]
        if any(abs(a.lon - b.lon) < 1e-6 and abs(a.lat - b.lat) < 1e-6 for a, b in pairwise(found)):
            raise ValueError(f"{self.id!r}: two stops in a row are the same place")
        moving = dur - pause * (len(stops) - 2)
        if moving < 0.1 * (len(stops) - 1):
            raise ValueError(f"{self.id!r}: {dur:g} s is too short for {len(stops)} stops; use a longer `dur` or a shorter `pause`")
        start, name = self._mark(at, dur)
        ways, high = self._legs(found, how, bend, vehicle)
        far = [math.sqrt(angle(vector(a.lon, a.lat), vector(b.lon, b.lat))) + 0.05 for a, b in pairwise(found)]
        legs, t = [], start
        for d, w in zip(far, ways, strict=True):
            long = moving * d / sum(far)
            legs.append((t, t + long, w))
            t += long + pause
        r = _Route(legs, until, width * self.k, style, fill or self.c["route"], vehicle, size * self.k, ease, name, high)
        self._routes.append(r)
        self._seen += found
        self._follow(r, found, follow, start)
        for k, (stop, p) in enumerate(zip(stops, found, strict=True)):
            said = _said(stop, p, labels) if isinstance(labels, bool) else labels[k] or None
            if said is not None or isinstance(stop, (str, Place)):               # a bare (longitude, latitude) is a bend of the way, not a stop
                self._pins.append(_Pin(p, start if k == 0 else legs[k - 1][1], until, said, "dot", fill or self.c["accent"], None, 1.0, f"{name}_s{k}"))
        return self

    def clear(self, at: float | None = None) -> Any:
        """Take away every mark there is, to begin again on a clean map."""
        t, _ = self._mark(at, 0.25)
        for m in (*self._paints, *self._pins, *self._routes):
            m.until = min(m.until, t)
        return self

    # -- the land -------------------------------------------------------------------
    def _memo(self, key: Any, make: Callable[[], str]) -> str:
        if key not in self._drawn:
            self._drawn[key] = make()
        return self._drawn[key]

    def _land(self, name: str, state: tuple[float, ...], rings: Callable[[], list[Ring]]) -> str:
        return self._memo((name, state), lambda: _path(self._rings(rings(), state), True))

    def _layer(self, name: str, rings: Callable[[], list[Ring]], **kw: Any) -> Path:
        return Path(f"{self.id}_{name}", d=Outline(lambda t: self._land(name, self._state(t), rings)), **kw)

    def _state(self, t: float) -> tuple[float, ...]:
        """The camera, and how much detail its speed hides: 1 still, up to 4 when the land runs past."""
        a, b, c = self.camera(t)
        hurry = 1.0
        if any(m.start < t < m.end for m in self._moves):
            p, q = self.camera(t - 1 / 60), self.camera(t + 1 / 60)
            unit = RAD if isinstance(self, Globe) else 1.0
            fast = math.hypot((q[0] - p[0]) * unit * c, (q[1] - p[1]) * unit * c) + abs(math.log(q[2] / p[2])) * min(self.w, self.h) / 2       # px per frame
            hurry = 1.0 if fast < 28 else 2.0 if fast < 70 else 4.0
        return round(a, 5), round(b, 5), round(c, 3), hurry

    def _times(self, duration: float) -> list[float]:
        """Moments that tell whether something moves."""
        return [0.0, *(m.start + (m.end - m.start) * u for m in self._moves for u in (0, 0.13, 0.37, 0.5, 0.71, 1)), duration]

    # -- marks as elements ------------------------------------------------------------
    def _painted(self, duration: float) -> list[Element]:
        out: list[Element] = []
        for p in self._paints:
            if p.at >= duration:
                self._late(f"the country {p.who[0].names[0]!r}", p.at, duration)
            crumb = lambda r, c, p=p: bool(p.lift) and r.side < 0.045 * max(q.side for q in c.rings)      # small islands: only their colour, or their edges would hide it
            pick = lambda small, p=p, crumb=crumb: [r for c in p.who for r in (*c.rings, *c.lakes) if crumb(r, c) == small]
            rings = lambda pick=pick: pick(False)
            show = _shown(p.at, p.until, 0.22)
            if p.lift:
                rise = keys((p.at, 0), (p.at + 0.45, 1, "back_out"), *([(p.until, 1), (p.until + 0.2, 0)] if p.until < math.inf else []))
                for part, k, tone in (("sh", 0.0, colour.shadow(self.c["ocean"], 0.45)), ("sd", 0.5, colour.shadow(p.fill, 0.35))):
                    low = self._layer(f"{p.name}{part}", rings, fill=tone, opacity=_Of(lambda t, part=part, show=show: show.value(t) * (0.45 if part == "sh" else 1)), rule="evenodd")
                    if k:
                        self._raise(low, rise, p.lift * k)
                    out.append(low)
            top = self._layer(p.name, rings, fill=p.fill, stroke=self.c["land"], stroke_width=2.4 * self.k, opacity=show, rule="evenodd", finish=self.finish)
            if p.lift:
                self._raise(top, rise, p.lift)
                if pick(True):
                    out.append(self._layer(f"{p.name}cr", lambda pick=pick: pick(True), fill=p.fill, opacity=show))
                    self._raise(out[-1], rise, p.lift)
            out.append(top)
        return out

    def _late(self, what: str, at: float, duration: float) -> None:
        raise ValueError(f"{self.id!r}: {what} comes at {at:.2f} s and the element lasts {duration:.2f} s")

    def _line(self, r: _Route, t: float, shadow: bool = False) -> str:
        """The part of a route that is already travelled."""
        state = self._state(t)
        u = tuple(round(resolve(r.ease)(max(0.0, min(1.0, (t - a) / (b - a)))), 4) for a, b, _ in r.legs)

        def make() -> str:
            pieces: list[list[XY]] = []
            for (_, _, pts), v in zip(r.legs, u, strict=True):
                if v <= 0:
                    continue
                n = len(pts) - 1
                some = [(pts[k], k / n) for k in range(int(v * n) + 1)]
                if v < 1:
                    some.append((self._between(pts, v), v))
                pieces += self._drawn_line([p for p, _ in some], state, r.high and not shadow)
            return _path(pieces if r.style == "solid" or shadow else _dashes(pieces, *((26, 20) if r.style == "dashed" else (0.4, 18)), self.k), False)

        return self._memo((r.name, shadow, state, u), make)

    def _between(self, pts: list[Any], u: float) -> Any:
        x = max(0.0, min(1.0, u)) * (len(pts) - 1)
        k = min(int(x), len(pts) - 2)
        return tuple(a + (b - a) * (x - k) for a, b in zip(pts[k], pts[k + 1], strict=True))

    def _head(self, r: _Route, t: float) -> tuple[Any, Any]:
        """Where the vehicle is, and a little further on, to know where it looks."""
        now = r.legs[0]
        for leg in r.legs:
            if t >= leg[0]:
                now = leg
        a, b, pts = now
        u = resolve(r.ease)(max(0.0, min(1.0, (t - a) / (b - a))))
        v = min(u, 0.985)
        return self._between(pts, u), (self._between(pts, v), self._between(pts, v + 0.015))

    def _travel(self, r: _Route, duration: float) -> list[Element]:
        first, last = r.legs[0][0], r.legs[-1][1]
        if first >= duration:
            self._late("a route", first, duration)
        out: list[Element] = []
        show = _shown(first, r.until, 0.05)
        cap = {"stroke": r.fill, "stroke_width": r.width, "fill": None}
        if r.high:
            out.append(Path(f"{r.name}g", d=Outline(lambda t: self._line(r, t, True)), fill=None, stroke=colour.shadow(self.c["ocean"], 0.6), stroke_width=r.width * 0.8, opacity=_Of(lambda t: 0.35 * show.value(t))))
        out.append(Path(f"{r.name}l", d=Outline(lambda t: self._line(r, t)), opacity=show, **cap))
        if r.vehicle is None:
            return out
        turns = not isinstance(r.vehicle, str) or VEHICLES[r.vehicle]["turns"]

        def pose(t: float) -> tuple[float, float, float, float, float]:
            state = self._state(t)
            p, (a, b) = self._head(r, t)
            x, y, seen = self._spot(p, state)
            (ax, ay, _), (bx, by, _) = self._spot(a, state), self._spot(b, state)
            way = math.degrees(math.atan2(by - ay, bx - ax))
            return x, y, seen, way, -1.0 if bx < ax else 1.0

        body = r.vehicle if isinstance(r.vehicle, Element) else _vehicle(f"{r.name}v", r.vehicle, r.fill, self.c)
        big = keys((first, 0), (first + 0.2, 1, "back_out"), (last + 0.1, 1), (last + 0.3, 0, "in"))
        hold = Group(f"{r.name}h", x=_Of(lambda t: pose(t)[0]), y=_Of(lambda t: pose(t)[1]), rotation=_Of(lambda t: pose(t)[3]) if turns else 0, opacity=_Of(lambda t: pose(t)[2]), children=[body])
        hold.scale_x = _Of(lambda t: big.value(t) * r.size * (1 if turns else pose(t)[4]))
        hold.scale_y = _Of(lambda t: big.value(t) * r.size)
        self._above.append(hold)
        return out

    def _marks(self, duration: float) -> list[Element]:
        """Pins and labels. Each label takes the side that is free of other labels, lines and edges."""
        times = self._times(duration)
        out: list[Element] = []
        taken: list[tuple[float, float, Callable[[float], tuple[float, float, float, float] | None]]] = []
        size = 40 * self.k
        pins = [(p, p.where, p.label, p.at, p.until) for p in self._pins]
        for q in self._paints:
            pins += [(q, Place(c.names[0], c.lon, c.lat, c.box), q.label, q.at + 0.12, q.until) for c in q.who[:1] if q.label or self._small(c, q, duration)]
        moments = lambda a, b: [t for t in sorted({min(duration, a + 0.5), *(m.end for m in self._moves), duration}) if a <= t <= min(b, duration)] or [min(duration, a)]
        room_in = lambda q: 5 if isinstance(q[0], _Pin) else min(q[1].box[2] - q[1].box[0], q[1].box[3] - q[1].box[1])
        pins.sort(key=room_in, reverse=True)                                     # large countries write over themselves; the others look for a place around
        spots = [(p, self._fixed(w), at, until) for p, w, _, at, until in pins if isinstance(p, _Pin)]

        for p, where, label, at, until in pins:
            is_pin = isinstance(p, _Pin)
            if at >= duration:
                self._late(f"the mark {label or where.name!r}", at, duration)
            point = self._fixed(where)
            spot = lambda t, point=point: self._spot(point, self._state(t))
            here = moments(at, until)
            if not any(s[2] > 0.5 and abs(s[0]) < self.w / 2 + 40 and abs(s[1]) < self.h / 2 + 40 for s in map(spot, here)):
                raise ValueError(f"{self.id!r}: {label or where.name or 'a mark'} is never in the picture after {at:.2f} s; {self._advice(label or where.name)}")
            passing = [t for m in self._moves for t in (m.start + (m.end - m.start) * v for v in (0.2, 0.4, 0.6, 0.8)) if at + 0.2 <= t <= min(until, duration)]
            show = _shown(at, until, 0.12)
            kids: list[Element] = []
            tall = 0.0
            if is_pin and p.kind == "pin":
                s, tall = p.size * self.k, 92 * p.size * self.k
                kids += [Ellipse(f"{p.name}e", rx=16 * s, ry=6 * s, fill=colour.shadow(self.c["ocean"], 0.6), opacity=0.35),
                         Group(f"{p.name}p", y=keys((at, -170 * s), (at + 0.42, 0, "bounce_out")), scale_x=s, scale_y=s, children=[Path(f"{p.name}b", d=PIN, fill=p.fill, stroke="#ffffff", stroke_width=5), Ellipse(f"{p.name}o", y=-62, rx=12, fill="#ffffff")])]
            elif is_pin:
                tall = 13 * p.size * self.k
                kids += [Ellipse(f"{p.name}w", rx=tall, fill="#ffffff"), Ellipse(f"{p.name}b", rx=tall * 0.62, fill=p.fill)]
                for e in kids:
                    e.scale(keys((at, 0), (at + 0.3, 1, "back_out")))
            else:
                if self._small(where, p, duration):                             # a country that would be a speck: a ring says where it is
                    kids.append(Ellipse(f"{p.name}ring", rx=34 * self.k, fill=None, stroke=p.fill, stroke_width=6 * self.k).scale(keys((at, 2.4), (at + 0.4, 1, "out"))))
                    tall = 38 * self.k
            if is_pin:                                                          # the touch on the ground
                t0 = at + (0.15 if p.kind == "pin" else 0)
                wave = Ellipse(f"{p.name}r", rx=60 * self.k * p.size, ry=(22 if p.kind == "pin" else 60) * self.k * p.size, fill=None, stroke=p.fill, stroke_width=5 * self.k, opacity=keys((t0, 0), (t0 + 0.02, 0.9), (t0 + 0.6, 0, "out")))
                kids.insert(0, wave.scale(keys((t0, 0.2), (t0 + 0.6, 1, "out"))))
            if label:
                big = size * (p.size if is_pin else 1.05)
                wide, high = measure(label, big, 800, self.family.split(",")[0].strip(" '\"")) + 0.9 * big, 1.5 * big
                gap, mid = (tall if is_pin and p.kind == "dot" else 36 * self.k * (p.size if is_pin else 1)) + 8 * self.k, -62 * p.size * self.k if is_pin and p.kind == "pin" else 0.0
                up = tall + 8 * self.k + high / 2
                fits = True
                options = {"right": (gap + wide / 2, mid), "left": (-gap - wide / 2, mid), "top": (0.0, -up), "bottom": (0.0, high / 2 + (14 * self.k if is_pin and p.kind == "pin" else tall + 8 * self.k))}
                if not is_pin and not tall:                                     # over the country if it is wide enough; else beside it
                    west, south, east, north = where.box
                    ends = [self._spot(self._fixed(Place("", lon, lat, where.box)), self._state(here[-1])) for lon, lat in ((west, where.lat), (east, where.lat), (where.lon, north), (where.lon, south))]
                    x, y, _ = spot(here[-1])
                    left, right, above, below = x - ends[0][0], ends[1][0] - x, y - ends[2][1], ends[3][1] - y
                    room = 14 * self.k
                    options = {"right": (right + room + wide / 2, 0.0), "left": (-left - room - wide / 2, 0.0), "top": (0.0, -above - room - high / 2), "bottom": (0.0, below + room + high / 2)}
                    fits = left + right > 1.15 * wide and above + below > 1.5 * high
                    options = {"on": (0.0, 0.0), **options}
                choose = [p.side] if is_pin and p.side else list(options)

                def cost(name: str, options=options, wide=wide, high=high, here=here, spot=spot, p=p, at=at, until=until, fits=fits, big=big, passing=passing) -> float:
                    dx, dy = options[name]
                    bad = 0.02 * list(options).index(name) + (0 if fits or name != "on" else 0.9)
                    for t in (*here, *passing):                                 # also on the way, so that no edge cuts it
                        x, y, seen = spot(t)
                        if seen < 0.5:
                            continue
                        box = (x + dx - wide / 2, y + dy - high / 2, x + dx + wide / 2, y + dy + high / 2)
                        edge = 24 * self.k
                        bad += 4 * sum(max(0.0, v) for v in (-self.w / 2 + edge - box[0], box[2] - self.w / 2 + edge, -self.h / 2 + edge - box[1], box[3] - self.h / 2 + edge)) / big
                        for a, b, other in taken:
                            if a <= t <= b and (o := other(t)):
                                over = max(0.0, min(box[2], o[2]) - max(box[0], o[0])) * max(0.0, min(box[3], o[3]) - max(box[1], o[1]))
                                bad += 10 * over / (big * big)
                        for q, fixed, a, b in spots:
                            if q is not p and a <= t <= b:
                                qx, qy, qs = self._spot(fixed, self._state(t))
                                bad += 2.0 if qs > 0.5 and box[0] - 12 < qx < box[2] + 12 and box[1] - 12 < qy < box[3] + (80 * self.k if q.kind == "pin" else 12) else 0
                        for q in self._paints:
                            if q is not p and q.label and name != "on" and q.at <= t <= q.until:
                                for c in q.who:
                                    (ax, ay, _), (bx, by, _) = (self._spot(self._fixed(Place("", lon, lat, c.box)), self._state(t)) for lon, lat in ((c.box[0], c.box[3]), (c.box[2], c.box[1])))
                                    bad += 3 if ax < x + dx < bx and ay < y + dy < by else 0
                        for r in self._routes:
                            if r.legs[0][0] <= t + 1.5 and t <= r.until:
                                for _, _, pts in r.legs:
                                    bad += sum(0.3 for q in pts[::2] if box[0] < (z := self._spot(q, self._state(t)))[0] < box[2] and box[1] < z[1] < box[3] and z[2] > 0.5)
                    return bad

                dx, dy = options[min(choose, key=cost)]

                def area(t: float, dx=dx, dy=dy, wide=wide, high=high, spot=spot) -> tuple[float, float, float, float] | None:
                    x, y, seen = spot(t)
                    return (x + dx - wide / 2, y + dy - high / 2, x + dx + wide / 2, y + dy + high / 2) if seen > 0.5 else None

                taken.append((at, until, area))
                tag = Group(f"{p.name}t", x=dx, y=dy, children=[Rect(f"{p.name}tb", w=wide, h=high, r=high / 2, fill=self.c["label"]), Text(f"{p.name}tt", text=label, size=big, fill=self.c["ink"], weight=800, family=self.family)])
                kids.append(tag.scale(keys((at + 0.12, 0), (at + 0.42, 1, "back_out"))))
            xs, ys, vis = (_still(lambda t, k=k, spot=spot: spot(t)[k], times) for k in range(3))
            seen = show if not isinstance(vis, Anim) else _Of(lambda t, show=show, vis=vis: show.value(t) * vis.value(t))
            out.append(Group(f"{p.name}m", x=xs, y=ys, opacity=seen, children=kids))
        return out

    def _small(self, c: Any, p: _Paint, duration: float) -> bool:
        w, s, e, n = c.box
        t = min(duration, max([p.at, *(m.end for m in self._moves if m.end <= min(p.until, duration))]))
        return p.few and max((e - w) * math.cos((s + n) / 2 * RAD), n - s) * RAD * self._state(t)[2] < 22 * self.k

    # -- what each one does its own way
    def _fit(self, where: Any, zoom: float | None, now: State | None = None) -> State: raise NotImplementedError
    def _way(self, a: State, b: State) -> Callable[[float], State]: raise NotImplementedError
    def _rings(self, rings: list[Ring], state: tuple[float, ...]) -> list[list[XY]]: raise NotImplementedError
    def _spot(self, p: Any, state: tuple[float, ...]) -> tuple[float, float, float]: raise NotImplementedError
    def _fixed(self, p: Place) -> Any: raise NotImplementedError
    def _legs(self, found: list[Place], how: str, bend: float, vehicle: Any) -> tuple[list[list[Any]], bool]: raise NotImplementedError
    def _drawn_line(self, pts: list[Any], state: tuple[float, ...], high: bool) -> list[list[XY]]: raise NotImplementedError
    def _raise(self, e: Element, rise: Anim, px: float) -> None: raise NotImplementedError
    def _follow(self, r: _Route, found: list[Place], follow: bool | None, start: float) -> None: raise NotImplementedError
    def _advice(self, name: str) -> str: raise NotImplementedError


def _said(where: Any, p: Place, label: bool | str) -> str | None:
    if isinstance(label, str):
        return label or None
    return (where.partition(",")[0].strip() if isinstance(where, str) else p.name) or None if label else None


def _shown(at: float, until: float, dur: float) -> Anim:
    return keys((at - 0.001, 0), (at + dur, 1, "linear"), *([(until, 1), (until + 0.2, 0, "linear")] if until < math.inf else []))


def _vehicle(id: str, kind: str, fill: str, c: dict[str, str]) -> Group:
    edge = colour.shadow(c["ocean"], 0.55)
    tones = {"body": fill, "dark": colour.shadow(fill, 0.45) if fill.lower() not in ("#fff", "#ffffff") else edge, "light": colour.mix(fill, "#ffffff", 0.6) if fill.lower() not in ("#fff", "#ffffff") else colour.mix(edge, "#ffffff", 0.7)}
    parts = VEHICLES[kind]["parts"]
    back = [Path(f"{id}k{k}", d=d, fill=edge, stroke=edge, stroke_width=11) for k, (_, d) in enumerate(parts)]    # it separates from the line and from the land
    return Group(id, children=[*back, *(Path(f"{id}{k}", d=d, fill=tones[tone]) for k, (tone, d) in enumerate(parts))])


def _dashes(lines: list[list[XY]], on: float, off: float, k: float) -> list[list[XY]]:
    out: list[list[XY]] = []
    for pts in lines:
        left, draw, now = on * k, True, [pts[0]]
        for a, b in pairwise(pts):
            long, done = math.dist(a, b), 0.0
            while long - done > left:
                done += left
                p = (a[0] + (b[0] - a[0]) * done / long, a[1] + (b[1] - a[1]) * done / long)
                if draw:
                    out.append([*now, p])
                draw, now, left = not draw, [p], (off if draw else on) * k
            left -= long - done
            if draw:
                now.append(b)
        if draw and len(now) > 1:
            out.append(now)
    return out


# ----------------------------------------------------------------------------- flat
TOP = 89.4                                                                      # degrees: the poles are at infinity
_EQ = (1.340264, -0.081106, 0.000893, 0.003796)


def _mercator(lon: float, lat: float) -> XY:
    return lon * RAD, -math.asinh(math.tan(max(-TOP, min(TOP, lat)) * RAD))


def _equal(lon: float, lat: float) -> XY:
    """Equal Earth (Šavrič, Patterson and Jenny, 2018): every country keeps its true size."""
    a, b, c, d = _EQ
    p = math.asin(math.sqrt(3) / 2 * math.sin(lat * RAD))
    q = p * p
    return 2 * math.sqrt(3) * lon * RAD * math.cos(p) / (3 * (9 * d * q**4 + 7 * c * q**3 + 3 * b * q + a)), -p * (a + b * q + q**3 * (c + d * q))


class WorldMap(_World):
    """A flat map in a window of w x h px centred at (x, y); by default, the whole frame.

    view: what it shows at first (a country, a region, a city, a list of places, (west, south, east, north)); without it, every place that you name.
    zoom: over what fits, 1 = it fits, 1.5 = closer. colors: a name of PALETTES or a dict, `{"like": "night", "accent": "#..."}`.
    projection: "mercator" keeps the shapes, for journeys and countries; "equal" keeps the sizes, to compare countries or show data of the world.
    scale: of pins, labels and lines. r: rounded corners of the window. finish: a handmade surface for the land."""

    def __init__(self, id: str, *, x: float = 540, y: float = 960, w: float = 1080, h: float = 1920, r: float = 0, view: Any = None, zoom: float = 1.0, colors: str | dict[str, str] = "day",
                 projection: str = "mercator", grid: bool = False, scale: float = 1.0, family: str = "Inter, 'Helvetica Neue', Arial, sans-serif", finish: Any = None) -> None:
        if projection not in ("mercator", "equal"):
            raise ValueError(f"projection={projection!r}: choose mercator (shapes) or equal (sizes)")
        self.w, self.h, self.r, self.grid, self.projection = w, h, r, grid, projection
        self._to = _mercator if projection == "mercator" else _equal
        self._cache: dict[tuple[int, int], list[XY]] = {}
        self._boxes: dict[int, tuple[float, float, float, float]] = {}
        self._south = False
        super().__init__(id, x, y, view, zoom, colors, family, scale, finish)

    # -- camera
    def _bounds(self, box: Sequence[float]) -> tuple[float, float, float, float]:
        w, s, e, n = box
        pts = [self._to(lon, lat) for lon in (w, (w + e) / 2, e) for lat in (s, (s + n) / 2, min(n, 85), max(s, min(n, 0)))]
        return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)

    def _fit(self, where: Any, zoom: float | None, now: State | None = None) -> State:
        many = isinstance(where, (list, tuple)) and not (len(where) in (2, 4) and all(isinstance(v, (int, float)) for v in where))
        found = [place(p, area=True) for p in (where if many else [where])]
        boxes: list[tuple[float, float, float, float]] = []
        for p in found:
            w, s, e, n = p.box
            if len(found) > 1 and not p.area:
                w, s, e, n = p.lon - 1, p.lat - 1, p.lon + 1, p.lat + 1
            if boxes and self.projection == "mercator":                          # the shortest way around the world, also over the Pacific
                turn = 360 * round(((boxes[0][0] + boxes[0][2]) / 2 - (w + e) / 2) / 360)
                w, e = w + turn, e + turn
            boxes.append((w, s, e, n))
        w, s, e, n = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
        self._south = self._south or s < -62
        x0, y0, x1, y1 = self._bounds((w, s, e, n))
        room = 0.0 if e - w > 300 else 0.1
        k = min(self.w * (1 - 2 * room) / max(1e-6, x1 - x0), self.h * (1 - 2 * room) / max(1e-6, y1 - y0)) * (zoom or 1.0)
        return (x0 + x1) / 2, (y0 + y1) / 2, k

    def _way(self, a: State, b: State) -> Callable[[float], State]:
        """Smooth and efficient zooming (van Wijk and Nuij, 2003): it goes up to see the way, and comes down."""
        if self.projection == "mercator":
            b = (b[0] + math.tau * round((a[0] - b[0]) / math.tau), b[1], b[2])
        size = min(self.w, self.h)
        w0, w1, dx, dy = size / a[2], size / b[2], b[0] - a[0], b[1] - a[1]
        d, rho = math.hypot(dx, dy), 1.25
        if d < 0.02 * min(w0, w1):
            return lambda u: (a[0] + dx * u, a[1] + dy * u, a[2] * (b[2] / a[2]) ** u)
        r0, r1 = -math.asinh((w1**2 - w0**2 + rho**4 * d**2) / (2 * w0 * rho**2 * d)), -math.asinh((w1**2 - w0**2 - rho**4 * d**2) / (2 * w1 * rho**2 * d))
        s = (r1 - r0) / rho

        def go(u: float) -> State:
            if u >= 1:
                return b
            z = rho * s * u + r0
            k = max(0.0, w0 / rho**2 * (math.cosh(r0) * math.tanh(z) - math.sinh(r0)) / d)
            return a[0] + dx * k, a[1] + dy * k, size / (w0 * math.cosh(r0) / math.cosh(z))

        return go

    def _follow(self, r: _Route, found: list[Place], follow: bool | None, start: float) -> None:
        if not follow:
            return
        if self._home is None:
            self._home = self._fit(found[:1], self._home_zoom)
        end = r.legs[-1][1]
        self._free(start, end - start, "this route with `follow`")
        a = self.camera(start)
        turn = math.tau * round((a[0] - r.legs[0][2][0][0]) / math.tau) if self.projection == "mercator" else 0.0

        def at(u: float) -> State:
            p = self._head(r, start + (end - start) * u)[0]
            v = resolve("smooth")(min(1.0, u / 0.35))
            return a[0] + (p[0] + turn - a[0]) * v, a[1] + (p[1] - a[1]) * v, a[2]

        self._moves.append(_Move(start, end, at))

    # -- the land
    def _arc(self, i: int, level: int) -> list[XY]:
        if (i, level) not in self._cache:
            self._cache[i, level] = [self._to(*p) for p in data().line(i, level)]
        return self._cache[i, level]

    def _box(self, r: Ring) -> tuple[float, float, float, float]:
        if id(r) not in self._boxes:
            (x0, y1), (x1, y0) = self._to(r.box[0], r.box[1]), self._to(r.box[2], r.box[3])
            if self.projection == "equal":                                      # a meridian is not a vertical line
                x0, x1 = min(self._to(r.box[0], lat)[0] for lat in r.box[1::2]), max(self._to(r.box[2], lat)[0] for lat in r.box[1::2])
            self._boxes[id(r)] = (x0, y0, x1, y1)
        return self._boxes[id(r)]

    def _turns(self, x0: float, x1: float, left: float, right: float) -> range | tuple[int, ...]:
        """How many worlds to the side a thing is seen: the map repeats itself."""
        if self.projection == "equal":
            return (0,) if x1 > left and x0 < right else ()
        return range(math.ceil((left - x1) / math.tau), math.floor((right - x0) / math.tau) + 1)

    def _rings(self, rings: list[Ring], state: tuple[float, ...]) -> list[list[XY]]:
        cx, cy, k = state[:3]
        hw, hh = self.w / 2 / k, self.h / 2 / k
        fine, rough = data().level(k / COARSE / state[3]), data().level(k / 8)
        out = []
        for r in rings:
            if r.side * k < SPECK * state[3] and len(rings) > 1:
                continue
            x0, y0, x1, y1 = self._box(r)
            if y1 < cy - hh or y0 > cy + hh:
                continue
            whole = x1 - x0 < hw * 6 and y1 - y0 < hh * 6
            for turn in self._turns(x0, x1, cx - hw, cx + hw):
                mx, pts = cx - math.tau * turn, []
                for i in r.arcs:
                    arc = self._arc(i if i >= 0 else ~i, rough)
                    near = whole or self._touches(i if i >= 0 else ~i, mx, cy, hw, hh)
                    if near:
                        arc = self._arc(i if i >= 0 else ~i, fine)
                    pts += arc[:-1] if i >= 0 else arc[:0:-1]
                out.append([((x - mx) * k, (y - cy) * k) for x, y in pts])
        return out

    def _touches(self, i: int, cx: float, cy: float, hw: float, hh: float) -> bool:
        key = ~i
        if key not in self._boxes:
            pts = self._arc(i, 99)
            self._boxes[key] = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
        x0, y0, x1, y1 = self._boxes[key]
        return x1 > cx - hw and x0 < cx + hw and y1 > cy - hh and y0 < cy + hh

    def _borders(self, state: tuple[float, ...]) -> str:
        cx, cy, k = state[:3]
        hw, hh, fine = self.w / 2 / k, self.h / 2 / k, data().level(k / COARSE / state[3])
        out = []
        for i in data().borders:
            x0, _, x1, _ = self._boxes[~i] if self._touches(i, cx, cy, 99, 99) else (0, 0, 0, 0)
            for turn in self._turns(x0, x1, cx - hw, cx + hw):
                mx = cx - math.tau * turn
                if self._touches(i, mx, cy, hw, hh):
                    out.append([((x - mx) * k, (y - cy) * k) for x, y in self._arc(i, fine)])
        return _path(out, False)

    def _grid(self, state: tuple[float, ...]) -> str:
        cx, cy, k = state[:3]
        out = []
        for lon in range(-540, 541, 15):
            if self.projection == "mercator" or abs(lon) <= 180:
                out.append([self._to(lon, lat) for lat in range(-85, 86, 5)])
        for lat in range(-75, 76, 15):
            out.append([self._to(lon, lat) for lon in ((-540, 540) if self.projection == "mercator" else range(-180, 181, 5))])
        return _path([[((x - cx) * k, (y - cy) * k) for x, y in line] for line in out], False)

    # -- marks
    def _fixed(self, p: Place) -> XY:
        return self._to(p.lon, p.lat)

    def _spot(self, p: Any, state: tuple[float, ...]) -> tuple[float, float, float]:
        if len(p) == 3:
            return (*self._on_route(p, state), 1.0)
        cx, cy, k = state[:3]
        turn = math.tau * round((cx - p[0]) / math.tau) if self.projection == "mercator" else 0.0
        return (p[0] + turn - cx) * k, (p[1] - cy) * k, 1.0

    def _legs(self, found: list[Place], how: str, bend: float, vehicle: Any) -> tuple[list[list[Any]], bool]:
        lons = [found[0].lon]
        for p in found[1:]:
            step = (p.lon - lons[-1] + 180) % 360 - 180
            if self.projection == "equal" and abs(p.lon - lons[-1]) > 180:
                raise ValueError(f"{self.id!r}: the way to {p.name or 'a stop'} leaves the map by one side; use projection=\"mercator\", which goes on, or `Globe`")
            lons.append(lons[-1] + step)
        ends = [self._to(lon, p.lat) for lon, p in zip(lons, found, strict=True)]
        n, legs = 48, []
        for k, (a, b) in enumerate(pairwise(ends)):
            dx, dy = b[0] - a[0], b[1] - a[1]
            if how == "great":
                va, vb = vector(found[k].lon, found[k].lat), vector(found[k + 1].lon, found[k + 1].lat)
                pts, lon = [], lons[k]
                for j in range(n + 1):
                    x, lat = lonlat(along(va, vb, j / n))
                    lon += (x - lon + 180) % 360 - 180
                    pts.append(self._to(lon, lat))
            elif how == "curve":
                before, after = ends[k - 1] if k else a, ends[k + 2] if k + 2 < len(ends) else b
                u = [j / n for j in range(n + 1)]
                spline = lambda i, v, a=a, b=b, before=before, after=after: a[i] + 0.5 * v * (b[i] - before[i] + v * (2 * before[i] - 5 * a[i] + 4 * b[i] - after[i] + v * (3 * (a[i] - b[i]) + after[i] - before[i])))
                pts = [(spline(0, v), spline(1, v)) for v in u]
            else:
                side = -1 if dx > 0 or (dx == 0 and dy < 0) else 1                   # it bends upwards
                q = ((a[0] + b[0]) / 2 - side * dy * bend * 2, (a[1] + b[1]) / 2 + side * dx * bend * 2) if how == "arc" else ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                pts = [tuple((1 - v) ** 2 * a[i] + 2 * v * (1 - v) * q[i] + v * v * b[i] for i in (0, 1)) for v in (j / n for j in range(n + 1))]
            legs.append(pts)
        middle = (legs[0][0][0] + legs[-1][-1][0]) / 2
        return [[(x, y, middle) for x, y in pts] for pts in legs], False

    def _drawn_line(self, pts: list[Any], state: tuple[float, ...], high: bool) -> list[list[XY]]:
        return [[self._on_route(p, state) for p in pts]]

    def _on_route(self, p: Any, state: tuple[float, ...]) -> XY:
        cx, cy, k = state[:3]
        turn = math.tau * round((cx - p[2]) / math.tau) if self.projection == "mercator" else 0.0
        return (p[0] + turn - cx) * k, (p[1] - cy) * k

    def _raise(self, e: Element, rise: Anim, px: float) -> None:
        e.y = _Of(lambda t: -px * rise.value(t))

    def _advice(self, name: str) -> str:
        return f"`fly({name!r})` before it, or leave out `view` and the map will show every place that you name"

    def element(self, duration: float) -> Group:
        """The map as one element, for a scene that lasts `duration`."""
        d, self._above = data(), []
        lands = lambda: [r for c in d.countries for r in c.rings if c.id != "ATA" or self._south or any(c in p.who for p in self._paints)]
        kids: list[Element] = [Rect(f"{self.id}_sea", w=self.w, h=self.h, fill=self.c["ocean"])]
        if self.grid:
            kids.append(Path(f"{self.id}_grid", d=Outline(lambda t: self._memo(("grid", self._state(t)), lambda: self._grid(self._state(t)))), fill=None, stroke=colour.mix(self.c["ocean"], self.c["border"], 0.5), stroke_width=2 * self.k, opacity=0.6))
        kids += [self._layer("land", lands, fill=self.c["land"], finish=self.finish), self._layer("lakes", lambda: d.lakes, fill=self.c["ocean"]),
                 Path(f"{self.id}_borders", d=Outline(lambda t: self._memo(("borders", self._state(t)), lambda: self._borders(self._state(t)))), fill=None, stroke=self.c["border"], stroke_width=2.2 * self.k)]
        kids += self._painted(duration)
        for r in self._routes:
            kids += self._travel(r, duration)
        kids += [*self._marks(duration), *self._above]
        return Group(self.id, x=self.x, y=self.y, clip=Rect(f"{self.id}_window", w=self.w, h=self.h, r=self.r), children=kids)


# ----------------------------------------------------------------------------- round
class Globe(_World):
    """The Earth as a ball of radius r centred at (x, y).

    view: the place that looks at us at first; without it, the one where the story begins. zoom: 1 = the whole ball, 3 = three times closer.
    colors, scale and family as in `WorldMap`. tilt: degrees that its axis leans. frame: size of the picture. halo: light around it, or None."""

    def __init__(self, id: str, *, x: float = 540, y: float = 960, r: float = 430, view: Any = None, zoom: float | None = None, colors: str | dict[str, str] = "earth", tilt: float = 0.0, grid: bool = True,
                 halo: str | None = "#ffffff", scale: float = 1.0, family: str = "Inter, 'Helvetica Neue', Arial, sans-serif", frame: tuple[float, float] = (1080, 1920)) -> None:
        self.r, self.tilt, self.grid, self.halo, self.frame = r, tilt, grid, halo, frame
        self.w, self.h = 2 * min(x, frame[0] - x), 2 * min(y, frame[1] - y)
        self._cache: dict[tuple[int, int], list[tuple[float, float, float]]] = {}
        self._caps: dict[int, tuple[tuple[float, float, float], float]] = {}
        self._laps = 0
        super().__init__(id, x, y, view, zoom, colors, family, scale, None)      # type: ignore[arg-type]

    # -- camera
    def _spread(self, found: list[Place]) -> tuple[tuple[float, float, float], float]:
        vs = [vector(p.lon, p.lat) for p in found]
        m = [sum(v[i] for v in vs) for i in range(3)]
        n = math.sqrt(sum(v * v for v in m))
        centre = tuple(v / n for v in m) if n > 1e-6 else vs[0]
        return centre, max(angle(centre, v) for v in vs)                          # type: ignore[return-value]

    def _fit(self, where: Any, zoom: float | None, now: State | None = None) -> State:
        many = isinstance(where, (list, tuple)) and not (len(where) in (2, 4) and all(isinstance(v, (int, float)) for v in where))
        found = [place(p, area=True) for p in (where if many else [where])]
        centre, wide = self._spread(found)
        lon, lat = lonlat(centre) if len(found) > 1 else (found[0].lon, found[0].lat)
        if zoom is None:
            r = now[2] if now else self.r * (max(1.0, min(5.0, 0.62 / math.sin(wide))) if 0.02 < wide < 1.5 else 1.0)
        else:
            r = self.r * zoom
        return lon, max(-70.0, min(70.0, lat)), r

    def _way(self, a: State, b: State) -> Callable[[float], State]:
        turn = (b[0] - a[0] + 180) % 360 - 180 - 360 * self._laps
        return lambda u: (a[0] + turn * u, a[1] + (b[1] - a[1]) * u, a[2] * (b[2] / a[2]) ** u)

    def fly(self, where: Any, at: float | None = None, dur: float = 1.2, zoom: float | None = None, ease: Any = "smooth", laps: int = 0) -> Globe:
        """Turn the ball until a place looks at us. zoom: 1 whole, 3 closer; without it, as it was. laps: whole turns before it stops there, for "somewhere in the world"."""
        self._laps = laps
        super().fly(where, at, dur, zoom, ease)
        self._laps = 0
        return self

    def spin(self, degrees: float = 60, at: float | None = None, dur: float = 2.0, ease: Any = "linear") -> Globe:
        """Turn on its axis; positive as the Earth does, so that the west comes into view."""
        start = self._free(at, dur, "this turn")
        if self._home is None:
            self._home = self._start()
        a, f = self.camera(start), resolve(ease)
        self._moves.append(_Move(start, start + dur, lambda u: (a[0] - degrees * f(u), a[1], a[2])))
        return self

    def _follow(self, r: _Route, found: list[Place], follow: bool | None, start: float) -> None:
        busy = bool(self._moves) and start < self._moves[-1].end - 1e-6
        if self._home is None and follow is None and self._spread([*self._seen])[1] < 1.05:
            return                                                              # everything fits on this side of the ball
        if self._home is None:
            self._home = self._fit(found[0], self._home_zoom)
        if follow is None:
            lon, lat, _ = self.camera(start)
            follow = not busy and any(angle(vector(lon, lat), vector(p.lon, p.lat)) > 1.05 for p in found)
        if not follow:
            return
        end = r.legs[-1][1]
        self._free(start, end - start, "this route with `follow`")
        a = self.camera(start)
        rows, lon = [], a[0]                                                     # the longitude without jumps, moment by moment
        for k in range(121):
            u = k / 120
            x, lat = lonlat(self._head(r, start + (end - start) * u)[0])
            lon += (x - lon + 180) % 360 - 180
            v = resolve("smooth")(min(1.0, u / 0.4))
            rows.append((a[0] + (lon - a[0]) * v, a[1] + (max(-70.0, min(70.0, lat * 0.85)) - a[1]) * v, a[2]))
        self._moves.append(_Move(start, end, lambda u: self._between(rows, u)))

    # -- the land
    def _arc(self, i: int, level: int) -> list[tuple[float, float, float]]:
        if (i, level) not in self._cache:
            pts, out = data().line(i, level), []
            for a, b in pairwise(pts):
                n = max(1, math.ceil(max(abs(b[0] - a[0]) * math.cos(a[1] * RAD), abs(b[1] - a[1])) / 3))
                out += [vector(a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n) for j in range(n)]
            self._cache[i, level] = [*out, vector(*pts[-1])]
        return self._cache[i, level]

    def _axes(self, state: tuple[float, ...]) -> tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]:
        """Right, down and towards us, as seen from the camera."""
        a, b = state[0] * RAD, state[1] * RAD
        right, up = (-math.sin(a), math.cos(a), 0.0), (-math.sin(b) * math.cos(a), -math.sin(b) * math.sin(a), math.cos(b))
        c, s = math.cos(self.tilt * RAD), math.sin(self.tilt * RAD)
        return (tuple(c * p + s * q for p, q in zip(right, up, strict=True)), tuple(s * p - c * q for p, q in zip(right, up, strict=True)), vector(state[0], state[1]))  # type: ignore[return-value]

    def _cap(self, r: Ring) -> tuple[tuple[float, float, float], float]:
        """The middle of an outline and how far it reaches."""
        if id(r) not in self._caps:
            pts = [p for i in r.arcs for p in self._arc(i if i >= 0 else ~i, 6)]
            m = [sum(p[k] for p in pts) for k in range(3)]
            n = math.sqrt(sum(v * v for v in m)) or 1.0
            c = (m[0] / n, m[1] / n, m[2] / n)
            self._caps[id(r)] = (c, max(angle(c, p) for p in pts[::max(1, len(pts) // 60)]) + 0.06)
        return self._caps[id(r)]

    def _rings(self, rings: list[Ring], state: tuple[float, ...]) -> list[list[XY]]:
        (rx, ry, rz), (dx, dy, dz), (tx, ty, tz) = self._axes(state)
        R = state[2]
        level = data().level(R / COARSE / state[3])
        hw, hh = self.frame[0] / 2 + abs(self.x - self.frame[0] / 2), self.frame[1] / 2 + abs(self.y - self.frame[1] / 2)
        out = []
        for r in rings:
            if r.side * R < SPECK * state[3] and len(rings) > 1:
                continue
            c, wide = self._cap(r)
            front = math.acos(max(-1.0, min(1.0, c[0] * tx + c[1] * ty + c[2] * tz)))
            if front - wide > math.pi / 2:
                continue
            if R > self.r * 1.3:
                sx, sy, reach = (c[0] * rx + c[1] * ry + c[2] * rz) * R, (c[0] * dx + c[1] * dy + c[2] * dz) * R, wide * R
                if abs(sx) - reach > hw or abs(sy) - reach > hh:
                    continue
            pts: list[tuple[float, float, float]] = []
            for i in r.arcs:
                arc = self._arc(i if i >= 0 else ~i, level)
                pts += arc[:-1] if i >= 0 else arc[:0:-1]
            if front + wide < math.pi / 2:
                out.append([((x * rx + y * ry + z * rz) * R, (x * dx + y * dy + z * dz) * R) for x, y, z in pts])
                continue
            line: list[XY] = []
            some, last = False, None                                              # what is behind goes along the edge of the ball
            for x, y, z in (*pts, pts[0]):
                px, py = x * rx + y * ry + z * rz, x * dx + y * dy + z * dz
                if x * tx + y * ty + z * tz >= 0:
                    line.append((px * R, py * R))
                    some, last = True, None
                    continue
                a = math.atan2(py, px)
                if last is not None:
                    turn = (a - last + math.pi) % math.tau - math.pi
                    for j in range(1, int(abs(turn) / 0.06) + 1):
                        b = last + turn * j / (int(abs(turn) / 0.06) + 1)
                        line.append((math.cos(b) * R, math.sin(b) * R))
                line.append((math.cos(a) * R, math.sin(a) * R))
                last = a
            if some:
                out.append(line)
        return out

    def _seen_lines(self, lines: Sequence[Sequence[tuple[float, float, float]]], state: tuple[float, ...]) -> list[list[XY]]:
        """Lines on the surface, without what is behind."""
        right, down, front = self._axes(state)
        R, out = state[2], []
        for pts in lines:
            now: list[XY] = []
            for p in pts:
                if p[0] * front[0] + p[1] * front[1] + p[2] * front[2] > 0:
                    now.append((R * (p[0] * right[0] + p[1] * right[1] + p[2] * right[2]), R * (p[0] * down[0] + p[1] * down[1] + p[2] * down[2])))
                else:
                    if len(now) > 1:
                        out.append(now)
                    now = []
            if len(now) > 1:
                out.append(now)
        return out

    def _borders(self, state: tuple[float, ...]) -> str:
        level = data().level(state[2] / COARSE / state[3])
        return _path(self._seen_lines([self._arc(i, level) for i in data().borders], state), False)

    def _grid(self, state: tuple[float, ...]) -> str:
        lines = [[vector(lon, lat) for lat in range(-75, 76, 5)] for lon in range(-180, 180, 30)] + [[vector(lon, lat) for lon in range(-180, 181, 5)] for lat in range(-60, 61, 30)]
        return _path(self._seen_lines(lines, state), False)

    # -- marks
    def _fixed(self, p: Place) -> tuple[float, float, float]:
        return vector(p.lon, p.lat)

    def _spot(self, p: Any, state: tuple[float, ...]) -> tuple[float, float, float]:
        """A point, which may be above the ground; behind the ball it is not seen."""
        right, down, front = self._axes(state)
        x, y, z = (sum(a * b for a, b in zip(p, axis, strict=True)) for axis in (right, down, front))
        R = state[2]
        if z < 0 and math.hypot(x, y) > 1.0:
            return x * R, y * R, 1.0
        far = math.sqrt(x * x + y * y + z * z)
        return x * R, y * R, max(0.0, min(1.0, (z / far - (0.14 if far < 1.005 else -0.05)) / 0.05))

    def _legs(self, found: list[Place], how: str, bend: float, vehicle: Any) -> tuple[list[list[Any]], bool]:
        high = vehicle not in ("ship", "car", "train") and how != "line"
        n, legs = 64, []
        for a, b in pairwise(found):
            va, vb = vector(a.lon, a.lat), vector(b.lon, b.lat)
            top = bend * (0.25 + 0.75 * angle(va, vb) / math.pi) * 1.4 if high else 0.0
            legs.append([tuple(c * (1 + top * math.sin(math.pi * j / n)) for c in along(va, vb, j / n)) for j in range(n + 1)])
        return legs, high

    def _drawn_line(self, pts: list[Any], state: tuple[float, ...], high: bool) -> list[list[XY]]:
        if not high:
            unit = [tuple(c / math.sqrt(sum(v * v for v in p)) for c in p) for p in pts]
            return self._seen_lines([unit], state)                              # type: ignore[list-item]
        right, down, front = self._axes(state)
        out, now = [], []
        for p in pts:
            x, y, z = (sum(a * b for a, b in zip(p, axis, strict=True)) for axis in (right, down, front))
            if z > 0 or math.hypot(x, y) > 1.0:
                now.append((x * state[2], y * state[2]))
            else:
                if len(now) > 1:
                    out.append(now)
                now = []
        return [*out, now] if len(now) > 1 else out

    def _raise(self, e: Element, rise: Anim, px: float) -> None:
        e.scale(_Of(lambda t: 1 + px / self._state(t)[2] * rise.value(t)))      # it moves away from the centre of the Earth

    def _advice(self, name: str) -> str:
        return f"it is behind the ball or out of the frame: `fly({name!r})` before it, or let the route be followed (follow=True)"

    def element(self, duration: float) -> Group:
        """The globe as one element, for a scene that lasts `duration`."""
        d, r, c, self._above = data(), self.r, self.c, []
        size = _still(lambda t: self._state(t)[2] / r, self._times(duration))
        kids: list[Element] = []
        if self.halo:
            kids.append(Ellipse(f"{self.id}_halo", rx=r * 1.16, fill=Gradient(((0, self.halo, 0.0), (0.84, self.halo, 0.42), (0.9, self.halo, 0.16), (1, self.halo, 0.0)), radial=True)).scale(size))
        light, dark = colour.mix(c["ocean"], "#ffffff", 0.16), colour.shadow(c["ocean"], 0.16)
        kids.append(Ellipse(f"{self.id}_sea", rx=r, fill=Gradient((light, c["ocean"], dark), radial=True, center=(0.36, 0.32))).scale(size))
        if self.grid:
            kids.append(Path(f"{self.id}_grid", d=Outline(lambda t: self._memo(("grid", self._state(t)), lambda: self._grid(self._state(t)))), fill=None, stroke=light, stroke_width=2 * self.k, opacity=0.5))
        kids += [self._layer("land", lambda: [q for a in d.countries for q in a.rings], fill=c["land"]), self._layer("lakes", lambda: d.lakes, fill=c["ocean"]),
                 Path(f"{self.id}_borders", d=Outline(lambda t: self._memo(("borders", self._state(t)), lambda: self._borders(self._state(t)))), fill=None, stroke=c["border"], stroke_width=1.8 * self.k)]
        kids += self._painted(duration)
        # the side without light: what is left of the ball after a larger circle that comes from the upper left
        a, q = r / math.sqrt(2), 1.22 * r
        kids.append(Path(f"{self.id}_shade", d=f"M{a:.1f} {-a:.1f}A{r:.1f} {r:.1f} 0 0 1 {-a:.1f} {a:.1f}A{q:.1f} {q:.1f} 0 0 0 {a:.1f} {-a:.1f}Z", fill=colour.shadow(c["ocean"], 0.75), opacity=0.2).scale(size))
        for way in self._routes:
            kids += self._travel(way, duration)
        kids += [*self._marks(duration), *self._above]
        return Group(self.id, x=self.x, y=self.y, children=kids)
