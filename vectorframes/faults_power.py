"""The blackout: lamps that blink and go off, sparks that jump and bounce, electricity between two points. `fault("blackout", ...)` puts it all together; `sparks` and `arc` also work alone.

    scene.add(sparks("s", 1.2, x=760, y=520, floor=1500))                      # a cable that breaks, in any scene
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from dataclasses import replace
from typing import Any

from vectorframes.animation import Anim, Key
from vectorframes.colour import mix, rgb
from vectorframes.elements import Element, Ellipse, Gradient, Group, Outline, Path, Rect
from vectorframes.faults import Fault, World, apart, shown
from vectorframes.places import MOMENTS, Glow, Lamp, Light, Place, Sheet, _at, _over
from vectorframes.shaders import Blend
from vectorframes.weather import _bolt, _Of, _ribbon

P3 = tuple[float, float, float]
Project = Callable[[float, float, float, float], tuple[float, float, float] | None]           # x, y, z in metres and t -> x, y in the picture and px per metre
G = 9.8


# ----------------------------------------------------------------------------- sparks
class _Spark:
    """One grain of hot metal: thrown, pulled down, and bouncing on the floor until it cools."""

    def __init__(self, r: random.Random, at: float, power: float) -> None:
        turn, v = r.uniform(0, math.tau), power * r.uniform(0.7, 3.6)
        self.born, self.life, self.size = at + r.random() ** 2 * 0.16, r.uniform(0.45, 1.25), r.uniform(0.7, 1.35)
        self.v = (v * math.cos(turn), power * r.uniform(-0.6, 3.6), 0.55 * v * math.sin(turn))
        self.keep, self.legs = r.uniform(0.28, 0.5), None

    def way(self, height: float) -> list[tuple[float, float, float, float, float, float]]:
        """Each flight between two bounces: its beginning, where it begins (x, y, z), and its speed up and along."""
        if self.legs is None:
            t, x, y, z, up, k, legs = 0.0, 0.0, height, 0.0, self.v[1], 1.0, []
            for _ in range(5):
                legs.append((t, x, y, z, up, k))
                fall = (up + math.sqrt(max(0.0, up * up + 2 * G * y))) / G
                t, x, z, up = t + fall, x + self.v[0] * k * fall, z + self.v[2] * k * fall, abs(up - G * fall) * self.keep
                y, k = 0.0, k * 0.62
            self.legs = legs
        return self.legs

    def where(self, u: float, height: float) -> P3:
        t, x, y, z, up, k = next(leg for leg in reversed(self.way(height)) if leg[0] <= u + 1e-9)
        d = u - t
        return x + self.v[0] * k * d, max(0.0, y + up * d - G * d * d / 2), z + self.v[2] * k * d


def _shower(id: str, times: Sequence[tuple[float, float]], source: P3, project: Project, *, n: int, seed: int, color: str) -> Group:
    """times: (second, how strong)."""
    r = random.Random(seed)
    grains = [_Spark(r, at, 0.65 + 0.5 * k) for at, k in times for _ in range(max(6, round(n * k)))]

    def streaks(t: float, more: float, hot: float) -> str:
        out = []
        for g in grains:
            u = t - g.born
            if not 0 <= u < g.life * hot:
                continue
            old = max(0.0, u - 0.034)
            line = [project(source[0] + x, y, source[2] + z, t) for x, y, z in (g.where(old, source[1]), g.where((u + old) / 2, source[1]), g.where(u, source[1]))]
            if any(p is None for p in line):
                continue
            wide = max(2.6, min(14.0, 0.026 * line[2][2] * g.size)) * (1 - 0.7 * u / g.life) * more
            if math.dist(line[0][:2], line[2][:2]) < 1.5:
                line[0] = (line[2][0] - 2, line[2][1], 1)
            out.append(_ribbon([p[:2] for p in line], wide * 0.35, wide))
        return "".join(out) or "M0 0"

    return Group(id, children=[Path(f"{id}_h", d=Outline(lambda t: streaks(t, 3.4, 1.0)), fill=mix(color, "#ff5a1a", 0.45), blur=9, opacity=0.8), Path(f"{id}_b", d=Outline(lambda t: streaks(t, 1.5, 1.0)), fill=color), Path(f"{id}_c", d=Outline(lambda t: streaks(t, 0.8, 0.72)), fill="#fff8dc")])


def sparks(id: str, at: float | Sequence[float], *, x: float = 540, y: float = 600, floor: float = 1500, n: int = 46, metre: float = 330, color: str = "#ffb03a", seed: int = 1, **kw: Any) -> Group:
    """Sparks from (x, y) that fall and bounce on the floor, y=floor. metre: px of a metre there, so that they fall as things of that size do."""
    times = [(float(t), 1.0 if i == 0 else 0.7) for i, t in enumerate([at] if isinstance(at, (int, float)) else at)]
    return Group(id, children=[_shower(f"{id}_s", times, (0.0, max(0.05, (floor - y) / metre), 0.0), lambda a, b, c, t: (x + a * metre, floor - b * metre + 0.2 * c * metre, metre * (1 - 0.12 * c)), n=n, seed=seed, color=color)], **kw)


def arc(id: str, at: float | Sequence[float], a: Callable[[float], tuple[float, float]] | tuple[float, float], b: Callable[[float], tuple[float, float]] | tuple[float, float], *, dur: float = 0.3, width: float = 7, color: str = "#8fb8ff", seed: int = 1, **kw: Any) -> Group:
    """Electricity that jumps between two points of the picture, a different line each time. a, b: (x, y), or a function of the time."""
    times = [float(at)] if isinstance(at, (int, float)) else [float(t) for t in at]
    here = lambda p, t: p(t) if callable(p) else p

    def line(t: float, more: float) -> str:
        s = next((s for s in times if s <= t + 1e-6 < s + dur), None)
        if s is None:
            return "M0 0"
        k = math.floor((t - s) * 20 + 1e-6)
        r = random.Random(seed * 977 + k + round(s * 100))
        return "".join(_ribbon(p, u, v, more) for p, u, v in _bolt(r, here(a, t), here(b, t), 0.26, width)[:4])

    return Group(id, children=[Path(f"{id}_h", d=Outline(lambda t: line(t, 4.5)), fill=color, blur=12, opacity=0.75), Path(f"{id}_c", d=Outline(lambda t: line(t, 1.0)), fill="#f6f9ff")], **kw)


# ----------------------------------------------------------------------------- the light that goes
def dark_light(p: Place) -> Light:
    """The light of a place when its lamps are off: at night the moon and, as in a real blackout, many more stars; by day, the shade of a room without its lamps."""
    li, night = p.light, MOMENTS["night"]
    if li.name != "night":
        return li.but(lamps=0.0, key=mix(li.key, "#c9cfe0", 0.25), blue=mix(li.blue, "#7f86ad", 0.55 if p.inside else 0.2))
    if p.inside:
        return li.but(lamps=0.0, key=mix(night.key, "#7f90d0", 0.4), blue=_over(night.blue, "#4a4a86", 0.5), veil=night.veil, veiled=0.2, ember=night.ember, peach=night.peach, air="#232c66", aired=0.24)
    return li.but(lamps=0.0, key=mix(li.key, "#7f90d0", 0.5), blue=mix(li.blue, "#434e96", 0.6), air="#232c66", aired=0.26, haze=mix(li.haze, "#2b356f", 0.5), sky=tuple(mix(c, "#121a42", 0.45) for c in li.sky), stars=230 if li.stars else 0)


def _off(s: Sheet) -> Sheet:
    """What shone, without its light: glass and paint like the rest."""
    out = lambda faces: [(f, mix(str(c), "#39406a", 0.42 + 0.2 * (sum(rgb(c)) / 3)) if isinstance(c, Glow) else c) for f, c in faces]
    return replace(s, body=out(s.body), marks=out(s.marks)) if any(isinstance(c, Glow) for _, c in (*s.body, *s.marks)) else s


class Blackout(Fault):
    """at: when the light goes. back: when it returns, blinking; None: it does not. sparks: where they jump, (x, y, z) in metres of the place or (x, y) in px of a flat scene, one or several; by itself, the lamps that are seen best; () for none.
    bursts: seconds of the sparks; by itself, with the blackout and twice after it."""

    kind = "blackout"

    def __init__(self, at: float = 1.0, *, back: float | None = None, sparks: Sequence[Any] | None = None, bursts: Sequence[float] | None = None, seed: int = 1) -> None:
        super().__init__(at, seed=seed)
        if len(self.at) > 1:
            raise ValueError("the light goes once in a scene; back= turns it on again")
        if back is not None and back < self.at[0] + 1.2:
            raise ValueError("back: at least 1.2 s after the light goes, or it is only a blink")
        self.back = back
        self.where = None if sparks is None else [tuple(sparks)] if sparks and isinstance(sparks[0], (int, float)) else [tuple(p) for p in sparks]
        a = self.at[0]
        self.bursts = apart(bursts if bursts is not None else [t for t in (a, a + 0.8, a + 1.9) if back is None or t < back - 0.4], 0.6)
        self.steps = 3                                                         # the lamps go off in so many waves

    def lit(self, t: float) -> bool:
        """The lamps blink once before they go, and once before they stay."""
        a, b, t = self.at[0], self.back, t + 1e-6
        return t < a - 0.42 or a - 0.33 <= t < a or (b is not None and (b <= t < b + 0.09 or t >= b + 0.3))

    def stage(self, t: float) -> int:
        """0: all on. 1 and 2: the far lamps are off. 3: none is on."""
        if self.lit(t):
            return 0
        a = self.at[0]
        return self.steps if t + 1e-6 < a or (self.back is not None and t >= self.back) else min(self.steps, 1 + math.floor((t + 1e-6 - a) / 0.16))

    def spark(self, t: float) -> float:
        """The light that the sparks give at t, from 0 to 1: one swell for each burst."""
        out = 0.0
        for i, s in enumerate(self.bursts):
            u = t + 1e-6 - s
            if u >= 0:
                out = max(out, (1.0 if i == 0 else 0.75) * min(1.0, (u + 0.034) / 0.05) * math.exp(-u / 0.2))
        return out if out > 0.03 else 0.0

    def _scene(self, world: World) -> list[Element]:
        return self._flat(world) if world.place is None else self._place(world)

    # -- a lit place
    def sources(self, p: Place) -> list[P3]:
        """The lamps that are seen best: in the picture, not in its middle, neither far nor over the camera."""
        if self.where is not None:
            if any(len(s) != 3 for s in self.where):
                raise ValueError("sparks= in a place are (x, y, z) in its metres: x to the right, y up, z away")
            return [tuple(map(float, s)) for s in self.where]
        from vectorframes.weather import _between

        good: list[tuple[float, P3]] = []
        for f in (f for s in p.sheets if s.seen and not s.move for f, c in s.body if isinstance(c, Glow)):
            q = tuple(sum(v[c] for v in f) / len(f) for c in range(3))
            v = p.space._view(q)
            if v[2] < 1.5 or q[1] < 0.8:
                continue
            x, y = p.space._screen(v)
            if 0.06 * p.w < x < 0.94 * p.w and 0.14 * p.h < y < 0.66 * p.h:
                crowd = sum(abs(x - p.space.point(_at(g.x, 0), 0, _at(g.z, 0))[0]) < 0.17 * p.w for g in p.figures)      # not on somebody's face
                good.append((abs(v[2] - 5) + 5 * abs(y / p.h - 0.34) + 6 * crowd, q))
        clear = lambda q: not _between(p, p.eye, tuple(p.eye[c] + (q[c] - p.eye[c]) * 0.985 for c in range(3)))
        good = [g for g in sorted(good)[:24] if clear(g[1])]
        if not good:
            d = 5.0
            good = [(0.0, (d * p.space.s + 0.9 * p.space.c, 2.4, d * p.space.c - 0.9 * p.space.s))]
        first = min(good)[1]
        far = [g for g in good if math.dist(g[1], first) > 1.2]
        return [first, *([min(far)[1]] if far else [])]

    def _place(self, world: World) -> list[Element]:
        p, id = world.place, world.id
        assert p is not None
        dark, places = dark_light(p), self.sources(p)
        depth = lambda q: p.space._view(q)[2]
        near = sorted(depth(k.at) for k in world.lamps) or [5.0]
        cuts = [near[-1] * 0.72 + near[0] * 0.28, near[-1] * 0.36 + near[0] * 0.64]

        def wave(q: Place, k: int) -> None:
            """The lights further than the wave are off, those nearer are still on."""
            q.lamps = [m for m in q.lamps if depth(m.at) < cuts[k - 1]]
            q.sheets = [_off(s) if depth(s.body[0][0][0]) >= cuts[k - 1] else s for s in q.sheets]

        def off(q: Place) -> None:
            q.light, q.lamps, q.sheets = dark, [], [_off(s) for s in q.sheets]

        def flash(q: Place) -> None:
            off(q)
            q.lamps = [Lamp(s, "#ffd6a0", 6.5, 1.0, (0.0, -1.0, 0.0), 0.0) for s in places[:3]]

        worlds = [world.normal, *(world.again(f"w{k}", lambda q, k=k: wave(q, k)) for k in range(1, self.steps)), world.again("off", off)]
        for k, g in enumerate(worlds):
            g.opacity = shown(lambda t, k=k: self.stage(t) == k)
        out: list[Element] = list(worlds)
        if places:
            hot = world.again("hot", flash)                                    # the sparks are a lamp: they light walls and throw shadows
            hot.opacity = _Of(lambda t: 0.9 * self.spark(t) if self.stage(t) == self.steps else 0.0)
            out.append(hot)
        out.append(self._blind(id, world.w, world.h))

        def project(x: float, y: float, z: float, t: float) -> tuple[float, float, float] | None:
            eye = world.eye(t)
            if eye._view((x, y, z))[2] < 0.4:
                return None
            return eye.at(x, z, y)

        for i, s in enumerate(places):
            mine = [(t, 1.0 if j == 0 else 0.7) for j, t in enumerate(self.bursts) if j % len(places) == i or j == 0 and i < 2]
            out += self._jump(f"{id}_z{i}", mine, s, project, i)
        return out

    def _jump(self, id: str, times: list[tuple[float, float]], s: P3, project: Project, i: int) -> list[Element]:
        spot = lambda t: (project(*s, t) or (-999, -999, 1))
        side = 0.45 if i % 2 else -0.45
        other = lambda t: (project(s[0] + side, s[1] + 0.22, s[2], t) or (-999, -999, 1))[:2]
        light = lambda k: _Of(lambda t: round(k * max([0.0, *(min(1.0, (t + 0.034 - a) / 0.05) * math.exp(-(t - a) / 0.16) for a, _ in times if t + 1e-6 >= a)]), 3))
        halo = Ellipse(f"{id}_a", rx=1.0, fill=Gradient(((0, "#fff3d8", 0.95), (0.16, "#ffc47a", 0.6), (0.5, "#ff9a4a", 0.18), (1, "#ff8a3a", 0)), radial=True), x=_Of(lambda t: spot(t)[0]), y=_Of(lambda t: spot(t)[1]), opacity=light(1.0))
        halo.scale(_Of(lambda t: 1.05 * spot(t)[2]))
        return [Blend(f"{id}_l", [halo], "screen"), arc(f"{id}_e", [t for t, _ in times], lambda t: spot(t)[:2], other, dur=0.24, seed=self.seed + i), _shower(f"{id}_s", times, s, project, n=54, seed=self.seed * 13 + i, color="#ffb03a")]

    def _blind(self, id: str, w: float, h: float) -> Rect:
        """For an instant nothing is seen; then the eyes get used to it."""
        a = self.at[0] + 0.16 * (self.steps - 1)
        k = [Key(0, 0), Key(max(0.001, a), 0), Key(a + 0.034, 0.5, "hold"), Key(a + 1.1, 0, "smooth")]
        return Rect(f"{id}_blind", x=w / 2, y=h / 2, w=w, h=h, fill="#05071a", opacity=Anim(k))

    # -- a flat scene
    def _flat(self, world: World) -> list[Element]:
        id, w, h, floor = world.id, world.w, world.h, world.floor
        spots = [(0.72 * w, 0.3 * h)] if self.where is None else self.where
        if any(len(s) != 2 for s in spots):
            raise ValueError("sparks= in a flat scene are (x, y) in px")
        night = Rect(f"{id}_night", x=w / 2, y=h / 2, w=w, h=h, fill="#39427f", opacity=_Of(lambda t: 0.0 if self.lit(t) else 1.0 - 0.45 * self.spark(t)))
        out: list[Element] = [world.normal, Blend(f"{id}_dark", [night], "multiply"), self._blind(id, w, h)]
        metre = 0.3 * w
        for i, (x, y) in enumerate(spots):
            project = lambda a, b, c, t, x=x: (x + a * metre, floor - b * metre + 0.2 * c * metre, metre * (1 - 0.12 * c))
            mine = [(t, 1.0 if j == 0 else 0.7) for j, t in enumerate(self.bursts) if j % len(spots) == i or j == 0 and i < 2]
            out += self._jump(f"{id}_z{i}", mine, (0.0, max(0.05, (floor - y) / metre), 0.0), project, i)
        return out


__all__ = ["Blackout", "arc", "dark_light", "sparks"]
