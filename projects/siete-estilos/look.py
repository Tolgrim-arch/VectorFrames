"""The style vector-irasutoya as code: art.md and every scene of this video use these pieces. Read it first: python -m vectorframes styles vector-irasutoya
Add the people, objects and places of this story below, and the frames in STYLEFRAMES. Colours can change; keep them clear and friendly."""

from vectorframes import Rect
from vectorframes.irasuto import Irasuto, reach  # noqa: F401 (reach: a pose that puts a hand on a point)
from vectorframes.irasuto_birds import Bird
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


def pet(id, breed="shiba", x=W / 2, y=FLOOR, size=1.5, **what):
    """An animal on four legs: a breed of irasuto_pets.BREEDS. Then .feel, .walk, .sit, .lie, .jump, .wag... and .element(seconds). With the same size as a person it has its real scale."""
    return Pet(id, breed, x=x, y=y, size=size, **what)


def bird(id, breed="pigeon", x=W / 2, y=FLOOR, size=3.0, **what):
    """A bird: a breed of irasuto_birds.BIRDS. Then .feel, .walk, .fly, .glide, .swim, .peck, .call... and .element(seconds). With the same size as a person it has its real scale, and a pigeon is small."""
    return Bird(id, breed, x=x, y=y, size=size, **what)


def page(id="page", color="#ffffff"):
    """The plain page on which this kind of drawing usually lives."""
    return Rect(id, x=W / 2, y=H / 2, w=W, h=H, fill=color)


STYLEFRAMES = {}      # "name": function returning a list of elements (the first one covers the background). Draw 2 to 4 of this story


# ----------------------------------------------------------------------------- this video: one dog, one hand, five worlds
import math

from vectorframes import BigHand, Ellipse, Gradient, Group, Path, Shader
from vectorframes.pulse import Beat, Theme
from vectorframes.shaders import outline, retimed, shadow

CREAM, CORAL, TEAL, NIGHT = "#fdf0d8", "#e0566a", "#2f8296", "#1d1a3a"
SIGNS = Theme(paper="#fffaf0", ink="#2b2145", accent=CORAL, second=TEAL, frame="#c98a2d", frame_light="#ffd166", dark="#2b2145", light="#fffaf0")
PIXELS = ["#150d2c", "#2b2145", "#4a4048", "#7a4a2e", "#a8683f", "#c98a4a", "#e2a35e", "#f0c48a", "#fff6ea", "#ffffff", "#e0566a", "#b13a52", "#f2a5a0", "#e8a27c", "#c97d5c", "#2f8296", "#1f5a78", "#6cc3c0", "#fdf0d8", "#e7cc9c", "#f9d6cc", "#f6bdb4", "#d98c5f", "#d4344e", "#fbe3d6"]
HAND = {"skin": "#e8a27c", "sleeve": TEAL, "cuff": "#fffaf0"}
RUN = 800                                   # px per second at size 1: with it a stride lasts one beat, 15 drawings


def dog(id, **how):
    """The only character, drawn around its feet at (0, 0), at size 2 (620 px tall)."""
    return pet(id, "shiba", x=0, y=0, size=2, extras=("collar",), accent=CORAL, **how)


def still(id, feel="neutral", at=0.4):
    """One drawing of the dog, and only one: it never blinks."""
    return retimed(dog(id).feel(feel).element(2), lambda t: at, "")


def running(id, moment=lambda t: t, feel="joyful"):
    """The dog that runs on the spot. moment: the second of its run that is seen."""
    return retimed(dog(id).feel(feel).walk(until=60, speed=2 * RUN, run=True).element(60), lambda t: 2.0 + moment(t), "")


def cutout(id, child):
    """Cut out of white card."""
    return Shader(id, [child], outline("#ffffff", 15), shadow(0, 12, 10, "#5a3b2a"))


def put(id, child, x, y, k=1.0, **kw):
    return Group(id, children=[child] if not isinstance(child, list) else child, x=x, y=y, **{"scale_x": k, "scale_y": k, **kw})


def hand(id="hand", arm="top right", **kw):
    return BigHand(id, arm=arm, **{**HAND, **kw})


def table(id="table", color=CREAM, y=1430):
    """The page: a wall and a floor of two pale tones."""
    return [Rect(f"{id}_w", x=W / 2, y=H / 2, w=W, h=H, fill=color), Rect(f"{id}_f", x=W / 2, y=(y + H) / 2, w=W, h=H - y, fill="#f3dcb4"), Rect(f"{id}_l", x=W / 2, y=y, w=W, h=10, fill="#e6c892")]


def hills(id, move, finish, tones=("#a9cfc0", "#79b39f", "#e9b872", "#d98c5f")):
    """A strip of paper country that goes back. move: px that it has gone, as a function of the seconds."""
    out = []
    for k, (tone, y, tall, slow) in enumerate(zip(tones, (1010, 1130, 1260, 1400), (190, 150, 90, 36), (0.12, 0.28, 0.6, 1.0), strict=True)):
        span = W                              # the strip repeats, so it can go back for ever
        pts = [(x, y + tall * (0.5 - 0.5 * math.cos(math.tau * x / span + k * 1.9)) * 0.9 + 18 * math.sin(math.tau * 3 * x / span + k)) for x in range(-60, 2 * span + 121, 60)]
        d = "M" + "L".join(f"{x:.0f} {v:.0f}" for x, v in pts) + f"L{2 * span + 120} 2000L-60 2000Z"
        out.append(Group(f"{id}{k}", x=Beat(lambda t, slow=slow: -((move(t) * slow) % W)), children=[Path(f"{id}{k}p", d=d, fill=tone)], finish=finish))
    return out


def paper_sky(id, finish):
    rays = [Path(f"{id}_r{k}", d="M-13 -150L13 -150L0 -215Z", rotation=k * 30, fill="#f0b95a") for k in range(12)]
    puff = lambda n, x, y, k: Group(f"{id}_c{n}", x=x, y=y, scale_x=k, scale_y=k, finish=finish, children=[Path(f"{id}_cp{n}", d="M-150 40C-190 -30 -110 -70 -70 -50C-50 -120 50 -120 70 -50C120 -80 190 -20 150 40Z", fill="#ffffff")])
    return [Group(f"{id}_sun", x=205, y=700, finish=finish, children=[Ellipse(f"{id}_s", rx=125, fill="#f6cf6b"), *rays]), puff(1, 860, 640, 0.9), puff(2, 470, 620, 0.55)]


def dark(id="dark"):
    return [Rect(f"{id}_w", x=W / 2, y=H / 2, w=W, h=H, fill=Gradient(((0, "#2c2558"), (0.55, NIGHT), (1, "#100e24")), radial=True, center=(0.5, 0.45)))]
