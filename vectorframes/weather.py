"""Weather over any scene: rain, a thunderstorm, a tornado, a day of heat, a sandstorm. It changes the light, fills the air, wets the floor and sounds.

    from vectorframes.weather import weather
    storm = weather("storm", "afternoon", strikes=(1.2, 4.1))
    stall = scenery("noodle-stall", storm.light).stand(ana, "guest", tall=1.5)
    scene.add(*storm.over(stall, s.duration, camera))                      # a lit 3D place: bolts behind the roofs, puddles, rain in front
    scene.add(*storm.around(s.duration, hero, floor=1500))                 # any other scene: a sky behind the elements, the weather in front
    storm.sound(design, s.start, s.duration)                               # rain and thunder, in sound_design.py

The pieces also work alone: `rain`, `splashes`, `glass_rain`, `storm_clouds`, `lightning` here; `Tornado`, `sandstorm`, `sun`, `heat_waves`, `tumbleweed` in `weather_dry`. Skill: vf-weather.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from itertools import pairwise
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, Key, keys, wiggle
from vectorframes.colour import mix
from vectorframes.drawing import blob, glow
from vectorframes.elements import Element, Gradient, Group, Path, Rect
from vectorframes.pathmath import bounds
from vectorframes.pathmath import place as put
from vectorframes.places import CLOUDS, Camera, Glow, Light, Place, _Eye, _inside, dot, minus, moment, normal

W, H = 1080, 1920
Point = tuple[float, float]
RAIN = "#e3edf8"


# ----------------------------------------------------------------------------- the light of each weather
def _under(li: Light, k: float, key: str, shade: str, sky: Sequence[str], cloud: tuple[str, str], haze: str, *, lamps: float = 0.0, veiled: float = 0.05, sun: Any = None, edge: float = 0.0, cover: float = 0.0) -> Light:
    """The light of a moment under another sky. k: how much of its own it loses. edge: how much of the warm edge of its shadows stays (a covered sky has none)."""
    night = li.name == "night"
    k = min(k, 0.55) if night else k
    to = lambda a, b, u=k: mix(a, colour.shadow(b, 0.62) if night else b, u)
    top = li.sky if len(li.sky) >= len(sky) else tuple(li.sky[min(len(li.sky) - 1, i * len(li.sky) // len(sky))] for i in range(len(sky)))
    new = tuple(to(top[round(i * (len(top) - 1) / max(1, len(sky) - 1))], c, max(k, 0.8)) for i, c in enumerate(sky))
    lit, dark = to(li.key, key), to(li.blue, shade)
    soft = mix(lit, dark, 0.5)
    return li.but(key=lit, blue=dark, ember=mix(soft, li.ember, edge), peach=mix("#ffffff", li.peach, edge), veil=dark, veiled=veiled + (li.veiled - veiled) * (1 - k), sky=new, dabs=tuple(mix(c, "#ffffff", 0.06 * (-1) ** i if i % 2 == 0 else 0.0) for i, c in enumerate(new)),
                  cloud=(to(li.cloud[0], cloud[0], max(k, 0.8)), to(li.cloud[1], cloud[1], max(k, 0.8))), haze=to(li.haze, haze, max(k, 0.8)), stars=0, cover=cover, lamps=max(li.lamps, lamps), **({"sun": sun} if sun else {}))


def _lights(kind: str, li: Light) -> Light:
    x = 1 if li.sun[0] >= 0 else -1
    if kind == "rain":
        return _under(li, 0.86, "#bfcbdc", "#a9b7cd", ("#7f92ad", "#9fb0c5", "#c2ced9"), ("#aebccd", "#8a9bb3"), "#a9b8c9", lamps=0.45, cover=0.6)
    if kind == "storm":
        return _under(li, 0.86, "#9ba8c4", "#7c89ab", ("#3c4763", "#5a6885", "#8d9db3"), ("#66748f", "#4a5672"), "#75849d", lamps=0.85, cover=1.0)
    if kind == "tornado":
        return _under(li, 0.84, "#c2c4ae", "#94988f", ("#4b5661", "#76806f", "#c3bb8c"), ("#7d8579", "#5a625f"), "#a5a78b", lamps=0.6, cover=0.7)
    if kind == "sandstorm":
        return _under(li, 0.8, "#efc793", "#d2a072", ("#c08a55", "#d9a567", "#ecc488"), ("#e6bd86", "#cf9c66"), "#dfae72", lamps=0.4, edge=0.25)
    if kind != "heat":
        from vectorframes.weather_nature import nature_light

        return nature_light(kind, li)
    if li.name == "night":                                                     # heat: at night it stays in the air, not in the light
        return li.but(key=mix(li.key, "#d8a0a8", 0.18), haze=mix(li.haze, "#a86f86", 0.25), sky=(li.sky[0], mix(li.sky[-1], "#a86f86", 0.35)))
    low = li.name in ("dawn", "afternoon")
    return _under(li, 0.42 if low else 0.85, "#fff0cb", "#c9abc4", ("#6fc3dc", "#a9d9d6", "#fbe3a6"), ("#fff6dc", "#f4d9ae"), "#f4dcab", veiled=0.12, sun=None if low else (0.40 * x, -0.80, 0.62), edge=1.0)


KINDS: dict[str, tuple[tuple[str, ...], str]] = {                               # name: what else it answers to, what it is
    "rain": (("lluvia", "dia de lluvia", "lluvioso", "llovizna", "drizzle", "rainy"), "rain in three depths, drops that burst on the floor, puddles, a grey sky and lamps on"),
    "storm": (("tormenta", "tormenta electrica", "truenos", "rayos", "thunderstorm", "thunder", "lightning"), "heavy rain under a deck of clouds, with bolts that light everything, and thunder"),
    "tornado": (("torbellino", "huracan", "twister", "ciclon"), "a funnel that turns and sways, with dust at its foot and things that fly around it"),
    "heat": (("calor", "dia caluroso", "ola de calor", "hot", "hot day", "heat wave", "calor de desierto", "desierto", "desert"), "a great sun with its rays, bleached colours and air that boils over the ground"),
    "sandstorm": (("tormenta de arena", "arena", "dust storm", "sand"), "sand that runs along the ground and through the air, and a wall of dust"),
    # the eight of weather_nature.py
    "snow": (("nieve", "nevada", "nevando", "dia de nieve", "snowy", "snowfall"), "flakes in three depths, and snow on the roofs, the trees and the floor, with footprints"),
    "blizzard": (("ventisca", "tormenta de nieve", "nevasca", "snowstorm", "snow storm"), "snow that the wind drives across, banks of white, and a place that fades"),
    "fog": (("niebla", "neblina", "bruma", "mist", "foggy"), "banks of fog between the things of the place, and lamps with a halo"),
    "petals": (("petalos", "petalos de cerezo", "cerezos en flor", "sakura", "cherry blossom", "blossom", "primavera", "spring"), "trees in blossom, petals that fall turning over, and a carpet of them"),
    "autumn": (("otono", "hojas de otono", "hojas", "fall", "autumn leaves", "leaves"), "trees of red and gold, leaves in the wind and on the floor"),
    "aurora": (("aurora boreal", "auroras", "northern lights"), "curtains of light that wave over a night of stars"),
    "rainbow": (("arcoiris", "arco iris", "despues de la lluvia"), "a rainbow that is drawn over the place, puddles and last drops that shine"),
    "flood": (("inundacion", "inundado", "crecida", "diluvio", "flooded"), "water that rises, reflects the place, wets everybody and carries things, under the rain"),
}


def kind_of(name: str) -> str:
    plain = lambda s: s.lower().strip().translate(str.maketrans("áéíóúüñ", "aeiouun")).replace("-", " ").replace("_", " ")
    for k, (others, _) in KINDS.items():
        if plain(name) in (k, *others):
            return k
    raise ValueError(f"no weather {name!r}: use {', '.join(f'{k} ({o[0]})' for k, (o, _) in KINDS.items())}")


def weather_light(kind: str, when: str | Light = "morning") -> Light:
    """The light of a moment of the day under a weather, for `scenery(name, light)` or `Place(light)`. The name of the moment does not change, so a place still knows whether it is night."""
    return _lights(kind_of(kind), moment(when))


# ----------------------------------------------------------------------------- movement
class _Fall(Anim):
    """From 0 to `far` in `trip` seconds, for ever."""

    def __init__(self, far: float, trip: float, phase: float = 0.0) -> None:
        super().__init__([])
        self.far, self.trip, self.phase = far, trip, phase

    def value(self, t: float) -> float:
        return self.far * ((t / self.trip + self.phase) % 1.0)


class _Turns(Anim):
    """Something that happens again and again, each time different: fn(number of the time, how far into it from 0 to 1, t)."""

    def __init__(self, trip: float, phase: float, fn: Callable[[int, float, float], float]) -> None:
        super().__init__([])
        self.trip, self.phase, self.fn = trip, phase, fn

    def value(self, t: float) -> float:
        n, u = divmod(t / self.trip + self.phase, 1.0)
        return self.fn(int(n), u, t)


class _Of(Anim):
    """Any function of the time."""

    def __init__(self, fn: Callable[[float], float], times: Sequence[float] = ()) -> None:
        super().__init__([Key(t, 0.0) for t in times])                          # its keys only say when it is worth measuring
        self.fn = fn

    def value(self, t: float) -> float:
        return self.fn(t)


def _shown(at: float | None, until: float | None, late: float = 0.0, dur: float = 1.2) -> Any:
    """Opacity of something that begins at `at` and ends at `until`; None: it was already there, it does not end."""
    k = ([] if at is None else [(0, 0), (max(0.001, at + late), 0), (at + late + dur, 1, "smooth")]) or [(0, 1)]
    if until is not None:
        k += [(max(k[-1][0] + 0.001, until), 1, "hold"), (max(k[-1][0], until) + dur, 0, "smooth")]
    return keys(*k) if len(k) > 1 else 1.0


def _fine(v: float) -> str:
    return f"{v:.1f}"


# ----------------------------------------------------------------------------- rain
DEPTHS = (("far", 210, (34, 66), 2.2, 1500, 0.52), ("mid", 105, (80, 140), 3.6, 2450, 0.68), ("near", 26, (170, 290), 5.6, 3700, 0.74))   # name, drops of a full screen at strength 1, length, width, px per second, opacity


def rain(id: str, *, strength: float = 0.6, wind: float = 0.16, w: float = W, h: float = H, color: str = RAIN, depths: Sequence[str] = ("far", "mid", "near"), at: float | None = None, until: float | None = None, gusts: float = 1.0, seed: int = 1, **kw: Any) -> Group:
    """Rain over (0, 0, w, h) in three depths, for ever. strength: 0.25 drizzle, 0.6 rain, 1 downpour. wind: px to the right for each px that it falls (negative: to the left; 0.16 a breeze, 0.5 a gale).
    at, until: seconds at which it begins and stops; the far one comes first. gusts: how much the wind swings, 0 = still."""
    if not 0 < strength <= 1.5:
        raise ValueError("strength goes from 0.1, a few drops, to 1.5")
    r, g = random.Random(seed), Group(id, clip=Path(f"{id}_c", d=f"M0 0H{w}V{h}H0Z"), **kw)
    pad = 60 + abs(math.tan(math.radians(1.7))) * h * gusts                     # the swing must not uncover a corner
    turn = -math.degrees(math.atan(wind))
    swing = Group(f"{id}_g", x=w / 2, y=h / 2, rotation=wiggle(0.4, 1.5 * gusts, seed=seed) if gusts else 0.0)
    for d, (name, many, long, thick, speed, op) in enumerate(DEPTHS):
        if name not in depths:
            continue
        layer = Group(f"{id}_{name}", x=-w / 2, y=-h / 2, opacity=_shown(at, until, 0.35 * d))
        for part in range(2):                                                  # two sheets that repeat at different times: nobody sees the seam
            tall = h + 2 * pad + long[1]
            side, trip = wind * tall, tall / (speed * (1 + 0.17 * part))
            x0, x1 = -pad - abs(side), w + pad + abs(side)
            n = max(3, round(many * strength ** 1.2 / 2 * (x1 - x0) / w * tall / h))
            drops = []
            for i in range(n):                                                 # one in each cell, not at random: rain is even
                x, y = x0 + (x1 - x0) * (i + r.random()) / n, tall * r.random()
                L, q = r.uniform(*long), thick * r.uniform(0.7, 1.15)
                drops.append(put(f"M0 {_fine(-L)}L{_fine(q / 2)} {_fine(-q)}Q{_fine(q / 2)} 0 0 0Q{_fine(-q / 2)} 0 {_fine(-q / 2)} {_fine(-q)}Z", x, y, turn))
            one = "".join(drops)
            fall = _Fall(tall, trip, part * 0.37)
            layer.add(Path(f"{id}_{name}{part}", d=one + put(one, -side, -tall), fill=color if d else mix(color, "#8fa3c4", 0.25), opacity=op * min(1.0, 0.75 + 0.3 * strength), x=_Fall(side, trip, part * 0.37), y=_Of(lambda t, f=fall: f.value(t) - pad)))
        swing.add(layer)
    g.add(swing)
    if strength > 0.72:                                                        # curtains of water that the wind carries
        lean, tilt = wind * h, h * math.hypot(1, wind) * 0.75
        for k in range(3):
            wide, trip = w * r.uniform(0.35, 0.6), r.uniform(2.6, 3.8)
            sign = 1 if wind >= 0 else -1
            run = w + 2 * wide + abs(lean)
            slide = _Fall(run, trip, k / 3)
            g.add(Path(f"{id}_v{k}", d=f"M{_fine(-wide / 2)} {_fine(-tilt)}H{_fine(wide / 2)}V{_fine(tilt)}H{_fine(-wide / 2)}Z", y=h / 2, rotation=turn, fill=Gradient(((0, color, 0), (0.5, color, 0.15 * strength), (1, color, 0)), angle=0),
                       x=_Of(lambda t, f=slide, sign=sign, run=run: w / 2 + sign * (f.value(t) - run / 2)), opacity=_shown(at, until, 0.8)))
    return g


CROWN = "M-15 1Q-17 -11 -31 -20Q-15 -17 -8 -7Q-9 -17 -13 -27Q-2 -19 0 -8Q3 -21 11 -31Q9 -17 8 -7Q17 -16 30 -17Q18 -10 15 1Q0 5 -15 1Z" + "".join(put(blob(r, r * 1.2, seed=i, n=5, wobble=0.08), x, y) for i, (x, y, r) in enumerate(((-39, -28, 3.2), (-17, -39, 3.6), (15, -43, 2.8), (38, -24, 3.0), (1, -30, 2.2))))
RIPPLE = "M-50 0A50 15 0 1 1 50 0A50 15 0 1 1 -50 0ZM-43.5 0A43.5 11.6 0 1 0 43.5 0A43.5 11.6 0 1 0 -43.5 0Z"


def splashes(id: str, floor: tuple[float, float] = (1380, 1900), *, n: int = 20, w: float = W, horizon: float | None = None, size: float = 1.0, color: str = "#eef5fc", ripples: bool = True, line: tuple[Point, Point] | None = None,
             spots: Sequence[Any] | None = None, seen: Callable[[Any, float], tuple[float, float, float]] | None = None, at: float | None = None, until: float | None = None, seed: int = 1, **kw: Any) -> Group:
    """Drops that burst where they land, with a ring that opens on the floor. floor: y of its far and near edges; they grow towards the viewer.
    line: along a surface instead (the roof of a car, an umbrella, a shoulder), without rings. spots, seen: places of your own and how each one is seen at t (x, y, size)."""
    r, g = random.Random(seed), Group(id, opacity=_shown(at, until, 0.5), **kw)
    far, near = floor
    eye = horizon if horizon is not None else far - (near - far) * 0.9
    if line:
        (ax, ay), (bx, by) = line
        seen, spots = lambda u, t: (ax + (bx - ax) * u, ay + (by - ay) * u, 0.55 * size), [(k + 0.5) / 24 for k in range(24)]
    elif spots is None:
        spots = [((i * 0.618034 + r.uniform(-0.04, 0.04)) % 1.0, r.random() ** 0.8) for i in range(max(12, n * 4))]
        seen = lambda s, t: (w * s[0], far + (near - far) * s[1], size * 1.15 * (far + (near - far) * s[1] - eye) / (near - eye))
    if not spots:
        return g
    for i in range(n):
        trip, phase, mine = r.uniform(0.5, 0.8), r.random(), [r.choice(spots) for _ in range(7)]
        where = lambda k, trip=trip, phase=phase, mine=mine: _Turns(trip, phase, lambda j, u, t: seen(mine[j % len(mine)], t)[k])
        kids = [Path(f"{id}_{i}c", d=CROWN, fill=color, scale_x=_Turns(trip, phase, lambda j, u, t: 0.55 + 1.0 * min(1.0, u / 0.42)), scale_y=_Turns(trip, phase, lambda j, u, t: round(math.sin(math.pi * min(1.0, 0.12 + u / 0.42)), 3) if u < 0.37 else 0.0), opacity=_Turns(trip, phase, lambda j, u, t: 0.9 if u < 0.37 else 0.0))]
        if ripples and not line:
            kids.insert(0, Path(f"{id}_{i}r", d=RIPPLE, rule="evenodd", fill=color, opacity=_Turns(trip, phase, lambda j, u, t: round(0.75 * (1 - u) ** 1.3, 3))).scale(_Turns(trip, phase, lambda j, u, t: round(0.12 + 1.05 * (1 - (1 - u) ** 2.2), 3))))
        g.add(Group(f"{id}_{i}", x=where(0), y=where(1), children=kids).scale(where(2)))
    return g


def glass_rain(id: str, w: float = W, h: float = H, *, n: int = 7, still: int = 90, color: str = "#eaf3fb", dark: str = "#4d6488", size: float = 1.0, seed: int = 1, **kw: Any) -> Group:
    """Rain on a window, from inside or on the lens: drops that hold, and others that run down in fits and starts and leave a trail. Over what is seen outside, inside (0, 0, w, h)."""
    r, g = random.Random(seed), Group(id, clip=Path(f"{id}_c", d=f"M0 0H{w}V{h}H0Z"), **kw)
    drop = lambda k, s: put(blob(k, k * 1.14, seed=s, n=6, wobble=0.07), 0, 0)
    body, shade, shine = [], [], []
    for i in range(still):
        k, x, y = size * (4 + 15 * r.random() ** 2.6), r.uniform(0, w), r.uniform(0, h)
        body.append(put(drop(k, i), x, y))
        shade.append(put(f"M{_fine(-k * .8)} {_fine(-k * .35)}Q{_fine(-k * .5)} {_fine(-k * 1.05)} {_fine(k * .2)} {_fine(-k * 1.02)}Q{_fine(-k * .35)} {_fine(-k * .7)} {_fine(-k * .8)} {_fine(-k * .35)}Z", x, y))
        shine.append(put(f"M{_fine(k * .74)} {_fine(k * .25)}Q{_fine(k * .5)} {_fine(k * .95)} {_fine(-k * .2)} {_fine(k * .92)}Q{_fine(k * .4)} {_fine(k * .62)} {_fine(k * .74)} {_fine(k * .25)}Z", x, y))
    g.add(Path(f"{id}_b", d="".join(body), fill=color, opacity=0.34), Path(f"{id}_d", d="".join(shade), fill=dark, opacity=0.5), Path(f"{id}_s", d="".join(shine), fill="#ffffff", opacity=0.85))
    for i in range(n):
        k, x, trip = size * r.uniform(15, 23), w * (i + r.uniform(0.2, 0.8)) / n, r.uniform(3.2, 5.6)
        phase, stops = r.random(), sorted(r.uniform(0.08, 0.92) for _ in range(4))

        def go(u: float, stops: list[float] = stops) -> float:
            """It waits until it weighs enough, and runs."""
            a = 0.0
            for j, s in enumerate((*stops, 1.0)):
                b = [*stops, 1.0][j - 1] if j else 0.0
                if u <= s:
                    v = (u - b) / max(1e-6, s - b)
                    return a + (s - a) * v ** 3.2
                a = s
            return 1.0

        way = lambda u, go=go: -80 + (h + 260) * go(u)
        tail = f"M0 0Q{_fine(k * .3)} 160 {_fine(k * .62)} 330L{_fine(-k * .62)} 330Q{_fine(-k * .3)} 160 0 0Z"
        g.add(Group(f"{id}_r{i}", x=_Turns(trip, phase, lambda j, u, t, x=x: x + 60 * math.sin(2.4 * j)), y=_Turns(trip, phase, lambda j, u, t, way=way: way(u)), children=[
            Path(f"{id}_r{i}t", y=-330, d=tail, fill=Gradient(((0, color, 0), (1, color, 0.42)))),
            Path(f"{id}_r{i}k", d="".join(put(blob(q, seed=j, n=5), r.uniform(-5, 5), -340 - j * r.uniform(34, 60)) for j, q in enumerate((5, 3.6, 4.4, 2.6))), fill=color, opacity=0.6),
            Path(f"{id}_r{i}b", d=f"M0 {_fine(-k * 1.5)}Q{_fine(k)} {_fine(-k * .5)} {_fine(k)} {_fine(k * .2)}A{_fine(k)} {_fine(k)} 0 0 1 {_fine(-k)} {_fine(k * .2)}Q{_fine(-k)} {_fine(-k * .5)} 0 {_fine(-k * 1.5)}Z", fill=mix(color, dark, 0.16), opacity=0.72),
            Path(f"{id}_r{i}d", d=f"M{_fine(-k * .8)} 0Q{_fine(-k * .7)} {_fine(-k * .7)} 0 {_fine(-k * 1.3)}Q{_fine(-k * .3)} {_fine(-k * .5)} {_fine(-k * .8)} 0Z", fill=dark, opacity=0.5),
            Path(f"{id}_r{i}s", d=f"M{_fine(k * .8)} {_fine(k * .2)}Q{_fine(k * .7)} {_fine(k * .95)} {_fine(-k * .15)} {_fine(k * 1.02)}Q{_fine(k * .45)} {_fine(k * .7)} {_fine(k * .8)} {_fine(k * .2)}Z", fill="#ffffff", opacity=0.95)]))
    return g


# ----------------------------------------------------------------------------- the storm
class Flash(Anim):
    """The light of the bolts at `strikes`: a blow, a blink, a second blow and a slow end. Never more than two blows in a second: more can hurt people with epilepsy."""

    SHAPE = ((0.0, 1.0), (0.034, 1.0), (0.067, 0.35), (0.1, 0.9), (0.134, 0.8), (0.25, 0.34), (0.45, 0.1), (0.75, 0.0))

    def __init__(self, strikes: Sequence[float], top: float = 1.0) -> None:
        times = sorted(float(s) for s in strikes)
        if any(b - a < 1.0 for a, b in pairwise(times)):
            raise ValueError("bolts need at least 1 s between them: a screen that blinks faster can hurt people with epilepsy")
        super().__init__([Key(s + a, 0.0) for s in times for a, _ in self.SHAPE])
        self.strikes, self.top = times, top

    def value(self, t: float) -> float:
        for s in self.strikes:
            u = t - s + 1e-6
            if 0 <= u < self.SHAPE[-1][0]:
                for (a, x), (b, y) in pairwise(self.SHAPE):
                    if u < b:
                        return self.top * (x + (y - x) * (u - a) / (b - a))
        return 0.0


def storm_clouds(id: str, *, w: float = W, y: float = 0.0, depth: float = 620, colors: tuple[str, str] = ("#66748f", "#46526f"), flash: Flash | None = None, lit: str = "#cfd8ff", wind: float = 14.0, rows: int = 3, more: float = 340, seed: int = 1, **kw: Any) -> Group:
    """A deck of heavy clouds that hangs from the top of the picture down to y + depth: each bank nearer, larger and darker, sliding with the wind (px per second). flash: they light up from inside with the bolts."""
    r, g = random.Random(seed), Group(id, y=y, **kw)
    for k in range(rows):
        u = k / max(1, rows - 1)
        low, base = depth * (1 - 0.62 * u), mix(colors[0], colors[1], u)
        R, x, lumps = 120 + 70 * u, -more - 260, []
        while x < w + more + 260:
            s = R * r.uniform(0.7, 1.25)
            lumps.append((x, low - s * r.uniform(0.75, 1.15), s))
            x += s * r.uniform(0.85, 1.2)
        ball = lambda x, y, s, j, dx=0.0, dy=0.0, z=1.0: put(blob(s * z, s * z * 0.8, seed=seed * 31 + j, n=11, wobble=0.05), x + dx, y + dy)
        roof = f"M{_fine(-more - 700)} -400H{_fine(w + more + 700)}V{_fine(low - R * 0.95)}H{_fine(-more - 700)}Z"
        whole = roof + "".join(ball(x, y0, s, j) for j, (x, y0, s) in enumerate(lumps))
        dark = "".join(ball(x, y0, s, j, 0.08 * s, -0.24 * s, 0.86) for j, (x, y0, s) in enumerate(lumps)) + roof.replace(_fine(low - R * 0.95), _fine(low - R * 1.2))
        kids: list[Element] = [Path(f"{id}_{k}a", d=whole, fill=base), Path(f"{id}_{k}b", d=dark, fill=mix(base, colors[1], 0.55) if k < rows - 1 else colour.shadow(base, 0.18))]
        if flash is not None:
            kids += [Path(f"{id}_{k}f", d=whole, fill=mix(lit, "#ffffff", 0.35 * (1 - u)), opacity=_Of(lambda t, u=u: flash.value(t) * (0.95 - 0.45 * u), [q.t for q in flash.keys])),
                     Path(f"{id}_{k}g", d=dark, fill=mix(lit, "#6a78ad", 0.3 + 0.4 * u), opacity=_Of(lambda t, u=u: flash.value(t) * (0.9 - 0.5 * u), [q.t for q in flash.keys]))]
        v, reach = wind * (0.5 + 0.9 * u), 200.0
        g.add(Group(f"{id}_{k}", x=_Of(lambda t, v=v, reach=reach: reach * math.sin(v * t / reach)) if wind else 0.0, children=kids))
    return g


def _bolt(r: random.Random, a: Point, b: Point, rough: float, wide: float) -> list[tuple[list[Point], float, float]]:
    """The channel of a bolt and its branches: (points, width at the start, width at the end)."""
    def channel(p: Point, q: Point, k: float) -> list[Point]:
        line, d = [p, q], math.dist(p, q)
        jump = d * k
        while d > 34:                                                          # the line breaks in half again and again, each time less
            new = [line[0]]
            for u, v in pairwise(line):
                n = math.dist(u, v) or 1.0
                s = r.uniform(0.35, 0.65)
                off = r.uniform(-1, 1) * jump
                new += [(u[0] + (v[0] - u[0]) * s - (v[1] - u[1]) / n * off, u[1] + (v[1] - u[1]) * s + (v[0] - u[0]) / n * off), v]
            line, d, jump = new, d / 2, jump * 0.53
        return line

    main = channel(a, b, rough)
    out = [(main, wide, wide * 0.42)]
    long = math.dist(a, b)
    way = math.atan2(b[1] - a[1], b[0] - a[0])
    for k in range(r.choice((4, 5, 5, 6))):
        i = int(len(main) * (0.1 + 0.72 * (k + r.random()) / 6))
        side = 1 if (k + r.randrange(2)) % 2 else -1
        ang, L = way + side * r.uniform(0.45, 0.95), long * r.uniform(0.14, 0.34) * (1.1 - i / len(main))
        tip = (main[i][0] + math.cos(ang) * L, main[i][1] + math.sin(ang) * L)
        twig = channel(main[i], tip, rough * 1.1)
        out.append((twig, wide * 0.44, 0.8))
        if L > long * 0.13:
            j = len(twig) // 2
            ang += side * r.uniform(-0.7, 0.5)
            out.append((channel(twig[j], (twig[j][0] + math.cos(ang) * L * 0.4, twig[j][1] + math.sin(ang) * L * 0.4), rough), wide * 0.24, 0.6))
    return out


def _ribbon(line: Sequence[Point], a: float, b: float, more: float = 1.0) -> str:
    """A broken line with body: sharp corners, wide at the start and thin at the end."""
    left, right, n = [], [], len(line) - 1
    for i, (x, y) in enumerate(line):
        p, q = line[max(0, i - 1)], line[min(n, i + 1)]
        d = math.dist(p, q) or 1.0
        half = (a + (b - a) * i / n) * more / 2
        nx, ny = -(q[1] - p[1]) / d * half, (q[0] - p[0]) / d * half
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    return "M" + "L".join(f"{_fine(x)} {_fine(y)}" for x, y in (*left, *right[::-1])) + "Z"


def lightning(id: str, at: float, *, top: Point = (620, -20), hit: Point = (520, 1150), color: str = "#9db4ff", core: str = "#fffdf0", width: float = 17, rough: float = 0.17, seed: int = 1, ground: bool = True, **kw: Any) -> Group:
    """A bolt from `top` to `hit` at the second `at`: a white channel that branches, its light in the air, and a second blow by the same way. `Flash` lights the rest of the picture on the same frames."""
    parts = _bolt(random.Random(seed * 7 + 3), top, hit, rough, width)
    body = lambda k, some=parts: "".join(_ribbon(line, a, b, k) for line, a, b in some)
    q = max(at, 0.0)
    life = lambda *v: Anim(([Key(0, 0)] if q > 0 else []) + [Key(q + t, o, e) for t, o, e in v])
    shown = life((0, 1, "hold"), (0.067, 0.45, "hold"), (0.1, 1, "hold"), (0.167, 0.85, "hold"), (0.42, 0, "in"))
    g = Group(id, children=[
        Path(f"{id}_h", d=body(4.5, parts[:1]), fill=color, blur=34, opacity=life((0, 0.95, "hold"), (0.067, 0.4, "hold"), (0.1, 0.95, "hold"), (0.6, 0, "out"))),
        Path(f"{id}_m", d=body(2.3), fill=mix(color, "#ffffff", 0.35), opacity=shown),
        Path(f"{id}_c", d=body(1.0), fill=core, opacity=shown)], **kw)
    if ground:
        g.add(glow(f"{id}_g", 330, mix(color, "#ffffff", 0.45), x=hit[0], y=hit[1], strength=0.9))
        g.children[-1].opacity, g.children[-1].scale_y = life((0, 1, "hold"), (0.067, 0.4, "hold"), (0.1, 1, "hold"), (0.7, 0, "out")), 0.4
    return g


# ----------------------------------------------------------------------------- the floor of a lit place
def _between(place: Place, a: Sequence[float], b: Sequence[float], skip: float = 0.02) -> bool:
    """Whether something that is seen stands between two points."""
    way = minus(b, a)
    for s in place.sheets:
        if not s.seen or s.move:
            continue
        for p, _ in s.body:
            n = normal(p)
            k = dot(n, way)
            if abs(k) < 1e-9:
                continue
            u = dot(n, minus(p[0], a)) / k
            if skip < u < 1 - skip and _inside(tuple(a[c] + way[c] * u for c in range(3)), p, n):
                return True
    return False


def open_floor(place: Place, n: int = 60, *, near: float = 2.2, far: float = 13.0, seed: int = 1) -> list[tuple[float, float]]:
    """Points (x, z) of the floor under the open sky that the camera sees: where rain lands."""
    r, out, sp = random.Random(seed), [], place.space
    eye = place.eye
    for i in range(n * 8):
        if len(out) >= n:
            break
        d = near + (far - near) * r.random() ** 1.5
        side = (r.random() * 1.16 - 0.58) * place.w / sp.f * d
        x, z = side * sp.c + d * sp.s, d * sp.c - side * sp.s
        if place.h * 1.03 > sp.point(x, 0, z)[1] and not _between(place, (x, 0.02, z), (x, 14, z), 0.004) and not _between(place, eye, (x, 0.03, z)):
            out.append((round(x, 3), round(z, 3)))
    return out


def _gaps(place: Place, n: int = 3) -> list[float]:
    """The columns of the picture where the most sky is seen, the best first."""
    k, tops = 27, [place.space.horizon] * 27
    for s in place.sheets:
        for p, _ in s.body if s.seen else ():
            if line := place.space.outline(p):
                x0, y0, x1, _y = bounds(line)
                for i in range(max(0, math.floor(x0 / place.w * k)), min(k, math.ceil(x1 / place.w * k))):
                    tops[i] = min(tops[i], max(0.0, y0))
    free = [min(tops[max(0, i - 1):i + 2]) for i in range(k)]
    out: list[int] = []
    for i in sorted(range(3, k - 3), key=lambda i: (-free[i], abs(i - k // 2))):
        if len(out) < n and all(abs(i - j) > 3 for j in out) and (not out or free[i] > 0.55 * free[out[0]]):
            out.append(i)
    return [place.w * (i + 0.5) / k for i in out]


def puddles(place: Place, n: int = 5, *, size: float = 1.0, seed: int = 1, color: str | None = None) -> list[tuple[float, float, float]]:
    """Water on the floor of a lit place, with the colour of its sky: (x, z, half width) of each one. Call it before `element`."""
    r, li, out = random.Random(seed), place.light, []
    wet = li.shaded("#a8937f")                                                 # a floor that drank water is darker, and gives back the sky
    sky = color or mix(wet, mix(li.sky[-1], "#ffffff", 0.1), 0.62)
    ring = lambda x, z, a, b, k, s: [(x + math.cos(q) * a * k * (1 + 0.2 * math.sin(2 * q + s) + 0.11 * math.sin(3 * q + 2 * s)), z + math.sin(q) * b * k * (1 + 0.24 * math.sin(2 * q + 2.2 * s) + 0.13 * math.sin(3 * q + s))) for q in (math.tau * i / 30 for i in range(30))]
    taken = [(float(f.x.value(0) if isinstance(f.x, Anim) else f.x), float(f.z.value(0) if isinstance(f.z, Anim) else f.z), 0.45) for f in place.figures]
    for x, z in open_floor(place, 60, near=2.7, far=8.5, seed=seed):
        if len(out) >= n:
            break
        a = size * r.uniform(0.42, 0.85) * (0.75 if len(out) else 1.2)
        if any(math.hypot(x - u, (z - v) * 1.4) < a + q for u, v, q in taken) or any(_between(place, (px, 0.02, pz), (px, 5, pz), 0.004) for px, pz in ring(x, z, a, a * 0.62, 1, 0)[::5]):
            continue
        s, flat = r.uniform(0, 6), lambda y, pts: [(px, y, pz) for px, pz in pts]
        b = a * 0.62
        place.add((flat(0.006, ring(x, z, a, b, 1.1, s)), Glow(mix(wet, li.lit("#cdb79c"), 0.45))), casts=False)
        place.add((flat(0.010, ring(x, z, a, b, 1.0, s)), Glow(sky)), marks=[(flat(0.010, ring(x - a * 0.1, z + b * 0.22, a * 0.72, b * 0.45, 1, s + 1)), Glow(mix(sky, "#ffffff", 0.2))), (flat(0.010, ring(x + a * 0.25, z - b * 0.5, a * 0.42, b * 0.13, 1, s)), Glow(mix(sky, li.sky[0], 0.3)))], casts=False)
        out.append((x, z, a))
        taken.append((x, z, a))
    return out


# ----------------------------------------------------------------------------- all together
@dataclass
class Weather:
    """A weather at a moment of the day. Make it with `weather(...)`."""

    kind: str
    light: Light
    strength: float
    wind: float
    strikes: tuple[float, ...] = ()
    seed: int = 1
    tornado: Any = None
    water: list[tuple[float, float, float]] = field(default_factory=list)          # the puddles of the last place
    indoors: bool = False                                                       # whether the last place was a room

    def __post_init__(self) -> None:
        self.flash = Flash(self.strikes)
        self._takes: list[tuple[Element, float, dict[str, Any]]] = []

    def take(self, el: Element, at: float, **kw: Any) -> Weather:
        """The tornado tears an element of yours off its place at `at` and swallows it; dur, turns, keep as in `Tornado.take`. Before `over` or `around`; do not add the element to the scene."""
        if self.kind != "tornado":
            raise ValueError(f"only a tornado takes things, not {self.kind!r}")
        self._takes.append((el, at, kw))
        return self

    @property
    def wet(self) -> bool:
        return self.kind in ("rain", "storm")

    # -- the two halves
    def behind(self, dur: float, id: str = "sky", *, horizon: float = 1165, w: float = W, h: float = H, base: float | None = None, gaps: Sequence[float] = ()) -> list[Element]:
        """What goes over the sky and behind everything else: clouds, bolts, the tornado, the sun. gaps: x where most sky is seen; the bolts fall there."""
        r, li = random.Random(self.seed), self.light
        out: list[Element] = []
        if self.wet or self.kind == "tornado":
            deep = {"rain": 0.32, "storm": 0.36, "tornado": 0.36}[self.kind] * horizon
            bolts: list[Element] = []
            for k, s in enumerate(t for t in self.flash.strikes if t < dur):
                x = w * (0.17, 0.85)[k % 2] if self.kind == "tornado" else gaps[k % len(gaps)] if gaps else w * (0.28 + 0.44 * ((k * 0.618 + 0.55 + r.uniform(-0.08, 0.08)) % 1))
                bolts.append(lightning(f"{id}_bolt{k}", s, top=(x + r.uniform(-0.1, 0.1) * w, deep * 0.42), hit=(x + r.uniform(-0.05, 0.05) * w, horizon + 40), width=w / 58, seed=self.seed + 5 * k))
            if self.kind == "tornado":
                from vectorframes.weather_dry import Tornado

                foot = horizon + 46 if base is None else base
                self.tornado = self.tornado or Tornado(f"{id}_tor", keys((0, w * 0.6), (max(dur, 0.1), w * 0.44, "linear")), foot, height=foot - deep * 0.62, foot=w * 0.032, top=w * 0.31, color=mix(li.cloud[1], li.sky[-1], 0.22), dust=li.lit("#c2a27c"), sun=-1 if li.sun[0] >= 0 else 1, seed=self.seed)
                for el, at, kw in self._takes:
                    self.tornado.take(el, at, **kw)
                self._takes = []
            deck = storm_clouds(f"{id}_deck", w=w, depth=deep, colors=li.cloud, flash=self.flash if self.strikes else None, wind=30 * self.wind if self.wind else 8, rows=3 if self.kind != "rain" else 2, seed=self.seed)
            if self.tornado is not None:                                       # it hangs from the deck: the last bank covers its top
                last = deck.children.pop()
                out += [deck, *bolts, self.tornado.element(dur), last]
                bolts = []
            else:
                out.append(deck)
            out += bolts
        elif self.kind == "sandstorm":
            from vectorframes.weather_dry import dust_wall

            out.append(dust_wall(f"{id}_wall", w=w, y=horizon + 10, height=0.62 * horizon, color=mix(li.sky[0], li.lit("#b0743f"), 0.35), light=mix(li.cloud[0], "#fff0d0", 0.2), wind=self.wind, seed=self.seed))
        elif self.kind == "heat" and li.name != "night":
            from vectorframes.weather_dry import sun

            low = li.name in ("dawn", "afternoon")
            out.append(sun(f"{id}_sun", x=w * (0.26 if li.sun[0] >= 0 else 0.74), y=horizon * (0.62 if low else 0.27), r=w * (0.15 if low else 0.12), color="#fff0c0" if low else "#fffbe4", halo=mix(li.sky[-1], "#fff0b4", 0.45), flare=False, seed=self.seed))
        return out

    def front(self, dur: float, id: str = "air", *, floor: tuple[float, float] = (1400, 1900), horizon: float | None = None, w: float = W, h: float = H, spots: Sequence[Any] | None = None, seen: Any = None) -> list[Element]:
        """What goes over everything else: rain and its drops on the floor, the light of the bolts, sand, hot air."""
        li, k, far = self.light, self.strength, horizon if horizon is not None else floor[0] - 200
        drop = li.lit(RAIN) if li.name != "night" else mix(RAIN, li.sky[-1], 0.45)
        if self.wet:
            out: list[Element] = []
            if k > 0.5:                                                        # the air is full of water: what is far fades
                out.append(Rect(f"{id}_mist", x=w / 2, y=far + 0.05 * h, w=w, h=0.5 * h, fill=Gradient(((0, li.haze, 0), (0.55, li.haze, 0.24 * k), (1, li.haze, 0)))))
            out += [splashes(f"{id}_drops", floor, n=round(12 + 14 * k), w=w, horizon=horizon, color=mix(drop, "#ffffff", 0.4), spots=spots, seen=seen, seed=self.seed), rain(f"{id}_rain", strength=k, wind=self.wind, w=w, h=h, color=drop, seed=self.seed)]
            if self.strikes:
                out.append(Rect(f"{id}_flash", x=w / 2, y=h / 2, w=w, h=h, fill="#dfe6ff", opacity=_Of(lambda t: 0.2 * self.flash.value(t), [q.t for q in self.flash.keys])))
            return out
        from vectorframes.weather_dry import heat_waves, sandstorm

        if self.kind == "heat":
            shine = mix(li.sky[-1], "#fff8e0", 0.55)
            return [heat_waves(f"{id}_waves", w=w, y=floor[0] + 0.45 * (floor[1] - floor[0]), h=0.34 * h, color=shine, strength=k / 0.7, seed=self.seed)]
        sand, pale = li.lit("#d6a468"), li.lit("#f6deb2")
        if self.kind == "sandstorm":
            return [sandstorm(f"{id}_sand", strength=k, wind=self.wind, w=w, h=h, floor=floor[0] - 90, color=mix(sand, li.haze, 0.4), light=pale, seed=self.seed)]
        out = [sandstorm(f"{id}_sand", strength=0.32 * k, wind=self.wind, w=w, h=h, floor=floor[0], color=mix(sand, li.haze, 0.5), light=pale, veil=False, seed=self.seed)]
        if self.strikes:
            out.append(Rect(f"{id}_flash", x=w / 2, y=h / 2, w=w, h=h, fill="#eef0e4", opacity=_Of(lambda t: 0.18 * self.flash.value(t), [q.t for q in self.flash.keys])))
        return out

    # -- a whole scene
    def around(self, dur: float, *things: Element, floor: float = 1400, horizon: float | None = None, id: str = "w", w: float = W, h: float = H) -> list[Element]:
        """The elements of a scene: a sky with this weather, your things, and the weather in front of them. floor: y at which the ground begins to be wet or to steam; horizon: where the sky ends, a little above."""
        line = floor - 90 if horizon is None else horizon
        sky = Place(self.light, width=round(w), height=round(h), horizon=line)
        sky.clouds = [CLOUDS[0 if self.light.sun[0] >= 0 else 1]] if self.kind == "heat" else []
        return [Group(f"{id}_sky", children=sky.sky(f"{id}s")), *self.behind(dur, f"{id}_b", horizon=line, w=w, h=h), *things, *self.front(dur, f"{id}_f", floor=(floor, h), horizon=line, w=w, h=h)]

    def over(self, place: Place, dur: float, camera: Camera | None = None, *, id: str = "place", water: int = 5, shadow_fps: float = 8) -> list[Element]:
        """A lit 3D place with this weather: the place, already built with `self.light` and with its characters standing, and everything around it. In a room, the weather stays outside its windows.
        water: how many puddles."""
        if place.light.key != self.light.key and not place.inside:
            raise ValueError(f"the place has the light of a clear day: build it with the light of the weather, scenery('...', w.light), where w = weather({self.kind!r}, ...)")
        cam, sp = camera or Camera(), place.space
        self.indoors = bool(place.inside)
        if place.inside:
            far = getattr(place, "deep", 4.6) + 0.35
            things = self.behind(dur, f"{id}_b", horizon=sp.horizon, w=place.w, h=place.h)
            if self.wet:                                                       # seen through a window it is smaller, and there is more of it
                things.append(rain(f"{id}_f_rain", strength=min(1.5, self.strength + 0.7), wind=self.wind, w=place.w / 0.6, h=place.h / 0.6, color=mix(RAIN, self.light.sky[-1], 0.15), depths=("far", "mid"), seed=self.seed).scale(0.6))
            else:
                things += [e for e in self.front(dur, f"{id}_f", floor=(sp.horizon, sp.horizon + 200), horizon=sp.horizon - 100, w=place.w, h=place.h) if "_flash" not in e.id]
            out = [place.element(id, dur, cam, shadow_fps=shadow_fps, within=[(far, things)])]
            if self.strikes:                                                   # the bolt also lights the room, less
                out.append(Rect(f"{id}_flash", x=place.w / 2, y=place.h / 2, w=place.w, h=place.h, fill="#dfe6ff", opacity=_Of(lambda t: 0.14 * self.flash.value(t), [q.t for q in self.flash.keys])))
            return out
        place.clouds = [CLOUDS[0 if self.light.sun[0] >= 0 else 1]] if self.kind == "heat" else []        # on the side without sun
        spots, seen = None, None
        if self.wet:
            self.water = puddles(place, water, seed=self.seed) if water else []
            spots = open_floor(place, 70, seed=self.seed + 1) + [(x + a * u, z + a * 0.4 * v) for x, z, a in self.water for u, v in ((0, 0), (-0.5, 0.3), (0.45, -0.3), (0.2, 0.5))] * 2

            def seen(s: tuple[float, float], t: float) -> tuple[float, float, float]:
                x, y, m = _Eye(sp, cam.at(t)).at(s[0], s[1])
                return round(x, 1), round(y, 1), round(m / 330, 3)

        far = 30.0                                                                 # metres at which the tornado walks
        behind = self.behind(dur, f"{id}_b", horizon=sp.horizon, w=place.w, h=place.h, base=sp.point(far * sp.s, 0, far * sp.c)[1], gaps=_gaps(place) if self.kind == "storm" else ())
        turning = _Of(lambda t: -math.tan(math.radians(cam.at(t)[3])) * sp.f) if isinstance(cam.turn, Anim) else 0.0
        n = 2 if self.kind == "tornado" else 0                                     # the tornado and the cloud before it stand between the mountains and what is near
        within = [(far * 0.86, [Group(f"{id}_t", x=turning, children=behind[-n:])])] if n else []
        behind = [Group(f"{id}_b", x=turning, children=behind[:-n] if n else behind)]
        floor = (sp.horizon + sp.f * sp.eye / 9, float(place.h))
        return [place.element(id, dur, cam, shadow_fps=shadow_fps, behind=behind, within=within), *self.front(dur, f"{id}_f", floor=floor, horizon=sp.horizon, w=place.w, h=place.h, spots=spots, seen=seen)]

    def sound(self, design: Any, start: float = 0.0, dur: float | None = None, *, gain: float = 1.0, indoors: bool | None = None) -> None:
        """Its sound in a `SoundDesign`, from `start` for `dur` seconds: rain, wind, thunder with each bolt, cicadas. indoors: heard through the walls; by itself when `over` had a room."""
        from vectorframes.weather_sound import place_sound

        place_sound(self, design, start, dur, gain, indoors)


NATURE = ("snow", "blizzard", "fog", "petals", "autumn", "aurora", "rainbow", "flood")
STRENGTH = {"rain": (0.6, 0.14), "storm": (1.0, 0.32), "tornado": (0.9, 0.9), "heat": (0.7, 0.0), "sandstorm": (0.62, 1.0)}      # by default: how strong, and the wind


def weather(kind: str, when: str | Light = "morning", *, strength: float | None = None, wind: float | None = None, strikes: Sequence[float] | None = None, tornado: Any = None, seed: int = 1, **own: Any) -> Weather:
    """A whole weather by its name in English or Spanish: rain (lluvia), storm (tormenta), tornado, heat (día caluroso), sandstorm (tormenta de arena), snow (nieve), blizzard (ventisca), fog (niebla), petals (pétalos), autumn (otoño), aurora, rainbow (arcoíris), flood (inundación), at a moment of the day (dawn, morning, noon, afternoon, night).
    strength: 0.25 light, 0.6 normal, 1 all of it. wind: negative blows to the left. strikes: seconds of the bolts inside the scene, 1 s apart at least; a storm without them has one at 1.2.
    tornado: a `Tornado` of your own, for instance one that takes things.
    own: what only one of them understands: gusts=(1.5,) for petals and autumn, level= (metres, a number or an `Anim`) and color= for a flood, at= for the second at which the rainbow is drawn, cover= (0 to 1) for the snow on things."""
    k = kind_of(kind)
    if k in NATURE:
        from vectorframes.weather_nature import nature

        return nature(k, weather_light(k, "night" if k == "aurora" and when == "morning" else when), strength, wind, seed, own)
    if own:
        raise TypeError(f"weather({k!r}) has no {', '.join(own)}")
    if k == "storm" and strikes is None:
        strikes = (1.2,)
    return Weather(k, weather_light(k, when), STRENGTH[k][0] if strength is None else strength, STRENGTH[k][1] if wind is None else wind, tuple(strikes or ()), seed, tornado)


__all__ = ["KINDS", "Flash", "Weather", "glass_rain", "kind_of", "lightning", "open_floor", "puddles", "rain", "splashes", "storm_clouds", "weather", "weather_light"]
