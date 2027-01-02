"""The third style of person: the soft, plain figures of Japanese free clip art (style vector-irasutoya). Wide head, dots for eyes, rosy cheeks, striped hair.

    ana = Irasuto("ana", x=540, y=1500, size=1.6, hair="bob", top="sweater", top_color="#e8808a", bottom="skirt")
    ana.feel("neutral").feel("surprised", 1.2).gaze(-0.8, 0, at=1.0).pose("cheeks", at=1.4).talk(1.5, 3)
    boss = Irasuto("boss", hair="neat", age="elder", top="suit", extras=("glasses",))
    cat = Irasuto("cat", kind="cat").walk(800, at=0.5)

It is directed like `Painted` (feel, gaze, pose, talk, walk, sit, stand, jump, dance) with the same names of feelings, and stands in the same place: (x, y) is
the floor between the feet; an adult is about 680 px tall at size 1, and a child, less. Without more, everybody has the same head and body; `face`, `figure`, `eyes`, `brows`, `nose`
and `marks` (irasuto_figures.py) make each one somebody, and vary=True chooses them from the id. The drawings are our own. Nothing here is a copy of an existing illustration.
"""

from __future__ import annotations

import copy
import inspect
import math
import re
from collections.abc import Callable, Sequence
from dataclasses import replace
from itertools import pairwise
from typing import Any

from vectorframes import colour, irasuto_life, irasuto_views
from vectorframes import irasuto_wardrobe as wardrobe
from vectorframes.animation import Anim, Key, Layered, loop
from vectorframes.character import _rock
from vectorframes.drawing import curve, place, soft, tube
from vectorframes.elements import Element, Ellipse, Gradient, Group, Path
from vectorframes.faces import Body, _Cycle, one_of, rng_of, scaled, switch, total
from vectorframes.finish import Finish
from vectorframes.gait import ANKLE, JOINT, Fn, Gait, ease
from vectorframes.irasuto_acting import ACTS, STILL, VIGOUR, Act, Acting, acts_of, flipped
from vectorframes.irasuto_figures import (
    AGES,
    BROWS,
    EYES,
    FACES,
    FIGURES,
    FOR_KIDS,
    HEMS,
    MARKS,
    NOSES,
    SOME,
    Figure,
    Head,
    bent,
    bent_path,
    body_bend,
    head_bend,
    marks,
    on_skull,
    skull,
)
from vectorframes.irasuto_life import GLANCES, REACTS, SPEECH, Sight, beats, before, center_of, temper
from vectorframes.irasuto_views import FX, VIEWS
from vectorframes.painted import Painted
from vectorframes.pathmath import flatten, segments, write

Q = "corner"
# a cut is four pieces that combine freely: `dome` the outline of the top, `fringe` what falls on the forehead, `back` what is behind or tied, `locks` what falls before the ears.
# `hair` names a whole one; `fringe=`, `back=`, `dome=` and `locks=` change a piece of it
HAIRS: dict[str, tuple[str, str, str, str]] = {
    "short": ("tuft", "zigzag", "none", "none"), "neat": ("smooth", "side", "none", "none"), "spiky": ("spiky", "zigzag", "none", "none"), "boyish": ("smooth", "zigzag", "nape", "none"), "bob": ("smooth", "parted", "bob", "short"),
    "long": ("smooth", "parted", "long", "short"), "hime": ("smooth", "straight", "long", "blunt"), "ponytail": ("smooth", "swept", "ponytail", "none"), "twintails": ("smooth", "parted", "twintails", "none"), "bun": ("smooth", "open", "bun", "none"),
    "wolf": ("spiky", "lock", "wolf", "none"), "curly": ("curly", "open", "curly", "none"), "quiff": ("quiff", "open", "none", "none"), "buzz": ("buzz", "open", "none", "none"), "bald": ("sides", "none", "none", "none"), "none": ("none", "none", "none", "none"),
    "sidelocks": ("smooth", "jagged", "low_tail", "long"),
    "medium": ("smooth", "hook", "medium", "short"), "wavy": ("smooth", "curtain", "wavy", "none"), "pigtails": ("smooth", "arched", "low_twintails", "none"), "braids": ("smooth", "parted", "braids", "none"), "side_braid": ("smooth", "swept", "side_braid", "short"),
    "high_ponytail": ("smooth", "wispy", "high_ponytail", "short"), "odango": ("smooth", "heavy", "odango", "short"), "half_up": ("smooth", "wispy", "half_up", "short"), "drills": ("smooth", "straight", "drills", "none"), "afro": ("curly", "open", "afro", "none"),
    "mullet": ("messy", "zigzag", "mullet", "none"), "messy": ("messy", "heavy", "none", "none"), "curtains": ("volume", "curtain", "none", "none"), "pixie": ("smooth", "hook", "none", "short"), "peekaboo": ("smooth", "peek", "bob", "short"),
    "ahoge": ("ahoge", "between", "nape", "none"), "flat_top": ("flat", "micro", "none", "none"), "mohawk": ("mohawk", "none", "none", "none"),
    "receding": ("smooth", "high", "none", "none"), "slick": ("smooth", "widow", "none", "none"), "combover": ("combover", "none", "none", "none"), "perm": ("curly", "open", "nape", "none"), "curl": ("wisp", "none", "none", "none"),
}
FRINGES = ("parted", "straight", "zigzag", "swept", "side", "open", "lock", "jagged", "curtain", "wispy", "micro", "arched", "heavy", "hook", "between", "peek", "high", "widow")
BACKS = ("none", "nape", "bob", "medium", "long", "wavy", "wolf", "mullet", "curly", "afro", "ponytail", "high_ponytail", "low_tail", "twintails", "low_twintails", "braids", "side_braid", "drills", "bun", "odango", "half_up")
DOMES = ("smooth", "volume", "tuft", "spiky", "messy", "ahoge", "quiff", "flat", "mohawk", "curly", "buzz", "sides", "combover", "wisp", "none")
BARE = ("none", "sides", "combover", "wisp")                                    # a head that shows: no fringe, no loose hairs, and the ears whole
LOCKS = ("none", "short", "blunt", "long")
ROLLED = tuple(HAIRS)[:15]                                                     # what an id without `hair` can get: a new cut does not change who was drawn before
TALL = {"tuft", "spiky", "messy", "ahoge", "quiff", "flat", "mohawk", "curly", "volume"}      # it does not fit under a hat
TOPS3 = ("sweater", "tee", "polo", "shirt", "suit", "jacket", "hoodie", "coat", "dress", "tank", "onesie", "scrubs", "uniform", "chef", "robe", "none")
LONG = ("coat", "robe")                                                        # down to the knees
BOTTOMS3 = ("trousers", "shorts", "skirt", "none")
EXTRA3 = ("glasses", "moustache", "beard", "cap", "beanie", "headphones", "bow", "earrings", "scarf", "backpack", "crown", "tie", "messy", "sunglasses", "apron", "suspenders", "necklace", "bib", "flower", "hairband", "pacifier", *wardrobe.MORE)
NOSES3 = tuple(NOSES)
KINDS = ("person", "cat", "dog", "rabbit", "bear", "fox", "robot")
HANDS3 = ("relaxed", "open", "fist", "point", "thumb", "hold", "peace", "palm", "chin", "mouth", "like", "tucked", "nape",          # nape: a fist that goes behind the head
          "claw", "flat", "blade", "over", "lid", "ok", "three", "rock", "grip", "wrap", "handle", "card", "pinch", "pen", "hang", "tray", "edge", "sheet", "pad")
# the hands that hold something, and the point of the thing that goes to the grip, as `by` in `hold`, from its size in px. All are `BALL`, and at most a short thumb or finger;
# drawn for the hand at the right of the screen. A palm that looks at us (card, pinch) has its thumb on the inner side
GRIPS: dict[str, Any] = {
    "wrap": lambda w, h: (0.5 if w < 46 else 1 - 11 / w, 0.56), "grip": lambda w, h: (0.5, 0.62), "handle": lambda w, h: (1.0, 0.5), "card": lambda w, h: (0.5, 1 - 34 / h), "pinch": lambda w, h: (0.5, 1 - 9 / h),
    "pen": lambda w, h: (0.3, 0.7), "hang": lambda w, h: (0.5, 0.03), "tray": lambda w, h: (0.5, 1.0), "edge": lambda w, h: (1.0, 1.0), "sheet": lambda w, h: (1.0, 0.68), "pad": lambda w, h: (0.97, 0.45),
}
# px from the wrist to the grip, more than HAND: a palm that is under the thing needs its room out of the sleeve
OUT = {"wrap": 6, "grip": 6, "handle": 6, "card": 28, "pinch": 26, "pen": 18, "hang": 12, "tray": 16, "edge": 6, "sheet": 8, "pad": 8, "blade": -20}               # blade: its wrist is what goes to the point
# where a hand takes what it holds: x from the axis, y from the waist
TAKE = 0.24                                                                     # seconds in which a hand goes down for a thing
PLACES = {"chest": (62, -156), "side": (96, -160), "mouth": (46, -200), "up": (124, -236), "ahead": (138, -150), "down": (74, -44)}
PAIRS = ("edge", "sheet", "pad")                                               # the grips of both hands
AT = {"grip": "side", "card": "side", "pinch": "side", "tray": "ahead", "hang": "down"}      # the place of each grip; the others, at the chest
SKINS3 = ("#ffd2ab", "#fcc99c", "#f3b27c", "#dc9a5f", "#b8743f", "#8f5a31")
HAIR_COLORS3 = ("#231a1d", "#231a1d", "#3b2620", "#6d4a2c", "#8a6238")
FUR = {"cat": "#a9a3a0", "dog": "#e0b27a", "rabbit": "#f7b6cb", "bear": "#a9713c", "fox": "#ec9a4a", "robot": "#b9c6d0"}
CRIMSON, LIP, EYE, WHITE_LINE, WATER = "#b8183f", "#c4405a", "#1c1416", "#a9afb5", "#7cc4ea"
STICK = 1.5                                                                    # the size at which a finish has the px that it says
LEG, UPPER, FORE, SHOULDER, HAND, RIM = 218, 72, 60, (50, -166), 20, 4                 # px at size 1; HAND: from the wrist to the middle of the hand
CUT, CUFF = 8, 8                                                               # px from the end of a sleeve to that of the arm, and what a cuff is seen: a hand begins where the clothes end, whole, and never under them
BALL = curve([(0, -4), (-22, 4), (-27, 24), (-18, 43), (0, 48), (18, 43), (27, 24), (22, 4)])      # the shut hand: that of the fist, of the sign of peace and of all that holds something

# eyes: a name of EYES3, or a pair. brow, angle: as in `character.FEELINGS`. fx: a name of EFFECTS3, or several in a tuple. What else can be drawn on a face, all from 0 to 1:
# rosy (a flat blush from cheek to cheek, over the nose), dusk (the upper face in shadow), bold (thick black brows), shade (the forehead goes blue), crease (wrinkles between the brows), hatch (two strokes on each cheek), bags (2: heavy ones), stray (loose hairs), browless
FEELINGS3: dict[str, dict[str, Any]] = {
    "neutral": {"mouth": "smile"},
    "happy": {"mouth": "smile", "eyes": "arc", "brow": -4, "blush": 0.2},
    "joyful": {"mouth": "laugh", "eyes": "arc", "brow": -7, "blush": 0.25, "tilt": -3},
    "laugh": {"mouth": "laugh", "eyes": "tight", "brow": -5, "angle": -6, "blush": 0.3, "tilt": -5, "fx": "tears"},
    "excited": {"mouth": "laugh", "eyes": "dot", "brow": -9, "blush": 0.25, "fx": "sparkles"},
    "dazzled": {"mouth": "laugh", "eyes": "shiny", "brow": -10, "angle": -8, "blush": 0.35, "fx": "sparkles"},
    "in_love": {"mouth": "laugh", "eyes": "heart", "brow": -8, "angle": -8, "blush": 0.45, "fx": "hearts"},
    "proud": {"mouth": "smile", "eyes": "closed", "brow": -6, "angle": 6, "tilt": -6, "fx": "puff"},
    "flirty": {"mouth": "smile", "eyes": ("dot", "arc"), "brow": (-6, 0), "blush": 0.4, "tilt": -6},
    "arrogant": {"mouth": "smirk", "eyes": "half", "brow": -8, "angle": 8, "tilt": -7},
    "determined": {"mouth": "laugh", "brow": 3, "angle": 24},
    "sly": {"mouth": "smile", "brow": 6, "angle": 28, "blush": -0.2},
    "cross": {"mouth": "frown", "brow": 5, "angle": 20, "blush": -0.12},         # who is always in a bad mood, without a sign
    "serious": {"mouth": "flat", "brow": 5, "angle": 8},
    "sceptic": {"mouth": "side", "eyes": "half", "brow": (5, -7), "angle": (12, -6)},
    "curious": {"mouth": "o", "brow": -9, "look": (0.6, -0.2), "tilt": 6},
    "thinking": {"mouth": "side", "brow": (3, -5), "angle": (10, -8), "look": (0.6, -0.8), "tilt": 5},
    "confused": {"mouth": "wavy", "brow": -4, "angle": -14, "tilt": 8, "fx": "question"},
    "surprised": {"mouth": "gasp", "eyes": "wide", "brow": -13, "fx": "shock"},
    "scared": {"mouth": "teeth", "eyes": "wide", "brow": -7, "angle": -20, "blush": -0.45, "fx": "gloom"},
    "worried": {"mouth": "frown", "brow": -4, "angle": -20, "fx": "sweat"},
    "sad": {"mouth": "frown", "eyes": "closed", "brow": -3, "angle": -20, "tilt": 5, "fx": "tear"},
    "crying": {"mouth": "wail", "eyes": "tight", "brow": -4, "angle": -22, "fx": "tears"},
    "moved": {"mouth": "laugh", "eyes": "shiny", "brow": -7, "angle": -20, "fx": "tear"},
    "embarrassed": {"mouth": "wavy", "eyes": "dot", "look": (-0.8, 0.5), "brow": -5, "angle": -18, "blush": 0.45, "tilt": 5, "fx": "sweat"},
    "blushing": {"mouth": "smile", "eyes": "closed", "brow": -5, "angle": -12, "blush": 0.3, "rosy": 1, "tilt": 6},
    "flustered": {"mouth": "wavy", "eyes": "swirl", "brow": -9, "angle": -18, "flush": 0.45, "fx": "sweat"},
    "annoyed": {"mouth": "frown", "eyes": "half", "brow": 5, "angle": 14, "look": (0.7, 0)},
    "angry": {"mouth": "frown", "brow": 7, "angle": 28, "fx": "anger"},
    "furious": {"mouth": "shout", "brow": 8, "angle": 32, "flush": 0.5, "fx": "steam"},
    "disgusted": {"mouth": "wavy", "eyes": "half", "brow": 4, "angle": 14, "tint": "#8fae6a", "flush": 0.45, "blush": -0.4, "tilt": -5},
    "tired": {"mouth": "flat", "eyes": "half", "brow": -1, "angle": -12, "bags": 1, "blush": -0.2, "tilt": 4},
    "gloomy": {"mouth": "flat", "eyes": "line", "brow": -2, "angle": -18, "blush": -0.4, "tilt": 6, "fx": "gloom"},
    "asleep": {"mouth": "o", "eyes": "closed", "brow": 0, "tilt": 9, "fx": "zzz"},
    "dizzy": {"mouth": "wavy", "eyes": "swirl", "brow": -5, "angle": -14, "tilt": 8, "fx": "stars"},
    "knocked_out": {"mouth": "wail", "eyes": "cross", "brow": -4, "angle": -10, "tilt": 11, "fx": "stars"},
    "blerp": {"mouth": "tongue", "eyes": ("dot", "tight"), "brow": (-6, 0), "tilt": -7},
    "delighted": {"mouth": "guffaw", "eyes": "arc", "brow": -10, "angle": -4, "bold": 1, "blush": 0.15, "tilt": -4, "fx": "call"},
    "wink": {"mouth": "smile", "eyes": ("dot", "tight"), "brow": (-2, 0), "angle": 8, "bold": 1, "blush": 0.15, "tilt": 3},
    "smug": {"mouth": "grin", "eyes": "smug", "browless": 1, "blush": 0.15, "tilt": -4, "fx": "gleam"},
    "awestruck": {"mouth": "awe", "eyes": "awed", "brow": -11, "angle": -10, "bold": 1, "blush": 0.1},
    "pleading": {"mouth": "pout", "eyes": "pleading", "brow": -7, "angle": -24, "bold": 1, "blush": 0.2, "tilt": 4},
    "sheepish": {"mouth": "laugh", "eyes": "line", "brow": -7, "angle": -28, "bold": 1, "blush": 0.5, "tilt": 6},
    "stern": {"mouth": "peak", "brow": 7, "angle": 28, "bold": 1, "hatch": 1, "blush": -0.1},
    "exhausted": {"mouth": "e", "eyes": "lidded", "brow": 0, "bags": 2, "blush": -0.05, "tilt": 4, "stray": 1},
    "dejected": {"mouth": "droop", "eyes": "line", "brow": 8, "angle": 32, "bold": 1, "shade": 1, "crease": 1, "blush": -0.32, "tilt": 5, "fx": ("ellipsis", "chill")},
    "queasy": {"mouth": "wavy", "eyes": "swirl", "brow": 1, "angle": 20, "bold": 1, "shade": 1, "crease": 1, "blush": -0.44, "fx": ("scribble", "chill")},
    "flushed": {"mouth": "wavy", "eyes": "dot", "look": (0.9, 0.5), "brow": -8, "angle": -22, "bold": 1, "blush": 0.3, "rosy": 1, "flush": 0.3, "tint": "#f2645a", "tilt": 4, "fx": ("vapour", "sweat")},
    "sombre": {"mouth": "flat", "eyes": "half", "look": (0, 0.6), "brow": 1, "angle": -14, "blush": -0.44, "dusk": 1, "tilt": 5},
    "sinister": {"mouth": "sneer", "eyes": "glare", "browless": 1, "blush": -0.44, "dusk": 1, "tilt": -4},
    "cackling": {"mouth": "guffaw", "eyes": "arc", "brow": 4, "angle": 30, "bold": 1, "blush": -0.44, "dusk": 1, "tilt": -6},
    "vacant": {"mouth": "flat", "eyes": "hollow", "brow": -1, "angle": -10, "blush": -0.44, "tint": "#c9c6cf", "flush": 0.8, "fx": "gloom"},
    "enraged": {"mouth": "grit", "eyes": "glare", "brow": 9, "angle": 36, "bold": 1, "crease": 1, "blush": -0.44, "tint": "#df3a2e", "flush": 1.05, "fx": ("flames", "anger")},
    "seething": {"mouth": "smile", "eyes": "arc", "brow": 3, "angle": 28, "bold": 1, "hatch": 1, "blush": -0.1, "fx": ("anger", "vapour")},
    "grumpy": {"mouth": "pout", "eyes": "half", "look": (0.8, 0), "brow": 5, "angle": 24, "bold": 1, "blush": 0.3, "tilt": -4, "fx": "puff"},
    "panicked": {"mouth": "wail", "eyes": "wide", "brow": -12, "angle": -26, "bold": 1, "shade": 1, "blush": -0.44, "fx": ("chill", "shock")},
    "shivering": {"mouth": "chatter", "eyes": "tight", "brow": -3, "angle": -24, "bold": 1, "tint": "#a9cff2", "flush": 0.98, "blush": -0.1, "fx": "snow"},
    "relieved": {"mouth": "a", "eyes": "closed", "brow": -5, "angle": -16, "blush": 0.2, "tilt": 4, "fx": "sigh"},
    "speechless": {"mouth": "flat", "eyes": "dot", "brow": -9, "angle": -6, "blush": -0.2, "fx": ("ellipsis", "sweat")},
    "greedy": {"mouth": "grin", "eyes": "money", "brow": -6, "angle": 14, "bold": 1, "blush": 0.15, "fx": "gleam"},
    "hungry": {"mouth": "drool", "eyes": "shiny", "brow": -9, "angle": -8, "blush": 0.3, "tilt": 3},
    "bored": {"mouth": "side", "eyes": "half", "look": (-0.9, 0.2), "brow": 0, "angle": -4, "blush": -0.2, "tilt": 7},
}


def _shoulder(up: float) -> float:
    """How far from the axis the arm is born. When it crosses the chest the shoulder goes in with it, or a lump is left beside the chin."""
    return SHOULDER[0] - 12 * min(1.0, max(0.0, -up / 45))


def _reach(x: float, y: float, hand: str, elbow: int = 1) -> tuple:
    """The arm that puts the middle of the hand at (x, y): x outwards from the axis of the body, y from the waist. elbow: 1 it hangs, -1 it is raised.
    A hand near its own shoulder, or at the mouth, leaves no good place for the elbow: then the parts of the arm come towards us or away and are seen a little shorter or longer.
    An arm is (upper, fore, hand) in degrees and, if needed, how long the upper arm and the forearm are seen (1 is whole) and how much the wrist turns, in degrees, positive outwards."""
    want, found = 30 if elbow > 0 else 112, []
    for k in (1.0, 0.92, 0.84, 0.76, 0.68, 0.6):
        for q in (1.0, 0.9, 0.8, 0.7, 1.1, 1.2, 1.28):
            for side in (1, -1):
                up, long, fore = 0.0, UPPER * k, FORE * q + HAND
                for _ in range(4):
                    dx, dy = x - _shoulder(up), y - SHOULDER[1]
                    far = math.hypot(dx, dy)
                    d = min(max(far, abs(fore - long) + 2), fore + long - 1)
                    up = math.degrees(math.atan2(dx, dy)) + side * math.degrees(math.acos((long ** 2 + d * d - fore ** 2) / (2 * long * d)))
                    up = (up + 90) % 360 - 90
                f = math.degrees(math.atan2(dx - long * math.sin(math.radians(up)), dy - long * math.cos(math.radians(up))))
                found.append((abs(up - want) / 90 + 1.1 * (1 - k) + 1.3 * abs(1 - q) + abs(far - d) / 20, up, up + (f - up + 180) % 360 - 180, k, q))
    _, up, f, k, q = min(found)
    return (up, f, hand) if k == q == 1 else (up, f, hand, k, q)


def _bend(x: float, y: float, hand: str) -> tuple:
    """The arm that holds something at (x, y): the elbow stays outside the body, low if it can, and the forearm comes towards us as much as is needed. An elbow in front of the chest,
    or one as high as the shoulder, is what makes a hand look stuck on."""
    found, hold = [], HAND + OUT.get(_kind(hand), 8)
    near = 0.3 if _kind(hand) in PAIRS else 1.0                    # behind a box, a short forearm is not seen
    for up in range(8, 116, 2):
        a = math.radians(up)
        dx, dy = x - SHOULDER[0] - UPPER * math.sin(a), y - SHOULDER[1] - UPPER * math.cos(a)
        q = (math.hypot(dx, dy) - hold) / FORE
        if 0.3 <= q <= 1.45:
            found.append((near * abs(q - 0.86) + abs(up - 26) / 80 + max(0, up - 64) / 40 + 3 * max(0.0, q - 1.3), float(up), math.degrees(math.atan2(dx, dy)), q))
    if not found:
        return _reach(x, y, hand)
    _, up, f, q = min(found)
    return (up, f, hand, 1.0, q)


def _kind(hand: str) -> str:
    """The shape of a hand without the measure that some have: "card@28" is `card` round something that ends 28 px from its middle."""
    return hand.partition("@")[0]


def _aim(arm: tuple, to: float) -> tuple:
    """The same arm with the wrist turned, so that the hand points to `to` degrees (0 down, 90 outwards, 180 up)."""
    return (*arm[:3], _long(arm), _far(arm), (to - arm[1] + 180) % 360 - 180)


def _long(arm: tuple) -> float:
    """How long the upper arm is seen, 1 whole."""
    return arm[3] if len(arm) > 3 else 1.0


def _far(arm: tuple) -> float:
    """The same for the forearm."""
    return arm[4] if len(arm) > 4 else 1.0


def _wrist(arm: tuple) -> float:
    return arm[5] if len(arm) > 5 else 0.0


def _crosses(arm: tuple) -> bool:
    """Whether an arm covers the place, beside the chin, where a lock of hair comes down."""
    a, b = (math.radians(v) for v in arm[:2])
    long, fore = UPPER * _long(arm), FORE * _far(arm) + HAND
    ex, ey = SHOULDER[0] + long * math.sin(a), SHOULDER[1] + long * math.cos(a)
    way = [(SHOULDER[0] + (ex - SHOULDER[0]) * k / 9, SHOULDER[1] + (ey - SHOULDER[1]) * k / 9) for k in range(10)] + [(ex + fore * math.sin(b) * k / 9, ey + fore * math.cos(b) * k / 9) for k in range(10)]
    return any(45 < x < 130 and y < (-150 if _kind(arm[2]) in GRIPS else -190) for x, y in way)          # what is held stands above the hand


def _both(arm: tuple) -> tuple[tuple, tuple]:
    return arm, arm


_REST = (14.0, 5.0, "relaxed")
LAG = (0.0, 0.05, 0.0, 0.05, 0.08)                                               # the forearm starts after the upper arm, and the wrist after the forearm
# the same names as character.GESTURES, and some more
GESTURES3: dict[str, tuple[tuple[float, float, str], tuple[float, float, str]]] = {
    "rest": (_REST, _REST), "wave": (_REST, (72, 152, "open")), "point": (_REST, (74, 92, "point")), "point_up": (_REST, (52, 162, "point")), "explain": _both((30, 92, "open")), "present": (_REST, (52, 104, "open")),
    "think": (_reach(-34, -92, "relaxed"), _reach(20, -196, "fist")), "hips": _both((52, -40, "fist")), "shrug": _both((36, 122, "open")), "cheer": _both((132, 146, "fist")), "banzai": _both((128, 150, "open")),
    "stop": (_REST, (62, 164, "open")), "phone": (_REST, _reach(100, -262, "hold")), "offer": _both(_reach(16, -104, "hold")), "thumb": (_REST, (30, 100, "thumb")), "despair": _both(_reach(112, -292, "open")),
    "clasp": _both(_reach(9, -118, "fist")), "cheeks": _both(_reach(78, -226, "relaxed")), "crossed": (_reach(-8, -103, "tucked"), _reach(-50, -104, "relaxed")), "type": _both(_reach(34, -70, "relaxed")),
    "guts": _both((40, 164, "fist")), "peace": (_REST, (60, 160, "peace")), "double_peace": _both((60, 160, "peace")), "hold": _both(_reach(40, -100, "hold")), "punch": ((40, 150, "fist"), (138, 150, "fist")), "cover": _both(_reach(41, -304, "lid")),
    "invite": (_REST, (50, 102, "palm")), "ponder": (_reach(-54, -82, "relaxed"), _aim(_reach(2, -172, "chin"), 180)), "chin": (_REST, _aim(_reach(2, -172, "chin"), 180)), "cover_mouth": (_REST, (88, 238, "mouth", 0.55, 1.3, -40)),
    "scratch_head": (_REST, (98, 176, "nape")), "like": (_REST, (56, 180, "like")),
    # a palm that waits for something, a hand that goes for it, and one that leans on a table. To hold a thing there is `hold`, which brings its own pose
    "serve": (_REST, _bend(*PLACES["ahead"], "tray")), "grab": (_REST, (62, 98, "claw")), "grab_up": (_REST, (116, 150, "claw")), "lean_on": (_REST, (34, 30, "relaxed")),
    # signs with the hands
    "ok": (_REST, (56, 150, "ok")), "three": (_REST, (56, 156, "three")), "rock": (_REST, (56, 156, "rock")), "shush": (_REST, _aim(_reach(18, -178, "point"), 186)), "salute": (_REST, (130, 184, "flat", 1.0, 0.95, 30)),
    "pray": _both(_aim(_bend(13, -112, "blade"), 181)), "clap": _both(_aim(_bend(27, -112, "blade"), 190)), "facepalm": (_REST, _reach(30, -286, "over")), "no": _both((10, 230, "blade", 0.86, 1.5, 0)),
    # what is said with the whole body: ashamed, sorry, sulking on the floor, telling somebody off, and a fright
    "shy": _both(_reach(12, -92, "fist")), "bow": _both((4, 2, "relaxed")), "sulk": _both(_reach(30, -34, "relaxed")), "scold": (_both((52, -40, "fist"))[0], (66, 118, "point")), "startled": (_reach(92, -206, "open"), _reach(104, -232, "open")),
}


# the gestures whose arms are in the air, or hang: they keep their angles in any body
FREE = ("rest", "wave", "point", "point_up", "explain", "present", "shrug", "cheer", "banzai", "stop", "thumb", "guts", "peace", "double_peace", "punch", "invite", "like", "serve", "grab", "grab_up", "lean_on", "ok", "three", "rock", "bow", "scold", "startled")


def _fxs(row: dict) -> tuple[str, ...]:
    """The signs of an expression: none, one or several."""
    v = row.get("fx") or ()
    return (v,) if isinstance(v, str) else tuple(v)


def ink(c: str) -> str:
    """The line of a colour: the same one, darker and richer. White things have a grey one."""
    light, chroma, _ = colour.lch(c)
    if light > 0.93 and chroma < 0.045:
        return WHITE_LINE
    return colour.adjust(c, light=-0.13 if light > 0.4 else -0.1 if light > 0.28 else 0.14, chroma=1.12)


def skin_ink(c: str) -> str:
    if colour.lch(c)[1] < 0.03 or c in FUR.values():                           # fur and metal are not flesh
        return ink(c)
    return colour.mix(colour.adjust(c, light=-0.12, chroma=1.35), "#e8803a", 0.3)


def pale(c: str) -> bool:
    """So near to white that it needs a contour on a white page."""
    return ink(c) == WHITE_LINE


def _limb(a: float, z: float, h: float, closed: bool = True, fat: float = 0.0) -> str:
    """A piece of an arm or a leg from its joint at (0, 0) downwards: `a` and `z` are the half widths of its ends, round above and, if `closed`, below. fat: how much it swells between them."""
    if fat:
        end = f"A{z:.1f} {z:.1f} 0 0 1 {-z:.1f} {h:.1f}" if closed else f"L{-z:.1f} {h:.1f}"
        out = f"C{a + fat * 1.3:.1f} {h * 0.3:.1f} {z + fat * 1.3:.1f} {h * 0.62:.1f} {z:.1f} {h:.1f}"
        back = f"C{-z - fat * 1.3:.1f} {h * 0.62:.1f} {-a - fat * 1.3:.1f} {h * 0.3:.1f} {-a:.1f} 0"
        return write(segments(f"M{-a:.1f} 0A{a:.1f} {a:.1f} 0 0 1 {a:.1f} 0{out}{end}{back}Z"))
    end = f"A{z:.1f} {z:.1f} 0 0 1 {-z:.1f} {h:.1f}" if closed else f"L{-z:.1f} {h:.1f}"
    return write(segments(f"M{-a:.1f} 0A{a:.1f} {a:.1f} 0 0 1 {a:.1f} 0L{z:.1f} {h:.1f}{end}Z"))


def _smooth(k: float) -> float:
    return ease(k)


class Irasuto(Painted):
    known: Sequence[str] = KINDS                                               # what `kind` can be: the animals of the other modules have their own
    # the head and the body of always; the animals of the other modules, who draw their own, keep them
    fig: Figure | None = None
    head_shape: Head = FACES["classic"]
    face_name, figure_name, eyes, brows, nose, mood = "classic", "classic", "dot", "thin", "dot", "neutral"
    marks: tuple[str, ...] = ()
    stoop, whole, on_floor = 0.0, 1.0, False
    # the side that is being drawn: a name of irasuto_views, whether it goes in a mirror, and whether the arms change places (in profile the near one makes the gestures)
    _view, _mirrored, _swapped = "front", False, False
    life = 1.0
    _alive: irasuto_life.Body | None = None                                    # what moves by itself in the view that is being drawn: hair, clothes, idle arms
    _sight: Sight | None = None

    def __init__(self, id: str, *, x: Any = 540, y: Any = 1500, size: float = 1.0, kind: str = "person", age: str = "adult", woman: bool | None = None, skin: str | None = None, hair: str | None = None, fringe: str | None = None, back: str | None = None, dome: str | None = None, locks: str | None = None, hair_color: str | None = None,
                 top: str | None = None, top_color: str | None = None, bottom: str | None = None, bottom_color: str = "#4a5a78", shirt_color: str = "#ffffff", shoe_color: str = "#3a3236", eye_color: str = EYE, accent: str = "#e0566a", extras: Sequence[str] = (), colors: dict[str, str] | None = None,
                 pattern: str = "none", pattern_color: str | None = None, emblem: str | None = None, shoes: str = "plain", exaggerate: dict[str, float] | None = None, drawn: Sequence[dict[str, Any]] = (), unknown: bool = False,
                 build: float = 1.0, head_size: float = 1.0, legs: float = 1.0, turn: float | None = None, nose: str | None = None, face: str | None = None, figure: str | None = None, eyes: str | None = None, brows: str | None = None, marks: Sequence[str] | None = None,
                 stoop: float | None = None, mood: str = "neutral", vary: bool = False, on_floor: bool = False, held: Element | None = None, upright: bool = True, shadow: bool = True, acting: float = 1.0, facing: Any = None, life: float = 1.0, finish: str | Finish | None = "soft_chalk", seed: int = 1) -> None:
        """kind: KINDS. age: AGES. hair: a whole cut (HAIRS); fringe, back, dome, locks: another piece for it (FRINGES, BACKS, DOMES, LOCKS). top, bottom, extras: see TOPS3, BOTTOMS3, EXTRA3. woman: a lash on each eye; by default it follows from the hair and clothes.
        face: the shape of the head (FACES). figure: the body (FIGURES). eyes, brows, nose, marks: EYES, BROWS, NOSES3, MARKS. stoop: 0 straight, 1 bent by the years. An age brings its own. mood: the feeling while nobody says another.
        colors: the colour of each extra, {"cap": "#3f7fc4"}; the others take `accent`. pattern, on the top or the dress: PATTERNS. emblem, on the chest: EMBLEMS or a word of up to 6 letters. shoes: SHOES (irasuto_wardrobe.py).
        exaggerate: a trait taken further for a caricature, {"jaw": 1.3, "nose": 1.4}: TRAITS of irasuto_wardrobe.py. drawn: outlines that only this person has (`own` there). unknown: nobody knows their face: dull blue tones, and a question mark instead of it.
        vary: what is not said about the head, the body and the features is chosen from the id, instead of the common ones. on_floor: sitting on the floor, facing us, as babies do.
        facing: from which side they are seen (VIEWS: front left right profile_left profile_right back) or who they look at, as `.facing()`. turn: -1 to 1, a little to one side; from 0.45 on it is `facing` right or left. A bent back is only seen from there, so who has one is turned. held: an element in the hand on the right of the screen, drawn around the grip; it stays upright unless `upright=False`. acting: how much the body does with each pose, from 0, only the arms, to 1. life: how much impulse there is before a gesture and how much hair and clothes swing (`irasuto_life.py`), from 0 to 1.5. What is not said is chosen from the id."""
        self.id, self.x, self.y, self.seed = id, x, y, seed
        self.kind, self.age = one_of(kind, self.known, "kind"), one_of(age, AGES, "age")
        beast = kind != "person"
        pick = lambda what, options: rng_of(id, seed, what).choice(options)
        known = {"hair": HAIRS, "fringe": FRINGES, "back": BACKS, "dome": DOMES, "locks": LOCKS, "top": TOPS3, "bottom": BOTTOMS3}
        for what, v in (("hair", hair), ("fringe", fringe), ("back", back), ("dome", dome), ("locks", locks), ("top", top), ("bottom", bottom)):
            if v is not None:
                one_of(v, known[what], what)
        self.hair = "none" if beast else hair or ("curl" if age == "baby" else None) or pick("hair", [h for h in ROLLED if h not in ("bald", "quiff", "buzz")] if woman is None else ["bob", "long", "hime", "ponytail", "twintails", "bun", "boyish"] if woman else ["short", "neat", "spiky"])
        self.woman = woman if woman is not None else (not beast and ((back or HAIRS[self.hair][2]) not in ("none", "wolf", "mullet", "afro") or top == "dress" or bottom == "skirt"))
        self.top = top or ("none" if beast else "onesie" if age == "baby" else pick("top", ["sweater", "tee", "shirt", "hoodie", "jacket"]))
        if not beast and self.top == "none" and (self.woman or age not in ("adult", "elder")):
            self.top = "tank"                                                  # a bare chest is for men: a boxer, a swimmer
        bottom = "skirt" if self.top == "dress" else "trousers" if self.top == "onesie" else bottom          # each of them is one piece
        self.bottom = bottom or ("none" if beast and self.top != "dress" else "skirt" if self.top == "dress" else "trousers")
        own = HAIRS[self.hair]
        self.dome, self.fringe, self.back, self.locks = dome or own[0], fringe or own[1], back or own[2], locks or own[3]
        if "hood" in extras:                                                   # it covers everything but the fringe
            self.back, self.locks = "none", "none"
        if wardrobe.COVERS & set(extras):
            self.dome = "smooth" if self.dome in TALL else "none" if self.dome == "wisp" else self.dome
            self.back = {"odango": "nape", "bun": "nape", "half_up": "long", "afro": "curly"}.get(self.back, self.back)
        self.skin = skin or (FUR[kind] if beast else pick("skin", SKINS3[:3]))
        self.hair_color = hair_color or ("#c9c6c4" if age == "elder" else pick("hair_color", HAIR_COLORS3))
        self.top_color = self.skin if self.top == "none" else top_color or pick("top_color", ["#e8808a", "#6fa8d6", "#7fb77e", "#f0b95a", "#a78bc4"])
        self.bottom_color = self.skin if self.bottom == "none" else self.top_color if self.top in ("dress", "onesie") else bottom_color
        if self.top == "onesie" and shoe_color == "#3a3236":                   # it ends in soft feet
            shoe_color = colour.light(self.top_color, 0.35)
        self.shirt_color, self.shoe_color, self.eye_color, self.accent = shirt_color, shoe_color, eye_color, accent
        self.extras = tuple(one_of(e, EXTRA3, "extra") for e in extras)
        self.colors = {one_of(k, (*EXTRA3, "emblem", "ribbon"), "extra with a colour"): c for k, c in (colors or {}).items()}
        self.pattern, self.pattern_color, self.shoes = one_of(pattern, wardrobe.PATTERNS, "pattern"), pattern_color, one_of(shoes, wardrobe.SHOES, "shoes")
        self.emblem = emblem or None
        if emblem and emblem not in wardrobe.EMBLEMS and len(emblem) > 6:
            raise ValueError(f"emblem {emblem!r} does not fit on a chest: a word of 6 letters or fewer, or {', '.join(wardrobe.EMBLEMS)}")
        self.unknown, self.drawn = unknown, tuple(drawn)
        for piece in self.drawn:
            one_of(piece.get("where", "head"), wardrobe.WHERE, "place of a drawn piece")
        self.more = {one_of(k, wardrobe.TRAITS, "trait"): float(v) for k, v in (exaggerate or {}).items()}
        self._who(vary, face, figure, eyes, brows, nose, marks, stoop, back is not None or hair is not None)
        grow, short = AGES[age].head * (self.fig.head if self.fig else 1), AGES[age].legs * (self.fig.legs if self.fig else 1)
        self.turn = max(-1.0, min(1.0, turn if turn is not None else 0.7 if self.stoop > 0.3 else 0.0))
        self.whole, self.on_floor = AGES[age].whole, on_floor
        self.size = size * self.whole
        if beast and kind != "robot":
            grow, short = grow * 1.06, short * 0.68
        self.build, self.head_size = build, grow * head_size
        self.legs, self.leg_px = LEG * short * legs / 330, LEG * short * legs
        self.mood = one_of(mood, FEELINGS3, "feeling")
        self.body = Body(58, 60, 58, 60)                                       # only the thickness of the leg is read, when somebody sits
        self.held, self.upright, self.shadow = held, upright, shadow
        self.holds: list[dict[str, Any]] = []
        self.meals: list[Any] = []
        self._beside: Irasuto | None = None
        self.acting, self.life = acting, max(0.0, min(1.5, life))
        self.sights: list[tuple[float, float | None, Any]] = []                # since when, until when, what they look at
        self.soft: list[tuple[float, float]] = []                              # since when a gesture lasts, and when the arm comes down if nothing else was said
        self.shown: list[dict[str, Any]] = []                                  # what they have presented, and where
        self.shows: list[tuple[str, str, float]] = []
        self._with: Irasuto | None = None                                      # with whom they talk
        self.motions: list[Any] = []                                           # the movements of `moves.py` that the whole person makes
        self.poses: list[tuple[float, Act]] = []                               # what the body does with each pose, and with each feeling
        self.moods: list[tuple[float, str]] = []
        self.views: list[tuple[float, str]] = []
        self.watched: dict[int, tuple[Any, bool]] = {}                         # which of the views follow somebody, and whether in profile
        self._named: dict[tuple, str] = {}
        self._span = 0.0                                                       # seconds of the drawing that is being made
        self._lent: dict[str, Any] | None = None                              # the `held=` that `hold` has taken
        self.finish, self._even = Finish(finish) if isinstance(finish, str) else finish, isinstance(finish, str)
        self.called = ""                                                       # the name that the plate of a balloon shows, if it is not the id
        self.feelings, self.gestures, self.looks, self.speech, self.moves, self._gait = [], [], [], [], [], None
        if facing is not None:
            self.facing(facing)

    def _who(self, vary: bool, face: str | None, figure: str | None, eyes: str | None, brows: str | None, nose: str | None, marks: Sequence[str] | None, stoop: float | None, combed: bool) -> None:
        """The head, the body and the features: what was said, what the id chooses, what the age brings, or the common ones."""
        age, person = AGES[self.age], self.kind == "person"
        young = self.age in ("baby", "toddler", "child")
        said = {"face": face, "figure": figure, "eyes": eyes, "brows": brows, "nose": nose}
        known: dict[str, Any] = {"face": FACES, "figure": FIGURES, "eyes": EYES, "brows": BROWS, "nose": NOSES}
        own = {n: getattr(age, n) if person else ("dot" if n in ("eyes", "nose") else "thin" if n == "brows" else "classic") for n in said}
        if self.age == "elder" and self.woman:
            own |= {"face": "oval", "figure": "stout", "brows": "thin", "nose": "button"}
        if not person and any(v is not None for n, v in said.items() if n != "figure"):
            raise ValueError(f"{self.id!r} is a {self.kind}: only people have face, eyes, brows and nose of their own")
        some = SOME.get("child" if self.age == "child" else "elder" if self.age == "elder" else "" if self.age in ("baby", "toddler") else "woman" if self.woman else "man", {}) if vary and person else {}
        if some and self.age == "elder":
            some = {**some, "figure": ("stout", "stout", "bony") if self.woman else ("bony", "bony", "stout", "sturdy"), "brows": ("thin", "flat") if self.woman else ("bushy", "flat")}
        out = {n: one_of(v, known[n], n) if v is not None else rng_of(self.id, self.seed, n).choice(some[n]) if n in some else own[n] for n, v in said.items()}
        if young and out["figure"] not in (*FOR_KIDS, "classic"):
            raise ValueError(f"figure {out['figure']!r} is of an adult: a {self.age} has {', '.join(FOR_KIDS)}")
        self.face_name, self.figure_name, self.eyes, self.brows, self.nose = (out[n] for n in ("face", "figure", "eyes", "brows", "nose"))
        self.head_shape, self.fig = FACES[self.face_name], FIGURES[self.figure_name]
        if {"cheeks", "jaw", "chin", "long", "forehead", "gap"} & set(self.more):
            self.head_shape, self.face_name = wardrobe.exaggerated(self.head_shape, self.more), f"{self.face_name} (own)"
        self.marks = tuple(one_of(m, MARKS, "mark") for m in marks) if marks is not None else age.marks if person else ()
        self.stoop = max(0.0, min(1.0, (age.stoop if person else 0.0) if stoop is None else stoop))

    def tint(self, extra: str) -> str:
        """The colour of one of the extras."""
        return self.colors.get(extra) or (self.top_color if extra == "hood" else wardrobe.OWN.get(extra, self.accent))

    # -- the measures of this body ---------------------------------------------------
    @property
    def chin(self) -> float:
        """How low the chin is, in the px of the head: it rests on the neck."""
        return self.head_shape.chin

    @property
    def crown(self) -> float:
        """The middle of the eyes of a classic head, from the waist."""
        return -196 - self.chin * self.head_size

    @property
    def broad(self) -> float:
        """How far the shoulders are, times those of the classic body."""
        return self.build * (self.fig.shoulder / SHOULDER[0] if self.fig else 1.0)

    @property
    def rest(self) -> tuple[float, float, str]:
        return (*self.fig.rest, "relaxed") if self.fig else _REST

    @property
    def lift(self) -> tuple[float, float]:
        """Where a bent back takes the shoulders, the arms and the head. Over a table everybody sits straight: the hand has to find the dish."""
        if not self.stoop or self.meals:
            return 0.0, 0.0
        return (54 * self.stoop * (1 if self.turn > 0 else -1) if abs(self.turn) > 0.05 else 0.0), 34 * self.stoop

    def _leans(self, x: float, y: float) -> tuple[float, float]:
        """A point of the chest, straight, in the bent back: nothing moves at the waist, and the shoulders move whole."""
        dx, dy = self.lift
        if not dy:
            return x, y
        u = max(0.0, min(1.0, -y / 185))
        hump = 34 * self.stoop * math.sin(math.pi * max(0.0, min(1.0, (-y - 50) / 160)))
        out = hump * (-1.0 if dx > 0 else 1.0) if dx and x * dx < 0 else 0.35 * hump * (x > 0) - 0.35 * hump * (x < 0) if not dx else 0.0
        return x + dx * u ** 1.4 + out * min(1.0, abs(x) / 40), y + dy * u ** 1.2

    def reach(self, x: float, y: float, hand: str = "relaxed") -> tuple:
        """The arm that puts a hand at (x, y) in this body: x outwards from its axis, y from its waist. pose((ana.reach(40, -90), ana.reach(40, -90)))."""
        return self._solve((30.0, 100.0, one_of(_kind(hand), HANDS3, "hand") and hand), x, y)

    def _suited(self, name: str | None, arm: tuple, side: int = 1) -> tuple:
        """A gesture is drawn for the classic body. In another one, an arm in the air keeps its angles, and a hand that touches something goes to where that is now."""
        plain = self.fig is None and self.head_shape is FACES["classic"] and abs(self.head_size - 0.92) < 0.02
        if arm is None or plain:
            return arm
        if tuple(arm[:3]) == _REST:
            return self.rest
        if name in FREE:
            return arm
        a, b, fore = math.radians(arm[0]), math.radians(arm[1]), FORE * _far(arm) + HAND
        x = _shoulder(arm[0]) + UPPER * _long(arm) * math.sin(a) + fore * math.sin(b)
        y = SHOULDER[1] + UPPER * _long(arm) * math.cos(a) + fore * math.cos(b)
        if name == "hips" and self.fig:                                        # on the own waist
            x = max(x, self.fig.trunk[-1][0] * self.build * 0.76 + 8) - side * self.lift[0] * 0.8
        elif name is not None and y < -192:                                    # on the head: at the same place of it
            k = self.head_size / 0.92
            ey = (y + 196 + 121 * 0.92) / 0.92                                 # in the px of the classic head
            px, py = head_bend(self.head_shape, True)(abs(x) / 0.92, ey)
            x, y = math.copysign(px * self.head_size, x), self.crown + (py + self.head_shape.eyes * (0.6 if ey < 90 else 0)) * self.head_size
            if k > 1.15:                                                       # short arms and a large head
                y = max(y, -196 - 128 * min(1.35, k))
        return self._solve(arm, x, y)

    def _solve(self, like: tuple, x: float, y: float, born: float | None = None) -> tuple:
        """The arm nearest to `like` whose hand is at (x, y). born: where the shoulder is, if it is not in its place of the front view."""
        up0, f0, hand = like[:3]
        found, hold = [], HAND + (OUT.get(_kind(hand), 8) if _kind(hand) in GRIPS else 0)
        for up in range(-88, 150, 3):
            for k in (1.0, 0.9, 1.1, 0.8, 0.7, 0.6, _long(like)):
                a, root = math.radians(up), _shoulder(up) * self.broad if born is None else born
                dx, dy = x - root - UPPER * k * math.sin(a), y - SHOULDER[1] - UPPER * k * math.cos(a)
                far = math.hypot(dx, dy)
                q = max(0.3, min(1.62, (far - hold) / FORE))
                f = math.degrees(math.atan2(dx, dy))
                sunk = max(0.0, 40 - up) / 40 if self.broad > 1.3 and x < 60 and born is None else 0.0          # the elbow stays out of a wide body
                found.append((abs(far - hold - q * FORE) / 9 + abs(up - up0) / 70 + 1.3 * abs(k - _long(like)) + 1.1 * abs(q - _far(like)) + 2 * max(0.0, q - 1.3) + abs((f - f0 + 180) % 360 - 180) / 130 + sunk, float(up), f, k, q))
        _, up, f, k, q = min(found)
        f = up + (f - up + 180) % 360 - 180
        return (up, f, hand, k, q, (f0 + _wrist(like) - f + 180) % 360 - 180 if _wrist(like) else 0.0)

    # -- direction --------------------------------------------------------------
    def sees_from(self, t: float) -> tuple[float, float]:
        """The middle of the face in the picture, without the movements of the pose."""
        y = self.y.value(t) if isinstance(self.y, Anim) else float(self.y)
        return irasuto_views.x_of(self)(t), y + (self.crown + 20 - (40.0 if self.on_floor else self.leg_px)) * self.size

    def _toward(self, thing: Any) -> Callable[[float], tuple[float, float]]:
        """Which way a thing is from the eyes, -1 to 1 across and down."""
        there, me = center_of(thing), self.sees_from

        def at(t: float) -> tuple[float, float]:
            (x, y), (mx, my) = there(t), me(t)
            dx, dy = x - mx, 0.0 if math.isnan(y) else y - my
            far = max(math.hypot(dx, dy), 230 * self.size)
            return dx / far, dy / far

        return at

    def look_at(self, thing: Any, at: float = 0.0, until: float | None = None) -> Irasuto:
        """The eyes go to something at `at`, and the head after them; until: then they come back to us. thing: an element, somebody, an animal, a point (x, y) of the scene or an x. If it moves, they follow it.
        It does not turn the body: that is `facing`."""
        if self.known is not KINDS:
            raise ValueError(f"{self.id!r} is a {self.kind} with a drawing of its own: use gaze(x, y), where 1 is ahead of the animal")
        if thing is self:
            raise ValueError(f"{self.id!r} cannot look at themselves")
        if until is not None and until <= at:
            raise ValueError(f"{self.id!r}: until={until:g} is not after at={at:g}")
        self.sights.append((at, until, thing))
        return self

    def point_at(self, thing: Any, at: float = 0.0, until: float | None = None, *, pose: str = "point", body: str | Act | None = None) -> Irasuto:
        """Show something, wherever it is: first the eyes, then the body, and the arm that is nearer goes that way, as high as it is. After 1.2 s they look at us again and the arm stays; until: the arm comes down too.
        thing: as in `look_at`. pose: "point", or "present" with the open hand. As in every pose, the hand arrives some 0.3 s after `at`. body: that of another pose, or an `Act`."""
        one_of(pose, ("point", "present"), "pose")
        self.look_at(thing, max(0.0, at - 0.16) if at else 0.0, until if until is not None and until < at + 1.2 else at + 1.2)
        if len(self._busy(at)) == 2 or self.meals:                              # the hands are taken: the eyes are enough
            return self
        (x, y), size = center_of(thing)(at), self.size
        view = self._sides_at(at) if self.views or abs(self.turn) >= 0.45 else "front"
        across = x - irasuto_views.x_of(self)(at)
        if view != "front" and (view == "back" or view.endswith("right") != (across >= 0)):       # it is behind them
            self.facing(1 if across >= 0 else -1, at)
            view = self._sides_at(at)
        side = 1 if view != "front" or across >= 0 else -1                     # in the other views, ahead is the right of the drawing
        if (1 if side > 0 else 0) in self._busy(at):                           # what is in that hand stays there
            return self
        most = 136.0 if self.age in ("child", "toddler", "baby") else 166.0    # short arms: higher, the head hides them
        ahead, low = side * across, 0.0 if math.isnan(y) else y - (self.y.value(at) if isinstance(self.y, Anim) else float(self.y))

        def aim(body: Act) -> float:
            """The angle of the arm, from hanging, that takes the finger there once the body has leaned."""
            lean = body.lean * self.acting * (1 - 0.35 * self.stoop)
            a, sx, sy = math.radians(lean), SHOULDER[0] * self.broad, SHOULDER[1]
            x0, y0 = body.x * self.acting + sx * math.cos(a) - sy * math.sin(a), body.drop * self.acting + sx * math.sin(a) + sy * math.cos(a) - self.leg_px
            down = 0.0 if math.isnan(y) else low - y0 * size
            return max(48.0, min(most, math.degrees(math.atan2(max(20.0, ahead - x0 * size), down)) + lean))

        body = ACTS[pose] if body is None else body if isinstance(body, Act) else ACTS[one_of(body, ACTS, "body")]
        if aim(body) > 138 and body is ACTS[pose]:
            body = ACTS["point_up"]
        fore = aim(body)
        arm = (fore * 0.8 if fore < 92 else 74 + (fore - 92) * 0.72, fore, "point" if pose == "point" else "open")
        self.pose((self.rest, arm) if side > 0 else (arm, self.rest), at, body=body if side > 0 else flipped(body))
        self._named[arm] = pose
        if until is not None:
            self.pose("rest", at=until)
        return self

    def _busy(self, t: float) -> set[int]:
        """The arms that hold something at t: 0 left, 1 right."""
        return {n for h in self.holds if h["at"] <= t and (h["until"] is None or t < h["until"]) for n in h["arms"]}

    def _room(self, thing: Element, at: float, until: float | None, frame: tuple[float, float]) -> tuple[Group, dict[str, Any] | None]:
        """A graphic without a place gets the best one: beside them, over the hand and with its size reduced if there is little room; over the heads when they are two or it does not fit. In a vertical video it stays out of the buttons of the apps, and under the headline. Returns what was there and has to leave."""
        from vectorframes import platforms
        from vectorframes.anchor import box, extent
        from vectorframes.deform import _box

        (w0, h0), size, x = frame, self.size, irasuto_views.x_of(self)(at)
        bx0, by0, bx1, by1 = _box([thing], at + 2)
        w, h = max(1.0, bx1 - bx0), max(1.0, by1 - by0)
        floor, ceiling = self.y.value(at) if isinstance(self.y, Anim) else float(self.y), 0.1 * h0
        edge, rail = (45, w0 - 45), w0 - 45
        if platforms.vertical(w0, h0):                                         # the letters of a card end some 30 px before it does
            (x0, y0, x1, _), (rx, _ry) = platforms.scaled(w0, h0)
            edge, rail, ceiling = (x0 - 30, x1 + 30), rx + 20, max(y0, platforms.HEADLINE.get())
        figure = self.element(1.0)
        heads = [b for part in ("head", "head_back") if (b := box(figure, f"{self.id}_{part}")) is not None] or [extent(figure)]
        half, top = max(*(abs(v - irasuto_views.x_of(self)(0)) for b in heads for v in (b[0], b[2])), 120 * self.broad * size) + 16 * size, min(b[1] for b in heads)
        other = self._with
        shoulder = floor + (SHOULDER[1] - self.leg_px) * size
        low, over_rail = shoulder - 72 * size, platforms.RAIL[1] * h0 / platforms.H + 30                       # where a card at the side ends: the hand is under it
        beside = rail
        if rail < edge[1] and low - over_rail < 130 * size:                    # a little higher, over the buttons, there is the whole side
            low, beside = min(low, over_rail), edge[1]
        rooms = {"right": beside - (x + half), "left": x - half - edge[0]}
        fits = {} if other else {k: r for k, r in rooms.items() if r >= 0.6 * w}
        there = {r["spot"]: r for r in self.shown if r["until"] is None or r["until"] > at}
        taken = {"right": 1, "left": 0}
        air = min(1.0, (edge[1] - edge[0]) / w, (top - 44 * size - ceiling) / h)
        if fits and there.keys() >= fits.keys() and "over" not in there and air >= 0.6:
            fits = {}                                                          # the sides that there are have a card: the next one goes over the head
        if fits:
            spot = min(fits, key=lambda k: (k in there, taken[k] in self._busy(at), there[k]["at"] if k in there else 0.0, -round(fits[k], -1)))
            k = min(1.0, fits[spot] / w, max(0.4, (low - ceiling) / h))
            cx = x + (half + fits[spot] / 2) * (1 if spot == "right" else -1)
            cx = max(cx, edge[0] + w * k / 2) if spot == "left" else min(cx, beside - w * k / 2)
            cy = max(ceiling + h * k / 2, low - h * k / 2)
        else:
            spot = "over"
            if other is not None:
                top = min(top, (other.y.value(at) if isinstance(other.y, Anim) else float(other.y)) - other.height)
                x = (x + irasuto_views.x_of(other)(at)) / 2
            low = top - 44 * size
            k = min(1.0, (low - ceiling) / h)
            if k < 0.45 and ceiling > 0.1 * h0 and not platforms.HEADLINE.get():   # better among the tabs of the app than on a body
                k = min(1.0, (low - 0.1 * h0) / h)
            end = edge[1] if low <= over_rail else rail             # beside the buttons there is less room
            k = min(k, (end - edge[0]) / w)
            if k < 0.45:                                                       # a close-up, without air over the head: before the body, at the side
                spot = max(rooms, key=lambda q: (q not in there, taken[q] not in self._busy(at), rooms[q]))
                k = min(1.0, 0.42 * w0 / w, 0.25 * h0 / h)
                low, x, end = min(floor, (0.65 if platforms.vertical(w0, h0) else 0.8) * h0, floor + (SHOULDER[1] - self.leg_px + 60) * size + h * k), 0.0 if spot == "left" else w0, rail
            cx, cy = min(max(x, edge[0] + w * k / 2), end - w * k / 2), low - h * k / 2
        placed = Group(f"{thing.id}_place", x=cx - (bx0 + bx1) / 2 * k, y=cy - (by0 + by1) / 2 * k, children=[thing]).scale(k)
        self.shown.append({"spot": spot, "at": at, "until": until, "gone": math.inf})
        return placed, there.get(spot)

    def present(self, thing: Element, at: float = 0.5, until: float | None = None, *, enter: Any = "pop", accent: Any = None, mark: str | None = None, leave: Any = None, pose: str = "present", frame: tuple[float, float] = (1080, 1920)) -> Group:
        """Somebody shows a graphic and it enters with their gesture. It returns the graphic with its movement, to put it in the scene in place of the one you gave:
            card = ana.present(card, at=s.T("precio"))
        Draw it around (0, 0) without x or y, and it gets its place and its size in a picture of `frame`, where the buttons of the apps do not cover it; the next one goes to the other side or over the head, and when there is no place left it takes that of the first, which leaves. With an x or a y of yours, it stays there.
        They look at the place, the arm goes there, and at `at` the thing enters; then the arm comes down. enter= an entrance of `vectorframes moves` ("pop", "slam", "swoosh", "unfold"...), one of your own (swoosh(at=2, side="right")), or None if it was already there.
        until: when it goes, with leave= ("shrink", "leave"). accent: another movement when it has arrived ("tada", "jello"). mark: a line by hand around it ("circle", "underline"). pose: "present" with the open hand, "point" with the finger."""
        from vectorframes import moves
        from vectorframes.strokes import mark as marked

        if not isinstance(thing, Element):
            raise TypeError(f"present() shows an element of the scene, not {type(thing).__name__}: to look at somebody, look_at(); to point at them, point_at()")
        if self.known is not KINDS:
            raise ValueError(f"{self.id!r} is a {self.kind} with a drawing of its own: only people present things")
        if leave is not None and until is None:
            raise ValueError("leave= needs until=, the second in which it goes")
        name, before_ = thing.id, None
        if not isinstance(thing.x, Anim) and not isinstance(thing.y, Anim) and thing.x == 0 and thing.y == 0:
            thing, before_ = self._room(thing, at, until, frame)
            mine = self.shown[-1]
            leave = "shrink" if leave is None and until is not None else leave
        else:
            mine = {"gone": math.inf}
        if before_ is not None:
            before_["gone"] = before_["until"] = at - 0.2

        side = "right" if center_of(thing)(at)[0] >= irasuto_views.x_of(self)(at) else "left"

        def move(what: Any, known: Sequence[Any], kind: str, when: float) -> Any:
            if not isinstance(what, str):
                return what
            f = next(f for f in known if f.__name__.rstrip("_") == one_of(what, [f.__name__.rstrip("_") for f in known], kind))
            return f(at=when, **({"side": side} if "side" in inspect.signature(f).parameters else {}))          # it comes and goes by its own side, not across the person

        every = [move(w, known, kind, when) for w, known, kind, when in ((enter, moves.ENTRANCES, "entrance", at), (accent, moves.ACCENTS, "accent", at + 0.55), (leave, moves.EXITS, "exit", until or 0.0)) if w is not None]
        go = lambda t: max(0.0, 1 - ease(max(0.0, min(1.0, (t - mine["gone"]) / 0.2)))) if t > mine["gone"] else 1.0
        every.append(moves.Move(sx=go, sy=go, show=lambda t: float(t < mine["gone"] + 0.2)))                     # another one takes its place
        start = max(0.0, at - 0.28)
        long = until is None or until > at + 2.8                               # an arm in the air for so long is a signpost
        between = any(r["until"] is None or r["until"] > at for r in self.shown if r is not mine)              # with a card at each side there is no room to lean
        self.point_at(thing, start, None if long else until, pose=pose, body=Act(drop=4, right=(8, 0, 14), nod=4) if between else None)
        if long:
            self.soft.append((start, at + 2.2))
        line = [marked(thing, mark, at=at + 0.5, leave=until)] if mark else []
        self.shows.append((name, f"{name}_shown", at))
        return moves.animate(Group(f"{name}_shown", children=[thing, *line]), *every)

    def _improvise(self) -> tuple[list, list, list]:
        """The gestures that nobody said: the hands of who talks, those of a strong feeling, and an arm that comes down when it has shown something. What was said with `pose`, `hold`, `walk`... always wins."""
        said, poses, feelings = list(self.gestures), list(self.poses), list(self.feelings)
        if self.known is not KINDS or not self.life:
            return said, poses, feelings
        idle = lambda g: all(a is None or tuple(a[:2]) == tuple(self.rest[:2]) for a in g)
        for t, end in self.soft:
            end = min([end, *(a - 0.02 for a, mood in self.moods if a > t + 1 and mood in REACTS)])               # joy does not wait for the arm
            if not any(t < a <= end for a, _ in said):
                self.pose("rest", at=end)
        told = sorted(self.gestures, key=lambda g: g[0])
        walks = [(m.at, m.until) for m in self.moves if m.kind in ("walk", "jump")]

        def free(t: float, until: float) -> bool:
            now = next((g for a, g in reversed(told) if a <= t), None)
            return (now is None or idle(now)) and not any(t < a < until for a, _ in told) and not any(a < until and t < b for a, b in walks) and not any(h["at"] - 0.4 < until and (h["until"] is None or t < h["until"] + 0.4) for h in self.holds)

        if self.meals or self.on_floor:
            return said, poses, feelings
        moods = sorted(self.moods, key=lambda m: m[0])
        full: list[tuple[float, float]] = []
        for n, (t, mood) in enumerate(moods):                                  # a feeling that arrives
            after = moods[n + 1][0] if n + 1 < len(moods) else math.inf
            if t > 0.2 and mood in REACTS and self.acting > 0.5 and free(t, t + 0.6):
                name, last = REACTS[mood]
                nexts = min((a for a, _ in told if a > t), default=math.inf)
                self.pose(name, at=t)
                end = min(t + last, after)
                if end < nexts and end < math.inf and not (end == after and moods[n + 1][1] in REACTS):
                    self.pose("rest", at=end)
                full.append((t, min(end, nexts) if last < math.inf else min(after, nexts)))
        rng = rng_of(self.id, self.seed, "speech")
        for start, end in self.speech:                                         # the hands of who talks
            was, late = None, None
            for t in beats(start, end, rng):
                if not free(t, t + 0.75) or any(a - 0.8 < t < b + 0.2 for a, b in full):
                    continue
                kinds = SPEECH[temper(next((m for a, m in reversed(moods) if a <= t), self.mood))]
                g = rng.choice([k for k in kinds if k != was])
                was, late = g, t
                if isinstance(g, str):
                    self.pose(g, at=t, body=None if self.acting > 0.5 else "rest")
                else:
                    push = -1 if g[1] is None else 1 if g[0] is None else 0
                    self.pose(tuple(a or self.rest for a in g), at=t, body=Act(lean=3.5 * push, x=5 * push, drop=3, nod=4 * (push or 1)))
            if late is not None and free(late + 0.01, max(end, late + 0.7)) and not any(a - 0.4 < end < b + 0.2 for a, b in full):
                self.pose("rest", at=max(end, late + 0.7))
        return said, poses, feelings

    def move(self, *motions: Any) -> Irasuto:
        """The movements of `vectorframes moves` made by the person: ana.move(hop(at=1)), leo.move(headbop(bpm=112)), boss.move(slam(at=0.5)). Hair and clothes answer to them, and the shadow stays on the floor.
        Those that bend or burn the drawing (jello, sway, glitch_in...) are for `animate(ana.element(D), ...)`."""
        from vectorframes.moves import Move

        if self.known is not KINDS:
            raise ValueError(f"{self.id!r} is a {self.kind} with a drawing of its own: use animate({self.id}.element(D), ...)")
        for m in motions:
            if isinstance(m, (list, tuple)):
                self.move(*m)
                continue
            if not isinstance(m, Move):
                raise TypeError(f"{m!r} is not a movement: import one of vectorframes.moves and call it, as in move(hop(at=1))")
            if m.wrap:
                raise ValueError(f"that movement changes the drawing itself: use animate({self.id}.element(D), ...)")
            self.motions.append(m)
        return self

    def facing(self, to: Any, at: float = 0.0, profile: bool = False, *, until: float | None = None, mutual: bool = False) -> Irasuto:
        """From which side they are seen from `at` seconds on: "left" and "right" (three quarters, of the screen), "profile_left", "profile_right", "back" or "front"; "perfil" or "de espaldas" are understood too.
        Or who or what they look at: somebody, an animal, an element, an x of the scene; -1 and 1 are left and right. They follow with the eyes who walks past.
        profile: wholly from the side. until: then they turn back to how they were. mutual: the other one looks back, boss.facing(leo, profile=True, mutual=True).
        Who looks to the left makes the gestures to the left: "point" points to where they look."""
        if self.known is not KINDS:
            raise ValueError(f"{self.id!r} is a {self.kind} with a drawing of its own: use turn=")
        last = max(range(len(self.views)), key=lambda n: (self.views[n][0] <= at, self.views[n][0], n), default=None)
        if last is not None and self.views[last][0] > at:
            last = None
        before = self.views[last][1] if last is not None else self._turned()
        if isinstance(to, str):
            name = irasuto_views.view_of(to, before)
            name = f"profile_{name}" if profile and name in ("left", "right") else name
        elif isinstance(to, (int, float)) and abs(to) <= 1:                    # a side, as in other characters, and not the edge of the picture
            name = "front" if not to else ("profile_" if profile else "") + ("right" if to > 0 else "left")
        else:
            if to is self:
                raise ValueError(f"{self.id!r} cannot look at themselves: say who, an x, or a side")
            name = ("profile_" if profile else "") + ("right" if irasuto_views.x_of(to)(1e6) >= self._x_at() else "left")
            self.watched[len(self.views)] = (to, profile)
        self.views.append((at, name))
        if until is not None:
            if until <= at:
                raise ValueError(f"{self.id!r}: until={until:g} is not after at={at:g}")
            if last in self.watched:
                self.watched[len(self.views)] = self.watched[last]
            self.views.append((until, before))
        if mutual:
            if not callable(getattr(to, "facing", None)):
                raise ValueError("mutual=True is for two characters: facing(leo, mutual=True)")
            to.facing(self, at, profile, until=until)
        return self

    def _turned(self) -> str:
        return "front" if abs(self.turn) < 0.45 else "right" if self.turn > 0 else "left"

    def talk(self, start: float, end: float, to: Any = None, profile: bool = False) -> Irasuto:
        """Move the mouth between these seconds: for someone who speaks in the scene, not for the narrator.
        to: with whom. They turn to them, and the other one looks back if nobody said where they look: ana.talk(1, 3, to=leo); leo.talk(3, 5, to=ana)."""
        super().talk(start, end)
        if to is not None:
            if isinstance(to, Irasuto):
                self._with, to._with = to, self
            one: tuple[tuple[Any, Any], ...] = ((self, to), (to, self)) if isinstance(to, Irasuto) and to.known is KINDS and not to.views else ((self, to),)
            for who, other in one:
                now = who._sides_at(start) if who.views else ""
                if not (now.endswith(("left", "right")) and now.endswith("right") == (irasuto_views.x_of(other)(start) >= irasuto_views.x_of(who)(start))):
                    who.facing(other, start if who.views else 0.0, profile)
        return self

    def say(self, text: str, at: float, until: float | None = None, *, to: Any = None, profile: bool = False, size: float = 50, frame: tuple[float, float] = (1080, 1920), style: str = "", name: str | None = None) -> Group:
        """Somebody says something in a balloon: line = leo.say("¡Pero si lo pagué!", at=1, to=ana). Put `line` in the scene, with the people.
        The balloon finds its place (near the head, off the faces, the headline, the cards and the buttons of the apps), its lines and how long it takes to read; the tail follows the head and the mouth moves.
        to= and profile=: as in talk(). In a video on the beat, `v.say(a, b, text, "leo")` does it with its sound.
        style: nombre, ficha, sobrio, suave, papel, color, comic, manga or juego (vectorframes/balloons.py). name: for the plate, if the id is not their name; "" for none."""
        from vectorframes import speech

        until = at + speech.reading(text) if until is None else until
        self.talk(at, min(until, at + speech.spoken(text)), to, profile)
        self.lines = getattr(self, "lines", 0) + 1
        return speech.said(f"{self.id}_say{self.lines}", self.id, text, at, until, size=size, frame=frame, style=style, name=self.called or None if name is None else name)

    def _sides_at(self, t: float) -> str:
        rows = self._sides()
        return next((v for since, v in reversed(rows) if t >= since), rows[0][1])

    def sit(self, at: float = 0.0, height: float | None = None, side: int | None = None) -> Irasuto:
        """On a seat of `height` px, from `at` on, with the knees to where they look. side: 1 to the right, -1 to the left."""
        now = max(self.views, key=lambda v: v[0])[1] if self.known is KINDS and self.views else ""
        super().sit(at, height, side if side is not None else -1 if now.endswith("left") else 1)
        return self

    def _facing(self, side: int) -> None:
        """Who walks looks to where they go."""
        if self.known is KINDS and self.views:
            now, back = max(self.views, key=lambda v: v[0])[1], "left" if side > 0 else "right"
            if now.endswith(back) or now == "front":
                self.views.append((self.moves[-1].at, ("right" if side > 0 else "left") if now == "front" else now.replace(back, "right" if side > 0 else "left")))
        elif self.known is KINDS and self.turn * side < 0 and abs(self.turn) == 0.6:                 # a second walk, back
            self.views += [(0.0, "right" if self.turn > 0 else "left"), (self.moves[-1].at, "right" if side > 0 else "left")]
        else:
            super()._facing(side)

    def _sides(self) -> list[tuple[float, str]]:
        """Since when, which view."""
        if self.known is not KINDS or self.meals:                              # over a dish they sit straight
            return [(0.0, "front")]
        order = sorted(range(len(self.views)), key=lambda n: self.views[n][0])
        rows = []
        for n, following in pairwise([*order, None]):
            t, v = max(0.0, self.views[n][0]), self.views[n][1]
            rows += irasuto_views.follow(self, *self.watched[n], t, self.views[following][0] if following is not None else math.inf, v) if n in self.watched else [(t, v)]
        if not rows or rows[0][0] > 0:
            rows.insert(0, (0.0, self._turned()))
        out: list[tuple[float, str]] = []
        for t, v in rows:
            if out and out[-1][0] == t:
                out.pop()
            if not out or out[-1][1] != v:
                out.append((t, v))
        return out

    def _way(self, s: int) -> int:
        """Outwards, for an arm: in profile both go forward."""
        return 1 if self._view == "profile" else s

    def _viewed(self, ks: list[tuple[float, tuple]]) -> list[tuple[float, tuple]]:
        """The arms for the side that is drawn: those in the air keep their angles, and a hand that touches something goes to where that is seen."""
        if self._view in ("front", "back"):
            return ks
        done: dict[tuple, tuple] = {}

        def one(n: int, arm: tuple) -> tuple:
            m = 1 - n if self._swapped else n                                  # who draws it: 0 near, 1 far
            if (m, arm) in done:
                return done[m, arm]
            name, way = self._named.get(arm), self._way(1 if m else -1)
            if self._view == "profile" and tuple(arm[:2]) == tuple(self.rest[:2]):
                out = (-4.0, 3.0, *arm[2:]) if m == 0 else (-4.5, 2.5, *arm[2:])          # the far one hangs just behind the other: seen by halves before the belly it was a hand cut by the clothes
            elif m and self._view == "quarter" and (tuple(arm[:2]) == tuple(self.rest[:2]) or name == "bow"):
                out = self._clear(arm)
            elif not irasuto_views.touches(name, FREE):
                out = arm
                if self._view == "profile":                                    # a hand in the air is before the face, not on it
                    a, b = (max(arm[0], 100), min(arm[1], 130)) if arm[1] >= 118 else arm[:2]
                    out = (a + (-7 if m == 0 else 9), b + (-4 if m == 0 else 8), *arm[2:])
            else:
                a, b, fore = math.radians(arm[0]), math.radians(arm[1]), FORE * _far(arm) + (HAND + OUT.get(_kind(arm[2]), 8) if _kind(arm[2]) in GRIPS else HAND)
                x = _shoulder(arm[0]) * self.broad + UPPER * _long(arm) * math.sin(a) + fore * math.sin(b)
                y = SHOULDER[1] + UPPER * _long(arm) * math.cos(a) + fore * math.cos(b)
                x = irasuto_views.goes(self, name, x if n else -x, y) - irasuto_views.born(self, m) + (6 if m and self._view == "profile" else 0)
                like = arm
                if m and self._view == "profile" and name in ("think", "crossed", "ponder") and y > -150:          # the arm that is under the other: its hand does not come out before the chest
                    x -= 18
                if self._view == "profile":
                    like = (-58.0, 62.0, arm[2]) if name == "hips" else (58.0, 170.0, arm[2]) if y < -192 else (6.0, 80.0, arm[2])
                    like = (*like, 1.0, 1.0, arm[1] + _wrist(arm) - like[1]) if _wrist(arm) else like          # the hand stands as in the front view
                out = self._solve(like, way * x, y, 0.0)
            done[m, arm] = out
            return out

        rows = [(t, tuple(one(n, arm) for n, arm in enumerate(g))) for t, g in ks]
        return [(t, g[::-1]) for t, g in rows] if self._swapped else rows

    def _clear(self, arm: tuple) -> tuple:
        """The far arm that hangs in three quarters, behind the body: its hand is seen whole beside the clothes, or not at all behind a wide belly; never cut in two by them."""
        (dx, dy), (d, low) = self.lift, self._trunk()
        if dy:                                                                 # as the arms see it, that go with the shoulders
            d = place(bent_path(d, self._leans), -dx, -dy)
        trunk = [p for sub in flatten(d) for a, b in pairwise(sub) for p in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b)]
        half, air = 27, 3                                                      # half: of `BALL`

        def seen(more: float) -> tuple[tuple, bool, bool]:
            """The arm that goes `more` degrees outwards, and if its hand is seen whole or is hidden."""
            up, fore = arm[0] + 0.7 * more, arm[1] + more
            a, b = math.radians(up), math.radians(fore)
            x, y = irasuto_views.born(self, 1) + UPPER * math.sin(a) + (FORE + HAND) * math.sin(b), SHOULDER[1] + UPPER * math.cos(a) + (FORE + HAND) * math.cos(b)
            edge = [px for px, py in trunk if px > 0 and y - 26 < py < y + 28] or [0.0]
            return (up, fore, *arm[2:]), x - half - air >= max(edge), low - dy > y + 20 and x + half < min(edge)

        if seen(0)[2]:
            return arm
        ways = [seen(k) for k in range(34)]
        return next((a for a, whole, _ in ways if whole), None) or next((a for a, _, hidden in (seen(-k) for k in range(1, 30)) if hidden), arm)

    def feel(self, name: str, at: float = 0.0, **changes: Any) -> Irasuto:
        """An expression from `at` seconds on; `changes` adjust its values: feel("sad", 1.2, mouth="wavy", fx="", shade=1)."""
        f = {**FEELINGS3[one_of(name, FEELINGS3, "feeling")], **changes}
        if changes.get("shade") and "blush" not in changes:                    # no red cheeks on the blue
            f["blush"] = min(f.get("blush", 0.0), -0.4)
        one_of(f["mouth"], MOUTHS3, "mouth")
        if self.eyes == "smiling" and temper(name) in ("hard", "low") and f.get("eyes", "dot") == "dot":          # whoever always smiles with the eyes opens them to be angry or sad
            f["eyes"] = "open"
        for e in f.get("eyes", "dot") if isinstance(f.get("eyes"), tuple) else (f.get("eyes", "dot"),):
            one_of(e, EYES3, "eyes")
        for e in _fxs(f):
            one_of(e, EFFECTS3, "fx")
        self.feelings.append((at, f))
        self.moods.append((at, name))
        return self

    def pose(self, name: str | tuple, at: float = 0.0, body: str | Act | None = None) -> Irasuto:
        """A gesture of GESTURES3, or your own ((upper, fore, hand), (upper, fore, hand)) in degrees: 0 down, 90 outwards, 180 up, negative across the body.
        `reach(x, y, hand)` gives the arm that puts a hand on a point. With `held=`, "hold" and "offer" are `hold(held)` until the next pose.
        The whole body goes with it: they jump in "cheer", shrink in "shy" and lean in "point" (`irasuto_acting.py`). body: that of another pose ("rest": only the arms move), or an `Act`."""
        if self.held is not None and name in ("hold", "offer"):
            thing, self.held = self.held, None
            self.hold(thing, at=at)
            self._lent = self.holds[-1]
            return self
        if self._lent and name in ("hold", "offer"):
            return self
        if self._lent and at > self._lent["at"]:
            self._lent["until"], self._lent = at, None
        g = GESTURES3[one_of(name, GESTURES3, "gesture")] if isinstance(name, str) else name
        body = body if body is not None else name if isinstance(name, str) else STILL
        self.poses.append((at, body if isinstance(body, Act) else ACTS[one_of(body, ACTS, "body")]))
        for arm in g:
            one_of(_kind(arm[2]), HANDS3, "hand")
        g = tuple(self._suited(name, arm, s) for s, arm in zip((-1, 1), g, strict=True)) if isinstance(name, str) else g
        self.gestures.append((at, g))
        if isinstance(name, str):
            self._named.update({arm: name for arm in g if arm is not None and tuple(arm[:2]) != tuple(self.rest[:2])})
        return self

    def hold(self, thing: Element, grip: str | None = None, at: float = 0.0, until: float | None = None, *, hand: str | None = None, to: str | tuple[float, float] | None = None, by: tuple[float, float] | None = None, angle: float | None = None) -> Irasuto:
        """Something in the hand, with the fingers round it: hold(cup("c", 90)). It brings the pose and the movement: the hand goes down for it, raises it, and at `until` takes it away.
        The things of `irasuto_props` know how they are taken; the rest is only for a thing of your own, or to change it. grip: one of GRIPS (wrap a glass, handle of a mug, grip a stick, card a
        phone, pinch a coin, pen, hang a bag, tray for what stands on the palm; with both hands, edge a box and sheet a paper). hand: right or left of the screen, or both. to: a name of PLACES
        (chest side mouth up ahead down) or a point (x outwards from the axis, y from the waist); with both hands, the middle of the thing. by: the point of the thing that is taken, from (0, 0),
        its top left corner, to (1, 1). angle: of the thing. All of it is said for the hand on the right: in the other one it is mirrored. The thing is measured in px at size 1: a mug of 90."""
        box = thing._outer_box() or (0.0, 0.0, 0.0, 0.0)
        w, h_ = max(1.0, box[2] - box[0]), max(1.0, box[3] - box[1])
        knows = {} if grip else dict(getattr(thing, "held", {}))
        if hand and knows and (knows["grip"] in PAIRS) != (hand == "both"):   # asked for in another way
            knows = {}
        grip = one_of(grip or knows.get("grip") or ("edge" if hand == "both" or (w > 110 and hand is None) else "wrap"), GRIPS, "grip")
        hand = one_of(hand or ("both" if grip in PAIRS else "right"), ("right", "left", "both"), "hand")
        if (grip in PAIRS) != (hand == "both"):
            raise ValueError(f"grip {grip!r} is for " + ("both hands: say hand=\"both\"" if grip in PAIRS else "one hand: with both use edge (a box) sheet (a paper) or pad"))
        side, by, angle = {"left": 0, "right": 1, "both": 2}[hand], by or knows.get("by") or GRIPS[grip](w, h_), knows.get("angle", 0.0) if angle is None else angle
        place = to or knows.get("to") or ((0, -88) if grip == "edge" else (0, -112) if grip == "sheet" else AT.get(grip, "chest"))
        x, y = PLACES[one_of(place, PLACES, "place")] if isinstance(place, str) else place
        if place == "chest" and grip in ("card", "pinch"):                       # their palm is under the thing: so low, there is no room for the forearm
            y -= 18
        if knows.get("stands") and not to:                                     # a stick: its foot is on the floor, beside theirs
            x, y = SHOULDER[0] * self.broad + 58, self.leg_px - h_ * (1 - by[1]) - self.lift[1]
            place = (x, y)
        arms = (0, 1) if side == 2 else (side,)
        # straight after another thing of the same hand: that one goes first, and this one waits for it
        before = [h for h in self.holds if h["until"] is not None and 0 <= at - h["until"] < 0.3 and set(arms) & set(h["arms"])]
        late = 0.14 if before else 0.0
        if side and not any(t == at for t, _ in self.poses):                   # the body goes back to its place with the hand
            self.poses.append((at, STILL))
        wide = SHOULDER[0] * (self.broad - 1)                                  # the shoulders of a wide body are further out; a mouth, a box and a point are not
        if side == 2:
            arm = _bend(w * (by[0] - 0.5) - wide, y + h_ * (by[1] - 0.5), grip)
        elif grip == "hang" and not to:
            arm = (10.0, 4.0, grip)
        elif knows.get("stands") and not to or self.broad > 1.2 and (place == "mouth" or not isinstance(place, str)):          # thick shoulders: the elbow goes down, not out
            arm = self._solve((38.0, 200.0, grip) if y < -110 else (24.0, 20.0, grip, 1.1, 1.2), x, y)
        else:
            arm = _bend(x - (wide if place == "mouth" or not isinstance(place, str) else 0), y, f"card@{min(36.0, max(20.0, w / 2)):.0f}" if grip == "card" else grip)
        self._named[arm] = "hold2" if side == 2 else "rest" if (grip == "hang" or knows.get("stands")) and not to else "hold1"
        one = lambda a: tuple(a if n in arms else None for n in (0, 1))        # the other arm goes on with what it does
        take = at > 0 and (side != 2 and abs(arm[1]) > 40 or bool(before))
        if take:                                                               # first it goes down for the thing
            self.gestures.append((at, one((4.0, -10.0, arm[2]) if not before else (8.0, 0.0, arm[2]))))
        self.gestures.append((at + (TAKE + late if take else 0), one(arm)))
        self.holds.append({"thing": thing, "box": box, "side": side, "grip": grip, "arms": arms, "arm": arm, "late": late, "at": at, "until": until, "angle": -angle if side == 0 else angle, "by": by, "flip": side == 0 and knows.get("mirror", False), "to": (x, y)})
        return self

    def eat(self, food: Element, at: float = 0.0, until: float | None = None, *, every: float = 3.2, hand: str = "right", table: str | Element | None = "#c89058", mood: str = "happy", steam: bool = True, beside: Irasuto | None = None) -> Irasuto:
        """Eat a dish of `irasuto_food` (ramen, rice, soup), with its chopsticks or its spoon, or a thing taken with the hand (onigiri, burger, a cup): eat(ramen("bowl")).
        It brings all of it: the arm, the tool, the food on its way, the mouth, the eyes, the table and the dish on it, between the body and the arms. Do not draw them apart.
        Over a dish the elbow is lifted and out; with a burger or a cup, and nothing in between, it hangs low.
        every: seconds of one bite; a picture that lasts a whole number of bites repeats without a jump. mood: the feeling while they chew. table: its colour, a desk of yours, or None.
        beside: somebody who already eats at that table: leo.eat(rice("b2"), beside=ana).fit(1080, 1080, x=780), drawn after ana, takes her table, her size and her height."""
        from vectorframes.irasuto_food import Meal

        if self.moves:
            raise ValueError(f"{self.id!r} cannot walk, sit or jump and eat: with a table they are seen from the waist up")
        if self.known is not KINDS:
            raise ValueError("only people, and the animals who stand like them (kind=\"cat\"), eat with their hands")
        if self.meals and (self.meals[-1].until is None or at < self.meals[-1].until):
            raise ValueError(f"{self.id!r} is still eating at {at:g} s: say `until=` in the meal before")
        one_of(mood, FEELINGS3, "feeling")
        one_of(hand, ("right", "left"), "hand")
        if beside is not None:
            if beside is self or not beside.meals:
                raise ValueError(f"beside= is another person who already eats: {beside.id!r} has no meal")
            if not isinstance(table := beside.meals[0].table, str):
                raise ValueError(f"beside= needs a table given by its colour: {beside.id!r} has " + ("none" if table is None else "a desk of yours"))
            self._beside = beside
        self.meals.append(Meal(self, food, at, until, every, hand, table if not self.meals else None, mood, steam, 3000 if beside is None else 250 * self.build + 60))
        return self

    # -- where things are ---------------------------------------------------------
    @property
    def mouth_y(self) -> float:
        """The mouth, under the middle of the eyes, in the px of the head."""
        return 66.0 - self.head_shape.near + (7 if self.kind != "person" or "moustache" in self.extras else 0)

    def anchor(self, name: str, t: float | None = None) -> tuple[Any, Any]:
        """Where a part of the body is in the picture, to put something on it: x, y = ana.anchor("mouth", 1.2). Without t, two animations that follow it: Group("fly", x=x, y=y, ...), with x, y = ana.anchor("head").
        Say it after the poses. Names: ANCHORS. Left and right are those of the screen."""
        from vectorframes.anchor import spot

        if name.startswith(("left_", "right_")):                               # right_hand is as good as hand_right
            name = "_".join(reversed(name.split("_")))
        one_of(name, ANCHORS, "anchor")
        rows, made = self._sides(), {}

        def look(view: str) -> Any:
            way, flip = VIEWS[view]
            of = {"left": "right", "right": "left"}
            side = name.rpartition("_")[2]
            part, x, y = ANCHORS[name.replace(side, of[side]) if flip and side in of else name]              # in a mirror, the one of the other side
            y = self.mouth_y if name == "mouth" else y
            if self.kind == "person" and way in ("quarter", "profile"):
                if name.startswith("ear"):
                    x, y = irasuto_views.ear(self)
                x = {"mouth": 6.0 if way == "quarter" else irasuto_views.LIPS, "eyes": 0.0 if way == "quarter" else irasuto_views.EYE}.get(name, x)
            try:
                return spot(self.element(self._span or 60.0), f"{self.id}{self._tag(view, rows)}{part}" if name != "feet" else self.id, x, y)
            except ValueError:
                raise ValueError(f"{self.id!r} has no {name!r} to look for") from None

        def at(t: float) -> tuple[float, float]:
            view = next((v for since, v in reversed(rows) if t >= since), rows[0][1])
            if view not in made:                                               # when it is first asked, with all the poses
                made[view] = look(view)
            return made[view](t)

        return at(t) if t is not None else (Fn(lambda t: at(t)[0]), Fn(lambda t: at(t)[1]))

    def _top(self, figure: Element) -> float:
        """The highest point of the head, with its hair and its hat, without the signs of the feelings."""
        from vectorframes.anchor import box, extent

        parts = [b for part in ("head", "head_back") if (b := box(figure, f"{self.id}_{part}")) is not None] or [extent(figure)]
        return min(b[1] for b in parts)

    @property
    def height(self) -> float:
        """Px from the floor to the top of the hair."""
        return self.y - self._top(self.element(1.0)) if not isinstance(self.y, Anim) else 0.0

    def fit(self, width: float, height: float, shot: str | None = None, *, x: float | None = None) -> Irasuto:
        """Place and size them for a picture of these measures, with air over the head: ana.fit(720, 720). shot: a name of SHOTS (full table waist bust face); by default full, or table for who eats. x: another place than the middle.
        Say it last, after the clothes and the meal."""
        if self._beside is not None and shot in (None, "table"):               # one table: what is at the same height is of the same size
            who = self._beside
            self.size = who.size / who.whole * self.whole                      # and a child is as small as it is, on a higher chair
            self.x, self.y = width / 2 if x is None else x, who.y - who.leg_px * who.size + self.leg_px * self.size
            return self
        shot = one_of(shot or ("table" if self.meals else "full"), SHOTS, "shot")
        self.x, self.y, self.size = 0.0, 0.0, 1.0
        top, waist = self._top(self.element(1.0)), -self.leg_px
        low, wide = {"full": (18.0, 330.0), "table": (waist + 74, 330.0), "waist": (waist + 30, 330.0), "bust": (waist - 92, 300.0), "face": (waist - 180, 290.0)}[shot]
        air = 0.09 if shot == "full" else 0.08
        self.size = min(height * (1 - air - (0.05 if shot == "full" else 0)) / (low - top), width * 0.94 / (wide * max(1.0, self.build, 0.8 * self.broad)))
        self.x = width / 2 if x is None else x
        self.y = height * (0.95 if shot == "full" else 1.0) - (low if shot != "full" else 0) * self.size
        return self

    def grain(self, scale: float = 1.0) -> Finish | None:
        """The chalk of this figure for something that is drawn beside it, so that both look made with the same stick: Group("bowl", children=[...], finish=ana.grain()).
        In this style things are flat on purpose; use it for what has to be of the same matter. scale: that of the group, if it has one."""
        f = self.finish
        return f if f is None or not self._even else Finish(f.kind, seed=f.seed, **{**f.v, **{n: f.v[n] * STICK / scale for n in ("edge", "scale", "speck")}, "wash": 0.0})

    def timeline(self) -> list[tuple[float, tuple]]:
        """What both arms do and since when: the poses, what is held, and the way back of a hand that lets go of something, unless that arm had already begun something else."""
        events = [(t, k, dict(enumerate(g))) for k, (t, g) in enumerate(self.gestures)]
        for h in self.holds:
            if h["until"] is None:
                continue
            for n in h["arms"]:
                other = min((t for t, _, g in events if g.get(n) is not None and t > h["at"] + TAKE + h["late"] + 0.01), default=math.inf)
                for t, arm in ((h["until"], (*self.rest[:2], h["arm"][2])), (h["until"] + 0.18, self.rest)):      # the hand opens when it has nothing in it
                    if t < other:
                        events.append((t, len(events), {n: arm}))
        now: list[tuple] = [self.rest, self.rest]
        rows: list[tuple[float, tuple]] = []
        for t, _, g in sorted(events, key=lambda e: e[:2]):
            now = [g.get(n) or now[n] for n in (0, 1)]
            if rows and rows[-1][0] == t:
                rows.pop()
            rows.append((t, tuple(now)))
        return rows if rows and rows[0][0] <= 0 else [(0.0, (self.rest, self.rest)), *rows]

    def _things(self, n: int) -> list[Element]:
        """What is held by a hand (0 left, 1 right), around its grip, or by both (2), around the middle of the body."""
        out: list[Element] = []
        for k, h in enumerate(self.holds):
            if h["side"] != (1 - n if self._swapped and n != 2 else n):
                continue
            (x0, y0, x1, y1), (u, v), at, until = h["box"], h["by"] if n != 2 else (0.5, 0.5), h["at"], h["until"]
            soon = any(until is not None and until - 0.01 <= t < until + 0.3 and any(g[m] is not None for m in h["arms"]) for t, g in self.gestures)       # the hand has something else to do
            begin, end = at + 0.12 + h["late"], (0.0, 0.12) if soon else (0.0, 0.16) if n == 2 else (0.2, 0.34)
            u = 1 - u if h["side"] == 0 and not h["flip"] else u
            back = -1 if self._mirrored else 1                                 # in a mirror, what is held is turned so that it can be read
            thing = h["thing"]
            if self.id != self._name:                                          # another view, with its own copy of it
                thing = copy.deepcopy(thing)
                for e in thing.iter():
                    e.id += self.id[len(self._name):]
            inside = Group(f"{self.id}_thing{k}_c", x=-(x0 + u * (x1 - x0)), y=-(y0 + v * (y1 - y0)), children=[thing])
            size: list[Key] = [Key(0, 1.0 if at <= 0 else 0.0)]
            rise: list[Key] = [Key(0, 0.0 if at <= 0 else 60.0)]
            if at > 0:                                                         # it grows in the hand while the hand is down
                size += [Key(begin, 0.0, "hold"), Key(begin + (0.24 if n == 2 else 0.18), 1.0, (0.3, 1.2, 0.5, 1.0))]
                rise += [Key(begin, 60.0, "hold"), Key(begin + 0.32, 0.0, (0.2, 0.9, 0.4, 1.0))]
            if until is not None:                                              # and it goes when the hand is down again
                size += [Key(max(until + end[0], size[-1].t + 0.01), 1.0, "hold"), Key(max(until + end[1], size[-1].t + 0.1), 0.0, "in")]
                rise += [Key(max(until, rise[-1].t + 0.01), 0.0, "hold"), Key(max(until + end[1], rise[-1].t + 0.1), 60.0, "in")]
            see: Any = Anim(size) if len(size) > 1 else 1.0
            x, y = h["to"] if n == 2 else (0.0, 0.0)
            if n == 2 and self._view in ("quarter", "profile"):                # before the chest
                x = x + 10 if self._view == "quarter" else irasuto_views.goes(self, "hold2", 0, y) + 0.12 * (x1 - x0)
            show = Anim([Key(0, size[0].value), *([Key(begin + 0.01, 1.0, "hold")] if at > 0 else []), *([Key(size[-1].t, 0.0, "hold")] if until is not None else [])]) if len(size) > 1 else 1.0
            g = Group(f"{self.id}_thing{k}", x=x, y=total(Anim(rise), y) if n == 2 and len(rise) > 1 else y, rotation=total(h["angle"], h["meal"].spin()) if "meal" in h else back * h["angle"], opacity=show, children=[Group(f"{self.id}_thing{k}_m", scale_x=back * (-1 if h["flip"] else 1), children=[inside])]).scale(see)
            out.append(g)
        return out

    def _open_eyed(self, rows: list[tuple[float, dict]]) -> list[tuple[float, dict]]:
        """Who looks at something has the eyes open, also when they smile with them closed."""
        at_time = lambda t: next((f for a, f in reversed(rows) if a <= t), rows[0][1])
        looking = [(a, math.inf if b is None else b) for a, b, _ in self.sights]
        see = lambda t: any(a <= t < b for a, b in looking)
        moments_ = sorted({t for t, _ in rows} | {t for w in looking for t in w if 0 <= t < math.inf})
        if rows[0][0] > 0:
            moments_ = [t for t in moments_ if t >= rows[0][0]]
        return [(t, {k: v for k, v in f.items() if k != "eyes"} if see(t) and f.get("eyes") in ("arc", "closed") and f is not FEELINGS3["asleep"] else f) for t in moments_ for f in (at_time(t),)]

    def _rows(self) -> list[tuple[float, dict]]:
        rows = sorted(self.feelings or [(0.0, FEELINGS3[self.mood])], key=lambda r: r[0])
        rows = self._open_eyed(rows) if self.sights and self.known is KINDS else rows
        for m in self.meals:                                                   # who eats has the face of eating
            bites = m.rows(max(self._span, m.start + 0.1))
            end = m.bites(max(self._span, m.start + 0.1))[-1] + m.every
            after = [f for t, f in rows if t <= end] or [FEELINGS3["neutral"]]
            rows = sorted([*[r for r in rows if not m.start <= r[0] <= end], *bites, *([(end, after[-1])] if m.until is not None else [])], key=lambda r: r[0])
        return rows if rows[0][0] <= 0 else [(0.0, FEELINGS3[self.mood]), *rows]

    @property
    def traits(self) -> dict[str, Any]:
        """What tells two people apart. Of those of always, who share the face, all the rest."""
        own = {"eyes": self.eyes, "brows": self.brows, "nose": self.nose, "mouth": ""}
        return {"style": "Irasuto", **own, "skull": f"{self.kind} {self.face_name}", "body": f"{self.age} {self.figure_name}", "hair": f"{self.hair} {self.fringe} {self.back} {self.dome} {self.locks}", "hair_color": self.hair_color, "skin": self.skin,
                "tells": {"hair": (self.dome, self.fringe, self.back, self.locks), "hair colour": self.hair_color, "clothes": (self.top, self.top_color, self.bottom, self.pattern), "extras": self.extras, "age": self.age, "head": self.face_name, "figure": self.figure_name, "features": (self.eyes, self.brows, self.nose, self.marks), "kind": self.kind, "skin": self.skin}}

    # -- helpers ----------------------------------------------------------------
    @property
    def vivid(self) -> bool:
        """Dyed hair, red, blue or pink: its brows and its stripes keep the hue."""
        return colour.lch(self.hair_color)[1] > 0.16

    def _line(self, name: str, d: str, c: Any, width: float = 4.5, **kw: Any) -> Path:
        return Path(f"{self.id}_{name}", d=d, fill=None, stroke=c, stroke_width=width, **kw)

    def _edge(self, name: str, d: str, c: str, width: float = 7) -> list[Element]:
        """The grey contour that white things need; nothing for the others."""
        return [Path(f"{self.id}_{name}", d=d, fill=WHITE_LINE, stroke=WHITE_LINE, stroke_width=width)] if pale(c) else []

    def _brush(self, k: int, fine: float = 1.0) -> Finish | None:
        """Everybody is drawn with a grain of their own, and with the same stick: its marks measure the same on the screen in a child, an elder or a sparrow
        seen large. A `Finish(...)` of your own is used as it is, in the units of the figure.
        Limbs (20 and more) have no patches of paint: those of two pieces do not match, and drew a disc on every knee and elbow."""
        f = super()._brush(k, fine)
        if f is None:
            return None
        r = min(2.5, STICK / getattr(self, "k", self.size)) if self._even else 1.0
        return Finish(f.kind, seed=f.seed + rng_of(self.id, self.seed, "finish").randrange(9000), **{**f.v, **{n: f.v[n] * r for n in ("edge", "scale", "speck")}, "wash": f.v["wash"] * (k < 20)})

    # -- head: around the middle of the eyes, 240 px wide -------------------------
    def _stripes(self, name: str, dark: bool = False) -> list[Element]:
        """The soft vertical bands of the hair."""
        c = self.hair_color
        l = colour.lch(c)[0]
        band = colour.adjust(colour.mix(c, "#7a3f3a", 0.12) if l < 0.35 else c, light=0.055 if l < 0.35 else -0.045)
        band = colour.mix(c, "#ffffff", 0.08) if self.vivid else band
        band = colour.shadow(band, 0.2) if dark else band
        x0 = self.turn * 16
        return [self._p(f"{name}_b{k}", f"M{a + x0} -240L{b + x0} -240L{b + x0 + 3} 520L{a + x0 - 3} 520Z", band) for k, (a, b) in enumerate(((-196, -164), (-104, -72), (-44, -10), (14, 34), (62, 98), (160, 192)))]

    def _mane(self, name: str, d: str, dark: bool = False) -> Group:
        dark = dark and self._view != "back"                                  # from behind it is the hair that is seen
        c = colour.shadow(self.hair_color, 0.2) if dark else self.hair_color
        return self._cut(name, d, c, *self._stripes(name, dark))

    def _hair3(self) -> tuple[list[Element], list[Element]]:
        """What is behind the head and what is on it."""
        cap = self.dome
        c = self.hair_color
        if cap == "none":
            return [], []
        if cap == "mohawk":
            return [], [self._p("hairs", curve([(-117, 12, Q), (-119, -20), (-113, -80), (-70, -138), (0, -154), (70, -138), (113, -80), (119, -20), (117, 12, Q), (105, 4, Q), (103, -10), (92, -62), (54, -100), (0, -110), (-54, -100), (-92, -62), (-103, -10), (-105, 4, Q)]), colour.mix(c, self.skin, 0.45)), self._mane("hairf", self._crest())]
        if cap == "wisp":                                                      # a baby: down, and one curl
            down = colour.mix(c, self.skin, 0.84)
            return [], [self._p("hairs", curve([(-104, -84, Q), (-70, -133), (0, -153), (70, -133), (104, -84, Q), (52, -108), (0, -92, Q), (-52, -108)]), down), self._line("hairf", "M-26 -138C-8 -178 34 -176 26 -152C20 -138 0 -146 8 -158", c, 10)]
        if cap == "combover":                                                  # the sides, and the few that are left, combed across
            f = -1 if self.turn > 0 else 1
            side = [self._p(f"side{s + 1}", curve([(s * 92, -68, Q), (s * 119, -56), (s * 131, -22), (s * 128, 8, Q), (s * 105, 5, Q), (s * 102, -18)]), c) for s in (-1, 1)]
            return [], [*side, *[self._p(f"hairf{k}", tube([(f * 112, -58 - 6 * k), (f * (64 - 6 * k), -128 - 8 * k), (f * (-14 - 10 * k), -140 - 10 * k), (f * (-70 - 8 * k), -112 - 8 * k)], (17, 13, 9, 3)), c) for k in range(3)]]
        if cap == "sides":
            side = lambda s: curve([(s * 95, -58, Q), (s * 119, -51), (s * 131, -20), (s * 128, 8, Q), (s * 105, 5, Q), (s * 102, -18)])
            return [], [self._p(f"side{s + 1}", side(s), c) for s in (-1, 1)]
        outline, inner = self._outline(), self._inner()
        low = 42 if self.back in ("bob", "long", "medium", "half_up", "twintails", "wolf") else 26
        over = [self._mane("hairf", curve([(-122, low, Q), *outline, (122, low, Q), (104, low, Q), *inner, (-104, low, Q)]))]
        if cap == "buzz":
            over = [self._p("hairf", curve([(-117, 12, Q), *outline, (117, 12, Q), (105, 4, Q), *inner, (-105, 4, Q)]), colour.mix(c, self.skin, 0.25))]
        return self._backs(), [*([self._thin_tail()] if self.back == "low_tail" else []), *over, *self._locks(), *self._falls()]

    @staticmethod
    def _crest() -> str:
        return curve([(-50, -118), (-66, -170), (-80, -222, Q), (-46, -206), (-34, -262, Q), (-6, -220), (16, -270, Q), (30, -214), (64, -246, Q), (62, -196), (90, -192, Q), (66, -142), (46, -92, Q), (22, -112), (4, -72, Q), (-18, -110), (-40, -90, Q)])

    def _outline(self) -> list[tuple]:
        """The top of the cut, from the left ear to the right one."""
        return {
            "smooth": [(-125, -20), (-120, -84), (-74, -146), (0, -166), (74, -146), (120, -84), (125, -20)],
            "tuft": [(-125, -20), (-120, -84), (-76, -142), (-8, -162), (44, -166, Q), (40, -150, Q), (78, -154, Q), (72, -138, Q), (104, -130, Q), (98, -112), (121, -76), (125, -20)],
            "spiky": [(-125, -18), (-150, -30, Q), (-124, -66), (-146, -98, Q), (-110, -112), (-112, -158, Q), (-58, -154), (-34, -186, Q), (18, -168), (78, -148), (118, -92), (125, -20)],
            "quiff": [(-124, -20), (-122, -78), (-128, -140), (-84, -196), (0, -210), (92, -204), (150, -172), (152, -132), (120, -104), (123, -20)],
            "buzz": [(-119, -20), (-113, -80), (-70, -138), (0, -154), (70, -138), (113, -80), (119, -20)],
            "volume": [(-126, -20), (-134, -86), (-92, -156), (-30, -178), (0, -168, Q), (30, -178), (92, -156), (134, -86), (126, -20)],
            "messy": [(-125, -14), (-150, -4, Q), (-136, -40), (-160, -60, Q), (-130, -88), (-138, -132, Q), (-96, -134), (-84, -174, Q), (-44, -158), (-14, -190, Q), (14, -164), (62, -178, Q), (72, -148), (116, -142, Q), (112, -104), (150, -84, Q), (130, -54), (148, -16, Q), (125, -8)],
            "ahoge": [(-125, -20), (-120, -84), (-74, -146), (-12, -165, Q), (-34, -196), (-24, -226), (16, -236, Q), (-2, -210), (10, -165, Q), (74, -146), (120, -84), (125, -20)],
            "flat": [(-123, -20), (-124, -90), (-126, -176), (-112, -192), (0, -198), (112, -192), (126, -176), (124, -90), (123, -20)],
            "curly": [(-128, -10), (-154, -34), (-140, -66), (-150, -104), (-112, -122), (-100, -162), (-58, -160), (-28, -188), (8, -172), (48, -186), (72, -154), (112, -152), (118, -114), (152, -96), (140, -58), (154, -26), (128, -4)],
        }[self.dome]

    def _inner(self) -> list[tuple]:
        """The edge of the hair on the forehead, from the right temple to the left one."""
        q = lambda *pts: [(x, y, Q) for x, y in pts]
        return {
            "parted": [(104, -6), (92, -40), (52, -76), (16, -104, Q), (2, -64, Q), (-22, -78), (-46, -104, Q), (-84, -56), (-104, -6)],
            "straight": [(106, -10), (104, -44, Q), *q((34, -46), (29, -58), (24, -46), (-40, -44), (-45, -56), (-50, -44), (-104, -44)), (-106, -10)],
            "zigzag": [(104, -8), (96, -50, Q), *q((66, -78), (50, -50), (24, -84), (2, -48), (-22, -84), (-46, -52), (-66, -82), (-96, -46)), (-104, -8)],
            "swept": [(105, -8), (92, -64), (62, -106, Q), (26, -72), (-34, -46), (-98, -34, Q), (-106, -8)],
            "side": [(103, -10), (98, -58, Q), (72, -98), (38, -112, Q), (-20, -88), (-72, -80), (-98, -54, Q), (-103, -10)],
            "open": [(103, -10), (92, -62), (54, -104), (0, -116), (-54, -104), (-92, -62), (-103, -10)],
            "lock": [(104, -4), (88, -52, Q), *q((56, -92), (34, -22), (4, 26), (-14, -40), (-34, -94), (-62, -38), (-80, 6)), (-98, -40, Q), (-105, -4)],
            "jagged": [(100, -6), (90, -52), (76, -88, Q), (58, -56), (42, -24, Q), (28, -56), (18, -98, Q), (8, -50), (-10, -14, Q), (-28, -50), (-34, -78, Q), (-42, -52), (-56, -30, Q), (-64, -58), (-70, -92, Q), (-90, -52), (-100, -6)],
            "curtain": [(106, 4), (101, -18), (90, -10, Q), (62, -64), (0, -116, Q), (-62, -64), (-90, -10, Q), (-101, -18), (-106, 4)],
            "wispy": [(105, -8), *q((98, -44), (78, -84), (62, -88), (55, -42), (46, -92), (22, -96), (13, -38), (4, -96), (-22, -94), (-31, -42), (-40, -92), (-60, -88), (-70, -46), (-80, -80), (-98, -42)), (-105, -8)],
            "micro": [(106, -10), (101, -62), (92, -90, Q), (-92, -90, Q), (-101, -62), (-106, -10)],
            "arched": [(106, -6), (100, -38, Q), (56, -62), (0, -70), (-56, -62), (-100, -38, Q), (-106, -6)],
            "heavy": [(106, -6), *q((100, -32), (84, -18), (69, -46), (50, -20), (34, -48), (14, -18), (-4, -48), (-24, -20), (-42, -48), (-60, -20), (-77, -46), (-92, -18)), (-106, -6)],
            "hook": [(105, -8), (98, -56), (78, -104, Q), (42, -64), (4, -42, Q), (6, -66, Q), (-32, -44), (-68, -24, Q), (-64, -48, Q), (-96, -20, Q), (-106, -6)],
            "between": [(104, -6), (90, -48), (30, -106, Q), (16, -38), (2, 24, Q), (-8, -38), (-22, -106, Q), (-90, -48), (-104, -6)],
            "peek": [(105, -8), (94, -62), (70, -110, Q), (24, -68), (-34, -20), (-98, -6, Q), (-106, 4)],
            # a forehead that grows, and hair combed back from a point
            "high": [(104, -4), (98, -52), (90, -112, Q), (54, -140), (26, -136), (0, -116, Q), (-26, -136), (-54, -140), (-90, -112, Q), (-98, -52), (-104, -4)],
            "widow": [(103, -8), (96, -54), (80, -98, Q), (44, -108), (0, -78, Q), (-44, -108), (-80, -98, Q), (-96, -54), (-103, -8)],
            "none": [(103, -10), (92, -62), (54, -104), (0, -116), (-54, -104), (-92, -62), (-103, -10)],
        }[self.fringe]

    def _thin_tail(self) -> Element:
        """Of `low_tail`: it comes over one shoulder."""
        f = -1 if self.turn > 0 else 1
        tail = [(92, 66, Q), (124, 48), (129, 88), (108, 126), (125, 156), (120, 186), (134, 220), (137, 268, Q), (112, 232), (100, 192), (86, 152), (84, 110)]
        return self._mane("hairt", curve([(f * x, y, *r) for x, y, *r in tail]))

    def _backs(self) -> list[Element]:
        """What hangs behind the head, or is tied there."""
        back, c = self.back, self.hair_color
        behind: list[Element] = []
        if back == "bob":
            behind = [self._mane("hairb", curve([(-120, -60), (-124, 30), (-120, 96), (-126, 140, Q), (-92, 128, Q), (-70, 140, Q), (0, 132), (70, 140, Q), (96, 126, Q), (136, 142, Q), (121, 92), (124, 30), (120, -60), (0, -150)]), True)]
        elif back == "nape":
            behind = [self._mane("hairb", curve([(-116, -40), (-119, 40), (-112, 84), (-84, 110), (84, 110), (112, 84), (119, 40), (116, -40), (0, -140)]), True)]
        elif back == "long":
            behind = [self._mane("hairb", curve([(-120, -60), (-128, 60), (-134, 220), (-140, 306, Q), (-112, 290, Q), (-92, 310, Q), (-60, 292, Q), (0, 300, Q), (56, 292, Q), (88, 310, Q), (110, 290, Q), (142, 304, Q), (134, 210), (128, 60), (120, -60), (0, -150)]), True)]
        elif back == "wolf":
            behind = [self._mane("hairb", curve([(-118, -60), (-126, 40), (-152, 104, Q), (-122, 100, Q), (-136, 162, Q), (-94, 136, Q), (-80, 176, Q), (0, 140), (80, 176, Q), (94, 136, Q), (138, 160, Q), (122, 100, Q), (152, 102, Q), (126, 40), (118, -60), (0, -150)]), True)]
        elif back == "low_tail":                                               # two locks before the ears, down to the chest, and a thin tail over one shoulder
            behind = [self._mane("hairb", curve([(-108, -60), (-112, 20), (-102, 78), (-60, 92), (60, 92), (102, 78), (112, 20), (108, -60), (0, -150)]), True)]
        elif back == "ponytail":
            f = -1 if self.turn > 0 else 1                                     # on the side that the face does not look to
            tail = [(56, -116, Q), (112, -158), (176, -124), (190, -20), (176, 90), (194, 168, Q), (152, 146, Q), (126, 60), (128, -30), (108, -78, Q)]
            behind = [self._mane("hairb", curve([(f * x, y, *r) for x, y, *r in tail]), True), self._p("tie", place(soft([(-13, -22), (13, -22), (13, 22), (-13, 22)], 9), f * 98, -112, rotation=f * 36), self.accent)]
        elif back == "twintails":
            for s in (-1, 1):
                behind += [self._mane(f"hairb{s + 1}", curve([(s * x, y, *r) for x, y, *r in [(108, -34, Q), (150, -62), (196, -10), (198, 90), (212, 176, Q), (178, 162, Q), (160, 184, Q), (140, 80), (128, 10, Q)]]), True), self._p(f"tie{s + 1}", place(soft([(-11, -19), (11, -19), (11, 19), (-11, 19)], 8), s * 124, -20, rotation=s * 14), self.accent)]
        elif back == "bun":
            behind = [self._mane("hairb", curve([(-54, -164), (-50, -204), (0, -226), (50, -204), (54, -164), (0, -140)]), True), self._mane("hairn", curve([(-112, -40), (-114, 50), (-80, 96), (80, 96), (114, 50), (112, -40)]), True)]
        elif back == "curly":
            behind = [self._mane("hairb", curve([(-120, -90), (-148, -52), (-160, -14), (-158, 18), (-170, 56), (-142, 96), (-146, 146), (-104, 156), (-76, 178), (-40, 160), (40, 160), (76, 178), (104, 156), (146, 146), (142, 96), (170, 56), (158, 18), (160, -14), (148, -52), (120, -90)]), True)]
        elif back == "medium":                                                 # to the shoulders, with the ends flicked out
            behind = [self._mane("hairb", curve([(-120, -60), (-127, 30), (-128, 96), (-162, 140, Q), (-124, 156), (-84, 142, Q), (0, 148), (84, 142, Q), (124, 156), (162, 140, Q), (128, 96), (127, 30), (120, -60), (0, -150)]), True)]
        elif back == "wavy":
            wave = [(118, -80), (136, -30), (160, 24), (146, 80), (166, 134), (148, 188), (164, 240), (154, 296, Q), (112, 286), (84, 308, Q), (48, 288)]
            behind = [self._mane("hairb", curve([*wave, *[(-x, *r) for x, *r in reversed(wave)], (0, -150)]), True)]
        elif back == "mullet":
            behind = [self._mane("hairb", curve([(-104, -40), (-108, 60), (-116, 128, Q), (-92, 122, Q), (-94, 172, Q), (-62, 146, Q), (-48, 184, Q), (0, 150), (48, 184, Q), (62, 146, Q), (94, 172, Q), (92, 122, Q), (116, 128, Q), (108, 60), (104, -40), (0, -140)]), True)]
        elif back == "afro":
            n = 17
            behind = [self._mane("hairb", "".join(place(soft([(-46, -46), (46, -46), (46, 46), (-46, 46)], 46), 150 * math.sin(a), -52 - 142 * math.cos(a)) for a in (math.pi * (-0.86 + 1.72 * k / (n - 1)) for k in range(n))) + curve([(-140, 40), (-150, -60), (0, -190), (150, -60), (140, 40)]))]
        elif back == "high_ponytail":
            f = -1 if self.turn > 0 else 1
            tail = [(-26, -150, Q), (-22, -196), (40, -226), (128, -196), (184, -110), (186, 0), (208, 92, Q), (166, 78, Q), (152, 112, Q), (138, 20), (122, -70), (64, -130)]
            behind = [self._mane("hairb", curve([(f * x, y, *r) for x, y, *r in tail]), True), self._p("tie", place(soft([(-24, -12), (24, -12), (24, 12), (-24, 12)], 9), f * 6, -164, rotation=f * 14), self.accent)]
        elif back in ("low_twintails", "braids", "side_braid"):                # the head is gathered at the neck, and what falls is in `_falls`
            behind = [self._mane("hairb", curve([(-108, -60), (-114, 20), (-108, 84), (-60, 100), (60, 100), (108, 84), (114, 20), (108, -60), (0, -150)]), True)]
        elif back == "drills":
            for s in (-1, 1):
                for k, (x, y, w) in enumerate(((132, 14, 44), (138, 54, 46), (140, 96, 44), (138, 136, 38), (134, 172, 29), (131, 200, 18))[::-1]):
                    d = curve([(-w, -6), (-w * 0.4, -27), (w * 0.7, -25), (w, 4), (w * 0.4, 25), (-w * 0.7, 23)])
                    behind += [self._p(f"hairb{s + 1}{k}", place(d, s * x, y, sx=s, sy=1), c), self._line(f"hairl{s + 1}{k}", place(f"M{-w * 0.8:.1f} 17Q{w * 0.2:.1f} 26 {w * 0.94:.1f} 2", s * x, y, sx=s, sy=1), ink(c), 4.5)]
        elif back == "odango":
            behind = [self._mane("hairn", curve([(-116, -40), (-118, 60), (-108, 88), (-80, 108), (80, 108), (108, 88), (118, 60), (116, -40), (0, -140)]), True), *[self._mane(f"hairb{s + 1}", place(curve([(-48, 0), (-34, -36), (4, -48), (40, -30), (47, 8), (22, 42), (-24, 42)]), s * 88, -146, sx=s, sy=1)) for s in (-1, 1)]]
        elif back == "half_up":
            low_ = [(120, -60), (128, 60), (133, 210), (138, 296, Q), (112, 282, Q), (90, 302, Q), (58, 284, Q)]
            behind = [self._mane("hairb", curve([*low_, *[(-x, *r) for x, *r in reversed(low_)], (0, -150)]), True), self._mane("hairn", curve([(-40, -150), (-42, -186), (0, -208), (42, -186), (40, -150), (0, -136)])),
                      *[self._p(f"tie{s + 1}", place(curve([(0, 0, Q), (34, -22), (58, -10), (54, 18), (28, 16)]), 0, -158, sx=s, sy=1), self.accent) for s in (-1, 1)]]
        return behind

    def _locks(self) -> list[Element]:
        """The hair that falls before the ears."""
        strand = {"none": None, "short": [(113, -78, Q), (124, -24), (128, 28), (117, 88, Q), (107, 52), (102, 8), (104, -30)], "blunt": [(113, -78, Q), (125, -24), (128, 40), (127, 92, Q), (99, 92, Q), (100, 30), (104, -30)],
                  "long": [(90, -52, Q), (117, -24, Q), (121, 40), (113, 116), (93, 176), (62, 226, Q), (74, 164), (83, 100), (90, 30)]}[self.locks]
        return [self._mane(f"lock{s + 1}", curve([(s * x, y, *r) for x, y, *r in strand])) for s in (-1, 1)] if strand and self.dome not in BARE else []

    def _falls(self) -> list[Element]:
        """The tied hair that comes to the front, over the shoulders."""
        c, out = self.hair_color, []
        if self.back == "low_twintails":
            for s in (-1, 1):
                out += [self._mane(f"fall{s + 1}", curve([(s * x, y, *r) for x, y, *r in [(92, 82, Q), (118, 84), (140, 132), (134, 190), (112, 244, Q), (100, 226, Q), (84, 240, Q), (88, 178), (86, 126)]])), self._p(f"tie{s + 1}", place(soft([(-17, -10), (17, -10), (17, 10), (-17, 10)], 7), s * 106, 90, rotation=s * -12), self.accent)]
        elif self.back in ("braids", "side_braid"):
            one = self.back == "side_braid"
            for s in ((-1 if self.turn > 0 else 1,) if one else (-1, 1)):
                way = [(104, 88, 21), (107, 116, 24), (107, 146, 25), (104, 176, 23), (99, 204, 20)] if one else [(108, 86, 17), (112, 110, 19), (113, 136, 19), (111, 161, 18), (107, 184, 16)]
                x, y, w = way[-1]
                out += [self._p(f"fallt{s + 1}", curve([(s * (x - 9), y + 12, Q), (s * (x + 9), y + 12, Q), (s * (x + 15), y + 40), (s * (x + 5), y + 56, Q), (s * (x - 3), y + 46, Q), (s * (x - 13), y + 54, Q), (s * (x - 14), y + 32)]), c)]
                for k, (x, y, w) in enumerate(way[::-1]):                      # each turn of the plait covers the one below, with a line where they cross
                    out += [self._p(f"fall{s + 1}{k}", place(curve([(-w, -10), (0, -20), (w, -10), (w * 0.9, 8), (0, 21), (-w * 0.9, 8)]), s * x, y), c), self._line(f"falll{s + 1}{k}", place(f"M{-w * 0.86:.1f} 7Q{-w * 0.2:.1f} 12 0 20Q{w * 0.2:.1f} 12 {w * 0.86:.1f} 7", s * x, y), ink(c), 4)]
                out.append(self._p(f"tie{s + 1}", place(soft([(-13, -8), (13, -8), (13, 8), (-13, 8)], 6), s * way[-1][0], way[-1][1] + 18), self.accent))
        return out

    def _veil(self) -> list[Element]:
        """The fringe that hides one eye: it is drawn over the face."""
        if self.fringe != "peek" or self.dome in (*BARE, "mohawk") or self._view in ("profile", "back"):
            return []
        return [self._mane("veil", curve([(74, -112, Q), (32, -66), (0, -6), (-24, 48), (-64, 96, Q), (-68, 74), (-78, 50, Q), (-88, 66), (-106, 82, Q), (-112, 30), (-116, -40), (-70, -122), (0, -140)]))]

    def _ears(self, skin: Any, line: Any) -> tuple[list[Element], list[Element]]:
        """Behind the head, over the hair of the back; and over the head. Those of people are behind: over it they are circles that cover the cheeks."""
        t = self.turn
        if self.kind == "person" and self._view in ("quarter", "profile"):     # the near one, between the hair and the edge of the face
            x, y = irasuto_views.ear(self)
            bare = {"stroke": skin_ink(self.skin), "stroke_width": 4.5} if self.dome in (*BARE, "buzz", "mohawk") else {}
            return [Ellipse(f"{self.id}_ear0", x=x, y=y, rx=21, ry=26, fill=skin, **bare)], []
        if self.kind == "person":
            under = self.dome not in (*BARE, "buzz", "mohawk")        # the hair at the sides covers a part
            wide = head_bend(self.head_shape)(1.0, 20.0)[0]
            at = lambda s: s * ((132 if under else 126) * wide - (3 if s * t < 0 else 20) * abs(t))          # the head hides the far one when it turns
            return [Ellipse(f"{self.id}_ear{s + 1}", x=at(s), y=26, rx=24, ry=27, fill=skin) for s in (-1, 1)], []
        x, back = t * -10, colour.shadow(self.skin, 0.12)
        inner = colour.mix(self.skin, "#f28d92", 0.6)
        both = lambda name, pts, c: [self._p(f"{name}{s + 1}", curve([(s * px + x, y, *r) for px, y, *r in pts]), c) for s in (-1, 1) if name != "ein" or self._view != "back"]
        if self.kind in ("cat", "fox"):
            tall = -196 if self.kind == "cat" else -214
            return [*both("ear", [(22, -138, Q), (66, tall + 34), (87, tall - 4, Q), (104, tall + 44), (117, -66, Q)], skin), *both("ein", [(54, -132, Q), (86, tall + 32, Q), (108, -84, Q)], inner if self.kind == "cat" else "#5a3a2c")], []
        if self.kind == "rabbit":
            return [*both("ear", [(16, -120, Q), (22, -220), (52, -300), (88, -290), (92, -210), (72, -110, Q)], skin), *both("ein", [(40, -140), (42, -220), (58, -272), (72, -262), (72, -200), (60, -136)], inner)], []
        if self.kind == "bear":
            return [*[Ellipse(f"{self.id}_ear{s + 1}", x=s * 88 + x, y=-122, rx=38, fill=skin) for s in (-1, 1)], *[Ellipse(f"{self.id}_ein{s + 1}", x=s * 88 + x, y=-120, rx=21, fill=colour.light(self.skin, 0.35)) for s in (-1, 1) if self._view != "back"]], []
        if self.kind == "dog":
            return [], both("ear", [(84, -128, Q), (126, -124), (158, -60), (156, 30), (130, 48), (108, 6), (102, -60)], colour.shadow(self.skin, 1.0, warm=True))
        steel = back                                                           # robot
        return [self._line("ant", f"M{x} -140V-186", steel, 9), Ellipse(f"{self.id}_antb", x=x, y=-196, rx=17, fill=self.accent), *[self._p(f"ear{s + 1}", soft([(s * 112 + x - 18, -18), (s * 112 + x + 18, -18), (s * 112 + x + 18, 44), (s * 112 + x - 18, 44)], 10), steel) for s in (-1, 1)]], []

    def _skull(self) -> str:
        if self.kind == "person" and self._view in ("quarter", "profile"):
            return irasuto_views.face(self)
        if self.head_shape is not FACES["classic"]:
            return skull(self.head_shape)
        if self.kind == "robot":
            return soft([(-116, -134), (116, -134), (122, 112), (-122, 112)], 46)
        wide = {"person": 1.0}.get(self.kind, 1.06)
        half = [(0, -152), (68, -134), (108, -80), (120, -4), (119, 46), (96, 94), (46, 117), (0, 121)]
        if self.kind != "person":
            half = [(x, y * 0.88 if y < 0 else y) for x, y in half]
        return curve([*[(x * wide, y) for x, y in half], *[(-x * wide, y) for x, y in half[-2:0:-1]]])

    def _shaded(self, rows: list, low: list[Element]) -> tuple[list[Element], list[Element]]:
        """The forehead that goes blue, down to under the eyes, with a paler band at its edge: on the skull, and on the ears that stand beside it."""
        if any(r.get("dusk") for _, r in rows):                                # a flat shadow with a straight edge, from the fringe to under the nose
            dark, i = colour.mix(self.skin, "#4d4766", 0.6), f"{self.id}_head"
            much, down = self._track(rows, "dusk", 0.0), "M-190 -240H190V34L96 42L60 34L24 44L-18 35L-58 45L-98 34L-190 42Z"
            first = [Group(f"{i}_dusk", opacity=much, clip=Path(f"{i}_duskc", d=self._skull()), children=[self._p("dusk", down, dark)])]
            sides = [Group(f"{i}_dusk_e{k}", opacity=much, clip=Ellipse(f"{i}_dusk_c{k}", x=e.x, y=e.y, rx=e.rx, ry=e.ry), children=[self._p(f"dusk_e{k}", down, dark)]) for k, e in enumerate(low) if isinstance(e, Ellipse)] if self.kind == "person" else []
            on, ears = self._shaded([(t, {**r, "dusk": 0}) for t, r in rows], low)
            return [*first, *on], [*sides, *ears]
        if not any(r.get("shade") for _, r in rows):
            return [], []
        i, much = f"{self.id}_head", self._track(rows, "shade", 0.0)
        blue, band = (colour.mix(self.skin, "#5f97d8", k) for k in (0.72, 0.4))
        edge = lambda y: f"M-190 -240H190V{y + 2}C120 {y + 20} 84 {y + 12} 52 {y + 3}S-26 {y - 7} -58 {y + 5}S-130 {y + 18} -190 {y + 2}Z"
        on = [Group(f"{i}_shade", opacity=much, clip=Path(f"{i}_shadec", d=self._skull()), children=[self._p("shade1", edge(29), band), self._p("shade2", edge(18), blue)])]
        if self.kind != "person":                                              # ears on top of the head go blue whole
            for e in low:
                for ear in (c for c in e.iter() if re.search(r"_ear\d$", c.id)):
                    ear.fill = self._tinted([(t, {"tint": "#5f97d8", "flush": 1.16 * r.get("shade", 0)}) for t, r in rows])
            return on, []
        return on, [Group(f"{i}_shade_e{k}", opacity=much, clip=Ellipse(f"{i}_shade_c{k}", x=e.x, y=e.y, rx=e.rx, ry=e.ry), children=[self._p(f"shade_e{k}{n}", edge(y), c) for n, (y, c) in enumerate(((29, band), (18, blue)))]) for k, e in enumerate(low) if isinstance(e, Ellipse)]

    def _strays(self, rows: list) -> list[list[Element]]:
        """Loose hairs: one on the forehead and one that sticks out, over the head; and another behind it, or lower down in long hair."""
        cap, back = self.dome, self.back
        if cap in (*BARE, "buzz") or not ("messy" in self.extras or any(r.get("stray") for _, r in rows)):
            return [[], []]
        on = 1.0 if "messy" in self.extras else switch([(t, "y" if r.get("stray") else "n") for t, r in rows], "y")
        low = 112 if back in ("bob", "medium", "long", "wavy", "half_up", "wolf", "curly") else -8
        ways = ([(-40, -92), (-34, -66), (-16, -46)], [(-116, -52), (-132, -26), (-154, -16)], [(114, low - 26), (132, low), (156, low + 4)])
        hair = [self._p(f"loose{k}", tube(w, (9, 7, 5)), self.hair_color) for k, w in enumerate(ways)]
        return [[Group(f"{self.id}_stray{n}", opacity=on, children=part)] for n, part in enumerate((hair[:2], hair[2:]))]

    def _head3(self, duration: float, tilt: Any) -> tuple[Group, Group | None]:
        i, k, rows = f"{self.id}_head", self.head_size, self._rows()
        view, person = self._view, self.kind == "person"
        bone: list[Element] = []
        if view == "front" or not person:
            behind, over = (self._fitted(part) for part in self._hair3())
        else:                                                                  # the back of the head goes under the ear
            behind, bone, over = (self._fitted(part, n == 1) for n, part in enumerate(irasuto_views.hair(self)))
        skin, line = self._tinted(rows), self._tinted(rows, skin_ink)
        low, high = self._ears(skin, line)
        if self._alive:
            behind, bone, over = (self._alive.hair(part) for part in (behind, bone, over))
            low, high = self._alive.ears(low), self._alive.ears(high)
        drop = 0 if self.kind in ("person", "robot") else 16
        low, high = ([Group(f"{i}_{n}", y=drop, children=e)] if e and drop else e for n, e in (("low", low), ("high", high)))
        dusk, dusk_ears = self._shaded(rows, low)
        mass: list[Element] = [*bone, *low, *dusk_ears, *self._edge("skull_w", self._skull(), self.skin), self._p("skull", self._skull(), skin), *on_skull(i, [m for m in (() if self.unknown else self.marks) if view in ("front", "quarter") or m == "shine" or m == "stubble" and view == "profile"], self.head_shape, self.skin, line, self.turn, self.head_shape.eyes - self.head_shape.near)]
        fx = FX[view] if person and view != "front" else self.turn * 24
        if view == "back" and not person:
            pass
        elif self.kind == "robot":
            mass.append(self._p("panel", place(soft([(-92, -72), (92, -72), (94, 88), (-94, 88)], 36), fx * 0.6, 0), "#eef5f8"))
        elif self.kind != "person":
            m = "#fff6ea" if self.kind != "rabbit" else colour.light(self.skin, 0.5)
            mass.append(self._p("muzzle", place(curve([(0, 22), (40, 34), (52, 66), (32, 96), (0, 102), (-32, 96), (-52, 66), (-40, 34)]), fx, 0), m))
        mass += dusk
        loose = self._strays(rows) if view in ("front", "quarter") else [[], []]
        over, behind = [*over, *self._fitted(loose[0])], [*behind, *self._fitted(loose[1])]
        top: list[Element] = [Group(f"{i}_over", x=self.turn * 5 if view == "front" or not person else 0, children=over)] if over else []
        x: list[Element] = []
        if "beard" in self.extras and view != "back":                                             # over the red of the cheeks, under the hair
            top[:0] = bent([self._p("beard", curve([(-119, 16, Q), (-118, 62), (-92, 112), (0, 142), (92, 112), (118, 62), (119, 16, Q), (84, 50), (40, 42), (0, 38), (-40, 42), (-84, 50)]), self.hair_color)], head_bend(self.head_shape, True) if self.face_name != "classic" else lambda x, y: (x, y))
        if "cap" in self.extras:
            x += [self._p("cap", curve([(-126, -64, Q), (-116, -128), (-60, -176), (0, -186), (60, -176), (116, -128), (126, -64, Q), (0, -84)]), self.tint("cap")), self._p("capv", place(curve([(-86, -84, Q), (0, -98), (86, -84, Q), (104, -48), (60, -38), (0, -46), (-60, -38), (-104, -48)]), fx * 1.6, 0), ink(self.tint("cap"))), Ellipse(f"{i}_capb", y=-186, rx=11, ry=8, fill=ink(self.tint("cap")))]
        if "beanie" in self.extras:
            x += [self._p("bea", curve([(-126, -66, Q), (-118, -132), (-60, -182), (0, -192), (60, -182), (118, -132), (126, -66, Q)]), self.tint("beanie")), self._p("bean", soft([(-134, -98), (134, -98), (136, -52), (-136, -52)], 18), ink(self.tint("beanie"))), Ellipse(f"{i}_beap", y=-200, rx=28, ry=26, fill=colour.light(self.tint("beanie"), 0.7))]
        if "crown" in self.extras:
            x.append(self._p("crown", soft([(-62, -136), (-74, -222), (-34, -184), (0, -236), (34, -184), (74, -222), (62, -136)], 7), "#f6c544"))
        if "bow" in self.extras:
            loop_ = curve([(0, 0, Q), (26, -34), (58, -32), (56, 26), (26, 22)])
            x.append(Group(f"{i}_bow", x=78, y=-134, rotation=24, children=[self._p("bow1", loop_ + place(loop_, 0, 0, sx=-1, sy=1), self.tint("bow")), Ellipse(f"{i}_bowk", rx=13, ry=15, fill=ink(self.tint("bow")))]))
        phones = "headset" if "headset" in self.extras else "headphones"
        if phones in self.extras:
            x += [self._line("hpb", "M-128 6C-150 -210 150 -210 128 6", ink(self.tint(phones)), 17), *[self._p(f"hp{s + 1}", soft([(s * 130 - 24, -22), (s * 130 + 24, -22), (s * 130 + 24, 66), (s * 130 - 24, 66)], 22), self.tint(phones)) for s in (-1, 1)]]
        if "earrings" in self.extras:
            x += [Ellipse(f"{i}_er{s + 1}", x=s * 124, y=60, rx=8, fill="#fff3c9" if self.tint("earrings") == self.top_color else self.tint("earrings")) for s in (-1, 1)]
        if "hairband" in self.extras:
            x.append(self._line("hbd", "M-121 -46C-116 -190 116 -190 121 -46", self.tint("hairband"), 15))
        if "flower" in self.extras:
            x.append(Group(f"{i}_flw", x=86, y=-116, rotation=12, children=[*[Ellipse(f"{i}_fl{k}", x=24 * math.sin(k * 1.2566), y=-24 * math.cos(k * 1.2566), rx=18, ry=18, fill=self.tint("flower")) for k in range(5)], Ellipse(f"{i}_flc", rx=11, fill="#ffe08a")]))
        if person and view != "front":
            x = irasuto_views.extras(self, x)
        if person and "headset" in self.extras and view != "back":
            x += wardrobe.mic(self, view, irasuto_views.EAR.get(view, (-130, 0)))
        if wardrobe.HATS.keys() & set(self.extras):
            x += wardrobe.headgear(self, view if person else "front", fx)
        if person and self.drawn:
            x += wardrobe.own(self, "head", view, fx)
            behind = [*wardrobe.own(self, "behind", view, fx), *behind]
        x = self._fitted(x)
        x = self._alive.jewels(x) if self._alive else x
        ahead_x = self._head_turn(5.0) if view == "front" or not person else 0.0          # what is on the skull goes a part of the way with the face
        for e in top[-1:] if over else ():
            e.x = total(e.x, ahead_x)
        face, cheeks = self._apart(self._features(duration, rows, line, fx))
        if view == "back":                                                     # nobody has it there
            face.children, cheeks.children = [], []
        if self.unknown:
            face.children, cheeks.children = wardrobe.question(self, view, fx, self.id), []
        if aura := self._effects(rows, True):                                  # what burns behind the head
            behind = [*aura, *behind]
        signs = self._effects(rows)
        if view == "back":
            signs = [e for e in signs if e.id.rpartition("_")[2] not in ("tears", "tear", "gloom", "chill")]
        elif view == "profile" and person:                                     # only on the cheek that is seen
            for e in signs:
                e.children = [c for c in e.children if not re.search(r"_fx_(tears_[sd]|tear_d|chill_d)0$", c.id)]
        kids = [Group(f"{i}_mass", children=mass, finish=self._brush(1)), cheeks, *([Group(f"{i}_top", children=[*top, *high, *x], finish=self._brush(3))] if [*top, *high, *x] else []), face, *([Group(f"{i}_veil", x=total(self.turn * 5, ahead_x) if view == "front" else 14, children=veil, finish=self._brush(3))] if (veil := self._fitted(self._veil())) else []), *signs]
        chin = self.crown
        ahead = {"quarter": 4.0, "profile": 8.0}.get(view, 0.0)
        head = Group(i, x=ahead, y=-196, rotation=tilt, children=[Group(f"{i}_in", y=chin + 196, children=kids).scale(k)])
        return head, Group(f"{i}_back", x=ahead, y=-196, rotation=tilt, children=[Group(f"{i}_bin", y=chin + 196, children=behind, finish=self._brush(4)).scale(k)]) if behind else None

    def _head_turn(self, px: float) -> Any:
        """How far the face goes to the side to which they look: the head follows the eyes."""
        s, life = self._sight, min(1.0, self.life)
        return Fn(lambda t: px * life * s.head(t)[0]) if s and px and life else 0.0

    def _watches(self, ks: Sequence[tuple[float, tuple]]) -> Sight | None:
        """Where they look in the view that is being drawn: what was said with `gaze` and `look_at`, and the thing that a gesture shows. Its left and right are those of the drawing, that can be a mirror."""
        flip = -1.0 if self._mirrored else 1.0
        fixed = lambda x, y: lambda t: (x, y)
        rows: list[tuple[float, Any]] = [(t, fixed(flip * x, y)) for t, x, y in self.looks]
        for at, until, thing in self.sights:
            to = self._toward(thing)
            rows.append((at, lambda t, to=to: (flip * to(t)[0], to(t)[1])))
            if until is not None and not any(at < a <= until for a, *_ in (*self.looks, *self.sights)):
                rows.append((until, max((r for r in rows[:len(self.looks)] if r[0] <= at), key=lambda r: r[0], default=(0, fixed(0.0, 0.0)))[1]))
        if self.known is KINDS and self.life and not self.looks and not self.views and not self.meals and not any(f.get("look") for _, f in self.feelings):
            starts = sorted(t for t, _ in ks)
            shows = [(t, GLANCES[n], 1.0 if g[1] in self._named and self._named[g[1]] == n else -1.0) for t, g in self.gestures for n in {self._named.get(a) for a in g if a is not None} if n in GLANCES and t > 0.2]
            shows += [(h["at"] + 0.06, (0.5, 0.6), 0.0 if h["side"] == 2 else 1.0 if h["side"] else -1.0) for h in self.holds if h["at"] > 0.2 and "meal" not in h]
            for t, (x, y), side in shows:                                      # the eyes, before the hand; and back to us
                end = min(t + 1.05, next((s for s in starts if s > t + 0.4), math.inf))
                if not any(a < end and (u is None or u > t - 0.2) for a, u, _ in self.sights):
                    rows += [(t - 0.13, fixed(side * x, y)), (end, fixed(0.0, 0.0))]
        return Sight(rows) if rows else None

    def _eyes(self, rows: list[tuple[float, dict]], duration: float) -> tuple[Anim | None, Anim, Anim]:
        """As in `Character`, with what they look at, and a blink when the eyes go far."""
        s = self._sight
        if s is None:
            return super()._eyes(rows, duration)
        shut, _, _ = super()._eyes([*rows, *((t, {}) for t in s.jumps() if t < duration and all(abs(t - r) > 0.3 for r, _ in rows))] if self.life else rows, duration)
        return shut, Fn(lambda t: s.eyes(t)[0]), Fn(lambda t: s.eyes(t)[1])

    def _fitted(self, els: list[Element], skin: bool = False) -> list[Element]:
        """Hair, hats and ribbons, drawn for the classic head, on this one. The stripes stay straight."""
        return els if self.face_name == "classic" else bent(els, head_bend(irasuto_views.shape(self), skin, close=self.dome == "buzz"), lambda e: bool(re.search(r"_b\d$", e.id)))

    def _apart(self, face: Group) -> tuple[Group, Group]:
        """The face without its cheeks, and the cheeks: they go under the hair and never out of the skull."""
        red = [e for e in face.children if re.search(r"_(ck\d|rosy|hc\d.*)$", e.id)]
        face.children = [e for e in face.children if e not in red]
        i = f"{self.id}_cheeks"
        return face, Group(i, clip=Path(f"{i}_c", d=self._skull()), children=[Group(f"{i}_in", x=face.x, y=face.y, children=red, finish=self._brush(2, 0.5))])

    def _features(self, duration: float, rows: list, line: Any, fx: float) -> Group:
        """Cheeks, eyes, brows, nose and mouth. The whole face goes a little to where it looks."""
        i, beast, shape = f"{self.id}_face", self.kind != "person", self.head_shape
        gap = shape.gap
        shut, gx, gy = self._eyes(rows, duration)
        lx, ly = total(gx, self._track([(t, {"look": r.get("look", (0, 0))[0]}) for t, r in rows], "look", 0.0)), total(gy, self._track([(t, {"look": r.get("look", (0, 0))[1]}) for t, r in rows], "look", 0.0))
        nod = Fn(lambda t: 10.0 * self._sight.head(t)[1] * self.life) if self._sight and self._view != "profile" and self.life else 0.0
        g = Group(i, x=total(fx, scaled(lx, 4.0), self._head_turn({"front": 15.0, "quarter": 7.0}.get(self._view, 0.0))), y=total(scaled(ly, 3.0), shape.eyes, nod), finish=self._brush(2, 0.5))
        much = total(0.44 if not beast else 0.36, self._track(rows, "blush", 0.0))
        red = colour.mix(self.skin, "#f2524a", 0.72) if self.kind != "robot" else "#f59a9a"
        locks = self.locks == "long"                               # they leave less face for the cheeks
        for s in (-1, 1):
            g.add(Ellipse(f"{i}_ck{s + 1}", x=s * (58 if locks else 82) * (shape.w[2] + shape.w[3]) / 2 - self.turn * (24 if locks else 4), y=34, rx=(30 if locks else 43) * shape.cheeks, ry=36 * shape.cheeks, fill=Gradient(((0, red, 0.95), (0.45, red, 0.6), (1, red, 0)), radial=True), opacity=much))
        if any(r.get("rosy") for _, r in rows):
            w = 62 if locks else 100
            g.add(Path(f"{i}_rosy", d=curve([(-w, 36), (-w * 0.66, 18), (0, 27), (w * 0.66, 18), (w, 36), (w * 0.66, 55), (0, 45), (-w * 0.66, 55)]), fill=colour.mix(self.skin, "#ee4f48", 0.5), opacity=self._track(rows, "rosy", 0.0)))
        for s in (-1, 1) if any(r.get("hatch") or r.get("rosy") for _, r in rows) else ():
            on = switch([(t, "y" if r.get("hatch") or r.get("rosy") else "n") for t, r in rows], "y")
            g.add(*[self._line(f"hc{s + 1}{k}", f"M{s * (58 if locks else 76) + 9 * k} 22L{s * (58 if locks else 76) + 9 * k + 1} 42", colour.mix(self.skin, "#d2563f", 0.55), 6, opacity=on) for k in (-1, 1)])
        if any(r.get("bags", 0) > 1 for _, r in rows):
            on = switch([(t, "y" if r.get("bags", 0) > 1 else "n") for t, r in rows], "y")
            g.add(*[self._line(f"bagb{s + 1}", f"M{s * gap - 20:g} 20Q{s * gap:g} 35 {s * gap + 20:g} 20", colour.mix(self.skin, "#6d5648", 0.62), 8, opacity=on) for s in (-1, 1)])
        if any(r.get("bags") == 1 for _, r in rows):
            on = switch([(t, "y" if r.get("bags") == 1 else "n") for t, r in rows], "y")
            g.add(*[self._line(f"bag{s + 1}", f"M{s * gap - 15:g} 21Q{s * gap:g} 29 {s * gap + 15:g} 21", colour.mix(self.skin, "#8a5a5a", 0.5), 4, opacity=on) for s in (-1, 1)])
        g.add(*marks(i, self.marks, self.skin, line, gap, self.mouth_y))
        brow = "#8d8a88" if self.age == "elder" else (colour.mix(self.hair_color, "#33060c", 0.55) if self.vivid else colour.mix(self.hair_color, "#a87a3c", 0.62)) if not beast else colour.shadow(self.skin, 1.3)
        for side, s in enumerate((-1, 1)):
            modes = [(t, (r.get("eyes", "dot")[side] if isinstance(r.get("eyes"), tuple) else r.get("eyes", "dot"))) for t, r in rows]
            eye = Group(f"{i}_e{side}", x=total(s * gap, scaled(lx, 5.0)), y=scaled(ly, 4.0))
            for m in dict.fromkeys(m for _, m in modes):
                one = Group(f"{i}_e{side}_{m}", opacity=switch(modes, m), children=(EYES[self.eyes][0] if m == "dot" else EYES3[m])(f"{i}_e{side}_{m}", s, self.eye_color, self.woman))
                if m != "dot" and EYES[self.eyes][1] != 1:
                    one.scale(EYES[self.eyes][1])
                if shut is not None and m in ("dot", "open", "wide", "shiny", "half", "lidded", "awed", "pleading", "glare", "hollow", "money"):
                    one.scale_y = scaled(shut, -0.88 * at_(one.scale_y, 0), at_(one.scale_y, 0))
                eye.add(one)
            g.add(eye.scale(self.more["eyes"]) if "eyes" in self.more else eye)
            says_ = switch([(t, "n" if r.get("bold") or r.get("browless") or beast and not r.get("angle") else "y") for t, r in rows], "y")
            if any(r.get("bold") for _, r in rows):                            # as thick and as black as the eyes
                g.add(Path(f"{i}_bb{side}", opacity=switch([(t, "y" if r.get("bold") else "n") for t, r in rows], "y"), x=s * (gap + 1), y=total(-37, self._track(rows, "brow", 0.0, side)), rotation=scaled(self._track(rows, "angle", 0.0, side), -s), d=tube([(-s * 15, 1), (0, -2.5), (s * 15, 1)], (8, 9, 8)), fill=self.eye_color))
            if self.kind != "robot":
                g.add(Path(f"{i}_b{side}", opacity=says_, x=s * (gap + 1), y=total(-39 + BROWS[self.brows][1], self._track(rows, "brow", 0.0, side)), rotation=scaled(self._track(rows, "angle", 0.0, side), -s), d=BROWS[self.brows][0](s), fill=brow))
        if self.kind == "person" and self.nose == "triangle":
            g.add(self._p("nose", soft([(0, 25), (8.5, 38), (-8.5, 38)], 3), "#c93350"))
        elif self.kind == "person" and NOSES[self.nose]:
            g.add(Group(f"{i}_nose", y=-shape.near / 2, children=NOSES[self.nose](i, self.skin, line)))
        elif self.kind == "person":
            g.add(Ellipse(f"{i}_n", y=32, rx=4.2, ry=3.6, fill=colour.mix(self.skin, "#8a2f22", 0.68)))
        elif self.kind != "robot":
            g.add(self._p("nose", place(curve([(-13, -6), (0, -9), (13, -6), (8, 4), (0, 9), (-8, 4)]), 0, 38), "#4a302b" if self.kind != "rabbit" else "#d9607e"))
        if "glasses" in self.extras:
            c = self.colors.get("glasses") or ("#4a4a52" if self.accent == "#e0566a" else self.accent)
            g.add(*[Path(f"{i}_gl{s + 1}", x=s * (gap + 1), y=2, d=soft([(-34, -26), (34, -26), (34, 27), (-34, 27)], 22), fill="#ffffff2e", stroke=c, stroke_width=5.5) for s in (-1, 1)], self._line("glb", "M-11 -2Q0 -8 11 -2", c, 5.5), *[self._line(f"gls{s + 1}", f"M{s * (gap + 35):g} -4L{s * 108 * shape.w[2] - fx} -6", c, 5) for s in (-1, 1)])
        if "sunglasses" in self.extras:
            c = self.colors.get("sunglasses", "#3a3236")
            g.add(*[Path(f"{i}_sg{s + 1}", x=s * (gap + 1), y=1, d=place(soft([(-36, -23, 6), (36, -25, 8), (31, 23, 18), (-24, 25, 22)], 10), 0, 0, sx=s, sy=1), fill="#4a3c3ce0", stroke=c, stroke_width=5) for s in (-1, 1)], self._line("sgb", "M-10 -14Q0 -19 10 -14", c, 6), *[self._line(f"sgs{s + 1}", f"M{s * (gap + 36):g} -14L{s * 112 * shape.w[2] - fx} -10", c, 6) for s in (-1, 1)])
        if any(r.get("crease") for _, r in rows):
            g.add(*[self._line(f"cr{k + 1}", f"M{k * 8} {-42 + 3 * abs(k)}V{-28 - 2 * abs(k)}", colour.mix(self.skin, "#3f5674", 0.72), 4.5, opacity=switch([(t, "y" if r.get("crease") else "n") for t, r in rows], "y")) for k in (-1, 0, 1)])
        if "moustache" in self.extras:
            half = curve([(0, 0, Q), (14, -9), (36, 0), (48, 12, Q), (24, 13), (2, 9)])
            g.add(self._p("mous", place(half, 0, 46) + place(half, 0, 46, sx=-1, sy=1), self.hair_color))
        says, y = self._says(rows), self.mouth_y if shape.near else round(self.mouth_y)
        g.add(*[Group(f"{i}_m_{m}", y=y, opacity=switch(says, m), children=MOUTHS3[m](f"{i}_m_{m}")) for m in dict.fromkeys(m for _, m in says)])
        if "mask" in self.extras:
            g.add(*wardrobe.mask(self, i))
        if "goatee" in self.extras:
            g.add(self._p("gt", curve([(-24, self.mouth_y + 17, Q), (0, self.mouth_y + 13), (24, self.mouth_y + 17, Q), (22, self.mouth_y + 44), (0, self.mouth_y + 58), (-22, self.mouth_y + 44)]), self.hair_color))
        for e in g.children if self.more else ():                              # each one around its own middle
            n = e.id.removeprefix(f"{self.id}_").removeprefix("face_")
            k = self.more.get("nose" if n in ("n", "nose") else "mouth" if n.startswith("m_") else "brows" if re.fullmatch(r"bb?[02]", n) else "", 1.0)
            if k != 1:
                if n == "nose":
                    e.y = total(e.y, 26 * (1 - k))
                e.scale(k)
        done = lambda: irasuto_views.features(self, g, gap) if not beast and self._view in ("quarter", "profile") else None
        if "pacifier" in self.extras:
            g.add(Ellipse(f"{i}_pc", y=y + 2, rx=30, ry=19, fill=self.tint("pacifier")), Ellipse(f"{i}_pr", y=y + 13, rx=13, ry=14, fill=None, stroke=ink(self.tint("pacifier")), stroke_width=5.5), Ellipse(f"{i}_pk", y=y + 1, rx=10, ry=8, fill=ink(self.tint("pacifier"))))
        done()
        return g

    def _effects(self, rows: list, behind: bool = False) -> list[Element]:
        """The signs of the feelings: those over the head, or those that go behind it."""
        out = [Group(f"{self.id}_fx_{n}", opacity=switch([(t, n if n in _fxs(r) else "") for t, r in rows], n), children=EFFECTS3[n](f"{self.id}_fx_{n}", {"quarter": 32.0, "profile": 8.0}.get(self._view, self.turn * 24))) for n in dict.fromkeys(n for _, r in rows for n in _fxs(r)) if (n in AURAS) == behind]
        if self._even:                                                         # each mark by itself, so that its grain travels with it
            for e in (e for g in out for e in g.iter() if not isinstance(e, Group)):
                e.finish = self._brush(50, 0.5)
        return out

    # -- body -------------------------------------------------------------------
    def _trunk(self) -> tuple[str, float]:
        """Outline of what covers the chest, from the side that is drawn, and where it ends."""
        d, low = self._front_trunk()
        return bent_path(d, lambda x, y: irasuto_views.trunk(self, x, y)) if self._view in ("quarter", "profile") else d, low

    def _front_trunk(self) -> tuple[str, float]:
        b, robot, f = self.build, self.kind == "robot", self.fig
        low = {"suit": 34, "jacket": 30, "coat": 118, "hoodie": 26, "sweater": 18, "tee": 16, "polo": 16, "tank": 16, "onesie": 34, "dress": -18, "scrubs": 20, "chef": 24, "robe": 150}.get(self.top, 6 if self.top in ("shirt", "uniform") else 30)
        if f and not robot:
            down = [(x * b, y) for x, y in f.trunk if y < low - 14]
            hem = f.hem * HEMS.get(self.top, 1.0) * b
            rest = [(f.hem * b, 10), (f.hem * 0.62 * b, 44)] if self.top == "none" and f.detail == "belly" else [(f.hem * b, 4, Q)] if self.top == "none" else [*([(f.hem * 1.03 * b, 24)] if low > 100 else []), (hem, low, Q)]
            half = [(26 * f.neck, -206, Q), *down, *rest]
            return curve([*[(-x, *r) for x, *r in half], *reversed(half)]), low
        waist, hem = (50 if self.woman else 57) * b, {"coat": 80, "robe": 88, "dress": 52, "suit": 62}.get(self.top, 59) * b
        if self.kind != "person" and not robot:
            waist, hem = 62 * b, 60 * b
        half = [(26, -206, Q), (46 * b, -192), (57 * b, -160), (waist + 4, -90), (waist, -48), *([(hem - 8, 20)] if low > 100 else []), (hem, low, Q)]
        if self.top == "none":
            half = [(26, -206, Q), (48 * b, -190), (60 * b, -150), (64 * b, -60), (62 * b, 10), (36 * b, 40)]
        if robot:
            return soft([(-62 * b, -196), (62 * b, -196), (66 * b, 28), (-66 * b, 28)], 26), 28
        return curve([*[(-x, *r) for x, *r in half], *reversed(half)]), low

    def _torso3(self) -> list[Element]:
        d, low = self._trunk()
        c, line, white = self.top_color, ink(self.top_color), self.shirt_color
        cloth, f = c, self.fig
        if self.top == "tank":                                                 # the chest is of skin, and the cloth goes on it
            c = self.skin
        s = lambda name, path, w=4.5, col=None: self._line(name, path, col or line, w)
        inside: list[Element] = []
        over: list[Element] = []
        neck = self._p("neck", curve([(-24, -226, Q), (24, -226, Q), (30, -196, Q), (0, -176), (-30, -196, Q)]), self.skin)
        v = lambda y, w=30: f"M{-w} -212L0 {y}L{w} -212Z"
        collar = lambda name, col, edge: [Path(f"{self.id}_{name}{k + 1}", d=soft([(k * 4, -186), (k * 34, -212), (k * 42, -188), (k * 20, -166)], 4), fill=col, stroke=edge, stroke_width=3.5) for k in (-1, 1)]
        if self.top == "sweater":
            inside = [self._p("t_v", v(-156), white), s("t_hem", f"M-90 {low - 13}H90", 4)]
            over = [*collar("co", white, WHITE_LINE), s("t_vl", "M-37 -205L0 -152L37 -205", 5)]
        elif self.top == "tee":
            over = [self._p("t_n", curve([(-32, -212, Q), (0, -174), (32, -212, Q)]), self.skin), s("t_nl", "M-34 -203Q0 -158 34 -203", 5)]
        elif self.top == "polo":                                               # the collar is one line, up and down
            over = [s("t_nl", "M-46 -196L-24 -166L0 -184L24 -166L46 -196", 5.5)]
        elif self.top == "scrubs":
            over = [self._p("t_n", v(-162, 26), self.skin), s("t_nl", "M-31 -206L0 -158L31 -206", 7)]
            inside = [s("t_pk", "M18 -116H52V-82H18Z", 4.5)]
        elif self.top == "uniform":
            inside = [s("t_f", f"M0 -186V{low}", 4), *[s(f"t_p{k + 1}", f"M{k * 14} -132H{k * 46}V-98H{k * 14}ZM{k * 14} -121H{k * 46}", 4) for k in (-1, 1)], self._p("t_belt", f"M-210 {low - 20}H210V{low + 4}H-210Z", "#3a3236"), self._p("t_bk", soft([(-13, low - 20), (13, low - 20), (13, low + 1), (-13, low + 1)], 3), "#f0c14a")]
            over = [*collar("co", line if not pale(c) else c, line), *[self._p(f"t_s{k + 1}", soft([(k * 34, -200), (k * 56, -190), (k * 54, -178), (k * 32, -188)], 3), line) for k in (-1, 1)]]
        elif self.top == "chef":
            inside = [s("t_f", f"M30 -186Q34 -120 30 {low}", 4.5), *[Ellipse(f"{self.id}_t_b{k}", x=(-16, 16)[k % 2], y=-150 + 36 * (k // 2), rx=5, fill=line if not pale(c) else "#8f8a88") for k in range(8)]]
            over = [self._p("t_n", soft([(-36, -214), (36, -214), (34, -188), (0, -176), (-34, -188)], 6), c), s("t_nl", "M-37 -208L-34 -188L0 -174L34 -188L37 -208", 5)]
        elif self.top == "robe":
            inside = [s("t_f", f"M0 -150V{low}", 4.5), *[s(f"t_l{k + 1}", f"M{k * 42} -150Q{k * 40} -20 {k * 56} {low}", 4.5) for k in (-1, 1)]]
            over = [Path(f"{self.id}_co{k + 1}", d=soft([(k * 2, -190), (k * 32, -208), (k * 30, -182), (k * 20, -128), (k * 3, -134)], 4), fill=white, stroke=WHITE_LINE, stroke_width=3.5) for k in (-1, 1)]
        elif self.top == "shirt":
            inside = [s("t_f", f"M0 -186V{low}", 4), *[Ellipse(f"{self.id}_t_b{k}", x=9, y=-150 + 42 * k, rx=4, fill=line) for k in range(4) if "tie" not in self.extras]]
            over = collar("co", colour.light(c, 0.35) if not pale(c) else c, line)
        elif self.top in ("suit", "coat"):
            deep = -92 if self.top == "suit" else -112
            inside = [self._p("t_v", v(deep, 32), white)]
            if self.top == "suit" and not self.woman or "tie" in self.extras:
                inside.append(self._p("tie_", soft([(-10, -192), (10, -192), (6, -176), (14, -112), (0, -92), (-14, -112), (-6, -176)], 3), self.tint("tie")))
            inside += [s("t_f", f"M0 {deep}V{low}", 4.5), *[Ellipse(f"{self.id}_t_b{k}", x=10, y=deep + 22 + 34 * k, rx=4.5, fill=line) for k in range(2 if self.top == "suit" else 4)], *[s(f"t_p{k + 1}", f"M{k * 24} -8H{k * 48}", 4.5) for k in (-1, 1)]]
            over = [*collar("co", white, WHITE_LINE), *[s(f"t_l{k + 1}", f"M{k * 33} -206L{k * 46} -158L{k * 32} -154L0 {deep}", 5) for k in (-1, 1)]]
        elif self.top == "jacket":
            inside = [self._p("t_v", curve([(-26, -214, Q), (26, -214, Q), (24, -100), (27, 60, Q), (-27, 60, Q), (-24, -100)]), white), *[s(f"t_l{k + 1}", f"M{k * 27} -206L{k * 42} -164L{k * 26} -150Q{k * 23} -60 {k * 27} 40", 5) for k in (-1, 1)]]
            over = [self._p("t_n", curve([(-25, -214, Q), (0, -180), (25, -214, Q)]), self.skin)]
        elif self.top == "hoodie":
            inside = [s("t_pk", f"M-36 {low}L-26 -36H26L36 {low}", 4.5)]
            over = [self._p("t_hd", curve([(-54, -198), (-34, -218), (0, -206), (34, -218), (54, -198), (28, -168), (0, -158), (-28, -168)]), line), self._p("t_n", curve([(-28, -214, Q), (0, -182), (28, -214, Q)]), self.skin), s("t_c1", "M-14 -164V-122", 5, white), s("t_c2", "M14 -164V-128", 5, white)]
        elif self.top == "dress":
            over = [self._p("t_n", curve([(-30, -212, Q), (0, -170), (30, -212, Q)]), self.skin), s("t_nl", "M-33 -203Q0 -152 33 -203", 5)]
        elif self.top == "tank":
            shirt = curve([(-28, -224, Q), (-43, -224, Q), (-44, -164), (-74, -112, Q), (-96, 70, Q), (96, 70, Q), (74, -112, Q), (44, -164), (43, -224, Q), (28, -224, Q), (26, -178), (0, -152), (-26, -178)])
            inside = [Path(f"{self.id}_t_tk", d=shirt, fill=cloth, **({"stroke": line, "stroke_width": 4} if pale(cloth) else {}))]
        elif self.top == "onesie":
            over = [self._p("t_n", curve([(-30, -212, Q), (0, -176), (30, -212, Q)]), self.skin), s("t_nl", "M-32 -204Q0 -162 32 -204", 6), *[Ellipse(f"{self.id}_t_b{k}", y=-138 + 40 * k, rx=5.5, fill=line) for k in range(4)]]
        elif self.kind == "robot":
            inside = [self._p("t_pn", soft([(-36, -134), (36, -134), (36, -66), (-36, -66)], 12), "#eef5f8"), *[Ellipse(f"{self.id}_t_b{k}", x=-20 + 20 * k, y=-100, rx=7, fill=(self.accent, "#f6c544", "#7fc08a")[k]) for k in range(3)]]
        else:
            m = {"rabbit": 0, "cat": 1, "fox": 1}.get(self.kind, 0)
            inside = [self._p("t_bl", curve([(0, -160), (36, -120), (40, -40), (0, 4), (-40, -40), (-36, -120)]), "#fff6ea")] if m else []
            over = [s("t_nk", "M-44 -192Q0 -166 44 -192", 5, skin_ink(self.skin))]
        if "tie" in self.extras and self.top in ("shirt", "uniform"):                       # a whole one: the knot and the blade
            over += [self._p("tie_", soft([(-7, -172), (7, -172), (19, -62), (0, -24), (-19, -62)], 3), self.tint("tie")), self._p("tiek", soft([(-13, -190), (13, -190), (8, -165), (-8, -165)], 4), self.tint("tie"))]
        elif "tie" in self.extras and self.top not in ("suit", *LONG):
            over.append(self._p("tie_", soft([(-10, -178), (10, -178), (6, -164), (14, -96), (0, -78), (-14, -96), (-6, -164)], 3), self.tint("tie")))
        if "scarf" in self.extras:
            over += [self._p("sc2", soft([(10, -186), (40, -190), (46, -104), (16, -100)], 6), ink(self.tint("scarf"))), self._p("sc1", soft([(-56, -212), (56, -212), (58, -176), (0, -164), (-58, -176)], 18), self.tint("scarf"))]
        if "suspenders" in self.extras:
            inside += [self._line(f"su{k + 1}", f"M{k * 36} -214L{k * 34} 60", self.tint("suspenders"), 11) for k in (-1, 1)]
        if "necklace" in self.extras:
            gold = self.tint("necklace") if self.tint("necklace") != "#e0566a" else "#fff8ea"
            over += [Ellipse(f"{self.id}_nk{k}", x=35 * math.sin(a), y=-204 + 34 * math.cos(a), rx=5.6, fill=gold, stroke=WHITE_LINE if pale(gold) else ink(gold), stroke_width=2.4) for k, a in enumerate(math.radians(-78 + 19.5 * n) for n in range(9))]
        if "bib" in self.extras:
            over.append(Path(f"{self.id}_bib", d=curve([(-36, -206, Q), (0, -194), (36, -206, Q), (56, -160), (40, -104), (0, -90), (-40, -104), (-56, -160)]), fill=colour.light(self.tint("bib"), 0.72), stroke=self.tint("bib"), stroke_width=5))
        if "backpack" in self.extras:
            over += [self._line(f"st{k + 1}", f"M{k * 40} -200Q{k * 34} -140 {k * 46} -84", self.tint("backpack"), 13) for k in (-1, 1)]
        if "vest" in self.extras:
            inside += wardrobe.vest(self, low)
        over += wardrobe.gear(self)
        view = self._view
        if view == "back" and self.kind == "person":
            inside, over = irasuto_views.behind_clothes(self, low, line)
            neck = self._p("neck", curve([(-24, -226, Q), (24, -226, Q), (30, -196, Q), (0, -184), (-30, -196, Q)]), self.skin)
            f = None
        elif view == "back":
            inside, over = [], []
        if f:
            tie = lambda e: "_tie" in e.id
            neck, inside, over = bent([neck], body_bend(f))[0], bent(inside, body_bend(f), tie), bent(over, body_bend(f), tie)
            inside += self._flesh(line if self.top != "none" else skin_ink(self.skin), low)
        if view != "back":
            over = [*wardrobe.emblem(self, f.trunk[2][0] if f else 57), *over]
        if "apron" in self.extras and view != "back":
            over += self._apron()
        if view in ("quarter", "profile"):
            inside, over = irasuto_views.dressed(self, inside), irasuto_views.dressed(self, over)
            neck = self._p("neck", place(irasuto_views.neck(self), 0, 0, sx=f.neck if f else 1, sy=1), self.skin)
        over = wardrobe.legible(self, over)
        if view != "back":
            over += wardrobe.own(self, "chest", view)
        if self.pattern != "none" and self.top != "none":                     # it is not bent with the body: the dots stay round
            weave = wardrobe.printed(f"{self.id}_torso", self.pattern, self.top_color, self.pattern_color, 210, -228, low + 30)
            shirt = next((n for n, e in enumerate(inside) if e.id.endswith("_t_tk")), None)
            inside = [*weave, *inside] if shirt is None else [*inside[:shirt + 1], Group(f"{self.id}_t_tkp", clip=Path(f"{self.id}_t_tkc", d=inside[shirt].d), children=weave), *inside[shirt + 1:]]
        done = [neck, *self._edge("torso_w", d, c), self._cut("torso", d, c, *inside), *over]
        done = bent(done, self._leans) if self.lift[1] else done
        if not self._alive or self.meals or self.on_floor:
            return done
        for e in done:                                                         # what hangs inside the outline of the chest: a tie under a suit
            if isinstance(e, Group) and self.top not in LONG:
                e.children = self._alive.cloth(e.children)
        return self._alive.cloth(done)

    def _flesh(self, line: str, low: float) -> list[Element]:
        """What a body draws on the clothes that cover it."""
        s = lambda name, path, w=4.5: self._line(name, path, line, w)
        what, thin = self.fig.detail if self.fig else "", self.top in ("tee", "polo", "tank", "onesie", "sweater", "scrubs", "none")
        if what == "belly":
            under = s("fl_b", f"M-86 {min(low, 26) - 22:g}Q0 {min(low, 26) + 6:g} 86 {min(low, 26) - 22:g}", 4.5)
            pull = [s(f"fl_p{k}", f"M{x} {y}L{x + dx} {y + dy}", 4) for k, (x, y, dx, dy) in enumerate(((-16, -62, -26, -9), (-16, -52, -28, 5), (30, -62, 26, -9), (30, -52, 28, 5)))] if self.top in ("suit", "shirt") and "tie" not in self.extras else []
            return [under, *pull] if self.top != "suit" else pull
        if what == "bump":
            return [s("fl_b", "M-46 -30Q0 6 46 -30", 4.5)] if self.top not in LONG else []
        if what == "muscle" and thin:
            chest = [s(f"fl_c{k + 1}", f"M{k * 82} -128Q{k * 58} -96 {k * 6} -110", 5) for k in (-1, 1)]
            return [*chest, *([s("fl_m", "M0 -108V-6", 4.5), *[s(f"fl_a{k + 1}{n}", f"M{k * 8} {y}Q{k * 24} {y + 7} {k * 38} {y - 3}", 4) for k in (-1, 1) for n, y in enumerate((-72, -38))]] if self.top == "none" else [])]
        return []

    def _apron(self) -> list[Element]:
        """Over the chest and the legs, under the arms."""
        a, f, b = self.tint("apron"), self.fig, self.build
        w = (f.hem if f else 59) * b
        t = (min(f.trunk[1][0], 70) if f else 46) * 0.76 * b
        end = min(112.0, self.leg_px * 0.52)
        d = curve([(-t, -150, Q), (t, -150, Q), (t + 4, -96), (w + 5, -58, Q), (w + 10, end - 14), (w - 4, end, Q), (-w + 4, end, Q), (-w - 10, end - 14), (-w - 5, -58, Q), (-t - 4, -96)])
        line, edge = ink(a), {"stroke": WHITE_LINE, "stroke_width": 5} if pale(a) else {}
        return [*[self._line(f"aps{k + 1}", f"M{k * (t - 5):.1f} -148L{k * 32 * (f.neck if f else 1):.1f} -204", line, 9) for k in (-1, 1)], Path(f"{self.id}_ap", d=d, fill=a, **edge), self._line("apw", f"M{-w - 3:.1f} -54Q0 -46 {w + 3:.1f} -54", line, 5), self._line("app", f"M{-w * 0.5:.1f} -14H{w * 0.5:.1f}V22Q{w * 0.5:.1f} 36 {w * 0.34:.1f} 36H{-w * 0.34:.1f}Q{-w * 0.5:.1f} 36 {-w * 0.5:.1f} 22Z", line, 4.5)]

    def _hand(self, name: str, shape: str, side: int, up: bool, out: float = 0.0) -> list[Element]:
        """From the wrist at (0, 0) downwards; the thumb to `side`. out: only its contour, that much wider."""
        c, line = self.skin, skin_ink(self.skin)
        k = {"palm": 0.8, "chin": 0.74, "mouth": 0.61, "like": 0.7, "claw": 0.9, "ok": 0.91, "flat": 0.82, "blade": 0.86, "tucked": 0.5}.get(shape, 1.0)          # drawn large, and brought to the size of the fist and of the open hand
        turn = -side if shape == "mouth" else side                             # on a mouth its back is seen: the thumb is above and the fingers go across
        p = lambda n, d: Path(f"{name}_{n}", d=place(d, 0, 0, sx=turn * k, sy=k), fill=line if out else c, **({"stroke": line, "stroke_width": out} if out else {}))
        t = lambda n, pts, w: p(n, tube(pts, w))
        ball = BALL
        mitten = curve([(-15, -6), (-21, 14), (-17, 36), (0, 46), (17, 36), (21, 14), (15, -6)])
        return {
            "relaxed": lambda: [p("p", mitten), t("t", [(12, 8), (22, 18), (22, 30)], (14, 14, 11))],
            "lid": lambda: [p("p", mitten), t("t", [(-12, 8), (-23, 20), (-23, 34)], (14, 15, 12))],          # over an eye: its back is seen, so the thumb is on the other side
            "open": lambda: [p("p", curve([(-14, -6), (-23, 18), (-16, 38), (0, 42), (16, 38), (23, 18), (14, -6)])), *[t(f"f{k}", [(x * 0.7, 26), (x, y)], (17, 15)) for k, (x, y) in enumerate(((-24, 44), (-9, 54), (8, 54), (23, 45)))], t("t", [(10, 14), (26, 17), (35, 13)], (17, 16, 14))],
            "fist": lambda: [p("p", ball)],
            "hold": lambda: [p("p", ball)],
            "thumb": lambda: [p("p", ball), t("t", [(10, 12), (30, 8), (46, 6)], (20, 17, 14))],
            "point": lambda: [p("p", ball), t("f", [(9, 30), (11, 54), (12, 74)], (17, 15, 13))],
            "peace": lambda: [p("p", ball), t("f", [(8, 30), (15, 56), (21, 76)], (16, 15, 13)), t("g", [(-6, 30), (-9, 58), (-12, 78)], (16, 15, 13))],
            "nape": lambda: [p("p", ball)], "tucked": lambda: [p("p", ball)],          # tucked: under the other arm, which hides it
            **dict.fromkeys(GRIPS, lambda: [p("p", curve([(-14.5, -6), (-14.5, 6), (-14, 18), (0, 24), (14, 18), (14.5, 6), (14.5, -6)]))]),      # only the wrist: the fingers are in `_fingers`
            # open and bent, about to take something: the fingers together and the thumb make a C
            "claw": lambda: [p("p", curve([(-14, -6), (-25, 14), (-24, 36), (-4, 44), (18, 36), (22, 14), (14, -6)])), *[t(f"f{k}", pts, (22, 20, 17)) for k, pts in enumerate(([(-15, 28), (-21, 52), (-10, 74)], [(-10, 30), (-12, 56), (3, 76)]))], t("t", [(10, 14), (33, 22), (38, 44)], (21, 18, 15))],
            # from its edge, with the thumb behind: half of two hands that pray
            "blade": lambda: [p("p", curve([(-13, -6), (-16, 14), (-14, 44), (-6, 76), (2, 82), (10, 74), (15, 44), (16, 14), (13, -6)]))],
            # laid on a face, seen from its back: the thumb is on the other side
            "over": lambda: [p("p", curve([(-14, -6), (-23, 18), (-18, 38), (0, 43), (18, 38), (23, 18), (14, -6)])), *[t(f"f{k}", [(x * 0.7, 26), (x, y)], (18, 15)) for k, (x, y) in enumerate(((-20, 50), (-7, 58), (7, 57), (20, 48)))], t("t", [(-10, 14), (-26, 20), (-31, 34)], (18, 16, 14))],
            # stretched, with the fingers together
            "flat": lambda: [p("p", curve([(-14, -6), (-21, 14), (-20, 44), (-13, 74), (2, 82), (14, 72), (19, 44), (20, 14), (14, -6)])), t("t", [(12, 14), (27, 26), (29, 44)], (18, 15, 12))],
            # the ring of the thumb and the first finger stands beside the palm, so that its hole is seen
            "ok": lambda: [p("p", curve([(-14, -6), (-25, 12), (-24, 34), (-6, 43), (12, 40), (17, 20), (14, -6)])), t("t", [(8, 8), (36, 10), (52, 28), (49, 46)], (17, 14, 13)), t("i", [(6, 34), (17, 56), (36, 62), (49, 46)], (16, 14, 13)), *[t(f"f{k}", [(x * 0.6, 32), (x, y)], (16, 13)) for k, (x, y) in enumerate(((-33, 62), (-18, 76), (0, 80)))]],
            "three": lambda: [p("p", ball), *[t(f"f{k}", [(x * 0.5, 30), (x, y)], (16, 13)) for k, (x, y) in enumerate(((-19, 72), (0, 80), (19, 73)))]],
            "rock": lambda: [p("p", ball), t("f", [(12, 30), (17, 54), (20, 74)], (16, 15, 13)), t("g", [(-14, 30), (-20, 50), (-25, 66)], (15, 14, 12))],
            # the open hand that invites: larger, with fat fingers together at the root
            "palm": lambda: [p("p", curve([(-15, -6), (-29, 16), (-26, 42), (0, 50), (25, 42), (28, 16), (15, -6)])), *[t(f"f{k}", [(x * 0.62, 32), (x, y)], (22, 17)) for k, (x, y) in enumerate(((-29, 58), (-11, 69), (9, 69), (26, 58)))], t("t", [(8, 14), (32, 16), (42, 32)], (24, 21, 16))],
            # under a chin: the thumb to one side and the first finger, longer, to the other; the folded ones bulge below it
            "chin": lambda: [p("p", curve([(-15, -6), (-30, 2), (-36, 14), (-33, 22), (-42, 32), (-34, 50), (0, 50), (32, 52), (34, 24), (16, -6)])), t("t", [(8, 34), (30, 48), (42, 64)], (36, 28, 20)), t("f", [(-4, 38), (-30, 52), (-52, 66)], (36, 27, 21))],
            # on a mouth: three fingers go to one side, one over another, and the thumb to the other
            "mouth": lambda: [p("p", curve([(-15, -6), (-18, 14), (-36, 34), (-34, 64), (-4, 92), (30, 74), (36, 40), (18, 14), (16, -6)])), *[t(f"f{k}", [(-6, y0), (x, y)], (32, 25, 20)) for k, (y0, x, y) in enumerate(((76, -50, 101), (62, -65, 77), (48, -60, 52)))], t("t", [(8, 58), (38, 72), (54, 87)], (38, 29, 21))],
            # the thumb goes on where the arm ends, and the folded fingers bulge to one side
            "like": lambda: [p("p", curve([(-14, -6), (-28, 4), (-41, 12), (-37, 25), (-44, 35), (-36, 47), (-34, 58), (0, 62), (26, 55), (32, 26), (15, -6)])), t("t", [(12, 40), (17, 70), (28, 98)], (36, 28, 22))],
        }[_kind(shape)]()

    def _fingers(self, name: str, shape: str, s: int, out: float = 0.0) -> tuple[list[Element], list[Element]]:
        """The hand round a thing, behind it and in front of it. Its (0, 0) is the grip and it stays upright with the thing, whatever the arm does. Along x, positive goes to the axis of the body."""
        c, line = self.skin, skin_ink(self.skin)
        paint = lambda n, d: Path(f"{name}_{n}", d=place(d, 0, 0, sx=-s, sy=1), fill=line if out else c, **({"stroke": line, "stroke_width": out} if out else {}))
        half = float(shape.partition("@")[2] or 28)                            # from the middle of a phone to its edge
        # the ball of the fist and of the sign of peace, and at most a short finger as thin as those of that sign. A hand with its four fingers drawn was correct, and from another style
        ball = lambda x, y: place(BALL, x, y - 20, sx=0.92, sy=0.92)
        nubs = lambda *at: [tube([(x, y), (x + 0.1, y)], 14) for x, y in at]         # the fingers of a shut hand: three low bumps in its outline
        side = lambda x: nubs((x + 16, -14), (x + 20, 0), (x + 16, 14))
        R = RIM                                                                # to where the line is seen: a crescent on the side of the thing, that ends in a point
        behind, front, edges = {
            "wrap": ([], [ball(-14, 0), *side(-14)], [(R, -1)]),
            "grip": ([], [ball(-4, 0), *side(-4)], [(1, -R)]),
            "handle": ([], [ball(-12, 0), *side(-12)], [(R, -1)]),
            # the ball is behind the thing, and the thumb comes over its edge
            "card": ([ball(5, 27)], [tube([(half - 7, 36), (half + 1, 20), (half - 7, 5)], (17, 15, 13))], [(-R, -2)]),
            "pinch": ([], [ball(-3, 28), tube([(6, 28), (11, 12), (3, -4)], (17, 15, 13))], [(-1, -R)]),
            # over the pen, with the first finger along it
            "pen": ([], [ball(-20, 3), tube([(-8, 0), (6, 2), (15, 13)], (15, 14, 13))], [(1, -R), (2, 3)]),
            "hang": ([], [ball(0, -5)], [(0, R)]),
            # what stands on the ball is between the thumb and a finger
            "tray": ([tube([(14, 16), (27, 6), (28, -8)], (15, 14, 13)), tube([(-14, 16), (-28, 8), (-31, -5)], (15, 14, 13))], [ball(0, 23)], []),
            "edge": ([], [ball(3, 7), *nubs((-10, -9), (4, -13), (18, -9))], [(2, -R)]),
            "sheet": ([], [ball(-11, 0), *side(-11)], [(R, 0)]),
            "pad": ([], [ball(-17, 5), tube([(-14, -4), (4, -8), (18, -4)], (17, 15, 13))], [(R, 0), (0, -R + 1)]),
        }[_kind(shape)]
        if out:
            return [paint(f"o{k}", d) for k, d in enumerate((*behind, *front))], []
        lines = [Path(f"{name}_r{n}{k}", d=place(d, -s * dx, dy, sx=-s, sy=1), fill=line) for n, (dx, dy) in enumerate(edges) for k, d in enumerate(front)]
        return [paint(f"b{k}", d) for k, d in enumerate(behind)], [*lines, *[paint(f"f{k}", d) for k, d in enumerate(front)]]

    def _arm3(self, s: int, ks: list[tuple[float, tuple]], out: float = 0.0, tag: str = "") -> Group:
        """The rig of an arm. out: its contour alone, to be cut with what is behind it. tag: another copy of it, which holds nothing; "w" is the grey rim of white
        sleeves, that goes behind the body: drawn piece by piece it made a ring in every shoulder and elbow."""
        n, rim = 0 if s < 0 else 1, tag == "w"
        s, main = self._way(s), 0 if self._swapped else 1                      # main: the arm that makes the gestures
        i, c, b, fig = f"{self.id}_{'ln' if out else 'arm'}{tag}{n}", self.top_color, 0.5 + self.build / 2, self.fig
        naked = self.top in ("none", "tank")
        c = self.skin if naked else c
        line = ink(c) if not naked else skin_ink(self.skin)
        bare = self.top in ("tee", "polo", "dress", "scrubs")
        edge = {"stroke": WHITE_LINE if rim else line, "stroke_width": 7 if rim else out} if out or rim else {}

        def value(arm: tuple, k: int) -> float:
            return UPPER * _long(arm) if k == 2 else FORE * _far(arm) if k == 3 else -s * _wrist(arm) if k == 4 else -s * (arm[k] - (arm[0] if k else 0))

        def turn(k: int) -> Any:
            rows = [(t, value(g[n], k)) for t, g in ks]
            if len({v for _, v in rows}) == 1:
                return rows[0][1]
            keys_ = [Key(0, rows[0][1])]
            for (t, v), (then, was), (_, g) in zip(rows[1:], ks, ks[1:], strict=False):
                gap = v - keys_[-1].value
                if self.life and k in (0, 1, 4) and abs(gap) > 14 and (early := before(t, then)):          # the impulse: a little the other way
                    start = max(t - early + LAG[k], keys_[-1].t + 0.001)
                    keys_ += [Key(start, keys_[-1].value, "hold"), Key(max(t + LAG[k] * 1.4, start + 0.05), keys_[-1].value - self.life * math.copysign(min(12.0, 0.17 * abs(gap)), gap), "sine_in_out")]
                far_ = max(abs(g[n][0] - was[n][0]), abs(g[n][1] - was[n][1]))      # a long way takes longer, and passes its place by less
                t += LAG[k]
                keys_ += [Key(max(t, keys_[-1].t + 0.001), keys_[-1].value, "hold"), Key(max(t, keys_[-1].t) + 0.18 + min(0.3, far_ / 480), v, (0.32, 0.25, 0.28, 1.16 - min(0.08, far_ / 2000)))]
            return Anim(keys_)

        meals = [m for m in self.meals if m.n == n]
        swing, bend, long, far, wrist = (total(turn(k), *(m.arm(k, value) for m in meals)) for k in range(5))
        if self._gait and self.moves:
            free, gait = self._free(n, ks), self._gait
            swing = Layered(swing, Fn(lambda t: (-1 if n else 1) * -26 * gait.state(t).swing * free(t)))
            bend = Layered(bend, Fn(lambda t: -(gait.state(t).knees or -s) * 72 * gait.state(t).bent * free(t)))
        if self._alive and not self.meals:                                     # an arm that hangs is late, as all that hangs
            idle, late = self._free(n, ks), self._alive.arms()
            if any(idle(t) for t, _ in ks) or idle(1e6):
                swing = total(swing, Fn(lambda t: late.turn(t) * idle(t)))
                bend = total(bend, Fn(lambda t: 0.6 * late.turn(t - 0.07) * idle(t)))
        at = lambda v, t: v.value(t) if isinstance(v, Anim) else v
        busy = [(h["at"], h["until"]) for h in self.holds if h["side"] == (1 - n if self._swapped else n) and "meal" not in h]
        if busy:                                                               # an arm that holds something is never quite still
            alive = lambda t: max(_smooth((t - a - 0.5) / 0.5) * (1 - _smooth((t - b + 0.3) / 0.3) if b is not None else 1.0) for a, b in busy)
            swing = Layered(swing, Fn(lambda t: -s * 0.7 * math.sin(t * 1.96) * alive(t)))
            bend = Layered(bend, Fn(lambda t: -s * 1.7 * math.sin(t * 1.96 - 0.6) * alive(t)))
        hands = [(t + (0.14 if t > 0 else 0), f"{g[n][2]}{'_up' if abs(g[n][1]) > 60 else ''}") for t, g in ks]
        waves = [t for t, g in self.timeline() if g == GESTURES3["wave"]]
        rock = _rock(waves, s, [t for t, _ in ks]) if waves and n == main else 0
        palm = Group(f"{i}_hand", y=total(far, -4), rotation=total(rock, wrist) if rock else wrist)
        whole = lambda t: at(swing, t) + at(bend, t) + at(palm.rotation, t)
        moving = any(isinstance(v, Anim) for v in (swing, bend, palm.rotation))
        # what is held stays upright; while the arm moves it leans a little, and arrives after it
        spin = Fn(lambda t: -whole(t) + max(-13.0, min(13.0, 0.3 * (whole(t) - whole(max(0.0, t - 0.09)))))) if moving else -whole(0)
        fronts: list[Element] = []
        pairs: list[Element] = []                                              # the fingers over a box: the box is between them and the arm
        for h in dict.fromkeys(x for _, x in hands) if not rim else ():
            shape, _, up = h.partition("_")
            seen, key = switch(hands, h), h.replace("@", "")
            palm.add(Group(f"{i}_h_{key}", opacity=seen, children=self._hand(f"{i}_h_{key}", shape, -s if not up else s, bool(up), out)))
            if _kind(shape) in GRIPS:
                behind, front = self._fingers(f"{i}_g_{key}", shape, s, out)
                palm.add(Group(f"{i}_gb_{key}", y=HAND + OUT.get(_kind(shape), 8), rotation=spin, opacity=seen, children=behind))
                (pairs if _kind(shape) in PAIRS else fronts).append(Group(f"{i}_gf_{key}", y=HAND + OUT.get(_kind(shape), 8), rotation=spin, opacity=seen, children=front))
        if not out and not tag:
            if self.held is not None and n == main and not tag:                                # behind the whole hand, except in the hands made to hold
                old = Group(f"{i}_held", y=HAND, rotation=spin if self.upright else 0, children=[self.held])
                palm.children.insert(len(palm.children) if fronts else 0, old)
            if self.holds and (things := self._things(n)):
                palm.add(Group(f"{i}_things", y=total(self._out(n), HAND), rotation=spin, children=things))
        palm.add(*fronts)
        if tag == "f":                                                         # only those fingers, on the same rig
            palm.children = pairs
            return Group(i, x=self._born(s, n, ks, swing, at), y=SHOULDER[1], rotation=swing, children=[Group(f"{i}_fore", y=long, rotation=bend, children=[palm], finish=self._brush(20 + n))])
        wide = (fig.arm if fig else 22) * b
        thin_, fat = (fig.wrist, fig.bulge) if fig else (0.86, 0.0)
        cuffed = self.top in ("suit", "sweater", "coat", "chef")
        cut = 0 if bare or naked else CUT + CUFF * cuffed                      # the sleeve is that much shorter than the arm
        fore_d, up_d = _limb(wide, wide * thin_, FORE - cut, False, fat * 0.6), _limb(wide, wide, UPPER, True, fat)
        full_d = up_d
        if out:                                                                # no line over the shoulder: the arm belongs to the body there
            up_d = curve([(-wide, 34, Q), (-wide, UPPER, Q), (wide, UPPER, Q), (wide, 34, Q)])
        paint = lambda name, d, col: Path(f"{i}_{name}", d=d, fill=(WHITE_LINE if rim else line) if edge else col, **edge)
        flesh = lambda name, d: Path(f"{i}_{name}", d=d, fill=skin_ink(self.skin) if out else self.skin, **({"stroke": skin_ink(self.skin), "stroke_width": out} if out else {}))
        if self.pattern != "none" and not (edge or naked):
            paint = lambda name, d, col: self._cut_at(f"{i}_{name}", d, col, wardrobe.printed(f"{i}_{name}", self.pattern, self.top_color, self.pattern_color, 60, -40, 130))
        end = wide * thin_                                                     # half of the opening of the sleeve
        inner = min(13.0, end * 0.8)
        cuff = [Path(f"{i}_cuff", d=soft([(-end * 0.95, -CUT - CUFF - 4), (end * 0.95, -CUT - CUFF - 4), (end * 0.92, -CUT + 1), (-end * 0.92, -CUT + 1)], 2), fill=self.shirt_color, **({"stroke": WHITE_LINE, "stroke_width": 3} if pale(self.shirt_color) else {}), y=far)] if cuffed and not out and not rim else []
        # the wrist, from inside the sleeve to the hand, so that no turn of the hand leaves a hole
        wrist_ = [flesh("w", soft([(-inner, -CUT - 5), (inner, -CUT - 5), (inner, 3), (-inner, 3)], 1))] if cut and not rim else []
        for e in wrist_:
            e.y = far
        thin = lambda d: place(d, 0, 0, sx=0.84 if not fig else 0.92, sy=1)
        if bare:
            sleeve = _limb(wide, wide * 1.12, 42, False) if not out else curve([(-wide, 30, Q), (-wide * 1.12, 42, Q), (wide * 1.12, 42, Q), (wide, 30, Q)])
            lower = [flesh("f", thin(fore_d))] if not rim else []
            upper = [*([flesh("s", thin(up_d))] if not rim else []), paint("u", sleeve, c)]
            full_d, fold = thin(full_d), skin_ink(self.skin)
        else:
            lower, upper, fold = [paint("f", fore_d, c)], [paint("u", up_d, c)], line
        shapes = [*(g[n] for _, g in ks), *(m.high_arm for m in meals)]
        if any(_far(a) != 1 for a in shapes):
            for e in lower:
                e.scale_y = scaled(total(far, -cut), 1 / (FORE - cut))
        plain = bool(out) or rim
        fore = Group(f"{i}_fore", y=long, rotation=bend, children=[*wrist_, palm, *cuff, *lower], finish=None if plain else self._brush(20 + n))
        kids: list[Element] = [Group(f"{i}_up", children=upper, scale_y=scaled(long, 1 / UPPER), finish=None if plain else self._brush(22 + n))]
        if not plain and any(abs(a[1] - a[0]) > 40 for a in shapes):       # the line of the fold: on the side that folds, and short of the point of the elbow
            half = wide * ((0.84 if not fig else 0.92) if bare else 1)
            crease = [Path(f"{i}_cr{k + 1}", d=f"M{k * half:.1f} {half * 0.35:.1f}L{k * half * 0.86:.1f} {FORE}", fill=None, stroke=fold, stroke_width=4.5, scale_y=scaled(far, 1 / FORE), opacity=Fn(lambda t, k=k: 1.0 if at(bend, t) * k < 0 else 0.0)) for k in (-1, 1)]
            kids.append(fore)
            kids.append(Group(f"{i}_fold", clip=Path(f"{i}_foldc", d=full_d), opacity=Fn(lambda t: _smooth((abs(at(bend, t)) - 50) / 30)), children=[Group(f"{i}_foldr", y=long, rotation=bend, children=crease)]))
        else:
            kids.append(fore)
        return Group(i, x=self._born(s, n, ks, swing, at), y=SHOULDER[1], rotation=swing, children=kids)

    @staticmethod
    def _cut_at(id: str, d: str, c: str, inside: list[Element]) -> Group:
        return Group(id, clip=Path(f"{id}_c", d=d), children=[Path(f"{id}_u", d=d, fill=c), *inside])

    def _born(self, s: int, n: int, ks: list, swing: Any, at: Callable[[Any, float], float]) -> Any:
        """Where the shoulder is."""
        if self._view in ("quarter", "profile"):
            return irasuto_views.born(self, n)
        if any(g[n][0] < 0 for _, g in ks):
            return Fn(lambda t: s * _shoulder(-s * at(swing, t)) * self.broad)
        return s * SHOULDER[0] * self.broad

    def _out(self, n: int) -> Any:
        """From the wrist to the grip, in what the hand n holds at each moment."""
        rows = [(h["at"], float(OUT.get(h["grip"], 8))) for h in sorted(self.holds, key=lambda h: h["at"]) if h["side"] == (1 - n if self._swapped else n)]
        return rows[0][1] if len({v for _, v in rows}) == 1 else Anim([Key(0, rows[0][1]), *[Key(max(t, 0.001 * k), v, "hold") for k, (t, v) in enumerate(rows[1:], 1)]])

    def _napes(self, ks: list, tilt: Any) -> tuple[list[Element], set[int]]:
        """The arms whose hand goes behind the head: a copy under it, with the line of the ear and the jaw where they cross, seen while the hand is there."""
        out: list[Element] = []
        who = {n for n in (0, 1) if any(g[n][2] == "nape" for _, g in ks) and not (self._view == "profile" and n == 0 or self._view == "back")}
        i, h = f"{self.id}_nape", self.head_size
        for n in sorted(who):
            s = 1 if n else -1
            at = switch([(t, "y" if g[n][2] == "nape" else "n") for t, g in ks], "y")
            ear = self._ears(self.skin, self.skin)[0] if self.kind == "person" else []
            rim = [Path(f"{i}_rs{n}", d=self._skull()), *[Ellipse(f"{i}_re{n}{k}", x=e.x, y=e.y, rx=e.rx, ry=e.ry) for k, e in enumerate(ear) if isinstance(e, Ellipse)]]
            for e in rim:
                e.fill, e.stroke, e.stroke_width = skin_ink(self.skin), skin_ink(self.skin), 9
            over = Group(f"{i}_rim{n}", mask=self._arm3(s, ks, tag="m"), children=[Group(f"{i}_rt{n}", y=-196, rotation=tilt, children=[Group(f"{i}_ri{n}", y=-self.chin * h, children=rim).scale(h)])])
            out.append(Group(f"{i}{n}", opacity=at, children=[self._arm3(s, ks, tag="b"), over]))
        return out, who

    def _leg3(self, s: int, gait: Gait, side: int, far: bool) -> Group:
        n = 0 if s < 0 else 1
        i, b, f = f"{self.id}_leg{n}", self.build, self.fig
        shade = lambda c: colour.shadow(c, 0.16) if far else c
        long, low = gait.thigh, gait.shin
        cloth = self.bottom in ("trousers", "none")
        beast = self.kind != "person"
        c = shade(self.bottom_color if cloth else self.skin)
        w = (f.thigh if f else 25) * b if cloth else (17 if not f else f.thigh * 0.74) * b
        upper = [self._p(f"th{n}", _limb(w, w, long), c)]
        if self.bottom == "shorts":
            k, v = shade(self.bottom_color), (27 if not f else f.thigh * 1.06) * b
            upper.append(self._p(f"sh{n}", _limb(v, v + 2, long * 0.82, False), k))
        end = low + (ANKLE if beast and cloth else 6)
        lower = [self._p(f"sn{n}", _limb(w, w * ((f.ankle if f else 0.92) if cloth else (f.ankle * 0.86 if f else 0.74)), end, False), c)]
        point = side or s
        if self.shoes != "plain":
            foot = wardrobe.shoes(self, n, point, shade(self.shoe_color))
            if self.shoes == "boots":
                v = max(24.0, w * (f.ankle if f else 0.92) + 4)
                lower.append(self._p(f"bt{n}", soft([(-v - 2, end - 68), (v + 2, end - 68), (v, end + 2), (-v, end + 2)], 5), shade(self.shoe_color)))
        elif beast and self.shoe_color == "#3a3236":
            foot = [self._p(f"ft{n}", place(curve([(-w - 2, -10), (-w - 1, 10), (-w + 6, 21, Q), (w + 10, 21, Q), (w + 16, 8), (w, -10)]), 0, 0, sx=point, sy=1), c)]
        elif self.woman and self.bottom != "trousers":
            foot = [self._p(f"in{n}", _limb(12, 12, 14, False), c), self._p(f"ft{n}", place(curve([(-17, -6, Q), (-6, 6), (8, 3), (30, 10), (34, 21, Q), (-17, 21, Q)]), 0, 0, sx=point, sy=1), shade(self.shoe_color))]
        else:
            foot = [self._p(f"ft{n}", place(curve([(-22, 0), (-23, 21, Q), (38, 21, Q), (36, 4), (16, -7), (-8, -9)]), 0, 0, sx=point, sy=1), shade(self.shoe_color))]
            if pale(self.shoe_color):
                foot.insert(0, Path(f"{i}_ftw", d=foot[0].d, fill=WHITE_LINE, stroke=WHITE_LINE, stroke_width=6))
        if f and f.foot != 1:
            foot = [Group(f"{i}_foot", y=21 * (1 - f.foot), children=foot).scale(f.foot)]
        turn = lambda j: Fn(lambda t: gait.joints(n, s * gait.hip, t)[j])
        seen = (turn(3), turn(4)) if gait.acts else (1.0, 1.0)                 # a knee that comes to us
        cuff = seen[1]
        if cloth and w > 34 and gait.acts:                                     # a wide leg that leans would put its cuff under the floor
            wa = w * (f.ankle if f else 0.92)
            cuff = Fn(lambda t: (j := gait.joints(n, s * gait.hip, t))[4] * (1 - max(0.0, wa * abs(math.sin(math.radians(j[0] + j[1]))) - 9) / end))
        shoe = Group(f"{i}_shoe", y=scaled(seen[1], low), rotation=turn(2), scale_x=Fn(lambda t: gait.toe(n, t)) if gait.acts and not side else 1.0, finish=self._brush(32 + n), children=foot)
        parts = [Group(f"{i}_shin_p", scale_y=cuff, children=lower, finish=self._brush(34 + n)), shoe] if self.woman and not cloth else [shoe, Group(f"{i}_shin_p", scale_y=cuff, children=lower, finish=self._brush(34 + n))]
        shin = Group(f"{i}_shin", y=scaled(seen[0], long), rotation=turn(1), children=parts)
        return Group(i, x=s * gait.hip, y=JOINT, rotation=turn(0), children=[shin, Group(f"{i}_th", scale_y=seen[0], children=upper, finish=self._brush(36 + n))])

    def _acts(self, stand: float, k: float, repeats: bool) -> Acting:
        """How the body moves: the walks and the seats, and what the poses and the feelings do to it."""
        off = bool(self.meals) or any(getattr(h["thing"], "held", {}).get("stands") for h in self.holds)          # over a dish, and with a cane that stands on the floor
        force = 0.0 if off else self.acting
        vigour = VIGOUR.get(self.figure_name, 1.0) * {"elder": 0.5, "toddler": 0.75, "baby": 0.7}.get(self.age, 1.0)
        rows = acts_of(self.poses, self.moods or [(0.0, self.mood)])
        return Acting((-stand, stand), k, self.moves, stand, rows, wide=(self.fig.thigh if self.fig else 25) * self.build, much=force * (1 - 0.35 * self.stoop), side=self._view in ("quarter", "profile"), bows={"quarter": 0.3, "profile": 0.72}.get(self._view, 0.0), vigour=vigour, legs=not self.on_floor, span=self._span, repeats=repeats, life=self.life)

    def _spread_legs(self) -> list[Element]:
        """Sitting on the floor, facing us: short legs to both sides, and the soles of the feet."""
        w = (self.fig.thigh if self.fig else 25) * self.build
        hem = (self.fig.hem if self.fig else 59) * self.build
        cloth = self.bottom in ("trousers", "none")
        c, out = self.bottom_color if cloth else self.skin, []
        ways = {"quarter": (-0.5, 1.0), "profile": (1.0, 1.0)}.get(self._view, (-1.0, 1.0))          # from the side, both go to the front
        for n, s in sorted(enumerate(ways), key=lambda v: -v[0]) if self._view == "profile" else enumerate(ways):
            far = hem + w * 1.5
            out.append(Group(f"{self.id}_leg{n}", finish=self._brush(36 + n), children=[
                self._p(f"th{n}", tube([(s * hem * 0.42, 4), (s * hem * 0.9, 16), (s * far, 24)], (w * 1.9, w * 1.8, w * 1.4)), c),
                *([self._p(f"sh{n}", tube([(s * hem * 0.42, 4), (s * hem * 0.96, 16)], (w * 2.05, w * 2)), self.bottom_color)] if not cloth else []),
                Path(f"{self.id}_ft{n}", d=place(curve([(-15, 24), (-19, -4), (-9, -26), (9, -27), (20, -5), (15, 24), (0, 30)]), s * (far + w * 0.5), 10, sx=s * w / 34, sy=w / 34, rotation=s * 14), fill=self.shoe_color, stroke=ink(self.shoe_color), stroke_width=4)]))
        return [*out, Group(f"{self.id}_hips", finish=self._brush(7), children=[self._p("hip", soft([(-hem * 0.95, -10), (hem * 0.95, -10), (hem * 0.9, 40), (-hem * 0.9, 40)], 24), self.bottom_color)])]

    def _skirt(self, gait: Gait, aim: int) -> Group:
        """It bends over the knees of whoever sits, and swings when they walk."""
        c, b, top = self.bottom_color, self.build, -30 if self.top == "dress" else -12 if not self.fig else -8          # it does not stick out over a narrow waist, nor from who leans
        hem = 96 * self.legs * 330 / LEG
        w = (f.hem - 5) * b if (f := self.fig) else 50 * b if self.woman else 56 * b
        if self.top == "dress":
            hem *= 1.15
        band = w if top == -30 else w * 0.86
        side = {"profile": 0.78, "quarter": 0.94}.get(self._view, 1.0)
        w, band = w * side, band * side
        if self._view == "profile":                                            # as narrow as the body above it
            band = min(band, irasuto_views.trunk(self, irasuto_views._half(self, -10), -10)[0] + 3)
        up = [(-band, top, Q), (-w - 9, 20), (-w - 28, hem, Q), (0, hem + 9), (w + 28, hem, Q), (w + 9, 20), (band, top, Q)]
        k = gait.thigh + 24
        s = aim or 1
        down = [(-band, top, Q), (-w - 8, 10), (-w - 4, JOINT + 32, Q), (k * 0.5, JOINT + 36), (k, JOINT + 30, Q), (k + 2, JOINT - 14), (band, top, Q)]
        if s < 0:
            down = [(-x, *r) for x, *r in reversed(down)]
        sits = any(m.kind == "sit" for m in self.moves)
        full = gait.long + ANKLE - next((m.v["height"] for m in self.moves if m.kind == "sit"), 0)
        seated = Fn(lambda t: _smooth(gait.state(t).drop / max(1.0, full))) if sits else 0.0
        line = ink(c)
        kids: list[Element] = [Path(f"{self.id}_skw", d=curve(up), to=curve(down) if sits else None, morph=seated, fill=WHITE_LINE, stroke=WHITE_LINE, stroke_width=7)] if pale(c) else []
        kids.append(Path(f"{self.id}_sk", d=curve(up), to=curve(down) if sits else None, morph=seated, fill=c))
        pleats = Fn(lambda t: 1 - _smooth(3 * at_(seated, t)))
        flat = [Path(f"{self.id}_pl{j}", d=f"M{x * 0.62:.1f} {hem * 0.42:.1f}L{x} {hem - 6:.1f}", fill=None, stroke=line, stroke_width=4, opacity=pleats) for j, x in enumerate(v * side for v in (-46, -16, 16, 46))]
        if self.top == "dress" and self.pattern != "none":
            kids.append(Group(f"{self.id}_skp", clip=Path(f"{self.id}_skc", d=curve(up), to=curve(down) if sits else None, morph=seated), children=wardrobe.printed(f"{self.id}_sk", self.pattern, c, self.pattern_color, 210, top, hem + 20)))
        kids += flat
        if self._alive:
            kids = self._alive.skirt(kids, top + 20, hem, (lambda t: 1 - at_(seated, t)) if sits else None)
        return Group(f"{self.id}_skirt", children=kids, rotation=gait.anim(lambda v: -2.5 * v.swing) if self.moves else 0, finish=self._brush(7))

    def element(self, duration: float, repeats: bool = False) -> Group:
        """The finished figure, in local time of the scene. repeats: the breath and the sway of the head end as they begin, for a picture that repeats."""
        self._span = duration
        from vectorframes import platforms

        for a, b in platforms.SPEECH.get().get(self.id, ()):                   # v.say(..., "leo"): who has a balloon moves the mouth
            if not any(p < b and a < q for p, q in self.speech):
                self.speech.append((a, b))
        said = self._improvise()
        try:
            return self._drawn(duration, repeats)
        finally:
            self.gestures, self.poses, self.feelings = said

    def _drawn(self, duration: float, repeats: bool) -> Group:
        rows, name, turn, moves = self._sides(), self.id, self.turn, self.moves
        self._name = name
        self._walked = list(moves)                                             # as they were asked, whatever the mirror
        els: list[Element] = []
        for view in dict.fromkeys(v for _, v in rows):
            self._view, self._mirrored = VIEWS[view]
            self._swapped, self.id = self._view == "profile", f"{name}{self._tag(view, rows)}"
            if view != "front" or len(rows) > 1 or abs(turn) >= 0.45 and self.known is KINDS and not self.meals:
                self.turn = {"front": turn if abs(turn) < 0.45 else 0.0, "quarter": 0.7, "profile": 1.0, "back": 0.0}[self._view]
            if self._mirrored:
                self.moves = [replace(m, side=-m.side) for m in moves]
            if self._view in ("quarter", "profile"):                           # who sits has the knees where they look
                self.moves = [replace(m, side=1) if m.kind == "sit" else m for m in self.moves]
            try:
                floor, body = self._figure(duration, repeats)
            finally:
                self.id, self.turn, self.moves, self._view, self._mirrored, self._swapped = name, turn, moves, "front", False, False
            parts = [*floor, body]
            if self._mirrored_view(view) or len(rows) > 1:
                g = Group(f"{name}{self._tag(view, rows)}_side", scale_x=-1 if self._mirrored_view(view) else 1, children=parts)
                g.opacity = switch(rows, view) if len(rows) > 1 else 1.0
                parts = [g]
            els += parts
        if len(rows) > 1:                                                      # who turns is narrow for an instant
            thin: list[Key] = [Key(0, 1.0)]
            for t, _ in rows[1:]:
                thin += [Key(max(t - 0.09, thin[-1].t + 0.001), 1.0, "hold"), Key(max(t, thin[-1].t + 0.002), 0.72, "in"), Key(t + 0.16, 1.0, (0.2, 0.9, 0.35, 1.12))]
            els = [Group(f"{name}_turning", scale_x=Anim(thin), children=els)]
        if self.unknown:
            things = {h["thing"].id for h in self.holds} | ({self.held.id} if self.held is not None else set())
            for e in els:
                wardrobe.unknown_all(e, things)
        x = self.x
        if any(v.kind == "walk" and not v.v["spot"] for v in self.moves):
            x = Layered(self.x, Fn(Gait((-20, 20), self.leg_px, self.moves).travel))
        g = Group(name, x=x, y=self.y, children=els).scale(self.size)
        g.person = {**self.traits, "called": self.called, "colours": (*((self.top_color,) if self.top != "none" else ()), self.accent, self.bottom_color, self.hair_color), "shows": list(self.shows)}
        g.looks = {"sides": rows, "speech": list(self.speech), "asked": bool(self.views), "eats": bool(self.meals)}
        return g

    @staticmethod
    def _mirrored_view(view: str) -> bool:
        return VIEWS[view][1]

    def _tag(self, view: str, rows: list[tuple[float, str]]) -> str:
        """What the ids of the pieces have in the second and the next views of a figure that turns: "ana_v1_head"."""
        n = list(dict.fromkeys(v for _, v in rows)).index(view)
        return f"_v{n}" if n else ""

    def _own(self, m: Any) -> Any:
        """A movement of the library, which speaks in px of the picture, in those of the figure and in its mirror."""
        k, way = 1 / self.size, -1 if self._mirrored else 1
        px = lambda f, s: (lambda t: f(t) * s) if f else None
        return replace(m, x=px(m.x, k * way), y=px(m.y, k), turn=px(m.turn, way))

    def _living(self, gait: Acting, tilt: Any, repeats: bool) -> irasuto_life.Body | None:
        """What hair, clothes and idle arms follow: where the shoulders and the head go, with walks, jumps, leans, turns and the movements of the library."""
        if not self.life or self.known is not KINDS:
            return None
        k, way, views = 1 / self.size, -1 if self._mirrored else 1, self._sides()
        turned = [t for t, _ in views[1:]]                                     # who turns takes the hair with them, and it arrives later
        around = 0.0 if self._view in ("front", "back") else 1.0
        moves, over = self._walked, [self._own(m) for m in self.motions]
        ways = Gait((-20, 20), self.leg_px, [replace(m) for m in moves]) if any(m.kind == "walk" and not m.v["spot"] for m in moves) else None
        spots = [m for m in moves if m.kind == "walk" and m.v["spot"]]         # on the spot it is the ground that goes: the air is the same

        def root(t: float) -> tuple[float, float, float]:
            s = gait.state(t)
            x, y = s.x, s.drop
            if ways:
                x += way * k * ways.travel(t)
            for m in spots:
                x += way * k * m.v["go"] * min(max(t - m.at, 0.0), m.until - m.at) / (m.until - m.at)
            if isinstance(self.x, Anim):
                x += way * k * self.x.value(t)
            if isinstance(self.y, Anim):
                y += k * self.y.value(t)
            for a in turned:
                x += 34 * (1 - ease((t - a) / 0.2)) * (1 if around else -1)
            turn = 0.0
            for m in over:
                x, y, turn = x + (m.x(t) if m.x else 0), y + (m.y(t) if m.y else 0), turn + (m.turn(t) if m.turn else 0)
                y += (1 - m.sy(t)) * self.leg_px if m.sy and m.pivot == "bottom" else 0
            return x, y, turn + s.lean

        def head(t: float) -> tuple[float, float, float]:
            x, y, lean = root(t)
            a, (_, _, _, _, duck, _rise, sink, *_) = math.radians(lean), gait.body(t)[0]
            return x + 250 * math.sin(a), y - 250 * math.cos(a) + (sink + duck if gait.acts else 0.0), lean + at_(tilt, t)

        closed = repeats and math.dist(head(0.0)[1:], head(self._span)[1:]) < 6 and not turned
        return irasuto_life.Body(self, self.life, root, head, self._span if closed and not ways else 0.0)

    def _figure(self, duration: float, repeats: bool) -> tuple[list[Element], Group]:
        """The shadow on the floor and the body, from the side that `_view` says. Who looks to the left is drawn looking to the right."""
        i, k, view = self.id, self.leg_px, self._view
        self._span = duration
        even = lambda p: duration / max(1, round(duration / p)) / 2 if repeats else p / 2          # half a period
        ks = self._viewed(self.timeline())
        aside = view in ("quarter", "profile")
        aim = next((v.side for v in self.moves if v.kind in ("walk", "sit")), 0)
        aim = 1 if aside and not self.on_floor else aim
        stand = (14 if aim else 27 if self.bottom in ("trousers", "none") else 22) * self.build
        if f := self.fig:
            stand = f.stand * (0.5 if aim else 1 if self.bottom in ("trousers", "none") else 0.84) * self.build
        gait = self._gait = self._acts(stand, k, repeats)
        gait.stand.drop = 0.3
        rows = self._rows()
        acts = gait.acts
        of = lambda fn: Fn(lambda t: fn(*gait.body(t)[0][3:7]))                # nod, duck, rise and sink
        tilt = total(self._track(rows, "tilt", 0.0), loop((0, 0.0), (even(3.6), 1.0, "sine_in_out"), (2 * even(3.6), 0.0, "sine_in_out")), *([of(lambda nod, duck, rise, sink: nod)] if acts else []))
        sight = self._sight = self._watches(self.timeline())
        if self.life and self.known is KINDS:
            if acts or self.moves:                                             # the head is late when the back leans
                tilt = total(tilt, Fn(lambda t: -0.75 * self.life * (gait.state(t).lean - gait.state(max(0.0, t - 0.1)).lean)))
            if sight:
                turns = {"front": (3.0, 0.0), "quarter": (0.0, 5.0), "profile": (0.0, 9.0)}.get(view, (0.0, 0.0))
                tilt = total(tilt, Fn(lambda t: min(1.0, self.life) * (turns[0] * sight.head(t)[0] + turns[1] * sight.head(t)[1])))
        self._alive = self._living(gait, tilt, repeats)
        head, behind = self._head3(duration, tilt)
        sinks, shifts = of(lambda nod, duck, rise, sink: sink + duck), of(lambda nod, duck, rise, sink: sink - rise)
        for e in (head, behind) if acts else ():
            if e is not None:
                e.y = total(e.y, sinks)
        for e in (e for e in head.iter() if e.id in (f"{i}_face", f"{i}_cheeks_in")) if acts else ():          # who bows shows the crown
            e.y = total(e.y, of(lambda nod, duck, rise, sink: 0.42 * max(0.0, sink + duck - 26)))
        for e in (head, behind) if self.meals else ():
            if e is not None:
                e.y = total(e.y, *(m.bow() for m in self.meals))
        breath = loop((0, 1.0), (even(3.2), 1.01, "sine_in_out"), (2 * even(3.2), 1.0, "sine_in_out"))
        up = Group(f"{i}_upper", scale_y=breath, rotation=gait.anim(lambda v: v.lean) if self.moves or acts else 0)
        under = up if self.on_floor else Group(f"{i}_under", scale_y=breath, rotation=up.rotation)          # what is behind the legs and the hips too: long hair, a hand on the other side
        if behind and self.moves:
            behind.rotation = Layered(behind.rotation, Fn(lambda t: 3 * gait.state(t - 0.1).swing))
        rear = [aim == (1 if n else -1) and all(g[n][1] >= -20 for _, g in ks) for n in (0, 1)] if aim else [False, False]
        beyond: dict[int, list[tuple[float, str]]] = {}                        # when an arm that passes from one side of the body to the other is behind it
        if view == "profile":
            rear = [False, True]
        elif view != "front":                                                  # in three quarters the far arm hangs behind the chest, and passes before it to touch something; from behind, the opposite
            touch = [(t, irasuto_views.touches(self._named.get(g[1]), FREE)) for t, g in self.timeline()]
            for n in (0, 1) if view == "back" else (1,):
                beyond[n] = [(t, "y" if v == (view == "back") else "n") for t, v in touch]
                rear[n] = all(b == "y" for _, b in beyond[n])
            rear[0] = view == "back" and rear[0]
        d, h, (dx, dy) = self._trunk()[0], self.head_size, self.lift
        if dy:                                                                 # as the arms see it, that go with the shoulders
            d = place(bent_path(d, self._leans), -dx, -dy)
        parts = iter(range(20))
        lifted = lambda *els: [Group(f"{i}_lift{next(parts)}", x=dx, y=dy, children=[*els])] if dy and els else [*els]
        # what the contour of an arm is drawn on: the chest and the face
        ground = d + place(self._skull(), 0, self.crown, sx=h, sy=h)
        if self.kind == "person" and aside:
            ground += place(irasuto_views.cranium(self, True), 0, self.crown, sx=h, sy=h)
        if self.kind == "person":                                              # and the ears, where the hair does not cover them
            ground += "".join(place(f"M{e.rx} 0A{e.rx} {e.ry} 0 1 1 {-e.rx} 0A{e.rx} {e.ry} 0 1 1 {e.rx} 0Z", h * e.x, self.crown + h * e.y, sx=h, sy=h) for e in self._ears(self.skin, self.skin)[0] if isinstance(e, Ellipse))
        if self.kind == "person" and self.bottom == "skirt":
            ground += soft([(-90, -40), (90, -40), (90, 110), (-90, 110)], 4)
        front = [n for n in (0, 1) if not rear[n]]
        lines = [Group(f"{i}_lines{n}", clip=Path(f"{i}_linec{n}", d=ground), children=[self._arm3(1 if n else -1, ks, 8)]) for n in front]
        arms = [self._arm3(-1, ks), self._arm3(1, ks)]
        passes: list[Element] = []
        for n in (n for n in beyond if not rear[n] and any(b == "y" for _, b in beyond[n])):
            passes.append(self._arm3(1 if n else -1, ks, tag="r"))
            passes[-1].opacity, arms[n].opacity = switch(beyond[n], "y"), switch(beyond[n], "n")
            for e in lines:
                if e.id.endswith(str(n)):
                    e.opacity = switch(beyond[n], "n")
        rims = [self._arm3(1 if n else -1, ks, tag="w") for n in (0, 1)] if pale(self.top_color) and self.top not in ("none", "tank") or pale(self.skin) and self.top == "none" else []
        nape, hidden = self._napes(ks, tilt)
        for e in (*arms, *lines):
            n = int(e.id[-1])
            if n in hidden:
                e.opacity = switch([(t, "n" if g[n][2] == "nape" else "y") for t, g in ks], "y")
        if "backpack" in self.extras and view != "back":
            x_, w_ = {"quarter": (-30, 0.9), "profile": (-60, 0.5)}.get(view, (0, 1.0))
            under.add(Group(f"{i}_bag_box", x=x_, scale_x=w_, finish=self._brush(5), children=[self._p("bag", soft([(-84, -176), (84, -176), (92, -20), (-92, -20)], 30), ink(self.tint("backpack")))]))
        tail = {"cat": [(40, 10), (100, 6), (118, -50), (100, -86)], "dog": [(44, 0), (92, -18), (104, -60)], "fox": [(40, 10), (110, 14), (140, -40), (120, -96)]}.get(self.kind)
        if tail:
            way = -1 if (aim or self.turn) > 0 else 1
            wag = loop((0, -4), (0.7, 5, "sine_in_out"), (1.4, -4, "sine_in_out"))
            if self._alive:
                late_ = self._alive.dangle(irasuto_life.Hang(0, 90, 2.2, 0.2, 0.9), "chest")
                wag = total(wag, Fn(late_.turn))
            up.add(Group(f"{i}_tail", rotation=wag, finish=self._brush(9), children=[self._p("tail_", tube([(way * x, y) for x, y in tail], (20, 20, 18) if self.kind != "fox" else (22, 50, 40, 12)), colour.shadow(self.skin, 0.2))]))
        chest = Group(f"{i}_chest", children=self._torso3(), finish=self._brush(6))
        two = self._things(2)
        if acts:                                                               # the chest folds, and the shoulders go up and down with the arms
            chest.scale_y = of(lambda nod, duck, rise, sink: 1 - sink / 200)
            for e in (*arms, *passes, *rims, *nape, *two):
                e.y = total(e.y, shifts)
            for e in lines:                                                    # a clip cannot move: the same, with a mask that follows the chest and the head
                e.clip, e.mask = None, Group(f"{e.id}_m", children=[Path(f"{e.id}_mb", d=d, fill="#ffffff", scale_y=chest.scale_y), Path(f"{e.id}_mh", d=ground[len(d):], fill="#ffffff", y=sinks)])
                e.children[0].y = total(e.children[0].y, shifts)
        far = [a for n, a in enumerate(arms) if rear[n]] + passes
        under.add(*lifted(*([behind] if behind else []), *[r for n, r in enumerate(rims) if rear[n]], *(two if view == "back" else []), *far))
        up.add(*lifted(*[r for n, r in enumerate(rims) if not rear[n]]), chest, *lifted(*([] if view == "back" else [*nape, head])))
        two = [] if view == "back" else two
        arms_on = Group(f"{i}_arms", scale_y=breath) if self.meals else up      # over the table and over the dish that stands on it
        for n, line in zip(front, lines, strict=True):
            arms_on.add(*lifted(line, arms[n]))
        if view == "back":                                                     # who looks away has their hands on the other side of the head, and the hair falls over the arms
            pack = [e for e in chest.iter() if e.id.startswith(f"{i}_bag")]
            for e in chest.iter():
                if isinstance(e, Group):
                    e.children = [c for c in e.children if c not in pack]
            if pack:
                up.add(*lifted(Group(f"{i}_pack", children=pack, finish=self._brush(5))))
            up.add(*lifted(head, *nape))
        if two:
            over = [self._arm3(1 if n else -1, ks, tag="f") for n in front]
            for e in over if acts else ():
                e.y = total(e.y, shifts)
            up.add(*lifted(*two, *over))
        locks = self._fitted([*(self._locks() if self.locks == "long" else []), *self._falls()]) if view == "front" or self.kind != "person" else []
        if aside and self.kind == "person" and self.dome not in BARE:
            locks = self._fitted(irasuto_views.falls(self))
        if locks:                                                              # under the chin, they fall over the shoulders
            for e in locks:                                      # but not over an arm that goes up to the head
                for part in e.iter():
                    part.id += "_low"
                n = 1 if re.search(r"(lock|fallt?|falll|tie)2", e.id) else 0
                e.opacity = switch([(t, "n" if _crosses(g[n]) else "y") for t, g in ks], "y")
            if self._alive:
                locks = self._alive.hair(locks)
            low = Group(f"{i}_locks_cut", clip=Path(f"{i}_locks_c", d="M-300 104H300V500H-300Z"), children=[Group(f"{i}_locks", x=self.turn * 5 if view == "front" else 0, children=locks, finish=self._brush(3))])
            up.add(*lifted(Group(f"{i}_low", x=head.x, y=total(-196, *(m.bow() for m in self.meals), *([sinks] if acts else [])), rotation=tilt, children=[Group(f"{i}_lowin", y=-self.chin * h, children=[low]).scale(h)])))
        first = aim or 1
        legs = [self._leg3(first, gait, aim, bool(aim)), self._leg3(-first, gait, aim, False)]
        hips: list[Element] = []
        if self.bottom == "skirt":
            hips = [self._skirt(gait, aim)]
        elif self.top != "none" or f and self.bottom == "shorts":
            b = self.build * (f.hem / 59 if f else 1) * (0.72 if view == "profile" else 0.94 if view == "quarter" else 1)
            hips = [Group(f"{i}_hips", finish=self._brush(7), children=[self._p("hip", soft([(-56 * b, -4), (56 * b, -4), (54 * b, 40), (6, 50), (-6, 50), (-54 * b, 40)] if not aim else [(-54 * b, -4), (54 * b, -4), (42 * b, 50), (-42 * b, 50)], 12), self.bottom_color)])]
            if f and self.bottom == "shorts" and not aim and not self.moves:           # thick thighs touch: without the line between them, shorts are a skirt
                hips[0].add(Path(f"{i}_crotch", d=f"M0 {JOINT + 26}V{JOINT + gait.thigh * 0.82 - 3:.1f}", fill=None, stroke=ink(self.bottom_color), stroke_width=5))
        els = [*([under] if under is not up and under.children else []), legs[0], legs[1], *hips]
        if self.on_floor:
            if self.moves or self.meals:
                raise ValueError(f"{self.id!r} sits on the floor: they cannot walk, jump or eat at a table. Say on_floor=False")
            els, k = self._spread_legs(), 40.0
        body = Group(f"{i}_body", y=-k, children=[*els, up])
        if self.meals:
            body.add(*(e for m in self.meals for e in m.furniture()), arms_on)
            body.add(*(e for m in self.meals for e in m.over(arms_on, up)))
        if self.moves or acts:
            body.x, body.y = gait.anim(lambda v: v.x), gait.anim(lambda v: v.drop - k)
        if self.motions:                                                       # those of the library, around the feet or the middle of the person
            from vectorframes.moves import _moved

            seen = [m.show for m in self.motions if m.show]
            tall = k - self.crown + 150 * self.head_size
            for n, m in enumerate(self.motions):
                body = _moved(body, self._own(m), (-110.0, -tall, 110.0, 0.0), f"{i}_mv{n}")
            shown = Fn(lambda t: math.prod(f(t) for f in seen)) if seen else 1.0
        floor: list[Element] = []
        if self.shadow:
            shade = Ellipse(f"{i}_floor", x=54 * self.build if self.on_floor and view == "profile" else 0, y=1, rx=(max(80.0, (f.stand + 40 * f.foot) * 1.12) if f else 92) + 62 * self.on_floor, ry=11, fill="#5a4a5a", opacity=0.13)
            if self.moves or acts:
                shade.x = gait.anim(lambda v: (v.x + sum(p[0] for p in v.feet)) / 3 if v.knees or acts else v.x)
                shade.scale(gait.anim(lambda v: 1 - 0.45 * min(1.0, max(0.0, -v.drop) / 160)))
            if self.motions:
                over = [self._own(m) for m in self.motions]
                shade.x = total(shade.x, Fn(lambda t: sum(m.x(t) for m in over if m.x)))
                shade.scale_x = Fn(lambda t, was=shade.scale_x: at_(was, t) * (1 - 0.45 * min(1.0, max(0.0, -sum(m.y(t) for m in over if m.y)) / 260)) * shown_at(shown, t))
                shade.scale_y = shade.scale_x
            floor = [shade]
        return floor, body


def shown_at(v: Any, t: float) -> float:
    return max(0.0, min(1.0, at_(v, t)))


def at_(v: Any, t: float) -> float:
    return v.value(t) if isinstance(v, Anim) else v


# ----------------------------------------------------------------------------- the eyes, around their middle. s: 1 for the one on the right
def _stroke(id: str, d: str, c: str, w: float = 6.5, **kw: Any) -> Path:
    return Path(id, d=d, fill=None, stroke=c, stroke_width=w, **kw)


def _lash(id: str, s: int, c: str, woman: bool, y: float = -11) -> list[Element]:
    return [_stroke(f"{id}_la", f"M{s * 2} {y}L{s * 6} {y - 9}", c, 5)] if woman else []


EYES3: dict[str, Callable[[str, int, str, bool], list[Element]]] = {
    "dot": lambda i, s, c, w: [Ellipse(f"{i}_d", rx=10, ry=13, fill=c), *_lash(i, s, c, w)],
    "open": lambda i, s, c, w: [Ellipse(f"{i}_d", rx=8.5, ry=10, fill=c), *_lash(i, s, c, w, -8)],
    "arc": lambda i, s, c, w: [_stroke(f"{i}_d", "M-17 7C-13 -12 13 -12 17 7", c, 8.5), *_lash(i, s, c, w, -8)],
    "closed": lambda i, s, c, w: [_stroke(f"{i}_d", "M-16 -3C-10 9 10 9 16 -3", c, 6.5), *([_stroke(f"{i}_l{k}", f"M{s * x} {y}L{s * (x + 5)} {y + 8}", c, 5) for k, (x, y) in enumerate(((3, 6), (12, 2)))] if w else [])],
    "line": lambda i, s, c, w: [_stroke(f"{i}_d", "M-15 0H15", c, 7)],
    "wide": lambda i, s, c, w: [Ellipse(f"{i}_w", rx=21, ry=23, fill="#ffffff", stroke=c, stroke_width=5), Ellipse(f"{i}_d", rx=6, ry=7, fill=c), *_lash(i, s, c, w, -24)],
    "tight": lambda i, s, c, w: [_stroke(f"{i}_d", f"M{s * 15} -12L{s * -11} 0L{s * 15} 12", c, 7)],
    "shiny": lambda i, s, c, w: [Ellipse(f"{i}_d", rx=20, ry=22, fill=c), Ellipse(f"{i}_h1", x=-6, y=-8, rx=7.5, fill="#ffffff"), Ellipse(f"{i}_h2", x=7, y=9, rx=4.5, fill="#ffffff"), *_lash(i, s, c, w, -20)],
    "half": lambda i, s, c, w: [Path(f"{i}_d", d="M-10 -3H10C11 8 6 12 0 12C-6 12 -11 8 -10 -3Z", fill=c), _stroke(f"{i}_u", "M-17 -4H17", c, 6)],
    "cross": lambda i, s, c, w: [_stroke(f"{i}_d", "M-12 -12L12 12M12 -12L-12 12", c, 7)],
    "swirl": lambda i, s, c, w: [_stroke(f"{i}_d", "M0 1C3 -4 8 1 5 6C1 13 -10 9 -11 0C-12 -12 1 -18 11 -12C20 -6 21 8 13 16", c, 4.5, rotation=loop((0, 0), (1.6, 360 * s, "linear")))],
    "heart": lambda i, s, c, w: [Path(f"{i}_d", d="M0 20C-30 0 -22 -20 -9 -19C-3 -18 0 -13 0 -10C0 -13 3 -18 9 -19C22 -20 30 0 0 20Z", fill="#ee4b6a").scale(loop((0, 1), (0.25, 1.14, "out"), (0.7, 1, "sine_in_out")))],
    "star": lambda i, s, c, w: [Path(f"{i}_d", d=soft([(math.sin(k * math.pi / 5) * (23 if k % 2 == 0 else 11), -math.cos(k * math.pi / 5) * (23 if k % 2 == 0 else 11)) for k in range(10)], 3), fill="#f3b72e")],
    # a white half under a heavy lid, and the pupil that hangs from it
    "lidded": lambda i, s, c, w: [Path(f"{i}_w", d="M-23 -7H23C23 9 13 17 0 17C-13 17 -23 9 -23 -7Z", fill="#ffffff"), Path(f"{i}_d", d="M-9 -7H9V0A9 9.5 0 0 1 -9 0Z", fill=c), _stroke(f"{i}_u", "M-23 -8H23", c, 4), *_lash(i, s, c, w, -8)],
    # a flat lid and a brow that falls on it; the pupil looks from below
    "smug": lambda i, s, c, w: [Ellipse(f"{i}_d", x=s * -1, y=7, rx=9, ry=11, fill=c), _stroke(f"{i}_l", f"M{s * 25} 1L{s * -18} 3L{s * 11} -20", c, 8.5)],
    # white, cut by the brow, with a pupil as small as a pin
    "glare": lambda i, s, c, w: [Path(f"{i}_w", d=f"M{s * -21} 3L{s * 25} -15C{s * 27} 6 {s * 14} 17 {s * 1} 16C{s * -12} 16 {s * -20} 10 {s * -21} 3Z", fill="#ffffff"), Ellipse(f"{i}_d", x=s * 2, y=4, rx=5, ry=6, fill=c), _stroke(f"{i}_l", f"M{s * -23} 3L{s * 27} -16", c, 6)],
    "hollow": lambda i, s, c, w: [Ellipse(f"{i}_d", rx=14, ry=17, fill="#5d5963"), Ellipse(f"{i}_h", y=3, rx=8, ry=10, fill="#45414b"), *_lash(i, s, c, w, -15)],
    "money": lambda i, s, c, w: [Ellipse(f"{i}_w", rx=23, ry=25, fill="#f8d34f"), _stroke(f"{i}_d", "M9 -8C5 -15 -9 -14 -9 -6C-9 2 9 -2 9 6C9 14 -6 15 -10 8M0 -18V18", "#8a5a12", 5)],
    "awed": lambda i, s, c, w: [Ellipse(f"{i}_w", rx=24, ry=25, fill="#ffffff"), Ellipse(f"{i}_d", x=4, y=-10, rx=12, ry=13, fill=c), *_lash(i, s, c, w, -24)],
    "pleading": lambda i, s, c, w: [Ellipse(f"{i}_d", rx=27, ry=28, fill=c), Ellipse(f"{i}_h1", x=-6, y=-9, rx=13, ry=12, fill="#ffffff"), Ellipse(f"{i}_h2", x=15, y=4, rx=5, ry=6, fill="#ffffff"), Ellipse(f"{i}_h3", x=0, y=15, rx=9, ry=6, fill="#ffffff"), *_lash(i, s, c, w, -26)],
}
# the mouths, around their middle. Open ones are one flat crimson, without teeth or tongue
_fill = lambda i, d, c=CRIMSON: [Path(f"{i}_o", d=d, fill=c)]
MOUTHS3: dict[str, Callable[[str], list[Element]]] = {
    "smile": lambda i: [_stroke(f"{i}_l", "M-17 -4C-9 9 9 9 17 -4", LIP, 5)],
    "omega": lambda i: [_stroke(f"{i}_l", "M-19 -6C-17 7 -3 8 0 -3C3 8 17 7 19 -6", LIP, 5)],
    "laugh": lambda i: _fill(i, curve([(-27, -11, Q), (0, -8), (27, -11, Q), (22, 12), (0, 27), (-22, 12)])),
    "shout": lambda i: _fill(i, curve([(-20, -12), (0, -16), (20, -12), (28, 20), (0, 25), (-28, 20)])),
    "frown": lambda i: [_stroke(f"{i}_l", "M-16 7C-8 -7 8 -7 16 7", LIP, 5.5)],
    "flat": lambda i: [_stroke(f"{i}_l", "M-13 0H13", LIP, 5)],
    "wavy": lambda i: [_stroke(f"{i}_l", "M-20 2C-14 -8 -8 -6 -5 0C-1 7 5 6 8 0C11 -6 16 -6 20 1", LIP, 5)],
    "side": lambda i: [_stroke(f"{i}_l", "M-12 3C-3 1 6 -1 15 -5", LIP, 5)],
    "smirk": lambda i: [_stroke(f"{i}_l", "M-14 0C-4 8 10 6 19 -8", LIP, 5)],
    "o": lambda i: _fill(i, curve([(0, -9), (8, 1), (0, 10), (-8, 1)])),
    "gasp": lambda i: _fill(i, curve([(0, -13), (15, 4), (12, 19), (0, 23), (-12, 19), (-15, 4)])),
    "wail": lambda i: _fill(i, curve([(-22, 16), (-14, -8), (0, -13), (14, -8), (22, 16), (0, 20)])),
    "teeth": lambda i: [Path(f"{i}_o", d=soft([(-25, -11), (25, -11), (25, 13), (-25, 13)], 9), fill="#ffffff", stroke=LIP, stroke_width=5), _stroke(f"{i}_l", "M-24 1H24M-9 -10V12M9 -10V12", LIP, 3)],
    "tongue": lambda i: [Path(f"{i}_t", d=curve([(-2, 1, Q), (-1, 17), (9, 22), (17, 14), (15, -2, Q)]), fill="#f0707e"), _stroke(f"{i}_l", "M-17 -4C-9 9 9 9 17 -4", LIP, 5)],
    "guffaw": lambda i: _fill(i, curve([(-37, -19, Q), (0, -17), (37, -19, Q), (30, 15), (0, 37), (-30, 15)])),
    "awe": lambda i: _fill(i, curve([(-22, -19, Q), (0, -17), (23, -19, Q), (20, 18), (3, 38), (-15, 22)])),
    "grin": lambda i: [_stroke(f"{i}_l", "M-23 -7C-15 8 2 7 22 0", CRIMSON, 8)],
    "peak": lambda i: [_stroke(f"{i}_l", "M-18 10C-12 0 -7 -7 0 -6C7 -7 12 0 18 10", LIP, 7)],
    "droop": lambda i: _fill(i, curve([(-21, 7, Q), (-9, -5), (6, -8), (22, 2, Q), (4, 7)])),
    "pout": lambda i: [_stroke(f"{i}_l", "M-11 3C-6 -4 6 -4 11 3", LIP, 5.5)],
    "sneer": lambda i: [Path(f"{i}_o", d=curve([(-38, -13, Q), (0, 3), (38, -13, Q), (24, 13), (0, 21), (-24, 13)]), fill="#ffffff", stroke=LIP, stroke_width=4.5), _stroke(f"{i}_l", "M-32 1Q0 16 32 1M-15 -5V17M0 1V20M15 -5V17", LIP, 3)],
    "grit": lambda i: [Path(f"{i}_o", d=curve([(-34, 21, Q), (-25, -12), (0, -17), (25, -12), (34, 21, Q), (0, 15)]), fill="#ffffff", stroke=LIP, stroke_width=5), _stroke(f"{i}_l", "M-29 3Q0 -4 29 3M-14 -13V15M0 -16V14M14 -13V15", LIP, 3)],
    "chatter": lambda i: [Path(f"{i}_o", d="M-26 -8Q-13 -15 0 -8Q13 -15 26 -8V9Q13 2 0 9Q-13 2 -26 9Z", fill="#ffffff", stroke=LIP, stroke_width=4.5), _stroke(f"{i}_l", "M-24 1Q-12 -6 0 1Q12 -6 24 1M-12 -11V4M0 -8V8M12 -11V4", LIP, 3)],
    "drool": lambda i: [*_fill(i, curve([(-26, -10, Q), (0, -7), (26, -10, Q), (20, 11), (0, 24), (-20, 11)])), Path(f"{i}_w", x=20, y=2, d="M-7 -6C-7 8 -8 14 -8 20A8 8 0 0 0 8 20C8 14 5 8 5 -8Z", fill=WATER, scale_y=loop((0, 0.8), (1.0, 1.5, "sine_in_out"), (2.0, 0.8, "sine_in_out")))],
    "a": lambda i: _fill(i, curve([(-19, -9, Q), (0, -8), (19, -9, Q), (15, 11), (0, 20), (-15, 11)])),
    "e": lambda i: _fill(i, curve([(-21, -5, Q), (0, -5), (21, -5, Q), (13, 8), (0, 11), (-13, 8)])),
    "m": lambda i: [_stroke(f"{i}_l", "M-11 -1C-5 4 5 4 11 -1", LIP, 5)],
    # for who eats: open and waiting, tight around what comes in, and shut and busy
    "gulp": lambda i: _fill(i, curve([(-24, -8), (0, -17), (24, -8), (23, 14), (0, 26), (-23, 14)])),
    "slurp": lambda i: [Ellipse(f"{i}_o", rx=15, ry=11, fill=CRIMSON), Ellipse(f"{i}_l", rx=16, ry=12, fill=None, stroke=LIP, stroke_width=5)],
    "chew": lambda i: [_stroke(f"{i}_l", "M-13 0C-7 6 7 6 13 0", LIP, 5.5, y=loop((0, 0), (0.17, 4, "sine_in_out"), (0.34, 0, "sine_in_out")), scale_x=loop((0, 1), (0.17, 0.72, "sine_in_out"), (0.34, 1, "sine_in_out")))],
}


# ----------------------------------------------------------------------------- the signs around a head, as clip art draws them: outlines and small flat marks
def sparkle(r: float) -> str:
    """The four-pointed star of something new or wonderful."""
    k = r * 0.2
    return f"M0 {-r}Q{k * 0.6} {-k * 1.4} {k} {-k}Q{k * 1.4} {-k * 0.6} {r} 0Q{k * 1.4} {k * 0.6} {k} {k}Q{k * 0.6} {k * 1.4} 0 {r}Q{-k * 0.6} {k * 1.4} {-k} {k}Q{-k * 1.4} {k * 0.6} {-r} 0Q{-k * 1.4} {-k * 0.6} {-k} {-k}Q{-k * 0.6} {-k * 1.4} 0 {-r}Z"


HEART = "M0 18C-27 0 -20 -18 -8 -17C-3 -16 0 -12 0 -9C0 -12 3 -16 8 -17C20 -18 27 0 0 18Z"
DROP = "M0 -17C8 -5 13 2 13 8A13 13 0 0 1 -13 8C-13 2 -8 -5 0 -17Z"
CLOUD = "M-20 15A13 13 0 0 1 -26 -8A15 15 0 0 1 0 -18A15 15 0 0 1 25 -8A13 13 0 0 1 20 15A22 22 0 0 1 -20 15Z"
_fade = lambda u: min(1.0, 6 * u, 3 * (1 - u))
_twinkle = lambda u: max(0.0, math.sin(math.pi * u)) ** 0.6


def _tears(i: str, x: float) -> list[Element]:
    out: list[Element] = []
    for s in (-1, 1):
        out += [Path(f"{i}_s{s + 1}", x=x + s * 58, y=12, d=tube([(0, 0), (s * 12, 28), (s * 14, 66)], (9, 20, 15)), fill=WATER, opacity=0.9), Path(f"{i}_d{s + 1}", x=_Cycle(0.7, 0.25 + 0.25 * s, lambda u, s=s: x + s * (80 + 50 * u)), y=_Cycle(0.7, 0.25 + 0.25 * s, lambda u: 0 - 60 * u + 120 * u * u), d=DROP, fill=WATER, rotation=s * -30, opacity=_Cycle(0.7, 0.25 + 0.25 * s, _fade)).scale(0.8)]
    return out


EFFECTS3: dict[str, Callable[[str, float], list[Element]]] = {
    "tears": _tears,
    "tear": lambda i, x: [Path(f"{i}_d{s + 1}", x=x + s * 60, y=_Cycle(2.0, 0.25 + s * 0.2, lambda u: 18 + 48 * u * u), d=DROP, fill=WATER, stroke="#ffffff", stroke_width=2.5, opacity=_Cycle(2.0, 0.25 + s * 0.2, _fade)).scale(0.72) for s in (-1, 1)],
    "sweat": lambda i, x: [Path(f"{i}_d", x=x + 104, y=_Cycle(1.8, 0, lambda u: -72 + 34 * u), d=DROP, fill=WATER, opacity=_Cycle(1.8, 0, _fade)).scale(1.15), Path(f"{i}_e", x=x - 100, y=_Cycle(1.8, 0.5, lambda u: -58 + 30 * u), d=DROP, fill=WATER, opacity=_Cycle(1.8, 0.5, _fade)).scale(0.8)],
    "sparkles": lambda i, x: [Path(f"{i}_s{k}", x=px, y=py, d=sparkle(r), fill="#fbc93d").scale(_Cycle(1.4, k * 0.27, lambda u: 0.35 + 0.75 * _twinkle(u))) for k, (px, py, r) in enumerate(((-168, -92, 30), (-150, 40, 19), (164, -120, 24), (178, -8, 32), (-124, -168, 17)))],
    "hearts": lambda i, x: [Path(f"{i}_h{k}", x=_Cycle(2.2, k / 3, lambda u, k=k: (132, -140, 160)[k] + 9 * math.sin(7 * u)), y=_Cycle(2.2, k / 3, lambda u: -30 - 130 * u), d=HEART, fill="#f2738c", opacity=_Cycle(2.2, k / 3, _fade)).scale(_Cycle(2.2, k / 3, lambda u: 0.7 + 0.7 * u)) for k in range(3)],
    "question": lambda i, x: [Group(f"{i}_g", x=150, y=-140, rotation=loop((0, 5), (0.8, 18, "sine_in_out"), (1.6, 5, "sine_in_out")), children=[_stroke(f"{i}_q", "M-20 -18C-22 -48 24 -50 21 -20C19 -4 0 -4 0 16", "#5b9bd5", 14), Ellipse(f"{i}_p", y=40, rx=9, fill="#5b9bd5")])],
    "shock": lambda i, x: [Group(f"{i}_g", x=132, y=-128, rotation=36, children=[_stroke(f"{i}_l{k}", f"M{k * 26} 0L{k * 38} {-34 - 8 * (k == 0)}", "#f2a33a", 9) for k in (-1, 0, 1)]).scale(loop((0, 1), (0.3, 1.12, "sine_in_out"), (0.6, 1, "sine_in_out")))],
    "anger": lambda i, x: [Path(f"{i}_a", x=106, y=-118, rotation=8, d="M-8 -26Q-8 -8 -26 -8M8 -26Q8 -8 26 -8M-8 26Q-8 8 -26 8M8 26Q8 8 26 8", fill=None, stroke="#e2453c", stroke_width=9).scale(loop((0, 1), (0.22, 1.18, "out"), (0.6, 1, "sine_in_out")))],
    "steam": lambda i, x: [Path(f"{i}_p{s + 1}{k}", x=_Cycle(1.1, k / 2, lambda u, s=s: s * (150 + 46 * u)), y=_Cycle(1.1, k / 2, lambda u: 16 - 44 * u), d=CLOUD, fill="#ffffff", stroke=WHITE_LINE, stroke_width=5, opacity=_Cycle(1.1, k / 2, _fade)).scale(_Cycle(1.1, k / 2, lambda u: 0.5 + 0.7 * u)) for s in (-1, 1) for k in range(2)],
    "puff": lambda i, x: [Path(f"{i}_p{s + 1}", x=_Cycle(1.5, 0, lambda u, s=s: s * (142 + 40 * u)), y=_Cycle(1.5, 0, lambda u: 62 - 6 * u), d=CLOUD, fill="#ffffff", stroke=WHITE_LINE, stroke_width=6, opacity=_Cycle(1.5, 0, _fade)).scale(_Cycle(1.5, 0, lambda u: 0.3 + 0.55 * u)) for s in (-1, 1)],
    "gloom": lambda i, x: [_stroke(f"{i}_g{k}", f"M{x + 26 + 17 * k} -104V{-62 + (k % 2) * 12}", "#7d8fb5", 5, opacity=0.75) for k in range(4)],
    "zzz": lambda i, x: [Path(f"{i}_z{k}", x=_Cycle(3, k / 3, lambda u: 112 + 70 * u + 6 * math.sin(9 * u)), y=_Cycle(3, k / 3, lambda u: -96 - 120 * u), d="M-14 -15H14L-14 15H14", fill=None, stroke="#8a78c2", stroke_width=8, opacity=_Cycle(3, k / 3, _fade)).scale(_Cycle(3, k / 3, lambda u: 0.6 + 0.8 * u)) for k in range(3)],
    "stars": lambda i, x: [Path(f"{i}_s{k}", x=_Cycle(2.0, k / 3, lambda u: 104 * math.cos(2 * math.pi * u)), y=_Cycle(2.0, k / 3, lambda u: -196 + 22 * math.sin(2 * math.pi * u)), d=EYES3["star"]("s", 1, "", False)[0].d, fill="#fbc93d") for k in range(3)],
    # beside the head: the voice that comes out, one gleam, the silence, a mind in knots; and cold sweat on the forehead
    "call": lambda i, x: [Group(f"{i}_g", x=-158, y=22, children=[_stroke(f"{i}_l{k}", f"M{-2 - 4 * (k in (1, 2))} {-42 + 29 * k}L{-40 - 4 * (k in (1, 2))} {(-56, -16, 24, 63)[k]}", "#f39c12", 10) for k in range(4)]).scale(loop((0, 1), (0.25, 1.12, "out"), (0.7, 1, "sine_in_out")))],
    "gleam": lambda i, x: [Path(f"{i}_s", x=176, y=-22, d=sparkle(40), fill="#f6b21a", rotation=loop((0, -6), (0.9, 8, "sine_in_out"), (1.8, -6, "sine_in_out"))).scale(loop((0, 1), (0.9, 0.78, "sine_in_out"), (1.8, 1, "sine_in_out")))],
    "ellipsis": lambda i, x: [Ellipse(f"{i}_p{k}", x=-172, y=-104 + 46 * k, rx=8.5, fill=EYE).scale(_Cycle(2.4, 0.0, lambda u, k=k: 1 + 0.45 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (u - 0.16 * k) / 0.24)))))) for k in range(4)],
    "scribble": lambda i, x: [_stroke(f"{i}_k", "M-34 -42C-44 -62 -12 -74 14 -66C44 -56 44 -24 18 -16C-8 -10 -34 -26 -26 -40C-16 -54 18 -38 14 -18C8 4 -30 14 -34 -6C-34 -24 -4 -22 2 -4C6 12 -20 26 -12 32C-2 38 8 12 20 16C32 22 6 38 12 46C18 52 26 44 22 56C18 66 4 60 0 72", EYE, 7.5, x=150, y=-122, rotation=loop((0, -4), (0.5, 5, "sine_in_out"), (1.0, -4, "sine_in_out")))],
    "chill": lambda i, x: [Path(f"{i}_d{s + 1}", x=x + s * 86, y=_Cycle(2.2, 0.35 + s * 0.2, lambda u, s=s: -36 + 5 * s + 26 * u * u), d=DROP, fill="#ffffff", opacity=_Cycle(2.2, 0.35 + s * 0.2, _fade)).scale(0.85) for s in (-1, 1)],
    "vapour": lambda i, x: [Path(f"{i}_p{k}", x=_Cycle(1.6, k / 3, lambda u, k=k: (-62, 4, 66)[k] + 7 * math.sin(6 * u)), y=_Cycle(1.6, k / 3, lambda u: -172 - 52 * u), d=CLOUD, fill="#ffffff", stroke="#f0a19a", stroke_width=5, opacity=_Cycle(1.6, k / 3, _fade)).scale(_Cycle(1.6, k / 3, lambda u: 0.45 + 0.5 * u)) for k in range(3)],
    "sigh": lambda i, x: [Path(f"{i}_p", x=_Cycle(2.2, 0.3, lambda u: x + 62 + 66 * u), y=_Cycle(2.2, 0.3, lambda u: 84 + 12 * u), d=CLOUD, fill="#ffffff", stroke=WHITE_LINE, stroke_width=5, opacity=_Cycle(2.2, 0.3, _fade)).scale(_Cycle(2.2, 0.3, lambda u: 0.4 + 0.75 * u))],
    "snow": lambda i, x: [_stroke(f"{i}_s{k}", "M0 -15V15M-13 -7.5L13 7.5M13 -7.5L-13 7.5", "#7fb4e3", 5, x=_Cycle(2.8, k / 4, lambda u, k=k: (-164, 158, -140, 176)[k] + 10 * math.sin(7 * u + k)), y=_Cycle(2.8, k / 4, lambda u: -150 + 190 * u), rotation=_Cycle(2.8, k / 4, lambda u: 90 * u), opacity=_Cycle(2.8, k / 4, _fade)) for k in range(4)],
    # behind the head: a fire, and a dark air that goes up
    "flames": lambda i, x: [Path(f"{i}_f{k}", y=96, d=_blaze(w, h), fill=c, scale_y=loop((0, 1.0), (0.14 + 0.05 * k, 1.07, "sine_in_out"), (0.3 + 0.05 * k, 0.97, "sine_in_out"), (0.5 + 0.05 * k, 1.0, "sine_in_out"))) for k, (w, h, c) in enumerate(((172, 1.0, "#ee6a35"), (146, 0.87, "#f9b93e")))],
    "notes": lambda i, x: [Group(f"{i}_n{k}", x=_Cycle(2.0, k / 2, lambda u, k=k: (1 if k else -1) * (150 + 14 * math.sin(6 * u))), y=_Cycle(2.0, k / 2, lambda u: -40 - 110 * u), opacity=_Cycle(2.0, k / 2, _fade), children=[Ellipse(f"{i}_n{k}h", x=-6, y=16, rx=11, ry=8, rotation=-20, fill=("#5b9bd5", "#ee7a9a")[k]), _stroke(f"{i}_n{k}s", "M4 14V-22Q8 -8 20 -8", ("#5b9bd5", "#ee7a9a")[k], 6)]) for k in range(2)],
}



def _blaze(w: float, h: float) -> str:
    """Tongues that rise around a head and lean to one side: `w` half the width (negative: they lean to the other)."""
    pts = [(0, 26), (-0.62, 14), (-0.98, -34), (-1.08, -104), (-1.0, -168), (-1.06, -236, Q), (-0.86, -212), (-0.74, -226), (-0.68, -280), (-0.74, -326, Q), (-0.42, -290), (-0.26, -262),
           (-0.12, -304), (-0.1, -350), (-0.18, -396, Q), (0.2, -340), (0.32, -270), (0.5, -276), (0.56, -308), (0.52, -344, Q), (0.84, -280), (0.86, -216), (0.98, -214), (1.04, -254, Q), (1.14, -190), (1.1, -100), (0.98, -34), (0.62, 14)]
    return curve([(x * w, y * (h if y < -120 else 1), *q) for x, y, *q in pts])


# the parts that `anchor` knows: which group of the figure, and the point in it
ANCHORS: dict[str, tuple[str, float, float]] = {
    "mouth": ("_face", 0, 66), "eyes": ("_face", 0, 0), "head": ("_head_in", 0, 0), "top": ("_head_in", 0, -166), "chin": ("_head_in", 0, 121), "ear_left": ("_head_in", -132, 26), "ear_right": ("_head_in", 132, 26),
    "hand_left": ("_arm0_hand", 0, HAND), "hand_right": ("_arm1_hand", 0, HAND), "chest": ("_upper", 0, -110), "waist": ("_upper", 0, 0), "feet": ("", 0, 0),
}
SHOTS = ("full", "table", "waist", "bust", "face")


AURAS = ("flames",)                                                     # signs that go behind the head

reach = _reach
__all__ = ["AGES", "ANCHORS", "BACKS", "BOTTOMS3", "BROWS", "DOMES", "EFFECTS3", "EXTRA3", "EYES", "EYES3", "FACES", "FEELINGS3", "FIGURES", "FRINGES", "GESTURES3", "GRIPS", "HAIRS", "KINDS", "LOCKS", "MARKS", "MOUTHS3", "NOSES3", "SHOTS", "TOPS3", "Irasuto", "ink", "pale", "reach", "sparkle"]
