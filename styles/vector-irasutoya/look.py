"""The style vector-irasutoya as code: art.md and every scene of this video use these pieces. Read it first: python -m vectorframes styles vector-irasutoya
Add the people, objects and places of this story below, and the frames in STYLEFRAMES. Colours can change; keep them clear and friendly."""

from vectorframes import Rect
from vectorframes.irasuto import Irasuto, reach  # noqa: F401 (reach: a pose that puts a hand on a point)
from vectorframes.irasuto_birds import Bird
from vectorframes.irasuto_cast import saved
from vectorframes.irasuto_drinks import burst, can, ice, soap, vending, vending_at  # noqa: F401 (a drink, its machine, bubbles and ice)
from vectorframes.irasuto_food import burger, onigiri, ramen, rice, soup  # noqa: F401 (person(...).eat(ramen("bowl")))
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
    bottle,
    bowl,
    branch,
    bubble,
    bug,
    building,
    bulb,
    cane,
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
    swaddle,
    title,
    town,
    tree,
    trophy,
    yarn,
)
from vectorframes.irasuto_snake import Snake

W, H, FLOOR = 1080, 1920, 1500            # FLOOR: where people stand, above the captions
PALETTE = {"pink": "#e8808a", "sky": "#6fa8d6", "leaf": "#7fb77e", "sun": "#f0b95a", "lilac": "#a78bc4", "navy": "#46525c", "cream": "#fdf3dd", "blush": "#fdeef0", "ice": "#e6f3fb", "ink": "#4a4048"}
INK = PALETTE["ink"]

CAPTIONS = "dynamic"                      # what the voice says, as the layout, over the people (dynamic_text.py)
CAPTION_OPTIONS = {"family": FONT, "weight": 800}
TEXT_STYLE = {"size": 92, "weight": 800, "color": INK, "y": 330, "family": FONT}


def person(id, x, y=FLOOR, size=1.5, **who):
    """who: woman, age, figure, face, eyes, brows, nose, marks, hair, top, top_color, extras, kind="cat"... Say them once, here, and the same person returns in every scene; what is not said is chosen from the id, so nobody is a copy.
    Then .feel, .pose, .gaze, .talk, .walk and .element(seconds). A boss, a baby, a grandmother... are ready: `cast`."""
    return Irasuto(id, x=x, y=y, size=size, **{"vary": True, **who})


def cast(name, x, y=FLOOR, size=1.5, **changes):
    """A ready character, always the same: cast("jefe", 540), cast("abuela", 300), cast("Makima", 540). All of them: images/roles.jpg. changes: id, clothes... Then as a person: .feel, .pose, .walk and .element(seconds)."""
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


STYLEFRAMES = {}      # "name": function returning a list of elements (the first one covers the background). Draw 2 to 4 of this story
