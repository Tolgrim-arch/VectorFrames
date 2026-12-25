"""Celebration and money over any scene: confetti, fireworks, a rain of coins, a rain of banknotes. Things fall in the metres of the place, pass behind walls and people, land on the floor, on tables and on roofs, and stay there.

    from vectorframes.celebration import celebration
    party = celebration("confetti", "night", shots=(0.4,))                      # cannons at 0.4 s, and it rains from then on
    stall = scenery("noodle-stall", party.light).stand(ana, "guest", tall=1.5)
    scene.add(*party.over(stall, s.duration, camera))                           # a lit 3D place
    scene.add(*party.around(s.duration, title, hero, floor=1500))               # any other scene: a sky behind the elements, the pieces behind and in front of them
    party.sound(design, s.start, s.duration)                                    # pops, whistles, booms and every coin that lands, in sound_design.py

Fireworks: `fireworks.py`. Coins and banknotes: `money.py`. Sound: `celebration_sound.py`. Skill: vf-celebration.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from typing import Any

from vectorframes.animation import Anim, Key, keys
from vectorframes.colour import mix
from vectorframes.elements import Element, Extent, Group
from vectorframes.places import CLOUDS, Camera, Light, Place, _at, _Eye, dot, moment, normal, unit

W, H = 1080, 1920
P3 = tuple[float, float, float]
PARTY = ("#e8604f", "#f6bd3f", "#4fae9f", "#4d86cf", "#ef86a6", "#fff3dc")         # coral, gold, teal, blue, pink, cream
NONE = "M0 0"
STEP = 1 / 60                                                                   # seconds between two states of the simulation


# ----------------------------------------------------------------------------- what is computed on each frame
class _Swarm(Element):
    """Many things in few nodes: each slot is a path with its own paint, written again on every frame. crowd.rows(k, t) gives, for its slice k, the attributes that change."""

    def __init__(self, id: str, crowd: Any, k: int, slots: Sequence[dict[str, Any]], opacity: Any = 1.0) -> None:
        super().__init__(id, opacity=opacity)
        self.crowd, self.k, self.slots = crowd, k, list(slots)

    def _local_box(self) -> Extent:
        return 0.0, 0.0, float(self.crowd.w), float(self.crowd.h)

    def vary(self, t: float) -> dict[str, str]:
        return self.crowd.rows(self.k, t)

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        now, out = self.vary(t), []
        for i, s in enumerate(self.slots):
            at = {"d": NONE, **s}
            at.update({a: now[f"_{i}|{a}"] for a in ("d", "fill", "opacity") if f"_{i}|{a}" in now})
            out.append(f'<path id="{prefix}{self.id}_{i}" ' + " ".join(f'{a}="{v}"' for a, v in at.items()) + "/>")
        return "".join(out)


class View:
    """The camera at one moment. `see` gives the pixels of a point and how a small step from it is seen."""

    def __init__(self, place: Place, cam: Sequence[float]) -> None:
        self.eye = _Eye(place.space, cam)
        self.c, self.s, self.f, self.px, self.py, self.pz = self.eye.c, self.eye.s, self.eye.f, self.eye.px, self.eye.eye, self.eye.pz

    def depth(self, x: float, z: float) -> float:
        return (x - self.px) * self.s + (z - self.pz) * self.c

    def see(self, p: Sequence[float]) -> tuple[float, float, float, float, float] | None:
        """x, y and px per metre, and the two slopes that `step` needs; None behind the camera."""
        a, b = p[0] - self.px, p[2] - self.pz
        z = a * self.s + b * self.c
        if z < 0.35:
            return None
        m, u, v = self.f / z, (a * self.c - b * self.s) / z, (p[1] - self.py) / z
        return self.eye.cx + self.f * u, self.eye.horizon - self.f * v, m, u, v

    def step(self, o: Sequence[float], at: Sequence[float]) -> tuple[float, float]:
        """Px of a small vector `o` that starts at the point seen as `at`: the exact perspective, as a straight line."""
        far = o[0] * self.s + o[2] * self.c
        return at[2] * (o[0] * self.c - o[2] * self.s - at[3] * far), -at[2] * (o[1] - at[4] * far)

    def back(self, x: float, y: float, z: float) -> P3:
        """The point at `z` metres of depth that is seen at the pixel (x, y)."""
        a, b = (x - self.eye.cx) / self.f * z, (self.eye.horizon - y) / self.f * z
        return self.px + a * self.c + z * self.s, self.py + b, self.pz + z * self.c - a * self.s


# ----------------------------------------------------------------------------- where things land
class Ground:
    """The highest surface under each point of a place: floor, tables, awnings, roofs. top: nothing above it counts (the ceiling of a room)."""

    CELL = 0.11

    def __init__(self, place: Place | None, top: float = 99.0, far: float = 15.0) -> None:
        self.base: dict[tuple[int, int], float] = {}
        if place is None:
            return
        sp, C = place.space, self.CELL
        for s in place.sheets:
            if not s.seen or s.move:
                continue
            for p, _ in s.body:
                ys = [q[1] for q in p]
                if max(ys) < 0.03 or max(ys) > top:
                    continue
                n = normal(p)
                if abs(n[1]) < 0.55:
                    continue
                x0, x1, z0, z1 = min(q[0] for q in p), max(q[0] for q in p), min(q[2] for q in p), max(q[2] for q in p)
                flat = [(q[0], q[2]) for q in p]
                for i in range(max(-120, math.floor(x0 / C)), min(120, math.ceil(x1 / C)) + 1):
                    x = i * C
                    for j in range(max(4, math.floor(z0 / C)), min(int(far / C), math.ceil(z1 / C)) + 1):
                        z = j * C
                        if x0 <= x <= x1 and z0 <= z <= z1 and x * sp.s + z * sp.c > 0.5 and _holds(flat, x, z):
                            y = p[0][1] - (n[0] * (x - p[0][0]) + n[2] * (z - p[0][2])) / n[1]
                            if y > self.base.get((i, j), 0.0):
                                self.base[i, j] = y

    def at(self, x: float, z: float) -> float:
        return self.base.get((round(x / self.CELL), round(z / self.CELL)), 0.0)


def _holds(p: Sequence[tuple[float, float]], x: float, z: float) -> bool:
    inside = False
    for (ax, az), (bx, bz) in zip(p, [*p[1:], p[0]], strict=True):
        if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
            inside = not inside
    return inside


def ceiling(place: Place) -> float:
    """The height of the ceiling of a room; 99 under the open sky."""
    if not place.inside:
        return 99.0
    ys = [min(q[1] for q in p) for s in place.sheets if s.seen for p, _ in s.body if abs(normal(p)[1]) > 0.98 and min(q[1] for q in p) > 2.1]
    return min(ys, default=2.7)


def turned(v: P3, axis: P3, a: float) -> P3:
    """A vector turned `a` radians around an axis of length 1."""
    c, s, k = math.cos(a), math.sin(a), dot(v, axis) * (1 - math.cos(a))
    x, y, z = axis
    return v[0] * c + (y * v[2] - z * v[1]) * s + x * k, v[1] * c + (z * v[0] - x * v[2]) * s + y * k, v[2] * c + (x * v[1] - y * v[0]) * s + z * k


def toward(a: P3, b: P3, k: float) -> P3:
    return unit((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k)) if k < 0.999 else b


def _ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


# ----------------------------------------------------------------------------- the stage: one place, one camera, some seconds
class Stage:
    """What every crowd of pieces needs to know: the place, its ground, the camera, and into which depths the picture is cut so that walls and people cover what is behind them."""

    def __init__(self, place: Place, dur: float, camera: Camera | None = None, wind: float = 0.0, split: float | None = None, clear: Sequence[Extent] = ()) -> None:
        self.place, self.dur, self.camera, self.wind, self.light = place, dur, camera or Camera(), wind, place.light
        self.w, self.h, self.top = place.w, place.h, ceiling(place)
        self.ground = Ground(place, min(self.top - 0.3, 99.0))
        self.zoom = None                                                        # a camera that only comes nearer: the pieces are painted once and the whole layer grows
        if isinstance(self.camera.zoom, Anim) and not any(isinstance(v, Anim) for v in (self.camera.x, self.camera.y, self.camera.z, self.camera.turn)):
            self.zoom, self.camera = self.camera.zoom, replace(self.camera, zoom=1.0)
        less = min((self.zoom.value(dur * i / 8) for i in range(9)), default=1.0) if self.zoom else 1.0
        self.edge = 90 + 0.5 * max(self.w, self.h) * max(0.0, 1 / max(0.2, less) - 1)          # px around the picture where pieces are still painted
        self.home = View(place, self.camera.at(0.0))
        self._now: tuple[float, View] | None = None
        ts = [dur * i / 6 for i in range(7)]
        near = [min(View(place, self.camera.at(t)).depth(_at(f.x, t), _at(f.z, t)) for t in ts) for f in place.figures]
        self.split = split if split is not None else min(near, default=0.0)        # who is nearer than this goes in front of the figures
        deep = max((max(self.home.depth(q[0], q[2]) for q in p) for s in place.sheets if s.seen for p, _ in s.body), default=14.0) if place.inside else 14.0
        self.far = min(14.0, deep - 0.3)
        self.cuts = self._cuts()
        self.clear = [*self._faces(), *clear]

    def covers(self, q: Piece) -> bool:
        """Whether a piece passes in front of a face: that one does not fall."""
        for i in range(0, len(q.path), 5) if self.clear else ():
            p = q.path[i]
            if self.home.depth(p[0], p[2]) < self.split and (at := self.home.see(p)) and any(a < at[0] < c and b < at[1] < d for a, b, c, d in self.clear):
                return True
        return False

    def _faces(self) -> list[Extent]:
        """The heads of the figures in the picture, in px, wherever they walk."""
        out = []
        for f in self.place.figures:
            seen = [(at, f.tall * at[2]) for i in range(5) if (at := self.home.see((_at(f.x, self.dur * i / 4), _at(f.y, self.dur * i / 4), _at(f.z, self.dur * i / 4))))]
            if seen:
                out.append((min(a[0] - 0.27 * m for a, m in seen), min(a[1] - 1.06 * m for a, m in seen), max(a[0] + 0.27 * m for a, m in seen), max(a[1] - 0.44 * m for a, m in seen)))
        return out

    def _cuts(self) -> list[tuple[float, float]]:
        """The slices of depth (from, to), the farthest first."""
        edges = sorted({0.0, *(e for e in (9.0, 6.6, 4.8, 3.2) if e < self.far and abs(e - self.split) > 0.7), *([self.split] if self.split else [])}, reverse=True)
        return list(zip(edges, [99.0, *edges], strict=False))

    def framed(self, id: str, layer: list[Element]) -> list[Element]:
        """A layer of pieces under the zoom of the camera."""
        if self.zoom is None or not layer:
            return layer
        x, y = self.place.space.cx, self.place.space.horizon
        return [Group(id, x=x, y=y, children=[Group(f"{id}_in", x=-x, y=-y, children=layer)]).scale(self.zoom)]

    def view(self, t: float) -> View:
        if self._now is None or self._now[0] != t:
            self._now = (t, View(self.place, self.camera.at(t)))
        return self._now[1]

    def slice(self, d: float) -> int:
        for k, (lo, _) in enumerate(self.cuts):
            if d >= lo:
                return k
        return len(self.cuts) - 1

    def somewhere(self, r: random.Random, near: float = 1.7, dense: float = 1.25, wide: float = 0.6) -> P3:
        """A point over the picture, from which something falls: just above its upper edge, or under the ceiling."""
        d = near + (self.far - near) * r.random() ** dense
        side = (r.random() * 2 - 1) * wide * self.w / self.home.f * d
        y = self.home.py + d * self.home.eye.horizon / self.home.f + 0.25
        h = self.home
        return h.px + side * h.c + d * h.s, min(y, self.top - 0.06), h.pz + d * h.c - side * h.s


# ----------------------------------------------------------------------------- confetti
@dataclass
class Piece:
    born: float
    p: P3
    v: P3
    size: float
    kind: int = 0
    paint: int = 0
    path: list[P3] = field(default_factory=list)
    land: float = 1e9
    seed: float = 0.0


class Paper:
    """Confetti: papers that turn over as they fall, some streamers, and what they leave on the floor."""

    SHAPES = (((-1, -0.62), (1, -0.62), (1, 0.62), (-1, 0.62)), ((-1, -0.62), (1, -0.62), (1, 0.62), (-1, 0.62)), tuple((0.8 * math.cos(math.tau * i / 8), 0.8 * math.sin(math.tau * i / 8)) for i in range(8)), ((-0.9, -0.7), (0.9, -0.7), (0, 0.85)))

    def __init__(self, stage: Stage, *, strength: float = 0.6, shots: Sequence[float] = (), rain: tuple[float | None, float | None] | None = (None, None), colors: Sequence[str] = PARTY, bursts: Sequence[tuple[float, Extent, int]] = (), size: float = 1.0, seed: int = 1) -> None:
        self.stage, self.w, self.h, r = stage, stage.w, stage.h, random.Random(seed)
        li = stage.light
        glad = lambda c: mix(li.lit(c), c, 0.45 if li.name == "night" else 0.25)           # a party keeps its colours at night
        self.tones = [t for c in colors for t in (mix(glad(c), "#ffffff", 0.12), glad(c), mix(glad(c), li.shaded(c), 0.7))]
        self.pieces: list[Piece] = []
        self.pops = [t for t in shots if t < stage.dur]
        n = len(colors)
        paper = lambda t, p, v, k=1.0: self.pieces.append(Piece(t, p, v, 0.052 * size * k * r.uniform(0.75, 1.25), r.randrange(4), r.randrange(n), seed=r.random()))
        if rain is not None:
            a, b = rain
            room = stage.top < 50
            begin, end = (-(3.0 if room else 6.5) if a is None else a), stage.dur if b is None else min(b, stage.dur)
            for i in range(round((end - begin) * 85 * strength * (0.75 if room else 1.0))):
                paper(begin + (end - begin) * (i + r.random()) / max(1, round((end - begin) * 85 * strength * (0.75 if room else 1.0))), stage.somewhere(r), (0, -1.5, 0))
        self.curls: list[tuple[Piece, float, float]] = []
        for t in self.pops:
            d = max(1.9, min(5.2, (stage.split or 4.4) - 0.25))
            for side in (-1, 1):
                v = stage.home
                foot = v.back(v.eye.cx + side * 0.56 * self.w, v.eye.horizon, d)
                foot = (foot[0], 0.35, foot[2])
                for _ in range(round(150 * strength ** 0.7)):
                    up, inward, speed = math.radians(r.gauss(68, 9)), side * -1, r.uniform(5.5, 15.5) * (0.62 if stage.top < 50 else 1.0)
                    across, away = math.cos(up) * speed * inward, r.gauss(0.6, 1.5)
                    paper(t + r.random() ** 2 * 0.09, foot, (across * v.c + away * v.s, math.sin(up) * speed, away * v.c - across * v.s))
                back = (foot[0] + 0.8 * v.s, foot[1], foot[2] + 0.8 * v.c) if stage.split else foot      # streamers pass behind whoever stands there: a face is never covered
                for _ in range(6 if stage.top > 50 else 3):
                    up, speed = math.radians(r.gauss(66, 8)), r.uniform(10, 15.5) * (0.62 if stage.top < 50 else 1.0)
                    across, away = -side * math.cos(up) * speed, abs(r.gauss(0.3, 0.6))
                    self.curls.append((Piece(t, back, (across * v.c + away * v.s, math.sin(up) * speed, away * v.c - across * v.s), 0.062 * size, paint=r.randrange(n), seed=r.random()), r.uniform(0.045, 0.075), r.uniform(13, 19)))
        for t, box, many in bursts:
            for _ in range(many):
                x, y = r.uniform(box[0], box[2]), r.uniform(box[1], box[3])
                out = ((x - (box[0] + box[2]) / 2) / max(60, box[2] - box[0]) * 9 + r.gauss(0, 1.5), (r.uniform(0.5, 6.0)), r.gauss(-0.1, 0.7))
                v = stage.home
                paper(t + r.random() * 0.05, v.back(x, y, 2.7 + r.uniform(-0.3, 0.3)), (out[0] * v.c + out[2] * v.s, out[1], out[2] * v.c - out[0] * v.s), 0.72)
        for q in [*self.pieces, *(c[0] for c in self.curls)]:
            self._fall(q, r.uniform(1.3, 2.1), r.uniform(1.7, 2.6))
        self.pieces = [q for q in self.pieces if not stage.covers(q)]
        self._t: tuple[float, list[list[list[str]]]] | None = None

    def _fall(self, q: Piece, slow: float, drag: float) -> None:
        """Thrown, stopped by the air, and down at its own pace until something holds it."""
        (x, y, z), (vx, vy, vz), g, t = q.p, q.v, self.stage.ground, q.born
        k, wind = math.exp(-drag * STEP), self.stage.wind
        while t < self.stage.dur + STEP:
            q.path.append((x, y, z))
            vx, vy, vz = wind + (vx - wind) * k, -slow + (vy + slow) * k, vz * k
            nx, nz = x + vx * STEP, z + vz * STEP
            under = g.at(nx, nz)
            if y > self.stage.top - 0.05 and vy > 0:
                vy = 0.0
            if under > y + 0.25:                                               # a wall: it goes down along it
                nx, nz, vx, vz, under = x, z, 0.0, 0.0, g.at(x, z)
            x, z, y = nx, nz, y + vy * STEP
            t += STEP
            if y <= under + 0.012 and vy < 0:
                q.path.append((x, under + 0.012, z))
                q.land = t
                return

    def slots(self, k: int) -> list[dict[str, Any]]:
        dark = mix(self.stage.light.blue, "#1d2550", 0.7)
        return [{"fill": dark, "opacity": "0.26"}, *({"fill": c} for c in self.tones), {"fill": "#fffdf2"}]

    def rows(self, k: int, t: float) -> dict[str, str]:
        if self._t is None or self._t[0] != t:
            self._t = (t, self._paint(t))
        return {f"_{i}|d": "".join(d) or NONE for i, d in enumerate(self._t[1][k])}

    def _paint(self, t: float) -> list[list[list[str]]]:
        st = self.stage
        v, sun, glint = st.view(t), st.place.sun, len(self.tones) + 1
        out: list[list[list[str]]] = [[[] for _ in range(glint + 1)] for _ in st.cuts]
        e0, W0, H0 = -st.edge, self.w + st.edge, self.h + st.edge
        for q in self.pieces:
            u = t - q.born
            if u < 0 or not q.path:
                continue
            i = u / STEP
            down = t >= q.land
            x, y, z = q.path[min(int(i), len(q.path) - 1)]
            wave, near = 7.0 + 5 * q.seed, _ease((q.land - t) / 0.35) if q.land < 1e8 else 1.0
            if not down:                                                       # it swings as it falls, and arrives where it has to
                a = 0.10 * near * min(1.0, u * 2)
                x, z = x + a * math.sin(wave * 0.7 * u + 9 * q.seed), z + 0.6 * a * math.cos(wave * 0.6 * u + 5 * q.seed)
            at = v.see((x, y, z))
            if at is None or not (e0 < at[0] < W0 and e0 < at[1] < H0):
                continue
            yaw = 40 * q.seed
            U, V = (math.cos(yaw), 0.0, math.sin(yaw)), (-math.sin(yaw), 0.0, math.cos(yaw))
            if near > 0:                                                       # turning around a line that is not quite its own
                spin = (wave * u + 20 * q.seed) if q.land > 1e8 else (wave * (t - q.land))
                axis = unit((math.cos(yaw + 0.5), 0.35, math.sin(yaw + 0.5)))
                U, V = turned(U, axis, spin), turned(V, axis, spin)
                if near < 1:
                    U, V = toward((math.cos(yaw), 0.0, math.sin(yaw)), U, near), toward((-math.sin(yaw), 0.0, math.cos(yaw)), V, near)
            a, b = v.step(U, at), v.step(V, at)
            n = (U[1] * V[2] - U[2] * V[1], U[2] * V[0] - U[0] * V[2], U[0] * V[1] - U[1] * V[0])
            k, shine = st.slice(v.depth(x, z)), abs(dot(n, sun))
            slot = 1 + 3 * q.paint + (0 if shine > 0.7 else 1 if shine > 0.3 else 2)
            if not down and shine > 0.975:
                slot = glint
            s = q.size
            pts = [(at[0] + s * (a[0] * i + b[0] * j), at[1] + s * (a[1] * i + b[1] * j)) for i, j in self.SHAPES[q.kind]]
            out[k][slot].append(_poly(pts))
            high = y - st.ground.at(x, z)
            if not down and high < 0.8 and sun[1] < -0.2:                      # its shadow goes to meet it
                foot = v.see((x - sun[0] / sun[1] * high, y - high + 0.01, z - sun[2] / sun[1] * high))
                if foot:
                    e, g = v.step((s, 0, 0), foot), v.step((0, 0, s), foot)
                    out[k][0].append(_poly([(foot[0] + e[0] * i + g[0] * j, foot[1] + e[1] * i + g[1] * j) for i, j in ((-1, 0), (0, -1), (1, 0), (0, 1))]))
        for q, coil, turns in self.curls:
            self._curl(q, coil, turns, t, v, out)
        return out

    def _curl(self, q: Piece, coil: float, turns: float, t: float, v: View, out: list[list[list[str]]]) -> None:
        """A streamer: a ribbon in a spiral along the way that it has just flown."""
        u = t - q.born
        if u < 0:
            return
        head, last = min(u / STEP, len(q.path) - 1), len(q.path) - 1
        long = min(1.0, u * 3)
        line = []
        for i in range(20):
            j = max(0.0, head - i * 1.6 * long)
            x, y, z = q.path[int(j)]
            down = head >= last and i < (t - q.land) / STEP / 1.9 if q.land < 1e8 else False
            a = turns * 0.075 * i + 6 * q.seed
            wide = coil * (0.4 + 0.6 * min(1.0, i / 6)) * (1.0 if not down else 1.5)
            line.append((x + wide * math.cos(a) + (0 if long < 1 else (i - 10) * 0.018 * math.cos(9 * q.seed)), y + (0.0 if down else wide * 0.8 * math.sin(a) + i * 0.017 * long), z + wide * math.sin(a) * (1 if down else 0.5)))
        seen = [v.see(p) for p in line]
        if any(s is None for s in seen):
            return
        k = self.stage.slice(v.depth(line[0][0], line[0][2]))
        sides = [math.cos(turns * 0.075 * i + 6 * q.seed) > 0 for i in range(len(line) - 1)]
        i = 0
        while i < len(sides):                                                   # each stretch that shows the same side is one shape
            j = i
            while j < len(sides) and sides[j] == sides[i]:
                j += 1
            half = lambda s: q.size * s[2] * 0.45
            out[k][1 + 3 * q.paint + (0 if sides[i] else 2)].append(_poly([(s[0], s[1] - half(s)) for s in seen[i:j + 1]] + [(s[0], s[1] + half(s)) for s in reversed(seen[i:j + 1])]))
            i = j

    def layers(self, id: str) -> list[list[Element]]:
        return [[_Swarm(f"{id}_{k}", self, k, self.slots(k))] for k in range(len(self.stage.cuts))]


def _poly(p: Sequence[tuple[float, float]], whole: bool = False) -> str:
    """whole: in whole pixels, for what flies past; it is a third shorter."""
    n = 0 if whole else 1
    x, y = round(p[0][0], n), round(p[0][1], n)
    out = [f"M{x:g} {y:g}l"]
    for a, b in p[1:]:
        dx, dy = round(a - x, n), round(b - y, n)
        one, two = f"{dx:g}", f"{dy:g}"
        out.append(("" if one[0] == "-" or len(out) == 1 else " ") + one + ("" if two[0] == "-" else " ") + two)
        x, y = x + dx, y + dy
    return "".join(out) + "Z"


# ----------------------------------------------------------------------------- all together
KINDS: dict[str, tuple[tuple[str, ...], str]] = {                               # name: what else it answers to, what it is
    "confetti": (("confeti", "papelitos", "serpentinas", "lluvia de confeti", "canon de confeti"), "two cannons that shoot papers and streamers, and a rain of them that covers the floor"),
    "fireworks": (("fuegos artificiales", "fuegos", "pirotecnia", "cohetes"), "rockets that go up behind the roofs and open in seven forms; each one lights the whole place with its colour"),
    "coins": (("monedas", "lluvia de monedas", "oro"), "gold coins that fall, bounce, ring and make heaps on the floor"),
    "bills": (("billetes", "lluvia de billetes", "banknotes", "cash"), "banknotes that swing down as leaves and cover the floor"),
    "money": (("dinero", "lluvia de dinero", "plata", "jackpot"), "coins and banknotes together"),
    "party": (("fiesta", "celebracion", "celebration"), "fireworks behind and confetti in front"),
}


def kind_of(name: str) -> str:
    plain = lambda s: s.lower().strip().translate(str.maketrans("áéíóúüñ", "aeiouun")).replace("-", " ").replace("_", " ")
    for k, (others, _) in KINDS.items():
        if plain(name) in (k, *others):
            return k
    raise ValueError(f"no celebration {name!r}: use {', '.join(f'{k} ({o[0]})' for k, (o, _) in KINDS.items())}")


@dataclass
class Celebration:
    """A celebration at a moment of the day. Make it with `celebration(...)`."""

    kind: str
    light: Light
    strength: float
    shots: tuple[float, ...] | None
    at: float | None
    until: float | None
    colors: tuple[str, ...]
    sign: str
    wind: float
    seed: int = 1
    crowds: list[Any] = field(default_factory=list)                            # what the last scene had, for its sound
    show: Any = None                                                            # its fireworks
    indoors: bool = False

    def __post_init__(self) -> None:
        self._words: list[tuple[str, dict[str, Any]]] = []
        self._things: list[tuple[str, Element, float, int]] = []

    # -- what it does with your things
    def write(self, text: str, at: float, **kw: Any) -> Celebration:
        """A firework that opens as a word or a figure at `at`: write("1M", at=2.0, y=520, size=300, hold=1.4, color="#ffd76a"). Letters, figures and signs in capitals. What you leave out is chosen: in a place, the largest that the open sky lets us read whole."""
        if self.kind not in ("fireworks", "party"):
            raise ValueError(f"only fireworks write, not {self.kind!r}: use 'fireworks' or 'party'")
        self._words.append((text, {"at": at, **kw}))
        return self

    def reveal(self, el: Element, at: float, many: int = 0) -> Celebration:
        """Your element appears at `at` with a jump, out of a burst of pieces. Before `over` or `around`; do not add it to the scene."""
        return self._thing("in", el, at, many)

    def burst(self, el: Element, at: float, many: int = 0) -> Celebration:
        """Your element swells and becomes pieces at `at`: a price that turns into coins, a zero that turns into confetti. Before `over` or `around`; do not add it to the scene."""
        return self._thing("out", el, at, many)

    def _thing(self, way: str, el: Element, at: float, many: int) -> Celebration:
        if self.kind == "fireworks":
            raise ValueError("fireworks have no pieces for an element: use write(...), or the kind 'party'")
        if any(isinstance(getattr(el, k), Anim) for k in ("scale_x", "scale_y", "opacity", "x", "y")):
            raise ValueError(f"{el.id!r} already moves: put it inside a Group that stands still, and give that Group")
        self._things.append((way, el, at, many or {"coins": 46, "bills": 26, "money": 40}.get(self.kind, 110)))
        return self

    # -- building
    def _pieces(self, stage: Stage, id: str) -> list[list[Element]]:
        """The elements of each slice of depth, the farthest first."""
        from vectorframes.money import Bills, Coins

        k, layers = self.kind, [[] for _ in stage.cuts]
        bursts = [(at, _where(el), many) for _, el, at, many in self._things]
        rain = (self.at, self.until)
        self.crowds = []
        if k in ("confetti", "party"):
            shots = self.shots if self.shots is not None and k == "confetti" else ((0.35,) if self.at is None else (self.at,)) if k == "confetti" else ()
            first = min(shots, default=None)
            start = self.at if self.at is not None else None if first is None else max(0.0, first + 0.35)
            self.crowds.append(Paper(stage, strength=self.strength * (0.7 if k == "party" else 1.0), shots=shots, rain=(start, self.until), colors=self.colors or PARTY, bursts=bursts, seed=self.seed))
        if k in ("coins", "money"):
            self.crowds.append(Coins(stage, strength=self.strength * (0.7 if k == "money" else 1.0), rain=rain, bursts=bursts, sign=self.sign, color=self.colors[0] if self.colors else None, seed=self.seed))
        if k in ("bills", "money"):
            self.crowds.append(Bills(stage, strength=self.strength * (0.6 if k == "money" else 1.0), rain=rain, bursts=bursts if k == "bills" else (), sign=self.sign, color=self.colors[-1] if self.colors else None, seed=self.seed + 1))
        for i, c in enumerate(self.crowds):
            for mine, more in zip(layers, c.layers(f"{id}_p{i}"), strict=True):
                mine += more
        return layers

    def _tops(self) -> list[Element]:
        """The elements that are revealed or burst: over the pieces, so that letters are always read."""
        out: list[Element] = []
        for way, el, at, _ in self._things:
            q = max(0.001, at)
            box = _where(el)
            cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            size = keys((0, 0.001), (q, 0.001, "hold"), (q + 0.16, 1.14, "out"), (q + 0.30, 0.97, "sine_in_out"), (q + 0.42, 1, "sine_in_out")) if way == "in" else keys((0, 1), (max(0.001, q - 0.22), 1), (q - 0.05 if q > 0.06 else q, 0.9, "sine_in_out"), (q + 0.07, 1.3, "in"))
            seen = Anim([Key(0, 0.0), Key(q, 1.0, "hold")]) if way == "in" else Anim([Key(0, 1.0), Key(q + 0.07, 0.0, "hold")])
            out.append(Group(f"{el.id}_show", x=cx, y=cy, opacity=seen, children=[Group(f"{el.id}_still", x=-cx, y=-cy, children=[el])]).scale(size))
        return out

    def _sky(self, dur: float, id: str, horizon: float, w: float, h: float, gaps: Sequence[float] = (), room: Any = None) -> list[Element]:
        if self.kind not in ("fireworks", "party"):
            self.show = None
            return []
        from vectorframes.fireworks import Show

        self.show = Show(dur, light=self.light, shots=self.shots, strength=self.strength, colors=self.colors, words=self._words, horizon=horizon, w=w, h=h, gaps=gaps, room=room, seed=self.seed)
        return self.show.elements(id)

    # -- a whole scene
    def around(self, dur: float, *things: Element, floor: float = 1500, horizon: float | None = None, id: str = "c", background: Element | Sequence[Element] | None = None, clear: Sequence[Extent] = (), w: float = W, h: float = H) -> list[Element]:
        """The elements of a scene: a sky, the pieces that fall behind your things, your things, and those in front. floor: y of the ground at the feet of your things, where the pieces stay.
        background: your own elements in place of the sky. clear: boxes (x0, y0, x1, y1) before which nothing falls: a figure that has to be read; the faces of the characters of `irasuto` are known."""
        line = floor - 0.16 * h if horizon is None else horizon
        place = Place(self.light, width=round(w), height=round(h), horizon=line)
        feet = place.space.f * place.space.eye / max(40.0, floor - line)            # how many metres away your things stand
        stage = Stage(place, dur, wind=self.wind, split=min(9.0, max(2.2, feet)), clear=[*_heads(things, dur), *clear])
        place.clouds = [CLOUDS[0 if self.light.sun[0] >= 0 else 1]]
        back = [Group(f"{id}_sky", children=place.sky(f"{id}s"))] if background is None else [background] if isinstance(background, Element) else list(background)
        shown = self._sky(dur, f"{id}_fw", line, w, h)
        layers = self._pieces(stage, id)
        far = [e for (lo, _), mine in zip(stage.cuts, layers, strict=True) for e in mine if lo >= stage.split]
        near = [e for (lo, _), mine in zip(stage.cuts, layers, strict=True) for e in mine if lo < stage.split]
        self.indoors = False
        glow = self.show.wash(f"{id}_wash", w, h) if self.show else []
        return [*back, *shown, *far, *things, *glow, *near, *self._tops()]

    def over(self, place: Place, dur: float, camera: Camera | None = None, *, id: str = "place", shadow_fps: float = 8) -> list[Element]:
        """A lit 3D place with this celebration, that never covers a face: the place, already built and with its characters standing, and everything that happens in it. In a room, fireworks stay outside its windows and light it through them."""
        cam = camera or Camera()
        shown = self.into(place, dur, cam, id=id)
        return [place.element(id, dur, cam, shadow_fps=shadow_fps, behind=shown), *self._tops()]

    def into(self, place: Place, dur: float, camera: Camera | None = None, *, id: str = "place") -> list[Element]:
        """The same without painting the place, to put it under a weather: `party.into(stall, D, camera)`, and then `rain.over(stall, D, camera)`. It returns what goes in the sky, for `place.element(behind=)`."""
        from vectorframes.fireworks import OpenSky, light_up
        from vectorframes.weather import _gaps, _Of

        cam = camera or Camera()
        self.indoors = bool(place.inside)
        stage = Stage(place, dur, cam, self.wind)
        for (lo, _), mine in zip(stage.cuts, self._pieces(stage, f"{id}_c"), strict=True):
            if mine:
                place.amid(lo + 0.001, stage.framed(f"{id}_z{round(100 * lo)}", mine))
        shown = self._sky(dur, f"{id}_fw", place.space.horizon, place.w, place.h, _gaps(place) if not place.inside else (), None if place.inside else OpenSky(place))
        if self.show is None:
            return []
        light_up(self.show, place)
        return [Group(f"{id}_fire", x=_Of(lambda t: -math.tan(math.radians(cam.at(t)[3])) * place.space.f) if isinstance(cam.turn, Anim) else 0.0, children=shown)]

    def sound(self, design: Any, start: float = 0.0, dur: float | None = None, *, gain: float = 1.0) -> None:
        """Its sound in a `SoundDesign`, from `start` for `dur` seconds. After `over` or `around`: it knows when each coin lands and where each rocket opens."""
        from vectorframes.celebration_sound import place_sound

        place_sound(self, design, start, dur, gain)


def _where(el: Element) -> Extent:
    """The box of an element that stands still, in px."""
    box = el._outer_box()
    if box is None:
        raise ValueError(f"{el.id!r} draws nothing: it cannot be revealed nor burst")
    return box


def _heads(things: Sequence[Element], dur: float) -> list[Extent]:
    """The faces of the characters of a flat scene, in px, wherever they go."""
    out = []

    def visit(e: Element, t: float, x: float, y: float, sx: float, sy: float) -> None:
        if isinstance(e, Group):
            x, y, sx, sy = x + sx * _at(e.x, t), y + sy * _at(e.y, t), sx * _at(e.scale_x, t), sy * _at(e.scale_y, t)
            if e.id.endswith("_head"):
                out.append((x - 150 * abs(sx), y - 265 * sy, x + 150 * abs(sx), y + 5 * sy))
            else:
                for c in e.children:
                    visit(c, t, x, y, sx, sy)

    for e in things:
        for i in range(5):
            visit(e, dur * i / 4, 0.0, 0.0, 1.0, 1.0)
    return out


STRENGTH = {"confetti": 0.6, "fireworks": 0.7, "coins": 0.6, "bills": 0.6, "money": 0.7, "party": 0.7}


def celebration(kind: str, when: str | Light = "morning", *, strength: float | None = None, shots: Sequence[float] | None = None, at: float | None = None, until: float | None = None, colors: Sequence[str] = (), sign: str = "$", wind: float = 0.0, seed: int = 1) -> Celebration:
    """A whole celebration by its name in English or Spanish: confetti (confeti), fireworks (fuegos artificiales), coins (monedas), bills (billetes), money (dinero), party (fiesta), at a moment of the day.
    when: a moment, or the light of a weather. strength: 0.25 a little, 0.6 normal, 1 all of it. shots: seconds of the cannons of confetti or of the fireworks that open; None: chosen by itself.
    at, until: when the rain of pieces begins and stops; None: it was already falling (confetti: it begins with the first cannon). colors: of the papers or the fireworks; for money, the metal and the paper. sign: on the money: $ € ¥ £ or "star".
    wind: metres per second to the right."""
    k = kind_of(kind)
    s = STRENGTH[k] if strength is None else strength
    if not 0 < s <= 1.5:
        raise ValueError("strength goes from 0.1, a few pieces, to 1.5")
    return Celebration(k, moment(when), s, None if shots is None else tuple(sorted(float(t) for t in shots)), at, until, tuple(colors), sign, wind, seed)


__all__ = ["KINDS", "PARTY", "Celebration", "Ground", "Paper", "Stage", "celebration", "kind_of"]
