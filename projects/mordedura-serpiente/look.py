"""The style vector-irasutoya as code: art.md and every scene of this video use these pieces. Read it first: python -m vectorframes styles vector-irasutoya
Add the people, objects and places of this story below, and the frames in STYLEFRAMES. Colours can change; keep them clear and friendly."""

import math

from vectorframes import Ellipse, Group, Path, Rect, Text
from vectorframes.irasuto import Irasuto, reach  # noqa: F401 (reach: a pose that puts a hand on a point)
from vectorframes.irasuto_birds import Bird
from vectorframes.irasuto_cast import saved
from vectorframes.irasuto_drinks import burst, can, ice, soap, vending, vending_at  # noqa: F401 (a drink, its machine, bubbles and ice)
from vectorframes.irasuto_pets import Pet
from vectorframes.irasuto_props import (  # noqa: F401 (the box of pieces: use what the story needs)
    FONT,
    bag,
    ball,
    barn,
    bench,
    bill,
    bone,
    book,
    bowl,
    branch,
    bubble,
    bug,
    building,
    bulb,
    carrot,
    chair,
    clock,
    cloud,
    coin,
    console,
    cup,
    desk,
    egg,
    envelope,
    fence,
    field,
    fire,
    flag,
    flower,
    folder,
    gamepad,
    hay,
    laptop,
    lock,
    magnifier,
    mic,
    monitor,
    parcel,
    pen,
    petals,
    phone,
    plant,
    pond,
    room,
    server,
    sheet,
    sparkles,
    stage,
    sun,
    title,
    town,
    tree,
    trophy,
    yarn,
)
from vectorframes.irasuto_snake import Snake
from vectorframes.pulse.film import Beat

W, H, FLOOR = 1080, 1920, 1500            # FLOOR: where people stand, above the captions
PALETTE = {"pink": "#e8808a", "sky": "#6fa8d6", "leaf": "#7fb77e", "sun": "#f0b95a", "lilac": "#a78bc4", "navy": "#46525c", "cream": "#fdf3dd", "blush": "#fdeef0", "ice": "#e6f3fb", "ink": "#4a4048"}
INK = PALETTE["ink"]

CAPTIONS = "clean"
CAPTION_OPTIONS = {"y": 1590, "size": 66, "weight": 800, "family": FONT, "color": INK, "active": "#d9405a", "plate": "#ffffff", "plate_opacity": 0.94}
TEXT_STYLE = {"size": 92, "weight": 800, "color": INK, "y": 330, "family": FONT}


def person(id, x, y=FLOOR, size=1.5, **who):
    """who: hair, top, top_color, extras, age, kind="cat"... Say them once, here, and the same person returns in every scene. Then .feel, .pose, .gaze, .talk, .walk and .element(seconds)."""
    return Irasuto(id, x=x, y=y, size=size, **who)


def cast(name, x, y=FLOOR, size=1.5, **changes):
    """A saved character, always the same: cast("Makima", 540). Then as a person: .feel, .pose, .walk and .element(seconds)."""
    return saved(name, x=x, y=y, size=size, **changes)


def pet(id, breed="shiba", x=W / 2, y=FLOOR, size=1.5, **what):
    """An animal on four legs: a breed of irasuto_pets.BREEDS. Then .feel, .walk, .sit, .lie, .jump, .wag... and .element(seconds). With the same size as a person it has its real scale."""
    return Pet(id, breed, x=x, y=y, size=size, **what)


def bird(id, breed="pigeon", x=W / 2, y=FLOOR, size=3.0, **what):
    """A bird: a breed of irasuto_birds.BIRDS. Then .feel, .walk, .fly, .glide, .swim, .peck, .call... and .element(seconds). With the same size as a person it has its real scale, and a pigeon is small."""
    return Bird(id, breed, x=x, y=y, size=size, **what)


def snake(id, x=W / 2, y=FLOOR, size=1.4, **what):
    """A snake in its rings, or way="slither". coat: lancehead, green, rattle, grey. Then .strike(at, to=(x, y)), .feel... and .element(seconds)."""
    return Snake(id, x, y, size, **what)


def page(id="page", color="#ffffff"):
    """The plain page on which this kind of drawing usually lives."""
    return Rect(id, x=W / 2, y=H / 2, w=W, h=H, fill=color)


# ----------------------------------------------------------------------------- this story
CAST = {
    "hiker": {"skin": "#fcc99c", "hair_color": "#5a3a24", "hair": "short", "top": "tee", "top_color": "#f0a04b", "bottom": "shorts", "bottom_color": "#5b7f63", "shoe_color": "#7a4a34", "accent": "#3f8f86", "extras": ("cap", "backpack")},
    "patient": {"skin": "#fcc99c", "hair_color": "#5a3a24", "hair": "short", "top": "tee", "top_color": "#f0a04b", "bottom": "shorts", "bottom_color": "#5b7f63", "shoe_color": "#7a4a34"},
    "doctor": {"skin": "#dc9a5f", "hair_color": "#231a1d", "hair": "bun", "woman": True, "top": "coat", "top_color": "#ffffff", "shirt_color": "#8fd0c4", "bottom": "trousers", "bottom_color": "#5a7f9c", "extras": ("glasses",)},
}


def who(name, id, x=0, y=FLOOR, size=1.4, **kw):
    """Somebody of this story, always the same."""
    return person(id, x, y, size, **{**CAST[name], **kw})


def drip(id, drops, k=1.0, tall=900, medicine="#a4ecff", **kw):
    """The stand with its bag of medicine. drops: seconds on which a drop falls. (x, y) is the floor under it; the tube starts at `drip_end(...)`."""
    steel, dark = "#b8c4cc", "#8a98a4"
    beat = Beat(lambda t: 1 + 0.05 * math.exp(-min((t - d for d in drops if t >= d - 1e-6), default=9) / 0.1))
    fall = lambda t: min(((t - d + 0.3) / 0.3 for d in drops if d - 0.3 <= t <= d), default=-1)
    return Group(id, children=[
        Path(f"{id}_pole", d=f"M0 0V{-tall}M-70 {-tall + 26}V{-tall}H70V{-tall + 26}", fill=None, stroke=steel, stroke_width=16),
        Path(f"{id}_foot", d="M-90 0Q0 -44 90 0", fill=None, stroke=dark, stroke_width=18),
        Group(f"{id}_bag", x=-62, y=-tall + 30, scale_x=beat, children=[
            Rect(f"{id}_b0", x=0, y=108, w=136, h=200, r=26, fill="#eef9ff", stroke="#9fc4d6", stroke_width=6), Path(f"{id}_b1", d="M-58 70Q-20 56 0 70T58 70V176Q58 198 36 198H-36Q-58 198 -58 176Z", fill=medicine),
            Rect(f"{id}_b2", x=0, y=122, w=78, h=54, r=8, fill="#ffffff"), Path(f"{id}_b3", d="M0 104V140M-18 122H18", fill=None, stroke="#e2453c", stroke_width=12)]),
        Rect(f"{id}_ch", x=-62, y=-tall + 274, w=40, h=74, r=14, fill="#f4fcff", stroke="#9fc4d6", stroke_width=5),
        Ellipse(f"{id}_dp", x=-62, y=Beat(lambda t: -tall + 250 + 46 * max(0.0, fall(t)) ** 2), rx=9, ry=12, fill="#2b9fdc", opacity=Beat(lambda t: float(fall(t) >= 0))),
    ], scale_x=k, scale_y=k, **kw)


def card(id, x, y, at, kind, w=270):
    """One thing that must not be done, crossed out at `at` seconds."""
    skin, line = "#fcc99c", "#e9a36c"
    inside = {
        "tie": [Path(f"{id}_l", d="M-34 -96V92H34V-96Z", fill=skin, stroke=line, stroke_width=5), Rect(f"{id}_b", x=0, y=-14, w=88, h=30, r=8, fill="#9b5a34"), Rect(f"{id}_k", x=4, y=-14, w=30, h=40, r=6, fill=None, stroke="#f2c14e", stroke_width=8), Path(f"{id}_e", d="M44 -22L92 -44L96 -18L46 -4Z", fill="#9b5a34")],
        "cut": [Path(f"{id}_h", d="M-78 74L4 -8L24 12L-58 94Z", fill="#5b7fa6"), Path(f"{id}_s", d="M4 -8L70 -84Q92 -52 62 -22L24 12Z", fill="#dfe8ee", stroke="#9fb0bc", stroke_width=5)],
        "suck": [Path(f"{id}_a", d="M-88 -8Q-46 -58 -18 -36Q0 -24 18 -36Q46 -58 88 -8Q46 52 0 52Q-46 52 -88 -8Z", fill="#e8606a"), Ellipse(f"{id}_o", x=0, y=2, rx=40, ry=24, fill="#6a1c30"), Path(f"{id}_d", d="M0 66C16 88 18 96 0 104C-18 96 -16 88 0 66Z", fill="#7cc46a")],
    }[kind]
    born = at - 0.25                                                          # first it is seen, then it is crossed out
    ring_ = lambda q: 1 + 0.14 * math.exp(-q / 0.08) * math.cos(26 * q)
    grow = Beat(lambda t: 0 if t < born - 0.1 else min(1.0, (t - born + 0.1) / 0.1) * ring_(max(0.0, t - born)))
    late = Beat(lambda t: 1.7 - 0.7 * min(1.0, max(0.0, (t - at + 0.08) / 0.08)))
    no = Group(f"{id}_no", y=-22, opacity=Beat(lambda t: float(t >= at - 0.08)), scale_x=late, scale_y=late, children=[Ellipse(f"{id}_nr", rx=104, fill=None, stroke="#e2352c", stroke_width=20), Path(f"{id}_nx", d="M-72 -72L72 72", fill=None, stroke="#e2352c", stroke_width=20)])
    name = {"tie": "ATAR", "cut": "CORTAR", "suck": "CHUPAR"}[kind]
    return Group(id, x=x, y=y, scale_x=grow, scale_y=grow, children=[Rect(f"{id}_p", y=16, w=w, h=w + 40, r=44, fill="#ffffff", stroke="#4a4048", stroke_width=8), Group(f"{id}_i", y=-22, scale_x=0.9, scale_y=0.9, children=inside), no, Text(f"{id}_t", text=name, y=130, size=46, weight=800, family=FONT, fill="#4a4048")])


STYLEFRAMES = {}      # "name": function returning a list of elements (the first one covers the background). Draw 2 to 4 of this story
