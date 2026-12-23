"""Machines ready to use: gears, chains, motors, engines and pistons whose movement is the real one. Needs numpy.

    train = GearTrain([12, 30, 18]);  c.solids(train.mesh(spin.turns(t)), cam)
    v.on("fire", engine.fires(spin, 12, 20), "bang", seconds=True)

All of them work in the same way. `mesh(turns)` is the machine after so many turns of the piece that drives it (`Spin.turns(t)`), so picture, sound and counter
read the same number. What a video has to hear is also there: `teeth_per_turn`, `fires`, `steps`. `period` is how many turns until everything is where it began: a video
closes its loop without a jump if its turns are a multiple of it. Axes look at the viewer (z), x right, y up, one unit is what you want it to be.

The case of a machine can be opened: `case.cut("z>0")` (see `solid.Mesh.cut`), and `xray.Layers` opens one layer per beat.
"""

from __future__ import annotations

import itertools
import math
from fractions import Fraction

import numpy as np

from vectorframes.pulse.clock import Spin
from vectorframes.pulse.solid import Mesh, Paint, ball, box, circle, coil, copies, cylinder, join, lathe, ring, rounded, sector, slab, tube

STEEL = Paint(("#2a2850", "#565a8c", "#8f97c4", "#c9d0ee", "#ffffff"), shine=0.8)
IRON = Paint(("#1c1f3a", "#343a60", "#525b88", "#7c86b2", "#aeb7da"), shine=0.25)
GOLD = Paint(("#6e3410", "#b06a18", "#e29a2a", "#ffc02e", "#ffd35c"), shine=0.3)
COPPER = Paint(("#6b2413", "#a8441c", "#dc6f2e", "#f98a42", "#ffb070"), shine=0.3)
GREEN = Paint(("#123c34", "#1f6a48", "#3a9a50", "#7cc95a", "#d2f08a"))
RED = Paint(("#6b1030", "#b1233f", "#e8433f", "#ff6a55", "#ff9a86"))
BLUE = Paint(("#1a2a6e", "#2450a8", "#2b7fc4", "#58b2ec", "#a6dcff"))
TEAL = Paint(("#10203c", "#17395a", "#1f5a78", "#2f8296", "#6cc3c0"), shine=0.15)
CREAM = Paint(("#7a5a62", "#b08f86", "#dcc3a8", "#f5e6cb", "#fffaf0"))
DARK = Paint(("#17132e", "#28224a", "#3d3668", "#5a5290"))
MARK = Paint(("#e8433f", "#ff5a4a"), flat=1)

FIRE = tuple(Paint(r, glow=0.4, dense=0.02) for r in (("#ffe27a", "#fff6c8", "#ffffff"), ("#ff9a2e", "#ffc94f", "#fff0a0"), ("#d8431c", "#f7741f", "#ffb03c"), ("#7a2c22", "#a8482a", "#cf6f35")))
SMOKE = Paint(("#3f3d5c", "#5b5878", "#7d7a99"), glow=0.1, dense=0.02)
FRESH = tuple(Paint(r, glow=0.12, dense=0.02) for r in (("#17566a", "#23788a", "#34a0ab"), ("#1f6a9a", "#2f92c4", "#5fc0ea"), ("#5a4aa8", "#7f68cc", "#b098ee"), ("#a04a8a", "#cc6a9a", "#f49ab0")))
UP = -math.pi / 2                                             # turn("x", UP): what was built along z stands up


# ----------------------------------------------------------------------------- gears
def involute(teeth: int, module: float, *, up: float = 1.0, down: float = 1.25, pressure: float = 20.0, play: float = 0.06, n: int = 4) -> np.ndarray:
    """The outline of a real gear, with a tooth at angle 0. module: size of the tooth (pitch radius = module * teeth / 2). Two gears mesh if they share it.

    up and down: how far the tooth goes over and under the pitch circle, in modules. play: gap between teeth, in modules."""
    if teeth < 6:
        raise ValueError(f"a gear needs 6 teeth or more, not {teeth}")
    a, r = math.radians(pressure), module * teeth / 2
    base, top, low = r * math.cos(a), r + up * module, r - down * module
    inv = lambda x: math.tan(x) - x
    half = lambda q: (math.pi / 2 - play / 2) / teeth + inv(a) - inv(math.acos(min(1.0, base / max(q, base))))
    side = [(q, max(half(q), 0.02 / teeth)) for q in np.linspace(max(base, low), top, n)]
    if low < base:
        side.insert(0, (low, side[0][1]))
    tooth = [(q, -w) for q, w in side] + [(q, w) for q, w in reversed(side)]
    return np.array([(q * math.cos(w + k * math.tau / teeth), q * math.sin(w + k * math.tau / teeth)) for k in range(teeth) for q, w in tooth])


def wheel(teeth: int, module: float, depth: float, paint: Paint, *, hub: Paint = STEEL, spokes: int | None = None, mark: bool = False, name: str = "") -> Mesh:
    """A gear with its rim, spokes and shaft. spokes: None chooses them by its size, 0 = a solid one. mark: a red dot near the edge, so that the eye can count the turns."""
    r, name = module * teeth / 2, name or f"wheel{teeth}"
    n = (0 if teeth < 18 else 5 if teeth < 36 else 6) if spokes is None else spokes
    shaft = min(0.24 * r, 2.4 * module)
    if n:
        inner, wide = r - 3.0 * module, 0.34 * r
        parts = [ring(involute(teeth, module), circle(inner, max(48, teeth)), depth, paint, name=name), cylinder(shaft * 1.9, depth * 1.1, paint, bevel=0.1 * depth, seg=24, name=name + "hub"),
                 copies(box(inner - shaft * 1.2, wide * 0.62, depth * 0.5, paint, name=name + "spoke").move((inner + shaft * 1.2) / 2, 0, 0), [(0, 0, k * math.tau / n) for k in range(n)])]
    else:
        parts = [ring(involute(teeth, module), circle(shaft * 0.9, max(16, teeth)), depth, paint, name=name), cylinder(min(r - 1.6 * module, shaft * 2.0), depth * 1.16, paint, bevel=0.08 * depth, seg=24, name=name + "hub")]
    parts += [cylinder(shaft, depth * 1.7, hub, bevel=0.12 * depth, seg=20, name=name + "shaft"), box(shaft * 0.5, shaft * 0.5, depth * 0.2, DARK, name=name + "key").move(shaft * 0.62, 0, depth * 0.8)]
    if mark:
        parts.append(cylinder(1.0 * module, 0.12 * depth, MARK, seg=14, name=name + "mark").move(r - 2.4 * module, 0, depth * 0.56))
    return join(parts)


def _lcm(*n: int) -> int:
    return math.lcm(*n)


class GearTrain:
    """Gears that push one another. The first one, at (0, 0), drives.

    teeth: a number per shaft; a pair (40, 12) is a shaft with two gears: the one of 40 is pushed and the one of 12, behind it, pushes the next. That is how a gearbox
    reduces a lot in little room. angles: direction in degrees from each shaft to the next (0 = right, 90 = up).
    """

    def __init__(self, teeth: list[int | tuple[int, int]], *, angles: list[float] | float = 0.0, module: float = 0.5, depth: float = 0.8, paints: list[Paint] | None = None, mark: bool = False) -> None:
        if not teeth:
            raise ValueError("a GearTrain needs at least one gear")
        self.module, self.depth = module, depth
        self.shafts = [(t, t) if isinstance(t, int) else tuple(t) for t in teeth]
        n = len(self.shafts)
        angles = list(angles) if isinstance(angles, list | tuple) else [angles] * (n - 1)
        if len(angles) != n - 1:
            raise ValueError(f"{n} gears need {n - 1} angles, one from each to the next, and there are {len(angles)}")
        paints = paints or [GOLD, TEAL, RED, BLUE, COPPER]
        self.centres, self.ratios, self._zero, layer, self._pieces = [(0.0, 0.0)], [Fraction(1)], [0.0], 0, []
        self._ways = [math.radians(a) for a in angles]
        for i, (big, small) in enumerate(self.shafts):
            if i:
                a, before = self._ways[i - 1], self.shafts[i - 1][1]
                far = module * (before + big) / 2
                x, y = self.centres[-1]
                self.centres.append((x + far * math.cos(a), y + far * math.sin(a)))
                self.ratios.append(-self.ratios[-1] * Fraction(before, big))
                # when a tooth of the one before points here, a gap of this one waits for it
                self._zero.append(a + math.pi + math.pi / big + (a - self._zero[-1]) * before / big)
            z = -layer * depth * 1.25
            paint = paints[i % len(paints)]
            piece = wheel(big, module, depth, paint, mark=mark, name=f"gear{i}").move(0, 0, z)
            if big != small:
                layer += 1
                piece = join([piece, wheel(small, module, depth, paint, name=f"pinion{i}").move(0, 0, -layer * depth * 1.25)])
            self._pieces.append(piece)

    @property
    def teeth_per_turn(self) -> int:
        """Teeth that pass in a turn of the first gear: `spin.hits(train.teeth_per_turn)`."""
        return self.shafts[0][1]

    @property
    def period(self) -> int:
        return _lcm(*(r.denominator for r in self.ratios))

    def turns(self, i: int, turns: float) -> float:
        """Turns of gear i (0 is the first; negative = the other way) when the first has made these."""
        return float(self.ratios[i]) * turns

    def angle(self, i: int, turns: float) -> float:
        return self._zero[i] + self.turns(i, turns) * math.tau

    def contact(self, i: int) -> tuple[float, float]:
        """Point where gear i touches the next: for a spark or a label."""
        (x, y), a, r = self.centres[i], self._ways[i], self.module * self.shafts[i][1] / 2
        return x + r * math.cos(a), y + r * math.sin(a)

    def mesh(self, turns: float = 0.0) -> Mesh:
        return join([p.turn("z", self.angle(i, turns)).move(*self.centres[i], 0) for i, p in enumerate(self._pieces)])


class Planetary:
    """The gearbox of a drill, of an automatic car: a sun in the middle, planets around it and a ring with the teeth inside. The sun drives, the ring is still and
    the arm that joins the planets comes out slower and stronger (`ratio` times)."""

    def __init__(self, sun: int = 12, planet: int = 12, planets: int = 3, *, module: float = 0.5, depth: float = 0.8, paints: tuple[Paint, Paint, Paint, Paint] = (GOLD, TEAL, IRON, RED)) -> None:
        self.sun, self.planet, self.ring, self.planets, self.module = sun, planet, sun + 2 * planet, planets, module
        if (sun + self.ring) % planets:
            good = [k for k in range(2, 7) if (sun + self.ring) % k == 0]
            raise ValueError(f"{planets} planets do not fit between a sun of {sun} and a ring of {self.ring} teeth: with these numbers use {' or '.join(map(str, good)) or 'other teeth'}")
        self._away = module * (sun + planet) / 2
        if planets > 1 and 2 * self._away * math.sin(math.pi / planets) < module * (planet + 2):
            raise ValueError(f"{planets} planets of {planet} teeth would touch one another: use fewer, or smaller ones")
        self._sun = wheel(sun, module, depth, paints[0], mark=False, name="sun")
        self._planet = wheel(planet, module, depth, paints[1], hub=STEEL, name="planet")
        out = module * self.ring / 2 + 2.6 * module
        self._phase = self._planet_angle(0, 0.0) * planet / self.ring
        inner = involute(self.ring, module, up=1.25, down=1.0, play=-0.06)
        a = np.arctan2(inner[:, 1], inner[:, 0])
        self._ring = join([ring(np.stack([out * np.cos(a), out * np.sin(a)], 1), inner, depth, paints[2], name="annulus"),
                           copies(cylinder(0.55 * module, depth * 1.12, STEEL, seg=10, name="bolt"), [(q * math.cos(w), q * math.sin(w), 0) for q in [out - 0.8 * module] for w in (np.arange(8) + 0.5) * math.tau / 8])]).turn("z", self._phase)
        hub = 0.3 * module * sun
        self._arm = join([*[slab(np.concatenate([circle(0.26 * module * planet, 12, a - math.pi / 2, a + math.pi / 2) + (self._away * math.cos(a), self._away * math.sin(a)),
                                                 circle(hub, 12, a + math.pi / 2, a + 3 * math.pi / 2)]), depth * 0.3, paints[3], name="arm") for a in (np.arange(planets) * math.tau / planets)],
                          cylinder(hub * 0.7, depth * 2.0, STEEL, bevel=0.1, seg=20, name="out").move(0, 0, -depth * 0.8)]).move(0, 0, -depth * 0.85)

    @property
    def ratio(self) -> float:
        """Turns of the sun for one of the arm."""
        return 1 + self.ring / self.sun

    @property
    def teeth_per_turn(self) -> int:
        return self.sun

    @property
    def period(self) -> int:
        arm = Fraction(self.sun, self.sun + self.ring)
        return _lcm(arm.denominator, (arm * Fraction(self.ring, self.planet)).denominator)

    def arm(self, turns: float) -> float:
        """Angle of the arm, in radians."""
        return turns * math.tau / self.ratio

    def _planet_angle(self, k: int, turns: float) -> float:
        a = k * math.tau / self.planets + self.arm(turns)
        return a + math.pi + math.pi / self.planet + (a - turns * math.tau) * self.sun / self.planet

    def planet_at(self, k: int, turns: float) -> tuple[float, float]:
        a = k * math.tau / self.planets + self.arm(turns)
        return self._away * math.cos(a), self._away * math.sin(a)

    def parts(self, turns: float = 0.0) -> dict[str, Mesh]:
        return {"ring": self._ring, "sun": self._sun.turn("z", turns * math.tau), "planets": copies(self._planet, [(*self.planet_at(k, turns), self._planet_angle(k, turns)) for k in range(self.planets)]),
                "arm": self._arm.turn("z", self.arm(turns))}

    def mesh(self, turns: float = 0.0) -> Mesh:
        return join(list(self.parts(turns).values()))


class Rack:
    """A gear that turns and a toothed bar that slides: the steering of a car, a lift gate, the tray of a disc. The gear is at (0, 0) and the bar passes under it."""

    def __init__(self, teeth: int = 14, bar: int = 20, *, module: float = 0.5, depth: float = 0.8, paints: tuple[Paint, Paint] = (GOLD, STEEL)) -> None:
        self.teeth, self.module, self.r = teeth, module, module * teeth / 2
        self._gear = wheel(teeth, module, depth, paints[0], name="pinion")
        p, tan = math.pi * module, math.tan(math.radians(20))
        pts = [(-bar / 2 * p, -3.2 * module)]
        for k in range(bar):                                                 # a tooth is in the middle of each step
            x = (k - bar / 2 + 0.5) * p
            pts += [(x - p / 4 - 1.25 * module * tan, -1.25 * module), (x - p / 4 + module * tan, module), (x + p / 4 - module * tan, module), (x + p / 4 + 1.25 * module * tan, -1.25 * module)]
        pts.append((bar / 2 * p, -3.2 * module))
        self._bar = slab([(x, y - self.r) for x, y in pts], depth, paints[1], name="rack")
        self._zero = -math.pi / 2 + (math.pi / teeth if bar % 2 else 0)            # the bar has a tooth or a gap under the axis

    @property
    def teeth_per_turn(self) -> int:
        return self.teeth

    period = 1

    def travel(self, turns: float) -> float:
        """How far the bar has gone (to the right when the gear turns counterclockwise)."""
        return turns * math.tau * self.r

    def mesh(self, turns: float = 0.0) -> Mesh:
        return join([self._gear.turn("z", self._zero + turns * math.tau), self._bar.move(self.travel(turns), 0, 0)])


# ----------------------------------------------------------------------------- chains and belts
class Chain:
    """A chain with its sprockets, all driven by the first: a bicycle, the timing of an engine, a motorbike, a saw. The rollers sit in the gaps of the teeth.

    wheels: (x, y, teeth) in counterclockwise order, or (x, y, teeth, -1) for a tensioner that presses from outside and turns the other way.
    kind: "roller", "saw" (cutters on a bar) or "belt" (a toothed belt). The pitch is adjusted a little so that a whole number of links closes the loop: see `pitch` and `links`.
    To carry something on it (a hook, a bucket, a red link): `at(s, turns)` gives where link s is.
    """

    def __init__(self, wheels: list[tuple], *, pitch: float = 0.6, kind: str = "roller", depth: float = 0.5, paints: tuple[Paint, Paint, Paint] | None = None, wheel_paints: list[Paint] | None = None) -> None:
        if kind not in ("roller", "saw", "belt"):
            raise ValueError(f"no chain {kind!r}: use roller, saw or belt")
        if len(wheels) < 2:
            raise ValueError("a Chain needs two sprockets or more: (x, y, teeth)")
        self.kind, self.depth = kind, depth
        self.wheels = [(float(w[0]), float(w[1]), int(w[2]), 1 if len(w) < 4 or w[3] > 0 else -1) for w in wheels]
        if self.wheels[0][3] < 0:
            raise ValueError("the first sprocket drives: it cannot be a tensioner")
        every = {"roller": 2, "saw": 4, "belt": 1}[kind]
        goal = max(every, round(self._route(pitch) / every) * every)
        lo, hi = pitch * 0.5, pitch * 1.6                                      # more pitch, fewer links
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if self._route(mid) > goal else (lo, mid)
        self.pitch, self.links = (lo + hi) / 2, goal
        self._route(self.pitch)
        p = self.pitch
        a, b, c = paints or {"roller": (STEEL, GOLD, IRON), "saw": (STEEL, DARK, GOLD), "belt": (DARK, DARK, DARK)}[kind]
        plate = lambda paint, z, name: slab(_plate(p, 0.40 * p), 0.16 * depth, paint, name=name).move(p / 2, 0, z)
        if kind == "roller":
            self._links = [join([plate(a, s * 0.62 * depth, "outer") for s in (1, -1)] + [cylinder(0.17 * p, 1.5 * depth, c, seg=10, name="pin").move(x, 0, 0) for x in (0, p)]),
                           join([plate(b, s * 0.44 * depth, "inner") for s in (1, -1)] + [cylinder(0.29 * p, 0.8 * depth, a, seg=12, name="roller").move(x, 0, 0) for x in (0, p)])]
        elif kind == "saw":
            cutter = lambda s: join([slab([(0.02 * p, 0.3 * p), (0.98 * p, 0.3 * p), (1.05 * p, -0.62 * p), (0.8 * p, -0.62 * p), (0.62 * p, -0.2 * p), (0.45 * p, -0.85 * p), (-0.05 * p, -0.7 * p)], 0.35 * depth, a, name="cutter").move(0, 0, s * 0.3 * depth),
                                     box(0.52 * p, 0.2 * p, 0.95 * depth, c, name="edge").move(0.2 * p, -0.84 * p, s * 0.16 * depth)])
            tang = slab([(0.1 * p, 0.3 * p), (0.9 * p, 0.3 * p), (0.62 * p, 0.95 * p), (0.38 * p, 0.95 * p)], 0.2 * depth, b, name="tang")
            tie = join([slab(_plate(p, 0.32 * p), 0.7 * depth, b, name="tie").move(p / 2, 0, 0), tang])
            self._links = [cutter(1), tie, cutter(-1), tie]
        else:
            self._links = [box(0.42 * p, 0.34 * p, 1.3 * depth, a, name="rib").move(p / 2, 0.26 * p, 0)]
            s = np.linspace(0, goal, goal * 3, endpoint=False)
            q = np.array([self._point(x) for x in s])
            n = np.stack([-np.sin(q[:, 2]), np.cos(q[:, 2])], 1)
            self._band = ring(q[:, :2] - n * 0.22 * p, q[:, :2] + n * 0.12 * p, 1.4 * depth, a, name="band")
        paints_ = wheel_paints or [RED, TEAL, IRON, BLUE]
        self._sprockets = []
        for i, (_x, _y, n, _s) in enumerate(self.wheels):
            o = _sprocket(n, p)
            r, q = self.radius(i), paints_[i % len(paints_)]
            hole = r * 0.62 if n >= 14 else r * 0.18
            parts = [ring(o, circle(hole, max(16, n)), depth * 0.62, q, name=f"sprocket{i}"), cylinder(r * 0.24, depth * 2.1, STEEL, bevel=0.06, seg=18, name=f"axle{i}"), cylinder(r * 0.36, depth * 1.2, q, bevel=0.05, seg=20, name=f"boss{i}")]
            if n >= 14:
                parts.append(copies(box(r * 0.55, r * 0.2, depth * 0.4, q, name=f"arm{i}").move(r * 0.42, 0, 0), [(0, 0, k * math.tau / 5) for k in range(5)]))
            else:
                parts.append(copies(cylinder(r * 0.09, depth * 0.75, DARK, seg=8, name=f"hole{i}"), [(r * 0.55 * math.cos(k * math.tau / 5), r * 0.55 * math.sin(k * math.tau / 5), 0) for k in range(5)]))
            self._sprockets.append(join(parts))

    def radius(self, i: int) -> float:
        """Pitch radius of a sprocket: where the pins pass."""
        return self.pitch / (2 * math.sin(math.pi / self.wheels[i][2]))

    def _route(self, p: float) -> float:
        """Length in links with this pitch, and the pieces of the way: arcs and straights, measured in links."""
        w, k = self.wheels, len(self.wheels)
        r = [p / (2 * math.sin(math.pi / n)) for _, _, n, _ in w]
        go = []
        for i in range(k):
            j = (i + 1) % k
            dx, dy = w[j][0] - w[i][0], w[j][1] - w[i][1]
            far, q = math.hypot(dx, dy), w[j][3] * r[j] - w[i][3] * r[i]
            if far <= abs(q) or far <= 1e-9:
                raise ValueError(f"sprockets {i + 1} and {j + 1} are too close for a chain: move them apart or use fewer teeth")
            go.append((math.atan2(dy, dx) - math.asin(q / far), math.sqrt(far**2 - q**2)))
        self._way, s = [], 0.0
        for i in range(k):
            x, y, n, side = w[i]
            came, leaves = go[i - 1][0], go[i][0]
            bend = (side * (leaves - came)) % math.tau
            if bend > math.tau - 1e-6:
                bend = 0.0
            if bend > (math.pi if side < 0 else 1.9 * math.pi):
                raise ValueError(f"the chain cannot reach sprocket {i + 1}: " + ("a tensioner has to press the chain inwards, from outside" if side < 0 else "it is inside the way; give the sprockets counterclockwise, or make it a tensioner with a fourth value, -1"))
            start = came - side * math.pi / 2
            size = bend / (math.tau / n)
            self._way.append((s, size, "arc", (x, y, r[i], start, side * math.tau / n, side)))
            s += size
            a, l = go[i]
            q = leaves - side * math.pi / 2
            self._way.append((s, l / p, "line", (x + r[i] * math.cos(q), y + r[i] * math.sin(q), a, p)))
            s += l / p
        self._length = s
        return s

    def _point(self, s: float) -> tuple[float, float, float]:
        s %= self._length
        for start, size, kind, d in reversed(self._way):
            if s >= start - 1e-12:
                u = s - start
                if kind == "line":
                    x, y, a, p = d
                    return x + u * p * math.cos(a), y + u * p * math.sin(a), a
                x, y, r, a0, per, side = d
                a = a0 + u * per
                return x + r * math.cos(a), y + r * math.sin(a), a + side * math.pi / 2
        return self._point(0.0)

    @property
    def teeth_per_turn(self) -> int:
        """Links that pass in a turn of the first sprocket."""
        return self.wheels[0][2]

    @property
    def period(self) -> int:
        n = self.wheels[0][2]
        return _lcm(len(self._links) // math.gcd(len(self._links), n), *(Fraction(n, w[2]).denominator for w in self.wheels))

    def at(self, s: float, turns: float = 0.0) -> tuple[float, float, float]:
        """Point and direction of the pin s when the first sprocket has made these turns."""
        return self._point(s + turns * self.wheels[0][2])

    def turns(self, i: int, turns: float) -> float:
        return self.wheels[i][3] * turns * self.wheels[0][2] / self.wheels[i][2]

    def angle(self, i: int, turns: float) -> float:
        """Angle of sprocket i. Each gap between two teeth holds a pin."""
        s0, _, _, (_, _, _, a0, per, _) = self._way[2 * i]
        return a0 + (turns * self.wheels[0][2] - s0) * per + math.pi / self.wheels[i][2]

    def chain(self, turns: float = 0.0) -> Mesh:
        """Only the links."""
        k, pins = len(self._links), [self.at(i, turns) for i in range(self.links + 1)]
        places = [(x0, y0, math.atan2(y1 - y0, x1 - x0)) for (x0, y0, _), (x1, y1, _) in itertools.pairwise(pins)]
        got = [copies(piece, places[i::k]) for i, piece in enumerate(self._links)]
        return join([*got, self._band] if self.kind == "belt" else got)

    def sprockets(self, turns: float = 0.0) -> Mesh:
        return join([m.turn("z", self.angle(i, turns)).move(self.wheels[i][0], self.wheels[i][1], 0) for i, m in enumerate(self._sprockets)])

    def bar(self, paint: Paint = IRON, depth: float = 0.0, inside: float = 0.55) -> Mesh:
        """The plate that the chain surrounds, as in a chainsaw. inside: how far from the pins its edge is, in pitches."""
        q = np.array([self._point(s) for s in np.linspace(0, self._length, max(60, self.links * 2), endpoint=False)])
        n = np.stack([-np.sin(q[:, 2]), np.cos(q[:, 2])], 1) * inside * self.pitch
        return slab(q[:, :2] + n, depth or self.depth * 0.5, paint, name="bar")

    def mesh(self, turns: float = 0.0) -> Mesh:
        """Sprockets and links; a saw also has its bar."""
        return join([self.sprockets(turns), self.chain(turns), *([self.bar()] if self.kind == "saw" else [])])


def _plate(p: float, r: float, n: int = 7) -> np.ndarray:
    """The figure of eight of a link."""
    waist = 0.72 * r
    return np.concatenate([circle(r, n, -math.pi * 0.42, math.pi * 0.42) + (p / 2, 0), [(0, waist)], circle(r, n, math.pi * 0.58, math.pi * 1.42) - (p / 2, 0), [(0, -waist)]])


def _sprocket(teeth: int, p: float) -> np.ndarray:
    """Teeth with round seats for rollers of pitch p; a tooth at angle 0."""
    r, seat = p / (2 * math.sin(math.pi / teeth)), 0.31 * p
    pts = []
    for k in range(teeth):
        a = (k + 0.5) * math.tau / teeth                                       # the middle of a gap
        c = np.array([r * math.cos(a), r * math.sin(a)])
        arc = circle(seat, 7, a + math.pi + 1.25, a + math.pi - 1.25) + c
        tip = (r + 0.36 * p)
        w = 0.10 * p / tip
        b = (k + 1) * math.tau / teeth
        pts += [*arc, (tip * math.cos(b - w), tip * math.sin(b - w)), (tip * math.cos(b + w), tip * math.sin(b + w))]
    return np.array(pts)


# ----------------------------------------------------------------------------- pistons and engines
def piston(bore: float, paint: Paint = STEEL, *, height: float = 0.0, name: str = "piston") -> Mesh:
    """A piston that points up, with its rings and its pin. The pin is at the origin and the crown at 0.45 of the bore."""
    h, top = height or 0.8 * bore, 0.45 * bore
    r = bore / 2
    return join([cylinder(r * 0.97, h, paint, bevel=0.04 * bore, seg=32, name=name).move(0, 0, top - h / 2), *[cylinder(r * 0.995, 0.055 * bore, DARK, seg=32, name=f"{name}ring{k}").move(0, 0, top - (0.13 + 0.115 * k) * bore) for k in range(3)]]).turn("x", UP) \
        + cylinder(0.12 * bore, bore * 0.9, IRON, seg=14, name=name + "pin")


def rod(length: float, big: float, small: float, depth: float, paint: Paint = GOLD, *, name: str = "rod") -> Mesh:
    """A connecting rod: its big eye at the origin and the small one at (0, length)."""
    s = 0.62
    return join([slab([(-big * s, 0), (big * s, 0), (small * s, length), (-small * s, length)], depth * 0.6, paint, name=name), ring(circle(big, 22), circle(big * 0.62, 22), depth, paint, name=name + "big"),
                 ring(circle(small, 18), circle(small * 0.6, 18), depth, paint, name=name + "small").move(0, length, 0)])


STROKES = {"es": ("EXPLOSIÓN", "ESCAPE", "ADMISIÓN", "COMPRESIÓN"), "en": ("POWER", "EXHAUST", "INTAKE", "COMPRESSION")}
_ORDERS = {("inline", 1): (1,), ("inline", 2): (1, 2), ("inline", 3): (1, 3, 2), ("inline", 4): (1, 3, 4, 2), ("inline", 5): (1, 2, 4, 5, 3), ("inline", 6): (1, 5, 3, 6, 2, 4),
           ("v", 6): (1, 2, 3, 4, 5, 6), ("v", 8): (1, 8, 4, 3, 6, 5, 7, 2), ("boxer", 2): (1, 2), ("boxer", 4): (1, 3, 2, 4), ("boxer", 6): (1, 6, 2, 4, 3, 5)}


class Engine:
    """A combustion engine that works: crankshaft, rods, pistons, valves moved by their cams, sparks and the gas that burns, each at its real moment.

    cylinders and layout: "inline" 1 to 6, "v" 2, 6 or 8, "boxer" 2, 4 or 6. strokes: 4 (cars, motorbikes) or 2 (chainsaws, scooters: no valves, a spark in every turn).
    At turn 0 cylinder 1 fires. It turns clockwise, as engines do seen from the front. The crankshaft is at the origin along z and cylinder 1 is the nearest.

    `mesh(turns, "z>0")` draws it with the block cut open by the front: for one cylinder, a V or a boxer. For the ones in line look from the side (yaw 0.9 to 1.5) and cut "x>0".
    `parts(turns)` gives it in pieces, from outside to inside, for `xray.Layers`.
    """

    def __init__(self, cylinders: int = 1, *, layout: str = "inline", strokes: int = 4, bore: float = 4.0, stroke: float = 4.0, rod_length: float = 0.0, block: Paint | None = None, moving: Paint = GOLD, timing: bool | None = None) -> None:
        if strokes not in (2, 4):
            raise ValueError("an engine has 2 or 4 strokes")
        if (layout, cylinders) not in _ORDERS and (layout, cylinders) != ("v", 2):
            raise ValueError(f"no {layout!r} engine of {cylinders}: there are {', '.join(f'{a} {b}' for a, b in [*_ORDERS, ('v', 2)])}")
        self.n, self.layout, self.strokes, self.bore, self.stroke = cylinders, layout, strokes, bore, stroke
        self.r, self.rod = stroke / 2, rod_length or 1.75 * stroke
        self.air = cylinders <= 2 or layout == "boxer" and cylinders == 2
        self.block_paint, self.moving_paint = block or (CREAM if self.air else TEAL), moving
        self.cycle = strokes // 2                                              # turns between two fires of the same cylinder
        half = {"inline": 0.0, "v": 0.5 * math.radians({2: 90, 6: 60, 8: 90}.get(cylinders, 90)), "boxer": math.pi / 2}[layout]
        self.banks = [math.pi / 2 + (0 if layout == "inline" else half if i % 2 == 0 else -half) for i in range(cylinders)]
        full = self.cycle * math.tau
        if (layout, cylinders) == ("v", 2):
            self._fire = [0.0, full * 3 / 8] if strokes == 4 else [0.0, math.pi / 2]        # both rods on one pin: it fires at 270 and 450 degrees, the limp of these motorbikes
        else:
            order = _ORDERS[layout, cylinders]
            self._fire = [order.index(i + 1) * full / cylinders for i in range(cylinders)]
        self.gap = 1.32 * bore
        side = self.gap if layout == "inline" else self.gap / 2 if cylinders > 2 else 0.42 * bore
        self.z = [((cylinders - 1) / 2 - i) * side for i in range(cylinders)]
        self.deck = self.r + self.rod + 0.45 * bore + 0.07 * bore              # height of the roof of the cylinder: a little over the crown at its highest
        self.floor = self.rod - self.r - 0.34 * bore                           # where its wall ends
        self.case_r = max(self.r + 0.42 * bore, 0.98 * self.floor)
        self._mouth = math.asin(min(0.97, (0.56 if self.air else 0.8) * bore / self.case_r))    # half of the angle in which the crankcase is open to a cylinder
        self._static = {name: join([self._place(m, i) for i in range(cylinders)]) for name, m in self._cylinder().items()}
        self._static["case"] = self._case()
        self._piston, self._rod = piston(bore, STEEL), rod(self.rod, 0.2 * bore, 0.15 * bore, 0.2 * bore, moving)
        self._crank = [self._throw(i) for i in range(cylinders)]
        self._front = self.z[0] + self.gap * 0.5
        self.timing = None
        if (cylinders > 1 if timing is None else timing) and strokes == 4 and layout == "inline":
            x, y = 0.27 * bore, self._cam_y
            small, p = 10, 2 * math.pi * 0.235 * bore / 20
            self.timing = Chain([(0, 0, small), (x, y, 2 * small), (-x, y, 2 * small)], pitch=p, depth=0.09 * bore, wheel_paints=[RED, RED, RED])

    # what stands still ---------------------------------------------------------
    def _place(self, m: Mesh, i: int) -> Mesh:
        """From the drawing of one cylinder, upright at z = 0, to its place."""
        return Mesh(m.v, m.f, m.n, m.paint, m.m, m.g + (0 if self.layout == "inline" and not self.air else 7919 * i), m.cuts, m.c).turn("z", self.banks[i] - math.pi / 2).move(0, 0, self.z[i])

    def _cylinder(self) -> dict[str, Mesh]:
        b, top, low, paint = self.bore, self.deck, self.floor, self.block_paint
        r, h = b / 2, 0.62 * b
        self._cam_y = top + 1.38 * b
        if self.air:                                                           # fins that give the heat to the air
            out, fin, prof = 0.64 * b, 0.9 * b, [(r, top)]
            k = 5
            step = (top - low - 0.35 * b) / k
            for j in range(k):
                y = top - (j + 0.1) * step
                prof += [(out, y), (fin, y - 0.04 * b), (fin, y - 0.04 * b - 0.34 * step), (out, y - 0.55 * step)]
            prof += [(out, low), (r, low), (r, top)]
            barrel = lathe(prof, paint, seg=32, name="barrel").turn("x", UP)
            head = join([box(1.62 * b, h, 1.4 * b, paint, round_=0.1 * b, name="head").move(0, top + h / 2, 0), *[box(1.8 * b, 0.07 * b, 1.55 * b, paint, name="head").move(0, top + (0.16 + 0.17 * j) * b, 0) for j in range(3)]])
        else:                                                                  # a block in which water runs around the cylinders
            wide = self.gap if self.layout == "inline" else self.gap * 0.98
            barrel = ring(_square(1.66 * b, wide, 32), circle(r, 32), top - low, paint, name="block").turn("x", UP).move(0, (top + low) / 2, 0)
            jacket = [box(0.14 * b, 0.62 * (top - low), wide * 0.66, BLUE, name=f"water{s}").move(s * 0.68 * b, top - 0.42 * (top - low), 0) for s in (1, -1)]
            foot = self.case_r * math.cos(self._mouth) - 0.05 * b                   # its skirt closes the way to the crankcase
            skirt = [box(0.12 * b, low - foot, wide, paint, name="block").move(s * 0.77 * b, (low + foot) / 2, 0) for s in (1, -1)]
            barrel = join([barrel, *jacket, *skirt])
            head = box(1.66 * b, h, wide, paint, name="cylinder head").move(0, top + h / 2, 0)
        plug = join([cylinder(0.055 * b, 0.78 * b, CREAM, seg=12, name="ceramic").move(0, 0, top + 0.62 * b), cylinder(0.1 * b, 0.12 * b, STEEL, seg=6, name="hex").move(0, 0, top + 0.68 * b), cylinder(0.085 * b, 0.42 * b, STEEL, seg=12, name="thread").move(0, 0, top + 0.24 * b),
                     cylinder(0.035 * b, 0.12 * b, GOLD, seg=8, name="tip").move(0, 0, top - 0.02 * b), cylinder(0.05 * b, 0.12 * b, GOLD, seg=8, name="cap").move(0, 0, top + 1.05 * b)]).turn("x", UP)
        out: dict[str, Mesh] = {"block": barrel}
        if self.strokes == 4:
            port = lambda s, p: tube([(s * 0.27 * b, top - 0.005 * b, 0), (s * 0.27 * b, top + 0.12 * b, 0), (s * 0.34 * b, top + 0.26 * b, 0), (s * 0.5 * b, top + 0.32 * b, 0), (s * 0.9 * b, top + 0.32 * b, 0)], 0.13 * b, p, sides=12, name=f"port{s}")
            head = join([head, port(-1, FRESH[0]), port(1, FIRE[3])])
        else:
            y = self.rod - self.r + 0.45 * b                                       # the piston uncovers the ports when it is low
            head = join([head])
            out["block"] = join([barrel, box(0.62 * b, 0.34 * b, 0.5 * b, FIRE[3], name="exhaust").move(0.74 * b, y + 0.36 * b, 0), box(0.62 * b, 0.26 * b, 0.5 * b, FRESH[0], name="transfer").move(-0.74 * b, y + 0.2 * b, 0)])
        out["head"] = head
        out["plugs"] = plug
        return out

    def _case(self) -> Mesh:
        """The crankcase: a tube around the crankshaft, open where the cylinders enter."""
        b, big, thick = self.bore, self.case_r, 0.11 * self.bore
        z0, z1 = self.z[-1] - self.gap / 2, self.z[0] + self.gap / 2
        half = self._mouth
        ways = sorted(set(self.banks))
        parts = []
        for k, a in enumerate(ways):
            z = ways[(k + 1) % len(ways)] + (math.tau if k == len(ways) - 1 else 0)
            if z - half > a + half + 0.05:
                parts.append(slab(sector(big, big - thick, a + half, z - half, 40 if len(ways) == 1 else 24), z1 - z0, self.block_paint, name="crankcase").move(0, 0, (z0 + z1) / 2))
        for z in (z0, z1):
            parts.append(cylinder(1.03 * big, thick, self.block_paint, inner=0.16 * b, seg=40, name=f"cover{z > z0}").move(0, 0, z))
        if self.layout == "inline" and not self.air:
            parts.append(box(1.3 * b, 0.18 * b, z1 - z0, DARK, round_=0, name="sump").move(0, -big - 0.02 * b, (z0 + z1) / 2))
            foot = 0.6 * big
            parts += [box(1.6 * b, self.floor - foot, 0.9 * thick, self.block_paint, name=f"cover{z > z0}").move(0, (self.floor + foot) / 2, z) for z in (z0, z1)]
        return join(parts)

    # what moves ----------------------------------------------------------------
    def _pin0(self, i: int) -> float:
        return self.banks[i] + self._fire[i]                                       # it turns clockwise: at its fire, the pin points to the piston

    def _throw(self, i: int) -> Mesh:
        """The part of the crankshaft of one cylinder, with its pin at angle 0."""
        b, r = self.bore, self.r
        half = 0.13 * b
        web = np.concatenate([circle(0.2 * b, 10, -1.35, 1.35) + (r, 0), circle(r + 0.26 * b, 22, math.pi - 1.0, math.pi + 1.0)])
        z = self.z[i]
        web_z = [-1] if self.n == 1 else [1, -1]                                  # with one cylinder the front stays open, and the rod is seen
        if self.layout != "inline" and self.n > 1:
            web_z = [1] if i % 2 == 0 and self.n > 2 else [-1] if self.n > 2 else ([-1] if i else [])
        parts = [cylinder(0.12 * b, 0.42 * b, STEEL, seg=16, name=f"crankpin{i}").move(r, 0, 0)]
        parts += [slab(web, 0.13 * b, IRON, name=f"web{i}{s}").move(0, 0, s * (half + 0.08 * b)) for s in web_z]
        return join(parts).move(0, 0, z)

    def _angle(self, i: int, turns: float) -> float:
        """Angle of the crankshaft since cylinder i fired, 0 to its cycle."""
        return (turns * math.tau - self._fire[i]) % (self.cycle * math.tau)

    def height(self, i: int, turns: float) -> float:
        """Distance from the crankshaft to the pin of piston i (0 = the first)."""
        a = self._angle(i, turns)
        return self.r * math.cos(a) + math.sqrt(self.rod**2 - (self.r * math.sin(a)) ** 2)

    def stroke_of(self, i: int, turns: float) -> int:
        """What cylinder i is doing: 0 power, 1 exhaust, 2 intake, 3 compression (`STROKES["es"]` has their names). With two strokes, 0 and 3."""
        k = int(self._angle(i, turns) / math.pi)
        return k if self.strokes == 4 else (0, 3)[min(k, 1)]

    def lift(self, i: int, turns: float) -> tuple[float, float]:
        """How open its two valves are, 0 to 1: (intake, exhaust)."""
        a = self._angle(i, turns) / math.pi
        bump = lambda x: math.sin(math.pi * x) ** 2 if 0 < x < 1 else 0.0
        return (bump(a - 2), bump(a - 1)) if self.strokes == 4 else (0.0, 0.0)

    def fires(self, spin: Spin, start: float = 0, end: float | None = None, *, cylinder: int | None = None) -> list[float]:
        """Seconds in which there is an explosion between two beats, of all the cylinders or of one (0 = the first): `v.on("fire", engine.fires(spin, 8, 16), "bang", seconds=True)`."""
        ck = spin.clock
        lo, hi = ck.at(start) - 1e-6, (ck.duration if end is None else ck.at(end)) - 1e-6
        return sorted(t for i in range(self.n) if cylinder in (None, i) for t in spin.hits(1 / self.cycle, self._fire[i] / math.tau) if lo <= t < hi)

    def spark(self, i: int) -> tuple[float, float, float]:
        """Point of its spark, for a light."""
        a = self.banks[i]
        return self.deck * math.cos(a), self.deck * math.sin(a), self.z[i]

    @property
    def period(self) -> int:
        return self.cycle

    def crank(self, turns: float = 0.0) -> Mesh:
        main = [cylinder(0.14 * self.bore, self.z[0] - self.z[-1] + (1.5 if self.n > 1 else 0.75) * self.gap, STEEL, seg=18, bevel=0.04, name="main").move(0, 0, 0 if self.n > 1 else -0.44 * self.gap)]
        if self.n > 1 and self.layout == "inline":                                # the axis is not there where the rods pass
            main, ends = [], [self._front + 0.2 * self.bore, *self.z, self.z[-1] - 0.8 * self.gap]
            for k, (a, z) in enumerate(itertools.pairwise(ends)):
                a, z = a - (0.2 * self.bore if k else 0), z + (0.2 * self.bore if k < self.n else 0)
                main.append(cylinder(0.14 * self.bore, a - z, STEEL, seg=18, name=f"main{k}").move(0, 0, (a + z) / 2))
        return join([*main, *[m.turn("z", self._pin0(i) - turns * math.tau) for i, m in enumerate(self._crank)]])

    def parts(self, turns: float = 0.0) -> dict[str, Mesh]:
        """The engine in pieces, from outside to inside: case, block, head, plugs, valves, timing (if it has them), gas, pistons, rods, crank."""
        out = {k: self._static[k] for k in ("case", "block", "head", "plugs")}
        if self.strokes == 4:
            out["valves"] = join([self._place(self._valves(i, turns), i) for i in range(self.n)])
        if self.timing:
            out["timing"] = self.timing.mesh(-turns).move(0, 0, self._front + 0.16 * self.bore)
        gas, pistons, rods = [], [], []
        for i in range(self.n):
            y = self.height(i, turns)
            a = self._pin0(i) - turns * math.tau - (self.banks[i] - math.pi / 2)
            x0, y0 = self.r * math.cos(a), self.r * math.sin(a)
            gas.append(self._place(self._gas(i, turns, y), i))
            pistons.append(self._place(self._piston.move(0, y, 0), i))
            rods.append(self._place(self._rod.turn("z", math.atan2(y - y0, -x0) - math.pi / 2).move(x0, y0, 0), i))
        return out | {"gas": join(gas), "pistons": join(pistons), "rods": join(rods), "crank": self.crank(turns)}

    def mesh(self, turns: float = 0.0, *cut: str) -> Mesh:
        """All of it. cut: how the case, the block and the head are opened, as in `Mesh.cut`; what moves stays whole."""
        p = self.parts(turns)
        shell = join([p.pop(k) for k in ("case", "block", "head")])
        return join([shell.cut(*cut) if cut else shell, *p.values()])

    def _gas(self, i: int, turns: float, y: float) -> Mesh:
        k, u = divmod(self._angle(i, turns) / math.pi, 1)
        if self.strokes == 4:
            paint = {0: FIRE[min(3, int(u * 4.5))], 1: SMOKE, 2: FRESH[0]}.get(int(k)) or FRESH[min(3, int(u * 4))]
        else:
            paint = (FIRE[min(3, int(u * 5.5))] if u < 0.72 else FRESH[0]) if not k else FRESH[0] if u < 0.4 else FRESH[min(3, int(1 + (u - 0.4) * 5))]
        low, top = y + 0.45 * self.bore, self.deck
        return cylinder(self.bore * 0.482, top - low, paint, seg=28, name="gas").turn("x", UP).move(0, (top + low) / 2, 0)

    def _valves(self, i: int, turns: float) -> Mesh:
        b, top, cam_y = self.bore, self.deck, self._cam_y
        most, base = 0.12 * b, 0.13 * b
        parts = []
        for s, open_, shift in ((-1, self.lift(i, turns)[0], 2.5), (1, self.lift(i, turns)[1], 1.5)):
            down, stem = open_ * most, cam_y - base - top - 0.05 * b
            parts.append(lathe([(0, stem), (0.03 * b, stem), (0.03 * b, 0.12 * b), (0.06 * b, 0.06 * b), (0.17 * b, 0.02 * b), (0.17 * b, -0.02 * b), (0, -0.02 * b)], STEEL, seg=16, name=f"valve{s}").turn("x", UP).move(s * 0.27 * b, top - down, 0))
            tap, foot = top + stem - down, top + 0.62 * b
            parts.append(cylinder(0.12 * b, 0.07 * b, IRON, seg=16, name=f"tappet{s}").turn("x", UP).move(s * 0.27 * b, tap, 0))
            parts.append(coil(0.085 * b, tap - foot - 0.03 * b, 4.5, 0.02 * b, GOLD, sides=5, name=f"spring{s}").turn("x", UP).move(s * 0.27 * b, (tap + foot) / 2, 0))
            # the cam turns once every two turns of the crankshaft; its nose looks down when the valve is most open
            w = np.linspace(0, math.tau, 36, endpoint=False)
            nose = np.where(np.abs((w + math.pi) % math.tau - math.pi) < math.pi / 4, np.cos(2 * w) ** 2, 0)
            lobe = np.stack([(base + most * nose) * np.cos(w), (base + most * nose) * np.sin(w)], 1)
            turn = -math.pi / 2 - (self._angle(i, turns) - shift * math.pi) / 2
            parts.append(join([slab(lobe, 0.2 * b, RED, name=f"cam{s}"), cylinder(0.07 * b, self.gap if self.layout == "inline" and self.n > 1 else 0.5 * b, STEEL, seg=12, name=f"camshaft{s}")]).turn("z", turn).move(s * 0.27 * b, cam_y, 0))
        return join(parts)


def _square(w: float, h: float, n: int) -> np.ndarray:
    """A rectangle with n points at the same angles as a circle, so that a round hole joins it well."""
    a = np.arange(n) * math.tau / n
    c, s = np.cos(a), np.sin(a)
    k = np.minimum(w / 2 / np.maximum(np.abs(c), 1e-9), h / 2 / np.maximum(np.abs(s), 1e-9))
    pts = [(x, y) for x, y in zip(k * c, k * s, strict=True)]
    corner = math.atan2(h, w)
    for q in (corner, math.pi - corner, math.pi + corner, math.tau - corner):
        i = round(q / math.tau * n) % n
        pts[i] = (math.copysign(w / 2, math.cos(q)), math.copysign(h / 2, math.sin(q)))
    return np.array(pts)


class Ram:
    """A cylinder whose rod goes out and in: the arm of a digger, a press, a door of a bus. It points up from (0, 0). `mesh(out)` with out from 0 to 1.

    The liquid that pushes is red under the piston and blue over it; it is seen when the tube is cut: `mesh(0.5, "z>0")`."""

    def __init__(self, bore: float = 2.0, stroke: float = 6.0, *, body: Paint = GOLD, rod: Paint = STEEL) -> None:
        self.bore, self.stroke = bore, stroke
        b, r, long = bore, bore / 2, stroke + 0.9 * bore
        self.base, self.long = 0.5 * b, long
        wall = 0.16 * b
        self._tube = join([lathe([(r, long), (r + wall, long), (r + wall, 0), (r, 0), (r, long)], body, seg=32, name="tube"), cylinder(r + wall * 1.5, 0.35 * b, body, bevel=0.05 * b, inner=0.24 * b, seg=32, name="gland").move(0, 0, long + 0.17 * b),
                           cylinder(r + wall * 1.5, 0.3 * b, body, bevel=0.05 * b, seg=32, name="foot").move(0, 0, -0.15 * b)]).turn("x", UP).move(0, self.base, 0) \
            + ring(circle(0.42 * b, 24), circle(0.2 * b, 24), 0.6 * b, body, name="eye")
        self._plunger = join([cylinder(0.97 * r, 0.42 * b, IRON, seg=30, name="head").move(0, 0, 0.21 * b), cylinder(0.99 * r, 0.08 * b, DARK, seg=30, name="seal").move(0, 0, 0.21 * b), cylinder(0.23 * b, long + 0.25 * b, rod, seg=20, name="rod").move(0, 0, 0.42 * b + (long + 0.25 * b) / 2)]).turn("x", UP) \
            + ring(circle(0.4 * b, 24), circle(0.19 * b, 24), 0.5 * b, rod, name="end").move(0, long + 1.0 * b, 0)

    def head(self, out: float) -> float:
        """Height of the underside of the piston."""
        return self.base + 0.12 * self.bore + min(max(out, 0), 1) * self.stroke

    def tip(self, out: float) -> tuple[float, float]:
        """The eye at the end of the rod: what it pushes is there."""
        return 0.0, self.head(out) + self.long + self.bore

    def mesh(self, out: float = 0.0, *cut: str) -> Mesh:
        b, y = self.bore, self.head(out)
        oil = lambda lo, hi, paint, inner, name: cylinder(0.98 * b / 2, hi - lo, paint, inner=inner, seg=28, name=name).turn("x", UP).move(0, (lo + hi) / 2, 0)
        liquid = [oil(self.base, y, RED, 0, "push"), oil(y + 0.42 * b, self.base + self.long, BLUE, 0.24 * b, "back")]
        shell = self._tube
        return join([shell.cut(*cut) if cut else shell, *[m.cut(*cut, hatch=False) if cut else m for m in liquid], self._plunger.move(0, y, 0)])


# ----------------------------------------------------------------------------- electric motors
class ElectricMotor:
    """A brushless motor, as in a drone, a fan, an electric car or a drill. Coils light in turns, red or blue, and the magnets of the rotor run after them.

    coils: a multiple of 3; the magnets are two for every three coils. `steps`: changes of current in a turn, for the sound: `spin.hits(motor.steps)`.
    `mesh(turns)` is seen from the front without its cover; `parts(turns)` has everything, from outside to inside, for `xray.Layers`."""

    def __init__(self, coils: int = 6, *, r: float = 4.0, depth: float = 4.0, case: Paint = TEAL, wire: Paint = COPPER) -> None:
        if coils < 3 or coils % 3 or (coils * 2 // 3) % 2:
            raise ValueError(f"{coils} coils cannot be shared by three currents and pairs of magnets: use 3, 6, 9 or 12")
        self.coils, self.poles, self.r, self.depth, self.wire = coils, coils * 2 // 3, r, depth, wire
        self.bore, yoke = 0.5 * r, 0.86 * r
        self._tooth = min(0.3 * r, 0.42 * self.bore * math.tau / coils)
        t = self._tooth / 2
        inner, outer = [], []
        for k in range(coils):
            a = k * math.tau / coils
            half = math.pi / coils
            for q, w in ((yoke, -half * 0.98), (yoke, -half * 0.8), (yoke, -half * 0.6), (yoke, -math.asin(t / yoke) - 0.02), (yoke * 0.98, -math.asin(t / yoke)), (self.bore, -math.asin(t / self.bore)), (self.bore, 0), (self.bore, math.asin(t / self.bore)), (yoke * 0.98, math.asin(t / yoke)), (yoke, math.asin(t / yoke) + 0.02), (yoke, half * 0.6), (yoke, half * 0.8)):
                inner.append((q * math.cos(a + w), q * math.sin(a + w)))
        order = np.unwrap(np.array([math.atan2(y, x) for x, y in inner]))
        outer = np.stack([r * np.cos(order), r * np.sin(order)], 1)
        core = 0.72 * depth
        shoe = slab(sector(self.bore + 0.07 * r, self.bore, -0.42 * math.tau / coils, 0.42 * math.tau / coils, 8), core * 1.03, IRON, name="shoe")
        spots = [(0, 0, k * math.tau / coils) for k in range(coils)]
        self._stator = join([ring(outer, inner, core, IRON, name="stator"), copies(shoe, spots)])
        wide, lay = min(1.05 * (yoke - 0.12 * r) * math.tan(math.pi / coils) * 1.25, self._tooth * 1.9), []
        for j in range(4):                                                     # four layers of wire around each tooth, wider outside
            x, w = self.bore + 0.115 * r + (j + 0.5) * 0.057 * r, self._tooth + (wide - self._tooth) * (0.62 + 0.38 * j / 3)
            lay.append(ring(rounded(core + (w - self._tooth) * 1.1, w, 0.1 * r), rounded(core * 0.98, self._tooth * 0.98, 0.02 * r), 0.052 * r, wire, name=f"wire{j}").turn("y", math.pi / 2).move(x, 0, 0))
        self._coil = join(lay)
        rotor = self.bore - 0.035 * r
        n = self.poles
        self._rotor = join([cylinder(rotor * 0.72, core, IRON, seg=36, name="core"), *[slab(sector(rotor, rotor * 0.73, k * math.tau / n + 0.04, (k + 1) * math.tau / n - 0.04, 12), core, BLUE if k % 2 else RED, name=f"magnet{k}") for k in range(n)],
                            cylinder(rotor * 0.3, 1.7 * depth, STEEL, bevel=0.05 * r, seg=22, name="shaft").move(0, 0, 0.25 * depth), box(rotor * 0.16, rotor * 0.1, 0.5 * depth, DARK, name="key").move(rotor * 0.27, 0, 0.86 * depth)]).turn("z", -math.pi / n)
        cap = 0.09 * depth
        self._case = join([cylinder(1.12 * r, depth, case, inner=1.002 * r, seg=44, name="case"), cylinder(1.12 * r, cap, case, inner=0.34 * self.bore, seg=44, name="rear").move(0, 0, -depth / 2 - cap / 2),
                           copies(box(0.1 * r, 0.07 * r, 0.8 * depth, case, name="rib").move(1.12 * r, 0, -0.05 * depth), [(0, 0, (k + 0.5) * math.tau / 30) for k in range(30)])])
        self._cover = join([cylinder(1.12 * r, cap, case, inner=0.62 * self.bore, bevel=0.03 * r, seg=44, name="cover"), copies(slab(sector(0.92 * r, 0.6 * r, -0.16, 0.16, 6), cap * 1.1, DARK, name="vent"), [(0, 0, k * math.tau / 8) for k in range(8)]),
                            copies(cylinder(0.06 * r, cap * 1.8, STEEL, seg=8, name="screw"), [(1.02 * r * math.cos(a), 1.02 * r * math.sin(a), 0) for a in (np.arange(4) + 0.5) * math.pi / 2])]).move(0, 0, depth / 2 + cap / 2) \
            + bearing(0.62 * self.bore, 0.31 * self.bore, cap * 1.6, balls=8).move(0, 0, depth / 2 + cap / 2)

    @property
    def steps(self) -> int:
        return 3 * self.poles

    @property
    def period(self) -> int:
        return 1

    def current(self, k: int, turns: float) -> int:
        """What coil k does: 1 pulls the blue magnets (red), -1 the red ones (blue), 0 rests."""
        pairs = self.poles // 2
        field = math.floor(turns * self.steps + 1e-6) * math.pi / 3 + math.pi / 2      # the field goes a quarter of a turn ahead of the rotor: that is what pulls
        q = math.cos(pairs * k * math.tau / self.coils - field)
        return 0 if abs(q) < 0.5 else 1 if q > 0 else -1

    def coil_at(self, k: int) -> tuple[float, float, float]:
        a = k * math.tau / self.coils
        return 0.7 * self.r * math.cos(a), 0.7 * self.r * math.sin(a), self.depth * 0.45

    def windings(self, turns: float = 0.0, lit: float = 0.55) -> Mesh:
        """The coils, the ones with current in the colour of their pole. lit: how much light they give."""
        hot = {1: Paint(RED.ramp, glow=lit), -1: Paint(BLUE.ramp, glow=lit), 0: self.wire}
        return join([self._coil.painted(hot[self.current(k, turns)]).turn("z", k * math.tau / self.coils) for k in range(self.coils)])

    def rotor(self, turns: float = 0.0) -> Mesh:
        return self._rotor.turn("z", turns * math.tau)

    def parts(self, turns: float = 0.0) -> dict[str, Mesh]:
        return {"cover": self._cover, "case": self._case, "stator": self._stator, "coils": self.windings(turns), "rotor": self.rotor(turns)}

    def mesh(self, turns: float = 0.0, *, cover: bool = False) -> Mesh:
        p = self.parts(turns)
        if not cover:
            p.pop("cover")
        return join(list(p.values()))


# ----------------------------------------------------------------------------- small parts
def bearing(r: float, inner: float, depth: float, *, balls: int = 9, turns: float = 0.0, paint: Paint = STEEL) -> Mesh:
    """A ball bearing. turns: of its inner ring; the balls go around at less than half of that, as in a real one."""
    w = (r - inner) * 0.26
    mid, size = (r + inner) / 2, (r - inner) * 0.27
    slow = turns * inner / (r + inner)
    return join([cylinder(r, depth, paint, inner=r - w, seg=36, name="outer race"), cylinder(inner + w, depth, paint, inner=inner, seg=30, name="inner race"), cylinder(r - w, depth * 0.3, DARK, inner=inner + w, seg=30, name="cage"),
                 copies(ball(size, paint, seg=12, name="ball"), [(mid * math.cos(a), mid * math.sin(a), 0) for a in np.arange(balls) * math.tau / balls + slow * math.tau])])


def battery(r: float = 0.9, length: float = 6.5, *, case: Paint = GREEN) -> Mesh:
    """A round lithium cell, along z, its positive pole at +z. Cut in half (`cut("x>0")`) it shows what it is: two metal sheets, copper and aluminium, rolled together around a pin."""
    body = length - 0.16 * r
    n, a, b = 4, 0.14 * r, 0.9 * r
    step = (b - a) / n
    rolls = [cylinder(a + (k + 1) * step, body - 0.5 * r, (COPPER, IRON)[k % 2], inner=a + k * step, seg=24, name=f"sheet{k}") for k in range(n)]
    return join([cylinder(r, body, case, inner=0.9 * r, seg=28, name="can"), cylinder(0.9 * r, 0.1 * r, STEEL, seg=28, name="floor").move(0, 0, -body / 2 + 0.05 * r), cylinder(0.9 * r, 0.12 * r, STEEL, seg=28, name="lid").move(0, 0, body / 2 - 0.06 * r),
                 cylinder(0.42 * r, 0.16 * r, STEEL, seg=20, bevel=0.04 * r, name="pole").move(0, 0, body / 2 + 0.08 * r), cylinder(0.1 * r, body - 0.3 * r, STEEL, seg=10, name="pin"), *rolls])


def bolt(r: float = 0.5, length: float = 3.0, paint: Paint = STEEL) -> Mesh:
    """A screw with a hexagonal head, along z, its head towards the viewer at z = 0. Its thread is rings: at this size nobody sees the helix."""
    n = max(4, round(length / (0.5 * r)))
    step = length / n
    prof = [(0, 0), (0.7 * r, 0)]
    for k in range(n):
        prof += [(r, -(k + 0.5) * step), (0.66 * r, -(k + 1) * step)]
    prof += [(0, -length)]
    return join([lathe(prof, paint, seg=16, name="thread"), cylinder(1.75 * r, 1.1 * r, paint, bevel=0.15 * r, seg=6, name="hexagon").move(0, 0, 0.55 * r)])


__all__ = ["FIRE", "FRESH", "SMOKE", "STROKES", "Chain", "ElectricMotor", "Engine", "GearTrain", "Planetary", "Rack", "Ram", "battery", "bearing", "bolt", "involute", "piston", "rod", "wheel"]
