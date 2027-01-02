"""Kinetic pieces: a frame in which something is always happening, and each thing that happens is heard.

    from vectorframes.kinetic import Halftone, backdrop, balloon, join, letters, mosaic, odometer, type_wall
    composition = Composition(scenes=join(scenes, "whip", "flood", "wipe"), shutter=0.8)
    score(design, composition)                # kinetic_sound: every `Hit` of every piece becomes its sound, on its frame

Each piece knows when it strikes: it keeps `Hit`s in `sounds`, in its own seconds, and nobody writes those times twice.
Learnt frame by frame from a reference of this kind (docs/research/KINETIC.md). Backgrounds, big type and joins; the movements of a single thing are in `moves`.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from vectorframes.animation import Anim, Fn, Key, keys
from vectorframes.composition import Composition, Scene
from vectorframes.easing import resolve
from vectorframes.elements import Element, Group, Outline, Path, Rect, Text, _n
from vectorframes.motion import SplitText, spread
from vectorframes.outline import text_path
from vectorframes.particles import rays
from vectorframes.pathmath import bounds
from vectorframes.shaders import retimed

W, H = 1080, 1920


@dataclass
class Hit:
    """Something that is heard. kind: a name of `kinetic_sound.KINDS`. at: seconds of the scene where it is, at its strongest."""

    at: float
    kind: str
    x: float = W / 2                                       # where on the screen: it is heard from there
    gain: float = 1.0
    dur: float = 0.0                                       # of a movement or of a roll
    toward: float = 0.0                                    # -1 goes left, 1 goes right


def heard(e: Element, *hits: Hit) -> Element:
    """Any element with its sounds: heard(card, Hit(1.2, "thump"))."""
    e.sounds = [*getattr(e, "sounds", []), *hits]
    return e


def _struck(e: Element) -> list[Hit]:
    """What an element strikes: its own Hits, or else those of the movements that `animate` gave it."""
    if own := getattr(e, "sounds", []):
        return own
    x = getattr(e, "struck_x", 0.0) + (e.x if isinstance(e.x, int | float) else 0.0)
    return [Hit(at, kind, x if 60 <= x <= W - 60 else W / 2, gain, dur) for at, kind, gain, dur in getattr(e, "struck", [])]


def hits(comp: Composition) -> list[Hit]:
    """All that is heard in a composition, in the seconds of the video."""
    out = []
    for sc, (a, _) in zip(comp.scenes, comp.windows(), strict=True):
        for e in sc.all_elements():
            out += [Hit(a + h.at, h.kind, h.x, h.gain, h.dur, h.toward) for h in _struck(e) if h.at < sc.duration + 0.05]
    for e in (x for o in comp.overlays for x in o.iter()):
        out += _struck(e)
    return sorted(out, key=lambda h: h.at)


def strikes(comp: Composition) -> list[float]:
    """The seconds in which something strikes, heard or only seen (the beats of `handheld`, `groove` and `word`)."""
    seen = [a + b for sc, (a, _) in zip(comp.scenes, comp.windows(), strict=True) for e in sc.all_elements() for b in getattr(e, "beaten", []) if b < sc.duration]
    return sorted([h.at for h in hits(comp)] + seen)


def _shown(at: float) -> Any:
    return 1.0 if at <= 0 else Anim([Key(0, 0), Key(at, 0, "hold"), Key(at + 0.001, 1, "hold")])


# ----------------------------------------------------------------------------- backgrounds that live
class Halftone(Element):
    """Dots of printing ink that swell where a soft light passes: a background that never stops and never distracts.
    color: of the dots. cell: px between them. speed: turns of the light per second. rest: size of the dots where there is no light, 0 (none) to 1."""

    def __init__(self, id: str, *, color: str = "#ffffff", w: float = W, h: float = H, cell: float = 34, speed: float = 0.16, rest: float = 0.45, seed: int = 1, **kw: Any) -> None:
        super().__init__(id, fill=color, **kw)
        self.w, self.h, self.cell, self.speed, self.rest, self.seed = w, h, cell, speed, rest, seed

    def _local_box(self) -> tuple[float, float, float, float]:
        return 0.0, 0.0, self.w, self.h

    def _lights(self, t: float) -> list[str]:
        r = math.hypot(self.w, self.h) * 0.42
        out = []
        for k in range(2):
            a = math.tau * (self.speed * t * (1 if k else -0.8) + 0.37 * self.seed + 0.5 * k)
            out.append(f"translate({_n(self.w * (0.5 + 0.48 * math.cos(a)))} {_n(self.h * (0.5 + 0.46 * math.sin(a * (1 if k else 1.5))))}) scale({_n(r * (1.15 if k else 0.8))})")
        return out

    def vary(self, t: float) -> dict[str, str]:
        return {f"_l{k}|transform": v for k, v in enumerate(self._lights(t))}

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        i, c, tall = prefix + self.id, self.cell, self.cell * math.sqrt(3)
        dots = "".join(f'<circle cx="{_n(x)}" cy="{_n(y)}" r="{_n(c * 0.72)}" fill="url(#{i}_dot)"/>' for x, y in ((c / 2, tall / 4), (0, tall * 3 / 4), (c, tall * 3 / 4)))
        peak = 0.5 + 0.1 * self.rest
        lights = "".join(f'<circle id="{i}_l{k}" r="1" transform="{v}" fill="url(#{i}_light)"/>' for k, v in enumerate(self._lights(t)))
        return (f'<defs><radialGradient id="{i}_dot"><stop offset="0" stop-color="{self.fill}" stop-opacity="{_n(peak)}"/><stop offset="1" stop-color="{self.fill}" stop-opacity="0"/></radialGradient>'
                f'<radialGradient id="{i}_light"><stop offset="0" stop-color="{self.fill}" stop-opacity="0.44"/><stop offset="1" stop-color="{self.fill}" stop-opacity="0"/></radialGradient>'
                f'<pattern id="{i}_p" width="{_n(c)}" height="{_n(tall)}" patternUnits="userSpaceOnUse">{dots}</pattern>'
                f'<filter id="{i}_f" filterUnits="userSpaceOnUse" x="0" y="0" width="{_n(self.w)}" height="{_n(self.h)}" color-interpolation-filters="sRGB">'
                f'<feComponentTransfer><feFuncA type="linear" slope="16" intercept="-8"/></feComponentTransfer></filter></defs>'
                f'<g filter="url(#{i}_f)"><rect width="{_n(self.w)}" height="{_n(self.h)}" fill="url(#{i}_p)"/>{lights}</g>')


def backdrop(id: str, kind: str = "burst", *, color: str = "#ffffff", opacity: float = 0.3, x: float = W / 2, y: float = 820, speed: float = 1.0, seed: int = 1) -> Group:
    """A whole background in movement, over the colour of the scene. `color`: of the drawing.
    kind: "burst" (sun rays and dots), "dots" (dots alone), "grid" (technical paper that slides), "waves" (lines of a map that breathe), "stripes" (diagonals that run), "squares" (a dark room with squares that float),
    "torn" (paper cut anew seven times a second, from above and from below), "beam" (a column of light with edges of water)."""
    g = Group(id)                                                              # the opacity goes in each drawing: resvg cuts a turning drawing inside a layer of its own
    if kind in ("burst", "dots"):
        if kind == "burst":
            r = rays(f"{id}_r", r=2300, color=color, n=18, opacity=0.6 * opacity, turn=7 * speed)
            r.x, r.y = x, y
            g.add(r)
        g.add(Halftone(f"{id}_h", color=color, opacity=opacity, speed=0.16 * speed, seed=seed))
    elif kind == "grid":
        fine = "".join(f"M{k} -120V{H + 120}" for k in range(-120, W + 241, 60)) + "".join(f"M-120 {k}H{W + 120}" for k in range(-120, H + 241, 60))
        wide = "".join(f"M{k} -120V{H + 120}" for k in range(-120, W + 241, 240)) + "".join(f"M-120 {k}H{W + 120}" for k in range(-120, H + 241, 240))
        go = Fn(lambda t: -((t * 26 * speed) % 240) + 120)
        g.add(Path(f"{id}_a", d=fine, x=go, y=go, fill=None, stroke=color, stroke_width=1.5, opacity=0.5 * opacity), Path(f"{id}_b", d=wide, x=go, y=go, fill=None, stroke=color, stroke_width=3, opacity=opacity))
    elif kind == "waves":
        for k in range(9):
            y0 = H * (k + 0.5) / 9
            d = f"M-300 {y0:.0f}" + "".join(f"q75 {(-1) ** j * (40 + 18 * math.sin(k * 1.7)):.0f} 150 0" for j in range(12))
            g.add(Path(f"{id}_{k}", d=d, fill=None, stroke=color, stroke_width=4, opacity=opacity, x=Fn(lambda t, k=k: 150 * math.sin(0.5 * speed * t + k * 0.6)), y=Fn(lambda t, k=k: 30 * math.sin(0.9 * speed * t + k))))
    elif kind == "stripes":
        d = "".join(f"M{k} {H + 100}L{k + 700} -100h110L{k + 110} {H + 100}Z" for k in range(-1320, W + 221, 220))
        g.add(Path(f"{id}_s", d=d, fill=color, opacity=opacity, x=Fn(lambda t: (t * 130 * speed) % 220)))
    elif kind == "squares":
        rng = random.Random(seed)
        for k in range(34):
            near, px, py, side = rng.uniform(0.3, 1), rng.uniform(0, W), rng.uniform(0, H), rng.uniform(50, 130)
            g.add(Rect(f"{id}_{k}", x=Fn(lambda t, p=px, n=near, k=k: (p + 90 * speed * n * t + 20 * math.sin(t + k)) % (W + 200) - 100), y=Fn(lambda t, p=py, n=near, k=k: (p - 120 * speed * n * t) % (H + 200) - 100), w=side * near, h=side * near,
                       rotation=Fn(lambda t, k=k: 14 * math.sin(0.9 * speed * t + k)), fill=color, opacity=opacity * (0.35 + 0.65 * near)))
    elif kind == "torn":
        def paper(t: float, up: bool) -> str:
            k, n = math.floor(t * 7 * speed + 1e-6) % 7, 11
            ps = []
            for i in range(n + 1):
                r = random.Random(f"{seed}{up}{i}{k}")
                far = (0.30 + 0.20 * math.sin(i * 2.1 + seed + 3 * up)) * H * (0.55 if up else 1) + r.uniform(-46, 46)
                px = i * W / n
                ps += [(px - 40 + r.uniform(-20, 20), far), (px + 40 + r.uniform(-20, 20), far * r.uniform(0.66, 0.94))]
            y0, way = (-40, 1) if up else (H + 40, -1)
            return f"M-90 {y0}L" + "L".join(f"{a:.0f} {y0 + way * b:.0f}" for a, b in ps) + f"L{W + 90} {y0}Z"
        g.add(*(Path(f"{id}_{k}", d=Outline(lambda t, u=bool(k): paper(t, u)), fill=color, opacity=opacity) for k in range(2)))
    elif kind == "beam":
        for k, (wide, op) in enumerate(((430, 0.35), (270, 0.5), (105, 1.0))):
            side = lambda t, yy, s, k=k, wide=wide: x + s * (wide + (0 if k == 2 else wide * 0.3 * math.sin(yy / 260 + 1.6 * speed * t + 2 * k + s)))
            g.add(Path(f"{id}_{k}", d=Outline(lambda t, f=side: "M" + "L".join(f"{f(t, yy, -1):.0f} {yy}" for yy in range(-60, H + 121, 90)) + "L" + "L".join(f"{f(t, yy, 1):.0f} {yy}" for yy in range(H + 120, -61, -90)) + "Z"), fill=color, opacity=opacity * op))
    else:
        raise ValueError('kind is "burst", "dots", "grid", "waves", "stripes", "squares", "torn" or "beam"')
    return g


# ----------------------------------------------------------------------------- big type
LETTERS: dict[str, dict[str, Any]] = {                                          # from where each letter comes: px in sizes of the letter, degrees, scale
    "arc": {"x": 0.9, "y": 1.5, "rotation": 50, "scale": 0.5, "ease": "snappy", "dur": 0.38},
    "drop": {"x": 0.0, "y": -6.0, "rotation": -14, "scale": 1.0, "ease": "in", "dur": 0.26},
    "spin": {"x": -0.3, "y": 0.4, "rotation": -190, "scale": 0.2, "ease": "punch", "dur": 0.5},
    "stretch": {"x": 0.0, "y": 0.5, "rotation": 0, "scale": 1.0, "ease": "elastic_out", "dur": 0.8},
    "rush": {"x": 7.0, "y": 0.0, "rotation": 0, "scale": 1.0, "ease": "expo_out", "dur": 0.45},
}


def letters(id: str, text: str, at: float, *, by: str = "arc", size: float = 170, total: float = 0.3, x: float = W / 2, y: float = 700, align: str = "middle", leave: float | None = None,
            sound: str | None = None, **kw: Any) -> SplitText:
    """A name that arrives letter by letter, each one with its weight. by: "arc" (from below, in a curve), "drop" (they fall and flatten), "spin", "stretch" (they grow as springs), "rush" (from the right, as a train).
    With `leave` they go out upwards, one behind another. Needs `Composition(shutter=)` to look as it should."""
    if by not in LETTERS:
        raise ValueError(f"by is one of {', '.join(LETTERS)}")
    how = LETTERS[by]
    g = SplitText(id, text=text, by="char", size=size, x=x, y=y, align=align, **kw)
    starts = spread(len(g.parts), at, total)
    for p, t in zip(g.parts, starts, strict=True):
        end, home, curve = t + how["dur"], float(p.x), resolve(how["ease"])
        p.opacity = _shown(t)
        tail = [Key(leave + (t - at) * 0.5, 0.0, "hold"), Key(leave + (t - at) * 0.5 + 0.24, -size * 7, "in")] if leave is not None else []
        p.y = Anim([Key(t, how["y"] * size), Key(end, 0.0, how["ease"]), *tail])
        if how["x"]:
            p.x = Fn(lambda s, a=t, b=end, h=home, c=curve: h + how["x"] * size * (1 - c(max(0.0, min(1.0, (s - a) / (b - a))))) ** 2 if s < b else h) if by == "arc" else keys((t, home + how["x"] * size), (end, home, how["ease"]))
        if how["rotation"]:
            p.rotation = keys((t, how["rotation"]), (end + 0.08, 0, how["ease"] if by != "drop" else "punch"))
        if by == "drop":                                                       # it touches the ground and its mass goes sideways
            p.scale_x, p.scale_y = keys((end, 1), (end + 0.05, 1.28, "out"), (end + 0.34, 1, "elastic_out")), keys((end, 1), (end + 0.05, 0.66, "out"), (end + 0.34, 1, "elastic_out"))
        elif by == "stretch":
            p.scale_x, p.scale_y = keys((t, 1.5), (end, 1, "elastic_out")), keys((t, 0.05), (end, 1, "elastic_out"))
        elif how["scale"] != 1:
            p.scale(keys((t, how["scale"]), (end, 1, how["ease"])))
    kind = sound or {"drop": "thump", "stretch": "pop", "rush": "tick"}.get(by, "tick")
    lands = [t + (how["dur"] if by == "drop" else 0.1) for t in starts]
    return heard(g, *(Hit(t, kind, x + float(home), 0.5 if kind == "thump" else 0.4) for t, home in zip(lands, [q * size * 0.6 - size * 0.3 * len(starts) for q in range(len(starts))], strict=True)))


def type_wall(id: str, word: str, at: float, *, colors: Sequence[str] = ("#111111",), focus: str = "#ffffff", rows: int = 9, w: float = W, h: float = H, weight: int = 900, family: str = "Inter", dur: float = 0.45, sway: float = 0.32) -> Group:
    """One word that fills the frame: it strikes in the middle and multiplies up and down, and the height of the rows goes round as a wave. For the word that matters most, once or twice in a video.
    focus: colour of the tallest row at the start. sway: waves per second."""
    d = text_path(word, 200, weight, family)
    x0, y0, x1, y1 = bounds(d)
    wide, tall, mid = w * 0.96 / (x1 - x0), y1 - y0, rows // 2
    opens = resolve("expo_out")

    def heights(t: float) -> list[float]:
        c = mid + mid * 0.8 * math.sin(math.tau * sway * max(0.0, t - at - 0.25))
        big = [1 + 3.4 * math.exp(-((i - c) / 1.15) ** 2) for i in range(rows)]
        return [b * h / sum(big) for b in big]

    def row(i: int) -> tuple[Fn, Fn]:
        def place(t: float) -> float:
            hs = heights(t)
            u = opens(max(0.0, min(1.0, (t - at - 0.03 * abs(i - mid)) / dur)))
            centre = sum(hs[:mid]) + hs[mid] / 2
            return centre + (sum(hs[:i]) + hs[i] / 2 - centre) * u

        def grow(t: float) -> float:
            slam = 1 + 0.9 * (1 - opens(max(0.0, min(1.0, (t - at) / 0.22)))) if i == mid else 1
            return heights(t)[i] * 0.86 / tall * slam
        return Fn(place), Fn(grow)

    g = Group(id, opacity=_shown(at))
    for i in sorted(range(rows), key=lambda i: -abs(i - mid)):
        y, s = row(i)
        g.add(Group(f"{id}_{i}", x=w / 2, y=y, scale_x=wide, scale_y=s, children=[Path(f"{id}_{i}p", d=d, x=-(x0 + x1) / 2, y=-(y0 + y1) / 2, fill=focus if i == mid else colors[abs(i - mid) % len(colors)])]))
    return heard(g, Hit(at, "slam"), *(Hit(at + 0.05 + 0.05 * k, "tick", W / 2, 0.5) for k in range(mid)))


def odometer(id: str, value: str, at: float, *, dur: float = 1.0, size: float = 260, weight: int = 900, family: str = "Inter", fill: Any = "#ffffff", x: float = W / 2, y: float = 700, turns: int = 1) -> Group:
    """A figure whose digits roll and brake one after another, as the counter of a car: "35", "4.523", "113 MIL" (what is not a digit stays). It ticks while it runs and knocks when it stops."""
    from vectorframes.captions import measure

    size *= min(1.0, W * 0.84 / sum(measure("0" if c.isdigit() else c, size, weight, family) for c in value))
    col, high = max(measure(c, size, weight, family) for c in "0123456789"), size * 1.16
    widths = [col if c.isdigit() else measure(c, size, weight, family) if c != " " else size * 0.26 for c in value]
    left, g, n = -sum(widths) / 2, Group(id, x=x, y=y), sum(c.isdigit() for c in value)
    done = 0
    for i, (c, wide) in enumerate(zip(value, widths, strict=True)):
        cx = left + wide / 2
        left += wide
        if not c.isdigit():
            if c != " ":
                g.add(Text(f"{id}_{i}", text=c, x=cx, size=size, weight=weight, family=family, fill=fill, opacity=_shown(at)))
            continue
        end = at + dur * (0.6 + 0.4 * (done + 1) / n)
        done += 1
        run = [str(k % 10) for k in range(10 * turns + int(c) + 1)]
        strip = Group(f"{id}_{i}s", y=keys((at, high), (end, -high * (len(run) - 1), "expo_out")), children=[Text(f"{id}_{i}_{k}", text=s, y=k * high, size=size, weight=weight, family=family, fill=fill) for k, s in enumerate(run)])
        g.add(Group(f"{id}_{i}", x=cx, clip=Rect(f"{id}_{i}c", w=wide * 1.3, h=size * 0.98), children=[strip]))
    g.scale(keys((at + dur, 1), (at + dur + 0.05, 1.07, "out"), (at + dur + 0.3, 1, "elastic_out")))
    return heard(g, Hit(at, "roll", x, 0.8, dur), Hit(at + dur, "thump", x, 0.8))


class _Inflated(Path):
    """A letter of rubber full of air: light from above on the left and a shadow of its own inside its edge."""

    fat: float = 20.0

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        i, s = f"{prefix}{self.id}_air", self.fat
        x0, y0, x1, y1 = bounds(self.d)
        m = 3 * s
        box = f'x="{_n(x0 - m)}" y="{_n(y0 - m)}" width="{_n(x1 - x0 + 2 * m)}" height="{_n(y1 - y0 + 2 * m)}"'
        return (f'<defs><filter id="{i}" filterUnits="userSpaceOnUse" {box} color-interpolation-filters="sRGB"><feGaussianBlur in="SourceAlpha" stdDeviation="{_n(s * 0.55)}" result="h"/>'
                f'<feDiffuseLighting in="h" surfaceScale="{_n(s * 0.5)}" diffuseConstant="1.15" lighting-color="#ffffff" result="d"><feDistantLight azimuth="235" elevation="52"/></feDiffuseLighting>'
                f'<feSpecularLighting in="h" surfaceScale="{_n(s * 0.5)}" specularConstant="0.95" specularExponent="26" lighting-color="#ffffff" result="g"><feDistantLight azimuth="235" elevation="50"/></feSpecularLighting>'
                f'<feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1="0.72" k2="0.42" result="b"/><feComposite in="b" in2="SourceAlpha" operator="in" result="c"/>'
                f'<feComposite in="g" in2="SourceAlpha" operator="in" result="e"/><feMerge><feMergeNode in="c"/><feMergeNode in="e"/></feMerge></filter></defs>'
                f'<g filter="url(#{i})">{super()._shape(t, prefix)}</g>')


def balloon(id: str, text: str, at: float, *, size: float = 260, color: str = "#3b5bff", x: float = W / 2, y: float = 700, weight: int = 900, family: str = "Inter", total: float = 0.35, gap: float = 0.0, seed: int = 1) -> Group:
    """A word of inflated letters: each one is blown up with a pop, and afterwards they touch each other and sway. One or two words of up to eight letters."""
    from vectorframes.captions import measure

    size *= min(1.0, W * 0.86 / (sum(measure(c, size, weight, family) + gap for c in text) + len(text) * size * 0.106))
    fat = size * 0.055                                                         # the stroke that rounds the corners
    wide = [measure(c, size, weight, family) + fat * 1.25 + gap for c in text]
    left, g, rng, sounds = -sum(wide) / 2, Group(id, x=x, y=y), random.Random(seed), []
    for i, (c, ww, t) in enumerate(zip(text, wide, spread(len(text), at, total), strict=True)):
        cx = left + ww / 2
        left += ww
        if c == " ":
            continue
        p = _Inflated(f"{id}_{i}", d=text_path(c, size, weight, family), fill=color, stroke=color, stroke_width=fat, x=cx, opacity=_shown(t))
        p.fat = size * 0.1
        ph, lean = rng.random() * 6, rng.uniform(-5, 5)
        blow = keys((t, 0.1), (t + 0.5, 1, "elastic_out"))
        p.scale_x = Fn(lambda s, b=blow, a=ph: b.value(s) * (1 + 0.02 * math.sin(3.1 * s + a)))
        p.scale_y = Fn(lambda s, b=blow, a=ph: b.value(s) * (1 - 0.03 * math.sin(3.1 * s + a)))
        p.rotation, p.y = Fn(lambda s, a=ph, k=lean: k + 2.5 * math.sin(2.2 * s + a)), Fn(lambda s, a=ph: 7 * math.sin(2.6 * s + a))
        sounds.append(Hit(t, "pop", x + cx, 0.6))
        g.add(p)
    return heard(g, *sounds)


# ----------------------------------------------------------------------------- pattern
def _star(n: int, r: float, inner: float) -> str:
    ps = [(math.sin(math.pi * k / n) * (inner if k % 2 else r), -math.cos(math.pi * k / n) * (inner if k % 2 else r)) for k in range(2 * n)]
    return "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in ps) + "Z"


TILES = (                                                                      # inside a square from -50 to 50
    "M-50 0A50 50 0 0 1 50 0A50 50 0 0 1 -50 0Z", "M-50 -50A100 100 0 0 1 50 50H-50Z", _star(4, 50, 17), _star(8, 48, 33), "M-50 50L0 -50L50 50Z",
    "M-50 -50C-50 20 -20 50 50 50C50 -20 20 -50 -50 -50Z", "M-50 -50H0A50 50 0 0 1 0 50H-50Z", "M0 -50L50 0L0 50L-50 0Z",
)


def mosaic(id: str, beats: Sequence[float], *, colors: Sequence[str] = ("#2745ff", "#14d64b", "#ffc9f2", "#fffbe0", "#111111"), cols: int = 6, rows: int = 9, x: float = 0, y: float = 0, w: float = W, seed: int = 1, tiles: Sequence[str] = TILES) -> Group:
    """A wall of geometric tiles that turn and change their drawing on each of `beats` (seconds), from the centre outwards. The first beat is their entrance."""
    rng, g, cell = random.Random(seed), Group(id, x=x, y=y), w / cols
    far = math.hypot(cols / 2, rows / 2)
    for r in range(rows):
        for c in range(cols):
            i, late = f"{id}_{r}_{c}", 0.16 * math.hypot(c - cols / 2 + 0.5, r - rows / 2 + 0.5) / far
            back, ink = rng.sample(range(len(colors)), 2)
            size, turn = [Key(beats[0] + late, 0.0), Key(beats[0] + late + 0.3, 1.0, "punch")], [Key(beats[0] + late, -90.0), Key(beats[0] + late + 0.3, 0.0, "out")]
            tile = Group(i, x=(c + 0.5) * cell, y=(r + 0.5) * cell, children=[Rect(f"{i}b", w=101, h=101, fill=colors[back])])
            inner = Group(f"{i}i")
            for k, b in enumerate(beats):
                a, z = b + late + (0.09 if k else 0), beats[k + 1] + late + 0.09 if k + 1 < len(beats) else None
                show = [Key(0, 0.0 if k else 1.0)] + ([Key(a, 0.0, "hold"), Key(a + 0.001, 1.0, "hold")] if k else []) + ([Key(z, 1.0, "hold"), Key(z + 0.001, 0.0, "hold")] if z else [])
                inner.add(Path(f"{i}k{k}", d=rng.choice(tiles), fill=colors[(ink + k) % len(colors)] if (ink + k) % len(colors) != back else colors[(ink + k + 1) % len(colors)], opacity=Anim(show), rotation=90 * rng.randrange(4)))
                if k:
                    size += [Key(b + late, 1.0), Key(b + late + 0.09, 0.25, "in"), Key(b + late + 0.34, 1.0, "punch")]
                    turn += [Key(b + late, 90.0 * (k - 1)), Key(b + late + 0.3, 90.0 * k, "smooth")]
            inner.scale(Anim(size))
            inner.rotation = Anim(turn)
            tile.add(inner)
            tile.scale(keys((beats[0] + late, 0), (beats[0] + late + 0.18, cell / 100, "out")))
            g.add(tile)
    return heard(g, *(Hit(b + 0.08, "clack", W / 2, 0.8) for b in beats))


# ----------------------------------------------------------------------------- blows to a whole scene
def punch_in(scene: Scene, *to: Sequence[float], dur: float = 0.3) -> Scene:
    """The camera jumps to what is being said and back: punch_in(scene, (1.2, 1.5, 540, 600), (2.0, 1)). Each one: second, size (1 = the whole frame) and the point of the frame that it goes to.
    It is how a scene of three seconds has two or three strikes without a new drawing. What is wider than W / size is cut at the edges: 1.15 for a title that fills the frame, 1.5 for one thing. Before `join`."""
    s, x, y, before = [Key(0, 1.0)], [Key(0, 0.0)], [Key(0, 0.0)], (1.0, 0.0, 0.0)
    for t, z, *at in sorted(to):
        if len(s) > 1 and t < s[-1].t:
            raise ValueError(f"the blow at {t:g} s begins before the last one has arrived: leave {dur:g} s between them")
        if z < 1:
            raise ValueError("a size under 1 would show the edge of the scene")
        px, py = at or (W / 2, H * 0.42)
        # the point goes to the middle of what the apps leave free, and the edge of the scene is never seen
        now = (z, min(0.0, max(W * (1 - z), W / 2 - px * z)), min(0.0, max(H * (1 - z), H * 0.42 - py * z)))
        for ks, old, new in zip((s, x, y), before, now, strict=True):
            ks += [Key(t, old, "hold" if len(ks) == 1 else "linear"), Key(t + dur, new, "snappy")]
        before = now
    _wrap(scene, f"{scene.id}cam", x=Anim(x), y=Anim(y), scale_x=Anim(s), scale_y=Anim(list(s)))
    heard(scene.elements[0], *(Hit(t + 0.05, "rush", W / 2, 0.45, 0.4) for t, *_ in to))
    return scene


def handheld(scene: Scene, *, kicks: Sequence[float] = (), push: float = 0.06, sway: float = 7, kick: float = 0.05, x: float = W / 2, y: float = H * 0.45, seed: int = 1) -> Scene:
    """A camera that somebody holds: it goes in slowly all the time (`push`, share of the frame by the end; negative goes out), its hand trembles (`sway`, px) and each of `kicks` (seconds: the beats of the song) shakes it.
    So no scene is ever still, not even while a word is read. Before `join`; with `punch_in`, this one first."""
    base, phase = 1.03 + sway / 300 + max(0.0, -push), 1.7 * seed

    def zoom(t: float) -> float:
        u = min(1.0, max(0.0, t / scene.duration))
        return base + push * u * (2 - u) + sum(kick * math.exp(-7.5 * (t - k)) * math.cos(math.tau * 2.6 * (t - k)) ** 2 for k in kicks if 0 <= t - k < 1)

    drift = lambda t, f, p: sway * (0.6 * math.sin(math.tau * f * t + p) + 0.4 * math.sin(math.tau * 2.3 * f * t + 2 * p))
    at = lambda t, size, p, d: min(0.0, max(size * (1 - zoom(t)), p * (1 - zoom(t)) + d))                            # the edge of the scene is never seen
    _wrap(scene, f"{scene.id}hand", x=Fn(lambda t: at(t, W, x, drift(t, 0.43, phase))), y=Fn(lambda t: at(t, H, y, drift(t, 0.37, phase + 1))), scale_x=Fn(zoom), scale_y=Fn(zoom))
    scene.elements[0].beaten = list(kicks)                                     # seen and not heard: `dissect film.py` counts them
    return scene


def flip(scene: Scene, *to: tuple[float, str]) -> Scene:
    """The colour of the whole place changes at once, on a word: flip(scene, (1.4, "#ff4b3a")). What is drawn over it stays. Before `punch_in` and `join`."""
    scene.elements[:0] = [Rect(f"{scene.id}flip{i}", w=W, h=H, anchor="top_left", fill=c, opacity=_shown(t)) for i, (t, c) in enumerate(sorted(to))]
    heard(scene.elements[0], *(Hit(t, "clack", W / 2, 0.6) for t, _ in to))
    return scene


# ----------------------------------------------------------------------------- joins between scenes
def _quiet(e: Element) -> Element:
    for x in e.iter():
        x.sounds, x.struck, x.beaten = [], [], []
    return e


def _edge(id: str) -> Rect:
    """The rays and the dots of a place end with it: otherwise they are seen over its neighbour."""
    return Rect(f"{id}cut", x=-W * 0.02, y=-H * 0.02, w=W * 1.04, h=H * 1.04, anchor="top_left")


def _all(sc: Scene, tag: str, clock: Any, **kw: Any) -> Group:
    """The whole scene as one element, background included, in another time and without its sound."""
    page = Rect(f"{tag}bg", x=-W * 0.02, y=-H * 0.02, w=W * 1.04, h=H * 1.04, anchor="top_left", fill=sc.background)
    return Group(tag, clip=_edge(tag), children=[page, *(_open(_quiet(retimed(e, clock, f"_{tag}"))) for e in sc.elements)], **kw)


JOINS = ("whip", "push", "zoom", "flood", "wipe", "goo", "pixels", "cut")


def _turn(u: float, c: float = 0.4) -> float:
    """How far a whip has gone: it cuts at `c` at its fastest frame, and brakes for longer than it takes to start."""
    k = 4 * (1 - c) / c
    return 0.5 * (u / c) ** 4 if u < c else 1 - 0.5 * ((1 - u) / (1 - c)) ** k


def _line(ps: Sequence[tuple[float, float]]) -> str:
    return "L".join(f"{x:.0f} {y:.0f}" for x, y in ps)


def _thick(t: float, toward: str, seed: int, dur: float) -> list[tuple[float, float]]:
    """The edge of a thick liquid that crosses the frame: some parts go ahead, others hang back, and all arrive by `dur`."""
    out = []
    for i in range(73):
        v = i / 72
        late = 0.5 + 0.3 * math.sin(math.tau * (0.85 * v + 0.31 * seed)) + 0.2 * math.sin(math.tau * (1.9 * v + 0.17 * seed) + 1)
        u = max(0.0, min(1.0, (t / dur - 0.28 * late) / 0.72))
        far = -0.06 + 1.14 * (1 - (1 - u) ** 2.6) * min(1.0, 0.25 + 2.2 * u) if t > -1 else -0.2
        out.append({"up": (v * W * 1.04 - W * 0.02, H * (1 - far)), "down": (v * W * 1.04 - W * 0.02, H * far), "left": (W * (1 - far), v * H * 1.04 - H * 0.02), "right": (W * far, v * H * 1.04 - H * 0.02)}[toward])
    return out


def join(scenes: Sequence[Scene], *kinds: str, dur: float = 0.5) -> list[Scene]:
    """The same scenes, each one going into the next through a movement that is heard. Neither the lengths nor the seconds of the scenes change: words stay on their words.

    kinds: one for each cut, or fewer, which take turns. "whip:left", "whip:right", "whip:up", "whip:down" (the camera jerks and the next place was beside it), "zoom" (it goes in through the
    centre, or "zoom:540,700"), "flood" (the next scene opens as a circle; "flood:x,y" from the thing that causes it), "wipe" (a diagonal with three bars), "goo:up", "goo:down",
    "goo:left", "goo:right" (the next scene enters as something thick, each part of its edge at its own time), "pixels" (the scene that goes comes apart in squares; "pixels:x,y" from the thing that causes it), "cut" (nothing).
    The movement takes the last 40 % of `dur` from the scene that goes and the rest from the one that comes: begin what matters there 0.15 s later."""
    if not kinds:
        kinds = ("whip:left", "zoom", "whip:up", "flood", "whip:right", "wipe")
    out = [Scene(s.id, s.duration, s.background, list(s.elements)) for s in scenes]
    before, after = 0.4 * dur, 0.6 * dur
    for k in range(len(scenes) - 1):
        kind, _, how = kinds[k % len(kinds)].partition(":")
        if kind not in JOINS:
            raise ValueError(f"a join is one of {', '.join(JOINS)}, not {kind!r}")
        if kind == "cut":
            continue
        a, b = out[k], out[k + 1]
        end, tag = a.duration, f"j{k}"
        if min(a.duration, b.duration) < dur:
            raise ValueError(f"{a.id!r} or {b.id!r} lasts less than its join ({dur} s)")
        was = _all(scenes[k], f"{tag}was", lambda t, e=end: e + min(t, 0.0) - 1e-3)
        soon = _all(scenes[k + 1], f"{tag}soon", lambda t, e=end: max(0.0, t - e))
        if kind in ("whip", "push"):
            dx, dy = {"": (-1, 0), "left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[how]
            going = lambda t, e=end: _turn(max(0.0, (t - e + before) / dur))
            coming = lambda t: _turn(min(1.0, (t + before) / dur))
            _wrap(a, f"{tag}a", x=Fn(lambda t, d=dx, g=going: d * W * g(t)), y=Fn(lambda t, d=dy, g=going: d * H * g(t)))
            soon.x, soon.y = Fn(lambda t, d=dx, g=going: d * W * (g(t) - 1)), Fn(lambda t, d=dy, g=going: d * H * (g(t) - 1))
            soon.opacity = _shown(end - before)
            a.elements.append(soon)
            _wrap(b, f"{tag}b", x=Fn(lambda t, d=dx, g=coming: d * W * (g(t) - 1)), y=Fn(lambda t, d=dy, g=coming: d * H * (g(t) - 1)))
            was.x, was.y = Fn(lambda t, d=dx, g=coming: d * W * g(t)), Fn(lambda t, d=dy, g=coming: d * H * g(t))
            was.opacity = Anim([Key(0, 1), Key(after, 1, "hold"), Key(after + 0.001, 0, "hold")])
            b.elements.append(was)
            heard(b.elements[0], Hit(0.0, "whoosh", W / 2, 1.0, dur * 1.3, dx or 0.3 * dy))
        elif kind == "zoom":
            px, py = (float(v) for v in how.split(",")) if how else (W / 2, H * 0.42)
            s = keys((end - before, 1), (end, 4.2, "in"))
            _wrap(a, f"{tag}a", x=Fn(lambda t, s=s, p=px: p * (1 - s.value(t))), y=Fn(lambda t, s=s, p=py: p * (1 - s.value(t))), scale_x=s, scale_y=s)
            z = keys((0, 1.55), (after * 1.3, 1, "expo_out"))
            _wrap(b, f"{tag}b", x=Fn(lambda t, s=z: W / 2 * (1 - s.value(t))), y=Fn(lambda t, s=z: H * 0.42 * (1 - s.value(t))), scale_x=z, scale_y=z)
            heard(b.elements[0], Hit(0.0, "rush", W / 2, 1.0, dur * 1.3))
        else:
            own = list(b.elements)
            page = Rect(f"{tag}bg", w=W, h=H, anchor="top_left", fill=b.background)
            if kind == "flood":
                px, py = (float(v) for v in how.split(",")) if how else (W / 2, H * 0.42)
                hole = Path(f"{tag}m", d="M-100 0A100 100 0 1 1 100 0A100 100 0 1 1 -100 0Z", x=px, y=py)
                hole.scale(keys((0, 0.02), (after * 1.2, 24, "in_out")))
                edge = []
            elif kind == "goo":
                front = lambda t, d=how or "up", s=k, e=after * 1.3: _thick(t, d, s, e)
                hole = Path(f"{tag}m", d=Outline(lambda t, f=front: "M" + _line(f(t) + f(-9.0)[::-1]) + "Z"))
                edge = [Path(f"{tag}e{i}", d=Outline(lambda t, f=front, p=p, q=q: "M" + _line(f(t - p) + f(t - q)[::-1]) + "Z"), fill="#ffffff", opacity=keys((0, o), (after * 1.3 + 0.1, o, "hold"), (after * 1.3 + 0.11, 0, "hold")))
                        for i, (p, q, o) in enumerate(((0.0, 0.03, 1.0), (0.055, 0.07, 0.6)))]
            elif kind == "pixels":
                from vectorframes.reportage import _grid, _tiles

                px, py = (float(v) for v in how.split(",")) if how else (W / 2, H * 0.42)
                room, last_ = (0, 0, W, H), after * 1.3
                cells = _grid(room, 60, k + 1, (px, py), 0.55)
                hole = Path(f"{tag}m", d=Outline(lambda t, c=cells, e=last_, room=room: _tiles(c, 60, max(0.06, min(1.0, t / e)), room)))
                edge = []
            else:
                go = keys((0, -900), (after * 1.3, W + 900, "smooth"))
                hole = Path(f"{tag}m", d=f"M-4000 -50H400L-400 {H + 50}H-4000Z", x=go)
                edge = [Path(f"{tag}e{i}", d=f"M400 -50h{wide}L{-400 + wide} {H + 50}h-{wide}Z", x=Fn(lambda t, g=go, o=off: g.value(t) + o), fill=c) for i, (off, wide, c) in enumerate(((0, 46, "#ffffff"), (74, 26, a.background), (128, 14, "#ffffff")))]
            last = after * 1.3
            was.opacity = Anim([Key(0, 1), Key(last, 1, "hold"), Key(last + 0.001, 0, "hold")])
            was.hole = hole
            for e in hole.iter():
                e.fill = "#000000"
            b.elements = [page, *own, was, *edge]
            heard(b.elements[0], Hit(0.0, "data", W / 2, 1.0, after) if kind == "pixels" else Hit(after * 0.6, "whoosh", W / 2, 0.8, dur * 1.2, 1.0 if kind == "wipe" else 0.0))
    for s in out:
        s.check_ids()
    return out


def _open(e: Element) -> Element:
    """A camera inside another one needs no edge of its own, and resvg (the quick preview) draws badly a cut inside a cut."""
    if "frame" in e.__dict__.get("marks", ()):
        e.clip = None
    return e


def _wrap(sc: Scene, id: str, **kw: Any) -> None:
    page = Rect(f"{id}bg", x=-W * 0.02, y=-H * 0.02, w=W * 1.04, h=H * 1.04, anchor="top_left", fill=sc.background)
    sc.elements = [Group(id, clip=_edge(id), children=[page, *(_open(e) for e in sc.elements)], **kw)]
    sc.elements[0].marks = ("frame",)


__all__ = ["JOINS", "LETTERS", "TILES", "Halftone", "Hit", "backdrop", "balloon", "flip", "handheld", "heard", "hits", "join", "letters", "mosaic", "odometer", "punch_in", "strikes", "type_wall"]
