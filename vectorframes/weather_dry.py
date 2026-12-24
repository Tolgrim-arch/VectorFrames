"""The weather without water: a tornado that takes things away, the sun of a day of heat, air that boils, sand in the wind, a tumbleweed. Used by `weather.weather`, and alone:

    storm = Tornado("tor", x=620, y=1420, height=1250).take(word, at=1.4)      # the word is torn off its place and goes up around the funnel: do not add it to the scene again
    elements = [sky, storm.element(4)]
"""

from __future__ import annotations

import copy
import math
import random
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, _noise1, keys
from vectorframes.colour import mix
from vectorframes.drawing import blob, curve
from vectorframes.elements import Element, Ellipse, Gradient, Group, Outline, Path, Rect
from vectorframes.particles import rays
from vectorframes.pathmath import place as put
from vectorframes.weather import H, W, _Fall, _Of, _shown, _Turns

TAU = math.tau


def _val(v: Any, t: float) -> float:
    return v.value(t) if isinstance(v, Anim) else float(v)


def _smooth(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def _round(x: float, y: float, r: float) -> str:
    """A ball as path data, short."""
    return f"M{x - r:.0f} {y:.0f}a{r:.0f} {r * .86:.0f} 0 1 1 {2 * r:.0f} 0a{r:.0f} {r * .86:.0f} 0 1 1 {-2 * r:.0f} 0Z"


class Tornado:
    """A funnel with its foot at (x, y), which can be `Anim`s: it walks. height, foot, top: px; the last two are half widths. spin: turns per second at the foot. sway: how much it bends.
    color: the body; the light comes from the left (sun=-1) or from the right (1). dust: colour of the earth that it lifts. debris: pieces that fly around it. cap: the cloud from which it hangs."""

    def __init__(self, id: str, x: Any = 540, y: Any = 1450, *, height: float = 1250, foot: float = 44, top: float = 400, color: str = "#7b8088", dust: str = "#b79a78", spin: float = 1.15, sway: float = 1.0, sun: int = -1, debris: int = 24, cap: bool = True, seed: int = 1) -> None:
        self.id, self.x, self.y, self.height, self.foot, self.top, self.color, self.dust = id, x, y, height, foot, top, color, dust
        self.spin, self.sway, self.sun, self.debris, self.cap, self.seed = spin, sway, 1 if sun > 0 else -1, debris, cap, seed
        self.taken: list[tuple[Element, float, float, float, float]] = []

    # -- its shape: h goes from 0 at the foot to 1 at the cloud
    def radius(self, h: float) -> float:
        h = max(0.0, h)
        return self.foot * (1 + 0.5 * math.exp(-h * 16)) + (self.top - self.foot) * (0.22 * h + 0.78 * h ** 2.7)

    def axis(self, h: float, t: float) -> tuple[float, float]:
        """The centre of the funnel: the foot leads and the rest comes behind, as a rope that is whirled."""
        k = self.height * 0.075 * self.sway
        bend = math.sin(1.5 * t - 3.4 * h) * (0.4 + 1.3 * h * (1 - h) * 2) + 0.55 * math.sin(2.3 * t - 6.5 * h + 1)
        behind = _val(self.x, t - 0.5 * h) if isinstance(self.x, Anim) else self.x
        return behind + k * bend * (1 - 0.65 * h * h), _val(self.y, t) - self.height * h

    def edge(self, h: float, t: float, side: float) -> tuple[float, float]:
        x, y = self.axis(h, t)
        bumps = 0.075 * math.sin(17 * h - 11 * t * side) + 0.05 * math.sin(31 * h - 17 * t + side)
        return x + side * self.radius(h) * (1 + bumps), y

    def _body(self, a: float, b: float) -> Outline:
        """The strip of the funnel between two fractions of its width, -1 the left edge and 1 the right one."""
        n = 20

        def draw(t: float) -> str:
            line = []
            for side in (a, b):
                row = []
                for k in range(n + 1):
                    h = 1.03 * k / n
                    (x, y), r = self.axis(h, t), self.radius(h)
                    e = self.edge(h, t, 1 if side > 0 else -1)[0]
                    inner = x + side * r + (0.12 * r * math.sin(12 * h - 7 * t + 5 * side) if abs(side) < 0.99 else 0)
                    row.append((e if abs(side) > 0.99 else inner, y + (0.2 * r * (1 - side * side) if k == 0 else 0)))
                line.append(row)
            foot = self.axis(0, t)
            pts = [*line[0], *line[1][::-1]]
            low = f"Q{foot[0]:.0f} {foot[1] + self.foot * 0.5:.0f} {pts[0][0]:.0f} {pts[0][1]:.0f}" if a < -0.99 and b > 0.99 else ""
            mids = "".join(f"{'M' if i == 0 else 'L'}{x:.0f} {y:.0f}" for i, (x, y) in enumerate(pts))
            return mids + low + "Z"

        return Outline(draw)

    def _bands(self, n: int, seed: int, thick: float) -> Outline:
        """Scarves of cloud that wrap around the funnel: born at one edge, they cross the front and leave by the other. They are what makes it turn."""
        r = random.Random(seed)
        rows = [(i / n + r.uniform(-0.3, 0.3) / n, r.uniform(0, TAU), r.uniform(1.5, 2.8), r.uniform(0.6, 1.3) * thick) for i in range(n)]

        def draw(t: float) -> str:
            out = []
            for h0, a0, long, th in rows:
                h = (h0 + 0.045 * t) % 1.0
                a = (a0 + TAU * self.spin * (1.25 - 0.6 * h) * t) % TAU                 # it comes to the front between 0 and pi
                for lap in (0.0, -TAU):
                    u, v = max(0.0, a + lap), min(math.pi, a + lap + long)
                    if v - u < 0.12:
                        continue
                    up, down, m = [], [], 7
                    for k in range(m + 1):
                        q = u + (v - u) * k / m
                        whole = (q - a - lap) / long                                 # 0 to 1 along the whole scarf, also what is hidden
                        g = h + 0.055 * whole
                        (x, y), R = self.axis(g, t), self.radius(g)
                        w = R * th * math.sin(math.pi * min(1.0, max(0.0, whole))) ** 0.7
                        px, py = x - R * math.cos(q) * 0.985, y + R * 0.24 * math.sin(q)
                        up.append(f"{px:.0f} {py - w / 2:.0f}")
                        down.append(f"{px:.0f} {py + w / 2:.0f}")
                    out.append("M" + "L".join((*up, *down[::-1])) + "Z")
            return "".join(out) or "M0 0"

        return Outline(draw)

    def _puffs(self, n: int, seed: int, front: bool, *, wide: float, flat: float, size: float, h: float = 0.0, up: float = 0.5, shift: float = 0.0, speed: float = 0.62) -> Outline:
        """Balls of dust or cloud that go around at a height; `front`: only those that pass before the funnel."""
        r = random.Random(seed)
        rows = [(r.uniform(0, TAU), (q := r.uniform(0.3, 1.2)), r.uniform(0.6, 1.0) * (1.45 - 0.7 * q), r.random() * (1.25 - 0.9 * q), r.uniform(1.4, 3.0)) for _ in range(n)]

        def draw(t: float) -> str:
            x, y = self.axis(h, t)
            out = []
            for a0, far, big, lift, beat in rows:
                a = a0 + TAU * self.spin * speed * t / (0.5 + 0.5 * far)
                if (math.sin(a) >= 0) != front:
                    continue
                s = size * big * (0.86 + 0.14 * math.sin(beat * t * 2 + a0))
                out.append(_round(x - math.cos(a) * wide * far + shift * s, y + math.sin(a) * wide * far * flat - size * up * (0.5 + 1.6 * lift) + shift * s, s * (1 - abs(shift) * 0.6)))
            return "".join(out) or "M0 0"

        return Outline(draw)

    def _pieces(self, seed: int, front: bool, share: int) -> Outline:
        r = random.Random(seed)
        rows = [(r.uniform(0, TAU), r.random() ** 0.8 * 0.9, r.uniform(1.15, 1.9), r.uniform(7, 19), r.uniform(0.25, 0.6), r.uniform(-9, 9), r.uniform(0.02, 0.07)) for _ in range(max(1, share))]

        def draw(t: float) -> str:
            out = []
            for a0, h0, far, s, slim, turn, climb in rows:
                h = (h0 + climb * t) % 0.95
                a = a0 + TAU * self.spin * (0.95 - 0.45 * h) * t
                if (math.sin(a) >= 0) != front:
                    continue
                (x, y), R = self.axis(h, t), self.radius(h) * far + 26
                x, y, q, s = x - R * math.cos(a), y + R * 0.24 * math.sin(a), turn * t, s * (1 + 0.25 * math.sin(a))
                c, d = math.cos(q) * s, math.sin(q) * s
                out.append(f"M{x + c:.0f} {y + d:.0f}L{x - d * slim:.0f} {y + c * slim:.0f}L{x - c:.0f} {y - d:.0f}L{x + d * slim:.0f} {y - c * slim:.0f}Z")
            return "".join(out) or "M0 0"

        return Outline(draw)

    # -- what it takes
    def take(self, el: Element, at: float, *, dur: float = 2.6, turns: float = 2.0, keep: float = 0.3) -> Tornado:
        """It tears an element off its place at `at`, whirls it around the funnel `turns` times while it goes up, and swallows it. Until then the element is where it was.
        keep: its size when it reaches the cloud. The element is drawn by the tornado: do not add it to the scene."""
        if el.x is None or isinstance(el.x, Anim) or isinstance(el.y, Anim):
            raise ValueError(f"{el.id!r} moves by itself: put it in a Group that stands still, Group('box', x=..., y=..., children=[...]), and give the group")
        self.taken.append((el, float(at), dur, turns, keep))
        return self

    def _flight(self, el: Element, at: float, dur: float, turns: float, keep: float) -> list[Element]:
        x0, y0 = float(el.x), float(el.y)
        side = 1 if x0 >= self.axis(0, at)[0] else -1

        def where(t: float) -> tuple[float, float, float, float, bool]:
            """x, y, turn, size, and whether it passes in front."""
            u = max(0.0, min(1.0, (t - at) / dur))
            tremble = _smooth((t - at + 0.35) / 0.35) if t < at else 0.0            # it already shakes before it goes
            if u <= 0:
                return x0 + 5 * tremble * math.sin(75 * t), y0, 2.5 * tremble * math.sin(61 * t), 1.0, True
            h = 1.06 * u ** 1.55
            a = (math.pi if side > 0 else 0.0) + TAU * turns * u ** 1.25
            (cx, cy), R = self.axis(h, t), self.radius(h) * 1.18 + 70 * (1 - u)
            far = abs(x0 - self.axis(0, t)[0])
            R = far + (R - far) * _smooth(u * 2.4)
            k = _smooth(u * 3)
            return cx - R * math.cos(a), y0 + (cy + 0.24 * R * math.sin(a) - y0) * k, side * 420 * turns * u ** 1.4, (1 + (keep - 1) * _smooth(u * 1.15)) * (1 + 0.16 * math.sin(a) * k), math.sin(a) >= -1e-9 or u < 0.03

        out = []
        times = [at - 0.35, at, at + dur]
        for front in (False, True):
            twin = copy.deepcopy(el)
            if not front:
                for e in twin.iter():
                    e.id = f"{e.id}_far"
            twin.x = twin.y = 0.0
            on = lambda t, front=front: 0.0 if where(t)[4] != front or t >= at + dur else 1.0 - _smooth((t - at - dur * 0.86) / (dur * 0.14))
            out.append(Group(f"{self.id}_t{len(self._made)}{'f' if front else 'b'}", x=_Of(lambda t: where(t)[0], times), y=_Of(lambda t: where(t)[1], times), rotation=_Of(lambda t: where(t)[2], times), opacity=_Of(on, times), children=[twin]).scale(_Of(lambda t: where(t)[3], times)))
        self._made.append(el)
        return out

    def element(self, dur: float = 4.0) -> Group:
        i, c, d, f = self.id, self.color, self.dust, self.foot + self.height * 0.02
        dark, pale = colour.shadow(c, 0.42), colour.light(c, 0.42)
        self._made: list[Element] = []
        flights = [self._flight(*row) for row in self.taken]
        lit, shade = ((-1, -0.42), (0.38, 1)) if self.sun < 0 else ((0.42, 1), (-1, -0.38))
        cloud = lambda tag, front, paint, k=1.0, **kw: Path(f"{i}_{tag}", d=self._puffs(30, self.seed + 5, front, wide=self.top * 1.12, flat=0.2, size=self.top * 0.36 * k, h=0.99, up=0.1, speed=0.24, **kw), fill=paint)
        ground = lambda tag, front, paint, n=40, k=1.0, **kw: Path(f"{i}_{tag}", d=self._puffs(n, self.seed + 9, front, wide=f * 3.7, flat=0.2, size=f * 0.98 * k, **kw), fill=paint)
        back = [Ellipse(f"{i}_sh", x=_Of(lambda t: self.axis(0, t)[0]), y=_Of(lambda t: self.axis(0, t)[1]), rx=f * 6.2, ry=f * 0.9, fill=colour.shadow(d, 0.6), opacity=0.3)]
        if self.cap:
            back.append(cloud("kb", False, dark))
        back += [ground("db", False, colour.shadow(d, 0.28)), Path(f"{i}_pb", d=self._pieces(self.seed + 3, False, self.debris), fill=mix(dark, "#3d3a45", 0.4))]
        body = [Path(f"{i}_b", d=self._body(-1, 1), fill=c), Path(f"{i}_s", d=self._body(*shade), fill=dark), Path(f"{i}_l", d=self._body(*lit), fill=mix(c, pale, 0.6)),
                Path(f"{i}_w1", d=self._bands(26, self.seed + 1, 0.2), fill=dark, opacity=0.7), Path(f"{i}_w2", d=self._bands(26, self.seed + 2, 0.15), fill=pale, opacity=0.85)]
        front = [Path(f"{i}_pf", d=self._pieces(self.seed + 3, True, self.debris), fill=mix(dark, "#3d3a45", 0.5)), ground("df", True, d), ground("dg", True, colour.light(d, 0.32), k=0.86, shift=-0.3)]
        if self.cap:
            front += [cloud("kf", True, mix(c, dark, 0.45)), cloud("kg", True, mix(c, pale, 0.3), 0.88, shift=-0.3)]
        return Group(i, children=[*back, *(b for b, _ in flights), *body, *(q for _, q in flights), *front])


# ----------------------------------------------------------------------------- heat
def sun(id: str, x: Any = 760, y: Any = 420, r: float = 150, *, color: str = "#fff3c4", halo: str = "#ffdf8a", beams: int = 14, flare: bool = True, center: tuple[float, float] = (540, 960), seed: int = 1, **kw: Any) -> Group:
    """The sun of a day of heat: flat discs of light that breathe, wide beams that turn slowly, and the reflections of the lens towards the middle of the picture."""
    g = Group(id, **kw)
    if beams:
        g.add(rays(f"{id}_r", x=x, y=y, r=1900, inner=r * 1.5, color=halo, n=beams, share=0.42, turn=2.4, opacity=_Of(lambda t: 0.17 + 0.05 * math.sin(1.7 * t))))
    for k, (big, op) in enumerate(((3.1, 0.16), (2.25, 0.24), (1.62, 0.4), (1.24, 0.65))):
        g.add(Ellipse(f"{id}_h{k}", x=x, y=y, rx=r * big, fill=halo, opacity=op).scale(_Of(lambda t, k=k: 1 + 0.045 * math.sin(2.1 * t - 0.9 * k))))
    g.add(Path(f"{id}_d", x=x, y=y, d=blob(r, seed=seed, n=12, wobble=0.012), fill=color))
    if flare:
        fx, fy = _val(x, 0), _val(y, 0)
        hexagon = lambda s: "M" + "L".join(f"{s * math.cos(TAU * k / 6 + .3):.1f} {s * math.sin(TAU * k / 6 + .3):.1f}" for k in range(6)) + "Z"
        for k, (u, s, op) in enumerate(((0.55, 34, 0.26), (0.8, 74, 0.13), (1.12, 24, 0.3), (1.36, 112, 0.1), (1.62, 46, 0.16))):
            g.add(Path(f"{id}_f{k}", x=fx + (center[0] - fx) * u, y=fy + (center[1] - fy) * u, d=hexagon(s), fill="#fffbe6" if k % 2 else halo, opacity=_Of(lambda t, op=op, k=k: op * (1 + 0.3 * math.sin(1.3 * t + k)))))
    return g


def heat_waves(id: str, *, w: float = W, y: float = 1500, h: float = 620, n: int = 8, color: str = "#fff6dc", strength: float = 1.0, seed: int = 1, **kw: Any) -> Group:
    """Air that boils: ribbons that go up snaking from the ground at `y`, thin out and vanish, h px higher. Over the picture; next to it, `mirage` on the horizon."""
    r, g = random.Random(seed), Group(id, **kw)
    for i in range(n):
        x, trip, phase, tall, big = w * (i + r.uniform(0.2, 0.8)) / n, r.uniform(3.4, 5.2), r.random(), h * r.uniform(0.38, 0.6), r.uniform(0.8, 1.25)

        def draw(t: float, tall: float = tall, big: float = big, ph: float = phase * TAU) -> str:
            left, right, m = [], [], 14
            for k in range(m + 1):
                u = k / m
                px = 24 * big * math.sin(TAU * 1.6 * u + 3.2 * t + ph) * (0.35 + 0.65 * u)
                half = 12 * big * math.sin(math.pi * u) ** 0.8
                left.append((px - half, -tall * u))
                right.append((px + half, -tall * u))
            q = [*left, *right[::-1]]
            mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(q, [*q[1:], q[0]], strict=True)]
            return f"M{mid[-1][0]:.0f} {mid[-1][1]:.0f}" + "".join(f"Q{a[0]:.0f} {a[1]:.0f} {b[0]:.0f} {b[1]:.0f}" for a, b in zip(q, mid, strict=True)) + "Z"

        g.add(Path(f"{id}_{i}", x=x, y=_Turns(trip, phase, lambda j, u, t, tall=tall: y - (h - tall) * u), d=Outline(draw), fill=color, opacity=_Turns(trip, phase, lambda j, u, t: round(0.42 * strength * math.sin(math.pi * u) ** 1.2, 3))))
    return g


def mirage(id: str, x: float = 540, y: float = 1250, w: float = 760, *, color: str = "#cfeaf0", h: float = 34, n: int = 7, seed: int = 1, **kw: Any) -> Group:
    """Water that is not there: slivers of sky that tremble on the ground, far away. The colour is the one of the sky next to the horizon."""
    r, g = random.Random(seed), Group(id, x=x, y=y, **kw)
    for i in range(n):
        u = i / max(1, n - 1)
        L, px, py = w * r.uniform(0.3, 0.55) * (1 - 0.35 * abs(2 * u - 1)), w * r.uniform(-0.28, 0.28), h * u
        f, ph = r.uniform(3, 6), r.uniform(0, TAU)
        g.add(Path(f"{id}_{i}", x=px, y=_Of(lambda t, py=py, f=f, ph=ph: py + 1.6 * math.sin(f * 1.7 * t + ph)), d=f"M{-L:.0f} 0Q{-L * .4:.0f} {-h * .16:.1f} 0 {-h * .13:.1f}Q{L * .5:.0f} {-h * .17:.1f} {L:.0f} 0Q{L * .4:.0f} {h * .15:.1f} 0 {h * .12:.1f}Q{-L * .5:.0f} {h * .17:.1f} {-L:.0f} 0Z", fill=color,
                   opacity=_Of(lambda t, f=f, ph=ph: 0.62 + 0.3 * math.sin(f * t + ph)), scale_x=_Of(lambda t, f=f, ph=ph: 1 + 0.1 * math.sin(f * 1.3 * t + 2 * ph))))
    return g


# ----------------------------------------------------------------------------- sand
def sandstorm(id: str, *, strength: float = 0.7, wind: float = 1.0, w: float = W, h: float = H, floor: float = 1300, color: str = "#dba768", light: str = "#f6dcae", veil: bool = True, at: float | None = None, until: float | None = None, seed: int = 1, **kw: Any) -> Group:
    """Sand in the wind over (0, 0, w, h): banks of dust that roll by, long strokes of sand, streams that snake along the ground below `floor`. strength: 0.3 a breeze that lifts it, 0.7 a storm, 1 nothing is seen far away.
    wind: 1 to the right, -1 to the left, 2 twice as fast."""
    r, g = random.Random(seed), Group(id, clip=Path(f"{id}_c", d=f"M0 0H{w}V{h}H0Z"), opacity=_shown(at, until), **kw)
    way, fast = (1 if wind >= 0 else -1), max(0.2, abs(wind))
    if veil:
        g.add(Rect(f"{id}_v", x=w / 2, y=h / 2, w=w, h=h, fill=Gradient(((0, color, 0.2 * strength), (0.6, color, 0.3 * strength), (1, color, 0.12 * strength)))))

    def run(span: float, speed: float, phase: float = 0.0) -> Anim:
        f = _Fall(way * span, span / speed, phase)
        return _Of(f.value)

    for k in range(3):                                                         # banks of dust: far and slow, near and fast
        span, base, R = w * 1.7, floor + (-60, 120, 400)[k], (150, 200, 250)[k]
        lumps, x = [], 0.0
        while x < span:
            s = R * r.uniform(0.55, 1.2)
            lumps.append((x, base - s * r.uniform(0.0, 0.5), s))
            x += s * r.uniform(0.9, 1.7)
        d = "".join(put(blob(s, s * 0.62, seed=seed * 13 + j, n=9, wobble=0.08), x + q * span, y) for j, (x, y, s) in enumerate(lumps) for q in (-1, 0, 1)) + f"M{-span:.0f} {base:.0f}H{2 * span:.0f}V{base + 90 + 60 * k:.0f}H{-span:.0f}Z"
        g.add(Path(f"{id}_b{k}", d=d, fill=(colour.shadow(color, 0.2), mix(color, light, 0.25), mix(color, light, 0.6))[k], opacity=(0.5, 0.42, 0.34)[k] * min(1.0, strength * 1.25), x=run(span, (150, 300, 520)[k] * fast, k / 3)))
    for d, (many, long, thick, speed, op) in enumerate(((90, (120, 260), 2.6, 1150, 0.4), (52, (240, 480), 4.2, 1900, 0.5), (15, (480, 820), 7.5, 3000, 0.42))):
        span, n = w * 1.6, max(3, round(many * strength))
        out = []
        for i in range(n):
            x, y, L, q, b = span * r.random(), h * (i + r.random()) / n, r.uniform(*long), thick * r.uniform(0.7, 1.2), r.uniform(-14, 14)
            s = f"M0 0Q{L * .35:.0f} {b - q:.1f} {L * .7:.0f} {b * .5 - q / 2:.1f}T{L:.0f} {b * .3:.1f}Q{L * .7:.0f} {b * .5 + q:.1f} {L * .35:.0f} {b * .7 + q:.1f}Z"
            out.append((s, x, y))
        g.add(Path(f"{id}_s{d}", d="".join(put(s, x + q * span, y, sx=way, sy=1) for s, x, y in out for q in (-1, 0, 1)), fill=light if d else mix(light, color, 0.3), opacity=op, x=run(span, speed * fast), y=_Of(lambda t, d=d: 16 * _noise1(0.9 * t, seed + d))))
    for k in range(5):                                                         # on the ground: snakes of sand, larger near us
        u = (k + 0.5) / 5
        y, s, span = floor + (h - floor) * u ** 1.3, 0.35 + 1.1 * u, w * 1.5
        snake = curve([(-420 * s, 0, "corner"), (-180 * s, -20 * s), (40 * s, 2 * s), (250 * s, -16 * s), (470 * s, 0, "corner"), (240 * s, 3 * s), (30 * s, 19 * s), (-190 * s, 2 * s)])
        g.add(Path(f"{id}_g{k}", y=y, d="".join(put(snake, r.uniform(0, 0.4) * span + q * span + j * span * 0.52, 12 * j * s, sx=way, sy=1) for j in (0, 1) for q in (-1, 0, 1)), fill=light, opacity=0.5 * min(1.0, 0.5 + strength * 0.6), x=run(span, (430 + 620 * u) * fast, k * 0.23),
                   scale_y=_Of(lambda t, k=k: 1 + 0.35 * math.sin(2.3 * t + k))))
    return g


def dust_wall(id: str, *, w: float = W, y: float = 1180, height: float = 760, color: str = "#c98f55", light: str = "#f3cf98", wind: float = 1.0, more: float = 340, seed: int = 1, **kw: Any) -> Group:
    """A wall of sand on the horizon at `y`: banks of dust heaped up to `height` px, that boil and advance. Behind the place, under the sky."""
    r, g, side = random.Random(seed), Group(id, **kw), 1 if wind >= 0 else -1
    for k in range(4):
        u = k / 3
        top, R = height * (1 - 0.74 * u), 150 - 55 * u
        base = mix(light, color, 0.25 + 0.6 * u)
        lumps, x = [], -more - 200
        while x < w + more + 200:
            s = R * r.uniform(0.7, 1.3)
            lumps.append((x, y - top * (0.82 + 0.2 * math.sin(x / 230 + 2 * k)) + r.uniform(-20, 20), s))
            x += s * r.uniform(0.8, 1.25)
        ball = lambda dx, dy, z: "".join(put(blob(s * z, s * z * 0.92, seed=seed * 17 + j, n=11, wobble=0.06), x + dx * s, b + dy * s) for j, (x, b, s) in enumerate(lumps))  # noqa: B023
        under = "M" + "L".join(f"{x:.0f} {b:.0f}" for x, b, _ in lumps) + f"L{lumps[-1][0]:.0f} {y + 60:.0f}L{lumps[0][0]:.0f} {y + 60:.0f}Z"
        g.add(Group(f"{id}_{k}", x=_Of(lambda t, k=k: side * (34 + 16 * k) * math.sin(0.33 * t + 0.8 * k) + side * 9 * t), y=_Of(lambda t, k=k: 9 * math.sin(0.8 * t + 1.7 * k)), children=[
            Path(f"{id}_{k}a", d=ball(0, 0, 1) + under, fill=mix(base, light, 0.5)), Path(f"{id}_{k}b", d=ball(0.1 * side, 0.3, 0.92) + put(under, 0, R * 0.35), fill=base)]))
    return g


def tumbleweed(id: str, at: float = 0.0, dur: float = 3.2, *, path: tuple[float, float] = (-160, 1240), y: float = 1640, r: float = 92, color: str = "#a9743f", hops: int = 4, seed: int = 1, **kw: Any) -> Group:
    """A ball of dry twigs that rolls and hops across the picture, with its shadow. path: x where it begins and ends; y: the ground."""
    q = random.Random(seed)
    x0, x1 = path
    x = keys((0, x0), (max(0.001, at), x0), (max(0.001, at) + dur, x1, "linear"))
    high = [r * q.uniform(0.7, 2.1) for _ in range(hops)]

    def hop(t: float) -> float:
        u = max(0.0, min(0.9999, (t - at) / dur)) * hops
        return high[int(u)] * 4 * (u % 1) * (1 - u % 1)

    twigs = []
    for k in range(26):                                                        # each one goes around the ball by its own way: seen together, a tangle
        a, tilt, big, long = q.uniform(0, TAU), q.uniform(0.25, 1.0), q.uniform(0.72, 1.04), q.uniform(1.6, 4.2)
        s = q.uniform(0, TAU)
        pts = [(math.cos(s + long * j / 6) * r * big, math.sin(s + long * j / 6) * r * big * tilt) for j in range(7)]
        twigs.append(put(curve(pts, closed=False), 0, 0, math.degrees(a)))
    spikes = "".join(put(f"M0 0L{q.uniform(-10, 10):.0f} {-r * q.uniform(0.12, 0.26):.0f}", math.cos(a) * r * 0.96, math.sin(a) * r * 0.96, math.degrees(a) + 90) for a in (TAU * k / 22 for k in range(22)))
    line = lambda tag, d, c, wide: Path(f"{id}_{tag}", d=d, fill=None, stroke=c, stroke_width=wide)
    ball = Group(f"{id}_o", x=x, y=_Of(lambda t: y - r * 0.92 - hop(t)), rotation=_Of(lambda t: math.degrees((x.value(t) - x0) / r) * 0.8), children=[
        Path(f"{id}_f", d=blob(r * 0.93, seed=seed, n=10, wobble=0.05), fill=colour.shadow(color, 0.55), opacity=0.55), line("a", "".join(twigs[::3]), colour.shadow(color, 0.5), 6), line("b", "".join(twigs[1::3]), color, 5.5), line("c", "".join(twigs[2::3]) + spikes, colour.light(color, 0.4), 4.5)])
    return Group(id, children=[Ellipse(f"{id}_s", x=x, y=y, rx=r * 0.95, ry=r * 0.17, fill="#5b4a78", opacity=_Of(lambda t: 0.34 * (1 - 0.6 * hop(t) / (2.2 * r)))).scale(_Of(lambda t: 1 - 0.35 * hop(t) / (2.2 * r))), ball], **kw)


__all__ = ["Tornado", "dust_wall", "heat_waves", "mirage", "sandstorm", "sun", "tumbleweed"]
