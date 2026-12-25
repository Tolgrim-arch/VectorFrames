"""Digital failures over any scene: a glitch that breaks the world, a blue screen, a blackout with sparks, a world that comes apart in pixels. They touch the light, the things and the sky, and they sound.

    from vectorframes.faults import fault
    crash = fault("bluescreen", at=1.4, text="El juego dejó de funcionar")
    street = scenery("tokyo-street", "night").stand(ana, "street", tall=1.5)
    scene.add(*crash.over(street, s.duration, camera))                     # a lit 3D place: the sky itself turns into the blue screen
    scene.add(*crash.around(s.duration, hero, title))                      # any other scene: your things are the world that fails
    crash.sound(design, s.start, s.duration)                               # in sound_design.py

`weather=` in `over` puts it under a weather: a blackout in a storm. The glitch and the blue screen are here; the blackout and `sparks`, `arc` in `faults_power`; the pixels in `faults_pixels`. Skill: vf-faults.
"""

from __future__ import annotations

import copy
import math
import random
import re
import textwrap
from collections.abc import Callable, Sequence
from dataclasses import replace
from itertools import pairwise
from typing import Any

from vectorframes.animation import Anim
from vectorframes.colour import mix
from vectorframes.elements import PAGE, Element, Group, Outline, Path, Rect, Text
from vectorframes.pathmath import bounds
from vectorframes.places import Camera, Glow, Place, Sheet, Unlit, _basis, _Eye, dot, normal
from vectorframes.shaders import Effect, Shader, chroma, grade, retimed
from vectorframes.weather import _Of

W, H = 1080, 1920
MISSING = ("#ff2bd1", "#17111f")                                                # the chequers of a texture that was not found, as in every game
BLUE = "#0b5fd8"
Clock = Callable[[float], float]
same: Clock = lambda t: t

KINDS: dict[str, tuple[tuple[str, ...], str]] = {                               # name: what else it answers to, what it is
    "glitch": (("fallo", "fallo digital", "fallo grafico", "bug", "bug grafico", "interferencia", "artefactos", "glitch digital"), "the picture tears and things of the world lose their texture, turn into wires, float or leave a trail; they stay broken"),
    "bluescreen": (("pantalla azul", "pantallazo azul", "blue screen", "bsod", "crash", "cuelgue"), "the world hiccups, freezes, and the sky turns into a blue screen with a sad face; then it covers everything"),
    "blackout": (("apagon", "corte de luz", "corte electrico", "apagon con chispas", "power cut", "power outage", "chispas"), "lamps blink and go off, from the far end to here, and sparks jump, bounce on the floor and light the place for an instant"),
    "pixels": (("pixeles", "mundo en pixeles", "pixelado", "deshacerse en pixeles", "desintegracion", "disintegration", "dissolve", "voxels"), "the world comes apart in cubes of its own colours that the wind takes, and leaves an empty level, or another scene"),
}


def kind_of(name: str) -> str:
    plain = lambda s: s.lower().strip().translate(str.maketrans("áéíóúüñ", "aeiouun")).replace("-", " ").replace("_", " ")
    for k, (others, _) in KINDS.items():
        if plain(name) in (k, *others):
            return k
    raise ValueError(f"no fault {name!r}: use {', '.join(f'{k} ({o[0]})' for k, (o, _) in KINDS.items())}")


def apart(times: Sequence[float], least: float = 1.0) -> tuple[float, ...]:
    """Moments in order, never so near that the screen blinks."""
    out = tuple(sorted(float(t) for t in times))
    if any(b - a < least - 1e-9 for a, b in pairwise(out)):
        raise ValueError(f"failures need at least {least:g} s between them: a screen that blinks faster can hurt people with epilepsy")
    if out and out[0] < 0:
        raise ValueError("a failure happens inside the scene: at >= 0")
    return out


def shown(when: Callable[[float], bool]) -> Anim:
    """The opacity of something that is there or is not: 1 or 0. What is at 0 is not painted, so several worlds cost what one does."""
    return _Of(lambda t: 1.0 if when(t) else 0.0)


# ----------------------------------------------------------------------------- the world that fails
class World:
    """The scene as it was, and as many copies of it as the failure needs, each one broken in its way."""

    def __init__(self, dur: float, id: str, *, place: Place | None = None, camera: Camera | None = None, weather: Any = None, things: Sequence[Element] = (), w: float = W, h: float = H, floor: float = 1500) -> None:
        self.dur, self.id, self.place, self.cam, self.things, self.w, self.h, self.floor = dur, id, place, camera or Camera(), list(things), w, h, floor
        if place is not None:
            self.w, self.h = place.w, place.h
            self.sheets, self.lamps, self.weather = list(place.sheets), list(place.lamps), weather
            self._spare = copy.copy(weather)                                       # before `over` takes what it has to take
        self.normal = Group(f"{id}_now", children=self._elements(place, weather) if place is not None else self.things)

    def _elements(self, p: Place, weather: Any = None, **kw: Any) -> list[Element]:
        body = weather.over(p, self.dur, self.cam, id=self.id) if weather is not None else [p.element(self.id, self.dur, self.cam, **kw)]
        return [*body, *self.things]

    def again(self, tag: str, change: Callable[[Place], Any] | None = None, *, clock: Clock = same, weather: bool = True, **kw: Any) -> Group:
        """Another copy of the scene. change: what is done to its place, whose sheets, lamps and light are its own; kw: behind, within, as in `Place.element`."""
        if self.place is None:
            return Group(f"{self.id}_in_{tag}", children=[retimed(e, clock, f"_again_{tag}") for e in self.things])
        q = copy.copy(self.place)
        q.sheets, q.lamps = list(self.sheets), list(self.lamps)
        q.__dict__["_sil"] = self.place.__dict__.setdefault("_sil", {})             # the same people: their shadows are measured once
        if change is not None:
            change(q)
        sky = None
        if weather and self._spare is not None:
            sky = copy.copy(self._spare)
            sky.light = q.light
        return Group(f"{self.id}_in_{tag}", children=[retimed(e, clock, f"_again_{tag}") for e in self._elements(q, sky, **kw)])

    def people(self) -> list[Element]:
        """The characters that stand in the place, as they are drawn."""
        name = re.compile(re.escape(self.id) + r"_f\d+")
        return [] if self.place is None else [e for e in self.normal.iter() if name.fullmatch(e.id)]

    def eye(self, t: float) -> _Eye:
        assert self.place is not None
        return _Eye(self.place.space, self.cam.at(t))


class Fault:
    """A failure of the world. Make it with `fault(...)`."""

    kind = ""

    def __init__(self, at: float | Sequence[float] = 1.0, *, seed: int = 1) -> None:
        self.at = apart([at] if isinstance(at, (int, float)) else at)
        if not self.at:
            raise ValueError("say when it fails: at=1.2")
        self.seed = seed

    def over(self, place: Place, dur: float, camera: Camera | None = None, *, weather: Any = None, things: Sequence[Element] = (), id: str = "place") -> list[Element]:
        """The elements of a scene: a lit 3D place, with its characters standing, that fails. weather: a `weather(...)` over it (the place is built with its light, as always).
        things: a title, a prop: what is in front of the place and fails with it. What you add to the scene after this does not fail."""
        self._check(dur)
        return self._scene(World(dur, id, place=place, camera=camera, weather=weather, things=things))

    def around(self, dur: float, *things: Element, floor: float = 1500, id: str = "f", w: float = W, h: float = H) -> list[Element]:
        """The same for a flat scene: your things, with their background, are the world. floor: y where sparks bounce."""
        self._check(dur)
        if not things:
            raise ValueError("around(dur, background, hero...): give it what has to fail")
        return self._scene(World(dur, id, things=things, w=w, h=h, floor=floor))

    def _check(self, dur: float) -> None:
        if self.at[0] >= dur:
            raise ValueError(f"it fails at {self.at[0]:g} s and the scene lasts {dur:g} s: at counts from the beginning of the scene")

    def _scene(self, world: World) -> list[Element]:
        raise NotImplementedError

    def sound(self, design: Any, start: float = 0.0, dur: float | None = None, *, gain: float = 1.0) -> None:
        """Its sound in a `SoundDesign`: `start` is the second at which the scene begins."""
        from vectorframes.faults_sound import fault_sound

        fault_sound(self, design, start, dur, gain)


# ----------------------------------------------------------------------------- the picture that tears
class Sometimes(Shader):
    """A shader that is only there while `on(t)`: a filter over the whole frame costs time also when it does nothing."""

    def __init__(self, id: str, children: Sequence[Element], *effects: Any, on: Callable[[float], bool], **kw: Any) -> None:
        super().__init__(id, children, *effects, **kw)
        self.on, self.clock = on, None

    def _is(self, t: float) -> bool:
        return self.on(self.clock(t) if self.clock else t)

    def vary(self, t: float) -> dict[str, str]:
        return {"_g|style": "" if self._is(t) else "filter:none", **super().vary(t)}

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        out = super()._shape(t, prefix)
        ref = f'<g filter="url(#{prefix}{self.id}_fx)">'
        if PAGE.get() is None:
            return out if self._is(t) else out[out.index(ref):].replace(ref, "<g>", 1)
        return out.replace(ref, f'<g id="{prefix}{self.id}_g" style="{"" if self._is(t) else "filter:none"}" {ref[3:]}', 1)


def tear(force: Callable[[float], float], *, amount: float = 150, fps: float = 12, seed: int = 1) -> Effect:
    """The signal breaks: bands and blocks of the picture jump sideways, and red and blue come apart. force(t): from 0 to 1."""

    def make(b: Any, src: str, t: float) -> str:
        x, y, w, h = b.area
        f, r = max(0.0, force(t)), random.Random(seed * 1009 + math.floor(t * fps + 1e-6))
        layers = [b.add("feFlood", x=x, y=y, width=w, height=h, flood_color="#808080")]
        for i in range(11):                                                    # the grey says how far each piece jumps: first wide bands, then blocks
            band = i < 6
            tall = h * (r.uniform(0.012, 0.09) if band else r.uniform(0.02, 0.07))
            wide, left = (w, x) if band else (w * r.uniform(0.15, 0.45), x + w * r.uniform(0, 0.8))
            far = 0.5 + r.choice((-1, 1)) * r.uniform(0.08, 0.5) * (0.6 if band else 1)
            layers.append(b.add("feFlood", flood_color="#000000", live={"x": round(left, 1), "width": round(wide, 1), "y": round(y + r.uniform(0.04, 0.92) * h, 1), "height": round(tall if f else 1.0, 1), "flood-color": f"#{round(255 * far):02x}{round(255 * (0.5 + (far - 0.5) * (0 if band else 0.5))):02x}80"}))
        return chroma(20 * f).make(b, b.push(src, b.merge(*layers), 2 * amount * f), t)

    return Effect(make, 0)


def corrupt(id: str, on: Callable[[float], float], *, w: float = W, h: float = H, cell: int = 24, fps: float = 12, stuck: int = 0, after: float = 0.0, seed: int = 1, **kw: Any) -> Group:
    """Blocks of wrong memory over the picture: rows of small squares in the colours of a failure. on(t): how many, from 0 to 1. stuck: how many never go away once `after` has passed."""
    inks = ("#ff2bd1", "#22f0d0", "#f6f7ff", "#17111f", "#ffe14d")

    def squares(k: int, t: float) -> str:
        out, n = [], on(t)
        r = random.Random(seed * 7919 + 31 * math.floor(t * fps + 1e-6))
        groups = [(r, round(9 * n))]
        if stuck and t >= after:
            groups.append((random.Random(seed * 131), stuck))
        for q, many in groups:
            for _ in range(many):
                x, y = q.randrange(int(w / cell)), q.randrange(int(h * 0.06 / cell), int(h * (0.94 if q is r else 0.3) / cell))      # those that stay, away from faces
                for row in range(q.choice((1, 1, 2, 3))):
                    a = x + q.randrange(-2, 3)
                    for _ in range(q.randint(2, 6)):
                        long = q.randint(1, 5)
                        if q.randrange(len(inks)) == k:
                            out.append(f"M{a * cell} {(y + row) * cell}h{long * cell}v{cell}h{-long * cell}Z")
                        a += long + q.choice((0, 0, 1, 3))
        return "".join(out) or "M0 0"

    return Group(id, children=[Path(f"{id}_{k}", d=Outline(lambda t, k=k: squares(k, t)), fill=c) for k, c in enumerate(inks)], **kw)


# ----------------------------------------------------------------------------- things that lose their nature
def _screen(p: Place, s: Sheet) -> tuple[float, float, float, float] | None:
    boxes = [bounds(d) for q, _ in s.body if (d := p.space.outline(q))]
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)) if boxes else None


def _objects(p: Place) -> list[tuple[list[int], tuple[float, float, float, float]]]:
    """The sheets that make one thing (they were built one after another and touch), and where it is seen."""
    out: list[tuple[list[int], list[float], list[float]]] = []
    for i, s in enumerate(p.sheets):
        if not s.seen or s.move:
            continue
        pts = [q for f, _ in s.body for q in f]
        lo, hi = [min(q[c] for q in pts) for c in range(3)], [max(q[c] for q in pts) for c in range(3)]
        if out and i - out[-1][0][-1] == 1 and len(out[-1][0]) < 40 and all(lo[c] < out[-1][2][c] + 0.04 and hi[c] > out[-1][1][c] - 0.04 for c in range(3)):
            ids, a, b = out[-1]
            ids.append(i)
            a[:], b[:] = [min(u, v) for u, v in zip(a, lo, strict=True)], [max(u, v) for u, v in zip(b, hi, strict=True)]
        else:
            out.append(([i], lo, hi))
    seen = []
    for ids, _, _ in out:
        boxes = [b for i in ids if (b := _screen(p, p.sheets[i]))]
        if boxes:
            seen.append((ids, (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))))
    return seen


def chequered(s: Sheet, size: float | None = None) -> Sheet:
    """A sheet without its texture."""
    n = normal(s.body[0][0])
    u, v = _basis(n)
    pts = [q for f, _ in s.body for q in f]
    a, b, off = [dot(q, u) for q in pts], [dot(q, v) for q in pts], dot(n, pts[0])
    wide = max(max(a) - min(a), max(b) - min(b))
    k = max(size or 0.0, wide / 14, 0.05)
    at = lambda x, y: tuple(u[c] * x + v[c] * y + n[c] * off for c in range(3))
    marks = []
    for i in range(math.floor(min(a) / k), math.ceil(max(a) / k)):
        for j in range(math.floor(min(b) / k), math.ceil(max(b) / k)):
            if (i + j) % 2:
                marks.append(([at(i * k, j * k), at((i + 1) * k, j * k), at((i + 1) * k, (j + 1) * k), at(i * k, (j + 1) * k)], Glow(MISSING[0])))
    return replace(s, body=[(f, Glow(MISSING[1])) for f, _ in s.body], marks=marks, far=0.0)


def wired(s: Sheet, color: str = "#3dffb4", thick: float = 0.022) -> Sheet:
    """Only the edges of a sheet, as an editor shows what has not been loaded."""
    n, bars = normal(s.body[0][0]), []
    for f, _ in s.body:
        for p, q in zip(f, [*f[1:], f[0]], strict=True):
            d = [q[c] - p[c] for c in range(3)]
            L = math.sqrt(dot(d, d))
            if L < 1e-6:
                continue
            side = [(n[(c + 1) % 3] * d[(c + 2) % 3] - n[(c + 2) % 3] * d[(c + 1) % 3]) / L * thick / 2 for c in range(3)]
            bars.append(([tuple(p[c] - side[c] for c in range(3)), tuple(q[c] - side[c] for c in range(3)), tuple(q[c] + side[c] for c in range(3)), tuple(p[c] + side[c] for c in range(3))], Glow(color)))
    return replace(s, body=bars or s.body, marks=[], casts=False, takes=False, out=None, far=0.0)


def carried(s: Sheet, by: tuple[float, float, float], **kw: Any) -> Sheet:
    go = lambda faces: [([(x + by[0], y + by[1], z + by[2]) for x, y, z in f], c) for f, c in faces]
    return replace(s, body=go(s.body), marks=go(s.marks), **kw)


def broken(p: Place, level: int = 1, seed: int = 1) -> None:
    """Some things of the place lose their texture, become wires, float or leave copies behind. level: 1 a few, 3 almost all that is large. Each level keeps what the one before broke."""
    r, area = random.Random(seed), p.w * p.h
    size = lambda b: max(0.0, min(b[2], p.w) - max(b[0], 0)) * max(0.0, min(b[3], p.h * 0.94) - max(b[1], p.h * 0.04))
    things = [(ids, size(b)) for ids, b in _objects(p)]
    things = [(ids, a) for ids, a in things if 0.0035 * area < a < 0.3 * area]
    things = [t for _, t in sorted(((r.random() ** (1 / (a / area) ** 0.45), k) for k, (_, a) in enumerate(things)), reverse=True) for t in [things[t]]]      # by lot, the large ones with more numbers
    new: dict[int, list[Sheet]] = {}
    modes = ("missing", "wire", "float", "missing", "trail")
    for k, (ids, _) in enumerate(things[:3 + 4 * level]):
        mode, near = modes[k % len(modes)], r.choice((-1, 1))
        up = (near * r.uniform(0.1, 0.35), r.uniform(0.35, 0.8), -r.uniform(0.0, 0.25))
        for i in ids:
            s = p.sheets[i]
            if mode == "missing":
                new[i] = [chequered(s)]
            elif mode == "wire":
                new[i] = [wired(s)]
            elif mode == "float":
                new[i] = [carried(s, up)]
            else:                                                              # as a window dragged on a computer that hangs
                new[i] = [carried(s, (near * 0.13 * j, 0.11 * j, -0.05 * j), casts=j == 0) for j in range(5)]
    p.sheets = [q for i, s in enumerate(p.sheets) for q in new.get(i, [s])]


class Glitch(Fault):
    """at: one burst or several, 1 s apart; each one breaks more. dur: seconds of each. stays: what breaks stays broken; False: the world recovers. strength: 0.3 a scratch, 1 all of it."""

    kind = "glitch"

    def __init__(self, at: float | Sequence[float] = 1.0, *, dur: float = 0.55, stays: bool = True, strength: float = 0.8, seed: int = 1) -> None:
        super().__init__(at, seed=seed)
        if not 0.15 <= dur <= 0.9:
            raise ValueError("a burst lasts from 0.15 to 0.9 s")
        self.dur, self.stays, self.strength = dur, stays, strength

    def force(self, t: float) -> float:
        for k, a in enumerate(self.at):
            if a <= t + 1e-6 < a + self.dur:
                u = (t - a) / self.dur
                step = random.Random(self.seed * 101 + k * 17 + math.floor(t * 12 + 1e-6)).random()
                return self.strength * (1.0 if u < 0.25 else 0.35 + 0.65 * step) * (1 if u < 0.8 else 0.5)
        return 0.0

    def level(self, t: float) -> int:
        """How many bursts have broken the world at t. Inside a burst it goes, comes back and goes: never more."""
        n = 0
        for k, a in enumerate(self.at):
            u = (t + 1e-6 - a) / self.dur
            if u >= 0 and not 0.3 <= u < 0.5 and (self.stays or u < 1):
                n = k + 1
        return n

    def _scene(self, world: World) -> list[Element]:
        id, most = world.id, max(a for a in self.at)
        levels = [world.normal]
        world.normal.opacity = shown(lambda t: self.level(t) == 0) if world.place is not None else 1.0
        ghosts: list[Element] = []
        if world.place is not None:
            for k in range(1, len(self.at) + 1):
                g = world.again(f"b{k}", lambda q, k=k: broken(q, k, self.seed), clock=same)
                g.opacity = shown(lambda t, k=k: self.level(t) == k)
                levels.append(g)
            for i, who in enumerate(world.people()):                           # the character comes apart in copies
                for j, (dx, ink) in enumerate(((-46, "#22f0d0"), (52, "#ff2bd1"))):
                    twin = Shader(f"{id}_gt{i}{j}", [retimed(who, same, f"_ghost{j}")], grade(tint=ink, mix=0.8), area=(-200, -200, world.w + 400, world.h + 400))
                    ghosts.append(Group(f"{id}_g{i}{j}", x=_Of(lambda t, dx=dx: dx * self.force(t)), opacity=_Of(lambda t: 0.6 if self.force(t) > 0.3 else 0.0), children=[twin]))
        body = Sometimes(f"{id}_tear", [*levels, *ghosts], tear(self.force, amount=0.15 * world.w, seed=self.seed), on=lambda t: self.force(t) > 0, area=(0, 0, world.w, world.h))
        return [body, corrupt(f"{id}_blocks", self.force, w=world.w, h=world.h, cell=round(world.w / 45), stuck=(2 if self.stays else 0), after=most + self.dur, seed=self.seed)]


# ----------------------------------------------------------------------------- the blue screen
def sad_face(id: str, size: float = 200, color: str = "#ffffff", **kw: Any) -> Group:
    """:( drawn, from its left edge and its middle."""
    s = size
    dot_ = lambda y: f"M{0.02 * s:.1f} {y * s:.1f}a{0.09 * s:.1f} {0.09 * s:.1f} 0 1 1 {0.18 * s:.1f} 0a{0.09 * s:.1f} {0.09 * s:.1f} 0 1 1 {-0.18 * s:.1f} 0Z"
    return Group(id, children=[Path(f"{id}_e", d=dot_(-0.27) + dot_(0.27), fill=color), Path(f"{id}_m", d=f"M{0.74 * s:.1f} {-0.52 * s:.1f}Q{0.3 * s:.1f} 0 {0.74 * s:.1f} {0.52 * s:.1f}", fill=None, stroke=color, stroke_width=0.13 * s)], **kw)


def redrawn(id: str, children: Sequence[Element], at: float, dur: float = 0.5, *, w: float = W, h: float = H, rows: int = 14) -> Group:
    """Something that a slow computer paints over the picture, band by band from the top, in steps."""
    tall = h / rows

    def done(t: float) -> str:
        n = math.floor(max(0.0, min(1.0, (t - at) / dur + 1e-6)) * rows * 2 + (1 if t + 1e-6 >= at else 0))
        full, half = divmod(min(n, rows * 2), 2)
        out = (f"M0 0H{w}V{full * tall:.1f}H0Z" if full else "") + (f"M0 {full * tall:.1f}H{w * 0.55:.1f}V{(full + 1) * tall:.1f}H0Z" if half else "")
        return out or "M0 0"

    return Group(id, children=list(children), mask=Path(f"{id}_m", d=Outline(done), fill="#ffffff"), opacity=shown(lambda t: t + 1e-6 >= at))


def open_sky(p: Place) -> tuple[float, float, float]:
    """The largest part of the sky that nothing covers: its left, its right and how far down it goes."""
    k, tops = 27, [p.space.horizon] * 27
    for s in p.sheets:
        for f, _ in s.body if s.seen else ():
            if _extent(f) < 0.02 * max(math.dist(q, f[0]) for q in f) ** 2:    # a wire crosses the sky and hides nothing
                continue
            if line := p.space.outline(f):
                x0, y0, x1, _y = bounds(line)
                for i in range(max(0, math.floor(x0 / p.w * k)), min(k, math.ceil(x1 / p.w * k))):
                    tops[i] = min(tops[i], max(0.0, y0))
    best = max(((j - i) * min(tops[i:j]), -i, j) for i in range(k) for j in range(i + 7, k + 1))
    a, b = -best[1], best[2]
    return p.w * a / k, p.w * b / k, min(tops[a:b])


def screened(p: Place, s: Sheet, blue: str) -> Sheet | None:
    """A sheet that shines (a television, a sign, the glass of a monitor) as a small blue screen with its sad face; None if it is not one, or too small to be read."""
    if not s.seen or s.move or not s.takes:                                    # nor a mountain of the backdrop
        return None
    whole = len(s.body) == 1 and isinstance(s.body[0][1], (Glow, Unlit))         # by day it is off, and it is the same screen
    lights = [s.body[0][0]] if whole else [f for f, c in s.marks if isinstance(c, (Glow, Unlit))]
    n = normal(s.body[0][0])
    if not lights or abs(n[1]) > 0.12:                                         # neither ceilings nor the shade of a lamp
        return None
    f = max(lights, key=lambda q: _extent(q))
    if not whole and _extent(f) < 0.35 * max(_extent(q) for q, _ in s.body) or not (d := p.space.outline(f)):
        return None
    x0, y0, x1, y1 = bounds(d)
    if min(x1 - x0, y1 - y0) < 0.04 * p.w:
        return None
    L, off, mid = math.hypot(n[0], n[2]), dot(n, f[0]), tuple(sum(q[c] for q in f) / len(f) for c in range(3))
    u = (n[2] / L, 0.0, -n[0] / L)
    if p.space._view(mid)[2] < 0.6:
        return None
    if p.space.point(*(m + 0.02 * a for m, a in zip(mid, u, strict=True)))[0] < p.space.point(*mid)[0]:       # to the right, as it is seen from here
        u = (-u[0], 0.0, -u[2])
    a, b = [dot(q, u) for q in f], [q[1] for q in f]
    k = 0.62 * min(max(b) - min(b), (max(a) - min(a)) / 0.8)
    cx, cy = (max(a) + min(a)) / 2 - 0.4 * k, (max(b) + min(b)) / 2

    def at(x: float, y: float) -> tuple[float, float, float]:
        h, far = cx + x * k, (off - n[1] * (cy + y * k)) / L ** 2
        return u[0] * h + n[0] * far, cy + y * k, u[2] * h + n[2] * far

    eye = lambda y: [at(0.12 + 0.1 * math.cos(math.tau * i / 12), y + 0.1 * math.sin(math.tau * i / 12)) for i in range(12)]
    bow = [(0.78 - 0.34 * math.cos(q), 0.5 * math.sin(q) / math.sin(1.25)) for q in (1.25 * (i / 5 - 1) for i in range(11))]
    face = [(z, Glow("#ffffff")) for z in (eye(-0.24), eye(0.24), [at(x - 0.07, y) for x, y in bow] + [at(x + 0.07, y) for x, y in reversed(bow)])]
    return replace(s, body=[(f, Glow(blue))], marks=face) if whole else replace(s, marks=[*s.marks, (f, Glow(blue)), *face])


def _extent(f: Sequence[Any]) -> float:
    """The surface of a flat polygon."""
    x = [sum(a[(c + 1) % 3] * b[(c + 2) % 3] - a[(c + 2) % 3] * b[(c + 1) % 3] for a, b in zip(f, [*f[1:], f[0]], strict=True)) for c in range(3)]
    return math.sqrt(dot(x, x)) / 2


class BlueScreen(Fault):
    """at: the freeze; every screen, sign and lit window of the place shows the face too. full: seconds after it at which the screen covers everything; None: the world stays there, blue. text: what it says, in the language of the video; code: its last line; percent: where the count gets stuck."""

    kind = "bluescreen"

    def __init__(self, at: float = 1.0, *, full: float | None = 1.5, text: str = "El mundo tuvo un problema y necesita reiniciarse.", code: str = "ERROR: MUNDO_NO_RESPONDE", percent: int = 12, label: str = "completado", color: str = BLUE, seed: int = 1) -> None:
        super().__init__(at, seed=seed)
        if len(self.at) > 1:
            raise ValueError("a blue screen happens once in a scene")
        if full is not None and full < 0.6:
            raise ValueError("full: at least 0.6 s after the freeze, so that the blue world is seen, or None")
        self.full, self.text, self.code, self.percent, self.label, self.color = full, text, code, percent, label, color

    def clock(self, t: float) -> float:
        """It hiccups twice, and stops."""
        a = self.at[0]
        for x, y in ((a - 0.95, a - 0.65), (a - 0.3, 1e9)):
            if x <= t < y:
                return max(0.0, x)
        return t

    def _panel(self, id: str, w: float, h: float) -> list[Element]:
        k, start = w / 1080, self.at[0] + (self.full or 0)
        lines = textwrap.wrap(self.text, 23)
        y = 0.25 * h
        out: list[Element] = [Rect(f"{id}_bg", x=w / 2, y=h / 2, w=w + 4, h=h + 4, fill=self.color), sad_face(f"{id}_face", 250 * k, x=96 * k, y=y)]
        y += 250 * k
        for i, line in enumerate(lines):
            out.append(Text(f"{id}_l{i}", text=line, x=96 * k, y=y, size=70 * k, weight=600, fill="#ffffff", align="start"))
            y += 90 * k
        y += 50 * k
        steps = sorted({0, round(self.percent * 0.3), round(self.percent * 0.7), self.percent})
        for i, v in enumerate(steps):
            a, b = start + 0.35 + 0.38 * i if i else 0.0, start + 0.35 + 0.38 * (i + 1) if i < len(steps) - 1 else 1e9
            out.append(Text(f"{id}_p{i}", text=f"{v}% {self.label}", x=96 * k, y=y, size=70 * k, weight=800, fill="#ffffff", align="start", opacity=shown(lambda t, a=a, b=b: a <= t < b)))
        if self.code:
            out.append(Text(f"{id}_code", text=self.code, x=96 * k, y=y + 130 * k, size=36 * k, weight=600, fill=mix(self.color, "#ffffff", 0.72), align="start"))
        return out

    def _sky(self, p: Place, id: str) -> list[Element]:
        x0, x1, low = open_sky(p)
        top, wide = 0.075 * p.h, x1 - x0
        room = max(150.0, min(low - top, 0.42 * p.h))
        full = min(0.62 * room, 0.42 * wide, 330)
        left, size, lines, letter = x0 + max(40.0, 0.09 * wide), full, [], 0.0
        for k in (1.0, 0.85, 0.7, 0.58):                                       # the whole sentence or nothing: the face makes room for it
            for big in (54.0, 46.0, 38.0):
                rows = textwrap.wrap(self.text, max(8, int(0.86 * wide / (0.56 * big))))
                if not lines and (1.12 * k * full + 0.95 * big + 1.28 * big * (len(rows) - 1) + 0.6 * big < room):
                    size, lines, letter = k * full, rows, big
        return [sad_face(f"{id}_face", size, x=left, y=top + 0.56 * size),
                *(Text(f"{id}_l{i}", text=line, x=left, y=top + 1.12 * size + 0.95 * letter + 1.28 * letter * i, size=letter, weight=700, fill="#ffffff", align="start") for i, line in enumerate(lines))]

    def _blue(self, p: Place) -> None:
        c, li = self.color, p.light
        p.light = li.but(key=mix(li.key, "#6fb0ff", 0.75), blue=mix(li.blue, "#2458c8", 0.7), ember="#3f86ee", peach="#a8d0ff", veil="#1546b8", veiled=0.3, air=c, aired=0.26, sky=(c, c), dabs=(c, c, c), haze=mix(c, "#ffffff", 0.12), stars=0)
        cold = lambda faces: [(f, Glow(mix(q, "#8cc4ff", 0.62)) if isinstance(q, Glow) else q) for f, q in faces]
        p.sheets = [screened(p, s, mix(c, "#3f9bff", 0.45)) or replace(s, body=cold(s.body), marks=cold(s.marks)) for s in p.sheets]
        p.lamps = [replace(k, color=mix(k.color, "#7fc0ff", 0.7)) for k in p.lamps]
        p.clouds = []

    def _scene(self, world: World) -> list[Element]:
        a, id = self.at[0], world.id
        painted, end = a + 0.5, a + self.full + 0.42 if self.full is not None else 1e9
        now = retimed(world.normal, self.clock, "")
        now.opacity = shown(lambda t: t < painted + 0.05)
        frozen: Clock = lambda t: self.clock(a)
        if world.place is None:
            blue: Element = Shader(f"{id}_tint", [world.again("blue", clock=frozen)], grade(saturation=0.25, contrast=0.8, tint=self.color, mix=0.62), area=(0, 0, world.w, world.h))
        else:
            sky, p = self._sky(world.place, f"{id}_sky"), world.place
            where = {"within": [(getattr(p, "deep", 4.6) + 0.35, sky)]} if p.inside else {"behind": sky}
            blue = world.again("blue", self._blue, clock=frozen, weather=False, **where)
        out = [now, Group(f"{id}_until", opacity=shown(lambda t: t < end + 0.05), children=[redrawn(f"{id}_first", [blue], a + 0.06, 0.4, w=world.w, h=world.h)])]
        if self.full is not None:
            out.append(redrawn(f"{id}_all", self._panel(f"{id}_s", world.w, world.h), a + self.full, 0.42, w=world.w, h=world.h, rows=12))
        return out


# ----------------------------------------------------------------------------- by its name
def fault(kind: str, at: float | Sequence[float] = 1.0, **options: Any) -> Any:
    """A failure by its name in English or Spanish: glitch, bluescreen (pantalla azul), blackout (apagón), pixels (píxeles). at: the second of the scene at which it happens, on the word that says it.
    Options of each one: see `Glitch`, `BlueScreen`, `faults_power.Blackout` and `faults_pixels.Pixels`."""
    from vectorframes.faults_pixels import Pixels
    from vectorframes.faults_power import Blackout

    make = {"glitch": Glitch, "bluescreen": BlueScreen, "blackout": Blackout, "pixels": Pixels}[kind_of(kind)]
    try:
        return make(at, **options)
    except TypeError as wrong:
        import inspect

        raise ValueError(f"{wrong}. {kind_of(kind)} takes: {', '.join(list(inspect.signature(make).parameters))}") from None


__all__ = ["KINDS", "BlueScreen", "Fault", "Glitch", "Sometimes", "World", "broken", "corrupt", "fault", "kind_of", "redrawn", "sad_face", "tear"]
