"""Energy and magic, drawn: the pieces of `magic.Magic`, which puts them in a lit place or in a flat scene with their light and their sound. Alone:

    portal("gate", at=0.4, x=540, y=1500)                                      # it opens standing on (0, 0); size 1 is a door of 2.4 m, and 330 px are 1 m
    portal("gate", at=0.4, world=[...elements of a scene of 1080x1920...])     # with another scene inside
    back, front = aura("aura", "power", at=0.5, h=660, x=540, y=1500)          # what goes behind somebody of that height, and what goes in front
    motes("dust", "float", color="gold")                                       # points of light in the whole picture; also rise, fall, swirl, gather, burst
    comet("spell", "M100 900Q500 300 900 800", at=0.5)                         # a light that flies along a path and leaves its trail
    speed_lines("rush", "focus", x=540, y=900)                                 # also warp, run and fall
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, _noise1, along
from vectorframes.blasts import METRE, _poly, _smooth, _soft, presence
from vectorframes.colour import mix
from vectorframes.drawing import glow
from vectorframes.elements import Element, Ellipse, Gradient, Group, Outline, Path
from vectorframes.shaders import Shader, dissolve, retimed
from vectorframes.weather import H, W, _bolt, _Of, _ribbon

TAU = math.tau
Point = tuple[float, float]
NONE = "M0 0"


# ----------------------------------------------------------------------------- colours
@dataclass(frozen=True)
class Tone:
    """The four colours of an energy, from its dark edge to its heart."""

    deep: str
    body: str
    light: str
    core: str


TONES: dict[str, tuple[Tone, tuple[str, ...]]] = {
    "violet": (Tone("#4b1fa8", "#8f4dff", "#cfa0ff", "#fdf3ff"), ("violeta", "morado", "purpura", "purple", "arcano", "arcane")),
    "blue": (Tone("#1746b8", "#2f9bff", "#93e2ff", "#f2fdff"), ("azul", "celeste", "electrico", "electric", "ice", "hielo", "agua")),
    "green": (Tone("#0c7a52", "#27cf72", "#a9f77e", "#f8ffe4"), ("verde", "naturaleza", "nature", "toxico", "toxic", "veneno")),
    "gold": (Tone("#cf6a12", "#ffb224", "#ffe27a", "#fffce8"), ("dorado", "oro", "amarillo", "yellow", "light", "luz", "sagrado", "holy")),
    "red": (Tone("#a3172f", "#ff4a36", "#ffa866", "#fff3d2"), ("rojo", "furia", "rage", "peligro", "danger")),
    "pink": (Tone("#b01f86", "#ff5fb8", "#ffb3dd", "#fff4fa"), ("rosa", "rosado", "amor", "love")),
    "dark": (Tone("#140b26", "#3d2168", "#8a4fd0", "#e2b9ff"), ("oscuro", "oscuridad", "sombra", "shadow", "maldito", "cursed", "negro", "black")),
}


def _plain(name: str) -> str:
    return name.lower().strip().translate(str.maketrans("áéíóúüñ", "aeiouun")).replace("-", " ").replace("_", " ")


def tone(color: str | Tone) -> Tone:
    """An energy by its name in English or Spanish, or made from one "#colour", for instance that of a brand."""
    if isinstance(color, Tone):
        return color
    if color.startswith("#"):
        return Tone(colour.shadow(color, 0.55), color, mix(color, "#ffffff", 0.5), mix(color, "#ffffff", 0.92))
    for key, (t, others) in TONES.items():
        if _plain(color) in (key, *others):
            return t
    raise ValueError(f"no energy {color!r}: use {', '.join(f'{k} ({o[0]})' for k, (_, o) in TONES.items())}, or a colour as '#38c0ff'")


# ----------------------------------------------------------------------------- small things
def _star(x: float, y: float, r: float, thin: float = 0.16) -> str:
    """A light with four points."""
    if r < 0.8:
        return ""
    k = r * thin
    return f"M{x:.1f} {y - r:.1f}Q{x + k * .5:.1f} {y - k * .5:.1f} {x + r * .72:.1f} {y:.1f}Q{x + k * .5:.1f} {y + k * .5:.1f} {x:.1f} {y + r:.1f}Q{x - k * .5:.1f} {y + k * .5:.1f} {x - r * .72:.1f} {y:.1f}Q{x - k * .5:.1f} {y - k * .5:.1f} {x:.1f} {y - r:.1f}Z"


def _dot(x: float, y: float, r: float) -> str:
    return f"M{x - r:.1f} {y:.1f}a{r:.1f} {r:.1f} 0 1 1 {2 * r:.1f} 0a{r:.1f} {r:.1f} 0 1 1 {-2 * r:.1f} 0Z" if r >= 0.5 else ""


def _oval(a: float, b: float) -> str:
    return f"M{-a:.1f} 0A{a:.1f} {b:.1f} 0 1 1 {a:.1f} 0A{a:.1f} {b:.1f} 0 1 1 {-a:.1f} 0Z"


def _back(u: float, over: float = 1.7) -> float:
    """From 0 to 1, past it and back."""
    u = max(0.0, min(1.0, u)) - 1
    return 1 + (over + 1) * u ** 3 + over * u * u


def _hash(*v: float) -> float:
    """A number from 0 to 1 that is always the same for the same place."""
    x = math.sin(sum(a * k for a, k in zip(v, (127.1, 311.7, 74.7, 53.3), strict=False))) * 43758.5453
    return x - math.floor(x)


def _streak(pts: Sequence[Point], width: float, tail: float = 0.0) -> str:
    """A line with body along points: a tip at the start and its widest near the end (tail: width there, as a share)."""
    left, right, n = [], [], len(pts) - 1
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(n, i + 1)]
        d = math.hypot(bx - ax, by - ay) or 1.0
        u = i / n
        w = width / 2 * (math.sin(math.pi * u ** 0.75) if not tail else (u ** 0.8) * (1 - (1 - tail) * max(0.0, (u - 0.85) / 0.15)))
        left.append((x - (by - ay) / d * w, y + (bx - ax) / d * w))
        right.append((x + (by - ay) / d * w, y - (bx - ax) / d * w))
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (*left, *right[::-1])) + "Z"


def _ring(id: str, at: float, r: float, flat: float, color: str, dur: float = 0.55, thick: float = 0.2, **kw: Any) -> Path:
    """A wave that opens once and gets thinner."""
    def wave(t: float) -> str:
        u = (t - at) / dur
        if not 0 <= u < 1:
            return NONE
        a, thin = r * (0.18 + 0.82 * (1 - (1 - u) ** 2.6)), thick * (1 - u) ** 1.2
        return _oval(a, a * flat) + _oval(a * (1 - thin), a * flat * (1 - thin))

    return Path(id, d=Outline(wave, (at + 0.02, at + dur * 0.9)), rule="evenodd", fill=color, **kw)


# ----------------------------------------------------------------------------- portal
OPENING, CLOSING = 0.6, 0.42                                                    # seconds
RX, RY = 0.70, 1.13                                                            # metres of a portal of size 1: half its width and half its height


def opening(at: float | None, until: float | None) -> tuple[Anim, Anim]:
    """How open a portal is, across and up: a point, a slit, and then a door that goes past its size and comes back. It closes the other way round."""
    def both(t: float) -> tuple[float, float]:
        x = y = 1.0
        if at is not None:
            u = (t - at) / OPENING
            x, y = (0.0, 0.0) if u < 0 else (max(0.045, _back((u - 0.28) / 0.72, 2.0)), _back(u / 0.5, 1.2))
        if until is not None and t > until:
            u = (t - until) / CLOSING
            x, y = x * max(0.045, 1 - _smooth(u / 0.62) + 0.10 * math.sin(math.pi * min(1.0, u / 0.3))), y * (1 - _smooth((u - 0.5) / 0.5))
        return (x, y) if y > 0.002 else (0.0, 0.0)

    times = [q for q in (at, None if at is None else at + 0.3 * OPENING, None if at is None else at + 0.62 * OPENING, None if at is None else at + OPENING, until, None if until is None else until + CLOSING) if q is not None]
    return _Of(lambda t: both(t)[0], times), _Of(lambda t: both(t)[1], times)


def _edge(rx: float, ry: float, base: float, amp: float, n: int, spin: float, seed: int, steps: int = 7) -> Callable[[float], str]:
    """The outline of a ring of energy: n tongues that lean the way it turns. base, amp: px outside the opening. The end of each tongue is a tip; its back is round."""
    def draw(t: float) -> str:
        pts = []
        for i in range(n):
            a0 = TAU * i / n + spin * t
            long = 0.55 + 0.75 * _hash(i, seed) + 0.25 * _noise1(1.9 * t + 7 * i, seed + i)
            for j in range(steps):
                q = j / steps
                k = (q ** 1.9) if q < 0.86 else (1 - (q - 0.86) / 0.14) * 0.72
                a = a0 + TAU / n * (q + 0.42 * k * long)
                d = base + amp * k * long
                pts.append((math.cos(a) * (rx + d), math.sin(a) * (ry + d)))
        return _soft(pts)

    return draw


def _vortex(id: str, rx: float, ry: float, tn: Tone, spin: float, seed: int) -> list[Element]:
    """The inside of a portal that leads nobody knows where: arms that turn towards a light."""
    def arms(n: int, wide: float, turn: float, speed: float, late: float) -> Callable[[float], str]:
        def draw(t: float) -> str:
            out = []
            for i in range(n):
                a0 = TAU * i / n + speed * t + late
                left, right = [], []
                for j in range(15):
                    q = j / 14
                    r = 1.06 * (1 - q) ** 1.35 + 0.03
                    a = a0 + turn * q
                    w = wide * (0.25 + 0.75 * math.sin(math.pi * min(1.0, q * 0.9 + 0.12))) * (0.4 + 0.6 * r)
                    left.append((math.cos(a - w) * r * rx, math.sin(a - w) * r * ry))
                    right.append((math.cos(a + w) * r * rx, math.sin(a + w) * r * ry))
                out.append(_soft([*left, *right[::-1]]))
            return "".join(out)

        return draw

    dark = mix(tn.deep, "#070414", 0.62)
    return [Ellipse(f"{id}_v0", rx=rx * 1.05, ry=ry * 1.05, fill=Gradient(((0, tn.body, 1), (0.35, tn.deep, 1), (1, dark, 1)), radial=True)),
            Path(f"{id}_v1", d=Outline(arms(5, 0.40, 4.4, spin * 0.8, 0.0)), fill=mix(tn.deep, tn.body, 0.45), opacity=0.8), Path(f"{id}_v2", d=Outline(arms(5, 0.17, 4.7, spin * 1.05, 0.35)), fill=tn.body, opacity=0.95),
            Path(f"{id}_v3", d=Outline(arms(3, 0.07, 5.0, spin * 1.4, 0.9)), fill=tn.light, opacity=0.95),
            glow(f"{id}_v4", 1.0, tn.core, strength=0.95), Path(f"{id}_v5", d=Outline(lambda t: _dot(0, 0, min(rx, ry) * (0.10 + 0.012 * math.sin(7 * t)))), fill=tn.core)]


def portal(id: str, at: float | None = 0.4, until: float | None = None, *, color: str | Tone = "violet", size: float = 1.0, world: Sequence[Element] = (), world_size: Any = None, sx: Any = 1.0, spin: float = 1.5, lift: float = 0.06, floor: bool = True,
           w: float = W, h: float = H, seed: int = 1, **kw: Any) -> Group:
    """A door of energy that stands on (0, 0): a spark, a slit, and it opens; at `until` it closes. at=None: it was already open. size: 1 is 2.4 m high (790 px).
    world: the elements of another scene, w x h px, seen inside it as through a window; without them, a whirl. world_size, sx: the scale of that scene and the width of the door, which `Magic` moves when the door swallows the picture.
    lift: metres between the floor and the door. floor: its light on the floor, for a scene without real lights."""
    tn, r = tone(color), random.Random(seed)
    rx, ry = RX * METRE * size, RY * METRE * size
    mid = -(ry + (lift + 0.05) * METRE * size)
    ox, oy = opening(at, until)
    wide = _Of(lambda t: ox.value(t) * _v(sx, t), [k.t for k in ox.keys]) if isinstance(sx, Anim) else ox
    k = _Of(lambda t: min(1.0, max(0.0, ox.value(t))) * min(1.0, oy.value(t)), [q.t for q in ox.keys])
    px = METRE * size                                                          # px of a metre of a portal of size 1
    halo = glow(f"{id}_halo", 1.0, tn.body, y=mid, strength=0.75)
    halo.scale_x, halo.scale_y = _Of(lambda t: rx * 2.3 * (0.25 + 0.75 * ox.value(t)) * (1 + 0.035 * math.sin(3.1 * t))), _Of(lambda t: ry * 1.75 * oy.value(t) * (1 + 0.035 * math.sin(3.1 * t + 1)))
    halo.opacity = _Of(lambda t: min(1.0, oy.value(t)), [q.t for q in ox.keys])
    kids: list[Element] = [halo]
    if floor:
        pool = glow(f"{id}_pool", 1.0, tn.light, strength=0.7)
        pool.scale_x, pool.scale_y, pool.opacity = rx * 2.1, rx * 0.42, k
        kids.append(pool)
    paint = lambda tag, base, amp, n, turn, fill, **q: Path(f"{id}_{tag}", d=Outline(_edge(rx, ry, base * px, amp * px, n, turn, seed + n)), fill=fill, **q)
    ring = [paint("r0", 0.10, 0.22, 9, spin * 0.75, tn.deep, opacity=0.9), paint("r1", 0.075, 0.145, 11, spin * 1.05, tn.body), paint("r2", 0.045, 0.085, 13, spin * 1.4, tn.light), paint("r3", 0.020, 0.030, 10, spin * 1.75, tn.core)]
    kids.append(Group(f"{id}_ring", y=mid, scale_x=wide, scale_y=oy, children=ring))
    if world:
        hole = Ellipse(f"{id}_hole", rx=rx, ry=ry, fill="#ffffff", scale_x=wide, scale_y=oy)
        fit = max(2 * rx / w, 2 * ry / h) * 1.05
        seen = Group(f"{id}_in", x=0, y=0, children=[Group(f"{id}_ctr", x=-w / 2, y=-h / 2, children=[retimed(e, lambda t: t, "_in") for e in world])]).scale(fit if world_size is None else world_size)
        rim = Ellipse(f"{id}_shade", rx=rx * 1.02, ry=ry * 1.02, fill=Gradient(((0, tn.deep, 0), (0.80, tn.deep, 0), (0.93, tn.body, 0.35), (1, tn.light, 0.9)), radial=True), scale_x=wide, scale_y=oy)
        kids.append(Group(f"{id}_world", y=mid, mask=hole, children=[seen, rim]))
    else:
        core = _vortex(id, rx, ry, tn, spin, seed)
        core[4].scale_x, core[4].scale_y = rx * 0.62, ry * 0.62
        kids.append(Group(f"{id}_void", y=mid, scale_x=wide, scale_y=oy, clip=Ellipse(f"{id}_clip", rx=rx * 1.01, ry=ry * 1.01), children=core))

    turns = [(r.uniform(0, TAU), r.uniform(1.10, 1.42), r.uniform(0.5, 1.1), r.uniform(1.4, 2.6), r.uniform(0.05, 0.10)) for _ in range(7)]

    def orbit(t: float) -> str:
        """Ribbons that run around the ring."""
        out = []
        for a0, far, long, speed, thick in turns:
            a = a0 + speed * spin / 1.5 * t
            breath = far + 0.05 * math.sin(1.7 * t + a0)
            out.append(_streak([(math.cos(a + long * j / 9) * (rx * breath + 0.06 * px * j / 9), math.sin(a + long * j / 9) * (ry * (1 + (breath - 1) * rx / ry))) for j in range(10)], thick * px * 0.8))
        return "".join(out)

    kids.append(Group(f"{id}_orbit", y=mid, scale_x=wide, scale_y=oy, children=[Path(f"{id}_o", d=Outline(orbit), fill=tn.light, opacity=0.85)]))
    bits = [(r.random(), r.uniform(0, TAU), r.uniform(0.35, 1.0), r.uniform(1.0, 1.9), r.random() < 0.35) for _ in range(30)]

    def drawn(star: bool) -> Callable[[float], str]:
        def draw(t: float) -> str:
            """What the door drinks: points that come from outside turning, and are gone at its edge."""
            out, force = [], k.value(t)
            for phase, a0, far, trip, pointed in bits:
                if pointed != star:
                    continue
                u = (t / trip + phase) % 1.0
                d = 1.04 + far * (1 - u) ** 1.5
                a = a0 + spin * (0.5 * t + 1.5 * u * u)
                s = px * (0.075 if star else 0.024) * math.sin(math.pi * min(1.0, 0.06 + u)) ** 0.7 * force
                x, y = math.cos(a) * rx * d, math.sin(a) * (ry + rx * (d - 1))
                out.append(_star(x, y, s) if star else _dot(x, y, s))
            return "".join(out) or NONE

        return draw

    kids += [Path(f"{id}_b0", y=mid, d=Outline(drawn(False)), fill=tn.light), Path(f"{id}_b1", y=mid, d=Outline(drawn(True)), fill=tn.core)]
    if at is not None:                                                         # the spark that opens it, and the air that it moves
        kids += [_ring(f"{id}_w", at + 0.12, ry * 1.9, 1.0, tn.light, 0.6, 0.12, y=mid, opacity=0.8), burst(f"{id}_burst", at, color=tn, size=size, y=mid)]
    if until is not None:
        kids += [_ring(f"{id}_wc", until + CLOSING * 0.95, ry * 1.1, 1.0, tn.light, 0.4, 0.14, y=mid, opacity=0.8), burst(f"{id}_burstc", until + CLOSING * 0.9, color=tn, size=0.8 * size, y=mid)]
    return Group(id, children=kids, **kw)


def _v(v: Any, t: float) -> float:
    return v.value(t) if isinstance(v, Anim) else float(v)


def burst(id: str, at: float, *, color: str | Tone = "violet", size: float = 1.0, n: int = 18, dur: float = 0.8, seed: int = 1, **kw: Any) -> Group:
    """Magic that goes off once: a star, and lights that fly out and hang in the air. size 1 reaches 1.4 m (460 px)."""
    tn, r, R = tone(color), random.Random(seed * 17 + 2), 1.4 * METRE * size
    shots = [(TAU * (i + r.uniform(-0.3, 0.3)) / n, r.uniform(0.45, 1.05), r.uniform(0.7, 1.3), i % 3 == 0) for i in range(n)]

    def flash(z: float) -> Callable[[float], str]:
        def draw(t: float) -> str:
            u = (t - at) / 0.3
            return _star(0, 0, R * 0.62 * z * _smooth(u * 3.4 + 0.25) * (1 - _smooth((u - 0.25) / 0.75)), 0.3) or NONE if 0 <= u < 1 else NONE

        return draw

    def fly(star: bool) -> Callable[[float], str]:
        def draw(t: float) -> str:
            u = t - at
            if not 0 <= u < dur * 1.3:
                return NONE
            out = []
            for a, far, late, pointed in shots:
                if pointed != star:
                    continue
                d, life = R * far * (1 - math.exp(-6.5 * u)), 1 - _smooth((u / (dur * late) - 0.35) / 0.65)
                x, y = math.cos(a) * d, math.sin(a) * d + 0.35 * R * u * u
                if star:
                    out.append(_star(x, y, 0.11 * R * life))
                else:                                                          # a short trail that becomes a point
                    back = d - R * far * (1 - math.exp(-6.5 * max(0.0, u - 0.07)))
                    out.append(_streak([(x - math.cos(a) * back * (1 - j / 4), y - math.sin(a) * back * (1 - j / 4)) for j in range(5)], 0.05 * R * life + 0.1, 0.5) if back > 6 else _dot(x, y, 0.024 * R * life))
            return "".join(out) or NONE

        return draw

    marks = (at + 0.01, at + 0.1, at + dur)
    return Group(id, children=[Path(f"{id}_f", d=Outline(fly(False), marks), fill=tn.light), Path(f"{id}_s", d=Outline(fly(True), marks), fill=tn.core), Path(f"{id}_a", d=Outline(flash(1.0), marks), fill=tn.light), Path(f"{id}_c", d=Outline(flash(0.68), marks), fill=tn.core)], **kw)


# ----------------------------------------------------------------------------- aura
AURAS: dict[str, tuple[tuple[str, ...], str, str]] = {                          # name: what else it answers to, its colour, what it is
    "power": (("poder", "energia", "energy", "power up", "furia"), "gold", "flames of energy that run up the body, a ring that beats on the floor, stones that rise and small bolts"),
    "calm": (("calma", "paz", "halo", "light", "luz", "sagrada", "holy", "cura", "heal"), "blue", "a still light that breathes around somebody, with rays and points that go up"),
    "dark": (("oscura", "oscuro", "sombra", "maldad", "maldita", "evil", "shadow"), "dark", "slow black flames with a violet edge, and bolts"),
}


def aura_kind(name: str) -> str:
    for k, (others, _, _) in AURAS.items():
        if _plain(name) in (k, *others):
            return k
    raise ValueError(f"no aura {name!r}: use {', '.join(f'{k} ({o[0]})' for k, (o, _, _) in AURAS.items())}")


def _tongue(x: float, y: float, s: int, lean: float, long: float, wide: float, bend: float) -> str:
    """One flame with its root at (x, y): it leaves towards its side (s), and turns up until its tip. lean: how far it opens, in px for each px that it goes up; bend: a wave along it."""
    left, right, m = [], [], 7
    for j in range(m + 1):
        q = j / m
        out = s * lean * long * (q - 0.62 * q * q) + bend * long * q * math.sin(3.4 * q)
        half = wide * (1 - q) ** 0.8 * (0.72 + 0.75 * math.sin(math.pi * min(1.0, 0.14 + 0.72 * q)))
        cx, cy = x + out, y - long * q
        left.append((cx - half, cy + 0.10 * long * (q == 0)))
        right.append((cx + half, cy + 0.10 * long * (q == 0)))
    return _soft([*left[:-1], left[-1], (left[-1][0], left[-1][1] - 0.05 * long), *right[:-1][::-1]])


def _flame(w: float, h: float, z: float, amp: float, speed: float, k: Callable[[float], float], seed: int, n: int = 9) -> Callable[[float], str]:
    """An aura of flames around a body of half width w and height h: tongues that are born at the feet, run up both sides and leave by the top. z: 1 the outer layer, less an inner one. amp: how long they are."""
    r = random.Random(seed * 53)
    lots = [(s, (i + r.uniform(-0.25, 0.25)) / n, r.uniform(0.75, 1.3), r.uniform(0.35, 0.8), r.uniform(0, TAU)) for s in (-1, 1) for i in range(n)]
    crown = [(-0.42, 0.72, 1.1), (0.40, 0.80, 2.9), (0.0, 1.18, 0.0), (-0.20, 0.95, 4.4), (0.22, 0.90, 5.3)]
    width = lambda v: w * z * (0.62 + 0.46 * math.sin(math.pi * min(1.0, 0.86 * v + 0.10))) * (1 - 0.55 * max(0.0, v - 0.55) ** 1.3 / 0.35)

    def draw(t: float) -> str:
        force = k(t)
        if force < 0.02:
            return NONE
        tall = 0.80 * h * (0.25 + 0.75 * force)
        grow = 0.45 + 0.55 * force
        side = [(width(v) * grow * 0.96, -tall * v) for v in (j / 9 for j in range(10))]
        out = [_soft([(-side[0][0] * 0.55, 0.055 * h * z), *((-x, y) for x, y in side), (0, -tall * 1.10), *((x, y) for x, y in side[::-1]), (side[0][0] * 0.55, 0.055 * h * z)])]
        for s, phase, big, lean, q in lots:
            v = (phase + speed * t * 0.30) % 1.0
            long = amp * z ** 1.6 * big * force * _smooth((v + 0.05) / 0.22) * (0.80 + 0.35 * math.sin(3.1 * t + q)) * (1 - 0.35 * _smooth((v - 0.75) / 0.25))
            if long > 5:
                out.append(_tongue(s * width(v) * grow * 0.80, -tall * v * 0.98, s, lean * (1 - 0.75 * v * v), long, min(0.30 * long, 0.088 * h * z * (1 - 0.25 * v)), 0.13 * math.sin(4.0 * t + q)))
        for a, up, q in crown:
            long = 1.32 * amp * z ** 1.6 * up * force * (0.86 + 0.22 * _noise1(3.2 * t + 5 * q, seed + 3))
            if long > 5:
                out.append(_tongue(a * w * z * 0.92, -tall * 0.90, 1 if a >= 0 else -1, 0.10, long, min(0.30 * long, 0.13 * h * z), 0.16 * math.sin(4.4 * t + q)))
        return "".join(out)

    return draw


def _hem(w: float, h: float, flat: float, z: float, k: Callable[[float], float], seed: int, n: int = 11) -> Callable[[float], str]:
    """Small flames on the near half of the ring of the floor."""
    r = random.Random(seed * 59)
    lots = [(math.pi * (i + 0.5 + r.uniform(-0.3, 0.3)) / n, r.uniform(0.6, 1.2), r.uniform(0, TAU)) for i in range(n)]

    def draw(t: float) -> str:
        force = k(t)
        if force < 0.05:
            return NONE
        return "".join(_tongue(math.cos(a) * w, math.sin(a) * w * flat, 1 if math.cos(a) > 0 else -1, 0.35 * abs(math.cos(a)), h * big * force * z * (0.72 + 0.4 * _noise1(4.2 * t + q, seed)), 0.12 * h * z, 0.2 * math.sin(6 * t + q)) for a, big, q in lots)

    return draw


def aura(id: str, kind: str = "power", at: float | None = 0.5, until: float | None = None, *, color: str | Tone | None = None, h: float = 660, w: float | None = None, strength: float = 1.0, flat: float = 0.24, seed: int = 1, x: Any = 0.0, y: Any = 0.0) -> tuple[Group, Group]:
    """The energy of somebody who stands on (0, 0) and is h px high: (what goes behind, what goes in front). kind: "power" (poder), "calm" (calma) or "dark" (oscura). w: how wide the body is; by itself, that of a person.
    at, until: it bursts out and goes off; None: it was there, it does not end. flat: how flat the rings of the floor are seen."""
    kind = aura_kind(kind)
    tn, r = tone(color or AURAS[kind][1]), random.Random(seed * 11)
    half = (0.36 * h if w is None else w / 2 + 0.05 * h) * (0.9 + 0.1 * strength)
    on = presence(at, until, 0.32, 0.5)
    force = lambda t: on.value(t) * strength * (1 + (0.32 * math.exp(-4.5 * (t - at)) if at is not None and t >= at else 0.0))
    back: list[Element] = []
    front: list[Element] = []
    halo = glow(f"{id}_halo", 1.0, tn.body if kind != "dark" else tn.light, y=-0.55 * h, strength=0.62)
    halo.scale_x, halo.scale_y = _Of(lambda t: half * 2.7 * (0.5 + 0.5 * force(t)) * (1 + 0.04 * math.sin(6 * t))), _Of(lambda t: h * 1.02 * (0.5 + 0.5 * force(t)) * (1 + 0.04 * math.sin(6 * t)))
    halo.opacity = on
    back.append(halo)
    pool = glow(f"{id}_pool", 1.0, tn.light, strength=0.65)
    pool.scale_x, pool.scale_y, pool.opacity = half * 2.3, half * 2.3 * flat, on
    back.append(pool)

    def waves(trip: float, far: float, thick: float) -> Callable[[float], str]:
        def draw(t: float) -> str:
            out = []
            for i in range(2):
                u = (t / trip + i / 2) % 1.0
                if at is not None and t - u * trip < at:
                    continue
                if until is not None and t - u * trip > until:
                    continue
                a, thin = half * (0.9 + far * u ** 0.75), thick * (1 - u) ** 1.4 * _smooth(u * 9)
                if thin > 0.004:
                    out.append(_oval(a, a * flat) + _oval(a * (1 - thin), a * flat * (1 - thin * 1.3)))
            return "".join(out) or NONE

        return draw

    back.append(Path(f"{id}_waves", d=Outline(waves(0.8 if kind == "power" else 1.9, 1.5, 0.16)), rule="evenodd", fill=tn.light, opacity=0.85))
    if kind == "calm":
        egg = [(math.sin(a) * half * 1.05 * (1 - 0.16 * math.cos(a) * -1), -0.52 * h - math.cos(a) * h * 0.63) for a in (TAU * i / 28 for i in range(28))]
        spokes = [(TAU * (i + r.uniform(-0.25, 0.25)) / 16, r.uniform(0.75, 1.15), r.uniform(0, TAU)) for i in range(16)]

        def beams(t: float) -> str:
            f, out = force(t), []
            for a0, long, q in spokes:
                a, L = a0 + 0.10 * t, h * (0.78 + 0.30 * long * (0.8 + 0.2 * math.sin(1.6 * t + q))) * f
                c, s = math.cos(a), math.sin(a)
                g, a0 = 0.050 * h, 0.35 * half
                out.append(f"M{c * a0 - s * g:.1f} {s * a0 + c * g:.1f}L{c * L:.1f} {s * L:.1f}L{c * a0 + s * g:.1f} {s * a0 - c * g:.1f}Z")
            return "".join(out) if f > 0.02 else NONE

        back.append(Path(f"{id}_beams", y=-0.52 * h, d=Outline(beams), fill=tn.light, opacity=0.42))
        for j, (z, c, o) in enumerate(((1.16, tn.body, 0.30), (1.0, tn.light, 0.40), (0.84, tn.core, 0.55))):
            b = _Of(lambda t, j=j: max(0.001, force(t)) * (1 + 0.028 * math.sin(1.9 * t - 0.8 * j)))
            back.append(Group(f"{id}_e{j}", y=-0.52 * h, scale_x=b, scale_y=b, opacity=on, children=[Path(f"{id}_e{j}p", d=_soft([(px * z, (py + 0.52 * h) * z) for px, py in egg]), fill=c, opacity=o)]))
    else:
        slow = kind == "dark"
        speed, amp = (0.9, 0.48 * h) if slow else (2.3, 0.50 * h)
        rows = ((1.0, tn.deep, 0.94), (0.84, tn.body, 0.92), (0.64, mix(tn.body, tn.light, 0.45), 0.6)) if slow else ((1.0, tn.body, 0.72), (0.84, mix(tn.body, tn.light, 0.7), 0.9), (0.66, tn.core, 0.92))
        if slow:                                                               # a thin edge of light: black flames would be lost on a dark street
            back.append(Path(f"{id}_f9", d=Outline(_flame(half, h, 1.045, amp, speed, force, seed)), fill=tn.light, opacity=0.85))
        back += [Path(f"{id}_f{j}", d=Outline(_flame(half, h, z, amp, speed, force, seed)), fill=c, opacity=o) for j, (z, c, o) in enumerate(rows)]
        front += [Path(f"{id}_h{j}", d=Outline(_hem(half * 1.12, (0.34 if slow else 0.26) * h, flat, z, force, seed)), fill=c, opacity=o) for j, (z, c, o) in enumerate(((1.0, tn.deep if slow else tn.body, 0.62), (0.6, tn.light if slow else tn.core, 0.7)))]

    lots = [(r.random(), r.uniform(-1, 1), r.uniform(0.5, 0.95), r.uniform(0.10, 0.22), r.uniform(0.6, 1.0)) for _ in range(12)]
    pace = {"power": 1.0, "calm": 0.42, "dark": 0.6}[kind]

    def wisps(some: Sequence[Any]) -> Callable[[float], str]:
        """Threads of light that shoot up."""
        def draw(t: float) -> str:
            f, out = force(t), []
            for phase, side, trip, long, thick in some:
                u = (t * pace / trip + phase) % 1.0
                wx = side * half * (1.05 + 0.15 * u)
                y0 = -h * (0.02 + 1.12 * u)
                L = h * long * math.sin(math.pi * min(1.0, u + 0.05)) * f
                if L > 4:
                    out.append(_streak([(wx, y0 + L * (0.5 - j / 5)) for j in range(6)], 0.020 * h * thick * f))
            return "".join(out) or NONE

        return draw

    back.append(Path(f"{id}_wb", d=Outline(wisps(lots[:6])), fill=tn.core, opacity=0.9))
    front.append(Path(f"{id}_wf", d=Outline(wisps(lots[6:])), fill=tn.core if kind != "dark" else tn.light, opacity=0.8))
    if kind != "calm":
        stones = [(r.random(), r.uniform(-1.6, 1.6), r.uniform(0.9, 1.7), r.uniform(0.016, 0.034), r.uniform(0, TAU)) for _ in range(9)]

        def pebbles(t: float) -> str:
            out = []
            for phase, side, trip, big, q in stones:
                u = (t / trip + phase) % 1.0
                if (at is not None and t - u * trip < at) or (until is not None and t - u * trip > until):
                    continue
                s, a = big * h * math.sin(math.pi * min(1.0, 0.15 + u * 0.85)) ** 0.5, q + 2.2 * t
                cx, cy = side * half * (1 + 0.08 * math.sin(4 * u + q)), -0.62 * h * u ** 1.4 + 0.03 * h * math.cos(3 * q)
                out.append(_poly([(cx + math.cos(a + d) * s * z, cy + math.sin(a + d) * s * z) for d, z in ((0, 1), (1.3, 0.8), (2.4, 1.05), (3.6, 0.75), (5.0, 0.95))]))
            return "".join(out) or NONE

        front.append(Path(f"{id}_stones", d=Outline(pebbles), fill=mix(tn.deep, "#3a3346", 0.55)))

        def arcs(z: float) -> Callable[[float], str]:
            def draw(t: float) -> str:
                """Small bolts on the body: each one lives a sixth of a second in a place of its own."""
                if force(t) < 0.5:
                    return NONE
                out = []
                for j in range(2):
                    n, u = divmod(t * 2.6 + 0.5 * j + 0.13 * seed, 1.0)
                    if u > 0.42:
                        continue
                    q = random.Random(int(n) * 31 + 7 * j + seed)
                    s, v = 1 if (int(n) + j) % 2 else -1, q.uniform(0.15, 0.85)
                    a = (s * half * 0.55, -h * v)
                    b = (s * half * q.uniform(1.25, 1.6), -h * (v + q.uniform(-0.05, 0.28)))
                    out += [_ribbon(line, p, e, z) for line, p, e in _bolt(q, a, b, 0.22, 0.020 * h * (1 - u))[:4]]
                return "".join(out) or NONE

            return draw

        front += [Path(f"{id}_a1", d=Outline(arcs(2.4)), fill=tn.light if kind == "dark" else tn.body, opacity=0.75), Path(f"{id}_a2", d=Outline(arcs(1.0)), fill=tn.core)]
    if at is not None:
        back += [_ring(f"{id}_start", at, half * 4.2, flat, tn.light, 0.6, 0.22, opacity=0.9), burst(f"{id}_burst", at, color=tn, size=h / METRE * 0.62, n=22, seed=seed, y=-0.5 * h)]
    return Group(f"{id}_back", x=x, y=y, children=back), Group(f"{id}_front", x=x, y=y, children=front)


# ----------------------------------------------------------------------------- points of light
MOTES = ("float", "rise", "fall", "swirl")
Seen = Callable[[float, float, float, float], tuple[float, float, float]]


def motes(id: str, kind: str = "float", *, color: str | Tone = "gold", n: int = 46, size: float = 1.0, box: Sequence[tuple[float, float]] = ((0, W), (0, H), (0, 1)), seen: Seen | None = None, at: float | None = None, until: float | None = None, stars: float = 0.35, turns: float = 0.35, half: str = "both", unit: float = METRE, seed: int = 1, **kw: Any) -> Group:
    """Points of light that live in the air: "float" (fireflies, dust in the sun), "rise", "fall" (glitter), "swirl" (they turn around the middle of the box as they go up; half="back" or "front": only those behind or before it).
    box: where, from and to in x, y and depth. seen(x, y, z, t): how a point of the box is seen (x, y, size), if it is not in px. stars: how many of them have points. size 1: from 7 to 23 px."""
    if kind not in MOTES:
        raise ValueError(f"no motes {kind!r}: use {', '.join(MOTES)}; for one moment, burst(...), gather(...)")
    tn, r = tone(color), random.Random(seed * 23 + 5)
    (x0, x1), (y0, y1), (z0, z1) = box
    lots = [((i * 0.618034 + r.uniform(-0.04, 0.04)) % 1.0, (i * 0.754878 + r.uniform(-0.05, 0.05)) % 1.0, r.random(), r.uniform(0.45, 1.25), r.uniform(0, TAU), r.uniform(0.7, 1.3), r.random() < stars) for i in range(n)]
    on = presence(at, until, 0.9, 0.9)
    see = seen or (lambda x, y, z, t: (x, y, 0.65 + 0.7 * z))
    tall, wide, deep = y1 - y0, x1 - x0, z1 - z0
    up = -1 if tall > 0 else 1                                                 # in px, up is less
    pace = {"float": 0.0, "rise": 0.20, "fall": -0.26, "swirl": 0.22}[kind]

    def rows(t: float) -> list[tuple[float, float, float, bool]]:
        out, f = [], on.value(t)
        if f < 0.02:
            return out
        for a, b, c, big, q, own, pointed in lots:
            twinkle = 0.30 + 0.70 * (0.5 + 0.5 * math.sin((2.0 + 1.6 * own) * t + q)) ** 1.5
            u, v = a, b
            if pace:
                v = (b + pace * own * t) % 1.0
                twinkle *= _smooth(min(v, 1 - v) * 7)
            if kind == "swirl":
                ang = q + TAU * turns * own * t + 2.6 * v
                near = math.sin(ang)
                if (half == "back" and near > 0) or (half == "front" and near <= 0):
                    continue
                R = 0.38 + 0.16 * c + 0.05 * math.sin(2 * t + q)
                twinkle *= 0.72
                x, z = x0 + wide * (0.5 + R * math.cos(ang)), z0 + deep * (0.5 - R * near)
                y = y0 + tall * v if up > 0 else y1 - tall * v
            else:
                x = x0 + wide * u + 0.045 * abs(wide) * math.sin(0.55 * own * t + q) + 0.018 * abs(wide) * math.sin(1.7 * t + 2 * q)
                y = (y0 + tall * v if up > 0 else y1 - tall * v) + 0.030 * abs(tall) * math.sin(0.7 * own * t + 1.7 * q)
                z = z0 + deep * c
            px, py, s = see(x, y, z, t)
            out.append((px, py, 23 * size * s * big * twinkle * f, pointed))
        return out

    draw = lambda fn: Outline(lambda t: "".join(fn(*row) for row in rows(t)) or NONE)
    return Group(id, children=[Path(f"{id}_h", d=draw(lambda x, y, s, p: _dot(x, y, s * (1.15 if p else 1.0))), fill=tn.body, opacity=0.26), Path(f"{id}_m", d=draw(lambda x, y, s, p: "" if p else _dot(x, y, s * 0.46)), fill=tn.light),
                               Path(f"{id}_s", d=draw(lambda x, y, s, p: _star(x, y, s * 1.7) if p else _dot(x, y, s * 0.24)), fill=tn.core)], **kw)


def gather(id: str, at: float, *, color: str | Tone = "gold", w: float = 500, h: float = 300, n: int = 60, dur: float = 0.9, away: bool = False, reach: float = 2.0, seed: int = 1, **kw: Any) -> Group:
    """Points that come from all around, turning, and fill a box w x h around (0, 0) at the second `at`: something is made of light. away=True: from `at`, the box breaks into points that the air takes up."""
    tn, r = tone(color), random.Random(seed * 29 + 1)
    lots = [((i * 0.618034) % 1.0 - 0.5, (i * 0.754878) % 1.0 - 0.5, r.uniform(0, 0.4), r.uniform(0.6, 1.35), r.uniform(-1, 1), i % 3 == 0) for i in range(n)]
    R = 0.5 * math.hypot(w, h) * reach

    def rows(t: float) -> list[tuple[float, float, float, bool]]:
        out = []
        for a, b, late, big, q, pointed in lots:
            if away:
                u = (t - at - dur * (0.55 * (0.5 - b) + 0.3 * late)) / dur
                if not 0 <= u <= 1:
                    continue
                x, y = a * w + 0.30 * R * u * q + 26 * math.sin(6 * u + 9 * q), b * h - R * 0.75 * u ** 1.3 * (0.6 + 0.5 * big)
                s = _smooth(u * 9) * (1 - u) ** 0.8
            else:
                u = (t - (at - dur) - dur * 0.6 * late) / (dur * (1 - 0.6 * late))
                if not 0 <= u <= 1.0:
                    continue
                k = (1 - u) ** 2 * (1 + 0.8 * u)
                ang = math.atan2(b * h, a * w) + 1.7 * k
                d = math.hypot(a * w, b * h)
                x, y = math.cos(ang) * (d + R * k), math.sin(ang) * (d + R * k)
                s = _smooth(u * 4) * (1 - 0.35 * u)
            out.append((x, y, 17 * big * s * (min(w, h) / 300) ** 0.35, pointed))
        return out

    marks = (at - dur * 0.7, at, at + dur * 0.5)
    draw = lambda fn: Outline(lambda t: "".join(fn(*row) for row in rows(t)) or NONE, marks)
    return Group(id, children=[Path(f"{id}_h", d=draw(lambda x, y, s, p: _dot(x, y, s)), fill=tn.body, opacity=0.35), Path(f"{id}_m", d=draw(lambda x, y, s, p: "" if p else _dot(x, y, s * 0.45)), fill=tn.light), Path(f"{id}_s", d=draw(lambda x, y, s, p: _star(x, y, s * 1.6) if p else "")
                               , fill=tn.core)], **kw)


def _span(e: Element) -> tuple[float, float, float, float]:
    """The middle and the size of something, in its place at second 0."""
    from vectorframes.deform import _box

    try:
        b = _box([e])
    except (RuntimeError, ValueError):                                         # no fonts to measure its letters
        b = e._outer_box()
    if b is None:
        raise ValueError(f"{e.id!r} draws nothing: there is nothing to make appear")
    return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, b[2] - b[0], b[3] - b[1]


def conjure(e: Element, at: float, *, color: str | Tone = "gold", dur: float = 0.9, seed: int = 1) -> Group:
    """Something is made of light: points come from all around and it is whole at `at`. For a logo, a word, a console."""
    tn, (x, y, w, h) = tone(color), _span(e)
    gone = _Of(lambda t: 1 - _smooth((t - at + 0.45 * dur) / (0.45 * dur)), (at - 0.45 * dur, at))
    return Group(f"{e.id}_made", children=[Shader(f"{e.id}_mk", [e], dissolve(gone, tn.light, 46, 0.07, seed)), gather(f"{e.id}_g", at, color=tn, w=w, h=h, dur=dur, seed=seed, x=x, y=y), burst(f"{e.id}_b", at, color=tn, size=max(0.35, min(1.1, 0.5 * (w + h) / 700)), seed=seed, x=x, y=y)])


def banish(e: Element, at: float, *, color: str | Tone = "gold", dur: float = 1.0, seed: int = 1) -> Group:
    """Something becomes points of light from `at` and the air takes them up. For what is closed, sold out or lost."""
    tn, (x, y, w, h) = tone(color), _span(e)
    gone = _Of(lambda t: _smooth((t - at) / (0.75 * dur)), (at, at + 0.75 * dur))
    return Group(f"{e.id}_lost", children=[Shader(f"{e.id}_ls", [e], dissolve(gone, tn.light, 46, 0.07, seed)), gather(f"{e.id}_g", at, color=tn, w=w, h=h, dur=dur, away=True, n=70, seed=seed, x=x, y=y)])


def comet(id: str, d: str, at: float = 0.4, dur: float = 1.0, *, color: str | Tone = "gold", size: float = 1.0, tail: float = 0.32, n: int = 40, ease: Any = "in_out", seed: int = 1, **kw: Any) -> Group:
    """A light that flies along the path `d` from `at`, with its tail (seconds long) and glitter that stays in the air and falls: a spell, a wand, a signal that arrives."""
    tn, r = tone(color), random.Random(seed * 41)
    ax, ay, _ = along(d, (at, 0), (at + dur, 1, ease))
    here = lambda t: (ax.value(t), ay.value(t))
    left = [(at + dur * (i + r.random()) / n, r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0.5, 1.2), r.uniform(0.5, 1.1), i % 3 == 0) for i in range(n)]
    end = at + dur

    def body(z: float, long: float) -> Callable[[float], str]:
        def draw(t: float) -> str:
            t0, t1 = max(at, t - tail * long), min(t, end)
            if t < at or t1 - t0 < 0.02:
                return NONE
            return _streak([here(t0 + (t1 - t0) * j / 14) for j in range(15)], 46 * size * z * (1 if t <= end else max(0.0, 1 - (t - end) / tail)), 0.7)

        return draw

    def bits(star: bool) -> Callable[[float], str]:
        def draw(t: float) -> str:
            out = []
            for born, a, b, big, life, pointed in left:
                u = (t - born) / life
                if pointed != star or not 0 <= u < 1:
                    continue
                x, y = here(born)
                k = 1 - math.exp(-4 * u)
                s = 19 * size * big * (1 - u) ** 0.8 * (0.7 + 0.3 * math.sin(20 * u + 9 * a))
                out.append(_star(x + 62 * size * a * k, y + 62 * size * b * k + 120 * size * u * u, s) if star else _dot(x + 62 * size * a * k, y + 62 * size * b * k + 120 * size * u * u, s * 0.36))
            return "".join(out) or NONE

        return draw

    head = lambda z: lambda t: (_star(*here(t), 60 * size * z * _smooth((t - at) / 0.08) * (0.88 + 0.12 * math.sin(30 * t)), 0.34) if at <= t < end else "") or NONE
    light = glow(f"{id}_g", 130 * size, tn.body, x=ax, y=ay, strength=0.85)
    light.opacity = presence(at, end, 0.08, 0.15)
    return Group(id, children=[light, Path(f"{id}_t0", d=Outline(body(1.5, 1.0)), fill=tn.body, opacity=0.55), Path(f"{id}_t1", d=Outline(body(0.9, 0.75)), fill=tn.light), Path(f"{id}_t2", d=Outline(body(0.42, 0.5)), fill=tn.core),
                               Path(f"{id}_b0", d=Outline(bits(False)), fill=tn.light), Path(f"{id}_b1", d=Outline(bits(True)), fill=tn.core), Path(f"{id}_h0", d=Outline(head(1.25)), fill=tn.light), Path(f"{id}_h1", d=Outline(head(0.85)), fill=tn.core)], **kw)


# ----------------------------------------------------------------------------- speed
LINES: dict[str, tuple[tuple[str, ...], str]] = {
    "focus": (("foco", "atencion", "impacto", "impact", "manga"), "from the edges towards something: a shock, a revelation"),
    "warp": (("hipervelocidad", "hyperspace", "salto", "tunel", "tunnel"), "out of a point towards the viewer: we travel"),
    "run": (("correr", "carrera", "horizontal", "side", "dash"), "across the picture: somebody runs, a race, a whip"),
    "fall": (("caer", "caida", "vertical", "rise", "subir", "drop"), "up and down: a fall, or a launch"),
}


def line_kind(name: str) -> str:
    for k, (others, _) in LINES.items():
        if _plain(name) in (k, *others):
            return k
    raise ValueError(f"no lines {name!r}: use {', '.join(f'{k} ({o[0]})' for k, (o, _) in LINES.items())}")


def speed_lines(id: str, kind: str = "focus", *, color: str = "#ffffff", dark: str | None = None, x: Any = W / 2, y: Any = H / 2, clear: Any = 360, n: int | None = None, strength: Any = 1.0, way: float = 1.0, at: float | None = None, until: float | None = None, w: float = W, h: float = H, seed: int = 1, **kw: Any) -> Group:
    """The lines of a manga when something is fast or hits: "focus" (foco), "warp" (hipervelocidad), "run" (correr) or "fall" (caída). They flow, they do not blink.
    x, y: what they point to, and clear: the px around it that stay free, one number or (across, up), also `Anim`s. dark: a second colour under them, so that they are read over a bright picture.
    way: 1 or -1, to the other side; for "fall", 1 is somebody who falls (the lines go up). strength: 0 to 1, or an `Anim`."""
    kind = line_kind(kind)
    r = random.Random(seed * 19 + 3)
    cx, cy = clear if isinstance(clear, tuple) else (clear, clear)
    n = n or {"focus": 74, "warp": 90, "run": 44, "fall": 40}[kind]
    on = presence(at, until, 0.16, 0.22)
    force = _Of(lambda t: on.value(t) * max(0.0, min(1.0, _v(strength, t))), [k.t for k in on.keys])
    lots = [((i + r.uniform(-0.45, 0.45)) / n, r.random(), r.uniform(0.26, 0.5), r.uniform(0.35, 1.3) * (1.9 if i % 9 == 0 else 1.0), r.random()) for i in range(n)]
    far = math.hypot(w, h) * 0.72

    def radial(t: float, z: float) -> str:
        f, out = force.value(t), []
        if f < 0.02:
            return NONE
        px, py, free, tall = _v(x, t), _v(y, t), max(1.0, _v(cx, t)), max(1.0, _v(cy, t))
        for place, phase, trip, big, deep in lots:
            a = TAU * place
            c, s = math.cos(a), math.sin(a)
            hold = 1 / math.hypot(c / free, s / tall)               # the edge of what stays clear, this way
            if kind == "focus":                                                # a wedge whose tip goes in and out
                u = math.sin(TAU * (t / (trip * 1.6) + phase)) * 0.5 + 0.5
                near = hold * (1.0 + 0.30 * deep + 0.22 * u) + far * (1 - f)
                if near >= far * 1.25:
                    continue
                g = (0.0125 * big + (0.0045 if z > 1 else 0)) * far * 1.7 * (0.35 + 0.65 * f)
                out.append(f"M{px + c * near:.0f} {py + s * near:.0f}L{px + c * far * 1.7 - s * g:.0f} {py + s * far * 1.7 + c * g:.0f}L{px + c * far * 1.7 + s * g:.0f} {py + s * far * 1.7 - c * g:.0f}Z")
            else:                                                              # a line that comes to us, faster and wider
                u = (t / (trip * 1.5) + phase) % 1.0
                d0, d1 = hold * 0.92 + far * 1.5 * u ** 2.4, hold * 0.92 + far * 1.5 * min(1.0, u + 0.05 + 0.20 * f) ** 2.4
                g0, g1 = 0.0030 * far * big * z * (0.2 + 1.2 * u), 0.0055 * far * big * z * (0.25 + 1.9 * u) * f
                out.append(f"M{px + c * d0 - s * g0:.0f} {py + s * d0 + c * g0:.0f}L{px + c * d1 - s * g1:.0f} {py + s * d1 + c * g1:.0f}L{px + c * d1 + s * g1:.0f} {py + s * d1 - c * g1:.0f}L{px + c * d0 + s * g0:.0f} {py + s * d0 - c * g0:.0f}Z")
        return "".join(out) or NONE

    def straight(t: float, z: float) -> str:
        f, out = force.value(t), []
        if f < 0.02:
            return NONE
        across, side = (w, h) if kind == "run" else (h, w)
        mid, free = (_v(y, t), _v(cy, t)) if kind == "run" else (_v(x, t), _v(cx, t))
        for place, phase, trip, big, deep in lots:
            b = side * place
            gap = min(1.0, max(0.0, abs(b - mid) / max(1.0, free)))              # near what matters they are thin, never absent
            long = across * (0.45 + 0.95 * deep) * (0.5 + 0.5 * f)
            u = (t / (trip * 1.35) + phase) % 1.0
            head = -long + (across + 2 * long) * u
            head = head if way * (1 if kind == "run" else -1) > 0 else across - head
            tail = head - long * (1 if way * (1 if kind == "run" else -1) > 0 else -1)
            g = 0.0052 * h * big * z * (0.16 + 0.84 * gap ** 2) * f
            p = [(tail, b), ((tail + head * 5) / 6, b - g), (head, b), ((tail + head * 5) / 6, b + g)]
            out.append(_poly(p if kind == "run" else [(q, v) for v, q in p]))
        return "".join(out) or NONE

    draw = radial if kind in ("focus", "warp") else straight
    kids = [Path(f"{id}_l", d=Outline(lambda t: draw(t, 1.0)), fill=color)]
    if dark:
        kids.insert(0, Path(f"{id}_d", d=Outline(lambda t: draw(t, 1.75)), fill=dark, opacity=0.55))
    return Group(id, children=kids, clip=Path(f"{id}_c", d=f"M0 0H{w}V{h}H0Z"), **kw)


__all__ = ["AURAS", "LINES", "MOTES", "TONES", "Tone", "aura", "aura_kind", "banish", "burst", "comet", "conjure", "gather", "line_kind", "motes", "opening", "portal", "speed_lines", "tone"]
