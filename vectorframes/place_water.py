"""Water that rises in a lit place: a flood in a street, an office with water to the knees, a river that comes out of its bed. The surface has a height, and everything that is built comes out of it.

    p.flood(keys((0, 0), (3, 0.7, "smooth")))                                  # metres of water; it wets characters, reflects the place, and leaves foam where it touches
    p.afloat(box, x=0.6, z=4.2, tall=0.5, height=200)                          # an element that floats: it goes up with the water and rocks

places_gl.js paints it in a video, with reflections and with what is under it; here is the same water in flat shapes, for previews and SVG files. `weather("flood")` is all of it with its sky, its rain and its sound.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

from vectorframes.animation import Anim
from vectorframes.colour import mix
from vectorframes.elements import Element, Group, Path

if TYPE_CHECKING:
    from vectorframes.places import Place, Sheet, _Eye

P3 = tuple[float, float, float]
RIVER, MUD, CLEAN = "#5f9fae", "#a08a68", "#62b8c4"                            # rain water in a city, a river with earth, a pool


@dataclass
class Water:
    """level: metres over the floor, a number or an `Anim`; at 0 there is none. color: near the surface. murky: how soon what is under it stops being seen, 1 in some 40 cm. swell: metres of its waves.
    flow: metres per second in x and z at which its lines go. rain: 0 to 1, drops that draw rings on it."""

    level: Any = 0.4
    color: str = RIVER
    murky: float = 1.0
    swell: float = 0.015
    flow: tuple[float, float] = (0.25, -0.1)
    rain: float = 0.0
    foam: str = "#f4fbfb"

    def at(self, t: float) -> float:
        return max(0.0, self.level.value(t) if isinstance(self.level, Anim) else float(self.level))

    def wave(self, x: float, z: float, t: float) -> float:
        """The height of a wave at a point, in units of `swell`. The same three waves as the shader."""
        return 0.5 * math.sin(1.7 * x + 0.9 * z + 1.9 * t) + 0.3 * math.sin(-1.1 * x + 2.3 * z + 1.3 * t + 1) + 0.2 * math.sin(3.7 * x - 1.9 * z + 2.9 * t + 2)

    def data(self) -> dict[str, Any]:
        return {"color": self.color, "murky": self.murky, "swell": self.swell, "flow": self.flow, "rain": self.rain, "foam": self.foam}


class _Level(Anim):
    """How high something floats: on the water of its place, or on the floor while there is none."""

    def __init__(self, place: Place, x: Any, z: Any, draft: float, over: bool = False) -> None:
        super().__init__([])
        self.place, self.x, self.z, self.draft = place, x, z, draft

    def value(self, t: float) -> float:
        w, at = self.place.water, lambda v: v.value(t) if isinstance(v, Anim) else float(v)
        top = w.at(t) if w else 0.0
        return max(0.0, top + (w.swell * w.wave(at(self.x), at(self.z), t) if w and top > 0.02 else 0.0) - self.draft)


class _Rock(Anim):
    """How it rocks, in degrees: nothing until it floats."""

    def __init__(self, place: Place, draft: float, most: float, seed: int) -> None:
        super().__init__([])
        self.place, self.draft, self.most, self.seed = place, draft, most, seed

    def value(self, t: float) -> float:
        up = self.place.water.at(t) if self.place.water else 0.0
        free = max(0.0, min(1.0, (up - self.draft) / 0.08))
        return free * self.most * (0.65 * math.sin(1.5 * t + self.seed) + 0.35 * math.sin(2.4 * t + 2.1 * self.seed))


def flood(self: Place, level: Any = 0.4, color: str = RIVER, **kw: Any) -> Place:
    """Water in the place, `level` metres high: a number, or an `Anim` that rises and falls. Characters are wet up to there. murky, swell, flow, rain, foam as in `Water`."""
    self.water = Water(level, color, **kw)
    return self


def afloat(self: Place, el: Element, x: Any, z: Any, tall: float = 0.5, *, height: float = 200, draft: float | None = None, rock: float = 6.0, seed: int = 1) -> Place:
    """An element that floats on the water of `flood`: a crate, a duck, a sign with a word. Its origin is at the middle of its base and it is `height` px high, which are `tall` metres here.
    draft: metres of it that stay under the water (a quarter by itself). rock: degrees. x and z can be an `Anim`: the current carries it. It lies on the floor until the water lifts it."""
    under = tall * 0.25 if draft is None else draft
    box = Group(f"{el.id}_afloat", children=[el], rotation=_Rock(self, under, rock, seed))
    return self.stand(box, x, z, tall, y=_Level(self, x, z, under), height=height)


# ----------------------------------------------------------------------------- the vector painter
FAR, NEAR = 90.0, 0.35


def _patch(eye: _Eye, near: float, far: float, y: float) -> list[P3]:
    """What the camera sees of a level surface between two distances."""
    out = []
    for side, d in ((-1, near), (1, near), (1, far), (-1, far)):
        s = side * d * 0.75 / min(1.0, eye.f / 1080)
        out.append((eye.px + s * eye.c + d * eye.s, y, eye.pz + d * eye.c - s * eye.s))
    return out


def surface(place: Place, eye: _Eye, sheets: list[Sheet], t: float) -> list[Sheet]:
    """The sheets that come out of the water, cut at its height, and the water itself with its lines."""
    from vectorframes.places import Sheet, _cut

    w, y = place.water, place.water.at(t)
    if y < 0.003:
        return sheets
    if eye.eye <= y + 0.05:
        raise ValueError(f"the water is at {y:.2f} m and the eye of the camera at {eye.eye:.2f}: keep the level lower, or raise the camera")
    dry = lambda faces: [(q, c) for p, c in faces if (q := p if min(v[1] for v in p) >= y else _cut(p, (0, 1, 0), y))]
    out = [s if all(v[1] >= y for p, _ in s.body for v in p) else replace(s, body=b, marks=dry(s.marks)) for s in sheets if (b := dry(s.body))]
    r, lines = random.Random(5), []
    for _ in range(46):                                                        # flat strokes of light, longer with the distance, that the current carries
        d, u, long = 1.4 + 20 * r.random() ** 1.8, r.uniform(-1, 1), r.uniform(0.25, 0.9)
        side, k = ((u + (w.flow[0] * t) / (0.7 * d) + 1) % 2 - 1) * 0.62 * d, 0.8 + d * 0.09
        x, z = eye.px + side * eye.c + d * eye.s, eye.pz + d * eye.c - side * eye.s
        long *= k * (0.8 + 0.2 * math.sin(2 * t + 9 * u))
        lines.append(([(x, y, z), (x + long * 0.5, y, z - 0.032 * k), (x + long, y, z), (x + long * 0.5, y, z + 0.032 * k)], mix(w.color, r.choice((w.foam, w.foam, "#2f5f7c")), r.uniform(0.25, 0.6))))
    return [Sheet([(_patch(eye, NEAR, FAR, y), w.color)], marks=lines, casts=False, out=(0, 1, 0)), *out]


def before(place: Place, eye: _Eye, t: float, near: float, prefix: str) -> list[Element]:
    """The water between the camera and what stands at `near` metres: it covers what a figure has under the surface, and only that; or all of it if nobody stands there."""
    y, at = place.water.at(t), lambda v: v.value(t) if isinstance(v, Anim) else float(v)
    if y < 0.003 or near <= NEAR:
        return []
    who = [f for f in place.figures if abs(eye._view((at(f.x), 0.0, at(f.z)))[2] - near) < 0.05]
    patch = _patch(eye, NEAR, near, y)
    if who:
        x, z, half = at(who[0].x), at(who[0].z), who[0].tall * 0.6
        k = (eye.eye - y) / eye.eye                                             # the feet are seen through the surface at this part of the way
        a, b = eye.px, eye.pz
        side = [(x - half * eye.c, z + half * eye.s), (x + half * eye.c, z - half * eye.s)]
        patch = [(a + (u - a) * m, y, b + (v - b) * m) for (u, v), m in ((side[0], k), (side[1], k), (side[1], 1.0), (side[0], 1.0))]
    return [Path(f"{prefix}_wet", d=eye.outline(patch) or "M0 0", fill=place.light.lit(place.water.color), opacity=0.8)]


__all__ = ["CLEAN", "MUD", "RIVER", "Water", "afloat", "flood", "surface"]
