"""People with a face, from the front: they look, feel, talk, gesture. For figures in profile or without a face, `vectorframes.people`.

    ana = Character("ana", hair="bob", hair_color="#3a2230", top="coat", top_color="#e0a030", x=540, y=1500, size=1.5)
    ana.feel("neutral").feel("worried", s.T("cerraron")).gaze(0.8, 0.2, at=1.0).pose("explain", at=0.6).talk(0.2, 2.4)
    return [ana.element(s.duration)]

(x, y) is the floor between the feet; size 1 is about 660 px tall, and the head about 200. Two characters must differ in outline
(hair, clothes, `build`, `head_size`, `legs`), not only in colour.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import replace
from itertools import pairwise
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, Key, keys, loop
from vectorframes.drawing import contact, curve, mirror, place, soft, solid, symmetric, tube
from vectorframes.elements import Element, Ellipse, Group, Path, Rect
from vectorframes.faces import (
    MOUTHS,
    SKINS,
    SKULLS,
    UNPAINTED,
    Body,
    Face,
    draw_effects,
    draw_face,
    pick_body,
    pick_face,
    pick_hair,
    pick_hair_color,
    rng_of,
)
from vectorframes.faces import one_of as _one_of
from vectorframes.faces import scaled as _scaled
from vectorframes.faces import switch as _switch
from vectorframes.faces import total as _sum
from vectorframes.finish import Finish, as_finish

# lid: how closed the eye is. low: how much the cheek pushes it from below. slant: + is anger, - is sorrow.
# brow: height in px (- is up). angle: + lowers the inner end. The second value of a pair is for the eye on the right of the screen.
FEELINGS: dict[str, dict[str, Any]] = {
    "neutral": {"mouth": "calm"},
    "happy": {"mouth": "smile", "low": 0.2, "brow": -3, "blush": 0.45},
    "laugh": {"mouth": "laugh", "closed": True, "brow": -7, "blush": 0.6, "tilt": -4},
    "sad": {"mouth": "frown", "lid": 0.28, "slant": -12, "brow": -2, "angle": -17, "look": (0, 0.45), "tilt": 5},
    "worried": {"mouth": "wavy", "lid": 0.08, "slant": -6, "brow": -6, "angle": -20},
    "angry": {"mouth": "snarl", "lid": 0.26, "slant": 16, "brow": 7, "angle": 20, "low": 0.1},
    "surprised": {"mouth": "o", "open": 1.16, "brow": -15, "iris": 0.86},
    "scared": {"mouth": "teeth", "open": 1.14, "brow": -11, "angle": -17, "iris": 0.72},
    "sceptic": {"mouth": "side", "lid": (0.42, 0.14), "brow": (6, -11), "angle": (9, -5), "look": (0.35, 0)},
    "proud": {"mouth": "smirk", "lid": 0.36, "brow": -5, "tilt": -5},
    "tired": {"mouth": "flat", "lid": 0.54, "brow": 1, "angle": -7, "look": (0, 0.3), "tilt": 4},
    "thinking": {"mouth": "side", "lid": 0.14, "brow": (2, -7), "angle": (8, 0), "look": (0.6, -0.7), "tilt": 5},
    "determined": {"mouth": "flat", "lid": 0.2, "slant": 8, "brow": 5, "angle": 12},
    # eyes: open, happy, asleep, tight, cross, spiral (a pair: one for each). flush: how much `tint` (red) covers the skin. fx: a sign around the head
    "joyful": {"mouth": "laugh", "low": 0.2, "brow": -9, "blush": 0.5, "open": 1.05, "tilt": -3},
    "serious": {"mouth": "flat", "lid": 0.12, "brow": 5, "angle": 3},
    "curious": {"mouth": "side", "open": 1.06, "brow": (-13, -4), "angle": (-6, 0), "look": (0.55, -0.3), "tilt": 8},
    "confused": {"mouth": "wavy", "brow": (5, -13), "angle": (10, -8), "look": (0.3, -0.5), "tilt": 8, "fx": "question"},
    "embarrassed": {"mouth": "wavy", "lid": 0.1, "brow": -5, "angle": -18, "look": (-0.75, 0.5), "blush": 0.8, "tilt": 5, "fx": "sweat"},
    "blushing": {"mouth": "smile", "lid": 0.08, "low": 0.12, "brow": -6, "angle": -10, "look": (0.5, 0.45), "blush": 1.0, "tilt": 6},
    "flustered": {"mouth": "wavy", "open": 1.12, "iris": 0.72, "brow": -12, "angle": -16, "flush": 1.0, "fx": "sweat"},
    "furious": {"mouth": "snarl", "lid": 0.24, "slant": 18, "brow": 8, "angle": 24, "iris": 0.85, "flush": 1.0, "fx": "steam"},
    "annoyed": {"mouth": "side", "lid": 0.38, "brow": (6, 3), "angle": (12, 6), "look": (0.8, 0)},
    "disgusted": {"mouth": "yuck", "lid": 0.3, "low": 0.24, "brow": (7, 0), "angle": (14, 8), "look": (-0.6, 0.2), "tilt": -6, "flush": 0.5, "tint": "#93a04e"},
    "crying": {"mouth": "wail", "eyes": "tight", "brow": -4, "angle": -20, "blush": 0.5, "fx": "tears"},
    "asleep": {"mouth": "calm", "eyes": "asleep", "brow": -1, "angle": -4, "tilt": 9, "fx": "zzz"},
    "dizzy": {"mouth": "wavy", "eyes": "spiral", "brow": -8, "angle": -12, "tilt": 7},
    "knocked_out": {"mouth": "tongue", "eyes": "cross", "brow": -6, "angle": -8, "tilt": 12, "fx": "stars"},
    "blerp": {"mouth": "tongue", "eyes": ("open", "tight"), "brow": (-11, 2), "blush": 0.4, "tilt": -7},
    "flirty": {"mouth": "smirk", "lid": 0.36, "brow": (-9, -1), "look": (0.55, 0.05), "blush": 0.35, "tilt": -7},
    "arrogant": {"mouth": "smirk", "lid": 0.5, "brow": (-11, -5), "angle": (-3, 6), "look": (0.25, 0.7), "tilt": -9},
}

# each arm: (upper arm, forearm, hand). 0 hangs down, 90 points outwards, 180 up; negative goes across the body. First the arm on the left of the screen.
GESTURES: dict[str, tuple[tuple[float, float, str], tuple[float, float, str]]] = {
    "rest": ((9, 3, "relaxed"), (9, 3, "relaxed")),
    "wave": ((9, 3, "relaxed"), (72, 162, "open")),
    "point": ((9, 3, "relaxed"), (72, 92, "point")),
    "point_up": ((9, 3, "relaxed"), (44, 170, "point")),
    "explain": ((26, 78, "open"), (26, 78, "open")),
    "present": ((12, 4, "relaxed"), (48, 98, "open")),
    "think": ((22, -62, "relaxed"), (12, -150, "fist")),
    "hips": ((52, -38, "fist"), (52, -38, "fist")),
    "shrug": ((30, 112, "open"), (30, 112, "open")),
    "cheer": ((138, 168, "fist"), (138, 168, "fist")),
    "stop": ((9, 3, "relaxed"), (58, 172, "open")),
    "phone": ((10, 4, "relaxed"), (18, -128, "hold")),
    "offer": ((22, -78, "hold"), (22, -78, "hold")),
    "thumb": ((9, 3, "relaxed"), (30, 105, "thumb")),
    "despair": ((92, -168, "open"), (92, -168, "open")),
}
HAIR = ("short", "bob", "long", "bun", "curly", "spiky", "side", "tail", "none")
TOPS = ("tee", "sweater", "hoodie", "coat", "suit", "shirt", "dress")
EXTRAS = ("glasses", "beard", "moustache", "cap", "headphones", "freckles", "earrings", "scarf", "mole")
HANDS = ("relaxed", "open", "fist", "point", "thumb", "hold")
UPPER, FORE = 104, 92
RED = "#d8382b"


# ----------------------------------------------------------------------------- hands
def hand(id: str, shape: str = "relaxed", color: str = "#e9b08a", size: float = 1.0, thumb: int = -1, **kw: Any) -> Group:
    """A flat silhouette of one colour, from its wrist at (0, 0) downwards, about 80 px long with size 1: no fingers, folds or nails.
    thumb: -1 on the left, 1 on the right."""
    _one_of(shape, HANDS, "hand")
    part = lambda n, d: Path(f"{id}_{n}", d=d, fill=color)
    finger = lambda n, pts, w: part(n, tube(pts, w))
    wrist = finger("w", [(0, -8), (0, 26)], (31, 36))
    mitten = curve([(-17, 4), (-25, 30), (-24, 58), (-10, 80), (9, 81), (23, 62), (25, 34), (17, 4)])
    ball = curve([(0, 8), (-23, 16), (-31, 38), (-23, 61), (0, 69), (23, 61), (31, 38), (23, 16)])
    els = {
        "relaxed": lambda: [wrist, part("p", mitten), finger("t", [(-13, 20), (-28, 38), (-27, 54)], (18, 17, 14))],
        "open": lambda: [wrist, part("p", curve([(-16, 4), (-26, 28), (-28, 58), (-18, 84), (4, 91), (24, 80), (31, 54), (26, 26), (16, 4)])), finger("t", [(-12, 22), (-38, 32), (-52, 50)], (24, 21, 17))],
        "fist": lambda: [wrist, part("p", ball)],
        # short, fat and out of the side: a thin one in the middle would be another gesture
        "thumb": lambda: [wrist, part("p", ball), finger("t", [(-12, 24), (-36, 17), (-52, 10)], (30, 25, 23))],
        # an L: the finger continues the edge of the hand and the thumb opens to the other side of it
        "point": lambda: [wrist, part("p", place(ball, 6, 2, sx=0.86, sy=0.82)), finger("f", [(-9, 30), (-13, 70), (-15, 104)], (25, 22, 18)), finger("t", [(-8, 24), (-32, 26), (-48, 34)], (22, 20, 17))],
        "hold": lambda: [wrist, part("p", ball)],
    }[shape]()
    return Group(id, children=[Group(f"{id}_in", children=els, scale_x=-size if thumb > 0 else size, scale_y=size)], **kw)


class Character:
    def __init__(self, id: str, *, x: Any = 540, y: Any = 1500, size: float = 1.0, body: str | Body | None = None, face: Face | dict | None = None, skin: str | None = None, hair: str | None = None, hair_color: str | None = None, top: str = "sweater",
                 top_color: str = "#3f7f86", bottom_color: str = "#2d3a55", shoe_color: str = "#2a2430", shirt_color: str = "#f5efe2", eye_color: str | None = None, ink: str = "#33202a",
                 extras: Sequence[str] = (), accent: str = "#d9573f", build: float = 1.0, legs: float = 1.0, head_size: float = 1.0, turn: float = 0.0, sun: float = -125,
                 held: Element | None = None, finish: str | Finish | None = None, seed: int = 1) -> None:
        """body: "man", "woman" or a name of faces.BODIES. face: a faces.Face; what is not given is chosen from the id, so it is the same in every scene.
        turn: -1 to 1, the face looks to one side. sun: as in `drawing.solid`. held: an element in the hand on the right of the screen, drawn around the grip.
        finish: a handmade one, such as "gouache", over the whole figure."""
        self.finish = as_finish(finish)
        known = self._options()
        self.extras = tuple(_one_of(e, known["extra"], "extra") for e in extras)
        self.top = _one_of(top, known["top"], "top")
        shape, self.body_name = pick_body(body, id, seed, man="beard" in extras or "moustache" in extras, woman=top == "dress" or (face.get("mouth") if isinstance(face, dict) else face and face.mouth) in UNPAINTED)
        self.body = replace(shape, **{k: getattr(shape, k) * build for k in ("shoulder", "chest", "waist", "hip")}, arm=shape.arm * (1 + build) / 2, leg=shape.leg * build)
        self.hair = _one_of(hair or pick_hair(id, seed, self.body_name, "blunt" in known["hair"]), known["hair"], "hair")
        self.id, self.x, self.y, self.size = id, x, y, size
        self.skin = skin or rng_of(id, seed, "skin").choice(SKINS)
        self.hair_color = hair_color or pick_hair_color(id, seed, self.skin)
        self.face = pick_face(face, id, seed, self.body_name, self.skin, iris=eye_color)
        self.top_color, self.bottom_color, self.shoe_color, self.shirt_color, self.ink, self.accent = top_color, bottom_color, shoe_color, shirt_color, ink, accent
        self.build, self.legs, self.head_size, self.turn, self.sun, self.held, self.seed = build, legs * shape.tall, head_size, max(-1.0, min(1.0, turn)), sun, held, seed
        self.feelings: list[tuple[float, dict[str, Any]]] = []
        self.gestures: list[tuple[float, tuple]] = []
        self.looks: list[tuple[float, float, float]] = []
        self.speech: list[tuple[float, float]] = []

    def _options(self) -> dict[str, Sequence[str]]:
        return {"hair": HAIR, "top": TOPS, "extra": EXTRAS}

    # -- direction --------------------------------------------------------------
    def feel(self, name: str, at: float = 0.0, **changes: Any) -> Character:
        """An expression from `at` seconds on; `changes` adjust its values: feel("sad", 1.2, mouth="wavy")."""
        if name not in FEELINGS:
            raise ValueError(f"no feeling {name!r}: use {', '.join(FEELINGS)}")
        f = {**FEELINGS[name], **changes}
        _one_of(f["mouth"], MOUTHS, "mouth")
        self.feelings.append((at, f))
        return self

    def gaze(self, x: float, y: float = 0.0, at: float = 0.0) -> Character:
        """Where the eyes point, from -1 to 1 (0, 0 is the camera). The eyes go first; turn the head or point afterwards."""
        self.looks.append((at, x, y))
        return self

    def pose(self, name: str | tuple, at: float = 0.0) -> Character:
        """A gesture of GESTURES that ends arriving about 0.35 s after `at`, or your own ((upper, fore, hand), (upper, fore, hand))."""
        if isinstance(name, str) and name not in GESTURES:
            raise ValueError(f"no gesture {name!r}: use {', '.join(GESTURES)}")
        g = GESTURES[name] if isinstance(name, str) else name
        for arm in g:
            _one_of(arm[2], HANDS, "hand")
        self.gestures.append((at, g))
        return self

    def talk(self, start: float, end: float) -> Character:
        """Move the mouth between these seconds: for someone who speaks in the scene, not for the narrator."""
        self.speech.append((start, end))
        return self

    # -- drawing ----------------------------------------------------------------
    def _solid(self, name: str, d: str, color: str, shade: float = 0.2, **kw: Any) -> Group:
        return solid(f"{self.id}_{name}", d, color, sun=self.sun, shade=shade, **kw)

    def _track(self, rows: list[tuple[float, dict]], field: str, default: float, side: int | None = None) -> Any:
        """One number of the expressions over time, for one eye when they differ. It moves fast and settles."""
        def val(f: dict) -> float:
            v = f.get(field, default)
            return float(v[side or 0] if isinstance(v, tuple) else v)

        ks = [Key(0.0, val(rows[0][1]))]
        for t, f in rows[1:]:
            ks += [Key(max(ks[-1].t + 0.001, t - 0.02), ks[-1].value, "hold"), Key(max(ks[-1].t + 0.05, t + 0.16), val(f), (0.3, 1.25, 0.5, 1.0))]
        return Anim(ks) if len({k.value for k in ks}) > 1 else ks[0].value

    def _tinted(self, rows: list[tuple[float, dict]], change: Any = lambda c: c) -> Any:
        """A colour made from the skin (`change`), that follows it when an expression turns the face red or green."""
        at = [change(colour.mix(self.skin, f.get("tint", RED), 0.62 * f["flush"]) if f.get("flush") else self.skin) for _, f in rows]
        if len(set(at)) == 1:
            return at[0]
        ks: list[tuple] = [(0.0, at[0])]
        for (t, _), before, now in zip(rows[1:], at, at[1:], strict=False):
            start = max(ks[-1][0] + 0.001, t - 0.02)
            ks += [(start, before, "hold"), (start + 0.35, now)]
        return colour.colours(*ks)

    def _rows(self) -> list[tuple[float, dict]]:
        rows = sorted(self.feelings or [(0.0, FEELINGS["neutral"])], key=lambda r: r[0])
        return rows if rows[0][0] <= 0 else [(0.0, FEELINGS["neutral"]), *rows]

    def _eyes(self, rows: list[tuple[float, dict]], duration: float) -> tuple[Anim | None, Anim, Anim]:
        """Blinks (0 open, 1 shut) and where the eyes point."""
        rng, blinks = random.Random(self.seed * 7919), [t for t, _ in rows[1:]]
        t = 0.9 + rng.random() * 1.4
        while t < duration - 0.25:
            if all(abs(t - b) > 0.5 for b in blinks):
                blinks += [t, t + 0.24] if rng.random() < 0.18 else [t]
            t += 1.9 + rng.random() * 2.4
        shut: Any = None
        if blinks:
            ks = [Key(0, 0)]
            for b in sorted(blinks):
                if b - 0.07 > ks[-1].t:
                    ks += [Key(b - 0.07, 0, "hold"), Key(b, 1, "in"), Key(b + 0.03, 1, "hold"), Key(b + 0.13, 0, "out")]
            shut = Anim(ks)
        looks = sorted(self.looks)
        gx, gy = [Key(0, 0.0)], [Key(0, 0.0)]
        for at, lx, ly in looks:
            for ks, v in ((gx, lx), (gy, ly)):
                if at <= 0:
                    ks[0].value = v
                else:
                    ks += [Key(at, ks[-1].value, "hold"), Key(at + 0.09, v, "out")]          # eyes jump, they do not glide
        return shut, Anim(gx), Anim(gy)

    def _says(self, rows: list[tuple[float, dict]]) -> list[tuple[float, str]]:
        """Which mouth is seen from each moment on."""
        says = [(t, f["mouth"]) for t, f in rows]
        for a, b in self.speech:
            after = [m for t, m in says if t <= b][-1]
            mid = [r for r in says if not a <= r[0] <= b]
            r, t, seq = random.Random(self.seed + round(a * 100)), a, []
            while t < b - 0.04:
                seq.append((t, r.choice([k for k in ("a", "e", "o", "m", "e", "a") if not seq or k != seq[-1][1]])))
                t += r.uniform(0.09, 0.17)
            says = sorted([*mid, *seq, (b, after)])
        return says

    def _face(self, duration: float) -> Group:
        return draw_face(self, duration, nose_y=22, mouth_y=51, mouth_w=24, glint=True)

    @property
    def traits(self) -> dict[str, Any]:
        """What this person looks like, to compare with the others of the scene."""
        f = self.face
        return {"style": type(self).__name__, "eyes": f.eyes, "brows": f.brows, "nose": f.nose, "mouth": f.mouth, "skull": f.skull, "body": self.body_name, "hair": self.hair, "hair_color": self.hair_color, "skin": self.skin}

    def _hair(self) -> tuple[list[Element], list[Element]]:
        """What goes behind the body and what goes over the head."""
        c, i, back = self.hair_color, f"{self.id}_hair", colour.shadow(self.hair_color, 0.4)
        front = lambda pts, name="f": self._solid(f"hair_{name}", curve(pts), c, shade=0.1, lit=0.0)
        shine = Path(f"{i}_shine", d=tube([(-52, -66), (-22, -88), (12, -93)], (3, 9, 2)), fill=colour.light(c, 0.4), opacity=0.8)
        cap = [(-80, 4, "corner"), (-86, -44), (-58, -94), (0, -112), (58, -94), (86, -44), (80, 4, "corner")]
        if self.hair == "short":
            return [], [front([*cap, (68, -22), (58, -46), (20, -40), (-22, -58), (-54, -46), (-68, -20)]), shine]
        if self.hair == "side":
            return [], [front([*cap, (69, -18), (56, -52), (10, -58), (-30, -34), (-62, -24), (-70, -8)]), front([(-42, -100, "corner"), (-14, -126), (40, -120), (74, -92), (50, -72), (0, -80)], "q"), shine]
        if self.hair == "spiky":
            pts = [(-80, 2, "corner"), (-90, -38), (-110, -62, "corner"), (-80, -76), (-84, -116, "corner"), (-48, -104), (-34, -142, "corner"), (0, -112), (30, -144, "corner"), (44, -104), (84, -116, "corner"),
                   (80, -74), (108, -56, "corner"), (88, -34), (80, 2, "corner"), (66, -30, "corner"), (44, -36), (32, -62, "corner"), (8, -34), (-10, -60, "corner"), (-34, -34), (-50, -54, "corner"), (-64, -22)]
            return [], [front(pts)]
        if self.hair == "bob":
            return ([Path(f"{i}_b", d=curve([(-84, -40), (-92, 30), (-84, 84), (-40, 92), (40, 92), (84, 84), (92, 30), (84, -40), (0, -100)]), fill=back)],
                    [front([(-70, 72, "corner"), (-94, 62), (-94, -20), (-64, -94), (0, -114), (64, -94), (94, -20), (94, 62), (70, 72, "corner"), (74, 10), (58, -38), (16, -42), (-24, -40), (-60, -30), (-74, 12)]), shine])
        if self.hair == "long":
            return ([Path(f"{i}_b", d=curve([(-80, -50), (-104, 50), (-112, 160), (-70, 196), (0, 178), (70, 196), (112, 160), (104, 50), (80, -50), (0, -104)]), fill=back)],
                    [front([(-78, 96, "corner"), (-98, 60), (-92, -24), (-60, -96), (0, -114), (60, -96), (92, -24), (98, 60), (78, 96, "corner"), (76, 16), (54, -42), (4, -84, "corner"), (-54, -42), (-76, 16)]), shine])
        if self.hair in ("bun", "tail"):
            extra = [Path(f"{i}_b", d=curve([(-44, -128), (-30, -164), (6, -172), (40, -154), (44, -122), (0, -98)]), fill=back)] if self.hair == "bun" else \
                    [Path(f"{i}_b", d=tube([(48, -92), (128, -84), (134, 24), (108, 104)], (34, 60, 50, 8)), fill=back)]
            return extra, [front([(-76, 0, "corner"), (-86, -44), (-58, -94), (0, -110), (58, -94), (86, -44), (76, 0, "corner"), (66, -34), (34, -64), (0, -72), (-34, -64), (-66, -34)]), shine]
        if self.hair == "curly":
            r = random.Random(self.seed)
            ring = [(-94, 34), (-108, -8), (-104, -56), (-76, -98), (-32, -124), (16, -126), (62, -108), (98, -70), (110, -20), (98, 30)]
            puffs = [Ellipse(f"{i}_p{k}", x=x, y=y, rx=33 + r.uniform(-3, 5), ry=32 + r.uniform(-3, 5), fill=back if k % 3 == 0 else c) for k, (x, y) in enumerate(ring)]
            top = [Ellipse(f"{i}_t{k}", x=x, y=y, rx=26, ry=22, fill=c if k % 2 else colour.light(c, 0.12)) for k, (x, y) in enumerate([(-58, -62), (-22, -78), (18, -80), (54, -64)])]
            return puffs, top
        return [], []

    def _body(self, name: str) -> list[Element]:
        """The torso with its clothes, around (0, 0) = the middle of the hips, upwards."""
        c, i, m = self.top_color, f"{self.id}_{name}", self.body
        dark, fold = colour.shadow(c, 0.5), colour.shadow(c, 0.38)
        d_at = [(-190, m.shoulder / 62), (-150, m.chest / 57), (-76, m.waist / 49), (14, m.hip / 47)]    # the garments are drawn for an ordinary man
        wide = lambda y: 1 + 0.72 * (next((v + (v2 - v) * (y - a) / (b - a) for (a, v), (b, v2) in pairwise(d_at) if a <= y <= b), d_at[0][1] if y < -190 else d_at[-1][1]) - 1)
        w = lambda pts: symmetric([(p[0] * (wide(p[1]) if p[1] > -200 else (1 + m.neck) / 2), *p[1:]) for p in pts])
        base = {"tee": [(0, -208), (30, -206), (76, -190), (88, -150), (70, -80), (70, 14, "corner")], "shirt": [(0, -208), (30, -206), (76, -190), (88, -150), (68, -80), (70, 10, "corner")],
                "sweater": [(0, -210), (32, -208), (80, -188), (92, -146), (78, -70), (76, 8), (66, 20, "corner")], "hoodie": [(0, -212), (36, -208), (84, -186), (96, -140), (84, -60), (80, 14), (68, 26, "corner")],
                "coat": [(0, -210), (32, -208), (82, -188), (92, -146), (76, -78), (92, 30), (104, 104, "corner")], "suit": [(0, -208), (32, -206), (88, -192), (98, -150), (76, -70), (84, 36, "corner")],
                "dress": [(0, -206), (28, -204), (70, -190), (80, -150), (58, -82), (92, 20), (120, 108, "corner")]}[self.top]
        d = w(base)
        inside: list[Element] = []
        over: list[Element] = []
        neck = curve([(-30, -214), (0, -184), (30, -214), (0, -226)])
        if self.top in ("suit", "coat"):
            deep = -96 if self.top == "suit" else -132
            v = f"M-34 -216L0 {deep}L34 -216Z"
            inside += [Path(f"{i}_v", d=v, fill=self.shirt_color)]
            if self.top == "suit":
                inside.append(Path(f"{i}_tie", d=soft([(-9, -196), (9, -196), (13, -120), (0, -98), (-13, -120)], 4), fill=self.accent))
            lapel = curve([(30, -216, "corner"), (54, -196, "corner"), (44, -158, "corner"), (0, deep, "corner"), (0, deep - 14, "corner")])
            inside += [Path(f"{i}_front", d=f"M0 {deep}V130", fill=None, stroke=dark, stroke_width=3), Path(f"{i}_l1", d=lapel, fill=fold), Path(f"{i}_l2", d=mirror(lapel), fill=fold)]
            inside += [Ellipse(f"{i}_b{k}", x=15, y=y, rx=5.5, fill=dark if self.top == "suit" else self.shirt_color) for k, y in enumerate((-70, -34) if self.top == "suit" else (-104, -62, -20, 22))]
        elif self.top == "shirt":
            inside += [Path(f"{i}_front", d="M0 -190V30", fill=None, stroke=dark, stroke_width=3), *[Ellipse(f"{i}_b{k}", x=8, y=-160 + 36 * k, rx=3.6, fill=dark) for k in range(5)]]
            collar = soft([(2, -194), (30, -220), (46, -200), (24, -172)], 4)
            over += [Path(f"{i}_co", d=collar, fill=colour.light(c, 0.35)), Path(f"{i}_co2", d=mirror(collar), fill=colour.light(c, 0.35))]
        elif self.top == "hoodie":
            inside += [Path(f"{i}_po", d=soft([(-44, -64), (44, -64), (58, -8), (-58, -8)], 14), fill=fold)]
            over += [Path(f"{i}_hood", d=curve([(-58, -196), (-40, -222), (0, -214), (40, -222), (58, -196), (30, -170), (0, -160), (-30, -170)]), fill=fold), Path(f"{i}_hh", d=curve([(-30, -216), (0, -178), (30, -216), (0, -228)]), fill=self.skin),
                     *[Path(f"{i}_st{k}", d=f"M{x} -168Q{x * 1.2} -140 {x * 1.05} -112", fill=None, stroke=self.shirt_color, stroke_width=5) for k, x in enumerate((-14, 14))]]
        elif self.top == "sweater":
            inside += [Rect(f"{i}_hem", y=12, w=260, h=22, fill=fold)]
            over += [Path(f"{i}_nk", d=curve([(-38, -212), (0, -176), (38, -212), (0, -230)]), fill=fold)]
        elif self.top == "dress":
            inside += [Rect(f"{i}_belt", y=-80, w=260, h=14, fill=self.accent), *[Path(f"{i}_pl{k}", d=f"M{x * 0.5} -70Q{x * 0.8} 10 {x} 120", fill=None, stroke=dark, stroke_width=3) for k, x in enumerate((-60, 8, 66))]]
        if self.top in ("tee", "sweater", "dress"):
            over.append(Path(f"{i}_ne", d=neck, fill=self.skin))
        if m.bust:                                                             # a fold under the chest, nothing more
            x = 72 * wide(-150)
            inside.append(Path(f"{i}_bust", d="".join(tube([(s * x * 0.9, -130), (s * x * 0.52, -114 + 6 * m.bust), (s * x * 0.14, -122)], (1, 5, 1)) for s in (-1, 1)), fill=fold, opacity=0.3 + 0.5 * m.bust))
        out: list[Element] = [self._solid(name, d, c, shade=0.16, inside=inside), *over]
        neck = 0.62 + 0.36 * m.neck
        out.append(Path(f"{i}_neck", d=tube([(0, -186), (0, -250)], (46 * neck, 48 * neck), "flat"), fill=colour.shadow(self.skin, 0.4)))
        if "scarf" in self.extras:
            a = self.accent
            out += [Path(f"{i}_s2", d=tube([(26, -204), (36, -150), (30, -96)], (30, 34, 32), "flat"), fill=colour.shadow(a, 0.4)), Path(f"{i}_s1", d=tube([(-52, -214), (0, -194), (52, -214)], (34, 44, 34)), fill=a)]
        return out

    def _spread(self, ks: list[tuple[float, tuple]]) -> list[tuple[float, tuple]]:
        """The arms of a broad body hang further out."""
        away = lambda a: (a[0] + self.body.open, a[1] + self.body.open * 0.6, a[2]) if abs(a[0]) < 30 and abs(a[1]) < 20 else a
        return [(t, (away(g[0]), away(g[1]))) for t, g in ks]

    def _arm(self, s: int, ks: list[tuple[float, tuple]]) -> Group:
        n = 0 if s < 0 else 1
        i, c, b = f"{self.id}_arm{n}", self.top_color, 0.4 + 0.58 * self.body.arm
        long = self.top not in ("tee", "dress")

        def turn(k: int) -> Any:
            rows = [(t, -s * (g[n][k] - (g[n][0] if k else 0))) for t, g in ks]
            if len({v for _, v in rows}) == 1:
                return rows[0][1]
            out = [Key(0, rows[0][1])]
            for t, v in rows[1:]:
                t += 0.06 * k                                                  # the forearm arrives after the upper arm
                out += [Key(max(t, out[-1].t + 0.001), out[-1].value, "hold"), Key(max(t, out[-1].t) + 0.42, v, (0.25, 1.16, 0.45, 1.0))]
            return Anim(out)

        hands = [(t + (0.16 if t > 0 else 0), f"{g[n][2]}{'_up' if abs(g[n][1]) > 60 else ''}") for t, g in ks]
        waves = [(t, g) for t, g in ks if g == GESTURES["wave"]]
        palm = Group(f"{i}_hand", y=FORE - 4, rotation=_rock([t for t, _ in waves], s, [t for t, _ in ks]) if waves and s > 0 else 0)
        for h in dict.fromkeys(x for _, x in hands):
            shape, _, up = h.partition("_")
            palm.add(Group(f"{i}_h_{h}", opacity=_switch(hands, h), children=[hand(f"{i}_hh_{h}", shape, self.skin, 0.5 + 0.16 * b, thumb=(s if up else -s))]))
        if self.held is not None and s > 0:
            palm.children.insert(0, Group(f"{i}_held", y=24, rotation=0, children=[self.held]))
        cuff = [Path(f"{i}_cuff", d=tube([(0, FORE - 13), (0, FORE + 1)], (33 * b, 31 * b), "flat"), fill=colour.shadow(c, 0.38) if self.top != "suit" else self.shirt_color)] if long else []
        fore = Group(f"{i}_fore", y=UPPER, rotation=turn(1), children=[palm, solid(f"{i}_fb", tube([(0, 0), (0, FORE - 6)], (39 * b, 30 * b) if long else (30 * b, 23 * b)), c if long else self.skin, sun=self.sun, shade=0.14), *cuff])
        sleeve = solid(f"{i}_ub", tube([(0, 6), (0, UPPER)], (52 * b, 39 * b)), c, sun=self.sun, shade=0.14) if long else \
            Group(f"{i}_us", children=[Path(f"{i}_sk", d=tube([(0, 10), (0, UPPER)], (34 * b, 30 * b)), fill=self.skin), solid(f"{i}_ub", soft([(-24 * b, -16, 20), (24 * b, -16, 20), (27 * b, 56), (-27 * b, 56)], 6), c, sun=self.sun, shade=0.16)])
        folded = any(g[n][1] < -90 for _, g in ks)                              # a forearm folded back to the chin comes in front of the sleeve
        return Group(i, x=s * (74 * (1 + 0.72 * (self.body.shoulder / 62 - 1)) - 14 * (b - 1)), y=-172, rotation=turn(0), children=[sleeve, fore] if folded else [fore, sleeve])

    def _head(self, duration: float) -> tuple[Group, list[Element]]:
        i = f"{self.id}_head"
        behind, over = self._hair()
        rows = self._rows()
        flushed = lambda change: self._tinted(rows, change)
        jaw = [(q[0] * 0.96, q[1] + 6) for q in SKULLS[self.face.skull]]
        ears = [e for s in (-1, 1) for e in (Ellipse(f"{i}_ear{s + 1}", x=s * 77 - self.turn * 9, y=8, rx=14, ry=20, fill=flushed(lambda c: c)), Ellipse(f"{i}_ei{s + 1}", x=s * 78 - self.turn * 9, y=9, rx=7, ry=11, fill=flushed(lambda c: colour.shadow(c, 0.4))))]
        skull = symmetric([(0, -92), (46, -82), (77, -40), *jaw, (0, jaw[-1][1] + 9)])
        els: list[Element] = [*ears, self._solid("skull", skull, self.skin, shade=0.13)]
        if tint := next((f.get("tint", RED) for _, f in rows if f.get("flush")), None):
            els.append(Path(f"{i}_flush", d=skull, fill=tint, opacity=_scaled(self._track(rows, "flush", 0.0), 0.62)))
        if "beard" in self.extras:
            els.append(self._solid("beard", curve([(-78, -6, "corner"), (-jaw[1][0] - 7, jaw[1][1] - 4), (-jaw[2][0] - 14, jaw[2][1] + 8), (0, jaw[2][1] + 28), (jaw[2][0] + 14, jaw[2][1] + 8), (jaw[1][0] + 7, jaw[1][1] - 4), (78, -6, "corner"), (62, 26), (36, 30), (0, 28), (-36, 30), (-62, 26)]), self.hair_color, shade=0.1))
        face = self._face(duration)
        if "beard" in self.extras:                                             # room for the mouth
            face.children.insert(0, Ellipse(f"{i}_lip", x=self.turn * 4, y=54, rx=31, ry=13, fill=colour.shadow(self.skin, 0.2)))
        els.append(face)
        if "moustache" in self.extras:
            m = curve([(0, 34, "corner"), (22, 32), (46, 48, "corner"), (22, 50), (0, 44, "corner"), (-22, 50), (-46, 48, "corner"), (-22, 32)])
            els.append(Path(f"{i}_mo", x=self.turn * 20, d=m, fill=self.hair_color))
        els += over
        x = self.turn * 16
        if "glasses" in self.extras:
            els += [Group(f"{i}_gl", x=x, children=[*[Rect(f"{i}_g{s + 1}", x=s * 34, y=1, w=56, h=50, r=19, fill="#ffffff22", stroke=self.accent, stroke_width=6) for s in (-1, 1)], Path(f"{i}_gb", d="M-7 -3Q0 -9 7 -3", fill=None, stroke=self.accent, stroke_width=6)])]
        if "cap" in self.extras:
            a = self.accent
            els += [self._solid("cap", curve([(-88, -40, "corner"), (-84, -86), (-44, -122), (0, -130), (44, -122), (84, -86), (88, -40, "corner")]), a, shade=0.12),
                    Path(f"{i}_visor", x=self.turn * 14, d=curve([(-86, -58), (0, -80), (86, -58), (98, -40), (0, -56), (-98, -40)]), fill=colour.shadow(a, 0.5))]
        if "headphones" in self.extras:
            els += [Path(f"{i}_hb", d=tube([(-90, -4), (-78, -88), (0, -126), (78, -88), (90, -4)], (12, 15, 12)), fill=self.ink), *[Path(f"{i}_hp{s + 1}", d=place(soft([(-15, -30), (15, -30), (15, 30), (-15, 30)], 13), s * 91, 10), fill=self.accent) for s in (-1, 1)]]
        if "earrings" in self.extras:
            els += [Ellipse(f"{i}_er{s + 1}", x=s * 79, y=36, rx=6, fill=self.accent) for s in (-1, 1)]
        els += draw_effects(self)
        tilt = _sum(0, self._track(rows, "tilt", 0.0) if len(rows) > 1 else Anim([Key(0, rows[0][1].get("tilt", 0.0))]), loop((0, 0.0), (1.7, 0.9, "sine_in_out"), (3.4, 0.0, "sine_in_out")))
        k = self.head_size
        make = lambda name, kids: Group(name, y=-216, rotation=tilt, scale_x=k, scale_y=k, children=[Group(f"{name}_c", y=-96, children=kids)])
        return make(i, els), [make(f"{i}_back", behind)] if behind else []

    def element(self, duration: float) -> Group:
        """The finished character, in local time of the scene."""
        i, leg = self.id, 236 * self.legs
        ks = sorted(self.gestures or [(0.0, GESTURES["rest"])], key=lambda r: r[0])
        ks = self._spread(ks if ks[0][0] <= 0 else [(0.0, GESTURES["rest"]), *ks])
        head, behind = self._head(duration)
        skirt = self.top == "dress"
        legs: list[Element] = []
        g_, hip = 0.45 + 0.52 * self.body.leg, 68 * (1 + 0.72 * (self.body.hip / 47 - 1))
        mid = max(hip - 33 * g_, 26)
        foot = max(41, mid + 3)
        for s in (-1, 1):
            n = s + 1
            pants = tube([(s * mid, 0), (s * (mid + 3), leg * 0.5), (s * foot, leg - 18)], (66 * g_, 50 * g_, 38 + 6 * g_) if not skirt else (36 * g_, 32 * g_, 24), "flat")
            legs += [solid(f"{i}_leg{n}", pants, self.bottom_color if not skirt else self.skin, sun=self.sun, shade=0.2),
                     solid(f"{i}_shoe{n}", place(curve([(-21, leg - 22, "corner"), (19, leg - 22, "corner"), (41, leg - 5), (39, leg, "corner"), (-23, leg, "corner")]), s * foot, 0, sx=s, sy=1), self.shoe_color, sun=self.sun, shade=0.2)]
        hips = Path(f"{i}_hips", d=soft([(-hip, -2), (hip, -2), (hip - 2, 34), (0, 48), (2 - hip, 34)], 14), fill=self.bottom_color)
        breath = loop((0, 1.0), (1.5, 1.012, "sine_in_out"), (3.0, 1.0, "sine_in_out"))
        arms = [self._arm(-1, ks), self._arm(1, ks)]
        up = Group(f"{i}_up", scale_y=breath, children=[*behind, *self._body("torso"), head, *arms])
        # a hand that goes to the head passes in front of it; the others hang beside the body
        body = Group(f"{i}_body", y=-leg, children=[*legs, *([] if skirt else [hips]), up])
        g = Group(i, x=self.x, y=self.y, finish=self.finish, children=[contact(f"{i}_floor", 150 + 2 * foot, y=1), body])
        g.person = self.traits
        return g.scale(self.size)


def _rock(starts: list[float], s: int, changes: list[float]) -> Anim:
    """The hand of a greeting: three swings after each start."""
    ks = [Key(0, 0)]
    for t in starts:
        stop = min([c for c in changes if c > t], default=t + 9)
        for k in range(7):
            at = t + 0.4 + 0.17 * k
            if at < stop:
                ks.append(Key(at, 0 if k in (0, 6) else 16 * s * (-1) ** k, "sine_in_out"))
    return keys(*[(k.t, k.value, k.ease) for k in ks])
