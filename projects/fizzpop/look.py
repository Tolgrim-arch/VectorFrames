"""The style vector-irasutoya as code: art.md and every scene of this video use these pieces. Read it first: python -m vectorframes styles vector-irasutoya
Add the people, objects and places of this story below, and the frames in STYLEFRAMES. Colours can change; keep them clear and friendly."""

from vectorframes import Rect
from vectorframes.irasuto import Irasuto, reach  # noqa: F401 (reach: a pose that puts a hand on a point)
from vectorframes.irasuto_birds import Bird
from vectorframes.irasuto_cast import saved
from vectorframes.irasuto_drinks import burst, can, ice, soap, vending, vending_at  # noqa: F401 (a drink, its machine, bubbles and ice)
from vectorframes.irasuto_pets import Pet
from vectorframes.irasuto_props import (  # noqa: F401 (the box of pieces: use what the story needs)
    FONT,
    ball,
    barn,
    bench,
    bill,
    bone,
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
    flower,
    folder,
    gamepad,
    hay,
    laptop,
    lock,
    magnifier,
    monitor,
    parcel,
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


def page(id="page", color="#ffffff"):
    """The plain page on which this kind of drawing usually lives."""
    return Rect(id, x=W / 2, y=H / 2, w=W, h=H, fill=color)


STYLEFRAMES = {}      # the plan is beats.md and its images are the boards


# ----------------------------------------------------------------------------- this video: heat is orange and pushes down, FizzPop is mint and pushes up
from vectorframes import Group

MINT, PALE, ORANGE, SUNNY, CORAL, LILAC, COLA, FOAM = "#2fb9ac", "#c4ece6", "#f9c98a", "#fbe08c", "#f7aa98", "#d3c3ea", "#74402c", "#fff4dc"
HAND = {"skin": "#fbd0a8", "sleeve": "#e8606a", "cuff": "#fff4dc"}


def fizz(id, w=300, **kw):
    """The can of the brand. Its name is the only text of the film."""
    return can(id, w, MINT, **{"name": "Fizz\nPop", **kw})


def mini(id, w=60, **kw):
    """The same can when it is too small for its name."""
    return can(id, w, MINT, **{"name": "", "drops": False, **kw})


CAST = {
    "worker": {"skin": "#fbd0a8", "hair_color": "#5a3a24", "hair": "short", "top": "shirt", "top_color": "#ffffff", "bottom": "trousers", "bottom_color": "#46525c", "extras": ("tie",), "accent": "#e8606a"},
    "granny": {"skin": "#fbd0a8", "hair_color": "#c9c6c4", "age": "elder", "hair": "bun", "woman": True, "top": "sweater", "top_color": "#a78bc4", "bottom": "skirt", "extras": ("glasses",)},
    "grandpa": {"skin": "#f8c79c", "hair_color": "#c9c6c4", "age": "elder", "hair": "bald", "top": "polo", "top_color": "#7fb77e", "extras": ("glasses", "moustache", "headphones")},
    "child": {"skin": "#fbd0a8", "hair_color": "#3b2620", "age": "child", "hair": "twintails", "top": "dress", "top_color": "#f0b95a"},
    "teen": {"skin": "#fbd0a8", "hair": "wolf", "top": "hoodie", "top_color": "#6fa8d6", "hair_color": "#7a5a34"},
    "boss": {"skin": "#f8c79c", "hair_color": "#4a3428", "hair": "neat", "top": "suit", "top_color": "#6d7f9c", "extras": ("moustache",)},
    "cat": {"kind": "cat"},
    "robot": {"kind": "robot"},
}


def who(name, id, x=0, y=0, size=1.0, **kw):
    """Somebody of the cast, always the same."""
    return person(id, x, y, size, **{**CAST[name], **kw})


def put(id, child, x=0, y=0, k=1.0, **kw):
    return Group(id, children=child if isinstance(child, list) else [child], x=x, y=y, **{"scale_x": k, "scale_y": k, **kw})
