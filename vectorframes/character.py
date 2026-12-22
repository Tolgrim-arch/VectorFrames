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
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, Key, Layered, keys, loop
from vectorframes.drawing import contact, curve, mirror, place, soft, solid, symmetric, tube
from vectorframes.elements import Element, Ellipse, Group, Path, Rect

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
}

# each arm: (upper arm, forearm, hand). 0 hangs down, 90 points outwards, 180 up; negative goes across the body. First the arm on the left of the screen.
GESTURES: dict[str, tuple[tuple[float, float, str], tuple[float, float, str]]] = {
    "rest": ((9, 3, "relaxed"), (9, 3, "relaxed")),
    "wave": ((9, 3, "relaxed"), (72, 162, "open")),
    "point": ((9, 3, "relaxed"), (72, 92, "point")),
    "point_up": ((9, 3, "relaxed"), (44, 170, "point")),
    "explain": ((26, 78, "open"), (26, 78, "open")),
    "present": ((12, 4, "relaxed"), (48, 98, "open")),
    "think": ((22, -62, "relaxed"), (56, -128, "fist")),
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
EXTRAS = ("glasses", "beard", "moustache", "cap", "headphones", "freckles", "earrings", "scarf")
HANDS = ("relaxed", "open", "fist", "point", "thumb", "hold")
MOUTHS = ("calm", "smile", "laugh", "frown", "wavy", "snarl", "o", "teeth", "side", "smirk", "flat", "a", "e", "m")
UPPER, FORE = 104, 92


def _one_of(v: str, known: Sequence[str], what: str) -> str:
    if v not in known:
        raise ValueError(f"no {what} {v!r}: use {', '.join(known)}")
    return v


# ----------------------------------------------------------------------------- hands
def hand(id: str, shape: str = "relaxed", color: str = "#e9b08a", size: float = 1.0, thumb: int = -1, **kw: Any) -> Group:
    """A hand from its wrist at (0, 0) downwards, 100 px long with size 1. thumb: -1 on the left, 1 on the right. For a close-up, size 5."""
    _one_of(shape, HANDS, "hand")
    dark, fold = colour.shadow(color, 0.42), colour.shadow(color, 0.75)
    finger = lambda n, pts, w, c=color: Path(f"{id}_{n}", d=tube(pts, w), fill=c)
    palm = curve([(-15, -8), (-22, 14), (-27, 36), (-22, 53), (-3, 58), (18, 54), (25, 38), (21, 12), (15, -8)])
    els: list[Element]
    if shape == "open":
        els = [finger("f4", [(19, 40), (28, 62), (33, 78)], (13, 12, 9)), finger("f3", [(9, 48), (13, 74), (15, 94)], (15, 14, 10)),
               finger("f2", [(-4, 50), (-5, 78), (-5, 100)], (15.5, 14, 10)), finger("f1", [(-16, 46), (-21, 70), (-23, 90)], (15, 14, 10)),
               Path(f"{id}_palm", d=palm, fill=color), finger("th", [(-14, 14), (-34, 27), (-47, 46)], (21, 17, 12)),
               Path(f"{id}_l", d="M-14 22Q-3 29 -2 47", fill=None, stroke=dark, stroke_width=2.6)]
    elif shape == "relaxed":
        els = [finger("f4", [(17, 42), (22, 60), (17, 72)], (13, 12, 9), dark), finger("f3", [(9, 46), (13, 70), (7, 84)], (15, 14, 10)),
               finger("f2", [(-2, 48), (1, 76), (-5, 90)], (15, 14, 10), colour.shadow(color, 0.2)), finger("f1", [(-13, 46), (-13, 70), (-18, 84)], (15, 14, 10)),
               Path(f"{id}_palm", d=palm, fill=color), finger("th", [(-15, 14), (-27, 34), (-26, 54)], (20, 16, 11))]
    elif shape == "fist":
        els = [Path(f"{id}_palm", d=curve([(-15, -8), (-24, 14), (-28, 36), (-23, 58), (-4, 64), (18, 61), (27, 42), (22, 14), (15, -8)]), fill=color),
               *[Path(f"{id}_k{i}", d=f"M{x} 40Q{x + 1.5} 52 {x + 1} 61", fill=None, stroke=dark, stroke_width=2.6) for i, x in enumerate((-12, 1, 13))],
               finger("th", [(-20, 18), (-20, 36), (0, 42)], (19, 17, 13)), Path(f"{id}_l", d="M-11 48Q0 51 7 45", fill=None, stroke=fold, stroke_width=2.4)]
    elif shape == "point":
        els = [finger("f1", [(-13, 44), (-14, 76), (-14, 104)], (16, 14, 10)), Path(f"{id}_palm", d=curve([(-15, -8), (-23, 14), (-26, 38), (-17, 55), (0, 62), (19, 58), (26, 40), (21, 12), (15, -8)]), fill=color),
               *[Path(f"{id}_k{i}", d=f"M{x} 42Q{x + 1.5} 52 {x + 1} 59", fill=None, stroke=dark, stroke_width=2.6) for i, x in enumerate((2, 13))],
               finger("th", [(-17, 14), (-19, 34), (3, 40)], (19, 16, 12)), Path(f"{id}_l", d="M-9 46Q2 49 10 43", fill=None, stroke=fold, stroke_width=2.4)]
    elif shape == "thumb":
        els = [finger("th", [(-12, 22), (-34, 14), (-58, 8)], (24, 18, 13)), Path(f"{id}_palm", d=curve([(-15, -8), (-24, 14), (-26, 36), (-20, 58), (-2, 64), (19, 61), (27, 42), (22, 14), (15, -8)]), fill=color),
               *[Path(f"{id}_k{i}", d=f"M-14 {y}Q4 {y + 3} 20 {y - 1}", fill=None, stroke=dark, stroke_width=2.6) for i, y in enumerate((30, 41, 52))]]
    else:                                                                      # hold: around something that is drawn before the hand
        els = [Path(f"{id}_palm", d=curve([(-15, -8), (-22, 14), (-25, 34), (-14, 50), (4, 54), (20, 48), (25, 32), (20, 10), (15, -8)]), fill=color),
               *[finger(f"f{i}", [(18, 14 + 11 * i), (2, 17 + 11 * i), (-13, 16 + 11 * i)], (13, 13, 11), color if i % 2 else colour.shadow(color, 0.16)) for i in range(4)],
               finger("th", [(-14, 8), (-30, 22), (-31, 40)], (19, 16, 12))]
    g = Group(id, children=[Group(f"{id}_in", children=els, scale_x=-size if thumb > 0 else size, scale_y=size)], **kw)
    return g


# ----------------------------------------------------------------------------- the face
def _mouth(id: str, kind: str, w: float, ink: str, inside: str, lip: float) -> Element:
    """w: half its width. Lines are drawn as shapes with thin ends, open mouths with teeth and tongue."""
    line = lambda *pts, t=1.0: Path(id, d=tube(pts, (2.2 * t, lip * t, 2.2 * t)), fill=ink)
    if kind == "calm":
        return line((-w * 0.62, -1), (0, 3.5), (w * 0.62, -1))
    if kind == "smile":
        return line((-w, -6), (0, 9), (w, -6))
    if kind == "frown":
        return line((-w * 0.8, 8), (0, -4), (w * 0.8, 8))
    if kind == "wavy":
        return line((-w * 0.85, 5), (-w * 0.3, -2), (w * 0.25, 4), (w * 0.85, 0))
    if kind == "side":
        return line((-w * 0.45, 4), (w * 0.2, 2), (w * 0.85, -5))
    if kind == "smirk":
        return line((-w * 0.7, 2), (w * 0.15, 6), (w * 0.95, -8))
    if kind in ("flat", "m"):
        return line((-w * 0.6, 1), (0, 0), (w * 0.6, 1))
    k = {"laugh": (1.0, -8, 32), "o": (0.42, -11, 17), "teeth": (0.95, -9, 11), "a": (0.6, -8, 21), "e": (0.85, -6, 12), "snarl": (0.8, -7, 10)}[kind]
    hw, top, low = w * k[0], k[1], k[2]
    if kind == "laugh":
        d = curve([(-hw, top, "corner"), (0, top + 5), (hw, top, "corner"), (hw * 0.62, low * 0.72), (0, low), (-hw * 0.62, low * 0.72)])
    elif kind == "snarl":
        d = curve([(-hw, low, "corner"), (-hw * 0.6, top), (0, top + 2), (hw * 0.6, top), (hw, low, "corner"), (0, low - 5)])
    elif kind == "teeth":
        d = soft([(-hw, top), (hw, top), (hw * 0.92, low), (-hw * 0.92, low)], 7)
    else:
        d = curve([(-hw, (top + low) / 2 - 2), (0, top), (hw, (top + low) / 2 - 2), (0, low)])
    parts: list[Element] = [Rect(f"{id}_in", y=(top + low) / 2, w=2.4 * w, h=90, fill=inside)]
    if kind in ("laugh", "a"):
        parts.append(Ellipse(f"{id}_to", y=low + 1, rx=hw * 0.62, ry=(low - top) * 0.34, fill="#e2746c"))
    if kind in ("laugh", "e", "a"):
        parts.append(Rect(f"{id}_te", y=top + (4 if kind == "laugh" else 0), w=2.4 * w, h=13 if kind == "laugh" else 9, fill="#fffaf2"))
    if kind in ("teeth", "snarl"):
        parts += [Rect(f"{id}_te", y=(top + low) / 2, w=2.4 * w, h=60, fill="#fffaf2"), Rect(f"{id}_tl", y=(top + low) / 2, w=2.4 * w, h=2.4, fill=colour.mix("#fffaf2", ink, 0.45))]
    return Group(id, children=parts, clip=Path(f"{id}_c", d=d))


def _switch(rows: list[tuple[float, str]], name: str) -> Anim | float:
    """Opacity of one drawing among several that take turns: rows are (time, which one), in order."""
    ks = [Key(max(0.0, t), 1 if n == name else 0, "hold") for t, n in rows]
    return Anim(ks) if len({k.value for k in ks}) > 1 else ks[0].value


HEAD = symmetric([(0, -92), (46, -82), (75, -40), (77, 8), (64, 52), (36, 84), (0, 95)])


class Character:
    def __init__(self, id: str, *, x: Any = 540, y: Any = 1500, size: float = 1.0, skin: str = "#eeb890", hair: str = "short", hair_color: str = "#3b2723", top: str = "sweater",
                 top_color: str = "#3f7f86", bottom_color: str = "#2d3a55", shoe_color: str = "#2a2430", shirt_color: str = "#f5efe2", eye_color: str = "#4a3426", ink: str = "#33202a",
                 extras: Sequence[str] = (), accent: str = "#d9573f", build: float = 1.0, legs: float = 1.0, head_size: float = 1.0, turn: float = 0.0, sun: float = -125,
                 held: Element | None = None, seed: int = 1) -> None:
        """turn: -1 to 1, the face looks to one side. sun: as in `drawing.solid`. held: an element in the hand on the right of the screen, drawn around the grip."""
        self.id, self.x, self.y, self.size, self.skin, self.hair_color = id, x, y, size, skin, hair_color
        self.hair, self.top = _one_of(hair, HAIR, "hair"), _one_of(top, TOPS, "top")
        self.extras = tuple(_one_of(e, EXTRAS, "extra") for e in extras)
        self.top_color, self.bottom_color, self.shoe_color, self.shirt_color, self.eye_color, self.ink, self.accent = top_color, bottom_color, shoe_color, shirt_color, eye_color, ink, accent
        self.build, self.legs, self.head_size, self.turn, self.sun, self.held, self.seed = build, legs, head_size, max(-1.0, min(1.0, turn)), sun, held, seed
        self.feelings: list[tuple[float, dict[str, Any]]] = []
        self.gestures: list[tuple[float, tuple]] = []
        self.looks: list[tuple[float, float, float]] = []
        self.speech: list[tuple[float, float]] = []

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

    def _face(self, duration: float) -> Group:
        i, turn = f"{self.id}_face", self.turn
        rows = sorted(self.feelings or [(0.0, FEELINGS["neutral"])], key=lambda r: r[0])
        if rows[0][0] > 0:
            rows.insert(0, (0.0, FEELINGS["neutral"]))
        skin_dark, lash = colour.shadow(self.skin, 0.5), self.ink
        g = Group(i, x=turn * 17)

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

        for s, side in ((-1, 0), (1, 1)):
            far = 1 - 0.22 * max(0.0, turn * s)
            rx, ry, ex = 15.5 * far, 19.0, s * 33 * (1 - 0.1 * max(0.0, turn * s)) - turn * 1.5
            e = f"{i}_e{side}"
            look = [(t, {"x": f.get("look", (0, 0))[0], "y": f.get("look", (0, 0))[1]}) for t, f in rows]
            px = _sum(turn * 3, _sum(0, *[_scaled(a, rx * 0.44) for a in (Anim(gx), self._track(look, "x", 0))]))
            py = _sum(1, _sum(0, *[_scaled(a, ry * 0.36) for a in (Anim(gy), self._track(look, "y", 0))]))
            ir = 11.6
            iris = Group(f"{e}_iris", x=px, y=py, children=[Ellipse(f"{e}_i", rx=ir * far, ry=ir * 1.12, fill=self.eye_color), Ellipse(f"{e}_pu", rx=ir * 0.58 * far, ry=ir * 0.68, fill="#17101a"),
                                                            Ellipse(f"{e}_g", x=-3.8, y=-4.6, rx=3.4, ry=3.8, fill="#ffffff"), Ellipse(f"{e}_g2", x=4.2, y=5, rx=1.7, ry=1.7, fill="#ffffff", opacity=0.7)])
            iris.scale(self._track(rows, "iris", 1.0))
            lid = _sum(-ry * 2.12, _scaled(self._track(rows, "lid", 0.06, side), ry * 2), *([_scaled(shut, ry * 2.1)] if shut else []))
            slant = self._track(rows, "slant", 0, side)
            top = Group(f"{e}_lid", y=_limit(lid, -ry * 2.12, ry * 0.12), rotation=_scaled(slant, -s), children=[
                Rect(f"{e}_ls", y=0, w=rx * 4, h=ry * 2.2, fill=skin_dark), Rect(f"{e}_ll", y=ry * 1.1, w=rx * 4, h=4.6, r=2, fill=lash)])
            low = Ellipse(f"{e}_low", y=_scaled(self._track(rows, "low", 0, side), -ry * 2, ry * 2.02), rx=rx * 1.9, ry=ry, fill=self.skin)
            white = curve([(-rx, 1), (-rx * 0.6, -ry * 0.86), (0, -ry), (rx * 0.66, -ry * 0.84), (rx, 1), (rx * 0.62, ry * 0.84), (0, ry), (-rx * 0.62, ry * 0.84)])
            closed = [(t, "shut" if f.get("closed") else "open") for t, f in rows]
            wide = self._track(rows, "open", 1.0)
            eye = Group(f"{e}_eye", scale_y=wide, scale_x=wide, opacity=_switch(closed, "open"), children=[Group(f"{e}_ball", clip=Path(f"{e}_c", d=white), children=[
                Rect(f"{e}_w", w=rx * 4, h=ry * 4, fill="#fffdf8"), Rect(f"{e}_sh", y=-ry, w=rx * 4, h=11, fill="#d9d3dc"), iris, top, low])])
            lashes = curve([(-rx * 1.12, 0), (-rx * 0.62, -ry * 0.9), (0, -ry * 1.08), (rx * 0.62, -ry * 0.9), (rx * 1.12, 0)], closed=False)
            eye.add(Path(f"{e}_line", d=lashes, fill=None, stroke=lash, stroke_width=4.2))
            g.add(Group(f"{e}", x=ex, children=[eye, Path(f"{e}_arc", d=tube([(-rx * 1.05, 5), (0, -11), (rx * 1.05, 5)], (3, 6, 3)), fill=lash, opacity=_switch(closed, "shut"))]))
            brow = Path(f"{e}_brow", x=ex + s * 1.5, y=_sum(-36, self._track(rows, "brow", 0, side)), rotation=_scaled(self._track(rows, "angle", 0, side), -s if s > 0 else 1),
                        d=tube([(-s * 17 * far, 2.5), (s * 1, -3.6), (s * 18 * far, 2)], (8.4, 7.6, 3)), fill=colour.mix(self.hair_color, self.ink, 0.25) if self.hair != "none" else self.ink)
            g.add(brow)
            if "beard" not in self.extras:
                g.add(Ellipse(f"{e}_ck", x=ex + s * 14, y=33, rx=15 * far, ry=9, fill=colour.mix(self.skin, "#e2473c", 0.42), opacity=self._track(rows, "blush", 0.0)))
        nose = colour.shadow(self.skin, 0.5)
        g.add(Path(f"{i}_nose", x=turn * 6, y=22, d=curve([(-8, 3), (0, -2), (8, 3), (4, 8), (0, 9), (-4, 8)]), fill=nose))

        says = [(t, f["mouth"]) for t, f in rows]
        for a, b in self.speech:
            after = [m for t, m in says if t <= b][-1]
            mid = [r for r in says if not a <= r[0] <= b]
            r, t, seq = random.Random(self.seed + round(a * 100)), a, []
            while t < b - 0.04:
                seq.append((t, r.choice([k for k in ("a", "e", "o", "m", "e", "a") if not seq or k != seq[-1][1]])))
                t += r.uniform(0.09, 0.17)
            says = sorted([*mid, *seq, (b, after)])
        beard = "beard" in self.extras
        for m in dict.fromkeys(n for _, n in says):
            g.add(Group(f"{i}_m_{m}", x=turn * 4, y=52, opacity=_switch(says, m), children=[_mouth(f"{i}_mm_{m}", m, 25, self.ink if not beard else "#1f1216", "#5d1f2a", 5.4)]))
        if "freckles" in self.extras:
            g.add(*[Ellipse(f"{i}_fr{k}", x=x, y=y, rx=2.1, fill=colour.shadow(self.skin, 0.55)) for k, (x, y) in enumerate([(-45, 27), (-36, 32), (-27, 26), (45, 27), (36, 32), (27, 26)])])
        return g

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
        b, c, i = self.build, self.top_color, f"{self.id}_{name}"
        dark, fold = colour.shadow(c, 0.5), colour.shadow(c, 0.38)
        w = lambda pts: symmetric([(p[0] * (b if p[1] > -196 else (1 + b) / 2), *p[1:]) for p in pts])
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
        out: list[Element] = [self._solid(name, d, c, shade=0.16, inside=inside), *over]
        out.append(Path(f"{i}_neck", d=tube([(0, -186), (0, -250)], (46, 48), "flat"), fill=colour.shadow(self.skin, 0.4)))
        if "scarf" in self.extras:
            a = self.accent
            out += [Path(f"{i}_s2", d=tube([(26, -204), (36, -150), (30, -96)], (30, 34, 32), "flat"), fill=colour.shadow(a, 0.4)), Path(f"{i}_s1", d=tube([(-52, -214), (0, -194), (52, -214)], (34, 44, 34)), fill=a)]
        return out

    def _arm(self, s: int, ks: list[tuple[float, tuple]]) -> Group:
        n = 0 if s < 0 else 1
        i, c, b = f"{self.id}_arm{n}", self.top_color, (1 + self.build) / 2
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

        hands = [(t + (0.16 if t > 0 else 0), f"{g[n][2]}{'_up' if abs(g[n][1]) > 100 else ''}") for t, g in ks]
        waves = [(t, g) for t, g in ks if g == GESTURES["wave"]]
        palm = Group(f"{i}_hand", y=FORE - 4, rotation=_rock([t for t, _ in waves], s, [t for t, _ in ks]) if waves and s > 0 else 0)
        for h in dict.fromkeys(x for _, x in hands):
            shape, _, up = h.partition("_")
            palm.add(Group(f"{i}_h_{h}", opacity=_switch(hands, h), children=[hand(f"{i}_hh_{h}", shape, self.skin, 0.66, thumb=(s if up else -s))]))
        if self.held is not None and s > 0:
            palm.children.insert(0, Group(f"{i}_held", y=24, rotation=0, children=[self.held]))
        cuff = [Path(f"{i}_cuff", d=tube([(0, FORE - 13), (0, FORE + 1)], (33 * b, 31 * b), "flat"), fill=colour.shadow(c, 0.38) if self.top != "suit" else self.shirt_color)] if long else []
        fore = Group(f"{i}_fore", y=UPPER, rotation=turn(1), children=[palm, solid(f"{i}_fb", tube([(0, 0), (0, FORE - 6)], (39 * b, 30 * b) if long else (30 * b, 23 * b)), c if long else self.skin, sun=self.sun, shade=0.14), *cuff])
        sleeve = solid(f"{i}_ub", tube([(0, 6), (0, UPPER)], (52 * b, 39 * b)), c, sun=self.sun, shade=0.14) if long else \
            Group(f"{i}_us", children=[Path(f"{i}_sk", d=tube([(0, 10), (0, UPPER)], (34 * b, 30 * b)), fill=self.skin), solid(f"{i}_ub", soft([(-24 * b, -16, 20), (24 * b, -16, 20), (27 * b, 56), (-27 * b, 56)], 6), c, sun=self.sun, shade=0.16)])
        folded = any(g[n][1] < -90 for _, g in ks)                              # a forearm folded back to the chin comes in front of the sleeve
        return Group(i, x=s * 74 * b, y=-172, rotation=turn(0), children=[sleeve, fore] if folded else [fore, sleeve])

    def _head(self, duration: float) -> tuple[Group, list[Element]]:
        i = f"{self.id}_head"
        behind, over = self._hair()
        dark = colour.shadow(self.skin, 0.4)
        ears = [e for s in (-1, 1) for e in (Ellipse(f"{i}_ear{s + 1}", x=s * 77 - self.turn * 9, y=8, rx=14, ry=20, fill=self.skin), Ellipse(f"{i}_ei{s + 1}", x=s * 78 - self.turn * 9, y=9, rx=7, ry=11, fill=dark))]
        els: list[Element] = [*ears, self._solid("skull", HEAD, self.skin, shade=0.13)]
        if "beard" in self.extras:
            els.append(self._solid("beard", curve([(-78, -6, "corner"), (-74, 44), (-46, 92), (0, 112), (46, 92), (74, 44), (78, -6, "corner"), (62, 26), (36, 30), (0, 28), (-36, 30), (-62, 26)]), self.hair_color, shade=0.1))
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
        rows = sorted(self.feelings or [(0.0, {})], key=lambda r: r[0])
        rows = rows if rows[0][0] <= 0 else [(0.0, {}), *rows]
        tilt = _sum(0, self._track(rows, "tilt", 0.0) if len(rows) > 1 else Anim([Key(0, rows[0][1].get("tilt", 0.0))]), loop((0, 0.0), (1.7, 0.9, "sine_in_out"), (3.4, 0.0, "sine_in_out")))
        k = self.head_size
        make = lambda name, kids: Group(name, y=-216, rotation=tilt, scale_x=k, scale_y=k, children=[Group(f"{name}_c", y=-96, children=kids)])
        return make(i, els), [make(f"{i}_back", behind)] if behind else []

    def element(self, duration: float) -> Group:
        """The finished character, in local time of the scene."""
        i, leg = self.id, 236 * self.legs
        ks = sorted(self.gestures or [(0.0, GESTURES["rest"])], key=lambda r: r[0])
        ks = ks if ks[0][0] <= 0 else [(0.0, GESTURES["rest"]), *ks]
        head, behind = self._head(duration)
        skirt = self.top == "dress"
        legs: list[Element] = []
        for s in (-1, 1):
            n = s + 1
            pants = tube([(s * 34 * self.build, 0), (s * 39 * self.build, leg * 0.5), (s * 41 * self.build, leg - 18)], (66 * self.build, 50 * self.build, 42 * self.build) if not skirt else (34, 32, 24), "flat")
            legs += [solid(f"{i}_leg{n}", pants, self.bottom_color if not skirt else self.skin, sun=self.sun, shade=0.2),
                     solid(f"{i}_shoe{n}", curve([(s * 20, leg - 22, "corner"), (s * 58, leg - 22, "corner"), (s * 82, leg - 5), (s * 80, leg, "corner"), (s * 18, leg, "corner")]), self.shoe_color, sun=self.sun, shade=0.2)]
        hips = Path(f"{i}_hips", d=soft([(-68 * self.build, -30), (68 * self.build, -30), (66 * self.build, 34), (0, 48), (-66 * self.build, 34)], 14), fill=self.bottom_color)
        breath = loop((0, 1.0), (1.5, 1.012, "sine_in_out"), (3.0, 1.0, "sine_in_out"))
        arms = [self._arm(-1, ks), self._arm(1, ks)]
        up = Group(f"{i}_up", scale_y=breath, children=[*behind, *self._body("torso"), head, *arms])
        # a hand that goes to the head passes in front of it; the others hang beside the body
        body = Group(f"{i}_body", y=-leg, children=[*legs, *([] if skirt else [hips]), up])
        g = Group(i, x=self.x, y=self.y, children=[contact(f"{i}_floor", 230 * self.build, y=1), body])
        return g.scale(self.size)


def _scaled(a: Any, k: float, plus: float = 0.0) -> Any:
    return _Scaled(a, k, plus) if isinstance(a, Anim) else a * k + plus


def _sum(base: Any, *more: Any) -> Any:
    """Add numbers and animations; it stays a plain number when nothing moves."""
    moving = [a for a in (base, *more) if isinstance(a, Anim)]
    still = sum(a for a in (base, *more) if not isinstance(a, Anim))
    return Layered(still, *moving) if moving else still


class _Scaled(Anim):
    def __init__(self, a: Anim, k: float, plus: float) -> None:
        super().__init__([])
        self.a, self.k, self.plus = a, k, plus

    def value(self, t: float) -> float:
        return self.a.value(t) * self.k + self.plus


class _Limit(Anim):
    def __init__(self, a: Anim, lo: float, hi: float) -> None:
        super().__init__([])
        self.a, self.lo, self.hi = a, lo, hi

    def value(self, t: float) -> float:
        return max(self.lo, min(self.hi, self.a.value(t)))


def _limit(a: Any, lo: float, hi: float) -> Any:
    return _Limit(a, lo, hi) if isinstance(a, Anim) else max(lo, min(hi, a))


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
