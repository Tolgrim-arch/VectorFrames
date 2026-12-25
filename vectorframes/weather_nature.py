"""More nature for `weather`: snow, blizzard, fog, petals, autumn, aurora, rainbow and flood. The same calls as the rain or the storm, over a lit place or a flat scene:

    white = weather("snow", "night")
    street = scenery("tokyo-street", white.light).stand(ana, "street", tall=1.5)
    scene.add(*white.over(street, s.duration, camera))                         # it also covers the place: roofs, trees, floor, footprints
    wind = weather("autumn", gusts=(1.5,)).take(word, at=1.5)                  # each one takes a word its own way

What changes in the place is in `seasons`; what falls, in `weather_snow` and `weather_leaves`; the lights of the sky, in `weather_sky`; the water, in `place_water` and `weather_flood`. Skill: vf-weather.
"""

from __future__ import annotations

import copy
import math
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from vectorframes import seasons
from vectorframes.animation import Anim, keys
from vectorframes.colour import mix
from vectorframes.elements import Element, Ellipse, Gradient, Group, Rect
from vectorframes.place_water import RIVER, _Level
from vectorframes.places import CLOUDS, Camera, Light, Place, _Eye
from vectorframes.weather import RAIN, H, W, Weather, _Of, _under, open_floor, puddles, rain, splashes, storm_clouds
from vectorframes.weather_dry import sandstorm
from vectorframes.weather_flood import dropped, tide
from vectorframes.weather_leaves import blown, flurry
from vectorframes.weather_sky import aurora, glitter, rainbow
from vectorframes.weather_snow import FLAKE, mist, snow

METRE = 330.0                                                                  # px of a metre in a flat scene
STRENGTH = {"snow": (0.6, 0.08), "blizzard": (1.2, 1.5), "fog": (0.8, 1.0), "petals": (0.6, 0.35), "autumn": (0.6, 0.45), "aurora": (1.0, 0.0), "rainbow": (0.8, 0.0), "flood": (0.45, 0.14)}
OWN = {"fog": (), "snow": ("cover",), "blizzard": ("cover",), "petals": ("gusts", "bloom"), "autumn": ("gusts",), "aurora": (), "rainbow": ("at",), "flood": ("level", "color", "murky")}      # what else each one is told


def nature_light(kind: str, li: Light) -> Light:
    night, low = li.name == "night", li.name in ("dawn", "afternoon")
    if kind == "snow":
        new = _under(li, 0.5 if low else 0.8, "#e6edfa", "#a8bbe4", ("#93a7c6", "#b7c6dc", "#dde5ef"), ("#e4ebf5", "#b3c1da"), "#c9d5e6", lamps=0.45, edge=0.35 if low else 0.1, cover=0.5)
        return new.but(key="#a5b2e2", blue="#6673bb", sky=("#262f5c", "#3d4980", "#6270a8"), dabs=("#2a3363", "#3b467c", "#5a689f"), cloud=("#5a68a8", "#434f8c"), haze="#5e6ba4", aired=0.1, lamps=0.7) if night else new
    if kind == "blizzard":
        new = _under(li, 0.88, "#ccd7ea", "#a3b2d2", ("#8b9bb8", "#a9b7cd", "#c6d1e0"), ("#bccadd", "#93a3c0"), "#c0cddf", lamps=0.35, cover=0.8)
        return new.but(key="#98a5d4", haze="#6f7cb0", sky=("#333d6a", "#4c588e", "#6b78ae"), dabs=("#38426f", "#4c588e", "#6572a8"), cloud=("#6673ac", "#4c5892"), lamps=1.0) if night else new
    if kind == "fog":
        new = _under(li, 0.45 if low else 0.7, "#d5dce2", "#a9b5c6", ("#a3b1bf", "#b9c5cf", "#ced7dc"), ("#c5d0d8", "#a9b7c3"), "#c4ced6", lamps=0.9, veiled=0.1, cover=0.6)
        return new.but(haze="#6a78a6", sky=("#38436f", "#505d8e", "#6a78a6"), dabs=("#3c4774", "#4c5888", "#6270a0"), lamps=1.0) if night else new
    if kind == "petals":                                                       # the light of the hour is right as it is: any place built with it will do
        return li
    if kind == "autumn":
        return li.but(haze=mix(li.haze, "#e8c79a", 0.12 if night else 0.3), sky=tuple(mix(c, "#f0d9b0", 0.0 if night else 0.14) for c in li.sky)) if not night else li
    if kind == "aurora":
        if not night:
            raise ValueError("an aurora is only seen at night: weather('aurora', 'night')")
        return li.but(key="#86b8cf", blue="#4c63a8", ember="#6fa6b8", peach="#8fd3c4", veil="#22386e", sky=("#101b46", "#1d3a68", "#2f6a80"), dabs=("#15224f", "#1c3560", "#2a5a76"), haze="#33617f", stars=130)
    if kind == "rainbow":
        if night:
            raise ValueError("a rainbow needs the sun: dawn, morning, noon or afternoon")
        return li.but(sky=tuple(mix(c, "#7f9fbe", 0.3) for c in li.sky), dabs=tuple(mix(c, "#8aa8c4", 0.3) for c in li.dabs), key=mix(li.key, "#fff0c4", 0.35), haze=mix(li.haze, "#c9d8e0", 0.3))
    return _under(li, 0.8, "#c3cedd", "#a3b3c9", ("#7c8da8", "#9cadc2", "#c0ccd8"), ("#aab8ca", "#8697b0"), "#a7b6c8", lamps=0.55, cover=0.7)


def swallowed(el: Element, at: float, *, dur: float = 1.6, color: str = "#d9e1e9", back: float | None = None) -> Group:
    """Fog closes over an element and it is no longer there. back: the second at which it comes out again. Do not add it to the scene."""
    if el.x is None or isinstance(el.x, Anim) or isinstance(el.y, Anim):
        raise ValueError(f"{el.id!r} moves by itself: put it in a Group that stands still, Group('box', x=..., y=..., children=[...]), and give the group")
    x0, y0, x1, y1 = el._outer_box() or (el.x - 200, el.y - 80, el.x + 200, el.y + 80)
    start, end = max(0.001, at), max(0.001, at) + dur
    there = [(0, 1), (start + dur * 0.35, 1), (start + dur * 0.8, 0, "smooth")] + ([(back + dur * 0.2, 0), (back + dur * 0.75, 1, "smooth")] if back is not None else [])
    thick = [(0, 0), (start, 0), (start + dur * 0.55, 1, "smooth"), *(((end + dur * 0.7, 0.0, "smooth"),) if back is None else ((back + dur * 0.4, 1), (back + dur * 1.3, 0, "smooth")))]
    g = Group(f"{el.id}_fog", children=[Group(f"{el.id}_gone", children=[copy.deepcopy(el)], opacity=keys(*there))])
    n = max(4, round((x1 - x0) / 120))
    for i in range(n):
        u = (i + 0.5) / n
        g.add(Ellipse(f"{el.id}_f{i}", x=_Of(lambda t, u=u, i=i: x0 + (x1 - x0) * u + 46 * math.sin(0.7 * t + 2.1 * i) - 60 + 40 * (t - at)), y=y0 + (y1 - y0) * (0.5 + 0.3 * math.sin(3.1 * i)), rx=(x1 - x0) / n * 1.7 + 80, ry=(y1 - y0) * 0.75 + 50,
                      fill=Gradient(((0, color, 0.95), (0.5, color, 0.66), (1, color, 0)), radial=True), opacity=keys(*thick)))
    return g


@dataclass
class Nature(Weather):
    """A weather of this file. Make it with `weather(...)`."""

    own: dict[str, Any] = field(default_factory=dict)
    _hits: dict[float, float] = field(default_factory=dict)

    def take(self, el: Element, at: float, **kw: Any) -> Nature:
        """It takes an element of yours at `at`: snow, a blizzard, petals and leaves blow it away; fog closes over it (back=: it comes out again); in a flood it falls into the water and floats. Before `over` or `around`; do not add it to the scene."""
        if self.kind in ("aurora", "rainbow"):
            raise ValueError(f"the {self.kind} is only light and takes nothing: use snow, blizzard, fog, petals, autumn, flood or tornado")
        self._takes.append((el, at, kw))
        return self

    @property
    def wet(self) -> bool:
        return self.kind == "flood"

    # -- small helps
    def _gusts(self) -> tuple[float, ...]:
        own = self.own.get("gusts")
        return tuple(own if own is not None else (at for _, at, _ in self._takes))

    def _taken(self, w: float, surface: Any = None, color: str = RIVER) -> list[Element]:
        """What it takes, already in movement."""
        li, out = self.light, []
        for el, at, kw in self._takes:
            if self.kind == "flood":
                out.append(dropped(el, at, surface, **{"color": color, **kw}))
                self._hits[at] = out[-1].hit                                    # when it touches the water, for the splash
            elif self.kind == "fog":
                out.append(swallowed(el, at, **{"color": mix(li.haze, "#ffffff", 0.35 if li.name != "night" else 0.12), **kw}))
            else:
                out.append(blown(el, at, **{"wind": self.wind or 1, "kind": {"petals": "cherry", "autumn": "autumn"}.get(self.kind), "tint": li.lit, "w": w, "seed": self.seed, **kw}))
        return out

    def moments(self) -> list[tuple[float, float]]:
        """For each thing that it takes, the second at which it goes and the one at which it lands."""
        return [(at, self._hits.get(at, at + 0.6)) for _, at, _ in self._takes]

    def level(self, dur: float) -> Any:
        """The water of a flood in metres: its own, or one that rises to 55 cm."""
        own = self.own.get("level")
        return own if own is not None else keys((0, 0.04), (max(0.1, dur * 0.72), 0.55, "smooth"))

    # -- the two halves
    def behind(self, dur: float, id: str = "sky", *, horizon: float = 1165, w: float = W, h: float = H, base: float | None = None, gaps: Sequence[float] = ()) -> list[Element]:
        """What goes over the sky and behind everything else."""
        li, k, kind = self.light, self.strength, self.kind
        if kind in ("snow", "flood", "blizzard"):
            out: list[Element] = [storm_clouds(f"{id}_deck", w=w, depth=horizon * (0.24 if kind == "snow" else 0.34), colors=li.cloud, wind=7 if kind == "snow" else 20 * (1 if self.wind >= 0 else -1), rows=2, seed=self.seed)]
            if kind != "flood":
                out.append(snow(f"{id}_far", strength=min(2.0, k * 1.1), wind=self.wind, w=w, h=h, depths=("far",), color=self._white(), seed=self.seed + 5))
            return out
        if kind == "aurora":
            return [aurora(f"{id}_lights", y=horizon * 0.66, h=horizon * 0.56, w=w, strength=k, seed=self.seed)]
        if kind == "rainbow":
            x = gaps[0] if gaps else w * 0.5
            return [rainbow(f"{id}_bow", x=w * 0.5 + (x - w * 0.5) * 0.45, y=horizon - 40, r=w * 0.62, wide=w * 0.125, at=self.own.get("at"), strength=k, foot=horizon * 0.3)]
        if kind == "fog":
            return [mist(f"{id}_low", y=horizon - 60, h=0.62 * h, w=w, color=mix(li.haze, "#ffffff", 0.12), strength=k, wind=10 * self.wind, seed=self.seed + 9)]
        return []

    def _white(self) -> str:
        return mix(FLAKE, self.light.sky[-1], 0.32) if self.light.name == "night" else FLAKE

    def front(self, dur: float, id: str = "air", *, floor: tuple[float, float] = (1400, 1900), horizon: float | None = None, w: float = W, h: float = H, spots: Sequence[Any] | None = None, seen: Any = None, surface: Any = None, near: float = 1.0) -> list[Element]:
        """What goes over everything else. surface: y of the water, for what falls into it."""
        li, k, kind, far = self.light, self.strength, self.kind, horizon if horizon is not None else floor[0] - 200
        veil = lambda op: Rect(f"{id}_veil", x=w / 2, y=far + 0.04 * h, w=w, h=0.5 * h, fill=Gradient(((0, li.haze, 0), (0.55, li.haze, op), (1, li.haze, 0))))
        if kind == "snow":
            return [*([veil(0.2 * k)] if k > 0.4 else []), *self._taken(w), snow(f"{id}_snow", strength=k, wind=self.wind, w=w, h=h, color=self._white(), seed=self.seed)]
        if kind == "blizzard":
            pale = mix(li.haze, "#ffffff", 0.5 if li.name != "night" else 0.2)
            return [sandstorm(f"{id}_gale", strength=min(0.95, 0.55 * k), wind=1.15 * (1 if self.wind >= 0 else -1), w=w, h=h, floor=floor[0] - 60, color=mix(li.haze, "#ffffff", 0.18 if li.name != "night" else 0.04), light=pale, seed=self.seed), *self._taken(w),
                    snow(f"{id}_snow", strength=min(2.0, k), wind=self.wind, w=w, h=h, color=self._white(), seed=self.seed)]
        if kind == "fog":
            pale = mix(li.haze, "#ffffff", 0.3 if li.name != "night" else 0.1)
            return [mist(f"{id}_near", y=floor[1] - 0.06 * h, h=0.5 * h, w=w, color=pale, strength=0.8 * k * near, wind=46 * self.wind, seed=self.seed), *self._taken(w)]
        if kind in ("petals", "autumn"):
            return [*self._taken(w), flurry(f"{id}_leaves", kind="cherry" if kind == "petals" else "autumn", strength=k * (1.5 if kind == "petals" else 1.0), wind=self.wind, gusts=self._gusts(), w=w, h=h, tint=li.lit, seed=self.seed)]
        if kind == "aurora":
            return [glitter(f"{id}_glint", n=9, w=w, y=(far * 0.1, far * 0.8), color="#e6fff4", size=(6, 13), seed=self.seed)]
        if kind == "rainbow":
            return [glitter(f"{id}_glint", n=13, w=w, y=(far - 120, floor[1] - 60), seed=self.seed)]
        drop = li.lit(RAIN) if li.name != "night" else mix(RAIN, li.sky[-1], 0.45)
        out = [veil(0.2)]
        if k > 0.02:
            out.append(rain(f"{id}_rain", strength=k, wind=self.wind, w=w, h=h, color=drop, seed=self.seed))
            if spots or spots is None:
                out.insert(1, splashes(f"{id}_drops", floor, n=round(8 + 12 * k), w=w, horizon=horizon, color=mix(drop, "#ffffff", 0.4), spots=spots, seen=seen, seed=self.seed))
        return [*out, *self._taken(w, surface, self._water())]

    def _water(self) -> str:
        return self.light.lit(self.own.get("color", RIVER))

    # -- a whole scene
    def around(self, dur: float, *things: Element, floor: float = 1400, horizon: float | None = None, id: str = "w", w: float = W, h: float = H) -> list[Element]:
        """The elements of a flat scene: a sky, your things, and the weather in front of them. floor: y of the ground at the feet of your things, where a flood begins; its `level` is in metres of 330 px."""
        line = floor - 90 if horizon is None else horizon
        sky = Place(self.light, width=round(w), height=round(h), horizon=line)
        sky.clouds = [] if self.kind in ("snow", "blizzard", "fog", "aurora", "flood") else CLOUDS
        back = [Group(f"{id}_sky", children=sky.sky(f"{id}s")), *self.behind(dur, f"{id}_b", horizon=line, w=w, h=h)]
        if self.kind != "flood":
            return [*back, *things, *self.front(dur, f"{id}_f", floor=(floor, h), horizon=line, w=w, h=h)]
        level, c = self.level(dur), self._water()
        top = _Of(lambda t: floor + 26 - METRE * (level.value(t) if isinstance(level, Anim) else level), [k.t for k in level.keys] if isinstance(level, Anim) else ())
        rear = _Of(lambda t: top.value(t) - 34)
        return [*back, tide(f"{id}_rear", rear, w=w, h=h, color=mix(c, self.light.haze, 0.3), rows=1, clear=0.0, seed=self.seed + 2), *things, *self.front(dur, f"{id}_f", floor=(floor, h), horizon=line, w=w, h=h, surface=lambda t: top.value(t) + 18, spots=()), tide(f"{id}_water", top, w=w, h=h, color=c, seed=self.seed)]

    def _dress(self, place: Place, dur: float) -> None:
        """What it does to the place itself."""
        kind, k = self.kind, self.own.get("cover", 1.0)
        if kind in ("snow", "blizzard") and not place.inside:
            if k:
                seasons.snowed(place, k, seed=self.seed)
            if kind == "blizzard":
                seasons.misted(place, 0.8)
        elif kind == "fog" and not place.inside:
            seasons.misted(place, self.strength)
        elif kind == "petals" and not place.inside:
            if self.own.get("bloom", True):
                seasons.bloom(place)
            seasons.fallen(place, "petals", round(230 * self.strength ** 0.7), seed=self.seed)
        elif kind == "autumn":
            seasons.autumn(place)
            if not place.inside:
                seasons.fallen(place, "leaves", round(170 * self.strength ** 0.7), seed=self.seed)
        elif kind == "rainbow" and not place.inside:
            self.water = puddles(place, 5, seed=self.seed)
        elif kind == "flood" and place.water is None:
            place.flood(self.level(dur), self.own.get("color", RIVER), murky=self.own.get("murky", 1.0), rain=0.0 if place.inside else min(0.8, self.strength))

    def over(self, place: Place, dur: float, camera: Camera | None = None, *, id: str = "place", water: int = 5, shadow_fps: float = 8) -> list[Element]:
        """A lit 3D place with this weather, already built with `self.light` and with its characters standing. In a room it stays outside its windows; the water of a flood comes in."""
        if place.light.key != self.light.key and not place.inside:
            raise ValueError(f"the place has the light of a clear day: build it with the light of the weather, scenery('...', w.light), where w = weather({self.kind!r}, ...)")
        cam, sp, kind = camera or Camera(), place.space, self.kind
        self.indoors = bool(place.inside)
        self._dress(place, dur)
        size = {"w": place.w, "h": place.h}
        eye = lambda t: _Eye(sp, cam.at(t))
        up = _Level(place, 0.0, 3.4, 0.0)
        surface = (lambda t: eye(t).point(3.4 * sp.s, up.value(t), 3.4 * sp.c)[1]) if kind == "flood" else None
        if place.inside:
            far = getattr(place, "deep", 4.6) + 0.35
            things = self.behind(dur, f"{id}_b", horizon=sp.horizon, **size)
            mine, self._takes = self._takes, []
            things += self.front(dur, f"{id}_o", floor=(sp.horizon, sp.horizon + 200), horizon=sp.horizon - 100, spots=(), **size)
            self._takes = mine
            return [place.element(id, dur, cam, shadow_fps=shadow_fps, within=[(far, things)]), *self._taken(place.w, surface, self._water())]
        place.clouds = [] if kind in ("snow", "blizzard", "fog", "aurora", "flood") else CLOUDS[:1] if kind == "rainbow" else place.clouds
        behind = self.behind(dur, f"{id}_b", horizon=sp.horizon, gaps=(), **size)
        turning = _Of(lambda t: -math.tan(math.radians(cam.at(t)[3])) * sp.f) if isinstance(cam.turn, Anim) else 0.0
        within: list[tuple[Any, ...]] = []
        if kind == "fog":                                                      # banks of fog at three distances: what is built stands between them
            for i, (d, op, tall) in enumerate(((19.0, 1.15, 7.0), (9.0, 0.95, 3.6), (5.6, 0.7, 2.2))):
                y, high = sp.horizon + sp.f * sp.eye / d, max(420.0, sp.f * tall / d * 2)
                within.append((d, [Group(f"{id}_k{i}", x=turning, children=[mist(f"{id}_m{i}", y=y - high * 0.16, h=high, w=place.w, color=mix(self.light.haze, "#ffffff", 0.08 + 0.1 * i), strength=op * self.strength / 0.8, wind=(12 + 12 * i) * self.wind, seed=self.seed + i)])], True))
        spots, seen = None, None
        if kind == "flood":
            spots = open_floor(place, 60, seed=self.seed + 1)

            def seen(s: tuple[float, float], t: float) -> tuple[float, float, float]:
                x, y, m = eye(t).at(s[0], s[1], place.water.at(t))
                return round(x, 1), round(y, 1), round(m / METRE, 3)

        floor = (sp.horizon + sp.f * sp.eye / 9, float(place.h))
        return [place.element(id, dur, cam, shadow_fps=shadow_fps, behind=[Group(f"{id}_b", x=turning, children=behind)] if behind else (), within=within), *self.front(dur, f"{id}_f", floor=floor, horizon=sp.horizon, spots=spots, seen=seen, surface=surface, near=0.6, **size)]

    def sound(self, design: Any, start: float = 0.0, dur: float | None = None, *, gain: float = 1.0, indoors: bool | None = None) -> None:
        """Its sound in a `SoundDesign`: the hush of the snow, the howl of a blizzard, dry leaves, water that rises and what falls into it."""
        from vectorframes.weather_nature_sound import nature_sound

        nature_sound(self, design, start, dur, gain, indoors)


def nature(kind: str, light: Light, strength: float | None, wind: float | None, seed: int, own: dict[str, Any]) -> Nature:
    wrong = [k for k in own if k not in OWN[kind]]
    if wrong:
        raise TypeError(f"weather({kind!r}) has no {', '.join(wrong)}. It takes when, strength, wind, seed{''.join(', ' + k for k in OWN[kind])}")
    a, b = STRENGTH[kind]
    return Nature(kind, light, a if strength is None else strength, b if wind is None else wind, (), seed, None, own=own)


__all__ = ["Nature", "nature_light", "swallowed"]
