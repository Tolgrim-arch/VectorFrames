"""Look of sky-good: art.md as code."""

import random

from vectorframes import Ellipse, Gradient, Group, Path, Rect, keys

PALETTE = {"void": "#0b1322", "lit": "#f3ebdd", "scattered": "#3f7fbf", "direct": "#e0603a", "ink": "#1d2a3a"}
CAPTIONS = "clean"
CAPTION_OPTIONS = {"family": "Caladea", "weight": 400, "size": 58, "y": 1500, "plate": "#f3ebdd", "plate_opacity": 1.0, "color": "#1d2a3a", "active": "#1d2a3a"}
TEXT_STYLE = {}
HORIZON = 1290


def void(id="void"):
    return Rect(id, x=540, y=960, w=3240, h=1920, fill=PALETTE["void"])


def stars(id="stars", opacity=1.0):
    rng = random.Random(4)
    return Group(id, opacity=opacity, children=[Ellipse(f"{id}{i}", x=rng.uniform(0, 1080), y=rng.uniform(0, 1150), rx=rng.choice((1.5, 2, 3.5)),
                                                       fill=PALETTE["lit"], opacity=rng.uniform(0.4, 1)) for i in range(90)])


def air(id="air", opacity=1.0, top="#2f6cae", low="#a9cbe0"):
    return Rect(id, x=540, y=HORIZON / 2, w=3240, h=HORIZON, fill=Gradient((top, low), angle=90), opacity=opacity)


def sun(id="sun", x=850, y=300, r=62, color="#fffaf0", halo=0.0):
    out = Group(id, x=x, y=y)
    out.add(Ellipse(f"{id}_halo", rx=r * 5, opacity=halo, fill=Gradient(((0, color, 0.8), (1, color, 0)), radial=True)))
    return out.add(Ellipse(f"{id}_disc", rx=r, fill=color))


def plain(id="plain", soft=0.0, color=None, shadow=None):
    ground = Rect(f"{id}_g", x=540, y=HORIZON, w=3240, h=900, anchor="top_left", fill=color or PALETTE["lit"])
    ground.x = -1080
    sh = "M250 1296L330 1290L70 1410L-60 1440Z"
    crown = "M290 1290C286 1200 280 1130 292 1060C210 1075 120 1010 150 930C100 850 190 760 270 780C300 690 430 690 450 780C540 780 570 880 510 940C530 1020 420 1080 330 1060C322 1130 322 1210 334 1290Z"
    return Group(id, children=[ground, Path(f"{id}_sh", d=sh, fill=shadow or PALETTE["ink"], opacity=0.85 - 0.5 * soft, blur=14 * soft), Path(f"{id}_tree", d=crown, fill=PALETTE["ink"])])


def ray(id, d, color, t0=0.0, dur=0.5, width=7, opacity=1.0):
    return Path(id, d=d, fill=None, stroke=color, stroke_width=width, draw=keys((t0, 0), (t0 + dur, 1, "linear")), opacity=opacity)


def molecules(id="mol", n=70, seed=9):
    rng = random.Random(seed)
    return Group(id, children=[Ellipse(f"{id}{i}", x=rng.uniform(-60, 1140), y=rng.uniform(-40, 1400), rx=rng.uniform(4, 9), fill="#ffffff", opacity=0.55) for i in range(n)])


def bounces(seed, start=(1000, 60), steps=9, step=260):
    """A path of straight stretches that turns at each molecule."""
    rng = random.Random(seed)
    x, y = start
    d = f"M{x} {y}"
    for _ in range(steps):
        x = min(1150, max(-70, x + rng.uniform(-step, step * 0.7)))
        y = min(1420, max(-80, y + rng.uniform(-step * 0.5, step * 1.1)))
        d += f"L{x:.0f} {y:.0f}"
    return d


def _noon():
    return [void(), stars(), sun(), plain()]


def _inside():
    return [Rect("bg", x=540, y=960, w=3240, h=1920, fill=Gradient(("#dfeaf0", "#a9cbe0"), angle=90)), molecules(),
            *[ray(f"b{i}", bounces(i), PALETTE["scattered"], -1, width=6) for i in range(7)], ray("red", "M1000 60L120 1560", PALETTE["direct"], -1, width=12)]


def _dusk():
    return [air(top="#51688c", low="#efb48a"), sun(x=760, y=1180, r=190, color=PALETTE["direct"], halo=0.35), plain(soft=0.9, color="#6d5560", shadow="#2b2433")]


STYLEFRAMES = {"noon without air": _noon, "inside the air": _inside, "sunset": _dusk}
