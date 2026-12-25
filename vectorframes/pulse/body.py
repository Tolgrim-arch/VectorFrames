"""The inside of a living body in pixels: skin, a blood vessel, cells with a face, poison, medicine, clots and healing. Needs numpy.

    wall = Vessel(cut={(1, 0, 1): 17, ...}, gap={(1, 0): 20})          # what breaks, and the beat on which it breaks
    def inside(c, t):
        b = Body(c, t, zoom=1.3, at=(0, 60))                            # the point of the body that is in the middle of the picture, and how near
        b.tissue(hurt=0.4)
        b.vessel(wall, v.clock.to_beat(t), flow=t)
        b.toxin(*wall.thread(1, 0, 1), bite=v.glow("snip", t))

Every piece is drawn in the numbers of the body: (0, 0) is its middle, x to the right, y down, and one unit is a pixel of 360x640 at zoom 1.
The camera is `at` and `zoom`: moving them moves everything together. Colours are the usual ones of the subject: blood red, vessels pink, poison green,
medicine blue, threads of the wall gold, clots cream. A colour never means two things in the same video.
What each piece is in reality, and what may be said with it: .claude/skills/vf-body/SKILL.md.
"""

from __future__ import annotations

import functools
import itertools
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field

import numpy as np

from vectorframes.pulse.canvas import Canvas, _ramp, choose, rgb
from vectorframes.pulse.clock import back, out, smooth

Point = tuple[float, float]
LINE = "#1a0b26"
RAMPS = {
    "red": ("#7d1230", "#b81f3a", "#e23c46", "#f7685c", "#ffa184"),
    "wall": ("#8a2a5c", "#bd4a78", "#e27896", "#f7a9b0", "#ffd9cf"),
    "nucleus": ("#4a2272", "#6d3a9c", "#9560c4", "#bb8ce0"),
    "toxin": ("#175a35", "#2c9440", "#62c942", "#aef05a", "#ecffa6"),
    "medicine": ("#174a9c", "#2b7fd4", "#54bdf2", "#a4ecff", "#f0feff"),
    "white": ("#7b83b8", "#aab4dc", "#d6def4", "#f4f8ff", "#ffffff"),
    "platelet": ("#a3622c", "#dc9640", "#f9c765", "#ffeaa6"),
    "thread": ("#8f5a1e", "#d99a2e", "#ffd25e", "#fff2b4"),
    "fibrin": ("#a8875e", "#e6cf9c", "#fff4d2"),
    "germ": ("#54207a", "#8a35ad", "#c562d8", "#f0a4f2"),
    "fat": ("#c07a34", "#e8ab4c", "#fbd276", "#fff0b0"),
    "crust": ("#4c1420", "#742030", "#9c3a38", "#bf6248"),
    "fang": ("#a89ab4", "#dcd4dc", "#fffaf0", "#ffffff"),
}
DEEP = ("#120a2c", "#1b1040", "#261752", "#341f64")            # healthy tissue, far away: a dark violet, so that blood and faces stand out
HURT = ("#1f0826", "#360d34", "#52143c", "#701f42")            # the same, bruised
SKIN = ("#d9835f", "#f0a67c", "#fcc79c", "#ffe2c0")


# ----------------------------------------------------------------------------- strokes of this world
def _window(c: Canvas, x0: float, y0: float, x1: float, y1: float):
    """The part of the canvas that a box touches: its slices and the units of its pixels, or None if it is out of the picture."""
    k = c.k
    a, b = max(0, int(x0 / k) - 2), max(0, int(y0 / k) - 2)
    d, e = min(c.w, int(x1 / k) + 3), min(c.h, int(y1 / k) + 3)
    if d <= a or e <= b:
        return None
    yy, xx = np.mgrid[b:e, a:d].astype(np.float32)
    return (slice(b, e), slice(a, d)), (xx + 0.5) * k, (yy + 0.5) * k


def _ink(c: Canvas, at, m: np.ndarray, light: np.ndarray, ramp: Sequence[str], line: str | None, alpha: float) -> None:
    s, thr = c.px[at], c.bayer[at]
    if line:
        e = np.zeros_like(m)
        e[1:] |= m[:-1]
        e[:-1] |= m[1:]
        e[:, 1:] |= m[:, :-1]
        e[:, :-1] |= m[:, 1:]
        e &= ~m
        s[e] = s[e] * (1 - alpha) + np.array(rgb(line), np.float32) * alpha
    ramp = tuple(ramp)
    col = _ramp(ramp)[choose(np.clip(light[m], 0, 0.9999), len(ramp), thr[m], c.mix)]
    s[m] = s[m] * (1 - alpha) + col * alpha


def blob(c: Canvas, x: float, y: float, rx: float, ry: float, ramp: Sequence[str], *, angle: float = 0.0, square: float = 2.0, dent: float = 0.0, wobble: Callable | None = None,
         line: str | None = LINE, alpha: float = 1.0) -> None:
    """A soft volume lit from above on the left. square: 2 an ellipse, 4 a cushion. dent: 1 = hollow in the middle, as a red cell. wobble: radius for each angle (arrays)."""
    if rx <= 0.3 or ry <= 0.3 or alpha <= 0.01:
        return
    r = max(rx, ry) * (1.5 if wobble or square > 2 else 1.1)
    win = _window(c, x - r, y - r, x + r, y + r)
    if win is None:
        return
    at, xx, yy = win
    dx, dy, ca, sa = xx - x, yy - y, math.cos(angle), math.sin(angle)
    u, v = (dx * ca + dy * sa) / rx, (dy * ca - dx * sa) / ry
    if wobble:
        w = wobble(np.arctan2(v, u))
        u, v = u / w, v / w
    d = (np.abs(u) ** square + np.abs(v) ** square) ** (1 / square)
    m = d < 1
    if not m.any():
        return
    z = np.sqrt(np.clip(1 - d**2.4, 0, 1))
    nx, ny = (u * ca - v * sa), (u * sa + v * ca)                                  # back to the picture, where the light is
    light = 0.44 - 0.30 * nx - 0.44 * ny + 0.26 * z
    if dent:
        q = np.clip(1 - d / 0.62, 0, 1) ** 0.6
        light = light + dent * q * (0.9 * ny + 0.5 * nx - 0.5)
    _ink(c, at, m, light, ramp, line, alpha)


def rope(c: Canvas, points: Sequence[Point], width: float, ramp: Sequence[str], *, line: str | None = LINE, alpha: float = 1.0, twist: float = 0.0) -> None:
    """A round cord through these points. twist: length of its strands, for a fibre."""
    p = np.asarray(points, np.float32)
    if len(p) < 2 or width <= 0.2:
        return
    h = width / 2
    win = _window(c, p[:, 0].min() - h, p[:, 1].min() - h, p[:, 0].max() + h, p[:, 1].max() + h)
    if win is None:
        return
    at, xx, yy = win
    best, side, run = np.full(xx.shape, 1e9, np.float32), np.zeros_like(xx), np.zeros_like(xx)
    far = 0.0
    for a, b in itertools.pairwise(p):
        e = b - a
        n = float(np.hypot(*e))
        if n < 1e-3:
            continue
        e = e / n
        s = np.clip((xx - a[0]) * e[0] + (yy - a[1]) * e[1], 0, n)
        qx, qy = xx - a[0] - s * e[0], yy - a[1] - s * e[1]
        d = np.hypot(qx, qy)
        near = d < best
        best = np.where(near, d, best)
        side = np.where(near, (-0.45 * qx - 0.8 * qy) / h, side)
        run = np.where(near, far + s, run)
        far += n
    m = best < max(h, 0.5 * c.k)
    light = 0.55 + 0.5 * side
    if twist:
        light = light - 0.3 * (((run + 0.8 * side * h) / twist) % 1 < 0.28)
    _ink(c, at, m, light, ramp, line, alpha)


@functools.lru_cache(maxsize=256)
def _noise(seed: int, n: int) -> np.ndarray:
    return np.random.default_rng(abs(seed) * 2 + (seed < 0)).uniform(0, 1, n)


def _value(x: float | Callable[[float], float], beat: float, over: float = 0.18) -> float:
    """A state: a number is the beat on which it happens (it goes from 0 to 1 in `over` beats); a function gives 0..1 for the beat."""
    if callable(x):
        return float(x(beat))
    return out(min(1.0, max(0.0, (beat - x) / over)))


def healed(broken: float, mended: float, over: float = 0.5) -> Callable[[float], float]:
    """A state that begins on one beat and is repaired by another, on which it arrives: for `cut`, `gap` and `wound`."""
    return lambda b: out(min(1.0, max(0.0, (b - broken) / 0.18))) * (1 - smooth(min(1.0, max(0.0, (b - mended + over) / over))))


# ----------------------------------------------------------------------------- the vessel
@dataclass
class Vessel:
    """A capillary from left to right: two walls of flat cells, and outside them the net of collagen that holds them (the basement membrane).

    side: -1 the wall above, 1 the one below. Cells are numbered from the middle: cell 0 is at x = 0. Threads: (side, line, n), with line 0 or 1 (two zigzags that cross).
    cut: threads that break; gap: (side, n) = the opening between cell n and cell n + 1. Each value is a beat, or a function of the beat that gives 0..1 (`healed(17, 48)`).
    """

    half: float = 62.0                                                     # from the middle of the blood to a wall
    pitch: float = 66.0                                                    # length of a cell
    thick: float = 25.0
    cut: Mapping[tuple[int, int, int], float | Callable] = field(default_factory=dict)
    gap: Mapping[tuple[int, int], float | Callable] = field(default_factory=dict)

    def knot(self, side: int, line: int, n: int) -> Point:
        """Where two threads of a line meet."""
        near = (n + line) % 2 == 0
        return n * self.pitch / 2, side * (self.half + self.thick + (5 if near else 31))

    def thread(self, side: int, line: int, n: int, u: float = 0.5) -> Point:
        """A point of a thread, by default its middle: where the scissors go."""
        a, b = self.knot(side, line, n), self.knot(side, line, n + 1)
        return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u

    def mouth(self, side: int, n: int) -> Point:
        """The middle of the opening between cell n and the next one."""
        return (n + 0.5) * self.pitch, side * (self.half + self.thick / 2)

    def open(self, side: int, n: int, beat: float) -> float:
        g = self.gap.get((side, n))
        return 0.0 if g is None else _value(g, beat)


# ----------------------------------------------------------------------------- what is drawn
class Body:
    """A moment of the inside of a body. c: the canvas; t: seconds; at: the point that is in the middle; zoom; centre: where that point falls on the canvas; loop: seconds after which what drifts is back in its place."""

    def __init__(self, c: Canvas, t: float, *, at: Point = (0.0, 0.0), zoom: float = 1.0, centre: Point = (180.0, 330.0), loop: float = 32.0) -> None:
        self.c, self.t, self.at, self.zoom, self.centre, self.loop = c, t, at, zoom, centre, loop
        self._many: dict[str, int] = {}

    def point(self, x: float, y: float) -> Point:
        """Where a point of the body falls on the canvas: for a label, a spark or a glow."""
        return self.centre[0] + (x - self.at[0]) * self.zoom, self.centre[1] + (y - self.at[1]) * self.zoom

    def mark(self, kind: str, x: float, y: float, r: float = 10.0, who: object = None) -> None:
        """Says where a thing is, so that `v.name` and `v.say` can point at it and `check` can ask for its name. The pieces do it alone; do it for what you draw yourself. who: which one, by default its order."""
        px, py = self.point(x, y)
        n = self._many[kind] = self._many.get(kind, 0) + 1                          # also those out of the picture, or the order would change as the camera moves
        if -r * self.zoom < px < 360 + r * self.zoom and -r * self.zoom < py < 640 + r * self.zoom:
            self.c.marks.append((kind, n - 1 if who is None else who, px, py, r * self.zoom))

    def _turn(self, times: int, phase: float = 0.0) -> float:
        return math.tau * (times * self.t / self.loop + phase)

    def _seen(self, x: float, y: float, r: float) -> bool:
        px, py = self.point(x, y)
        r *= self.zoom
        return -r < px < 360 + r and -r < py < 640 + r

    def blob(self, x: float, y: float, rx: float, ry: float, ramp: str | Sequence[str], **kw) -> None:
        if ramp == "crust":
            self.mark("crust", x + 0.6 * rx, y, ry)                               # beside its middle, where a face may be
        if self._seen(x, y, 1.6 * max(rx, ry)):
            blob(self.c, *self.point(x, y), rx * self.zoom, ry * self.zoom, RAMPS[ramp] if isinstance(ramp, str) else ramp, **kw)

    def rope(self, points: Sequence[Point], width: float, ramp: str | Sequence[str], **kw) -> None:
        if kw.get("twist"):
            kw["twist"] *= self.zoom
        rope(self.c, [self.point(*p) for p in points], width * self.zoom, RAMPS[ramp] if isinstance(ramp, str) else ramp, **kw)

    def face(self, x: float, y: float, size: float = 1.0, mood: str = "calm", look: Point = (0.0, 0.0), blink: float | None = None, seed: int = 0) -> None:
        """Eyes and mouth over any piece: calm, happy, wow, angry, sad, asleep. It blinks by itself."""
        if blink is None:
            period = 2.6 + 1.7 * _noise(seed + 5, 1)[0]
            blink = float((self.t + 3 * _noise(seed + 6, 1)[0]) % period < 0.11)
        k = size * self.zoom
        if k < 0.34 or not self._seen(x, y, 20 * size):
            return
        c, (px, py) = self.c, self.point(x, y)
        r, line = 5 * k * (1.18 if mood == "wow" else 1), max(1, round(1.5 * k))
        for s in (-1, 1):
            ex = px + s * 7.5 * k
            if mood in ("happy", "asleep") or blink > 0.6:
                bow = {"happy": -0.75, "asleep": 0.6}.get(mood, 0.0) * r
                c.stroke([(ex - 0.8 * r, py), (ex - 0.4 * r, py + 0.75 * bow), (ex, py + bow), (ex + 0.4 * r, py + 0.75 * bow), (ex + 0.8 * r, py)], LINE, width=line)
                continue
            c.disc(ex, py, r + max(1.0, 0.7 * k), LINE).disc(ex, py, r, "#ffffff")
            c.disc(ex + look[0] * r * 0.42, py + look[1] * r * 0.42, r * (0.4 if mood == "wow" else 0.58), LINE)
            if mood == "angry":
                c.stroke([(ex - s * 1.0 * r, py - 0.35 * r), (ex + s * 1.3 * r, py - 1.45 * r)], LINE, width=max(2, round(2.6 * k)))
            elif mood == "sad":
                c.stroke([(ex - s * 1.0 * r, py - 1.75 * r), (ex + s * 1.1 * r, py - 1.15 * r)], LINE, width=line)
        m = py + 8.6 * k
        if mood == "wow":
            c.disc(px, m + 1.2 * k, 2.5 * k, LINE)
        else:
            bend = {"happy": 3.2, "calm": 1.6, "angry": -2.2, "sad": -2.4, "asleep": 0.0}[mood] * k
            c.stroke([(px - 4 * k, m), (px - 1.6 * k, m + bend), (px + 1.6 * k, m + bend), (px + 4 * k, m)], LINE, width=line)

    # ------------------------------------------------------------------------- around
    def tissue(self, hurt: float = 0.0, *, seed: int = 3, fibres: int = 7, cells: int = 9) -> None:
        """What is far behind: dark, slow, with fibres and round cells. hurt: 0 healthy .. 1 bruised."""
        c, d = self.c, 0.35 + 0.65 / max(self.zoom, 0.2) ** 0.5
        mix = lambda a, b: "#" + "".join(f"{round(p + (q - p) * hurt):02x}" for p, q in zip(rgb(a), rgb(b), strict=True))
        ramp = tuple(mix(a, b) for a, b in zip(DEEP, HURT, strict=True))
        c.sky(ramp, centre=self.centre, radius=430)
        tone = (mix(DEEP[2], HURT[2]), mix(DEEP[3], HURT[3]), mix("#42297a", "#8a2b50"))
        r = _noise(seed, 8 * (fibres + cells))
        near = 0.4 + 0.25 * self.zoom                                              # it is far: it moves and grows less than what is in front
        for k in range(cells):
            q = r[8 * k:8 * k + 8]
            x = 180 + (q[0] * 460 - 230 - 0.35 * self.at[0]) * near + 7 * math.sin(self._turn(2, q[2]))
            y = 330 + ((k + q[1]) / cells * 760 - 380 - 0.35 * self.at[1]) * near + 9 * math.cos(self._turn(3, q[3]))
            s = (17 + 24 * q[4]) * near
            blob(c, x, y, s, s, tone[:2], line=None)
            blob(c, x + 0.28 * s, y - 0.2 * s, s * 0.34, s * 0.34, (ramp[0], ramp[1]), line=None)
        for k in range(fibres):
            q = r[8 * (cells + k):8 * (cells + k) + 8]
            x0 = 180 + ((k + q[0]) / fibres * 480 - 240 - 0.5 * self.at[0]) * near * 1.15
            pts = [(x0 + 15 * d * math.sin(y / 46 + 6 * q[1] + 0.5 * math.sin(self._turn(2, q[2]))) + 60 * (q[3] - 0.5) * y / 640, y) for y in range(-10, 660, 15)]
            rope(c, pts, (8 + 5 * q[4]) * near, tone[:2] + (tone[1],), line=ramp[0], twist=9)

    def skin(self, y: float = -120.0, *, thick: float = 1.0, holes: Sequence[tuple[float, float]] = (), wound: float = 0.0, wide: float = 90.0, deep: float = 150.0, clot: float = 0.0, crust: float = 0.0, hurt: float = 0.0) -> None:
        """The skin cut from the side: rows of flat cells above, the dermis with its fibres, and fat. y: its surface.

        holes: (x, depth) of what a needle, a thorn or a fang leaves. wound: 0 closed .. 1 open, `wide` and `deep` at 1; it heals from below as it goes back to 0.
        clot, crust: 0..1, the net that fills it and the scab that covers it."""
        c, zoom = self.c, self.zoom
        x0, x1 = self.at[0] - 190 / zoom, self.at[0] + 190 / zoom
        cut = lambda yy: wound * wide / 2 * max(0.0, 1 - max(0.0, yy - y) / (deep * max(wound, 0.02))) ** 0.75
        bands = ((y + 34 * thick, ("#a83c56", "#c9566a", "#e0787e")), (y + 250 * thick, ("#b8683a", "#d98f48", "#ecb25e")))
        for (top, ramp), low in zip(bands, (y + 262 * thick, y + 900), strict=True):
            xs = np.linspace(x0, x1, 40)
            edge = [(x, top + 5 * math.sin(x / 17) + 3 * math.sin(x / 7.3)) for x in xs]
            self._band(edge, low, tuple(self._bruise(q, hurt) for q in ramp))
        aside = self.at[0] + max(118 / zoom, min(150 / zoom, wound * wide / 2 + 40))        # beside a wound, in sight
        self.mark("skin", aside, y + 14 * thick, 8, "top")
        self.mark("dermis", aside, y + 130 * thick, 8, "deep")
        r = _noise(41, 200)
        for k in range(22):                                                        # fibres of the dermis
            fx, fy = -230 + 460 * r[k], y + (62 + 168 * r[k + 30]) * thick
            pts = [(fx + 11 * j, fy + 5 * math.sin(j * 1.1 + 9 * r[k + 60]) + 3 * j * (r[k + 90] - 0.5)) for j in range(6)]
            if all(abs(px) > cut(py) + 6 for px, py in pts):
                self.rope(pts, 4.5, tuple(self._bruise(q, hurt) for q in ("#8f2f50", "#d4687c", "#f39a98")), line=None)
        for k in range(26):                                                        # globes of fat
            row, i = divmod(k, 9)
            self.blob(-208 + 52 * i + 26 * (row % 2), y + (292 + 45 * row) * thick, 25, 22, "fat", square=2.6)
            self.mark("fat", -208 + 52 * i + 26 * (row % 2), y + (292 + 45 * row) * thick, 22)
        for row in range(3, -1, -1):                                               # the epidermis, from below: every row flatter and paler
            h = (15, 11, 8, 6)[3 - row] * thick
            yy = y + (4, 11, 20, 32)[row] * thick
            ramp = [("#e8a07c", "#fcc79c", "#ffe2c0", "#fff2dc"), ("#d98a68", "#f3ae84", "#fccda4", "#ffe4c4"), ("#c8705c", "#e8937a", "#f7b798", "#ffd9bc"), ("#a84a58", "#cf6e70", "#ea9488", "#fcbca4")][row]
            for i in range(-9, 10):
                x = (i + 0.5 * (row % 2)) * 27
                push = cut(yy)
                aside = min(1.0, push / 9)                                         # with the wound closed nothing is pushed: the row is whole again
                if push > 0 and abs(x) < push + 12:
                    if abs(x) < push - 4:
                        continue
                    x += (math.copysign(push + 13, x or 1) - x) * aside
                if any(abs(x - hx) < 7 and yy - y < hd for hx, hd in holes) and row < 2:
                    continue
                self.blob(x, yy, 13.6, h * 0.72, tuple(self._bruise(q, 0.7 * hurt) for q in ramp), square=2.8, line="#8a3a48")
        for hx, hd in holes:
            if hd > 1:
                pts = [(hx + 1.5 * math.sin(j), y - 5 + (hd + 5) * j / 8) for j in range(9)]
                self.rope(pts, 13, ("#3c0a1c", "#5c1024", "#7a1a2c"), line=LINE)
        if wound > 0.02:
            side = [(cut(yy), yy) for yy in np.linspace(y - 3, y + deep * wound, 14)]
            c.shape([self.point(*p) for p in [*[(-a, b) for a, b in side], *side[::-1]]], ("#4a0b20", "#6e1228", "#981c34"), round_=7, outline=LINE)
            if clot > 0.02:
                self.fibrin([(-cut(y + d) - 4, y + d) for d in (4, 26, 50, 74)], [(cut(y + d) + 4, y + d) for d in (14, 38, 62, 88)], clot)
        if crust > 0.02:
            w = (wound * wide / 2 + 14) * min(1.0, crust * 1.4)
            self.blob(0, y - 1, w, 10 * crust, "crust", square=2.6, wobble=lambda a: 1 + 0.07 * np.sin(7 * a) + 0.05 * np.sin(13 * a))

    def _band(self, edge: Sequence[Point], low: float, ramp: Sequence[str]) -> None:
        """A layer of the picture under an uneven edge, lighter near it."""
        pts = [self.point(*p) for p in edge]
        win = _window(self.c, 0, min(p[1] for p in pts), 360, min(640, self.point(0, low)[1]))
        if win:
            at, xx, yy = win
            top = np.interp(xx[0], [p[0] for p in pts], [p[1] for p in pts])
            deep = (yy - top) / (230 * self.zoom)
            _ink(self.c, at, deep > 0, 0.95 - 0.75 * np.sqrt(np.clip(deep, 0, 1)), ramp, LINE, 1.0)

    @staticmethod
    def _bruise(q: str, k: float) -> str:
        return q if k <= 0 else "#" + "".join(f"{round(a + (b - a) * 0.55 * k):02x}" for a, b in zip(rgb(q), (74, 26, 92), strict=True))

    # ------------------------------------------------------------------------- the blood and its vessel
    def vessel(self, w: Vessel, beat: float, *, flow: float = 0.0, speed: float = 74.0, pulse: float = 0.0, faces: bool = True, mood: str = "happy", count: int = 15, full: float = 1.0) -> None:
        """The vessel with its blood that runs. flow: seconds of running (give it `t`, or a time that slows down). pulse: 0..1, the push of a heartbeat, that opens it a little. full: how many of its red cells it still has."""
        c = self.c
        half = w.half + 5 * pulse
        x0, x1 = self.at[0] - 200 / self.zoom, self.at[0] + 200 / self.zoom
        a, b = self.point(x0, -half - 8), self.point(x1, half + 8)
        win = _window(c, a[0], a[1], b[0], b[1])
        if win:
            at, _, yy = win
            d = np.abs(yy - self.point(0, 0)[1]) / (half * self.zoom + 8)
            ramp = ("#4e0a26", "#6a1030", "#8a183a", "#a52444")
            c.px[at] = _ramp(ramp)[choose(np.clip(0.95 - d * 0.8, 0, 0.999), 4, c.bayer[at], c.mix)]
        for side in (-1, 1):                                                       # the dark beyond an opening
            for (s, n), g in w.gap.items():
                k = _value(g, beat)
                if s == side and k > 0.05:
                    gx, gy = w.mouth(s, n)
                    self.blob(gx, gy, 15 * k, 26, ("#6a1030", "#8a183a"), line=None)
        span = 2 * w.pitch * 5
        r = _noise(17, 4 * count)
        for k in range(count):
            if k / count > full:
                continue
            q = r[4 * k:4 * k + 4]
            x = ((k + 0.7 * q[0]) / count * span + (flow * speed)) % span - span / 2
            y = (q[1] - 0.5) * 1.35 * (half - 17) + 5 * math.sin(self._turn(6, q[2]))
            self.red(x, y, 16, spin=0.9 * math.sin(self._turn(5, q[3])), mood=mood if faces and k % 3 == 0 else "", look=(0.8, 0), seed=k, who=f"run{k}")
        for side in (-1, 1):
            self.mark("vessel", self.at[0] - 70 / self.zoom, side * (half + w.thick / 2), w.thick / 2, side)
            self._net(w, side, beat)
            for n in range(-5, 6):
                x, y, turn = self._cell(w, side, n, beat, half)
                self.blob(x, y, w.pitch / 2 - 1.5, w.thick / 2 + 1.5, "wall", square=3.2, angle=turn)
                worried = max(w.open(side, n, beat), w.open(side, n - 1, beat))
                self.blob(x, y, 11, 7.5, "nucleus", angle=turn, line=None)
                if faces and n % 2 == 0:
                    self.face(x, y - 1, 0.62, "wow" if worried > 0.2 else "calm", (0, 0.6 * side), seed=n + 30 * side)

    def _cell(self, w: Vessel, side: int, n: int, beat: float, half: float) -> tuple[float, float, float]:
        """A cell of the wall. Beside an opening it steps back and turns outwards."""
        left, right = w.open(side, n - 1, beat), w.open(side, n, beat)
        x = n * w.pitch + 13 * left - 13 * right
        far = sum(3.5 * (w.open(side, m, beat)) * (1 if m < n else -1) for m in (n - 2, n + 1))
        y = side * (half + w.thick / 2 + 7 * max(left, right))
        return x + far, y + side * 1.2 * math.sin(self._turn(8, n / 7)), side * 0.42 * (right - left)

    def _net(self, w: Vessel, side: int, beat: float) -> None:
        for line in (0, 1):
            for n in range(-9, 9):
                a, b = w.knot(side, line, n), w.knot(side, line, n + 1)
                if not self._seen((a[0] + b[0]) / 2, a[1], 60):
                    continue
                state = w.cut.get((side, line, n))
                k = 0.0 if state is None else _value(state, beat)
                if k < 0.02:
                    self.mark("thread", (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 5, f"{side}_{line}_{n}")
                    self.rope([a, b], 4.2, "thread", twist=5)
                    continue
                for p, q, s in ((a, b, 1), (b, a, -1)):                              # each half springs back and curls
                    m = 0.5 - 0.26 * k
                    ex, ey = p[0] + (q[0] - p[0]) * m, p[1] + (q[1] - p[1]) * m
                    droop = side * 11 * k * (1 + 0.15 * math.sin(self._turn(9, n / 5 + s / 3)))
                    self.rope([p, ((p[0] + ex) / 2, (p[1] + ey) / 2 + 0.2 * droop), (ex, ey + 0.6 * droop), (ex - s * 4 * k, ey + droop)], 4.2, "thread")

    def spill(self, w: Vessel, side: int, n: int, k: int, since: float, *, last: float = 0.75, mood: str = "wow", gone: float = 0.0, reach: float = 1.0) -> Point | None:
        """Red cell number k that leaves through an opening, `since` seconds ago, and stays outside. gone: 0..1 it is cleaned away. Returns where it is."""
        if since < 0 or gone >= 1:
            return None
        gx, gy = w.mouth(side, n)
        q = _noise(100 + 7 * k, 4)
        row, i = divmod(k, 5)
        rest = (gx + ((i * 2 % 5) - 2 + 0.4 * (q[0] - 0.5) + 0.5 * (row % 2)) * 33 * reach, side * (w.half + w.thick + 62 + 27 * row + 9 * q[1]))
        u = min(1.0, since / last)
        if u < 0.35:                                                               # it squeezes through
            p = smooth(u / 0.35)
            x, y, thin = gx, gy - side * 34 * (1 - p) + side * 8 * p, 1 - 0.42 * math.sin(math.pi * p)
        else:
            p = out((u - 0.35) / 0.65, 3)
            x, y, thin = gx + (rest[0] - gx) * p, gy + side * 8 + (rest[1] - gy - side * 8) * p, 1.0
        y += 2.5 * math.sin(self._turn(7, q[2]))
        self.red(x, y, 16 * (1 - gone), spin=0.5 * math.sin(4 * q[3] + self._turn(3)), thin=thin, mood=mood if k % 2 == 0 else "", look=(0, -0.7 * side), seed=k, who=f"out{k}")
        return x, y

    def red(self, x: float, y: float, r: float = 16, *, spin: float = 0.0, thin: float = 1.0, mood: str = "", look: Point = (0, 0), seed: int = 0, who: object = None) -> None:
        """A red blood cell: a disc that is hollow in the middle."""
        self.mark("red", x, y, r, who)
        self.blob(x, y, r * thin, r * (1 - 0.24 * abs(math.sin(spin))) / max(thin, 0.6) ** 0.5, "red", angle=0.6 * spin, dent=0.0 if mood else 0.8)
        if mood:
            self.face(x, y - 0.08 * r, r / 21, mood, look, seed=seed)

    def platelet(self, x: float, y: float, r: float = 9, *, awake: float = 0.0, mood: str = "", who: object = None) -> None:
        """A platelet: a small smooth disc that puts out arms when it wakes up (awake 1) and plugs a hole."""
        self.mark("platelet", x, y, r, who)
        turn = self._turn(4, x / 97)
        self.blob(x, y, r, r, "platelet", wobble=lambda a: 1 + awake * 0.42 * np.maximum(0, np.cos(6 * a + turn)) ** 3 + 0.04 * np.sin(3 * a))
        if mood:
            self.face(x, y, r / 17, mood, seed=round(x))

    def white(self, x: float, y: float, r: float = 30, *, mood: str = "happy", look: Point = (0, 0), eat: float = 0.0, who: object = None) -> None:
        """A white cell that cleans: soft, always changing. eat: 0..1, it swells as it swallows."""
        self.mark("white", x, y, r, who)
        a0 = self._turn(3, y / 211)
        self.blob(x, y, r * (1 + 0.12 * eat), r * (1 - 0.06 * eat), "white", wobble=lambda a: 1 + 0.09 * np.sin(3 * a + 2 * a0) + 0.06 * np.sin(5 * a - 3 * a0))
        for k in range(3):
            self.blob(x + r * (0.36 * math.cos(2.1 * k + 0.5)), y + r * (0.36 * math.sin(2.1 * k + 0.5) + 0.24), r * 0.24, r * 0.2, "nucleus", line=None)
        self.face(x, y - 0.25 * r, r / 24, mood, look, seed=3)

    # ------------------------------------------------------------------------- what harms and what cures
    def drop(self, x: float, y: float, r: float = 13, *, mood: str = "", stretch: float = 0.0, who: object = None) -> None:
        """A drop of poison or of a drug that falls. stretch: 0..1 with its speed."""
        self.mark("drop", x, y, r, who)
        self.blob(x, y, r * (1 - 0.22 * stretch), r * (1 + 0.5 * stretch), "toxin", wobble=lambda a: 1 + 0.34 * np.maximum(0, -np.sin(a)) ** 6)
        if mood:
            self.face(x, y + 0.12 * r, r / 19, mood, seed=round(x))

    def toxin(self, x: float, y: float, r: float = 17, *, to: float = -90.0, bite: float = 0.0, mood: str = "angry", asleep: float = 0.0, size: float = 1.0, who: object = None) -> None:
        """An enzyme of a poison: a green ball with scissors. x, y: the point that its blades cut. to: degrees of the direction in which it cuts (-90 up). bite: 1 closed .. 0 open.
        asleep: 0..1, blocked by an antibody: it loses its colour and its blades fall."""
        r *= size
        a = math.radians(to)
        ux, uy = math.cos(a), math.sin(a)
        bx, by = self.toxin_middle(x, y, r, to)
        self.mark("toxin", bx, by, r, who)
        ramp = RAMPS["toxin"] if asleep < 0.05 else tuple("#" + "".join(f"{round(p + (q - p) * 0.72 * asleep):02x}" for p, q in zip(rgb(h), (150, 158, 178), strict=True)) for h in RAMPS["toxin"])
        spread = math.radians(4 + 34 * (1 - bite) * (1 - 0.6 * asleep) + 16 * asleep)
        steel = ("#7f88b4", "#b9c2e4", "#eef3ff") if asleep < 0.5 else ("#5f6480", "#7f849e", "#a4a8bd")
        for s in (-1, 1):                                                          # two hooked blades that turn on the ball and meet at x, y
            d = a + s * spread
            vx, vy, wx, wy = math.cos(d), math.sin(d), -math.sin(d) * s, math.cos(d) * s
            at = lambda f, w, vx=vx, vy=vy, wx=wx, wy=wy: (bx + r * (0.35 * ux + f * vx + w * wx), by + r * (0.35 * uy + f * vy + w * wy))
            blade = [at(0.3, 0.12), at(0.9, 0.3), at(1.4, 0.24), at(1.78, 0.0), at(1.36, 0.72), at(0.9, 0.84), at(0.3, 0.62)]
            self.c.shape([self.point(*p) for p in blade], steel, round_=4 * self.zoom, outline=LINE)
        self.blob(bx, by, r, r, ramp, wobble=lambda q: 1 + 0.1 * np.maximum(0, np.cos(7 * q + 1)) ** 2)
        self.face(bx, by - 0.05 * r, r / 19, "asleep" if asleep > 0.5 else mood, (ux * 0.8, uy * 0.8), seed=round(x))

    @staticmethod
    def toxin_middle(x: float, y: float, r: float = 17, to: float = -90.0) -> Point:
        """The middle of the ball of a toxin whose blades cut at x, y: where an antibody takes it."""
        a = math.radians(to)
        return x - math.cos(a) * 2.05 * r, y - math.sin(a) * 2.05 * r

    def antibody(self, x: float, y: float, size: float = 1.0, *, to: float = 90.0, mood: str = "happy", grip: float = 0.0, who: object = None) -> None:
        """An antibody of a serum or of the body: a blue Y that grabs. x, y: what it holds, between its two arms; to: degrees of the direction in which it looks (90 down). grip: 0 open .. 1 closed round it."""
        a = math.radians(to)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        jx, jy = x - ux * 31 * size, y - uy * 31 * size
        self.mark("antibody", jx, jy, 16 * size, who)
        self.rope([(jx - ux * 27 * size, jy - uy * 27 * size), (jx, jy)], 11 * size, "medicine")
        for s in (-1, 1):
            w = (25 - 5 * grip) * size
            elbow = (jx + ux * 13 * size + s * nx * w * 0.8, jy + uy * 13 * size + s * ny * w * 0.8)
            tip = (jx + ux * 31 * size + s * nx * w * (1.0 - 0.12 * grip), jy + uy * 31 * size + s * ny * w * (1.0 - 0.12 * grip))
            self.rope([(jx, jy), elbow, tip], 10 * size, "medicine")
        self.blob(jx, jy, 12.5 * size, 12.5 * size, "medicine")
        self.face(jx, jy - 1, 0.62 * size, mood, (ux * 0.8, uy * 0.8), seed=round(x + y))

    def germ(self, x: float, y: float, r: float = 15, *, mood: str = "angry", angle: float = 0.0, who: object = None) -> None:
        """A bacterium, with its hairs."""
        self.mark("germ", x, y, 1.2 * r, who)
        for k in range(5):
            s = (k - 2) * 0.34 * r
            wave = [(x - math.sin(angle) * 0 + s + 1.6 * math.sin(self._turn(24, k / 5) + j), y + (0.6 + 0.28 * j) * r) for j in range(4)]
            self.rope(wave, 2.2, "germ", line=None)
        self.blob(x, y, 1.45 * r, 0.9 * r, "germ", angle=angle, square=2.6)
        self.face(x, y - 0.1 * r, r / 18, mood, seed=round(x))

    def fibrin(self, left: Sequence[Point], right: Sequence[Point], upto: float = 1.0, *, width: float = 3.6) -> None:
        """The threads of a clot between two edges, one after another: every point of one side goes to two of the other."""
        pairs = [(p, right[(i + j) % len(right)]) for i, p in enumerate(left) for j in (0, 1)]
        if pairs and upto * len(pairs) >= 1:
            a, b = pairs[int(min(upto, 0.999) * len(pairs)) // 2]
            self.mark("fibrin", (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 6, "net")
        for i, (a, b) in enumerate(pairs):
            u = out(min(1.0, max(0.0, upto * len(pairs) - i)), 3)
            if u > 0.02:
                sag = 4 * math.sin(self._turn(5, i / 7))
                p = [(a[0] + (b[0] - a[0]) * q * u, a[1] + (b[1] - a[1]) * q * u + sag * math.sin(math.pi * q)) for q in (0, 0.25, 0.5, 0.75, 1)]
                self.rope(p, width, "fibrin")

    def fang(self, x: float, y: float, depth: float, *, width: float = 17.0, long: float = 260.0) -> None:
        """A hollow tooth that comes from above. y: the surface; depth: how far under it is its tip."""
        tip = y + depth
        self.mark("fang", x, tip - 45, width / 2)
        pts = [(x - width / 2, tip - long), (x + width / 2, tip - long), (x + width * 0.46, tip - 60), (x + 1.5, tip), (x - 1.5, tip), (x - width * 0.46, tip - 60)]
        self.c.shape([self.point(*p) for p in pts], RAMPS["fang"], round_=5 * self.zoom, outline=LINE)
        self.rope([(x, tip - long), (x, tip - 8)], 3.4, ("#2c9440", "#62c942", "#aef05a"), line=None)

    def tube(self, x: float, y: float, blood: float = 1.0, *, w: float = 46.0, h: float = 150.0, tilt: float = 0.0, clotted: float = 0.0) -> None:
        """A test tube with blood that is tilted to see whether it has clotted: liquid blood keeps its surface level, a clot turns with the glass. x, y: its bottom; tilt: degrees."""
        a = math.radians(tilt)
        self.mark("tube", x + h * 0.3 * math.sin(a), y - h * 0.3 * math.cos(a), w / 2)
        turn = lambda p: (x + p[0] * math.cos(a) - p[1] * math.sin(a), y + p[0] * math.sin(a) + p[1] * math.cos(a))
        bottom = [(w / 2 * math.sin(q), -w / 2 + w / 2 * math.cos(q)) for q in np.linspace(math.pi / 2, -math.pi / 2, 14)]
        glass = [(w / 2, -h), *bottom, (-w / 2, -h)]
        self.c.shape([self.point(*turn(p)) for p in glass], ("#5a6ea8",), outline="#dfeaff", alpha=0.35)
        lean = math.tan(math.radians(max(-62.0, min(62.0, tilt)))) * (1 - clotted)
        top = -h * 0.55 * blood - 8
        inner = 4
        surface = [(-w / 2 + inner, max(-h + 4, top - lean * (-w / 2))), (w / 2 - inner, max(-h + 4, top - lean * (w / 2)))]
        low = [(p[0] * (w - 2 * inner) / w, p[1] - inner) for p in bottom]
        self.c.shape([self.point(*turn(p)) for p in [surface[1], *low, surface[0]]], RAMPS["red"][:4], round_=6, outline=None)
        self.rope([turn((-w / 2 + 9, -h + 14)), turn((-w / 2 + 9, -w / 2))], 3, ("#c4d8ff", "#ffffff"), line=None, alpha=0.7)
        self.rope([turn((-w / 2 - 4, -h)), turn((w / 2 + 4, -h))], 6, ("#9fb4e0", "#dfeaff", "#ffffff"))


def arrive(since: float, start: Point, end: Point, dur: float = 0.45, bend: float = 24.0) -> Point:
    """A path that ARRIVES when `since` is 0 (seconds to its hit are negative), with a small curve: for antibodies, toxins and threads."""
    u = smooth(min(1.0, max(0.0, 1 + since / dur)))
    dx, dy = end[0] - start[0], end[1] - start[1]
    n = math.hypot(dx, dy) or 1.0
    s = bend * math.sin(math.pi * u)
    return start[0] + dx * u - dy / n * s, start[1] + dy * u + dx / n * s


def squash(since: float, strength: float = 0.25) -> float:
    """Size of a thing that has just been hit: 1 with a jump that calms down."""
    return 1 + strength * math.exp(-since / 0.09) * math.cos(26 * since) if since >= 0 else 1.0


__all__ = ["DEEP", "HURT", "RAMPS", "Body", "Vessel", "arrive", "back", "blob", "healed", "rope", "squash"]
