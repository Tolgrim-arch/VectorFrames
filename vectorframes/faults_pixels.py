"""The world comes apart in pixels: first it is a mosaic, then each square is a cube that the wind takes. `fault("pixels", ...)`; with way="in" the world is built of them.

The colours of the cubes are those of the scene, measured once on a small picture of it (by the browser that paints lit places, or by the vector painter if there is none).
"""

from __future__ import annotations

import io
import math
import random
from collections.abc import Callable, Sequence
from typing import Any

from vectorframes.animation import Anim
from vectorframes.colour import mix
from vectorframes.elements import Element, Gradient, Group, Outline, Path, Rect
from vectorframes.faults import Fault, World, same, shown
from vectorframes.shaders import retimed
from vectorframes.weather import _Of


class Colours:
    """The colour of each square of a scene at one moment, looked at only when somebody draws it."""

    def __init__(self, make: Callable[[], Sequence[Element]], t: float, dur: float, w: float, h: float, cols: int, rows: int, lit: bool) -> None:
        self.make, self.t, self.dur, self.size, self.grid, self.lit, self._all = make, t, dur, (round(w), round(h)), (cols, rows), lit, None

    def at(self, i: int, j: int) -> str:
        if self._all is None:
            self._all = self._look()
        return self._all[j * self.grid[0] + i]

    def _look(self) -> list[str]:
        from PIL import Image

        from vectorframes.composition import Composition, Scene
        from vectorframes.elements import PAGE
        from vectorframes.placeview import browser, shot
        from vectorframes.preview import frame_png

        c = Composition(*self.size, 30, [Scene("look", self.dur, background="#000000", elements=list(self.make()))])
        token = PAGE.set(None)                                                 # this picture is not part of the page that is being written
        try:
            png = shot(c, self.t) if self.lit and browser() else frame_png(c, self.t, scale=0.25)
        finally:
            PAGE.reset(token)
        im = Image.open(io.BytesIO(png)).convert("RGB").resize(self.grid, Image.Resampling.BOX)
        return ["#{:02x}{:02x}{:02x}".format(*im.getpixel((x, y))) for y in range(self.grid[1]) for x in range(self.grid[0])]


class _Square(Element):
    """A square of the picture, still in its place."""

    def __init__(self, id: str, side: float, colour: Callable[[], str], **kw: Any) -> None:
        super().__init__(id, **kw)
        self.side, self.colour = side, colour

    def _local_box(self) -> tuple[float, float, float, float]:
        s = self.side
        return -s, -s, s, s

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        s = self.side / 2 + 0.3
        return f'<path d="M{-s:.1f} {-s:.1f}H{s:.1f}V{s:.1f}H{-s:.1f}Z" fill="{self.colour()}"/>'


class _Cube(_Square):
    """The same when it lets go: it has a top and a side."""

    def __init__(self, id: str, side: float, colour: Callable[[], str], left: bool, **kw: Any) -> None:
        super().__init__(id, side, colour, **kw)
        self.left = left

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        s, c, k = self.side / 2, self.colour(), self.side * 0.34 * (1 if self.left else -1)
        e, up = (s if self.left else -s), -abs(k) * 0.8
        q = lambda v: f"{v:.1f}"
        return (f'<path d="M{q(-s)} {q(-s)}L{q(-s + k)} {q(-s + up)}L{q(s + k)} {q(-s + up)}L{q(s)} {q(-s)}Z" fill="{mix(c, "#ffffff", 0.34)}"/>'
                f'<path d="M{q(e)} {q(-s)}L{q(e + k)} {q(-s + up)}L{q(e + k)} {q(s + up)}L{q(e)} {q(s)}Z" fill="{mix(c, "#1b1440", 0.38)}"/>{super()._shape(t, prefix)}')


class Pixels(Fault):
    """at: when it begins; dur: how long until the last square lets go. wind: (x, y), where they fly to; the world goes first on that side. cell: px of each square in a picture 1080 wide.
    keep: the characters of a place stay, alone, in the empty level. into: elements that are seen where the world was (another place: a change of scene). way: "out", or "in": the world is built of cubes and is whole at at + dur."""

    kind = "pixels"

    def __init__(self, at: float = 1.0, *, dur: float = 2.2, wind: tuple[float, float] = (0.8, -0.6), cell: float = 45, keep: bool = True, into: Sequence[Element] = (), way: str = "out", seed: int = 1) -> None:
        super().__init__(at, seed=seed)
        if len(self.at) > 1:
            raise ValueError("the world comes apart once in a scene")
        if way not in ("out", "in"):
            raise ValueError('way: "out", it comes apart, or "in", it is built')
        if not 24 <= cell <= 135:
            raise ValueError("cell goes from 24, dust, to 135 px, large blocks")
        self.dur, self.cell, self.keep, self.into, self.way = dur, cell, keep, list(into), way
        n = math.hypot(*wind) or 1.0
        self.wind = (wind[0] / n, wind[1] / n)
        self.life = 1.25                                                       # seconds that a cube flies

    @property
    def end(self) -> float:
        """The second at which nothing moves any more: the last cube is gone, or the world is whole."""
        return self.at[0] + self.dur + (self.life if self.way == "out" else 0)

    def _clock(self, t: float) -> float:
        """Built is the same film backwards: whole at at + dur."""
        a = self.at[0]
        return t if self.way == "out" else 2 * a + self.dur - t

    def _scene(self, world: World) -> list[Element]:
        id, w, h, r = world.id, world.w, world.h, random.Random(self.seed)
        cols = max(4, round(w / (self.cell * w / 1080)))
        s = w / cols
        rows = math.ceil(h / s)
        a, (wx, wy) = self.at[0], self.wind
        far = [(i + 0.5) * s * wx + (j + 0.5) * s * wy for j in range(rows) for i in range(cols)]
        lo, hi = min(far), max(far)
        soft = [[r.random() for _ in range(9)] for _ in range(14)]

        def lump(i: float, j: float) -> float:                                 # it does not go in a straight line: some islands hold
            x, y = i / cols * 7.99, j / rows * 12.99
            p, q = int(x), int(y)
            u, v = x - p, y - q
            return (soft[q][p] * (1 - u) + soft[q][p + 1] * u) * (1 - v) + (soft[q + 1][p] * (1 - u) + soft[q + 1][p + 1] * u) * v

        raw = [0.62 * (hi - f) / (hi - lo) + 0.3 * lump(k % cols, k // cols) + 0.08 * r.random() for k, f in enumerate(far)]
        least, most = min(raw), max(raw)
        goes = [a + self.dur * (v - least) / (most - least) for v in raw]           # when each square lets go
        still = 0.34                                                           # before that it is a flat square, for this long
        clock = self._clock if self.way == "in" else same

        def gone(t: float) -> str:
            """The squares that are no longer world, joined in rows."""
            out, t = [], clock(t)
            for j in range(rows):
                i = 0
                while i < cols:
                    b = i
                    while i < cols and goes[j * cols + i] - still * (0.6 + 0.4 * raw[j * cols + i]) <= t + 1e-6:
                        i += 1
                    if i > b:
                        out.append(f"M{b * s:.1f} {j * s:.1f}H{i * s:.1f}V{(j + 1) * s:.1f}H{b * s:.1f}Z")
                    i += 1
            return "".join(out) or "M0 0"

        def alone(q: Any) -> None:
            q.figures = [] if self.keep and not self.into else q.figures            # the characters stay: the squares have the colours of what is behind them

        bare = world.again("look", alone)
        seen = Colours(lambda: [bare], min(a + 0.3 * self.dur, world.dur), world.dur, w, h, cols, rows, world.place is not None)

        cubes: list[Element] = []
        flat: list[Element] = []
        for k in sorted(range(cols * rows), key=lambda k: -goes[k]):               # those that left before are nearer
            i, j, g = k % cols, k // cols, goes[k]
            x0, y0, first = (i + 0.5) * s, (j + 0.5) * s, g - still * (0.6 + 0.4 * raw[k])
            flat.append(_Square(f"{id}_m{k}", s, lambda i=i, j=j: seen.at(i, j), x=x0, y=y0, opacity=shown(lambda t, first=first, g=g: first <= t + 1e-6 < g)))
            v, q, turn, wave, life = r.uniform(0.55, 1.35), r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, math.tau), self.life * r.uniform(0.65, 1.0)
            go = lambda t, g=g, life=life: max(0.0, min(1.0, (t - g) / life))
            reach = 0.62 * w * v
            cubes.append(_Cube(f"{id}_q{k}", s, lambda i=i, j=j: seen.at(i, j), wx < 0,
                               x=_Of(lambda t, x0=x0, go=go, reach=reach, q=q, wave=wave: x0 + reach * wx * go(t) ** 1.7 + s * 1.6 * q * math.sin(4 * go(t) + wave) * go(t)),
                               y=_Of(lambda t, y0=y0, go=go, reach=reach, q=q, wave=wave: y0 + reach * wy * go(t) ** 1.7 + s * 1.6 * q * math.cos(3 * go(t) + wave) * go(t)),
                               rotation=_Of(lambda t, go=go, turn=turn: 110 * turn * go(t) ** 1.3),
                               opacity=shown(lambda t, g=g, life=life: g <= t + 1e-6 < g + life)).scale(_Of(lambda t, go=go: round((1 + 0.16 * math.sin(math.pi * min(1.0, go(t) * 4))) * (1 - max(0.0, (go(t) - 0.25) / 0.75) ** 1.4), 3))))
        flying: list[Element] = [Group(f"{id}_mosaic", children=flat), Group(f"{id}_cubes", children=cubes)]
        if self.way == "in":
            flying = [retimed(g, self._clock, "") for g in flying]
        left = world.people() if self.keep and not self.into else []
        if left:                                                               # over the squares of what was behind them, and only where the world is gone: what stood before them still does
            flying.insert(1, Group(f"{id}_left", children=[retimed(e, same, "_left") for e in left], mask=Path(f"{id}_leftm", d=Outline(gone), fill="#ffffff")))
        alive = shown(lambda t: clock(t) < a + self.dur + 0.05)
        return [*self._empty(world), Group(f"{id}_world", children=[world.normal], hole=Path(f"{id}_hole", d=Outline(gone)), opacity=alive), *flying]

    def _empty(self, world: World) -> list[Element]:
        """What is left: another scene, or a level where nothing has been loaded, with whoever stands in it."""
        id, w, h = world.id, world.w, world.h
        if self.into:
            return self.into
        out: list[Element] = [Rect(f"{id}_void", x=w / 2, y=h / 2, w=w, h=h, fill=Gradient(((0, "#0c0a24"), (0.6, "#1b1550"), (0.62, "#2a1f6e"), (1, "#0d0b26"))))]
        if world.place is None:
            return out
        p = world.place
        grid = lambda eye: "".join(eye.outline([(x - 0.014, 0, z0), (x + 0.014, 0, z0), (x + 0.014, 0, z1), (x - 0.014, 0, z1)]) for x, z0, z1 in ((k, 0.3, 40.0) for k in range(-24, 25))) + "".join(eye.outline([(-24, 0, z - 0.014 * (1 + z / 12)), (24, 0, z - 0.014 * (1 + z / 12)), (24, 0, z + 0.014 * (1 + z / 12)), (-24, 0, z + 0.014 * (1 + z / 12))]) for z in range(1, 41))
        moves = any(isinstance(v, Anim) for v in (world.cam.x, world.cam.y, world.cam.z, world.cam.turn, world.cam.zoom))
        d: Any = Outline(lambda t: grid(world.eye(t))) if moves else grid(world.eye(0.0))
        level = p.space.horizon / h
        out[0].fill = Gradient(((0, "#0c0a24"), (max(0.05, level - 0.02), "#2b1f72"), (level, "#5a3fc4"), (min(0.98, level + 0.02), "#1b1550"), (1, "#0d0b26")))
        out.append(Path(f"{id}_grid", d=d, fill="#7f6bff", opacity=0.75))
        return out


__all__ = ["Pixels"]
