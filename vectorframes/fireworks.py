"""Fireworks: rockets that go up, open in seven forms and light what is under them; words and figures written with sparks. Normally through `celebration.celebration("fireworks", ...)`.

    show = Show(6, shots=(0.8, 1.9, 3.0), words=[("1M", {"at": 4.2})], horizon=1165)
    elements = [sky, *show.elements("fw"), houses, *show.wash("light")]
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import pairwise
from typing import Any

from vectorframes.animation import Anim, Key
from vectorframes.celebration import NONE, _ease, _poly, _Swarm
from vectorframes.colour import mix, rgb
from vectorframes.drawing import blob
from vectorframes.elements import Element, Gradient, Path, Rect
from vectorframes.pathmath import flatten
from vectorframes.pathmath import place as put
from vectorframes.places import MOMENTS, Light, Place, minus, unit

COLORS = ("#ff6b5e", "#ffc64a", "#5fd6c0", "#6fa8ff", "#ff8fc0", "#c79bff")
FORMS = ("peony", "chrysanthemum", "willow", "ring", "palm", "crackle", "heart")
RISE = 0.85                                                                     # seconds that a rocket takes to go up


@dataclass
class Shell:
    """One firework: opens at `at` in (x, y), `r` px wide to each side."""

    at: float
    x: float
    y: float
    r: float
    form: str
    color: str
    second: str
    seed: int = 1
    life: float = 1.7
    text: str = ""
    size: float = 300


class Light_(Anim):
    """How much the fireworks light the world, from 0 to 1. It never blinks: what opens less than 0.45 s after another one only keeps the light up (three flashes in one second can hurt people with epilepsy)."""

    GAP = 0.45

    def __init__(self, shells: Sequence[Shell], top: float = 1.0, only: Sequence[Shell] | None = None) -> None:
        self.shells, self.top, last = [], top, -9.0
        for s in sorted(shells, key=lambda s: s.at):
            if s.at - last >= self.GAP:
                last = s.at
                if only is None or s in only:
                    self.shells.append(s)
        super().__init__([Key(s.at + a, 0.0) for s in self.shells for a in (0.0, 0.07, 0.4, s.life)])

    def value(self, t: float) -> float:
        best = 0.0
        for s in self.shells:
            u = t - s.at
            if 0 <= u < s.life + 0.3:
                best = max(best, min(1.0, (u + 0.017) / 0.07) * (1 - _ease(u / (s.life + 0.3))) ** 1.25)
        return self.top * best


class OpenSky:
    """The sky of a place that no building, tree or sign covers. Wires and poles do not count."""

    N = 60

    def __init__(self, place: Place) -> None:
        self.step, self.taken = place.w / self.N, []                            # (column, from y, to y)
        for s in place.sheets:
            for p, _ in s.body if s.seen else ():
                for sub in flatten(line, 4) if (line := place.space.outline(p)) else ():
                    if max(q[0] for q in sub) - min(q[0] for q in sub) > 26:
                        self.taken += self._columns(sub)

    def _columns(self, sub: Sequence[tuple[float, float]]) -> list[tuple[int, float, float]]:
        rows: dict[int, list[float]] = {}
        for (ax, ay), (bx, by) in pairwise([*sub, sub[0]]):
            x0, x1 = min(ax, bx), max(ax, bx)
            for i in range(max(0, int(x0 // self.step)), min(self.N - 1, int(x1 // self.step)) + 1):
                for x in (max(x0, i * self.step), min(x1, (i + 1) * self.step)):
                    rows.setdefault(i, []).extend([ay + (by - ay) * (x - ax) / (bx - ax)] if x1 - x0 > 1e-6 else [ay, by])
        return [(i, min(ys), max(ys)) for i, ys in rows.items() if max(ys) - min(ys) > 14]

    def __call__(self, y0: float, y1: float) -> tuple[float, float]:
        """The widest open piece between two heights of the picture: from x to x."""
        shut = {i for i, a, b in self.taken if b > y0 and a < y1}
        best, start = (0, 0), 0
        for i in range(self.N + 1):
            if i == self.N or i in shut:
                best, start = max(best, (start, i), key=lambda q: q[1] - q[0]), i + 1
        return best[0] * self.step, best[1] * self.step


def _fit(room: Any, one: float, most: float, horizon: float, how: dict[str, Any]) -> tuple[float, float, float]:
    """Where a word is read whole and largest: its x, its y and its size. one: how wide it is at size 1."""
    best = (0.0, 0.0, 0.0)
    for y in [how["y"]] if "y" in how else [horizon * k for k in (0.42, 0.36, 0.30, 0.24, 0.18)]:
        for k in range(12):
            size = most * 0.88 ** k
            x0, x1 = room(y - 0.62 * size, y + 0.62 * size)
            if (x := how.get("x")) is not None:
                x0, x1 = (max(x0, 2 * x - x1), min(x1, 2 * x - x0)) if x0 < x < x1 else (x, x)
            if (x1 - x0) * 0.9 >= one * size:
                if size > best[2] * 1.05:
                    best = ((x0 + x1) / 2, y, size)
                break
    return best


class Show:
    """The fireworks of a scene. shots: the seconds at which they open; None: one every 0.7 s or so, and three at the end. words: (text, how) as in `Celebration.write`. gaps: x where most sky is seen. room: for a band of the sky (y0, y1), the widest piece of it that nothing covers (x0, x1)."""

    def __init__(self, dur: float, *, light: Light | None = None, shots: Sequence[float] | None = None, strength: float = 0.7, colors: Sequence[str] = (), words: Sequence[tuple[str, dict[str, Any]]] = (), horizon: float = 1165, w: float = 1080, h: float = 1920, gaps: Sequence[float] = (), room: Any = None, forms: Sequence[str] = FORMS, seed: int = 1) -> None:
        self.dur, self.light, self.w, self.h, self.horizon = dur, light or MOMENTS["night"], w, h, horizon
        r, colors = random.Random(seed * 7 + 2), list(colors) or list(COLORS)
        said = [how["at"] for _, how in words]
        if shots is None:
            shots, t = [], 0.45
            while t < dur - 0.5:
                if all(not a - 0.35 < t < a + how.get("hold", 1.5) for a, (_, how) in zip(said, words, strict=True)):
                    shots.append(t)
                t += r.uniform(0.55, 0.85) / (0.55 + 0.65 * strength)
        self.shells: list[Shell] = []
        order = r.sample(list(forms), len(forms))
        for k, at in enumerate(t for t in shots if t < dur):
            x = (gaps[k % len(gaps)] + r.uniform(-0.1, 0.1) * w) if gaps and k % 3 != 2 else w * (0.24 + 0.52 * ((k * 0.618 + 0.35 + r.uniform(-0.08, 0.08)) % 1))
            form, c = order[k % len(order)], colors[k % len(colors)]
            big = (0.34 + 0.16 * r.random()) * w * (0.72 + 0.4 * strength) * (1.12 if form in ("willow", "chrysanthemum") else 0.9 if form in ("ring", "heart") else 1.0)
            y = horizon * r.uniform(0.26, 0.52)
            self.shells.append(Shell(at, min(w * 0.86, max(w * 0.14, x)), y, big, form, "#ffcf6e" if form == "willow" else c, colors[(k + 2) % len(colors)], seed * 100 + k, 2.4 if form == "willow" else 2.0 if form == "chrysanthemum" else 1.6))
        for i, (text, how) in enumerate(words):
            extra = set(how) - {"at", "x", "y", "size", "hold", "color"}
            if extra:
                raise ValueError(f"write() takes at, x, y, size, hold and color, not {', '.join(sorted(extra))}")
            from vectorframes.handwriting import width

            one = max(0.2, width(text, 1.0))
            x, y, size = how.get("x", w / 2), how.get("y", horizon * 0.42), how.get("size") or min(0.30 * w, 0.86 * w / one)
            if room and "size" not in how:
                x, y, size = _fit(room, one, size, horizon, how)
                if size < 0.075 * w:
                    raise ValueError(f"there is no open sky for {text!r} in this place: a shorter text, a place with more sky (coast, park), or x, y and size chosen by you")
            self.shells.append(Shell(how["at"], x, y, 0.5 * w, "word", how.get("color", "#ffd76a"), "#fff6d8", seed * 100 + 70 + i, how.get("hold", 1.5) + 0.7, text, size))
        for s in self.shells:                                                   # the sky is free when a word is written
            wait = min((q - s.at for q in said if q > s.at), default=99.0)
            if s.form != "word" and wait < s.life:
                s.form, s.life = (s.form if s.form in ("ring", "heart") else "peony"), max(0.7, wait + 0.15)
        self.shells.sort(key=lambda s: s.at)

    # -- one firework
    def _stars(self, s: Shell) -> list[tuple[float, float, float, float]]:
        """The way of each spark: x and y of where it goes (1 = the edge), how bright, a number of its own."""
        r = random.Random(s.seed)
        n = {"peony": 120, "chrysanthemum": 96, "willow": 64, "ring": 56, "palm": 15, "crackle": 90, "heart": 62}[s.form]
        out = []
        if s.form == "ring":
            a, b, tilt = 1.0, r.uniform(0.32, 0.6), r.uniform(-0.5, 0.5)
            for i in range(n):
                q = math.tau * i / n
                x, y = a * math.cos(q), b * math.sin(q)
                out.append((x * math.cos(tilt) - y * math.sin(tilt), x * math.sin(tilt) + y * math.cos(tilt), 1.0, r.random()))
            return out + [(0.42 * math.cos(math.tau * i / 14), 0.42 * math.sin(math.tau * i / 14), 0.0, r.random()) for i in range(14)]
        if s.form == "heart":
            for i in range(n):
                q = math.tau * i / n
                out.append((0.92 * math.sin(q) ** 3, -(13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)) / 17 * 0.92, 1.0, r.random()))
            return out
        if s.form == "palm":
            return [(math.cos(a) * k, math.sin(a) * k - 0.12, 1.0, r.random()) for i in range(n) for a, k in ((math.tau * (i + r.uniform(-0.2, 0.2)) / n, r.uniform(0.8, 1.05)),)]
        for i in range(n):                                                      # a ball seen from outside: even all over it, not at random
            y = 1 - 2 * (i + 0.5) / n
            a, k = i * 2.39996, r.uniform(0.9, 1.04)
            out.append((math.sqrt(1 - y * y) * math.cos(a) * k, y * k, 1.0 if i % 3 else 0.0, r.random()))
        return out

    def elements(self, id: str = "fw") -> list[Element]:
        """What goes over the sky and behind everything else."""
        out: list[Element] = []
        day = self.light.name in ("morning", "noon")
        for k, s in enumerate(self.shells):
            out.append(self._glow(f"{id}_{k}g", s, day))
            out.append(self._smoke(f"{id}_{k}s", s, day))
            c1, c2 = (mix(c, "#a02050" if c == s.color else "#603080", 0.14) if day else c for c in (s.color, s.second))
            paints = [{"fill": mix(c1, "#ffe9b0", 0.35), "opacity": "0"}, {"fill": c1, "opacity": "1"}, {"fill": c2, "opacity": "1"}, {"fill": mix(c1, "#ffffff", 0.78), "opacity": "1"}]
            out.append(_Swarm(f"{id}_{k}", _Burst(self, s), 0, paints))
        return out

    def _glow(self, id: str, s: Shell, day: bool) -> Element:
        a, top, live = s.at, 0.28 if day else 0.85, s.life
        seen = Anim([*([Key(0, 0)] if a > 0 else []), Key(a, 0.0, "hold"), Key(a + 0.06, top, "out"), Key(a + 0.35 * live, top * 0.55, "sine_in_out"), Key(a + live, 0, "sine_in_out")])
        R = s.r * (1.55 if s.form != "word" else 1.7)
        return Rect(id, x=s.x, y=s.y, w=2 * R, h=2 * R * (0.7 if s.form == "word" else 1), r=0, opacity=seen, fill=Gradient(tuple((i / 5, mix(s.color, "#ffffff", 0.25 * (1 - i / 5)), 0.6 * (1 - i / 5) ** 2) for i in range(6)), radial=True))

    def _smoke(self, id: str, s: Shell, day: bool) -> Element:
        """What stays in the air when the sparks have gone: a few pale puffs that the wind takes."""
        r, a = random.Random(s.seed + 5), s.at
        tone = mix(self.light.cloud[1], s.color, 0.12) if not day else self.light.cloud[0]
        d = "".join(put(blob(s.r * q, s.r * q * 0.8, seed=s.seed + i, n=9, wobble=0.08), s.r * r.uniform(-0.45, 0.45), s.r * r.uniform(-0.4, 0.35)) for i, q in enumerate((0.26, 0.2, 0.24, 0.16, 0.13)))
        seen = Anim([*([Key(0, 0)] if a > 0 else []), Key(a + 0.25, 0, "hold"), Key(a + 1.0, 0.2, "sine_in_out"), Key(a + 3.4, 0, "sine_in_out")])
        grow = Anim([Key(max(a, 0.001), 0.7), Key(a + 3.4, 1.35, "out")])
        return Path(id, d=d, fill=tone, x=Anim([Key(max(a, 0.001), s.x), Key(a + 3.4, s.x + 70, "linear")]), y=s.y + 0.08 * s.r, opacity=0.0 if s.form == "word" else seen).scale(grow)

    # -- its light on a flat scene
    def wash(self, id: str, w: float, h: float) -> list[Element]:
        """The light of each firework over the elements of a flat scene, from above."""
        out: list[Element] = []
        for k, light in enumerate(_by_color(self.shells)):
            glow = Light_(self.shells, 0.30, only=light)
            if glow.shells:
                out.append(Rect(f"{id}_{k}", x=w / 2, y=h / 2, w=w, h=h, opacity=glow, fill=Gradient(((0, light[0].color, 0.15), (0.55, light[0].color, 0.55), (1, light[0].color, 0.95)))))
        return out


class _Burst:
    """The sparks of one shell on each frame: slot 0 the trail of the rocket, 1 and 2 the two colours, 3 the white of its heart."""

    def __init__(self, show: Show, s: Shell) -> None:
        self.show, self.s, self.w, self.h = show, s, show.w, show.h
        self.stars = self._letters() if s.form == "word" else show._stars(s)

    def _letters(self) -> list[tuple[float, float, float, float]]:
        from vectorframes.handwriting import strokes

        s, r = self.s, random.Random(self.s.seed)
        gap, out = max(9.0, s.size * 0.062), []
        for line in flatten(strokes(s.text, size=s.size, loose=0.0, seed=1), 16):
            left = 0.0
            for (ax, ay), (bx, by) in pairwise(line):
                d = math.dist((ax, ay), (bx, by))
                while left <= d and d > 0:
                    out.append((ax + (bx - ax) * left / d, ay + (by - ay) * left / d, 1.0, r.random()))
                    left += gap
                left -= d
        ys = [p[1] for p in out]
        mid = (min(ys) + max(ys)) / 2
        return [(x, y - mid, a, b) for x, y, a, b in out]

    def rows(self, k: int, t: float) -> dict[str, str]:
        s, u = self.s, t - self.s.at
        out = [NONE, NONE, NONE, NONE]
        fade = ["0", "1", "1", "1"]
        if -RISE <= u < 0:
            out[0], out[3], fade[0] = *self._rocket(u), "0.9"
        elif 0 <= u < s.life:
            out[1], out[2], out[3] = self._word(u) if s.form == "word" else self._open(u)
            fade[1] = fade[2] = f"{1 - _ease((u / s.life - 0.72) / 0.28):.2f}"
        return {**{f"_{i}|d": d for i, d in enumerate(out)}, **{f"_{i}|opacity": o for i, o in enumerate(fade)}}

    def _rocket(self, u: float) -> tuple[str, str]:
        """A thin tail that comes from behind the roofs, always slower."""
        s, k = self.s, 1 + u / RISE
        y0 = self.show.horizon + 60
        way = lambda q: (s.x + 0.05 * s.r * math.sin(9 * q + s.seed) * (1 - q) + (0.12 * s.r * (1 - q) * (1 if s.seed % 2 else -1)), y0 + (s.y - y0) * (1 - (1 - q) ** 1.9))
        tail = [way(max(0.0, k - 0.30 * i / 7)) for i in range(8)]
        left = [(x - 3.6 * (1 - i / 7), y) for i, (x, y) in enumerate(tail)]
        right = [(x + 3.6 * (1 - i / 7), y) for i, (x, y) in enumerate(tail)]
        (x, y), q = tail[0], 6.5 * (1 - 0.4 * k)
        return _poly(left + right[::-1]), _poly([(x + q * math.cos(a), y + q * math.sin(a)) for a in (math.tau * i / 8 for i in range(8))])

    def _at(self, star: tuple[float, float, float, float], u: float) -> tuple[float, float]:
        s = self.s
        fast = {"willow": 2.6, "palm": 3.0, "crackle": 4.2}.get(s.form, 3.4)
        fall = {"willow": 0.42, "palm": 0.30, "ring": 0.05, "heart": 0.05}.get(s.form, 0.11)
        k = (1 - math.exp(-fast * u)) / (1 - math.exp(-fast * 1.4))
        size = s.r * (0.86 if s.form == "willow" else 1.0) * (0.94 + 0.12 * star[3] if s.form not in ("ring", "heart") else 1.0)
        return s.x + star[0] * size * k, s.y + star[1] * size * k + fall * s.r * u * u

    def _open(self, u: float) -> tuple[str, str, str]:
        s, one, two, white = self.s, [], [], []
        k = u / s.life
        trail = {"peony": 0.20, "chrysanthemum": 0.34, "willow": 0.62, "ring": 0.24, "palm": 0.46, "crackle": 0.16, "heart": 0.26}[s.form]
        body = s.r * {"palm": 0.030, "willow": 0.0085, "chrysanthemum": 0.0105, "heart": 0.021, "ring": 0.021}.get(s.form, 0.018)
        thin = body * (1 - 0.72 * _ease((k - 0.35) / 0.65))
        for star in self.stars:
            own = u - 0.03 * star[3]
            if own <= 0:
                continue
            x, y = self._at(star, own)
            if s.form == "crackle" and k > 0.42:                                # each spark breaks, and its pieces blink
                r = random.Random(int(star[3] * 1e6) + int(u * 15))
                if r.random() < 0.55 * (1 - k) + 0.12:
                    px, py, q = x + r.uniform(-1, 1) * 0.10 * s.r, y + r.uniform(-1, 1) * 0.10 * s.r, s.r * r.uniform(0.012, 0.028)
                    (white if r.random() < 0.6 else one).append(f"M{px:.0f} {py - q:.1f}l{q * .3:.1f} {q * .7:.1f} {q * .7:.1f} {q * .3:.1f} {-q * .7:.1f} {q * .3:.1f} {-q * .3:.1f} {q * .7:.1f} {-q * .3:.1f} {-q * .7:.1f} {-q * .7:.1f} {-q * .3:.1f} {q * .7:.1f} {-q * .3:.1f}Z")
                continue
            if k > 0.62 and s.form in ("chrysanthemum", "willow", "peony") and math.sin(38 * u + 40 * star[3]) < -0.2:
                continue                                                        # they twinkle before they die
            back = [self._at(star, max(0.0, own - trail * i / 4)) for i in range(5)]
            a, b = back[0], back[1]
            n = math.dist(a, b) or 1.0
            nx, ny = -(a[1] - b[1]) / n, (a[0] - b[0]) / n
            wide = (1.0, 0.8, 0.55, 0.28)
            line = [(px + nx * thin * f, py + ny * thin * f) for (px, py), f in zip(back, wide, strict=False)] + [back[4]] + [(px - nx * thin * f, py - ny * thin * f) for (px, py), f in reversed(list(zip(back, wide, strict=False)))]
            tip = ((a[0] - b[0]) / n * thin * 1.1, (a[1] - b[1]) / n * thin * 1.1)
            line.append((a[0] + tip[0], a[1] + tip[1]))
            (one if star[2] else two).append(_poly(line))
            if k < 0.5 or s.form in ("willow", "palm"):
                q = thin * (0.75 if s.form != "palm" else 0.5)
                white.append(_poly([(a[0] + q, a[1]), (a[0], a[1] + q), (a[0] - q, a[1]), (a[0], a[1] - q)]))
        if u < 0.16:                                                            # the blow itself: a white star that opens and is gone
            q, n = s.r * 0.22 * math.sin(math.pi * (u + 0.03) / 0.19), 12
            white.append(_poly([(s.x + q * (1 if i % 2 else 0.42) * math.cos(math.pi * i / n), s.y + q * (1 if i % 2 else 0.42) * math.sin(math.pi * i / n)) for i in range(2 * n)]))
        return "".join(one) or NONE, "".join(two) or NONE, "".join(white) or NONE

    def _word(self, u: float) -> tuple[str, str, str]:
        """Each spark flies to its place in a letter, stays there blinking, and falls."""
        s, one, two, white = self.s, [], [], []
        hold = s.life - 0.7
        for x, y, _, own in self.stars:
            k = 1 - math.exp(-7.5 * max(0.0, u - 0.05 * own))
            fall = max(0.0, u - hold - 0.2 * own)
            px, py = s.x + x * k + 14 * fall * (own - 0.5), s.y + y * k + 420 * fall * fall
            blink = 0.78 + 0.22 * math.sin(17 * u + 40 * own)
            q = s.size * 0.034 * blink * (0.55 + 0.45 * k) * (1 - 0.7 * _ease(fall / 0.55))
            if u < 0.4:                                                         # its tail, while it flies
                j = 1 - math.exp(-7.5 * max(0.0, u - 0.05 * own - 0.07))
                bx, by = s.x + x * j, s.y + y * j
                n = math.dist((px, py), (bx, by)) or 1.0
                nx, ny = -(py - by) / n * q * 0.8, (px - bx) / n * q * 0.8
                two.append(_poly([(px + nx, py + ny), (bx, by), (px - nx, py - ny)]))
            one.append(_poly([(px + q * math.cos(a), py + q * math.sin(a)) for a in (math.tau * i / 7 for i in range(7))]))
            q *= 0.52
            white.append(_poly([(px + q, py), (px, py + q), (px - q, py), (px, py - q)]))
        if u < 0.14:
            q = s.size * 0.5 * math.sin(math.pi * (u + 0.03) / 0.17)
            white.append(_poly([(s.x + q * (1 if i % 2 else 0.4) * math.cos(math.pi * i / 12), s.y + q * (1 if i % 2 else 0.4) * math.sin(math.pi * i / 12)) for i in range(24)]))
        return "".join(one), "".join(two) or NONE, "".join(white)


# ----------------------------------------------------------------------------- their light on a place
def _by_color(shells: Sequence[Shell], most: int = 2) -> list[list[Shell]]:
    """The fireworks in at most `most` families of colour, warm and cold: each family is one lamp of the place."""
    if most < 2:
        return [list(shells)] if shells else []
    warm = [s for s in shells if rgb(s.color)[0] >= rgb(s.color)[2]]
    return [g for g in (warm, [s for s in shells if s not in warm]) if g]


def light_up(show: Show, place: Place) -> None:
    """The light of a show on a place: a lamp high over it for each family of colour, that comes and goes with its fireworks and throws real shadows. In a room it comes in by the windows. Before `place.element`."""
    from vectorframes.weather import _between

    day, sp = place.light.name in ("morning", "noon"), place.space
    turn = lambda x, y, z: (x * sp.c + z * sp.s, y, z * sp.c - x * sp.s)
    for k, family in enumerate(_by_color(show.shells, 2 if len(place.lamps) < 5 else 1)):
        glow = Light_(show.shells, only=family)
        if not glow.shells:
            continue
        r, g, b = (sum(rgb(s.color)[i] for s in family) / len(family) for i in range(3))
        tone = mix("#" + "".join(f"{round(v * 255):02x}" for v in (r, g, b)), "#ffffff", 0.22)
        if place.inside:
            to = turn(0.0, 0.6, 3.0)
            at = tuple(q - 9 * s for q, s in zip(to, place.sun, strict=True))
        else:
            side = 1 if k == 0 else -1
            to = turn(0.0, 1.0, 6.5)
            ways = [turn(x * side, 13.0, z) for z in (2.6, 4.5) for x in (6.0, 4.5, 3.0, 1.5)]
            clear = lambda at: sum(not _between(place, at, turn(x, 0.05, z)) for x in (-1.5, 0.0, 1.5) for z in (3.5, 5.0, 7.0))
            at = max(ways, key=clear)                                          # over a street between towers, it comes from between them
        place.lamp(*at, tone, reach=30, power=(0.32 if day else 1.0), aim=unit(minus(to, at)), always=True, level=glow)


__all__ = ["COLORS", "FORMS", "Shell", "Show"]
