"""The set of a Japanese news programme. Own design: the programme is only called "news"."""

from __future__ import annotations

import math

from vectorframes.colour import mix, shadow
from vectorframes.place_rooms import square_tiles
from vectorframes.places import Glow, Light, Place

CREAM, CORAL, TEAL, BUTTER, INDIGO, INK, WHITE = "#fbf0d8", "#e0705a", "#6fb3a6", "#efc46c", "#4a679f", "#4b4a63", "#f3f1ec"
FLATS = ("#c9d0d6", "#dccbbb", "#b9c6d3", "#d9c3b4", "#cfc6d6")


def news_set(light: str | Light = "morning") -> Place:
    p = Place(light, horizon=850, eye=1.5, turn=0, lens=0.92, focus=(0, 1.3, 3.8), seed=101, window="left", awake=0.72)
    p.spots = {"anchor": (0.0, 3.95, 0.24), "left anchor": (-0.62, 3.95, 0.24), "right anchor": (0.62, 3.95, 0.24), "floor": (-1.05, 2.75), "screen": (1.0, 4.6)}
    r = p.r
    a, b, d, h = -2.9, 2.9, 5.9, 3.5
    navy, wood = "#5f78a8", "#c9986c"

    # the city behind the great window, as it is at that hour
    p.add((p.lay(-60, d + 2, 60, 120, -14), "#b9c4c4"), casts=False, takes=False, far=0.3)
    p.tower(-13, 60, 40, 13, y=-14)
    for i in range(17):
        z = 26 + (i * 7 % 5) * 6
        p.building(-15 + i * 1.95 + r.uniform(-0.4, 0.4), z, r.uniform(2.6, 4.2), 13.0 + r.uniform(0, 7.5) + (z - 26) * 0.12, 3, FLATS[i % 5], 9, 3, awake=0.6, sides=False, casts=False, far=0.12 + (z - 26) * 0.008, y=-14)
    for i in range(9):
        p.crown(-12 + i * 3, -7.5, 22, 4.4, 3.0, ("#6b9b80", "#8db878", "#b6cf80"), i + 2, lumps=6, takes=False, casts=False)

    # the room: a floor that shines, in rings, and the frame of the window
    disc = lambda q, n=40: [(math.cos(math.tau * k / n) * q, 0.0, 3.7 + math.sin(math.tau * k / n) * q) for k in range(n)]
    floor = [(p.lay(a, -1.4, b, d), "#a9b3c6"), *square_tiles(p, a, b, 0.4, d, 0.6, ("#a9b3c6", "#9da8be")), (disc(2.5), "#dfd8cb"), (disc(2.38), "#8fa0c0"), (disc(1.9), "#dfd8cb"), (disc(1.84), "#e9e2d3")]
    win = (-2.35, 0.95, 2.35, 2.75)
    p.room(a, b, d, h, floor, navy, "#4f5c80", left=[(1.7, 0.9, 3.5, 2.5)], back=[win], side="#566e9d", marks=[(p.front(a, 0, b, 0.95, d), wood), *((p.front(a + i * 0.16, 0, a + i * 0.16 + 0.02, 0.95, d), shadow(wood, 0.35)) for i in range(37)), (p.front(a, 2.86, b, 2.92, d), Glow("#ffe0a8"))])
    p.sash(0, d - 0.06, 4.7, 1.8, 4, 1, CREAM, 0.07, 0.1, y=0.95)
    p.pane(a + 0.02, 2.6, 1.8, 1.6, 2, 1, CREAM, 0.06, False, y=0.9, turn=-90)
    # columns of light, and the name of the programme over the window
    for x in (-2.62, 2.62):
        p.box(x - 0.17, 0, d - 0.35, 0.34, h, 0.3, CREAM, side="#e3d6bd", marks=[(p.front(x - 0.05, 0.25, x + 0.05, h - 0.25, d - 0.35), Glow("#ffd9a0"))])
    p.sign(0, d - 0.3, 2.3, 0.5, "NEWS", CORAL, CREAM, 0.14, y=2.88, border=CREAM)
    # at the sides: a screen with the map, another with the weather, plants
    with p.at(2.02, 4.35, turn=26):
        p.box(-0.78, 0.0, 0.12, 0.1, 1.0, 0.1, INK)
        p.box(0.66, 0.0, 0.12, 0.1, 1.0, 0.1, INK)
        p.box(-0.88, 0.82, 0, 1.76, 1.12, 0.1, INK, marks=[(p.front(-0.83, 0.87, 0.83, 1.89, 0), Glow("#8fc6dc")), *islands(p, 0, 1.3), (p.front(-0.83, 1.7, -0.1, 1.89, 0), Glow(CORAL)), *p.write("天気予報", -0.465, 1.74, 0, 0.12, Glow(CREAM), wide=0.62)])
    p.plant(-2.05, 5.0, 1.05, 0.36, CREAM)
    # the desk with its papers, a cup, a small screen
    p.news_desk(0, 3.05, 2.7)
    for x, t in ((-0.55, 4), (0.42, -5)):
        with p.at(x, 3.25, turn=t, y=0.985):
            p.add((p.lay(-0.15, 0, 0.15, 0.2, 0.002), "#fffdf6"), marks=[(p.lay(-0.11, 0.035 + k * 0.04, 0.05 + 0.02 * (k % 3), 0.045 + k * 0.04, 0.002), "#9aa3b8") for k in range(4)], casts=False)
    p.cup(-0.93, 3.42, CORAL, 0.045, 0.09, y=0.98)
    p.vase(0.98, 3.42, 0.2, TEAL, BUTTER, y=0.98)
    # over everything: the beams with their lights; in front, a camera that films
    p.truss(0, 2.7, 5.6, y=2.95)
    p.truss(0, 4.3, 5.6, y=3.1)
    for x, aim in ((-1.15, 1.2), (-0.4, 0.5), (0.4, -0.5), (1.15, -1.2)):
        p.spotlight(x, 2.7, aim, y=2.95)
    for x, aim in ((-1.75, 0.8), (1.75, -0.8)):
        p.spotlight(x, 4.3, aim, y=3.1)
    p.studio_camera(-1.02, 2.15, 1.28, turn=-14)
    p.lamp(-0.5, 2.5, 2.3, "#fff0d4", reach=4.4, power=0.85, aim=(0.1, -0.7, 0.7), always=True)
    p.lamp(0.8, 2.5, 2.4, "#fff0d4", reach=4.2, power=0.6, aim=(-0.1, -0.7, 0.7), shadows=False, always=True)
    p.lamp(0, 2.7, 5.2, "#ffdba8", reach=3.0, power=0.7, aim=(0, -0.6, 0.6), shadows=False)
    p.clouds = [([(300, 420, 60), (390, 380, 80), (490, 430, 62)], 470), ([(720, 500, 46), (790, 470, 60), (870, 506, 46)], 535)]
    return p


def islands(p: Place, x: float, y: float) -> list:
    """Marks: the weather over some invented islands, with a sun and two drops."""
    g = lambda c: Glow(c)
    land = [((-0.62, -0.3), (-0.4, -0.34), (-0.18, -0.16), (0.02, -0.12), (0.2, 0.06), (0.3, 0.26), (0.22, 0.3), (0.06, 0.12), (-0.16, 0.0), (-0.44, -0.14), (-0.62, -0.18)), ((0.34, 0.3), (0.52, 0.24), (0.62, 0.36), (0.48, 0.5), (0.34, 0.42)), ((-0.7, -0.36), (-0.6, -0.4), (-0.56, -0.28), (-0.68, -0.24))]
    out = [([(x + u, y + v, 0) for u, v in q], g("#a9d39a")) for q in land]
    ring = lambda cx, cy, q, n=18: [(x + cx + math.cos(math.tau * k / n) * q, y + cy + math.sin(math.tau * k / n) * q, 0) for k in range(n)]
    out += [(ring(-0.3, 0.12, 0.1), g(BUTTER)), (ring(0.42, -0.1, 0.075), g(WHITE)), (ring(0.53, -0.08, 0.095), g(WHITE)), (ring(0.63, -0.11, 0.07), g(WHITE)), (p.front(x + 0.36, y - 0.18, x + 0.69, y - 0.1, 0), g(WHITE))]
    return out + [([(x + u, y - 0.23, 0), (x + u + 0.03, y - 0.23, 0), (x + u + 0.005, y - 0.32, 0), (x + u - 0.025, y - 0.32, 0)], g(mix(INDIGO, "#ffffff", 0.2))) for u in (0.42, 0.52, 0.62)]
