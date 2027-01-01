"""Shaders for chosen elements: bloom, neon, glitch, chromatic aberration, water, fire edges, motion blur, metal, film... and mattes, blends and echoes.

    logo  = Shader("logo", [mark, name], bloom(0.9), chroma(keys((1, 0), (1.05, 14), (1.4, 0))))
    title = Shader("t", [Text("w", text="ERROR 500", size=200)], glitch(at=1.2, dur=0.5), x=540, y=800)
    word  = Matte("m", [picture], matte=Text("w", text="JUEGO", size=300))                 # the picture is seen only inside the letters
    ghost = echo(hero, n=5, delay=0.05)                                                    # what moves leaves a trail

Every number can be an `Anim`. Effects apply in the order in which they are written, each one on the result of the one before. They are real SVG filters whose
values change on each frame: the same in the preview and in the video. A filter over the whole frame multiplies the time of the render: wrap the thing, not the scene.
"""

from __future__ import annotations

import copy
import math
import random
from collections.abc import Callable, Sequence
from dataclasses import fields, is_dataclass
from typing import Any

from vectorframes.animation import Anim, Key, _noise1
from vectorframes.colour import Colours, rgb
from vectorframes.elements import Element, Extent, Gradient, Group, Outline, Rect, _n


def _at(v: Any, t: float) -> float:
    return v.value(t) if isinstance(v, Anim) else float(v)


class _Nodes:
    """The primitives of one filter at one moment. What is in `live` may change from one frame to the next."""

    def __init__(self, id: str, area: Extent = (0.0, 0.0, 1080.0, 1920.0)) -> None:
        self.id, self.area, self.out, self.live, self.k = id, area, [], {}, 0

    def add(self, tag: str, inside: str = "", live: dict[str, Any] | None = None, **attrs: Any) -> str:
        self.k += 1
        name = f"{self.id}_n{self.k}"
        text = "".join(f' {a.rstrip("_").replace("_", "-") if a != "in_" else "in"}="{v if isinstance(v, str) else _n(v)}"' for a, v in attrs.items())
        for a, v in (live or {}).items():
            v = v if isinstance(v, str) else _n(v)
            self.live[f"_n{self.k}|{a}"] = v
            text += f' {a}="{v}"'
        self.out.append(f'<{tag} id="{name}"{text} result="r{self.k}"' + (f">{inside}</{tag}>" if inside else "/>"))
        return f"r{self.k}"

    def sub(self, tag: str, live: dict[str, Any], **attrs: Any) -> str:
        """A node inside another one (a light, a transfer function), which can also change."""
        self.k += 1
        text = "".join(f' {a}="{v if isinstance(v, str) else _n(v)}"' for a, v in attrs.items())
        for a, v in live.items():
            v = v if isinstance(v, str) else _n(v)
            self.live[f"_n{self.k}|{a}"] = v
            text += f' {a}="{v}"'
        return f'<{tag} id="{self.id}_n{self.k}"{text}/>'

    # the few that are used again and again
    def flood(self, color: str, opacity: Any = 1.0) -> str:
        return self.add("feFlood", flood_color=color, live={"flood-opacity": opacity})

    def matrix(self, src: str, *rows: Any, live: bool = False) -> str:
        v = " ".join(_n(x) for r in rows for x in r)
        return self.add("feColorMatrix", in_=src, type="matrix", live={"values": v}) if live else self.add("feColorMatrix", in_=src, type="matrix", values=v)

    def fade(self, src: str, k: float) -> str:
        """The same with its opacity multiplied (more than 1 hardens its edges)."""
        return self.matrix(src, (1, 0, 0, 0, 0), (0, 1, 0, 0, 0), (0, 0, 1, 0, 0), (0, 0, 0, k, 0), live=True)

    def blur(self, src: str, r: Any) -> str:
        return self.add("feGaussianBlur", in_=src, live={"stdDeviation": r if isinstance(r, str) else _n(max(0.0, r))})

    def both(self, a: str, b: str, op: str, **k: Any) -> str:
        return self.add("feComposite", in_=a, in2=b, operator=op, **k)

    def sum(self, a: str, b: str, live: dict[str, Any] | None = None) -> str:
        return self.add("feComposite", in_=a, in2=b, operator="arithmetic", live=live or {"k2": 1, "k3": 1})

    def merge(self, *layers: str, **area: Any) -> str:
        return self.add("feMerge", "".join(f'<feMergeNode in="{x}"/>' for x in layers), **area)

    def offset(self, src: str, dx: float, dy: float) -> str:
        return self.add("feOffset", in_=src, live={"dx": round(dx, 2), "dy": round(dy, 2)})

    def noise(self, fx: float, fy: float, octaves: int, seed: Any, kind: str = "fractalNoise") -> str:
        return self.add("feTurbulence", type=kind, baseFrequency=f"{fx:.5f} {fy:.5f}", numOctaves=octaves, live={"seed": seed})

    def push(self, src: str, by: str, scale: float, x: str = "R", y: str = "G") -> str:
        return self.add("feDisplacementMap", in_=src, in2=by, live={"scale": round(max(0.0, scale), 2)}, xChannelSelector=x, yChannelSelector=y)


class Effect:
    """`make(nodes, source, t)` adds its primitives and returns the name of the result. `reach`: px that it paints outside the drawing."""

    def __init__(self, make: Callable[[_Nodes, str, float], str], reach: float = 0.0) -> None:
        self.make, self.reach = make, reach


def _most(v: Any) -> float:
    return max(abs(v.value(i / 10)) for i in range(120)) if isinstance(v, Anim) else abs(float(v))


# ----------------------------------------------------------------------------- light
def bloom(strength: Any = 0.9, radius: float = 16, threshold: float = 0.45) -> Effect:
    """What is bright spills light, as in a real lens; what is dark stays as it was. strength 0.5 soft, 1 clear, 2 blinding."""

    def make(b: _Nodes, src: str, t: float) -> str:
        k = 1.6 / max(0.05, 1 - threshold)
        bright = b.matrix(src, (1, 0, 0, 0, 0), (0, 1, 0, 0, 0), (0, 0, 1, 0, 0), (0.32 * k, 0.5 * k, 0.18 * k, 0, -threshold * k))
        bright = b.both(bright, src, "in")
        light = b.merge(b.fade(b.blur(bright, radius * 4.5), 0.75), b.fade(b.blur(bright, radius * 1.8), 0.8), b.blur(bright, radius * 0.6))
        return b.add("feBlend", in_=b.fade(light, _at(strength, t)), in2=src, mode="screen")

    return Effect(make, radius * 11)


def glow(color: str = "#ffd76a", radius: float = 18, strength: Any = 1.0) -> Effect:
    """Light of one colour around the silhouette, whatever the colours inside."""

    def make(b: _Nodes, src: str, t: float) -> str:
        shape = b.both(b.flood(color), src, "in")
        light = b.merge(b.fade(b.blur(shape, radius * 2.8), 0.9), b.blur(shape, radius))
        return b.merge(b.fade(light, _at(strength, t)), src)

    return Effect(make, radius * 8)


def neon(color: str = "#ff4fd8", radius: float = 14, power: Any = 1.0) -> Effect:
    """A tube of gas: white-hot inside, colour at the edge and a wide halo. For lines and letters. `power=flicker(0.4)` turns it on with failures."""

    def make(b: _Nodes, src: str, t: float) -> str:
        p = max(0.0, _at(power, t))
        shape = b.both(b.flood(color), src, "in")
        halo = b.merge(b.fade(b.blur(shape, radius * 4), 0.8 * p), b.fade(b.blur(shape, radius * 1.4), p), b.fade(b.blur(shape, radius * 0.45), p))
        inner = b.both(b.flood("#ffffff", min(1.0, 0.85 * p)), b.fade(b.blur(src, radius * 0.28), 1.0), "in")
        core = b.both(b.add("feMorphology", in_=inner, operator="erode", radius=max(1.0, radius * 0.18)), src, "in")
        r, g, c = rgb(color)
        off = b.both(b.flood("#{:02x}{:02x}{:02x}".format(*(round(255 * (0.16 + 0.22 * v)) for v in (r, g, c)))), src, "in")
        return b.merge(halo, off, b.fade(shape, min(1.0, p)), core)

    return Effect(make, radius * 12)


def contour(color: str = "#ffffff", width: float = 4, detail: float = 5.0, paper: str = "#2b6b3a") -> Effect:
    """Only the lines of a drawing that has none: every border between two of its colours becomes a line, the rest is transparent. Follow it with `neon` for a sign of anything,
    or with nothing for a sketch. detail: 2 only strong borders, 8 the faint ones too. paper: a colour that the drawing does not have, against which its outline is found."""

    def make(b: _Nodes, src: str, t: float) -> str:
        r = max(0.5, width / 2)
        flat = b.merge(b.flood(paper), src)
        steps = b.add("feBlend", in_=b.add("feMorphology", in_=flat, operator="dilate", radius=r), in2=b.add("feMorphology", in_=flat, operator="erode", radius=r), mode="difference")
        red, green, blue = (v for v in rgb(color))
        return b.matrix(steps, (0, 0, 0, 0, red), (0, 0, 0, 0, green), (0, 0, 0, 0, blue), (detail, detail, detail, 0, -0.9))

    return Effect(make, width + 2)


def relief(angle: Any = -120, height: float = 5, shine: float = 1.0, color: str = "#ffffff", soft: float = 4) -> Effect:
    """The edges take volume and catch the light: embossed metal, wet paint, plastic. Animate `angle` and the light runs around the letters."""

    def make(b: _Nodes, src: str, t: float) -> str:
        bump = b.blur(src, soft)
        lamp = b.sub("feDistantLight", {"azimuth": _at(angle, t)}, elevation=38)
        spec = b.add("feSpecularLighting", lamp, in_=bump, surfaceScale=height, specularConstant=1.1 * shine, specularExponent=16, lighting_color=color)
        dark = b.sub("feDistantLight", {"azimuth": _at(angle, t) + 180}, elevation=38)
        low = b.add("feSpecularLighting", dark, in_=bump, surfaceScale=height, specularConstant=0.9 * shine, specularExponent=9, lighting_color="#ffffff")
        shade = b.matrix(low, (0, 0, 0, 0, 0), (0, 0, 0, 0, 0), (0, 0, 0, 0, 0.08), (0, 0, 0, 0.95, -0.25))
        return b.merge(src, b.both(shade, src, "in"), b.both(b.matrix(spec, (1, 0, 0, 0, 0), (0, 1, 0, 0, 0), (0, 0, 1, 0, 0), (0, 0, 0, 1.5, -0.32)), src, "in"))

    return Effect(make)


# ----------------------------------------------------------------------------- lens and signal
def chroma(shift: Any = 8, angle: float = 0) -> Effect:
    """Red to one side and blue to the other, as a cheap lens or a blow: 3 to 6 px all the time, or a peak of 20 that dies in 0.3 s."""

    def make(b: _Nodes, src: str, t: float) -> str:
        d = _at(shift, t)
        dx, dy = d * math.cos(math.radians(angle)), d * math.sin(math.radians(angle))
        only = lambda i: b.matrix(src, *[(tuple(float(i == j == k) for k in range(3)) + (0, 0)) for j in range(3)], (0, 0, 0, 1, 0))
        r, g, c = b.offset(only(0), dx, dy), only(1), b.offset(only(2), -dx, -dy)
        return b.add("feBlend", in_=b.add("feBlend", in_=r, in2=g, mode="screen"), in2=c, mode="screen")

    return Effect(make, _most(shift) + 2)


def glitch(at: float | Sequence[float] = 0.0, dur: float = 0.4, amount: float = 60, fps: float = 15, seed: int = 3) -> Effect:
    """The signal breaks: bands that jump sideways and colours that come apart, in bursts. `at` can be several moments."""
    starts = [at] if isinstance(at, (int, float)) else list(at)

    def force(t: float) -> tuple[float, int]:
        k = math.floor(t * fps + 1e-6)
        on = any(a <= t < a + dur for a in starts)
        return (abs(_noise1(k * 7.3 + 0.5, seed)) * 0.9 + 0.35 if on else 0.0), k % 40

    def make(b: _Nodes, src: str, t: float) -> str:
        f, k = force(t)
        x, y, w, h = b.area
        rng = random.Random(seed * 1000 + k)
        layers = [b.add("feFlood", x=x, y=y, width=w, height=h, flood_color="#808080")]
        for _ in range(6):                                                     # the grey of each band says how far it jumps; the middle one does not move
            tall = h * rng.uniform(0.02, 0.13) if f else 1.0
            grey = round(255 * rng.choice((0.0, 0.15, 0.3, 0.7, 0.85, 1.0)))
            layers.append(b.add("feFlood", x=x, width=w, live={"y": round(y + rng.uniform(0.1, 0.85) * h, 1), "height": round(tall, 1), "flood-color": f"#{grey:02x}8080"}))
        jump = b.merge(*layers)
        return chroma(amount * 0.22 * f).make(b, b.push(src, jump, amount * 2 * f), t)

    return Effect(make, amount * 1.6)


def _flow(b: _Nodes, fx: float, fy: float, t: float, speed: float, seed: int) -> str:
    """Noise that changes without jumps and without going anywhere: two still noises whose weights turn."""
    q = math.tau * speed * t
    c, s = 0.75 * math.cos(q), 0.75 * math.sin(q)
    turned = lambda n, k: b.matrix(n, (k, 0, 0, 0, 0.5 - k / 2), (0, k, 0, 0, 0.5 - k / 2), (0, 0, k, 0, 0.5 - k / 2), (0, 0, 0, 0, 1), live=True)
    return b.sum(turned(b.noise(fx, fy, 2, seed), c), turned(b.noise(fx, fy, 2, seed + 11), s), {"k2": 1, "k3": 1, "k4": -0.5})


def water(amount: Any = 22, scale: float = 130, speed: float = 0.35, seed: int = 2) -> Effect:
    """Seen through water: the drawing sways in slow folds."""

    def make(b: _Nodes, src: str, t: float) -> str:
        return b.push(src, _flow(b, 1 / scale, 1.6 / scale, t, speed, seed), _at(amount, t) * 2.4)

    return Effect(make, _most(amount) * 1.3)


def heat(amount: Any = 9, scale: float = 46, speed: float = 0.9, seed: int = 5) -> Effect:
    """Hot air over the road or over a processor: small and quick folds."""
    return water(amount, scale, speed, seed)


def motion_blur(x: Any = None, y: Any = None, shutter: float = 0.5, fps: float = 30, dx: Any = 0.0, dy: Any = 0.0) -> Effect:
    """The trail that a camera leaves of something fast. Give it the `Anim`s that move the element (x, y) and it follows their speed; or a fixed trail in px (dx, dy).
    shutter: part of the frame that the shutter is open: 0.5 natural, 1 dreamy, 2 exaggerated."""

    def trail(t: float) -> tuple[float, float]:
        h = 0.5 / fps
        v = lambda a: (a.value(t + h) - a.value(t - h)) * shutter if isinstance(a, Anim) else 0.0
        return v(x) + _at(dx, t), v(y) + _at(dy, t)

    def make(b: _Nodes, src: str, t: float) -> str:
        mx, my = trail(t)
        if math.hypot(mx, my) < 1.5:
            mx = my = 0.0
        out = b.offset(src, -mx / 2, -my / 2)
        for k in (2, 4, 8, 16):                                                # 16 exposures with 4 sums
            out = b.sum(out, b.offset(out, mx / k, my / k), {"k2": 0.5, "k3": 0.5})
        return out

    far = max((math.hypot(*trail(i / 30)) for i in range(300)), default=0.0)
    return Effect(make, far / 2 + 2)


def focus(blur: Any) -> Effect:
    """The lens looks for its subject: `focus(keys((0, 26), (0.6, 0, "smooth")))`. `Element.blur` is the still version."""
    return Effect(lambda b, src, t: b.blur(src, _at(blur, t)), _most(blur) * 3)


def scanlines(gap: float = 6, dark: float = 0.35, roll: float = 0.0) -> Effect:
    """The lines of an old screen over the drawing; `roll`: lines per second that they go down."""

    def make(b: _Nodes, src: str, t: float) -> str:
        x, y, w, h = b.area
        whole = {"x": x, "y": y, "width": w, "height": h}                       # without it, a browser keeps each result inside the first line
        lines = b.add("feFlood", x=x, y=y, width=w, height=gap / 2, flood_color="#000008", flood_opacity=dark)
        for k in range(max(1, math.ceil(math.log2(h / gap + 2)))):             # the lines double each time, until they fill the drawing
            lines = b.merge(lines, b.add("feOffset", in_=lines, dx=0, dy=gap * 2**k, **whole), **whole)
        tile = b.add("feOffset", in_=lines, dx=0, live={"dy": round((roll * gap * t) % gap - gap / 2, 2)}, **whole)
        return b.merge(src, b.both(tile, src, "in"))

    return Effect(make)


def film(amount: Any = 0.22, fps: float = 12, size: float = 1.6, seed: int = 1) -> Effect:
    """Grain that lives, redrawn `fps` times per second, only on the drawing."""

    def make(b: _Nodes, src: str, t: float) -> str:
        n = b.noise(1 / size, 1 / size, 1, seed + math.floor(t * fps + 1e-6) % 24)
        a = _at(amount, t)
        dark = b.matrix(n, (0, 0, 0, 0, 0), (0, 0, 0, 0, 0), (0, 0, 0, 0, 0.04), (5 * a, 0, 0, 0, -2.6 * a), live=True)
        light = b.matrix(n, (0, 0, 0, 0, 1), (0, 0, 0, 0, 1), (0, 0, 0, 0, 0.94), (-5 * a, 0, 0, 0, 2.3 * a), live=True)
        return b.merge(src, b.both(dark, src, "in"), b.both(light, src, "in"))

    return Effect(make)


# ----------------------------------------------------------------------------- matter
def goo(radius: float = 16, sharp: float = 19) -> Effect:
    """What comes close joins as drops of the same liquid. For simple shapes of flat colour that approach and part; not for letters under 100 px."""

    def make(b: _Nodes, src: str, t: float) -> str:
        soft = b.blur(src, radius)
        return b.matrix(soft, (1, 0, 0, 0, 0), (0, 1, 0, 0, 0), (0, 0, 1, 0, 0), (0, 0, 0, sharp, -sharp * 0.42))

    return Effect(make, radius * 1.5)


def dissolve(amount: Any, edge: str = "#ffb03a", scale: float = 60, width: float = 0.05, seed: int = 4) -> Effect:
    """It is eaten by holes with a burning edge: 0 whole, 1 gone. `edge=None` for a clean cut (ink, dust, memory)."""

    def make(b: _Nodes, src: str, t: float) -> str:
        n = b.noise(1 / scale, 1 / scale, 4, seed)
        a = max(0.0, min(1.0, _at(amount, t)))
        place = 0.16 + 0.68 * a if 0 < a < 1 else (-1.0 if a <= 0 else 2.0)
        hole = lambda th: b.matrix(n, (0, 0, 0, 0, 0), (0, 0, 0, 0, 0), (0, 0, 0, 0, 0), (26, 0, 0, 0, -26 * th + 0.5), live=True)
        left = b.both(src, hole(place + (width if edge else 0)), "in")
        if not edge:
            return left
        hot = b.both(b.both(b.flood(edge), src, "in"), hole(place), "in")
        ember = b.both(b.both(b.flood("#fff3c4"), src, "in"), hole(place + width * 0.55), "in")
        return b.merge(b.fade(b.blur(hot, 12), 1.0 if a > 0 else 0.0), hot, ember, left)

    return Effect(make, 36)


def outline(color: str = "#ffffff", width: float = 14) -> Effect:
    """The white border of a sticker, round and even around everything together."""

    def make(b: _Nodes, src: str, t: float) -> str:
        big = b.matrix(b.blur(src, width * 0.75), (0, 0, 0, 0, 0), (0, 0, 0, 0, 0), (0, 0, 0, 0, 0), (0, 0, 0, 24, -1.6))
        return b.merge(b.both(b.flood(color), big, "in"), src)

    return Effect(make, width * 2)


def flat(color: str = "#ff1f6b", rim: str | None = None, width: float = 8) -> Effect:
    """The whole drawing in one colour: who it is, is told by the outline. rim: a line of another colour along its edge, as a light from behind. Follow it with `glow` for a neon figure."""

    def make(b: _Nodes, src: str, t: float) -> str:
        solid = b.matrix(src, (1, 0, 0, 0, 0), (0, 1, 0, 0, 0), (0, 0, 1, 0, 0), (0, 0, 0, 3, 0))         # soft shadows and thin hair count as body
        shape = b.both(b.flood(color), solid, "in")
        if rim is None:
            return shape
        inner = b.add("feMorphology", in_=solid, operator="erode", radius=width)
        return b.merge(shape, b.both(b.both(b.flood(rim), solid, "in"), inner, "out"))

    return Effect(make, 2)


def shadow(dx: Any = 0, dy: Any = 26, blur: float = 20, color: str = "#0c1230", opacity: Any = 0.4) -> Effect:
    """The drawing floats over what is behind; animate dy when it rises."""

    def make(b: _Nodes, src: str, t: float) -> str:
        return b.merge(b.offset(b.blur(b.both(b.flood(color, _at(opacity, t)), src, "in"), blur), _at(dx, t), _at(dy, t)), src)

    return Effect(make, blur * 3 + max(_most(dx), _most(dy)))


def extrude(depth: Any = 40, angle: float = 60, color: str = "#22304a", far: str | None = None) -> Effect:
    """Solid thickness towards `angle` (90 = down): block letters, thick buttons. `far`: colour of the end, for a long shadow that fades into the field."""
    most = max(2.0, _most(depth))
    levels = max(1, math.ceil(math.log2(most + 1)))

    def make(b: _Nodes, src: str, t: float) -> str:
        unit = max(0.0, _at(depth, t)) / (2**levels - 1)
        cx, cy = unit * math.cos(math.radians(angle)), unit * math.sin(math.radians(angle))
        body = b.both(b.flood(color), src, "in")
        for k in range(levels):
            body = b.merge(b.offset(body, cx * 2**k, cy * 2**k), body)
        if far:                                                                # the end of the shadow takes the colour of the field, softly
            cover = b.both(b.flood(far), body, "in")
            near = b.offset(src, 0, 0)
            for k in range(levels - 1):
                near = b.merge(b.offset(near, cx * 2**k, cy * 2**k), near)
            body = b.merge(cover, b.both(body, b.blur(near, max(1.0, most * 0.16)), "in"))
        return b.merge(body, src)

    return Effect(make, most + 2)


# ----------------------------------------------------------------------------- colour
def grade(brightness: Any = 0.0, contrast: Any = 1.0, saturation: Any = 1.0, tint: str | None = None, mix: Any = 0.0) -> Effect:
    """Colour of the whole thing over time: a memory loses its colour (saturation 0), a blow burns it white (brightness 1), a tint covers it (`tint`, `mix` 0-1)."""

    def make(b: _Nodes, src: str, t: float) -> str:
        s, k, l, m = _at(saturation, t), _at(contrast, t), _at(brightness, t), max(0.0, min(1.0, _at(mix, t)))
        c = rgb(tint) if tint else (0.0, 0.0, 0.0)
        lum, rows = (0.2126, 0.7152, 0.0722), []
        for i in range(3):
            row = [((1 - s) * lum[j] + (s if i == j else 0.0)) * k * (1 - m) for j in range(3)]
            rows.append((*row, 0.0, (0.5 - 0.5 * k + l) * (1 - m) + c[i] * m))
        return b.matrix(src, *rows, (0, 0, 0, 1, 0), live=True)

    return Effect(make)


def duotone(dark: str = "#1b1440", light: str = "#ff8a5c", amount: Any = 1.0) -> Effect:
    """Two inks: shadows of one colour and lights of the other. Unites screenshots and photographs that come from different places."""

    def make(b: _Nodes, src: str, t: float) -> str:
        a, d, h = max(0.0, min(1.0, _at(amount, t))), rgb(dark), rgb(light)
        lum = (0.2126, 0.7152, 0.0722)
        rows = [(*((h[i] - d[i]) * lum[j] * a + (1 - a) * (i == j) for j in range(3)), 0, d[i] * a) for i in range(3)]
        return b.matrix(src, *rows, (0, 0, 0, 1, 0), live=True)

    return Effect(make)


def posterize(levels: int = 4) -> Effect:
    """Few steps of light, as a print or an old console."""
    v = " ".join(_n(i / (levels - 1)) for i in range(max(2, levels)))
    funcs = "".join(f'<feFunc{c} type="discrete" tableValues="{v}"/>' for c in "RGB")
    return Effect(lambda b, src, t: b.add("feComponentTransfer", funcs, in_=src))


def vhs(amount: Any = 1.0) -> list[Effect]:
    """A tape seen too many times: soft colour that comes apart, lines and grain."""
    k = lambda v: _Times(amount, v) if isinstance(amount, Anim) else amount * v
    return [chroma(k(6)), water(k(3), 300, 0.7), grade(saturation=1.25, contrast=1.08), scanlines(5, 0.22, roll=3), film(k(0.2))]


class _Times(Anim):
    def __init__(self, a: Anim, k: float) -> None:
        super().__init__([])
        self.a, self.k = a, k

    def value(self, t: float) -> float:
        return self.a.value(t) * self.k


def flicker(at: float = 0.0, dur: float = 0.9, seed: int = 3) -> Anim:
    """The power of a tube that turns on with failures: 0, sparks, 1. For `neon(power=)` or an opacity."""
    ks, t, on = [Key(0.0, 0.0)] if at > 0 else [], at, True
    k = 0
    while t < at + dur:
        ks.append(Key(t, (0.35 + 0.65 * (t - at) / dur) if on else 0.06, "hold"))
        t += dur * (0.05 + 0.1 * (0.5 + 0.5 * _noise1(k * 3.7, seed)))
        on, k = not on, k + 1
    return Anim([*ks, Key(at + dur, 1.0, "hold")])


# ----------------------------------------------------------------------------- elements
class Shader(Group):
    """A group whose picture goes through its effects. area=(x, y, w, h): where the filter works, when what is inside moves further than it seems."""

    def __init__(self, id: str, children: Sequence[Element], *effects: Effect | list[Effect], area: Extent | None = None, **kw: Any) -> None:
        super().__init__(id, children=list(children), **kw)
        self.effects = [e for x in effects for e in (x if isinstance(x, list) else [x])]
        if wrong := [e for e in self.effects if not isinstance(e, Effect)]:
            raise ValueError(f"{id!r}: {wrong[0]!r} is not an effect: use bloom(), glitch(), water()... of vectorframes.shaders")
        self.area, self._region = area, None

    def _nodes(self, t: float, prefix: str = "") -> _Nodes:
        b, src = _Nodes(f"{prefix}{self.id}", self._where()), "SourceGraphic"
        for e in self.effects:
            src = e.make(b, src, t)
        return b

    def vary(self, t: float) -> dict[str, str]:
        return self._nodes(t).live

    def _where(self) -> Extent:
        if self.area is not None:
            return self.area
        if self._region is None:
            x0, y0, x1, y1 = Group._local_box(self) or (0.0, 0.0, 1.0, 1.0)
            m = 8 + sum(e.reach for e in self.effects)
            self._region = (x0 - m, y0 - m, x1 - x0 + 2 * m, y1 - y0 + 2 * m)
        return self._region

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        inner = super()._shape(t, prefix)
        if not self.effects:
            return inner
        # never whole pixels: with those, resvg rounds the maps of a displacement differently
        area = 'x="{:.1f}" y="{:.1f}" width="{:.1f}37" height="{:.1f}37"'.format(*self._where())
        return (f'<defs><filter id="{prefix}{self.id}_fx" filterUnits="userSpaceOnUse" {area} color-interpolation-filters="sRGB">{"".join(self._nodes(t, prefix).out)}</filter></defs>'
                f'<g filter="url(#{prefix}{self.id}_fx)">{inner}</g>')


class Matte(Group):
    """The children are seen only where `matte` is painted (its colours do not matter, its opacity does): track matte, soft masks, reveals.
    The matte moves, bends and blurs as any other element; `invert=True`: they are seen everywhere except there."""

    _inside = (*Group._inside, "matte")

    def __init__(self, id: str, children: Sequence[Element], matte: Element, *, invert: bool = False, **kw: Any) -> None:
        super().__init__(id, children=list(children), **kw)
        self.matte, self.invert = matte, invert

    def iter(self):
        yield from super().iter()
        yield from self.matte.iter()

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        name = f"{prefix}{self.id}_matte"
        area = 'x="-6000" y="-6000" width="14000" height="14000"'
        turn = '<feComposite in="f" in2="SourceAlpha" operator="out"/>' if self.invert else '<feComposite in="f" in2="SourceAlpha" operator="in"/>'
        if self.invert:                                                        # the filter needs a region as large as the children
            x0, y0, x1, y1 = Group._local_box(self) or (0.0, 0.0, 1.0, 1.0)
            where = f'x="{x0 - 20:.1f}" y="{y0 - 20:.1f}" width="{x1 - x0 + 40:.1f}" height="{y1 - y0 + 40:.1f}"'
        else:
            x0, y0, x1, y1 = self.matte._outer_box() or (0.0, 0.0, 1.0, 1.0)
            m = 40 + 4 * self.matte.blur
            where = f'x="{x0 - m:.1f}" y="{y0 - m:.1f}" width="{x1 - x0 + 2 * m:.1f}" height="{y1 - y0 + 2 * m:.1f}"'
        white = f'<filter id="{name}_w" filterUnits="userSpaceOnUse" {where}><feFlood flood-color="#ffffff" result="f"/>{turn}</filter>'
        return (f'<defs>{white}<mask id="{name}" maskUnits="userSpaceOnUse" {area}><g filter="url(#{name}_w)">{self.matte.to_svg(t, prefix)}</g></mask></defs>'
                f'<g mask="url(#{name})">{super()._shape(t, prefix)}</g>')


MODES = ("multiply", "screen", "overlay", "darken", "lighten", "color-dodge", "color-burn", "hard-light", "soft-light", "difference", "exclusion", "hue", "saturation", "color", "luminosity")


class Blend(Group):
    """The children are mixed with what is already painted under them: "screen" for light, "multiply" for ink and shadows, "overlay" for texture.
    Fade the children, not this group: a group with opacity mixes only inside itself."""

    def __init__(self, id: str, children: Sequence[Element], mode: str = "screen", **kw: Any) -> None:
        if mode not in MODES:
            raise ValueError(f"no mode {mode!r}: use {', '.join(MODES)}")
        super().__init__(id, children=list(children), **kw)
        self.mode = mode

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        return f'<g style="mix-blend-mode:{self.mode}">{super()._shape(t, prefix)}</g>'


class Shine(Group):
    """A band of light that crosses the drawing, only on the drawing: a finished logo, a card that matters, metal. Once, not all the time."""

    def __init__(self, id: str, children: Sequence[Element], at: float = 0.5, dur: float = 0.7, *, color: str = "#ffffff", strength: float = 0.75, width: float = 0.22, angle: float = 20, **kw: Any) -> None:
        super().__init__(id, children=list(children), **kw)
        x0, y0, x1, y1 = Group._local_box(self) or (0.0, 0.0, 1.0, 1.0)
        w, h = x1 - x0, y1 - y0
        lean = math.tan(math.radians(angle)) * h
        band, reach = max(30.0, w * width), (w + abs(lean)) / 2 + max(30.0, w * width)
        cx = (x0 + x1) / 2
        ray = Rect(f"{id}_ray", w=band * 2, h=h * 1.6 + band, rotation=angle, fill=Gradient(((0, color, 0.0), (0.42, color, 0.55), (0.5, color, 1.0), (0.58, color, 0.55), (1, color, 0.0)), angle=0),
                   x=Anim([Key(0, cx - reach), Key(max(at, 0.001), cx - reach), Key(at + dur, cx + reach, "smooth")]), y=(y0 + y1) / 2)
        self.light = Group(f"{id}_light", children=[ray], opacity=Anim([Key(0, 0), Key(max(at, 0.001), 0), Key(at + 0.001, strength, "hold"), Key(at + dur, strength), Key(at + dur + 0.001, 0, "hold")]))

    _inside = (*Group._inside, "light")

    def iter(self):
        yield from super().iter()
        yield from self.light.iter()

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        name = f"{prefix}{self.id}"
        # the drawing is written once; the mask takes it again by reference, with its opacity as the shape of the light
        return (f'<g id="{name}_all">{super()._shape(t, prefix)}</g><defs><mask id="{name}_cut" maskUnits="userSpaceOnUse" x="-6000" y="-6000" width="14000" height="14000" style="mask-type:alpha">'
                f'<use href="#{name}_all"/></mask></defs><g mask="url(#{name}_cut)">{self.light.to_svg(t, prefix)}</g>')


# ----------------------------------------------------------------------------- copies in time
class _Later(Anim):
    def __init__(self, a: Anim, clock: Callable[[float], float]) -> None:
        super().__init__([])
        self.a, self.clock = a, clock

    def value(self, t: float) -> float:
        return self.a.value(self.clock(t))


class _LaterColours(Colours):
    def __init__(self, c: Colours, clock: Callable[[float], float]) -> None:
        self.__dict__.update(c.__dict__)
        self.place = _Later(c.place, clock)


def retimed(e: Element, clock: Callable[[float], float], suffix: str = "_re") -> Element:
    """A copy of an element, with all that it contains, that lives in another time: `clock(t)` is the second of its own movement that is seen at t.

    retimed(dog, lambda t: 0.4) a still drawing; lambda t: t / 4 slow motion; lambda t: -t backwards; stepped(dog, 8) eight drawings per second."""
    c = copy.copy(e)
    c.id, c.was = e.id + suffix, getattr(e, "was", e.id)                # `was`: its own name, by which it is still found (anchor.chain)
    names = [f.name for f in fields(c)] if is_dataclass(c) else list(vars(c))
    for name in {*names, *vars(c)}:
        v = getattr(c, name, None)
        if isinstance(v, Anim):
            setattr(c, name, _Later(v, clock))
        elif isinstance(v, Colours):
            setattr(c, name, _LaterColours(v, clock))
        elif isinstance(v, Outline):
            setattr(c, name, Outline(lambda t, v=v: v.at(clock(t))))
        elif isinstance(v, Element):
            setattr(c, name, retimed(v, clock, suffix))
        elif name == "children":
            setattr(c, name, [retimed(k, clock, suffix) for k in v])
        elif name == "effects":
            setattr(c, name, [Effect(lambda b, s, t, x=x: x.make(b, s, clock(t)), x.reach) for x in v])
    if (go := getattr(e, "go", None)) is not None:                             # the tiles of a picture that is deformed
        c.go = lambda t: go(clock(t))
    if hasattr(e, "clock"):                                                    # the picture of a lit place, and what else asks for the time by itself
        c.clock = lambda t, own=e.clock: own(clock(t)) if own else clock(t)
        if hasattr(e, "_drawn"):
            c._drawn = {}                                                      # what it has drawn belongs to its own time
    c._area = None
    return c


def delayed(e: Element, delay: float, suffix: str = "_late") -> Element:
    """A copy of an element, with all that it contains, that does everything `delay` seconds later. For crowds, trails and choruses."""
    return retimed(e, lambda t: t - delay, suffix)


def stepped(e: Element, fps: float = 12, suffix: str = "_step") -> Element:
    """The same movement in fewer drawings per second, each one held: 12 is a cartoon "on twos", 8 is paper moved by hand, 4 is a slide show."""
    return retimed(e, lambda t: math.floor(t * fps + 1e-6) / fps, suffix)


def echo(e: Element, n: int = 4, delay: float = 0.05, fade: float = 0.55, tint: str | None = None) -> Group:
    """The element with `n` ghosts that arrive later and paler, behind it: speed, insistence, a hangover. `tint` paints the ghosts of one colour."""
    ghosts: list[Element] = []
    for k in range(n, 0, -1):
        g: Element = delayed(e, delay * k, f"_e{k}")
        if tint:
            g = Shader(f"{e.id}_t{k}", [g], grade(tint=tint, mix=1.0))
        ghosts.append(Group(f"{e.id}_g{k}", children=[g], opacity=0.8 * fade**k))
    return Group(f"{e.id}_echo", children=[*ghosts, e])


def zoom_blur(id: str, children: Sequence[Element], amount: Any, n: int = 9, **kw: Any) -> _Zoom:
    """The rush of a camera that goes in: the drawing leaves its trail towards the edges, away from (0, 0) of this group. amount: 0.15 = the trail is 15 % of the distance to the centre."""
    return _Zoom(id, children, amount, n, **kw)


class _Zoom(Group):
    def __init__(self, id: str, children: Sequence[Element], amount: Any, n: int, **kw: Any) -> None:
        super().__init__(id, children=list(children), **kw)
        self.amount, self.n = amount, n

    def vary(self, t: float) -> dict[str, str]:
        a = max(0.0, _at(self.amount, t))
        on = "inline" if a > 0.002 else "none"
        return {k: v for i in range(1, self.n) for k, v in ((f"_z{i}|transform", f"scale({1 + a * i / (self.n - 1):.4f})"), (f"_z{i}|display", on))}

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        name, now = f"{prefix}{self.id}", self.vary(t)
        # each copy weighs the same in the sum: opacities 1, 1/2, 1/3...
        copies = "".join(f'<use id="{name}_z{i}" href="#{name}_all" transform="{now[f"_z{i}|transform"]}" display="{now[f"_z{i}|display"]}" opacity="{_n(1 / (i + 1))}"/>' for i in range(1, self.n))
        return f'<g id="{name}_all">{super()._shape(t, prefix)}</g>{copies}'


# ----------------------------------------------------------------------------- light over the whole frame, without filters
def vignette(id: str, w: float = 1080, h: float = 1920, color: str = "#05060f", strength: float = 0.55) -> Rect:
    """The corners fall into the dark and the eye goes to the centre."""
    return Rect(id, x=w / 2, y=h / 2, w=w, h=h, fill=Gradient(((0, color, 0.0), (0.62, color, 0.0), (1, color, strength)), radial=True)).scale(1.42)


def leak(id: str, w: float = 1080, h: float = 1920, color: str = "#ff7a3c", at: float = 0.0, dur: float = 1.2, strength: float = 0.8, seed: int = 1) -> Blend:
    """Light that enters through the side of a camera and goes: warm transitions, memories."""
    side = 1 if seed % 2 else -1
    x = Anim([Key(0, w * (0.5 + side * 1.1)), Key(max(at, 0.001), w * (0.5 + side * 1.1)), Key(at + dur, w * (0.5 - side * 1.1), "sine_in_out")])
    on = Anim([Key(0, 0), Key(max(at, 0.001), 0), Key(at + dur / 2, strength, "sine_in_out"), Key(at + dur, 0, "sine_in_out")])
    spot = lambda k, c, r, y: Rect(f"{id}_{k}", x=x, y=y, w=r * 2, h=r * 3, rotation=18 * side, fill=Gradient(((0, c, 1.0), (0.45, c, 0.5), (1, c, 0.0)), radial=True), opacity=on)
    return Blend(id, [spot(0, color, w * 0.7, h * 0.35), spot(1, "#ffd9a0", w * 0.35, h * 0.55), spot(2, "#ff3c6a", w * 0.5, h * 0.8)], "screen")


__all__ = ["Blend", "Effect", "Matte", "Shader", "Shine", "bloom", "chroma", "contour", "delayed", "dissolve", "duotone", "echo", "extrude", "film", "flicker", "focus", "glitch", "glow", "goo", "grade", "heat", "leak", "motion_blur", "neon", "outline", "posterize", "relief", "retimed", "scanlines", "shadow", "stepped", "vhs", "vignette", "water", "zoom_blur"]
