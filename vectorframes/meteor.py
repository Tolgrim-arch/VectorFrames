"""A meteorite: a ball of fire that crosses the sky and falls behind the horizon, on a point of the place or on a word of yours.

    rock = spectacle("meteor", "morning", at=2.0)                          # at: the second at which it hits
    town = scenery("quiet-street", rock.light).stand(ana, "street", tall=1.5)
    scene.add(*rock.over(town, s.duration, camera))
    spectacle("meteor", at=1.4, where=(0.5, 7.0))                          # it falls there, in metres, or on a spot of the place by its name
    spectacle("meteor", at=1.4).smash(word)                                # it breaks an element of yours: do not add it to the scene again
"""

from __future__ import annotations

import math
import random
from typing import Any

from vectorframes.blasts import FLAMES, _ball, _lumps, _soft, embers, explosion, smoke
from vectorframes.colour import mix
from vectorframes.elements import Element, Group, Outline, Path, Rect
from vectorframes.places import Camera, Glow, Light, Place, _Eye
from vectorframes.spectacle import Spectacle, _halo, rattle, shaken
from vectorframes.weather import _Of
from vectorframes.weather_dry import _smooth

TAU = math.tau
Point = tuple[float, float]


def burnt(day: Light, power: float = 1.0, lamps: float = 0.0) -> Light:
    """The light of a moment when the sky is on fire and full of smoke."""
    night = day.name == "night"
    to = lambda a, b, k: mix(a, b, k * power)
    sky = ("#4a2f49", "#93424a", "#e0673f", "#ffb35c") if not night else ("#1c1636", "#4c2344", "#a63c3f", "#f0803f")
    return day.but(key=to(day.key, "#e8a07c" if not night else "#b0748c", 0.85), blue=to(day.blue, "#8d5a78" if not night else "#54386e", 0.75), ember=to(day.ember, "#e0503a", 0.7), peach=to(day.peach, "#ffb48a", 0.6), veil=to(day.veil, "#7c3f63", 0.8), veiled=max(day.veiled, 0.2),
                   sky=tuple(sky), dabs=("#6b3a4c", "#a34a48", "#dd6d45", "#f8a257") if not night else ("#2c1d40", "#5a2a48", "#a24646", "#e07c44"), cloud=("#c98068", "#6e4454"), haze=to(day.haze, "#c0705c", 0.8), stars=0, lamps=max(day.lamps, lamps))


def fireball(id: str, r: float, angle: float, *, long: float = 6.0, seed: int = 1, colors: Any = FLAMES, rock: str = "#5a4550", **kw: Any) -> Group:
    """A stone on fire that flies towards `angle` (degrees, 0 to the right, 90 down), with its tail behind. Its middle is at (0, 0). r: px of the stone. long: length of the tail, in radii."""
    rnd = random.Random(seed)
    waves = [(rnd.uniform(0, TAU), rnd.uniform(0.8, 1.25)) for _ in range(8)]

    def tail(t: float, z: float, far: float) -> str:
        """The flame that surrounds the stone and streams behind it: along x, backwards."""
        up, down, n = [], [], 9
        for k in range(n + 1):
            u = k / n
            x = -r * (1.22 * z) + (far * r * (0.9 + 0.1 * math.sin(9 * t + seed)) + 1.22 * z * r) * u ** 1.25
            half = r * 1.32 * z * math.sin(math.pi * min(1.0, 0.16 + 0.55 * u + 0.29 * u * u)) ** 0.8 * (1 - 0.35 * u)
            half *= 0.0 if k == n else 1.0
            wob = r * 0.20 * u ** 0.8 * z
            p, q = waves[k % 8]
            up.append((x, -half + wob * math.sin(17 * q * t - 5.0 * u * 3 + p)))
            down.append((x, half + wob * math.sin(15 * q * t - 4.4 * u * 3 + p + 2)))
        return _soft([*up, *down[::-1]])

    kids: list[Element] = [_halo(f"{id}_halo", r * 5.2, colors[1], 0.62, 0.10, opacity=_Of(lambda t: 0.86 + 0.14 * math.sin(11 * t)))]
    for k, (z, far) in enumerate(((1.42, long), (1.16, long * 0.72), (0.95, long * 0.46), (0.76, long * 0.24))):
        kids.append(Path(f"{id}_t{k}", d=Outline(lambda t, z=z, far=far: tail(t, z, far)), fill=colors[k]))
    corner = [(TAU * i / 8 + rnd.uniform(-0.22, 0.22), r * rnd.uniform(0.74, 0.96)) for i in range(8)]
    edge = [(math.cos(a) * d, math.sin(a) * d) for a, d in corner]
    core = [(math.cos(a + 0.4) * d * q - 0.10 * r, math.sin(a + 0.4) * d * q + 0.08 * r) for (a, d), q in zip(corner[::2], (0.62, 0.30, 0.50, 0.22), strict=True)]
    face = lambda *pts: "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
    sides = [face(edge[2 * i], edge[(2 * i + 1) % 8], edge[(2 * i + 2) % 8], core[(i + 1) % 4], core[i]) for i in range(4)]
    crack = max(1.0, 0.045 * r)
    kids += [Group(f"{id}_stone", rotation=_Of(lambda t: 95 * t), children=[Path(f"{id}_s", d=face(*edge), fill=mix(rock, colors[1], 0.75), stroke=mix(rock, colors[1], 0.75), stroke_width=crack),
                                                                            *(Path(f"{id}_f{i}", d=d, fill=mix(rock, colors[0], k), stroke=colors[1], stroke_width=crack) for i, (d, k) in enumerate(zip(sides, (0.0, 0.22, 0.38, 0.12), strict=True))),
                                                                            Path(f"{id}_c", d=face(*core), fill=mix(rock, colors[0], 0.10), stroke=colors[1], stroke_width=crack)])]
    return Group(id, children=[Group(f"{id}_way", rotation=angle + 180, children=kids)], **kw)


class Meteor(Spectacle):
    """at: the second at which it hits. where: None, behind the horizon; (x, z) in metres, or the name of a spot of the place. size: 1 normal. side: -1 it comes from the left, 1 from the right.
    into: seconds that it is seen in the sky. shower: how many small ones fall around it."""

    kind = "meteor"
    at_by_default = 1.6

    def __init__(self, when: str | Light = "morning", *, at: float | None = None, where: Any = None, size: float = 1.0, side: int | None = None, into: float = 1.5, shower: int = 4, seed: int = 1) -> None:
        super().__init__(when, at=at, seed=seed)
        self.where, self.size, self.side, self.into, self.shower = where, size, side, into, shower
        self.later = burnt(self.when, lamps=0.35)
        self.word: Element | None = None
        self.near = where is not None

    def smash(self, el: Element, **how: Any) -> Meteor:
        """It falls on an element of yours, a word or a card, that breaks into pieces. how: as in `tricks.shatter`."""
        if el.x is None or callable(getattr(el.x, "value", None)):
            raise ValueError(f"{el.id!r} moves by itself: put it in a Group that stands still, Group('box', x=..., y=..., children=[...]), and give the group")
        self.word, self._how = el, how
        return self

    def change(self, t: float) -> float:
        u = t - self.at
        if u < 0:
            return 0.34 * _smooth(1 + u / max(0.1, self.into)) ** 2
        return 0.34 + 0.66 * _smooth(u / 0.12)

    def force(self, t: float) -> float:
        """How much the ground shakes: a little when it comes, a blow, and a long end."""
        u = t - self.at - (0.0 if self.near or self.word else 0.10)
        return 0.10 * _smooth(1 + u / 0.7) if u < 0 else 1.15 * math.exp(-1.5 * u) + 0.10 * math.exp(-0.3 * u)

    def view(self, cam: Camera, dur: float) -> Camera:
        return shaken(cam, self.force, self.seed, 0.075)

    def prepare(self, place: Place, dur: float) -> None:
        if isinstance(self.where, str):
            if self.where not in place.spots:
                raise ValueError(f"no spot {self.where!r} here; there are: {', '.join(place.spots) or 'none'}")
            self.where = place.spots[self.where][:2]
        rattle(place, lambda t: self.force(t - 0.05) if t > self.at else 0.0, seed=self.seed)
        if self.where is not None:
            x, z = self.where
            r = random.Random(self.seed)
            ring = lambda k, y, w: [(x + math.cos(TAU * i / 22) * k * w * r.uniform(0.86, 1.14), y, z + math.sin(TAU * i / 22) * k * w * r.uniform(0.86, 1.14)) for i in range(22)]
            R = 1.05 * self.size
            place.add((ring(R * 1.55, 0.008, 1), "#6d5560"), marks=[(ring(R * 1.15, 0.008, 1), "#43333f"), (ring(R * 0.7, 0.008, 1), Glow("#ff7a35")), (ring(R * 0.38, 0.008, 1), Glow("#ffd06a"))], born=self.at)
            glow = _Of(lambda t: 0.0 if t < self.at - 0.5 else 0.8 * _smooth((t - self.at + 0.5) / 0.5) if t < self.at else 1.0 * math.exp(-1.6 * (t - self.at)) + 0.34)
            place.lamp(x, 1.3 * self.size, z - 0.3, "#ff9a4a", reach=8.5 * self.size, power=1.0, always=True, level=glow, aim=(0, -0.7, 0.25))

    # -- where it is
    def _way(self) -> tuple[Point, Point]:
        """From the corner of the sky to the place where it hits, in px."""
        if self.word is not None:                                              # `front` takes the word to its own group: where it was is kept
            b = getattr(self, "_kept", None) or (float(self.word.x), float(self.word.y))
        elif self.where is not None and self.space is not None:
            b = self.space.point(self.where[0], 0.1, self.where[1])
        else:
            b = (min(max(self.gaps[0], 0.2 * self.w), 0.8 * self.w), self.horizon + 0.012 * self.h)
        side = self.side or (-1 if b[0] > self.w * 0.5 else 1)
        return (b[0] + side * self.w * 0.64, b[1] - self.h * 0.72), b

    def _at(self, t: float) -> tuple[float, float, float]:
        """x, y and size of the stone; it comes from far away, or goes far away if it falls behind the horizon."""
        (ax, ay), (bx, by) = self._way()
        u = max(0.0, min(1.0, 1 - (self.at - t) / self.into))
        k = u ** 1.3                                                          # it seems slow, and then it is here
        far = 0.55 + 0.75 * u if self.near or self.word is not None else 1.25 - 0.62 * k
        return ax + (bx - ax) * k, ay + (by - ay) * k - 0.05 * self.h * math.sin(math.pi * k), far

    def _flight(self, id: str, inside: bool) -> list[Element]:
        (ax, ay), (bx, by) = self._way()
        r0, rnd = self.w * 0.062 * self.size, random.Random(self.seed + 4)
        angle = math.degrees(math.atan2(by - ay, bx - ax))
        puffs = [(k / 26, rnd.uniform(-0.5, 0.5), rnd.uniform(0.7, 1.25), rnd.uniform(0, TAU), k % 3) for k in range(26)]

        def rows(t: float) -> list[tuple[int, float, float, float, float]]:
            """The smoke that it leaves in the sky: it opens, and the wind undoes it."""
            out = []
            for u, side, big, q, s in puffs:
                when = self.at - self.into + self.into * u ** (1 / 1.3) * 0.97
                age = t - when - 0.10
                if age <= 0:
                    continue
                x, y, far = self._at(when)
                size = r0 * far * big * (0.62 + 0.75 * (1 - math.exp(-1.6 * age))) * (1 - _smooth((age - 1.3 - u) / 2.0))
                out.append((s, x + side * r0 * far * (0.7 + 0.5 * age) + 8 * age, y + side * 0.6 * r0 * far - 14 * age, size, q + 0.3 * age))
            return out

        fly = Group(f"{id}_fly", x=_Of(lambda t: self._at(t)[0]), y=_Of(lambda t: self._at(t)[1]), opacity=_Of(lambda t: 1.0 if self.at - self.into <= t < self.at else 0.0), children=[fireball(f"{id}_ball", r0, angle, seed=self.seed)]).scale(_Of(lambda t: self._at(t)[2]))
        trail = Group(f"{id}_trail", children=_lumps(f"{id}_tr", rows, ("#7d5a5c", "#a87f74", "#d6ab92"), -1 if self.light.sun[0] >= 0 else 1), opacity=0.9)
        return [trail, *self._small(id, rnd, angle, r0), fly]

    def _small(self, id: str, rnd: random.Random, angle: float, r0: float) -> list[Element]:
        """The other stones: small, far, each one at its time."""
        out = []
        for k in range(self.shower):
            t0, trip = self.at - self.into * 0.9 + (self.into + 1.6) * (k + rnd.uniform(0.1, 0.9)) / max(1, self.shower), rnd.uniform(0.55, 0.9)
            x1 = self.w * (0.1 + 0.8 * ((k * 0.618 + 0.35) % 1.0))
            q = math.radians(angle + rnd.uniform(-4, 4))
            far = self.h * rnd.uniform(0.45, 0.62)
            y1 = self.horizon + 0.01 * self.h
            x, y = (lambda t, t0=t0, trip=trip, x1=x1, q=q, far=far: x1 - math.cos(q) * far * (1 - (t - t0) / trip)), (lambda t, t0=t0, trip=trip, y1=y1, q=q, far=far: y1 - math.sin(q) * far * (1 - (t - t0) / trip))
            out.append(Group(f"{id}_m{k}", x=_Of(x), y=_Of(y), opacity=_Of(lambda t, t0=t0, trip=trip: _smooth((t - t0) / 0.15) if t0 <= t < t0 + trip else 0.0), children=[fireball(f"{id}_m{k}b", r0 * rnd.uniform(0.16, 0.28), angle, long=9, seed=self.seed + k + 2)]))
        return out

    # -- the scene
    def back(self, dur: float, id: str, second: bool) -> list[Element]:
        flight = [] if self.near or self.word is not None else self._flight(id, False)
        if self.near or self.word is not None:
            return self._small(id, random.Random(self.seed + 4), math.degrees(math.atan2(self._way()[1][1] - self._way()[0][1], self._way()[1][0] - self._way()[0][0])), self.w * 0.062 * self.size)
        x, y = self._way()[1]
        k, sun = self.w / 1080, -1 if self.light.sun[0] >= 0 else 1
        R = 400 * 0.95 * self.size * k

        def dome(t: float) -> str:
            """The wave in the air: a thin half ring that opens over the horizon."""
            u = (t - self.at) / 0.9
            if not 0 < u < 1:
                return "M0 0"
            a = R * 0.5 + self.w * 1.5 * (1 - (1 - u) ** 2.2)
            b = a * (1 - 0.06 * (1 - u))
            return f"M{-a:.0f} 0A{a:.0f} {a * 0.86:.0f} 0 0 1 {a:.0f} 0L{b:.0f} 0A{b:.0f} {b * 0.86:.0f} 0 0 0 {-b:.0f} 0Z"

        glow = _halo(f"{id}_glow", self.w * 0.95, "#ffb45c", 0.95, 0.05, x=x, y=y, opacity=_Of(lambda t: 0.0 if t < self.at - 0.4 else 0.5 * _smooth((t - self.at + 0.4) / 0.4) if t < self.at else 0.55 + 0.45 * math.exp(-1.2 * (t - self.at))))
        return [glow, *flight, Path(f"{id}_dome", x=x, y=y, d=Outline(dome), fill="#fff0cf", opacity=_Of(lambda t: 0.55 * (1 - _smooth((t - self.at) / 0.9)))),
                smoke(f"{id}_col", h=self.horizon * 0.72, w=150 * k * self.size, wind=0.10, at=self.at + 0.25, tones=("#4a3746", "#7a5356", "#b87c62"), hot="#ff8a3a", speed=1.7, sun=sun, seed=self.seed, x=x, y=y),
                explosion(f"{id}_boom", self.at, size=0.95 * self.size * k, linger=1.7, tones=("#5a4048", "#85595a", "#c08466"), dust=("#8f6458", "#b98468", "#e0ae86"), streaks=13, ring=False, sun=sun, seed=self.seed, x=x, y=y)]

    def amid(self, place: Place, dur: float, id: str, second: bool) -> list[tuple[float, list[Element]]]:
        if self.where is None or self.word is not None:
            return []
        x, z = self.where
        px, py = self.space.point(x, 0, z)
        m = self.space.at(x, z)[2] / 330 * self.size
        sun = -1 if self.light.sun[0] >= 0 else 1
        far = _Eye(place.space, (0, 0, 0, 0, 1))._view((x, 0, z))[2]
        boom = Group(f"{id}_hit", x=px, y=py, children=[smoke(f"{id}_col", h=1500, w=210, wind=0.12, at=self.at + 0.3, hot="#ff8a3a", speed=1.5, sun=sun, seed=self.seed), explosion(f"{id}_boom", self.at, size=1.55, linger=1.4, streaks=14, sun=sun, seed=self.seed),
                                                         embers(f"{id}_em", w=500, h=1500, n=22, at=self.at + 0.2)]).scale(m)
        return [(far, [*self._flight(id, True), boom])]

    def front(self, dur: float, id: str) -> list[Element]:
        out: list[Element] = []
        w, h, k = self.w, self.h, self.w / 1080
        if self.word is not None:
            from vectorframes.tricks import shatter

            x, y = self._kept = self._way()[1]
            word, self.word.x, self.word.y = self.word, 0.0, 0.0
            out += [Group(f"{id}_word", x=x, y=y, children=[shatter(f"{id}_break", [word], at=self.at, **{"power": 1.5, "crack": 0.03, "seed": self.seed, **self._how})]), *self._flight(id, True),
                    explosion(f"{id}_boom", self.at, size=0.72 * self.size * k, air=True, streaks=12, linger=0.7, seed=self.seed, x=x, y=y)]
        flash = Rect(f"{id}_flash", x=w / 2, y=h / 2, w=w, h=h, fill="#fff4dc", opacity=_Of(lambda t: 0.0 if t < self.at else (0.5 if self.word is not None or (self.indoors and not self.near) else 0.80) * (1 - _smooth((t - self.at - 0.03) / 0.42))))
        if self.indoors and self.word is None and not self.near:               # it is outside, behind the glass
            return [flash]
        r = random.Random(self.seed + 6)
        late = self.at + (0.12 if self.near or self.word is not None else 0.42)   # the dust arrives after the light
        side = self.side or (-1 if self._where_px()[0] > w * 0.5 else 1)
        gust = [(r.random(), r.uniform(0.0, 1.0), r.uniform(0.6, 1.3), r.uniform(0, TAU), i % 2) for i in range(22)]

        def rows(t: float) -> list[tuple[int, float, float, float, float]]:
            out = []
            for a, b, big, q, s in gust:
                u = t - late - 0.35 * a
                if u <= 0:
                    continue
                cx = self._where_px()[0]
                way = 1 if b > 0.5 else -1
                x = cx + way * (0.1 + 1.1 * abs(2 * b - 1)) * w * (1 - math.exp(-2.4 * u))
                y = self.horizon + (h * 1.02 - self.horizon) * (0.10 + 0.95 * a) * (1 - math.exp(-3.2 * u))
                size = 235 * k * big * (0.35 + 0.9 * a) * (1 - math.exp(-3 * u)) * (1 - _smooth((u - 0.5) / 1.3))
                out.append((s, x, y - 40 * u, size, q + u))
            return out

        tone = (mix("#b08a70", self.later.haze, 0.35), mix("#cfa888", self.later.haze, 0.3), mix("#ecccaa", self.later.haze, 0.25))
        if self.word is None:
            out.append(Group(f"{id}_gust", children=[Path(f"{id}_g{s}", d=Outline(lambda t, s=s: "".join(_ball(x, y, z * (1.0 if s < 2 else 0.6), q) for i, x, y, z, q in rows(t) if i == s % 2) or "M0 0"), fill=tone[s], blur=26 * k, opacity=0.5) for s in range(3)]))
        out += [embers(f"{id}_ash", w=w * 1.1, h=h * 0.9, n=26, size=8 * k, at=self.at + 0.5, wind=0.10 * side, seed=self.seed, x=w / 2, y=h * 0.98),
                flash]
        return out

    def _where_px(self) -> Point:
        return self._way()[1]


__all__ = ["Meteor", "burnt", "fireball"]
