"""Technique A of the study: the same shop as a plain 2D front, without perspective or sun. Every shadow is placed by hand, so it is right only for this arrangement."""

from __future__ import annotations

import shop
from shop import DARK, XL, XR, H, W, Z, build, girl, painted, sky
from sunlight import VEIL, VEILED, edge

from vectorframes.elements import Element, Ellipse, Group, Path
from vectorframes.shaders import Blend, Shader
from vectorframes.space import Space

M = 168


class Front(Space):
    def point(self, x: float, y: float, z: float) -> tuple[float, float]:
        up = y if y < 5.3 else 5.3 + (y - 5.3) * 0.5
        return 1000 + M * x, 1440 - M * up + (Z - z) * 78 * (0 if z > 7.3 or y > 1.9 else 1)

    def outline(self, pts) -> str:
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (self.point(*q) for q in pts)) + "Z"


def shades(id: str, shapes: list[Element]) -> list[Element]:
    return [Blend(id, [Shader(f"{id}_e", shapes, edge(12), area=(-40, -40, W + 80, H + 80))], "multiply")]


def picture(shadow: bool = True) -> tuple[Group, Element]:
    real, shop.space = shop.space, lambda: Front(W, H)
    try:
        p = build()
    finally:
        shop.space = real
    at = p.space.outline
    p.sheets = [s for s in p.sheets if not (s.body[0][1] == DARK and not s.takes) and not all(q[0] > -0.4 and q[1] > 1.2 and 6.2 < q[2] < 6.6 for q in s.body[0][0])]
    cut = next(i for i, s in enumerate(p.sheets) if s.body[0][0][0][2] == Z - 0.75 or s.body[0][0][0][2] == Z - 0.75 + 0.75 and s.body[0][0][0][1] == 3.26)
    wall = lambda pts: at([(x, y, Z) for x, y in pts])
    hand = [[(XL, 5.3), (XR, 5.3), (XR, 4.82), (XL, 4.82)], [(-4.6, 3.3), (-2.9, 3.3), (-2.9, 2.9), (-4.6, 2.9)], [(-2.35, 3.0), (-1.0, 3.0), (-1.0, 3.62), (-2.35, 3.62)], [(XL, 2.5), (XR, 2.5), (XR, 1.72), (XL, 1.72)],
            [(XL, 0), (XL, 2.6), (-3.9, 2.6), (-3.1, 1.3), (-3.1, 0)]]
    things = p.sheets[cut:]
    p.sheets = p.sheets[:cut]
    a = p.elements("a", shadows=False)
    p.sheets = things
    b = p.elements("b", shadows=False)
    tone = [Path(f"h{i}", d=wall(q), fill="#000") for i, q in enumerate(hand)]
    veil = Group("hv", children=[Path(f"hv{i}", d=wall(q), fill=VEIL) for i, q in enumerate(hand)], opacity=VEILED)
    x, y = 560, 1610
    floor = shades("fl", [Ellipse("fl0", x=x + 26, y=y - 2, rx=105, ry=17, fill="#000")]) if shadow else []
    g = girl()
    g.x, g.y, g.size = x, y, 440 / 660
    return painted(*sky(), *a, *shades("wall", tone), veil, *b, *floor), g.element(1)
