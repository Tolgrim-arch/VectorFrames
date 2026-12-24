"""Handmade finishes for chosen drawings: ragged edges, brush marks and grain that stick to the object and move with it.

    hero = Group("hero", children=[...], finish="gouache")          # the whole figure is painted with one brush
    title = Rect("card", w=500, h=300, fill=RED, finish=Finish("cutout", edge=9))
    ghost = Group("g", children=[tree("oak")], finish="handmade")    # it trembles: redrawn 3 times per second

Put it on the thing that deserves it, not on the whole frame: next to clean shapes it reads as material. It is a real SVG filter, so it is
the same in the video, in the browser and in an exported SVG. Sizes are in the units of the element: if it is scaled, the finish is too.
"""

from __future__ import annotations

import math
from typing import Any

# edge: px that the outline wanders. scale: px between one bump and the next. bristle: how much finer the bumps are along vertical sides, as a dry
# brush leaves them. grain: strength of the fine speckle. wash: strength of the large uneven patches of paint. boil: redraws per second, 0 = still.
# speck: px between one grain and the next.
FINISHES: dict[str, dict[str, float]] = {
    "gouache": {"edge": 3.0, "scale": 15, "bristle": 2.6, "grain": 0.34, "wash": 0.5, "boil": 0, "speck": 1.82},
    "felt": {"edge": 0, "scale": 13, "bristle": 1.0, "grain": 0.15, "wash": 0.26, "boil": 0, "speck": 1.82},        # soft paper, clean edge: under 1 px of wander only nicks it
    "cutout": {"edge": 7, "scale": 46, "bristle": 1.0, "grain": 0.22, "wash": 0.12, "boil": 0, "speck": 1.82},
    "chalk": {"edge": 4, "scale": 6, "bristle": 1.0, "grain": 1.0, "wash": 0.3, "boil": 0, "speck": 1.82},
    "soft_chalk": {"edge": 1.3, "scale": 5, "bristle": 1.0, "grain": 0.42, "wash": 0.18, "boil": 0, "speck": 1.82},     # a fine stick on smooth paper: seen up close, not a texture from afar
    "crayon": {"edge": 1.7, "scale": 4.3, "bristle": 1.0, "grain": 0.6, "wash": 0.2, "boil": 0, "speck": 2.3},     # small wax crayon for whole places: the outline trembles, never waves
    "handmade": {"edge": 4, "scale": 13, "bristle": 1.0, "grain": 0.5, "wash": 0.0, "boil": 3, "speck": 1.82},   # the author's favourite preset of VectorAI-Tools
}
VARIANTS = 6                                                                   # drawings that take turns when it boils


class Finish:
    def __init__(self, kind: str = "gouache", *, seed: int = 1, **changes: float) -> None:
        if kind not in FINISHES:
            raise ValueError(f"no finish {kind!r}: use {', '.join(FINISHES)}")
        if unknown := set(changes) - set(FINISHES[kind]):
            raise ValueError(f"a finish has no {', '.join(sorted(unknown))}: use {', '.join(FINISHES[kind])}, seed")
        self.kind, self.seed = kind, int(seed)
        self.v = {**FINISHES[kind], **changes}
        if min(self.v["scale"], self.v["speck"]) <= 0 or min(self.v.values()) < 0:
            raise ValueError("the values of a finish are positive, and `scale` and `speck` are above 0")

    @property
    def boils(self) -> bool:
        return self.v["boil"] > 0

    def seed_at(self, t: float) -> int:
        return self.seed + (math.floor(max(0.0, t) * self.v["boil"] + 1e-6) % VARIANTS if self.boils else 0)

    def svg(self, id: str, t: float, box: tuple[float, float, float, float] | None = None) -> str:
        """box: x, y, w, h in the units of the element, for shapes with no height or width of their own (lines)."""
        v, s = self.v, self.seed_at(t)
        # sizes that are never whole pixels: with those, resvg (every preview) rounds the two maps differently and shears the drawing
        area = 'filterUnits="userSpaceOnUse" x="{:.1f}" y="{:.1f}" width="{:.1f}37" height="{:.1f}37"'.format(*box) if box else 'x="-20%" y="-20%" width="140%" height="140%"'
        noise = lambda k, fx, fy, n: f'<feTurbulence type="fractalNoise" baseFrequency="{fx:.4f} {fy:.4f}" numOctaves="{n}" seed="{s + 50 * k}" result="n{k}"/>'
        f = 1 / v["scale"]
        # noise stays near its middle: the factor turns `edge` into real pixels of wander
        # and it is made opaque, because browsers multiply by its alpha and would push the whole drawing up and to the left
        opaque = '<feColorMatrix in="n0" type="matrix" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 0 1" result="m0"/>'
        out = [noise(0, f, f * v["bristle"], 2), opaque, f'<feDisplacementMap in="SourceGraphic" in2="m0" scale="{v["edge"] * 2.2:.2f}" xChannelSelector="R" yChannelSelector="G" result="a"/>']
        if not v["edge"]:
            out = ['<feOffset in="SourceGraphic" dx="0" dy="0" result="a"/>']
        last = "a"

        def speckle(k: int, fx: float, fy: float, dark: float, light: float, slope: float) -> None:
            """Dark and light marks from one noise, only inside the drawing."""
            nonlocal last
            out.append(noise(k, fx, fy, 2))
            for name, rgb, sign, power in (("d", "0.1 0.06 0.16", 1, dark), ("l", "1 0.97 0.88", -1, light)):
                r, g, b = rgb.split()
                a, c = sign * slope * power, (0.5 if sign < 0 else -0.5) * slope * power
                # `in` cuts the marks with the outline, `over` lays them on the drawing
                out.append(f'<feColorMatrix in="n{k}" type="matrix" values="0 0 0 0 {r} 0 0 0 0 {g} 0 0 0 0 {b} {a:.3f} 0 0 0 {c:.3f}" result="{name}{k}"/><feComposite in="{name}{k}" in2="a" operator="in" result="{name}{k}c"/>'
                           f'<feComposite in="{name}{k}c" in2="{last}" operator="over" result="{name}{k}o"/>')
                last = f"{name}{k}o"

        if v["wash"] > 0:
            speckle(1, 0.009, 0.013, v["wash"] * 0.45, v["wash"] * 0.6, 1.0)
        if v["grain"] > 0:
            speckle(2, 1 / v["speck"], 1 / v["speck"], v["grain"] * 0.5, v["grain"] * 0.55, 1.0)
        return f'<filter id="{id}" {area} color-interpolation-filters="sRGB">{"".join(out)}</filter>'


def as_finish(value: Any) -> Finish | None:
    return Finish(value) if isinstance(value, str) else value
