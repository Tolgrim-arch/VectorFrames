"""Gravity ends: the furniture of a lit place, its cars, its stones and its people come off the floor, turn in the air with their shadows under them, and fall back when it returns.

    free = spectacle("zero-gravity", "afternoon", at=1.0, until=4.2)       # until: the second at which everything falls; without it nothing falls
    room = scenery("classroom", free.light).stand(ana, "front", tall=1.5)
    scene.add(*free.over(room, s.duration), free.letters("SIN GRAVEDAD", y=360))
    scene.add(*free.around(s.duration, floor_, free.lift(cup), free.lift(phone)))      # a flat scene: what you lift, floats
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable
from typing import Any

from vectorframes.animation import Anim
from vectorframes.colour import mix, shadow
from vectorframes.elements import Element, Group, Outline, Path, Text
from vectorframes.places import Glow, Light, Place, _at, _box, _Eye, _meet
from vectorframes.spectacle import Spectacle
from vectorframes.weather import _Of, open_floor

FREE = {"arcade", "ambulance", "barrel", "basket", "beanbag", "bed", "bench", "bicycle", "bin", "bollard", "cabinet", "cactus", "campfire", "cat", "chair", "coffee_machine", "computer", "cone", "console", "cooler", "crate", "cup", "cushion", "desk",
        "desk_lamp", "easel", "fern", "fish_crate", "flask", "folded", "forklift", "fridge", "game", "gaming_chair", "gondola", "goods", "grinder", "handbag", "hydrant", "iv_stand", "log", "mannequin", "microscope", "monitor_cart", "mushrooms", "news_desk",
        "operating_table", "paper_lamp", "parasol", "patrol_car", "person", "plant", "plate", "postbox", "ramen", "register", "rock", "rowboat", "school_desk", "screen", "shoes", "signpost", "skull", "sofa", "spring_horse", "steamer", "stockpot", "stone_lantern", "stool",
        "stove", "studio_camera", "stump", "sushi", "table", "taxi", "television", "tent", "ticket_machine", "toilet", "toys", "toy_robot", "trolley", "tub", "tube_rack", "vase", "vending", "washer"}     # what stands on a floor or on something, and nobody screwed to it
G = 9.8


def ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


class Float:
    """The way of one thing: it waits `late`, rises `high` (metres or px), swings and turns slowly, and falls at `until` with weight and one bounce. g: gravity, in the same units."""

    def __init__(self, at: float, until: float | None, high: float, *, late: float = 0.0, slow: float = 2.4, turn: tuple[float, float, float] = (0, 0, 0), side: tuple[float, float] = (0, 0), g: float = G, seed: float = 0.0) -> None:
        self.at, self.until, self.high, self.slow, self.turn, self.side, self.g, self.q = at + late, until, high, slow, turn, side, g, seed
        self.lost = until is not None and self.at >= until
        top = self._up(until)[0] if until is not None and not self.lost else 0.0
        self.fall = math.sqrt(2 * max(0.0, top) / g)                            # seconds in the air when it falls

    @property
    def lands(self) -> float | None:
        return None if self.until is None or self.lost else self.until + self.fall

    def _up(self, t: float) -> tuple[float, float]:
        """How high it is, and how much it has turned, from 0 on."""
        u = t - self.at
        if u <= 0:
            return 0.0, 0.0
        k = ease(u / self.slow)
        return max(0.0, self.high * (0.86 * k + 0.14 * (1 - math.exp(-u / 6))) + 0.07 * self.high * k * math.sin(1.25 * u + self.q)), u - 1.1 * (1 - math.exp(-u / 1.1))

    def now(self, t: float) -> tuple[float, float, float, float, float, float]:
        """Height, sideways, forward, and the three turns in degrees."""
        if self.lost:
            return 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        if self.until is None or t < self.until:
            y, w = self._up(t)
            k = ease((t - self.at) / (self.slow * 1.6))
            return y, self.side[0] * k, self.side[1] * k, *(v * w for v in self.turn)
        y0, w0 = self._up(self.until)
        u, k0 = t - self.until, ease((self.until - self.at) / (self.slow * 1.6))
        if u < self.fall:
            v = u / max(1e-6, self.fall)
            back = 1 - v ** 1.5
            return y0 - self.g * u * u / 2, self.side[0] * k0 * back, self.side[1] * k0 * back, *(_home(a * w0, 1 - ease(v)) for a in self.turn)
        b, hop = u - self.fall, 0.20 * self.fall                                # one bounce, small
        up = self.g * b * (2 * hop - b) / 2 if b < 2 * hop else 0.0
        return up, 0.0, 0.0, 0.0, 0.0, 0.0

    def way(self, t: float) -> tuple[float, float, float, float, float, float]:
        """The same in the order of `Place.let`: x, y, z and the turns."""
        y, x, z, *turn = self.now(t)
        return x, y, z, *turn


def _home(angle: float, k: float) -> float:
    """What is left of a turn when it goes to the nearest whole one."""
    whole = 360 * round(angle / 360)
    return whole + (angle - whole) * k if k > 0 else 0.0


class ZeroGravity(Spectacle):
    """Everything floats. at: the second at which gravity ends; until: the one at which it comes back. things: how many things of the place rise, the nearest first. high: how much, 1 normal.
    people: whether the characters rise too. only: names of furniture ("chair", "taxi"), or a function (name, size) -> bool."""

    kind = "zero-gravity"
    at_by_default = 0.8

    def __init__(self, when: str | Light = "morning", *, at: float | None = None, until: float | None = None, things: int = 26, high: float = 1.0, people: bool = True, only: Any = None, seed: int = 1) -> None:
        super().__init__(when, at=at, seed=seed)
        if until is not None and until < self.at + 1.2:
            raise ValueError("until: at least 1.2 s after `at`; before that nothing has left the floor")
        self.until, self.things, self.high, self.people, self.only = until, things, high, people, only
        self.floats: list[Float] = []
        self._letters = 0

    # -- a lit place
    def choose(self, place: Place) -> list[tuple[int, tuple[float, ...], float]]:
        """The things of the place that can rise and are seen: (number of the piece, its box in metres, its distance), the nearest first."""
        eye, out = _Eye(place.space, (0, 0, 0, 0, 1)), []
        lamps = {k.at for k in place.lamps if k.level is None}
        for i, (name, (a, b)) in enumerate(place.pieces):
            q = [v for s in place.sheets[a:b] if s.seen for f, _ in s.body for v in f]
            if not q or i in place.loose or any(s.move for s in place.sheets[a:b]):
                continue
            lo, hi = tuple(min(v[c] for v in q) for c in range(3)), tuple(max(v[c] for v in q) for c in range(3))
            size = max(h - l for l, h in zip(lo, hi, strict=True))
            if self.only is not None:
                ok = self.only(name, size) if callable(self.only) else name in self.only
            else:
                ok = name in FREE or name == "box" and self._rests(place, lo, hi, size)
            if not ok or size > 6 or any(all(l - 0.25 < v < h + 0.25 for l, h, v in zip(lo, hi, k, strict=True)) for k in lamps) and self.only is None:
                continue                                                       # a lamp that is on stays: its light would not go with it
            line = "".join(eye.outline(f) for s in place.sheets[a:b] for f, _ in s.body)
            near = min(eye._view(v)[2] for v in q)
            if line and near > 1.6 and near < 26 and _meet(_box(line), (0, 0, place.w, place.h)):
                out.append((i, (*lo, *hi), near))
        return sorted(out, key=lambda v: v[2])[:self.things]

    @staticmethod
    def _rests(place: Place, lo: tuple, hi: tuple, size: float) -> bool:
        """Whether a plain box is something small on a table or on the floor: a keyboard, a book, a parcel."""
        if not 0.08 < size < 0.7:
            return False
        if abs(lo[1]) < 0.02:
            return min(h - l for l, h in zip(lo, hi, strict=True)) > 0.12
        for name, (a, b) in place.pieces:
            if name in ("table", "desk", "school_desk", "counter", "cabinet", "news_desk"):
                q = [v for s in place.sheets[a:b] for f, _ in s.body for v in f]
                if q and all(min(v[c] for v in q) - 0.05 < lo[c] and hi[c] < max(v[c] for v in q) + 0.05 for c in (0, 2)) and abs(max(v[1] for v in q if min(v2[1] for v2 in q) <= v[1]) - lo[1]) < 0.06:
                    return True
        return False

    def prepare(self, place: Place, dur: float) -> None:
        r = random.Random(self.seed)
        roof = min((max(v[1] for s in place.sheets[a:b] for f, _ in s.body for v in f) for n, (a, b) in place.pieces if n == "room"), default=1e9) - 0.25 if place.inside else 1e9
        chosen = self.choose(place)
        if not place.inside and self.only is None:
            chosen += self._pebbles(place, max(0, 15 - len(chosen)), r)
        self.floats = []
        first = min((c[2] for c in chosen), default=0.0)
        for i, (x0, y0, z0, x1, y1, z1), far in chosen:
            size = max(x1 - x0, y1 - y0, z1 - z0)
            light = 1 / (0.55 + size)                                          # what is small rises before, higher and turns more
            up = self.high * r.uniform(0.55, 1.0) * (0.75 + 0.75 * light) + 0.45 * min(y0, 1.2)
            room = roof - y1 - 0.12 * size
            up = max(0.05, min(up, room))
            spin = tuple(r.choice((-1, 1)) * r.uniform(0.45, 1.0) * (6 + 24 * light) * k for k in (0.8, 1.0, 1.0))
            f = Float(self.at, self.until, up, late=0.04 * min(12.0, far - first) + 0.07 * size + r.uniform(0, 0.2), slow=1.5 + 0.4 * min(size, 3), turn=spin, side=(r.uniform(-0.22, 0.22), r.uniform(-0.18, 0.12)), seed=r.uniform(0, 6))
            self.floats.append(f)
            place.let(i, _solid(f.way, ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)), reach=up + 0.6)
        if self.people:
            for k, who in enumerate(place.figures):
                if isinstance(who.y, Anim):
                    continue                                                   # it already has its own way
                y = who.y
                up = min(self.high * r.uniform(0.42, 0.62), roof - who.tall * 1.1 - y)
                f = Float(self.at, self.until, max(0.05, up), late=0.12 + 0.12 * k, slow=1.7, turn=(0, 0, 0), seed=1.0 + k)
                self.floats.append(f)
                way = 1 if k % 2 else -1
                who.y = _Of(lambda t, f=f, y=y: y + f.now(t)[0])
                who.roll = _Of(lambda t, f=f, way=way: way * 13 * min(1.0, f.now(t)[0] / max(0.05, f.high)) * math.sin(0.75 * max(0.0, t - f.at) + 0.35))

    def _pebbles(self, place: Place, n: int, r: random.Random) -> list[tuple[int, tuple[float, ...], float]]:
        """Stones of the colour of the floor, that lay on it and nobody had seen."""
        floor = next((c for s in place.sheets for f, c in s.body if all(abs(v[1]) < 0.06 for v in f) and not isinstance(c, Glow)), "#b7a48e")
        out, taken = [], [(_at(f.x, 0), _at(f.z, 0)) for f in place.figures]
        for x, z in open_floor(place, n * 3, near=2.6, far=11, seed=self.seed + 3) if n else ():
            if len(out) >= n:
                break
            if any(math.hypot(x - a, z - b) < 0.5 for a, b in taken):
                continue
            taken.append((x, z))
            s, color = r.uniform(0.09, 0.24), mix(shadow(floor, 0.3), r.choice(("#8f8791", "#a98f78", floor)), 0.45)
            low = [(x + math.cos(math.tau * k / 6 + s) * s * 0.5 * r.uniform(0.8, 1.1), 0.004, z + math.sin(math.tau * k / 6 + s) * s * 0.5 * r.uniform(0.8, 1.1)) for k in range(6)]
            tip = (x + r.uniform(-0.1, 0.1) * s, s * r.uniform(0.5, 0.8), z)
            mid = [((a + tip[0]) / 2 + (a - x) * 0.32, tip[1] * 0.62, (c + tip[2]) / 2 + (c - z) * 0.32) for a, _, c in low]
            with place.thing("pebble") as piece:
                for k in range(6):
                    j = (k + 1) % 6
                    away = lambda p: tuple(sum(v[c] for v in p) / 3 - (x, tip[1] * 0.4, z)[c] for c in range(3))  # noqa: B023
                    for f, tone in (((low[k], low[j], mid[k]), 0.10), ((low[j], mid[j], mid[k]), 0.0), ((mid[k], mid[j], tip), -0.14)):
                        place.add((list(f), shadow(color, tone) if tone > 0 else mix(color, "#ffffff", -tone)), out=away(f))
            out.append((piece, (x - s / 2, 0.0, z - s / 2, x + s / 2, tip[1], z + s / 2), math.hypot(x, z)))
        return out

    # -- a flat scene
    def lift(self, el: Element, *, high: float = 230, turn: float | None = None, late: float | None = None, seed: int | None = None) -> Group:
        """An element of yours that floats, in px, from where it stands. In a flat scene, or over any other. turn: degrees per second."""
        self._letters += 1
        r = random.Random((self.seed if seed is None else seed) * 101 + self._letters)
        x, y = el.x, el.y
        if isinstance(x, Anim) or isinstance(y, Anim):
            raise ValueError(f"{el.id!r} moves by itself: put it in a Group that stands still, Group('box', x=..., y=..., children=[...]), and lift the group")  # noqa: TRY004
        f = Float(self.at, self.until, high * self.high * r.uniform(0.75, 1.2), late=r.uniform(0.0, 0.45) if late is None else late, slow=1.7, turn=(0, 0, r.choice((-1, 1)) * r.uniform(5, 13) if turn is None else turn), side=(r.uniform(-34, 34), 0), g=G * 330 * 0.8, seed=r.uniform(0, 6))
        self.floats.append(f)
        el.x = el.y = 0.0
        return Group(f"{el.id}_float", x=_Of(lambda t: x + f.now(t)[1]), y=_Of(lambda t: y - f.now(t)[0]), rotation=_Of(lambda t: f.now(t)[5]), children=[el])

    def letters(self, text: str, x: float = 540, y: float = 380, size: float = 150, *, id: str = "zg", high: float = 120, **style: Any) -> Group:
        """A word whose letters come apart in the air and fall back into the word. The style is that of `Text` (fill, weight, family...)."""
        from vectorframes.captions import measure

        wide = lambda s: measure(s, size, style.get("weight", 900), style.get("family", "Inter")) if s else 0.0
        left, out = x - wide(text) / 2, []
        for k, c in enumerate(text):
            if c != " ":
                out.append(self.lift(Text(f"{id}_{k}", text=c, x=left + (wide(text[:k]) + wide(text[:k + 1])) / 2, y=y, size=size, **{"weight": 900, **style}), high=high))
        return Group(id, children=out)

    # -- the air
    def front(self, dur: float, id: str) -> list[Element]:
        """Dust that nobody had seen, going up everywhere."""
        r, k = random.Random(self.seed + 9), self.w / 1080
        rows = [(r.uniform(0, self.w), r.uniform(self.horizon, self.h * 1.05), r.uniform(2.2, 6.5) * k, r.uniform(0, 6), r.uniform(0.0, 0.8)) for _ in range(46)]

        def draw(t: float) -> str:
            out = []
            for x, y, s, q, late in rows:
                u = t - self.at - late
                if u <= 0:
                    continue
                grow = min(1.0, u / 0.5)
                up = (70 + 26 * s) * k * (u - 0.8 * (1 - math.exp(-u / 0.8)))
                if self.until is not None and t > self.until:
                    v = t - self.until
                    up, grow = up - 900 * k * v * v, grow * max(0.0, 1 - v / 0.45)
                if grow <= 0.02:
                    continue
                px, py, z = x + 16 * k * math.sin(0.9 * u + q), y - up % (self.h * 0.9), s * grow
                out.append(f"M{px - z:.1f} {py:.1f}a{z:.1f} {z:.1f} 0 1 1 {2 * z:.1f} 0a{z:.1f} {z:.1f} 0 1 1 {-2 * z:.1f} 0Z")
            return "".join(out) or "M0 0"

        return [Path(f"{id}_motes", d=Outline(draw), fill=mix(self.light.lit("#fff3d6"), "#ffffff", 0.3), opacity=0.62)]

    def landings(self, dur: float) -> list[tuple[float, float]]:
        """The seconds at which things hit the floor and how hard, from 0 to 1, for the sound."""
        return sorted((f.lands, min(1.0, f.fall / 0.5)) for f in self.floats if f.lands is not None and f.lands < dur)


def _solid(way: Callable[[float], tuple[float, ...]], half: tuple[float, ...]) -> Callable[[float], tuple[float, ...]]:
    """How a thing of a place moves, x, y, z and its turns: it never goes through the floor, although it turns. half: half of its size."""
    def at(t: float) -> tuple[float, ...]:
        x, y, z, a, b, c = way(t)
        ca, cc = math.cos(math.radians(a)), math.cos(math.radians(c))
        low = half[2] * abs(math.sin(math.radians(a))) + half[0] * abs(math.sin(math.radians(c))) - half[1] * (1 - abs(ca * cc))      # how much its lowest corner goes down when it turns
        return x, max(y, low), z, a, b, c

    return at


__all__ = ["FREE", "Float", "ZeroGravity"]
