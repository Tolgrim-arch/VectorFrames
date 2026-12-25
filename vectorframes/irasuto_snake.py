"""Snakes of the style vector-irasutoya: flat colours, dot eyes, coral cheeks, no black outlines.

    viper = Snake("viper", x=820, y=1500, size=1.4, facing=-1).strike(at=1.0, to=(560, 1430))
    viper.element(seconds)

Coiled (the default), its head sways over its rings until it strikes, and `to` is the point of the scene that its fangs reach exactly at `at`.
A snake that travels is made with `Snake(..., way="slither")`, stretched on the ground, and follows its own wave.
"""

from __future__ import annotations

import math
from typing import Any

from vectorframes import colour
from vectorframes.elements import Element, Ellipse, Group, Outline, Path
from vectorframes.faces import one_of
from vectorframes.finish import Finish
from vectorframes.gait import Fn

Point = tuple[float, float]
# body, pattern, edge of the pattern, belly. The first is like the lanceheads of America (genus Bothrops), the most frequent biters there.
COATS = {
    "lancehead": ("#b9935f", "#76543a", "#ecd9a8", "#f3e3bd"),
    "green": ("#8cc46a", "#5f9f55", "#cfe79a", "#f0f2c0"),
    "rattle": ("#d2b48a", "#9b7350", "#f6e8c8", "#f8ecd2"),
    "grey": ("#a9adb8", "#6d7384", "#dfe2ea", "#eff0f4"),
}
TUBE = 44.0                                                    # how thick it is
REST: Point = (52.0, -196.0)                                   # where its head waits, from the middle of its rings (it looks to +x)
FANG: Point = (69.0, 9.0)                                      # the tips of the fangs, from the hinge of the jaws, with the mouth open


def _d(points: list[Point], close: bool = True) -> str:
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + ("Z" if close else "")


def _bezier(a: Point, b: Point, c: Point, d: Point, n: int = 26) -> list[Point]:
    out = []
    for k in range(n + 1):
        u = k / n
        w = ((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u**3)
        out.append((sum(q * p[0] for q, p in zip(w, (a, b, c, d), strict=True)), sum(q * p[1] for q, p in zip(w, (a, b, c, d), strict=True))))
    return out


def _normals(spine: list[Point]) -> list[Point]:
    out = []
    for k in range(len(spine)):
        (ax, ay), (bx, by) = spine[max(0, k - 1)], spine[min(len(spine) - 1, k + 1)]
        n = math.hypot(bx - ax, by - ay) or 1.0
        out.append((-(by - ay) / n, (bx - ax) / n))
    return out


def _tube(spine: list[Point], widths: list[float], a: float = -1.0, b: float = 1.0) -> list[Point]:
    """The band of a tube between two fractions of its half width: -1 one edge, 1 the other."""
    n = _normals(spine)
    one = [(x + nx * w / 2 * a, y + ny * w / 2 * a) for (x, y), (nx, ny), w in zip(spine, n, widths, strict=True)]
    two = [(x + nx * w / 2 * b, y + ny * w / 2 * b) for (x, y), (nx, ny), w in zip(spine, n, widths, strict=True)]
    return one + two[::-1]


def _marks(spine: list[Point], widths: list[float], step: float, big: float, start: float = 0.0) -> str:
    """The triangles of its back, that follow the body."""
    n, out, run, due = _normals(spine), [], 0.0, start
    for k in range(1, len(spine)):
        run += math.dist(spine[k - 1], spine[k])
        if run >= due:
            due += step
            (x, y), (nx, ny), w = spine[k], n[k], widths[k] / 2
            tx, ty = ny, -nx
            q = big * step * 0.36
            p = lambda f, g, x=x, y=y, nx=nx, ny=ny, tx=tx, ty=ty, w=w: (x + nx * w * f + tx * g, y + ny * w * f + ty * g)
            s = 0.99
            out.append(_d([p(-s, -q), p(-s, q), p(-0.3, q * 0.55), p(0.32 * big, 0), p(-0.3, -q * 0.55)]))
    return "".join(out) or "M0 0"


def _ease(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


class Snake:
    """x, y: the middle of its rings on the floor. facing: 1 looks to the right, -1 to the left. coat: lancehead, green, rattle, grey."""

    def __init__(self, id: str, x: Any = 540, y: Any = 1500, size: float = 1.4, *, facing: int = 1, coat: str = "lancehead", way: str = "coil", speed: float = 260.0, shadow: bool = True, finish: str | Finish | None = "soft_chalk") -> None:
        self.id, self.x, self.y, self.size, self.facing = id, x, y, size, 1 if facing >= 0 else -1
        self.colours = COATS[one_of(coat, COATS, "coat of a snake")]
        self.way = one_of(way, ("coil", "slither"), "way of a snake")
        self.speed, self.shadow = speed, shadow
        self.finish = Finish(finish) if isinstance(finish, str) else finish
        self.blows: list[tuple[float, Point, float]] = []
        self.moods: list[tuple[float, str]] = [(-1e9, "calm")]

    def strike(self, at: float, to: Point, hold: float = 0.35) -> Snake:
        """It draws back, bites the point `to` of the scene exactly at `at`, holds and returns."""
        if self.way != "coil":
            raise ValueError("a snake that travels does not strike: make another one with way='coil' for the bite")
        px, py = (v(0) if callable(v) else v.value(at) if hasattr(v, "value") else v for v in (self.x, self.y))
        self.blows.append((at, ((to[0] - px) * self.facing / self.size, (to[1] - py) / self.size), hold))
        self.blows.sort()
        return self

    def feel(self, mood: str, at: float = 0.0) -> Snake:
        """calm, angry, happy, surprised"""
        self.moods.append((at if at > 0 else -1e8, one_of(mood, ("calm", "angry", "happy", "surprised"), "mood of a snake")))
        self.moods.sort(key=lambda m: m[0])
        return self

    # ------------------------------------------------------------------------- where its head is
    def head(self, t: float) -> tuple[float, float, float, float]:
        """x, y of the hinge of its jaws from its rings, its angle in degrees and how open its mouth is."""
        x, y = REST[0] + 9 * math.sin(1.9 * t), REST[1] + 6 * math.sin(2.7 * t + 1)
        angle, mouth = 4 * math.sin(1.9 * t + 0.6), 0.0
        for at, (tx, ty), hold in self.blows:
            aim = max(-35.0, min(50.0, math.degrees(math.atan2(ty - REST[1], tx - REST[0])) * 0.55))
            ca, sa = math.cos(math.radians(aim)), math.sin(math.radians(aim))
            gx, gy = tx - FANG[0] * ca + FANG[1] * sa, ty - FANG[0] * sa - FANG[1] * ca
            back = _ease((t - at + 0.5) / 0.36) * (1 - _ease((t - at - hold) / 0.45))
            go = min(1.0, max(0.0, (t - at + 0.1) / 0.1)) ** 2 * (1 - _ease((t - at - hold) / 0.4))
            x, y = x + (REST[0] - 46 - x) * back, y + (REST[1] - 26 - y) * back
            x, y = x + (gx - x) * go, y + (gy - y) * go
            angle += (-14 - angle) * back
            angle += (aim - angle) * go
            mouth = max(mouth, _ease((t - at + 0.3) / 0.2) * (1 - _ease((t - at - hold - 0.05) / 0.25)))
        return x, y, angle, mouth

    def fangs(self, t: float) -> Point:
        """Where the tips of its fangs are in the scene."""
        x, y, a, _ = self.head(t)
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        px, py = (v.value(t) if hasattr(v, "value") else v for v in (self.x, self.y))
        return px + self.facing * self.size * (x + FANG[0] * ca - FANG[1] * sa), py + self.size * (y + FANG[0] * sa + FANG[1] * ca)

    def _mood(self, t: float) -> str:
        return next(m for at, m in reversed(self.moods) if t >= at - 1e-6)

    # ------------------------------------------------------------------------- drawing
    def _body(self, name: str, spine: Any, widths: Any, step: float = 44, start: float = 10.0) -> list[Element]:
        """A piece of tube whose spine is a function of the seconds: body, belly and pattern."""
        main, dark, edge, belly = self.colours
        i = f"{self.id}_{name}"
        return [Path(f"{i}a", d=Outline(lambda t: _d(_tube(spine(t), widths))), fill=main),
                Path(f"{i}b", d=Outline(lambda t: _d(_tube(spine(t), widths, 0.42, 1.0))), fill=belly),
                Path(f"{i}c", d=Outline(lambda t: _marks(spine(t), widths, step, 1.25, start)), fill=edge),
                Path(f"{i}d", d=Outline(lambda t: _marks(spine(t), widths, step, 1.0, start)), fill=dark)]

    def _rings(self) -> list[Element]:
        """Three rings seen from the side, the widest on the floor, and the tail."""
        main = self.colours[0]
        low = colour.adjust(main, light=-0.1)
        breath = lambda t: 1 + 0.018 * math.sin(2.2 * t)
        out: list[Element] = []
        tail = lambda t: _bezier((-70, -20), (-130, -10), (-168, -12), (-196, -34 + 5 * math.sin(9 * t)))
        out += self._body("tail", tail, [TUBE * 0.8 * (1 - 0.86 * k / 26) for k in range(27)], 36)
        for k, (wide, y, dx) in enumerate(((104, -22, 0), (84, -57, 4), (58, -90, -2))):
            arc = lambda t, wide=wide, y=y, dx=dx: [(dx + wide * breath(t) * math.sin(q), y + 9 * math.cos(q) * wide / 104) for q in (math.pi * (j / 28 - 0.5) for j in range(29))]
            r = TUBE / 2 + 1
            ends = Outline(lambda t, wide=wide, y=y, dx=dx, r=r: "".join(f"M{dx + s * wide * breath(t) - r:.1f} {y:.1f}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0Z" for s in (-1, 1)))
            out.append(Path(f"{self.id}_e{k}", d=ends, fill=low))
            out += self._body(f"r{k}", arc, [TUBE + 3] * 29, 42, 24 + 9 * k)
            if k < 2:                                                           # the line where the next ring rests
                out.append(Path(f"{self.id}_s{k}", d=f"M{dx - wide * 0.82:.1f} {y - 21:.1f}Q{dx} {y - 8:.1f} {dx + wide * 0.82:.1f} {y - 21:.1f}", fill=None, stroke=low, stroke_width=6))
        return out

    def _head(self, at: Any) -> Group:
        main, dark, edge, belly = self.colours
        i = self.id
        A = lambda f: Fn(lambda t: f(at(t)))
        upper = Fn(lambda t: -24 * at(t)[3])
        lower = Fn(lambda t: 38 * at(t)[3])
        flick = lambda t: max(0.0, math.sin(2.3 * t)) ** 6 * (1 - at(t)[3])         # the tongue comes out now and then, with the mouth shut
        tongue = Path(f"{i}_tongue", d="M0 0C14 -3 24 3 34 0L48 -9M34 0L48 7", fill=None, stroke="#d9485a", stroke_width=5, x=68, y=8, scale_x=Fn(flick), opacity=Fn(lambda t: float(flick(t) > 0.04)))
        jaw = Group(f"{i}_jaw", rotation=lower, children=[Path(f"{i}_jw", d="M-14 0C6 4 52 0 74 4C82 8 78 20 64 22C36 28 2 28 -16 16Z", fill=belly), Path(f"{i}_ji", d="M-10 2C10 6 48 3 68 7C60 13 20 14 -8 9Z", fill="#c9364a", opacity=Fn(lambda t: float(at(t)[3] > 0.05)))])
        throat = Path(f"{i}_th", d=Outline(lambda t: f"M-14 -4L{30 + 10 * at(t)[3]:.1f} {-14 * at(t)[3]:.1f}L{32:.1f} {22 * at(t)[3]:.1f}L-14 12Z"), fill="#a82a40", opacity=Fn(lambda t: float(at(t)[3] > 0.05)))
        fangs = [Path(f"{i}_f{k}", d=f"M{x} 2C{x + 3} 14 {x + 1} 26 {x - 8} 36C{x - 12} 24 {x - 12} 12 {x - 10} 2Z", fill="#ffffff", stroke="#cfc8d6", stroke_width=2, scale_y=Fn(lambda t: at(t)[3])) for k, x in enumerate((72, 56))]
        skull = Path(f"{i}_sk", d="M-34 6C-46 -22 -28 -50 6 -52C34 -54 62 -40 78 -18C86 -6 82 6 70 7C40 10 0 12 -34 6Z", fill=main)
        lip = Path(f"{i}_lip", d="M-30 6C0 11 42 9 72 5C80 3 83 -3 81 -8C60 -2 10 0 -35 -4Z", fill=belly)
        stripe = Path(f"{i}_st", d="M-36 -8C-24 -20 0 -24 18 -22L16 -10C0 -10 -18 -4 -34 4Z", fill=dark)
        crown = Path(f"{i}_cr", d="M-26 -36C-10 -48 14 -50 30 -44C16 -38 -8 -34 -28 -30Z", fill=dark, opacity=0.85)
        mood = lambda *names: Fn(lambda t: float(self._mood(t) in names))
        blink = Fn(lambda t: 0.12 if t % 3.1 < 0.1 else 1.0)
        eye = Group(f"{i}_ey", x=30, y=-22, children=[Ellipse(f"{i}_y0", rx=13, fill=edge), Ellipse(f"{i}_y1", rx=8.5, ry=9.5, fill="#231a20", x=2, scale_y=blink), Ellipse(f"{i}_y2", rx=2.6, fill="#ffffff", x=5, y=-4)], opacity=mood("calm", "angry", "surprised"))
        glad = Path(f"{i}_eg", d="M18 -18Q30 -34 44 -18", fill=None, stroke="#231a20", stroke_width=6, opacity=mood("happy"))
        brow = Path(f"{i}_br", d="M12 -44L46 -30", fill=None, stroke="#4b3226", stroke_width=8, opacity=mood("angry"))
        cheek = Ellipse(f"{i}_ck", x=6, y=-4, rx=13, ry=9, fill="#ef7d6e", opacity=0.6)
        nose = Ellipse(f"{i}_ns", x=70, y=-16, rx=2.6, fill="#4b3226")
        top = Group(f"{i}_up", rotation=upper, children=[*fangs, skull, crown, stripe, lip, cheek, eye, glad, brow, nose])
        return Group(f"{i}_head", x=A(lambda h: h[0]), y=A(lambda h: h[1]), rotation=A(lambda h: h[2]), children=[tongue, throat, jaw, top])

    def _coiled(self) -> list[Element]:
        def neck(t: float) -> list[Point]:
            x, y, a, _ = self.head(t)
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            end = (x - 18 * ca + 20 * sa, y - 18 * sa - 20 * ca)
            far = math.dist((0, -92), end)
            return _bezier((-34, -88), (52 + 0.12 * far, -112), (end[0] - (62 + 0.3 * far) * ca, end[1] - (62 + 0.3 * far) * sa + 14), end)

        rings = self._rings()
        throat = self._body("neck", neck, [TUBE * (1 - 0.22 * k / 26) for k in range(27)], 40)
        return [Group(f"{self.id}_low", children=rings, finish=self.finish), Group(f"{self.id}_nk", children=throat, finish=self.finish), Group(f"{self.id}_hd", children=[self._head(self.head)], finish=self.finish)]

    def _travelling(self) -> list[Element]:
        """Every part of the body passes where the head has passed: the wave stays still on the ground and the snake runs along it."""
        long, wave = 430.0, 190.0
        lift = lambda s: 40 * _ease((90 - s) / 90)                                 # the head goes a little up
        side = lambda t, s: 17 * math.sin(math.tau * (self.speed * t / self.size - s) / wave)
        line = lambda t: [(-s, -20 - lift(s) + side(t, s) * _ease(s / 120)) for s in (long * (1 - k / 44) for k in range(45))]
        body = self._body("long", line, [TUBE * min(1.0, 0.12 + 1.5 * k / 44) * (1 - 0.2 * _ease((k - 34) / 10)) for k in range(45)], 44)
        at = lambda t: (14.0, -48 + 2 * math.sin(5 * t), 3 * math.sin(3 * t), 0.0)
        return [Group(f"{self.id}_bd", children=body, finish=self.finish), Group(f"{self.id}_hd", children=[self._head(at)], finish=self.finish)]

    def element(self, duration: float = 4.0) -> Group:
        """The finished snake, in local time of the scene."""
        kids = self._coiled() if self.way == "coil" else self._travelling()
        floor = [Ellipse(f"{self.id}_sh", x=0 if self.way == "coil" else -200, y=3, rx=140 if self.way == "coil" else 240, ry=13, fill="#4a4048", opacity=0.16)] if self.shadow else []
        x: Any = self.x
        if self.way == "slither":
            x = Fn(lambda t: (self.x.value(t) if hasattr(self.x, "value") else self.x) + self.facing * self.speed * t)
        return Group(self.id, x=x, y=self.y, scale_x=self.size * self.facing, scale_y=self.size, children=[*floor, *kids])


__all__ = ["COATS", "Snake"]
