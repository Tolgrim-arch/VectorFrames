"""A tsunami: a wall of water that grows on the horizon, runs through a place and covers the picture, or leaves it flooded.

    sea = spectacle("tsunami", "morning", at=2.4)                          # at: the second at which it reaches the place
    street = scenery("quiet-street", sea.light).stand(ana, "street", tall=1.5)
    scene.add(*sea.over(street, s.duration, camera))
    sea.covered                                                            # the second at which there is only water: cut there, and the next scene comes out of it

`swallow=False`: it goes by, and the water stays at `depth` metres with everything floating on it. `breaks=False`: it only comes, a threat for the whole scene.
"""

from __future__ import annotations

import functools
import math
import random
from collections.abc import Callable
from typing import Any

from vectorframes.animation import _noise1
from vectorframes.blasts import _ball, _lumps, _soft
from vectorframes.colour import mix
from vectorframes.elements import Element, Gradient, Group, Outline, Path, Rect
from vectorframes.places import Camera, Light, Place, _Eye
from vectorframes.spectacle import Spectacle, shaken
from vectorframes.weather import _Of, _under
from vectorframes.weather_dry import _smooth

TAU = math.tau
SEA = ("#0f4359", "#1c6f80", "#3aa39f", "#8fd6c3", "#f3fbf6")                  # from its foot to the light that crosses its lip, and foam
AWAY = (22.0, 13.0, 8.0, 5.0, 3.1)                                             # metres at which its front is seen when it runs through a place


def wall(id: str, w: float, y: float, tall: Callable[[float], float], *, tones: Any = SEA, shadow: str = "#2f6f86", foam: float = 0.085, side: int = 1, slices: int = 2, seed: int = 1) -> list[Element]:
    """A wall of water across the picture: y is its foot, tall(t) its height in px. Its lip has foam that hangs in claws, its body has the lines of the water that it swallows, its foot boils."""
    r = random.Random(seed * 17 + 5)
    x0, x1, n = -0.12 * w, 1.12 * w, 30
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    size = lambda t: foam * min(tall(t), 1.05 * w)

    def crest(x: float, t: float) -> float:
        """How high it is at x, in parts of its height: it is a hill with waves in it, and it moves."""
        u = x / w
        more = 1 + min(2.2, 0.10 * w / max(1.0, tall(t)))                      # a low wave is not a ruler: its hills are as tall as those of a high one
        return 0.90 + 0.10 * math.cos(1.9 * (u - 0.5 + 0.06 * math.sin(0.5 * t))) + 0.055 * more * _noise1(4.2 * u + 0.55 * t * side, seed) + 0.022 * more * _noise1(11 * u - 0.9 * t * side, seed + 4)

    def band(t: float, a: float, b: float, rough: float, s: int) -> str:
        """What is between two depths under its lip, in parts of its height."""
        k = tall(t)
        if k < 2:
            return "M0 0"
        top = [(x, y - k * (crest(x, t) - a - (rough * _noise1(7 * x / w + 0.8 * t, seed + s) if a else 0))) for x in xs]
        low = [(x, y - k * (crest(x, t) - b - rough * _noise1(6 * x / w + 0.6 * t, seed + s + 1))) for x in xs] if b < 0.99 else [(x1, y + min(0.04 * w, 0.3 * k)), (x0, y + min(0.04 * w, 0.3 * k))][::-1]
        return "M" + "L".join(f"{px:.0f} {min(py, y + 0.04 * w):.0f}" for px, py in [*top, *low[::-1]]) + "Z"

    lines = [(x0 + (x1 - x0) * (i + r.uniform(0.1, 0.9)) / 22, r.uniform(0.0, 0.35), r.uniform(0.55, 0.93), r.uniform(0.5, 1.4), r.uniform(0, TAU), r.uniform(0.10, 0.22)) for i in range(22)]

    def drawn(t: float, z: float) -> str:
        """The lines of the water that climbs by its face, bent as it is."""
        out, k = [], tall(t)
        if k < 14:
            return "M0 0"
        for x, a, b, big, q, bend in lines:
            go = 0.06 * math.sin(1.6 * t + q)
            up, down, m = [], [], 7
            for j in range(m + 1):
                v = max(0.0, a + go + (b - a) * j / m)
                px = x + side * bend * min(k, w) * (v ** 2.2) + 0.006 * w * math.sin(5 * v + 2 * t + q)
                half = z * 0.0052 * big * min(k, 1.2 * w) * math.sin(math.pi * (0.04 + 0.92 * j / m)) ** 0.7
                py = y - k * crest(px, t) * v
                up.append((px - half, py))
                down.append((px + half, py))
            out.append(_soft([*up, *down[::-1]]))
        return "".join(out)

    lip = [((i + r.uniform(-0.4, 0.4)) / 44, r.uniform(-0.45, 0.35), r.uniform(0.55, 1.25), r.uniform(0, TAU), i % slices) for i in range(45)]
    claws = [((i + r.uniform(0.1, 0.9)) / 15, r.uniform(0.7, 1.5), r.uniform(0, TAU), i % slices) for i in range(15)]
    boil = [((i + r.uniform(-0.4, 0.4)) / 32, r.uniform(0.5, 1.2), r.uniform(0, TAU), i % slices) for i in range(33)]
    spray = [(r.random(), r.random(), r.uniform(0.5, 1.1), r.uniform(0.4, 1.3), r.uniform(-0.5, 0.9)) for _ in range(52)]

    @functools.lru_cache(maxsize=2)
    def head(t: float) -> list[tuple[int, float, float, float, float]]:
        k, f = tall(t), size(t)
        if f < 1.2:
            return []
        out = []
        for u, dy, big, q, s in lip:
            x = x0 + (x1 - x0) * u + 0.012 * w * math.sin(1.3 * t + q)
            out.append((s, x, y - k * crest(x, t) + f * (dy + 0.18 * math.sin(2.6 * t + q)), f * big * 0.78, q + 0.5 * t * side))
        for u, long, q, s in claws:                                            # fingers of foam that hang and close
            x = x0 + (x1 - x0) * u
            for j in range(9):
                v = (j + 0.5) / 9
                a = v * (1.6 + 0.35 * math.sin(1.7 * t + q))
                px, py = x + side * f * long * 1.55 * math.sin(a), y - k * crest(x, t) + f * long * 1.55 * (1 - math.cos(a)) + 0.25 * f
                out.append((s, px, py, f * (0.60 - 0.43 * v) * (0.8 + 0.3 * long), q + v))
        return out

    @functools.lru_cache(maxsize=2)
    def foot(t: float) -> list[tuple[int, float, float, float, float]]:
        f = min(size(t), 0.09 * w) * _smooth(tall(t) / (0.05 * w))
        return [] if f < 1.5 else [(s, x0 + (x1 - x0) * u, y - f * (0.15 + 0.35 * abs(math.sin(2.8 * t + q))) + 0.35 * f * s, f * big, q + 0.6 * t) for u, big, q, s in boil]

    def drops(t: float) -> str:
        k, f, out = tall(t), size(t), []
        if f < 6:
            return "M0 0"
        for u, phase, trip, big, lean in spray:
            v = (t / trip + phase) % 1.0
            x = x0 + (x1 - x0) * u
            px, py = x + side * lean * 3.4 * f * v, y - k * crest(x, t) - f * (4.6 * v - 4.4 * v * v) * (0.7 + 0.5 * big)
            out.append(_ball(px, py, f * 0.15 * big * (1 - v) ** 0.5, 0.0))
        return "".join(out) or "M0 0"

    white = tones[4]
    return [Path(f"{id}_body", d=Outline(lambda t: band(t, 0.0, 1.0, 0.0, 0)), fill=Gradient(((0, tones[2]), (0.30, tones[1]), (1, tones[0])))),
            Path(f"{id}_glow", d=Outline(lambda t: band(t, 0.13, 0.27, 0.035, 11)), fill=tones[3], opacity=0.55),
            Path(f"{id}_deep", d=Outline(lambda t: band(t, 0.52, 0.80, 0.05, 21)), fill=tones[0], opacity=0.45),
            Path(f"{id}_lines", d=Outline(lambda t: drawn(t, 1.0)), fill=mix(tones[3], white, 0.35), opacity=0.62),
            Path(f"{id}_lip", d=Outline(lambda t: band(t, 0.0, 0.125, 0.03, 31)), fill=mix(tones[0], tones[1], 0.55), opacity=0.80),
            Path(f"{id}_spray", d=Outline(drops), fill=white, opacity=0.9),
            Path(f"{id}_edge", d=Outline(lambda t: band(t, -0.012, 0.030, 0.008, 41)), fill=mix(shadow, white, 0.7)),
            *_lumps(f"{id}_f", head, (mix(shadow, white, 0.42), mix(shadow, white, 0.76), white), -side, slices), *_lumps(f"{id}_b", foot, (mix(shadow, white, 0.42), mix(shadow, white, 0.76), white), -side, slices)]


class Tsunami(Spectacle):
    """at: the second at which it reaches the place. into: seconds that it is seen coming. size: 1, it fills most of the sky. run: seconds that it takes to go through the place.
    swallow: it covers the picture (`covered` is the second at which there is only water); False: it leaves `depth` metres of water, and what can float floats. In a room it is False by itself.
    breaks: False, it does not arrive in this scene, only grows until its end."""

    kind = "tsunami"
    at_by_default = 2.4

    def __init__(self, when: str | Light = "morning", *, at: float | None = None, into: float = 2.4, size: float = 1.0, run: float = 1.15, swallow: bool | None = None, depth: float = 0.6, breaks: bool = True, side: int = 1, seed: int = 1) -> None:
        super().__init__(when, at=at, seed=seed)
        self.into, self.size, self.run, self.depth, self.breaks, self.side = into, size, run, depth, breaks, 1 if side >= 0 else -1
        self._swallow, self.swallow = swallow, swallow is not False
        self.later = _under(self.when, 0.80, "#a9c4c2", "#6d8ba6", ("#33465f", "#5a7689", "#a9beb8"), ("#667c90", "#465b73"), "#86a2a8", lamps=0.6, veiled=0.10)

    @property
    def covered(self) -> float | None:
        """The second at which the water has covered everything; None if it does not."""
        return self.at + self.run + 0.25 if self.breaks and self.swallow else None

    def arrives(self, z: float) -> float:
        """The second at which its front is at z metres from the camera."""
        return self.at + self.run * (1 - min(1.0, max(0.0, (z - 2.0) / 21.0)))

    def change(self, t: float) -> float:
        return _smooth((t - self.at + self.into) / self.into)

    def force(self, t: float) -> float:
        u = t - self.at
        if u < 0 or not self.breaks:
            return 0.26 * _smooth(1 + u / max(0.1, 0.8 * self.into)) ** 1.5
        return 0.26 + 0.5 * _smooth(u / self.run) * (1 - 0.85 * _smooth((u - self.run) / 1.2)) - 0.20 * _smooth((u - self.run) / 1.5)

    def view(self, cam: Camera, dur: float) -> Camera:
        return shaken(cam, self.force, self.seed, 0.055)

    def roar(self, t: float) -> float:
        """How near it is heard, from 0 to 1."""
        u = t - self.at
        near = 0.06 + 0.62 * _smooth(1 + u / self.into) ** 1.6 + 0.32 * _smooth(u / self.run) * self.breaks
        return near if self.swallow or not self.breaks else near * (1 - 0.72 * _smooth((u - self.run) / 1.8))

    def level(self, t: float) -> float:
        """Metres of water that stay in the place, with swallow=False."""
        u = t - self.at - 0.45 * self.run
        return 0.0 if u <= 0 else self.depth * _smooth(u / (0.9 * self.run)) * (1 + 0.16 * math.exp(-1.1 * max(0.0, u - 0.9 * self.run)) * math.sin(3.2 * u))

    def prepare(self, place: Place, dur: float) -> None:
        from vectorframes.zerogravity import ZeroGravity, _solid

        self.swallow = not place.inside if self._swallow is None else self._swallow
        if not self.breaks:
            return
        flood = not self.swallow
        if flood:
            if self.depth > place.eye[1] - 0.2:
                raise ValueError(f"depth: the eye of the camera is at {place.eye[1]:.2f} m in this place, use {place.eye[1] - 0.25:.2f} or less; or swallow=True, that covers it")
            place.flood(_Of(self.level), mix("#4c8f94", self.later.haze, 0.25), murky=1.4, swell=0.03, flow=(0.5 * self.side, -0.7))
        r = random.Random(self.seed)
        for i, (bx0, y0, bz0, bx1, y1, bz1), _ in ZeroGravity(things=16).choose(place):
            half = ((bx1 - bx0) / 2, (y1 - y0) / 2, (bz1 - bz0) / 2)
            z, q, big = (bz0 + bz1) / 2, r.uniform(0, 6), 1 / (0.6 + 2 * max(half))
            under, ways = y0 + 0.55 * half[1], tuple(r.choice((-1, 1)) * r.uniform(0.6, 1.0) for _ in range(3))

            def at(t: float, z: float = z, q: float = q, big: float = big, under: float = under, ways: Any = ways) -> tuple[float, ...]:
                u, k = t - self.arrives(z), 0.3 * self.force(t)
                if flood:
                    up = max(0.0, self.level(t) - under)
                    free, go = _smooth(up / 0.12), max(0.0, t - self.at - 0.5 * self.run)
                    return 0.16 * self.side * free * (1 - math.exp(-0.5 * go)) + 0.03 * free * math.sin(1.1 * t + q), up + 0.025 * free * math.sin(1.9 * t + q), -0.12 * free * (1 - math.exp(-0.4 * go)), free * (7 * big * math.sin(1.4 * t + q) + 5 * ways[0]), free * 16 * ways[1] * (1 - math.exp(-0.35 * go)), free * (8 * big * math.sin(1.15 * t + 2 * q) + 6 * ways[2])
                if u <= 0:
                    return 0.0, 0.10 * k * big * abs(math.sin(6 * t + q)) if k > 0.004 else 0.0, 0.0, 0.0, 0.0, 0.0
                u = min(u, 1.3)
                return 0.9 * self.side * u, 2.6 * u - 0.7 * u * u, -7.5 * u, 190 * ways[0] * u, 70 * ways[1] * u, 120 * ways[2] * u

            place.let(i, _solid(at, half), reach=1.0 if flood else 9.0)

    # -- the water
    def _tones(self, light: Light) -> tuple[tuple[str, ...], str]:
        soft = light.but(key=mix(light.key, "#ffffff", 0.30), aired=0.0)
        return tuple(soft.lit(c) for c in SEA), soft.lit("#5f94a8")

    def back(self, dur: float, id: str, second: bool) -> list[Element]:
        tones, shade = self._tones(self.later if second else self.light)
        top = 0.66 * self.horizon * self.size
        gone = (self.covered or math.inf) + 0.25 if second else self.at + 0.05   # nobody sees it from then on: under the water, or under the other light

        def tall(t: float) -> float:
            u = max(0.0, 1 - (self.at - t) / self.into)
            if not self.breaks:
                return top * (0.012 + 0.988 * min(1.0, u) ** 1.9) * (1 + 0.05 * _smooth(u - 1))
            if t > gone:
                return 0.0
            v = top * (0.012 + 0.988 * min(1.0, u) ** 2.1) if u < 1 else top * (1 + 0.55 * _smooth((t - self.at) / self.run))
            return v if self.swallow else v * (1 - 0.94 * _smooth((t - self.at - 0.45 * self.run) / 1.3))

        return wall(id, self.w, self.horizon + 0.012 * self.h, tall, tones=tones, shadow=shade, side=self.side, slices=2, seed=self.seed)

    def amid(self, place: Place, dur: float, id: str, second: bool) -> list[tuple[float, list[Element]]]:
        if not self.breaks or not second:                                      # when it arrives the first light has already gone
            return []
        light, gone = self.later, (self.covered or math.inf) + 0.25
        tones, shade = self._tones(light)
        eye, out = _Eye(place.space, (0, 0, 0, 0, 1)), []
        f, deep = place.space.f, getattr(place, "deep", 99.0) if place.inside else 99.0
        for k, d in enumerate(AWAY):
            if d > deep or place.inside:                                       # in a room the water only rises: its front broke against the wall
                continue
            m, when = f / d, self.arrives(d)
            metres = 11.0 * self.size if self.swallow else min(11.0, 0.33 * d + 0.10 * d ** 1.35) * self.size * (0.75 if d < 6 else 1.0)

            def tall(t: float, m: float = m, when: float = when, metres: float = metres) -> float:
                u = t - when
                return 0.0 if u <= -0.16 or t > gone else metres * m * _smooth((u + 0.16) / 0.42) ** 1.2 * (1.0 if self.swallow else 1 - _smooth((u - 0.28) / 0.75))

            out.append((d, wall(f"{id}{k}", self.w, eye.horizon + m * eye.eye, tall, tones=tones, shadow=shade, side=self.side * (-1) ** k, seed=self.seed + k + 1)))
        return out

    def front(self, dur: float, id: str) -> list[Element]:
        if not self.breaks or (self.indoors and not self.swallow):
            return []
        w, h = self.w, self.h
        tones, shade = self._tones(self.later)
        r = random.Random(self.seed + 8)
        k, when = w / 1080, self.at + self.run - 0.12
        flat = self.space is None
        if not self.swallow:                                                   # what jumps to the lens when it goes by
            low = lambda t: 0.0 if t < when else h * (0.34 if flat else 0.20) * _smooth((t - when) / 0.35) * (1 - (0.62 if flat else 1.0) * _smooth((t - when - 0.30) / 0.9))
            return wall(f"{id}_near", w, h * 1.03, low, tones=tones, shadow=shade, foam=0.20, side=self.side, seed=self.seed + 9)
        near = wall(f"{id}_near", w, h * 1.12, lambda t: 0.0 if t < when or t > self.covered + 0.25 else 1.75 * h * _smooth((t - when) / 0.62) ** 1.1, tones=tones, shadow=shade, foam=0.13, side=self.side, seed=self.seed + 9)
        # under water: light that comes from above, and bubbles
        born, rise = self.covered, [(r.random(), r.uniform(0, 1), r.uniform(1.0, 2.2), r.uniform(5, 26) * k, r.uniform(0, TAU)) for _ in range(46)]

        def bubbles(t: float, z: float, dx: float) -> str:
            out = []
            for phase, x, trip, big, q in rise:
                u = (t / trip + phase) % 1.0
                s = big * z * min(1.0, 5 * u)
                if s > 0.8:
                    out.append(f"M{x * w + 26 * k * math.sin(5 * u + q) - dx * big:.0f} {h * (1.05 - 1.15 * u) - dx * big:.0f}m{-s:.1f} 0a{s:.1f} {s:.1f} 0 1 0 {2 * s:.1f} 0a{s:.1f} {s:.1f} 0 1 0 {-2 * s:.1f} 0Z")
            return "".join(out) or "M0 0"

        rays = "".join(f"M{x * w:.0f} -40L{(x + wide) * w:.0f} -40L{(x + wide * 2.4 - 0.32) * w:.0f} {h * 1.02:.0f}L{(x - wide * 0.9 - 0.32) * w:.0f} {h * 1.02:.0f}Z" for x, wide in ((0.18, 0.06), (0.46, 0.11), (0.80, 0.07), (1.08, 0.12)))
        inside = Group(f"{id}_in", opacity=_Of(lambda t: _smooth((t - born + 0.10) / 0.30)), children=[
            Rect(f"{id}_in_w", x=w / 2, y=h / 2, w=w * 1.02, h=h * 1.02, fill=Gradient(((0, mix(tones[2], tones[3], 0.30)), (0.45, tones[1]), (1, tones[0])))),
            Path(f"{id}_in_r", d=rays, fill=Gradient(((0, tones[3], 1.0), (0.55, tones[3], 0.55), (1, tones[3], 0.0))), opacity=_Of(lambda t: 0.20 + 0.05 * math.sin(1.7 * t)), blur=22 * k),
            Path(f"{id}_in_b", d=Outline(lambda t: bubbles(t, 1.0, 0.0)), fill=tones[3], opacity=0.55), Path(f"{id}_in_s", d=Outline(lambda t: bubbles(t, 0.30, 0.36)), fill="#ffffff", opacity=0.85)])
        return [*near, inside]


__all__ = ["SEA", "Tsunami", "wall"]
