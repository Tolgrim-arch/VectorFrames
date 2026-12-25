"""A volcano on the horizon of any place: it smokes, the ground trembles, and it bursts.

    fire = spectacle("volcano", "afternoon", at=1.8)                       # at: the second at which it bursts
    town = scenery("coast", fire.light).stand(ana, "sand", tall=1.5)
    scene.add(*fire.over(town, s.duration, camera))

The mountain is behind all that is built, in the widest piece of sky. `lava=False`: only ash. `sleeps=True`: it never bursts, it only smokes and trembles.
"""

from __future__ import annotations

import math
import random
from typing import Any

from vectorframes.animation import _noise1
from vectorframes.blasts import FLAMES, _ball, _lumps, _soft, embers, explosion, smoke
from vectorframes.colour import mix
from vectorframes.elements import Element, Group, Outline, Path
from vectorframes.meteor import burnt, fireball
from vectorframes.places import Camera, Light, Place
from vectorframes.spectacle import Spectacle, _halo, rattle, shaken
from vectorframes.weather import _Of, lightning
from vectorframes.weather_dry import _smooth

TAU = math.tau
Point = tuple[float, float]
LAVA = ("#d93a26", "#ff7a28", "#ffd35a")                                       # its edge, itself, its heart


def ashfall(id: str, *, w: float = 1080, h: float = 1920, n: int = 70, at: float = 0.0, wind: float = 0.10, size: float = 9, color: str = "#d8c6c0", seed: int = 1, **kw: Any) -> Path:
    """Ash that falls slowly from the top of the picture, as grey snow. Its corner is at (0, 0)."""
    r = random.Random(seed + 31)
    rows = [(r.random(), r.random(), r.uniform(5.0, 9.0), r.uniform(0.4, 1.3), r.uniform(0, TAU)) for _ in range(n)]

    def draw(t: float) -> str:
        out = []
        for phase, x0, trip, big, q in rows:
            u = (t / trip + phase) % 1.0
            if t - u * trip < at - 0.45 * trip * (1 - phase):                  # the first ones are already half way down when it begins
                continue
            x, y = ((x0 + wind * u * h / w) % 1.1) * w + 24 * math.sin(1.7 * t + q), u * h * 1.05 - 20
            s = size * big * min(1.0, 8 * u) * _smooth((t - at) / 0.8)
            c, d = math.cos(q + 1.3 * t) * s, math.sin(q + 1.3 * t) * s
            if s > 0.6:
                out.append(f"M{x + c:.0f} {y + d:.0f}L{x - d * .5:.0f} {y + c * .7:.0f}L{x - c * .8:.0f} {y - d:.0f}L{x + d * .7:.0f} {y - c * .4:.0f}Z")
        return "".join(out) or "M0 0"

    return Path(id, d=Outline(draw), fill=color, **kw)


class Volcano(Spectacle):
    """at: the second at which it bursts. size: 1, its top is at half of the sky. x: where its crater is, in px (None: where most sky is seen). lava: rivers and fountain. bolts: lightning inside the cloud of ash.
    sleeps: it smokes and trembles, and does not burst in this scene."""

    kind = "volcano"
    at_by_default = 1.6
    when_by_default = "afternoon"

    def __init__(self, when: str | Light = "afternoon", *, at: float | None = None, size: float = 1.0, x: float | None = None, lava: bool = True, bolts: bool = True, sleeps: bool = False, seed: int = 1) -> None:
        super().__init__(when, at=at, seed=seed)
        self.size, self.x, self.lava, self.bolts, self.sleeps = size, x, lava, bolts, sleeps
        night = self.when.name == "night"
        hot = burnt(self.when, lamps=0.7)
        self.later = None if sleeps else hot.but(sky=("#241c33", "#4a2b3f", "#8f3f3f", "#e87a45") if not night else ("#130f24", "#33193a", "#7a2c38", "#d9623a"), dabs=("#33253d", "#5a3446", "#9c4a44", "#e88a55") if not night else ("#1e1630", "#43203e", "#86363c", "#d06a40"),
                                                 cloud=("#7d5054", "#4a3344"), key=mix(hot.key, "#8c5c78", 0.32))

    # -- when
    def change(self, t: float) -> float:
        u = t - self.at
        return 0.22 * _smooth(1 + u / 1.2) ** 2 if u < 0 else 0.22 + 0.33 * _smooth(u / 0.18) + 0.45 * _smooth((u - 0.1) / 2.2)

    def force(self, t: float) -> float:
        """How much the ground shakes: it warns, it bursts, and it does not stop."""
        u = t - self.at
        if self.sleeps:
            return 0.16 * _smooth(t / 1.0) * (0.75 + 0.25 * math.sin(1.7 * t))
        return 0.30 * _smooth(1 + u / 1.1) ** 1.5 if u < 0 else 0.95 * math.exp(-1.7 * u) + 0.22 + 0.06 * math.sin(2.1 * u)

    def strikes(self, dur: float) -> list[float]:
        """The seconds of the lightning inside its cloud."""
        return [self.at + late for late in (1.25, 2.35, 3.6, 4.9) if self.bolts and not self.sleeps and self.at + late < dur]

    def view(self, cam: Camera, dur: float) -> Camera:
        return shaken(cam, self.force, self.seed, 0.065)

    def prepare(self, place: Place, dur: float) -> None:
        rattle(place, self.force, seed=self.seed)

    # -- the mountain
    def _where(self) -> tuple[float, float, float, float]:
        """x of its crater, y of its foot, its height and half of the width of its crater."""
        tall = 0.50 * self.horizon * self.size
        x = self.x if self.x is not None else min(max(self.gaps[0], 0.24 * self.w), 0.76 * self.w)
        return x, self.horizon + 0.025 * self.h, tall, 0.060 * self.w * self.size

    def _slope(self, u: float) -> tuple[float, float]:
        """A point of its side: u from 0, the crater, to 1, the foot. How far from its axis and how high, in parts of its height."""
        return 0.115 + 0.26 * u + 0.88 * u ** 2.4, 1 - u

    def _mountain(self, id: str, light: Light, second: bool, r: random.Random) -> list[Element]:
        x, y, tall, _ = self._where()
        side = -1 if light.sun[0] >= 0 else 1                                  # where the light comes from
        far = light.haze
        body, lit, dark = (mix("#5d4a5e", far, 0.34), mix("#a07a78", light.peach, 0.30), mix("#43384f", far, 0.26)) if not second else ("#35263a", "#6b3f48", "#241b2e")
        rim = [(-0.115, 1.0), (-0.07, 0.972), (-0.02, 0.985), (0.03, 0.965), (0.075, 0.982), (0.115, 1.0)]
        edge = lambda s, a=0.0, b=1.0, n=14: [(s * self._slope(a + (b - a) * i / n)[0] + (0.012 * math.sin(9 * i + s) if 0 < i < n else 0), 1 - (a + (b - a) * i / n)) for i in range(n + 1)]
        at = lambda pts: "M" + "L".join(f"{px * tall:.0f} {-py * tall:.0f}" for px, py in pts) + "Z"
        whole = at([*rim, *edge(1), *edge(-1)[::-1]])
        ridge = [(0.02 * side + 0.05 * side * math.sin(5.2 * i) * (i / 12) + side * 0.03 * i / 12, 1 - i / 12) for i in range(13)]                         # the line where the light ends
        sunny = at([(side * 0.115, 1.0), *edge(side), *ridge[::-1]])
        out = [Path(f"{id}_mb", d=whole, fill=body), Path(f"{id}_ml", d=sunny, fill=lit, opacity=0.85)]
        cuts, warm = [], []
        for k in range(15):                                                    # gullies that go down, thin above and wide below
            s, a, b = r.uniform(-0.92, 0.92), r.uniform(0.10, 0.55), r.uniform(0.62, 1.0)
            pts = [(s * self._slope(a + (b - a) * j / 5)[0] + 0.012 * math.sin(3 * j + k), 1 - (a + (b - a) * j / 5)) for j in range(6)]
            wide = [0.034 * (j / 5) ** 0.8 * (1 + 0.4 * math.sin(k)) for j in range(6)]
            (cuts if k % 3 else warm).append(at([*[(p + q, v) for (p, v), q in zip(pts, wide, strict=True)], *[(p - q, v) for (p, v), q in zip(pts, wide, strict=True)][::-1]]))
        out += [Path(f"{id}_mg", d="".join(cuts), fill=dark, opacity=0.55), Path(f"{id}_mw", d="".join(warm), fill=mix(lit, "#ffffff", 0.12) if not second else "#80484a", opacity=0.5)]
        if not second:                                                         # snow, that the fire takes away
            low = [(-self._slope(0.20)[0], 0.80), (-0.135, 0.845), (-0.10, 0.77), (-0.055, 0.85), (-0.015, 0.74), (0.03, 0.835), (0.075, 0.76), (0.115, 0.84), (self._slope(0.17)[0], 0.83)]
            snow = [*rim, *edge(1, 0, 0.17, 4), *low[::-1], *edge(-1, 0, 0.20, 4)[::-1]]
            out += [Path(f"{id}_sn", d=at(snow), fill=mix(light.blue, "#ffffff", 0.55)),
                    Path(f"{id}_sl", d=at([(side * 0.115, 1.0), *edge(side, 0, 0.17, 4), (side * 0.12, 0.85), (side * 0.085, 0.80), (side * 0.05, 0.86), (0.02 * side, 0.82), (0.02 * side, 0.975)]), fill=mix(light.key, "#ffffff", 0.45))]
        out.append(Path(f"{id}_mouth", d=at([*rim, (0.06, 1.012), (-0.06, 1.012)]), fill=dark))
        haze = 0.42 if not second else 0.55
        mist = Path(f"{id}_mist", d=_soft([(-1.5 * tall, 0.1 * tall), (-1.3 * tall, -0.10 * tall), (-0.5 * tall, -0.17 * tall), (0.2 * tall, -0.11 * tall), (0.9 * tall, -0.18 * tall), (1.5 * tall, -0.08 * tall), (1.5 * tall, 0.1 * tall)]), fill=light.haze, opacity=haze, blur=0.045 * tall)
        return [Group(f"{id}_mount", x=x, y=y, children=[*out, *(self._rivers(id, tall, r) if self.lava and not self.sleeps else []), mist])]

    def _rivers(self, id: str, tall: float, r: random.Random) -> list[Element]:
        """Lava that goes down its side: each river advances, fast first, and its light goes with it."""
        ways = []
        for k, (s, long) in enumerate(((-0.30, 0.86), (0.42, 0.70), (0.06, 0.97), (-0.78, 0.46), (0.86, 0.36))):
            q, line = r.uniform(0, 6), []
            for j in range(25):
                u = long * j / 24
                line.append(((s * self._slope(u)[0] + 0.20 * u ** 0.7 * (_noise1(4.2 * u + q, k + 3) - _noise1(q, k + 3)) + 0.05 * u ** 0.4 * _noise1(15 * u + q, k + 9)) * tall, -(0.985 - u) * tall))
            ways.append((line, 0.12 + 0.35 * k * (0.6 if k < 3 else 1), r.uniform(1.0, 1.25) * (1.0 if k < 3 else 0.6)))

        def draw(t: float, z: float) -> str:
            out = []
            for line, late, big in ways:
                u = t - self.at - late
                if u <= 0:
                    continue
                tip = 24 * (1 - math.exp(-0.62 * u)) * 1.04
                n = min(24.0, tip)
                pts = [*line[:int(n) + 1]]
                if n < 24 and n > int(n):
                    a, b, f = line[int(n)], line[int(n) + 1], n - int(n)
                    pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
                if len(pts) < 2:
                    continue
                half = [tall * 0.0165 * big * z * (0.75 + 1.15 * (i / 24) ** 1.3 + 0.22 * math.sin(1.7 * i + 40 * big) + 0.14 * math.sin(1.1 * i - 5 * t)) for i in range(len(pts))]
                half[-1] *= 0.75
                last = pts[-1]
                out.append(_soft([*[(p[0] + h, p[1]) for p, h in zip(pts, half, strict=True)], (last[0], last[1] + 1.3 * half[-1]), *[(p[0] - h, p[1]) for p, h in zip(pts, half, strict=True)][::-1]]))
            return "".join(out) or "M0 0"

        return [Path(f"{id}_lg", d=Outline(lambda t: draw(t, 3.2)), fill=LAVA[1], opacity=0.55, blur=0.028 * tall),
                *(Path(f"{id}_l{i}", d=Outline(lambda t, z=z: draw(t, z)), fill=LAVA[i]) for i, z in enumerate((1.0, 0.64, 0.27)))]

    # -- what comes out
    def _cloud(self, id: str, light: Light, r: random.Random) -> list[Element]:
        """The cloud: a trunk that climbs and a roof that opens to both sides, until it is the sky."""
        x, y, tall, mouth = self._where()
        top, w = y - tall, self.w
        roof = top - 0.06 * self.h                                             # how far it climbs before it opens
        lots = [(i / 62, r.uniform(-1, 1), r.uniform(0.75, 1.25), r.uniform(0, TAU), i % 3, r.uniform(-0.4, 0.4), r.uniform(0, 1)) for i in range(62)]
        life = 6.6

        def rows(t: float, low: float = 9e9) -> list[tuple[int, float, float, float, float]]:
            out = []
            for phase, side, big, q, s, turn, h in lots:
                u = (t / life + phase) % 1.0
                born = t - u * life
                if born < self.at - 0.02:
                    late = self.at + 0.9 * phase ** 1.5                        # what is thrown at once, in the blow
                    if t < late or born < self.at - life:
                        continue
                    a = t - late
                else:
                    a = u * life
                climb = 1 - math.exp(-1.35 * a)
                high = roof * climb * (0.80 + 0.34 * h)
                fan = _smooth((a - 0.55) / 4.6)
                px = x + side * (mouth * (0.55 + 1.5 * climb) + 0.98 * w * fan) + 0.03 * w * a * 0.4
                py = top - high + 0.055 * self.h * fan * abs(side) - 6 * a
                size = w * big * (0.078 + 0.068 * climb + 0.065 * fan) * min(1.0, 0.5 + 2.5 * a) * (1 - _smooth((u - 0.80) / 0.2) if born >= self.at else 1 - _smooth((a - 4.4) / 2.2))
                if py > low or size < 2:
                    continue
                out.append((s, px, py, size, q + turn * a))
            return sorted(out, key=lambda v: v[2])

        sun = -1 if light.sun[0] >= 0 else 1
        tones = ("#33283a", "#53414e", "#7d5d61")
        under = lambda t, z: "".join(_ball(px - 0.1 * s, py + s * 0.40, s * z * max(0.0, 1 - (top - py) / (0.42 * top + 1)), q) for _, px, py, s, q in rows(t)) or "M0 0"
        return [*_lumps(f"{id}_c", rows, tones, sun), Path(f"{id}_cu", d=Outline(lambda t: under(t, 0.66)), fill="#c8483a", opacity=0.55), Path(f"{id}_cv", d=Outline(lambda t: under(t, 0.40)), fill="#ff8a3a", opacity=0.62)]

    def _fountain(self, id: str, r: random.Random) -> list[Element]:
        """Lava thrown up from the crater: a sheaf that falls to both sides, drop by drop."""
        x, y, tall, mouth = self._where()
        g = 2.1 * tall
        drops = [(r.random(), r.gauss(0, 0.34), r.uniform(0.62, 1.12), r.uniform(0.6, 1.4), r.uniform(0.9, 1.25)) for _ in range(84)]

        def draw(t: float, z: float) -> str:
            out = []
            power = _smooth((t - self.at) / 0.25) * (0.72 + 0.28 * math.exp(-0.8 * max(0.0, t - self.at)) + 0.10 * math.sin(2.3 * t))
            if power <= 0.02:
                return "M0 0"
            for phase, lean, fast, big, trip in drops:
                lap = (t / trip + phase) % 1.0
                a = lap * trip
                if t - a < self.at:
                    continue
                v = 1.34 * tall * fast * power
                vx, vy = lean * v * 0.50, -v * math.cos(lean * 0.7)
                px, py = lean * mouth * 0.6 + vx * a, vy * a + g * a * a / 2
                if py > 0.10 * tall + 1.3 * abs(px) * 0.5:
                    continue
                s = tall * 0.020 * big * z * (1 - 0.45 * lap)
                n = math.hypot(vx, vy + g * a) or 1.0
                dx, dy = vx / n, (vy + g * a) / n                              # each drop is long in the way that it flies
                tail = s * (1.4 + 3.2 * n / (1.5 * tall))
                out.append(_soft([(px + dx * s, py + dy * s), (px - dy * s * .8, py + dx * s * .8), (px - dx * tail, py - dy * tail), (px + dy * s * .8, py - dx * s * .8)]))
            return "".join(out) or "M0 0"

        glow = _halo(f"{id}_fg", tall * 1.05, "#ff8a3a", 0.85, 0.03, opacity=_Of(lambda t: _smooth((t - self.at) / 0.2) * (0.72 + 0.10 * math.sin(5.3 * t) + 0.08 * math.sin(8.1 * t))))
        return [Group(f"{id}_fount", x=x, y=y - 0.98 * tall, children=[glow, *(Path(f"{id}_fo{i}", d=Outline(lambda t, z=z: draw(t, z)), fill=c) for i, (z, c) in enumerate(((1.5, FLAMES[0]), (1.05, FLAMES[1]), (0.55, FLAMES[2]))))])]

    def _bombs(self, id: str, r: random.Random) -> list[Element]:
        """Stones on fire that fly over the place in an arch, with their smoke."""
        x, y, tall, _ = self._where()
        out: list[Element] = []
        x0, y0 = x, y - tall
        for k in range(6):
            side = 1 if (k % 2) == (x < self.w / 2) else -1
            t0, trip = self.at + 0.05 + 0.42 * k + (0.5 if k > 2 else 0), r.uniform(1.5, 2.1)
            x1, y1 = x + side * self.w * r.uniform(0.30, 0.95), y + 0.02 * self.h
            up = tall * r.uniform(0.45, 0.95)
            big = self.w * 0.017 * r.uniform(0.7, 1.35)

            def pos(u: float, x1: float = x1, y1: float = y1, up: float = up) -> Point:
                return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u * u - 4 * up * u * (1 - u)

            def angle(t: float, t0: float = t0, trip: float = trip, pos: Any = pos) -> float:
                u = max(0.0, min(0.98, (t - t0) / trip))
                a, b = pos(u), pos(u + 0.02)
                return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))

            puffs = [(i / 30, r.uniform(-0.5, 0.5), r.uniform(0.7, 1.2), r.uniform(0, TAU)) for i in range(30)]

            def trail(t: float, t0: float = t0, trip: float = trip, pos: Any = pos, big: float = big, puffs: Any = tuple(puffs)) -> str:
                parts = []
                for u, s, z, q in puffs:
                    a = t - t0 - trip * u - 0.06
                    if a > 0:
                        px, py = pos(u)
                        parts.append(_ball(px + s * big + 5 * a, py + s * big - 9 * a, big * z * (0.7 + 0.9 * (1 - math.exp(-2 * a))) * (1 - _smooth((a - 0.10 - 0.25 * u) / 0.75)), q))
                return "".join(parts) or "M0 0"

            on = lambda t, t0=t0, trip=trip: 1.0 if t0 <= t < t0 + trip else 0.0
            out += [Path(f"{id}_bt{k}", d=Outline(trail), fill="#6f5058", opacity=0.75),
                    Group(f"{id}_b{k}", x=_Of(lambda t, t0=t0, trip=trip, pos=pos: pos(max(0.0, min(1.0, (t - t0) / trip)))[0]), y=_Of(lambda t, t0=t0, trip=trip, pos=pos: pos(max(0.0, min(1.0, (t - t0) / trip)))[1]), rotation=_Of(angle), opacity=_Of(on), children=[fireball(f"{id}_bf{k}", big, 0, long=5, seed=self.seed + k)])]
        return out

    # -- the scene
    def back(self, dur: float, id: str, second: bool) -> list[Element]:
        light = self.later if second and self.later else self.light
        r = random.Random(self.seed * 5 + 2)
        x, y, tall, mouth = self._where()
        sun = -1 if light.sun[0] >= 0 else 1
        thin = smoke(f"{id}_thin", h=tall * 0.80, w=mouth * 0.95, wind=0.20, until=None if self.sleeps else self.at, speed=0.75, tones=(mix("#7d6a78", light.haze, 0.3), mix("#a8949a", light.haze, 0.3), mix("#d3c0ba", light.key, 0.3)), sun=sun, seed=self.seed, x=x, y=y - 0.97 * tall)
        mount = self._mountain(id, light, second, r)
        if self.sleeps:
            return [thin, *mount]
        k = self.w / 1080
        boom = explosion(f"{id}_boom", self.at, size=0.62 * self.size * k, linger=0.9, tones=("#33283a", "#53414e", "#8a6263"), streaks=12, air=True, sun=sun, seed=self.seed, x=x, y=y - 1.10 * tall)
        sparks = [lightning(f"{id}_z{i}", when, top=(x + a * self.w, y - tall - b * self.h), hit=(x + c * self.w, y - tall - d * self.h), color="#c9a2ff", width=8 * k, rough=0.24, ground=False, seed=self.seed + i)
                  for i, (when, (a, b, c, d)) in enumerate(zip(self.strikes(dur), ((-0.20, 0.17, 0.05, 0.05), (0.24, 0.20, 0.02, 0.08), (-0.32, 0.21, -0.08, 0.10), (0.14, 0.21, 0.32, 0.14)), strict=False))]
        trunk = smoke(f"{id}_trunk", h=tall * 0.85, w=mouth * 2.5, wind=0.05, at=self.at + 0.7, speed=2.0, n=34, tones=("#33283a", "#53414e", "#7d5d61"), hot="#ff8a3a", sun=sun, seed=self.seed + 5, x=x, y=y - 0.96 * tall)
        return [thin, *self._cloud(id, light, r), trunk, *sparks, *(self._fountain(id, r) if self.lava else []), boom, *mount, *(self._bombs(id, r) if self.lava else [])]

    def front(self, dur: float, id: str) -> list[Element]:
        if self.sleeps or self.indoors:
            return []
        w, h, k = self.w, self.h, self.w / 1080
        return [ashfall(f"{id}_ash", w=w, h=h, at=self.at + 0.9, size=9 * k, seed=self.seed), embers(f"{id}_em", w=w * 1.1, h=h * 0.95, n=24, size=8 * k, at=self.at + 0.7, wind=0.08, seed=self.seed, x=w / 2, y=h * 0.98)]


__all__ = ["LAVA", "Volcano", "ashfall"]
