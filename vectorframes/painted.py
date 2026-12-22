"""The second style of person: a painted paper doll. Angular shapes, a big head with large dark eyes, thin limbs, one flat shadow and dry brush edges.

    leo = Painted("leo", x=540, y=1500, size=1.6, hair="spiky", top="jacket", top_color="#2f3a3a", bottom="wide")
    leo.feel("neutral").feel("surprised", 1.2).gaze(-0.8, 0, at=1.0).pose("point", at=1.4).talk(1.5, 3)
    return [leo.element(s.duration)]

It is directed like `Character` (feel, gaze, pose, talk) and stands in the same place: (x, y) is the floor between the feet, about 700 px tall at size 1.
Use one of the two styles in a video, not both. Quiet palettes suit this one: `soften` takes the shine out of a colour.
"""

from __future__ import annotations

import math
from bisect import bisect_right
from collections.abc import Callable, Sequence
from itertools import pairwise
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, Key, Layered, loop
from vectorframes.character import GESTURES, Character, _one_of, _rock, _sum, _switch, hand
from vectorframes.drawing import contact, curve, mirror, place, soft, tube
from vectorframes.elements import Element, Group, Path, Rect
from vectorframes.faces import SKULLS, Body, Face, draw_effects, draw_face, pick_fringe
from vectorframes.finish import Finish
from vectorframes.gait import ANKLE, JOINT, Fn, Gait, Move, ease

HAIRS = ("short", "bob", "long", "bun", "ponytail", "low_ponytail", "pigtails", "pigtails_ball", "pigtails_pointed", "pigtails_long", "braid", "braid_shoulder", "braids", "spiky", "bowl", "curly", "blunt", "shag", "parted", "quiff", "crew", "none")
FRINGES = ("messy", "pointed", "middle", "curtain", "straight", "hime", "uneven", "swept", "wisps", "cover_left", "cover_right", "cover", "back")
TIED = {"bun", "ponytail", "low_ponytail", "pigtails", "pigtails_ball", "pigtails_pointed", "pigtails_long", "braid", "braid_shoulder", "braids"}
LOOSE = {"bob": 74, "long": 130, "blunt": 62, "shag": 78, "parted": 126}        # how far the hair falls beside the face, in front of the ears
TOPS2 = ("shirt", "tee", "sweater", "hoodie", "jacket", "coat", "dress")
BOTTOMS = ("trousers", "wide", "shorts", "skirt")
SHOES = ("flats", "boots", "sneakers")
STANCES = ("easy", "still", "wide")
EXTRA2 = ("glasses", "beret", "beanie", "headphones", "scarf", "belt", "backpack", "beard", "freckles", "mole", "earrings", "bow", "headband")
WAISTBAND = {"shirt": -3, "sweater": 11, "hoodie": 17, "tee": 14, "jacket": 14}    # what is worn below starts inside the hem of the top
ARM, FOREARM, HIPS = 100, 92, 178                                              # HIPS: from the waist line of the legs up to the shoulders


def _through(knots: Sequence[tuple[float, float]]) -> Callable[[float], float]:
    """A smooth line through (y, value) that never goes past its knots (monotone cubic): the profile of a body."""
    ys, vs = [k[0] for k in knots], [k[1] for k in knots]
    d = [(vs[n + 1] - vs[n]) / (ys[n + 1] - ys[n]) for n in range(len(ys) - 1)]
    m = [d[0], *[0.0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in pairwise(d)], d[-1]]

    def value(y: float) -> float:
        n = min(max(bisect_right(ys, y) - 1, 0), len(d) - 1)
        h = ys[n + 1] - ys[n]
        u = min(max((y - ys[n]) / h, 0.0), 1.0)
        return vs[n] + h * u * (m[n] * (1 - u) ** 2 - m[n + 1] * u * (1 - u)) + (vs[n + 1] - vs[n]) * u * u * (3 - 2 * u)

    return value


def soften(color: str, amount: float = 0.35) -> str:
    """The same colour in a cheap paint: less saturated and nearer to the paper."""
    return colour.mix(colour.adjust(color, chroma=1 - 0.6 * amount), "#d9c7b0", amount * 0.25)


class Painted(Character):
    def __init__(self, id: str, *, x: Any = 540, y: Any = 1500, size: float = 1.0, body: str | Body | None = None, face: Face | dict | None = None, skin: str | None = None, hair: str | None = None, fringe: str | None = None, hair_color: str | None = None,
                 tips: str | None = None, top: str = "shirt", top_color: str = "#ece6dc", bottom: str = "trousers", bottom_color: str = "#4b4a50", shoes: str = "flats", shoe_color: str = "#2e2a2c", eye_color: str | None = None,
                 accent: str = "#a8743c", extras: Sequence[str] = (), stance: str = "easy", build: float = 1.0, legs: float = 1.0, head_size: float = 1.0, turn: float = 0.0, held: Element | None = None,
                 finish: str | Finish | None = "gouache", seed: int = 1) -> None:
        """body, face: as in `Character`. hair: the cut and what is behind; fringe: what falls on the forehead, instead of the front that the cut has (HAIRS and FRINGES combine freely; left and right are those of the screen). top, bottom, shoes, extras, stance: see TOPS2, BOTTOMS, SHOES, EXTRA2, STANCES. tips: another colour for the ends of the hair. finish: None leaves clean edges."""
        super().__init__(id, x=x, y=y, size=size, body=body, face=face, skin=skin, hair=hair, hair_color=hair_color, top=top, top_color=top_color, bottom_color=bottom_color, shoe_color=shoe_color, eye_color=eye_color, accent=accent,
                         extras=extras, build=build, legs=legs, head_size=head_size, turn=turn, held=held, finish=finish, seed=seed)
        self.bottom, self.shoes, self.stance, self.tips = _one_of(bottom, BOTTOMS, "bottom"), _one_of(shoes, SHOES, "shoes"), _one_of(stance, STANCES, "stance"), tips
        if fringe and self.hair == "none":
            raise ValueError("hair='none' has no fringe. Give another hair, such as 'short'")
        self.fringe = _one_of(fringe, FRINGES, "fringe") if fringe else pick_fringe(id, seed, self.hair) if hair is None else None

        self.moves: list[Move] = []
        self._gait: Gait | None = None

    # -- over the floor ---------------------------------------------------------
    def _facing(self, side: int) -> None:
        if not self.turn:
            self.turn = 0.6 * side

    def _x_at(self) -> float:
        return float(self.x.value(0) if isinstance(self.x, Anim) else self.x) + sum(m.v["go"] for m in self.moves if m.kind == "walk" and not m.v["spot"])

    def walk(self, to: float | None = None, at: float = 0.0, until: float | None = None, *, speed: float | None = None, run: bool = False) -> Painted:
        """Walk to x = `to`, or on the spot for a background that moves back at `speed` px per second (negative: the person goes to the left).
        Without `until` the speed is a natural one. The arms swing while their pose is "rest"."""
        k, natural = self.legs * self.size, 660 if run else 250
        if to is None:
            if until is None:
                raise ValueError("a walk on the spot needs `until`, the end of the scene")
            v = speed or natural * k
            go = v * (until - at)
        else:
            go = to - self._x_at()
            if abs(go) < 1:
                raise ValueError(f"walk({to:g}): {self.id!r} is already there")
            until = until or at + abs(go) / (abs(speed) if speed else natural * k) + 0.3
        side, step = 1 if go > 0 else -1, (235 if run else 118) * self.legs
        # whole cycles: it begins and ends with the feet together, and on the spot the loop closes
        cycles = max(1, round(abs(go) / self.size / (2 * step))) if to is None else max(1, round(abs(go) / self.size / step)) / 2
        self.moves.append(Move("walk", at, until, side, {"go": go, "spot": float(to is None), "run": float(run), "cycles": cycles, "step": abs(go) / self.size / (2 * cycles)}))
        self._facing(side)
        return self

    def sit(self, at: float = 0.0, height: float | None = None, side: int = 1) -> Painted:
        """Sit on something `height` px of the scene above the floor (by default, as high as the knees), with the knees to one side (1: right, -1: left). `at` 0: already seated."""
        leg = 330 * self.legs
        self.moves.append(Move("sit", at, 1e9, side, {"height": height / self.size - 12 - 10 * self.body.leg if height else 0.5 * leg}))
        self._facing(side)
        return self

    def stand(self, at: float) -> Painted:
        """Get up from the seat."""
        if not self.moves or self.moves[-1].kind != "sit":
            raise ValueError(f"{self.id!r} is not seated: call sit() before stand()")
        self.moves[-1].until = at
        return self

    def jump(self, at: float, height: float = 130, times: int = 1) -> Painted:
        """Jump on the spot, as high as `height` (px at size 1). The feet leave the floor 0.26 s after `at`."""
        one = 0.61 + 2 * math.sqrt(2 * height / 2600)
        self.moves += [Move("jump", at + n * one, at + (n + 1) * one, 1, {"height": height}) for n in range(times)]
        return self

    def dance(self, at: float = 0.0, until: float = 1e9, beat: float = 0.5) -> Painted:
        """The weight from one foot to the other, one side per beat. The arms are yours: pose them, or leave them at rest."""
        self.moves.append(Move("dance", at, until, 1, {"beat": beat}))
        return self

    @property
    def traits(self) -> dict[str, Any]:
        return {**super().traits, "hair": f"{self.hair} {self.fringe}" if self.fringe else self.hair}

    def _options(self) -> dict[str, Sequence[str]]:
        return {"hair": HAIRS, "top": TOPS2, "extra": EXTRA2}

    # -- helpers ----------------------------------------------------------------
    def _profile(self) -> Callable[[float], float]:
        """Half width of a body with `curve` at each height: bust, straight waist and hips. Every garment follows it."""
        m = self.body
        return _through([(-150, m.chest * 0.86), (-138, m.chest * 0.88), (-122, m.chest + 8 * m.bust), (-106, m.chest + 11.5 * m.bust), (-91, m.chest + 7 * m.bust), (-76, m.waist + (m.chest - m.waist) * 0.36), (-60, m.waist), (-46, m.waist + 1), (-18, m.waist + (m.hip - m.waist) * 0.5), (14, m.waist + (m.hip - m.waist) * 0.86), (54, m.hip)])

    def _brush(self, k: int, fine: float = 1.0) -> Finish | None:
        """The same paint with another stroke for each part; `fine` below 1 keeps small things readable."""
        f = self.finish
        return None if f is None else Finish(f.kind, seed=f.seed + self.seed * 7 + k, **{**f.v, "edge": f.v["edge"] * fine, "wash": f.v["wash"] * (1 if fine > 0.6 else 0)})

    def _cut(self, name: str, d: str, color: Any, *inside: Element) -> Group:
        """A flat piece with its shadows and patterns kept inside."""
        i = f"{self.id}_{name}"
        return Group(i, children=[Path(f"{i}_f", d=d, fill=color), *inside], clip=Path(f"{i}_c", d=d)) if inside else Group(i, children=[Path(f"{i}_f", d=d, fill=color)])

    def _p(self, name: str, d: str, fill: Any, **kw: Any) -> Path:
        return Path(f"{self.id}_{name}", d=d, fill=fill, **kw)

    # -- head -------------------------------------------------------------------
    def _face(self, duration: float) -> Group:
        g, i, a = draw_face(self, duration), f"{self.id}_face", self.accent
        if "glasses" in self.extras:
            g.add(*[Path(f"{i}_gl{s + 1}", x=s * 35, d=soft([(-31, -27), (31, -27), (29, 25), (-27, 27)], 15), fill="#ffffff22", stroke=a, stroke_width=5) for s in (-1, 1)], Path(f"{i}_gb", d="M-5 -5L5 -5", fill=None, stroke=a, stroke_width=5))
        return g

    def _back(self, d: str, c: str) -> Element:
        """Hair behind the head, with its tips of another colour."""
        return self._cut("hairb", d, c, *self._tips("b", 0.4)) if self.tips else self._p("hairb", d, c)

    def _tips(self, name: str, dark: float = 0.0) -> list[Element]:
        at = {"bob": 34, "blunt": 24, "shag": 26, "parted": 84, "long": 84, "ponytail": 84, "low_ponytail": 150, "pigtails": 76, "pigtails_ball": -104, "pigtails_pointed": -20, "pigtails_long": 190}.get(self.hair)
        if not self.tips or at is None:
            return []
        zig = "".join(f"L{x} {at + (26 if n % 2 else -4)}" for n, x in enumerate(range(-240, 245, 22)))
        return [self._p(f"tips{name}", f"M-240 500{zig}L250 500Z", colour.shadow(self.tips, dark) if dark else self.tips)]

    def _locks(self, k: int, *lines: Sequence[Sequence[float]]) -> list[Element]:
        """Strokes of a darker brush along the hair."""
        c = colour.shadow(self.hair_color, 0.42) if colour.lch(self.hair_color)[0] > 0.33 else colour.light(self.hair_color, 0.2)
        return [self._p(f"lock{k}_{j}", tube(p, (3, 6, 2)), c) for j, p in enumerate(lines)]

    def _braid(self, name: str, line: Sequence[tuple[float, float]], w: float, back: bool = False) -> list[Element]:
        """A braid along a line: two rows of strands that cross, a tie and the loose end."""
        c = colour.shadow(self.hair_color, 0.22) if back else self.hair_color
        way = [math.dist(a, b) for a, b in pairwise(line)]
        n = max(4, round(sum(way) / (w * 0.62)))
        steps = [0.0]
        for v in way:
            steps.append(steps[-1] + v)
        px, py = (_through([(u, p[k]) for u, p in zip(steps, line, strict=True)]) for k in (0, 1))
        at = [(px(u), py(u)) for u in (steps[-1] * k / n for k in range(n + 1))]
        strands = []
        for k, (a, b) in enumerate(pairwise(at)):
            s, turn, r = 1 if k % 2 else -1, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) - 90, w * (1 - 0.28 * k / n)
            leaf = place(curve([(-r * 0.62, -r * 0.62), (r * 0.1, -r * 0.66), (r * 0.5, r * 0.1), (r * 0.2, r * 0.74, "corner"), (-r * 0.5, r * 0.3)]), s * -r * 0.16, 0, sx=-s, sy=1)
            strands.append(self._p(f"{name}_{k}", place(leaf, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, rotation=turn), c if k % 2 else colour.light(c, 0.17)))
        (ax, ay), (x, y) = at[-2], at[-1]
        turn, r = math.degrees(math.atan2(y - ay, x - ax)) - 90, w * 0.72
        end = curve([(-r * 0.4, 0, "corner"), (-r * 0.85, r * 1.1), (-r * 0.5, r * 2.3, "corner"), (-r * 0.1, r * 1.9, "corner"), (r * 0.25, r * 2.7, "corner"), (r * 0.8, r * 1.2), (r * 0.4, 0, "corner")])
        return [self._p(f"{name}_core", tube(line, (w * 0.95, w * 0.95, w * 0.6)), colour.shadow(c, 0.5)), *strands, self._p(f"{name}_end", place(end, x, y, rotation=turn), self.tips or c),
                self._p(f"{name}_tie", place(soft([(-r * 0.55, -r * 0.3), (r * 0.55, -r * 0.3), (r * 0.5, r * 0.35), (-r * 0.5, r * 0.35)], 3), x, y, rotation=turn), self.accent)]

    def _tail(self, name: str, pts: list[tuple], color: str, *lines: Sequence[Sequence[float]]) -> Element:
        """Hair tied at one end."""
        dark = colour.shadow(color, 0.4)
        return self._cut(name, curve(pts), color, *self._tips(name, 0.2), *[self._p(f"{name}_l{k}", tube(p, (3, 6, 2)), dark) for k, p in enumerate(lines)])

    def _tied(self) -> tuple[list[Element], list[Element]]:
        """What is tied, behind the head and in front of the chest. One tail or braid falls on the side that the face does not look to."""
        c, back, q, h = self.hair_color, colour.shadow(self.hair_color, 0.4), "corner", self.hair
        lit, side = colour.shadow(c, 0.22), -1 if self.turn > 0 else 1
        out = max(0.0, self.body.chest - 52)                                   # it is seen beside the back, however wide
        to = lambda s, pts: [(s * x, *r) for x, *r in pts]
        tie = lambda k, x, y, a, r=13: self._p(f"tie{k}", place(soft([(-r, -8), (r, -8), (r, 8), (-r, 8)], 4), x, y, rotation=a), self.accent)
        if h == "bun":
            return [self._back(curve([(-36, -96), (-40, -132), (-14, -156), (22, -152), (44, -126), (34, -96)]), back)], []
        if h == "low_ponytail":
            return [self._back(curve(to(-side, [(10, 56), (62, 72), (104 + out, 124), (124 + out, 236, q), (100 + out, 212, q), (78 + out, 240, q), (58, 150), (10, 104)])), back)], []
        if h == "ponytail":                                                    # high: it rises over the crown and falls beside the face
            return [self._tail("tail", to(side, [(22, -96, q), (34, -138), (84, -150), (128, -108), (140, -30), (128, 60), (142, 150, q), (112, 122, q), (102, 160, q), (84, 70), (92, -20), (82, -72), (56, -92, q)]), lit,
                               to(side, [(48, -124), (100, -104), (114, -10), (106, 84)]), to(side, [(70, -132), (122, -86), (126, 10)])), tie(0, side * 42, -106, side * 40, 15)], []
        if h == "pigtails_ball":
            ball = curve([(-34, 0), (-26, -28), (4, -38), (32, -22), (36, 8), (16, 33), (-16, 32)])
            return [e for n, s in enumerate((-1, 1)) for e in (self._cut(f"ball{n}", place(ball, s * 80, -104, sx=s), lit, *self._tips(f"ball{n}", 0.2), self._p(f"ball{n}_l", place(tube([(-20, 6), (-2, -18), (20, -6), (10, 14), (-4, 6)], (3, 6, 2)), s * 80, -104, sx=s), back)), tie(n, s * 62, -80, s * 45, 17))], []
        if h == "pigtails_pointed":
            return [e for n, s in enumerate((-1, 1)) for e in (self._tail(f"tail{n}", to(s, [(66, -70, q), (92, -104), (136, -112), (190, -78, q), (160, -76, q), (184, -34, q), (148, -50, q), (150, -6, q), (112, -36), (76, -44, q)]), lit, to(s, [(88, -76), (124, -86), (160, -84)]), to(s, [(90, -64), (122, -62), (146, -34)])), tie(n, s * 82, -66, s * 70, 15))], []
        if h in ("pigtails", "pigtails_long"):
            far = h == "pigtails_long"
            pts = [(70, -66, q), (92, -98), (134, -84), (152, -16), (150, 90), (146, 190), (160, 268, q), (134, 240, q), (118, 282, q), (100, 190), (104, 80), (108, 0), (98, -38), (78, -40, q)] if far else [(70, -66, q), (94, -98), (136, -80), (148, -10), (138, 60), (152, 130, q), (126, 108, q), (110, 140, q), (96, 60), (104, 0), (98, -38), (78, -40, q)]
            down = 200 if far else 88
            return [e for n, s in enumerate((-1, 1)) for e in (self._tail(f"tail{n}", to(s, pts), lit, to(s, [(94, -72), (124, -36), (122, down * 0.4), (118, down)]), to(s, [(112, -78), (138, -20), (136, down * 0.6)])), tie(n, s * 84, -62, s * 62, 15))], []
        if h == "braid":
            return self._braid("braid", to(side, [(20, 40), (62 + out, 88), (104 + out, 142), (118 + out, 206), (104 + out, 258)]), 38, True), []
        if h == "braid_shoulder":
            return [], self._braid("braid", to(-side, [(62, 34), (68, 78), (54, 122), (42, 168), (40, 212)]), 36)
        return [], [e for n, s in enumerate((-1, 1)) for e in self._braid(f"braid{n}", to(s, [(74, 30), (80, 74), (66, 118), (58, 164)]), 31)]

    def _fringe(self) -> list[Element]:
        """The front of the hair, down to the forehead or over the eyes. Each one is the lower edge, from the right temple to the left one."""
        c, q, f = self.hair_color, "corner", self.fringe
        p = lambda *pts: [(x, y, q) for x, y in pts]
        flip = lambda pts: [(-x, y, *r) for x, y, *r in reversed(pts)]
        top = [(-88, -46), (-62, -96), (-4, -112), (60, -98), (88, -46)]
        lock = lambda s, end, w: [(s * 84, -30), (s * (86 + w * 0.2), end * 0.5), (s * 84, end, q), (s * (84 - w), end - 5, q), (s * (82 - w), 10), (s * 66, -26, q)]
        right, left, lines = (82, 10, q), (-82, 10, q), []
        side = lambda: [[(-8, -104), (-52, -76), (-74, -28)], [(10, -104), (54, -78), (76, -30)]]
        if f == "messy":
            top = [(-90, -40), (-98, -70, q), (-76, -82), (-66, -112, q), (-34, -106), (-6, -128, q), (12, -110), (46, -120, q), (62, -96), (92, -84, q), (88, -44)]
            edge = [(72, -20), (60, 0, q), (54, -28, q), (34, -4, q), (34, -34, q), (16, -10), (2, -4, q), (6, -40, q), (-14, -22), (-34, -2, q), (-28, -38, q), (-46, -14, q), (-56, -30, q), (-70, 2, q)]
            lines = [[(-20, -100), (-34, -66), (-30, -26)], [(8, -100), (24, -66), (14, -24)], [(40, -94), (56, -60), (56, -20)], [(-50, -88), (-64, -54), (-66, -20)]]
        elif f == "pointed":
            edge = p((66, -40), (50, 4), (32, -44), (12, 6), (-8, -46), (-30, 4), (-44, -42), (-62, 0), (-70, -36))
            lines = [[(4, -102), (12, -60), (12, -20)], [(-16, -100), (-32, -64), (-30, -20)], [(34, -96), (50, -58), (50, -20)]]
        elif f == "middle":
            edge = [(74, -14), (52, -50), (0, -88, q), (-52, -50), (-74, -14)]
            lines = side()
        elif f == "curtain":
            half = [(84, 34, q), (62, 20), (48, -22), (28, -60), (0, -88, q)]
            edge, right, left = [*half[1:], *flip(half[1:-1])], half[0], (-84, 34, q)
            lines = [[(-6, -102), (-46, -66), (-68, 4)], [(6, -102), (46, -66), (68, 4)], [(-10, -98), (-32, -70), (-50, -24)], [(10, -98), (32, -70), (50, -24)]]
        elif f in ("straight", "hime"):
            edge = p((74, -12), (30, -10), (27, -20), (24, -10), (-22, -9), (-26, -20), (-29, -10), (-74, -13))
            lines = [[(x * 0.4, -102), (x * 0.85, -70), (x, -26)] for x in (-56, -28, 0, 28, 56)]
        elif f == "uneven":
            edge = p((74, -30), (56, -34), (54, -22), (36, -26), (33, -10), (14, -18), (10, -2), (-10, -12), (-14, 6), (-34, -4), (-38, 12), (-58, 2), (-62, 18), (-76, 12))
            lines = [[(20, -104), (-6, -70), (-12, -16)], [(30, -102), (20, -70), (12, -24)], [(10, -106), (-34, -72), (-38, -8)], [(44, -96), (42, -70), (36, -34)]]
        elif f == "swept":
            edge = [(76, -20), (56, -62), (40, -84, q), (24, -46), (-14, -20), (-62, 2, q), (-54, -14, q), (-78, -4)]
            lines = [[(34, -98), (4, -56), (-44, -18)], [(24, -102), (-22, -70), (-66, -22)], [(46, -96), (66, -70), (78, -28)]]
        elif f == "wisps":
            edge = [(72, -36), (44, -64), (22, -72, q), (20, -40), (27, -8, q), (8, -36), (4, -74, q), (-8, -72, q), (-14, -40), (-12, -10, q), (-28, -40), (-24, -68, q), (-50, -58), (-72, -34)]
            lines = side()
        elif f in ("cover_left", "cover_right"):                               # one eye stays free
            edge = [(76, -20), (58, -58), (38, -88, q), (26, -44), (4, 10), (-10, 44, q), (-22, 32, q), (-40, 58, q), (-48, 40, q), (-68, 52, q), (-78, 20)]
            lines = [[(32, -98), (4, -50), (-14, 16)], [(22, -102), (-20, -60), (-40, 26)], [(10, -106), (-50, -70), (-66, 16)], [(46, -96), (66, -70), (78, -28)]]
            if f == "cover_right":
                edge, lines = flip(edge), [[(-x, y) for x, y in line] for line in lines]
                right, left = (82, 10, q), (-82, 10, q)
        elif f == "cover":
            edge = p((72, 22), (62, 34), (54, 20), (40, 36), (28, 20), (16, 33), (4, 18), (-12, 35), (-22, 20), (-38, 34), (-50, 20), (-60, 36), (-72, 22))
            lines = [[(x * 0.35, -104), (x * 0.85, -60), (x, 12)] for x in (-60, -36, -12, 14, 38, 62)]
        else:
            edge = [(74, -26), (48, -66), (0, -80), (-48, -66), (-74, -26)]
            lines = [[(-4, -84), (-6, -98), (-4, -108)], [(-34, -76), (-38, -90), (-32, -102)], [(30, -76), (34, -92), (30, -104)], [(-62, -54), (-72, -64), (-68, -84)], [(60, -56), (70, -66), (66, -86)]]
        out: list[Element] = []
        if self.hair in LOOSE:
            low = LOOSE[self.hair]
            out += [self._cut(f"fall{n}", curve([(s * 70, -60, q), (s * 90, -46), (s * 98, 8), (s * 101, low, q), (s * 86, low - 8, q), (s * 74, low + 4, q), (s * 77, 14), (s * 72, -20, q)]), c, *self._tips(f"fall{n}")) for n, s in enumerate((-1, 1))]
        if f == "hime":
            out += [self._p(f"bang{n}", curve([(s * 60, -40, q), *lock(s, 58, 24)]), colour.light(c, 0.05)) for n, s in enumerate((-1, 1))]
        if self.hair == "spiky":
            top = [(-88, -44), (-104, -76, q), (-72, -92), (-62, -128, q), (-28, -112), (6, -142, q), (26, -114), (66, -128, q), (74, -92), (108, -72, q), (90, -40)]
        return [*out, self._cut("hairf", curve([left, *top, right, *edge]), c, *self._locks(1, *lines))]

    def _hair2(self) -> tuple[list[Element], list[Element], list[Element]]:
        """The hair behind the body, the hair on the head and the hair in front of the chest."""
        behind, over = ([], []) if self.hair in TIED else self._cut_hair()
        fall: list[Element] = []
        if self.hair in TIED:
            behind, fall = self._tied()
            if not self.fringe:
                c, q = self.hair_color, "corner"
                over = [self._cut("hairf", curve([(-80, -8, q), (-86, -44), (-60, -92), (-6, -106), (52, -96), (84, -48), (80, -8, q), (70, -26), (30, -66), (-2, -74, q), (-34, -62), (-70, -24)]), c, *self._locks(1, [(-4, -100), (-46, -78), (-72, -32)], [(4, -100), (46, -80), (72, -34)])),
                        self._p("lockl", curve([(-79, -20, q), (-70, -22, q), (-70, 26), (-78, 40, q), (-82, 10)]), c), self._p("lockr", curve([(79, -20, q), (70, -22, q), (70, 26), (78, 40, q), (82, 10)]), c)]
        if self.fringe:
            over = self._fringe()
        return behind, over, fall

    def _cut_hair(self) -> tuple[list[Element], list[Element]]:
        """The cuts that are not tied, each with the front of its own."""
        c, back = self.hair_color, colour.shadow(self.hair_color, 0.4)
        q = "corner"
        if self.hair == "none":
            return [], []
        if self.hair == "short":
            return [], [self._cut("hairf", curve([(-80, 12, q), (-88, -46), (-62, -92), (-48, -112, q), (-8, -108), (22, -120, q), (62, -92), (86, -44), (80, 14, q), (66, -18, q), (52, -52, q), (26, -36, q), (8, -58, q), (-18, -32, q), (-34, -56, q), (-64, -20, q)]), c,
                                 *self._locks(1, [(-52, -84), (-40, -66), (-38, -52)], [(4, -100), (14, -78), (12, -58)], [(48, -88), (58, -70), (62, -48)], [(-20, -98), (-14, -74), (-20, -48)]))]
        if self.hair == "bowl":
            edge = [(80, 6, q), (62, -14, q), (54, -8, q), (40, -18, q), (30, -10, q), (14, -20, q), (2, -12, q), (-14, -20, q), (-26, -10, q), (-40, -18, q), (-52, -8, q), (-64, -14, q)]
            return [], [self._cut("hairf", curve([(-80, 8, q), (-90, -40), (-62, -96), (0, -114), (62, -96), (90, -40), *edge]), c, *self._locks(1, *[[(x * 0.45, -100), (x * 0.9, -70), (x, -26)] for x in (-66, -44, -22, 0, 22, 44, 66)]))]
        if self.hair == "spiky":
            return [], [self._cut("hairf", curve([(-78, 16, q), (-96, -20, q), (-88, -44), (-104, -76, q), (-72, -92), (-62, -128, q), (-28, -112), (6, -142, q), (26, -114), (66, -128, q), (74, -92), (108, -72, q), (90, -40), (98, -10, q), (78, 16, q), (68, -20, q), (48, -46, q), (34, -22, q),
                                                         (12, -52, q), (-8, -20, q), (-26, -52, q), (-46, -20, q), (-62, -44, q)]), c, *self._locks(1, [(-58, -100), (-46, -74), (-48, -44)], [(4, -118), (10, -84), (8, -54)], [(58, -104), (56, -78), (62, -40)], [(-26, -98), (-20, -72), (-28, -48)]))]
        if self.hair == "bob":
            return ([self._back(curve([(-82, -40), (-92, 30), (-104, 74, q), (-52, 78), (40, 80), (80, 72), (118, 58, q), (92, 20), (84, -40), (0, -98)]), back)],
                    [self._cut("hairf", curve([(-70, 76, q), (-98, 56), (-94, -26), (-62, -94), (-4, -112), (58, -96), (92, -30), (96, 40), (122, 66, q), (66, 78, q), (76, 20), (66, -26, q), (40, -56, q), (28, -24, q), (4, -58, q), (-26, -24, q), (-40, -34, q), (-66, 4), (-76, 30)]), c, *self._tips("f"),
                               *self._locks(1, [(6, -104), (-20, -72), (-34, -38)], [(14, -104), (22, -74), (30, -34)], [(40, -96), (66, -58), (80, 0)], [(-40, -90), (-70, -44), (-82, 10)], [(84, -20), (88, 24), (100, 56)], [(-86, 8), (-88, 40), (-80, 66)]))])
        if self.hair == "long":
            return ([self._back(curve([(-80, -50), (-104, 60), (-126, 200, q), (-84, 186), (-60, 214, q), (0, 186), (64, 212, q), (84, 184), (122, 196, q), (102, 60), (80, -50), (0, -100)]), back)],
                    [self._cut("hairf", curve([(-84, 130, q), (-102, 50), (-92, -26), (-58, -96), (0, -110), (58, -96), (92, -26), (102, 50), (84, 130, q), (76, 14), (56, -42), (2, -86, q), (-54, -42), (-76, 14)]), c, *self._tips("f"),
                               *self._locks(1, [(-10, -100), (-56, -66), (-84, 0)], [(12, -100), (58, -66), (84, 0)], [(-88, 20), (-92, 60), (-86, 104)], [(88, 20), (92, 60), (86, 104)]))])
        if self.hair == "blunt":
            return ([self._back(curve([(-86, -40), (-98, 60, q), (98, 64, q), (86, -40), (0, -100)]), back)],
                    [self._cut("hairf", curve([(-102, 64, q), (-104, -6), (-80, -76), (0, -118), (80, -76), (104, -6), (106, 60, q), (70, 64, q), (68, -16, q), (10, -14, q), (2, -38, q), (-8, -13, q), (-68, -18, q), (-64, 60, q)]), c, *self._tips("f"),
                               *self._locks(1, [(-10, -108), (-56, -66), (-72, -24)], [(10, -108), (56, -66), (74, -20)], [(-92, 0), (-94, 24), (-88, 54)], [(-6, -100), (-24, -66), (-34, -28)]))])
        if self.hair == "shag":
            return ([self._back(curve([(-80, -50), (-106, 20, q), (-92, 24, q), (-122, 84, q), (-86, 78, q), (-80, 124, q), (-44, 92, q), (0, 112, q), (42, 92, q), (82, 128, q), (88, 78, q), (124, 80, q), (94, 22, q), (108, 14, q), (80, -50), (0, -100)]), back)],
                    [self._cut("hairf", curve([(-78, 72, q), (-104, 34, q), (-90, 16), (-104, -18, q), (-66, -94), (0, -114), (66, -94), (104, -18, q), (90, 16), (104, 36, q), (78, 72, q), (74, 0), (62, -30, q), (44, -54, q), (30, -8, q), (8, -58, q), (-14, -12, q), (-34, -54, q), (-50, -10, q), (-66, -38, q), (-74, 6)]), c, *self._tips("f"),
                               *self._locks(1, [(-10, -104), (-50, -70), (-62, -40)], [(8, -104), (24, -74), (28, -30)], [(48, -92), (76, -48), (82, 4)], [(-84, -30), (-88, 10), (-84, 44)]))])
        if self.hair == "parted":
            return ([self._back(curve([(-84, -40), (-98, 60), (-104, 214, q), (-46, 222, q), (40, 214, q), (104, 222, q), (98, 60), (84, -40), (0, -104)]), back)],
                    [self._cut("hairf", curve([(-70, 128, q), (-102, 124, q), (-98, -10), (-66, -92), (-10, -112), (60, -96), (98, -10), (104, 122, q), (72, 130, q), (76, 10), (54, -44), (-20, -94, q), (-58, -42), (-76, 12)]), c, *self._tips("f"),
                               *self._locks(1, [(-26, -104), (-66, -62), (-86, 0)], [(-14, -104), (52, -72), (84, -4)], [(-86, 24), (-88, 60), (-84, 104)], [(90, 24), (92, 60), (88, 104)]))])
        if self.hair == "quiff":
            return [], [self._cut("hairf", curve([(-80, 2, q), (-86, -44), (-78, -88, q), (-68, -128), (-10, -148), (58, -142), (104, -116, q), (86, -88), (87, -44), (80, 2, q), (70, -32, q), (56, -66), (0, -74), (-56, -64), (-70, -32, q)]), c,
                                 *self._locks(1, [(-60, -84), (-44, -118), (6, -132)], [(-24, -82), (-4, -112), (50, -124)], [(20, -82), (44, -104), (80, -112)]))]
        if self.hair == "crew":
            return [], [self._cut("hairf", curve([(-80, -8, q), (-84, -50), (-64, -98, q), (0, -107), (64, -98, q), (84, -50), (80, -8, q), (73, -36, q), (60, -68, q), (0, -74), (-60, -68, q), (-73, -36, q)]), c)]
        spots = [(-86, 22, 27), (-98, -18, 30), (-86, -62, 32), (-54, -98, 34), (-10, -116, 36), (38, -106, 35), (78, -74, 33), (98, -28, 30), (86, 16, 27)]
        puff = lambda x, y, r, k: soft([(x + r * a, y + r * b) for a, b in ((-0.9, -0.5), (0, -1.05), (0.95, -0.4), (0.8, 0.7), (-0.2, 1), (-1, 0.4))], r * 0.7 + k % 2 * 3)
        cap = self._cut("hairf", curve([(-84, 4, q), (-92, -46), (-62, -100), (0, -118), (62, -100), (92, -46), (84, 4, q), (66, -34), (36, -52), (0, -56), (-36, -52), (-66, -34)]), c)
        return [self._p("cbase", soft([(-94, -70), (-50, -116), (44, -118), (92, -72), (98, 20), (78, 40), (-78, 40), (-98, 20)], 34), back), *[self._p(f"cb{k}", puff(*s, k), back if k % 2 else c) for k, s in enumerate(spots)]], [cap, *[self._p(f"ct{k}", puff(*s, k), c if k % 2 else colour.light(c, 0.1)) for k, s in enumerate([(-74, -30, 21), (74, -32, 21), (-56, -58, 25), (-22, -72, 27), (18, -74, 27), (54, -60, 25)])]]

    def _head2(self, duration: float, tilt: Any) -> tuple[Group, Group | None, Group | None]:
        i, a = f"{self.id}_head", self.accent
        behind, over, fall = self._hair2()
        rows = self._rows()
        skin, dark = self._tinted(rows), self._tinted(rows, lambda c: colour.shadow(c, 0.42))
        ear = lambda s: [self._p(f"ear{s + 1}", place(curve([(0, -18), (16, -20), (22, -4), (12, 16), (0, 20)]), s * 72 - self.turn * 8, 10, sx=s, sy=1), skin), self._p(f"ein{s + 1}", place(curve([(4, -10), (13, -11), (14, -1), (6, 9)]), s * 72 - self.turn * 8, 10, sx=s, sy=1), dark)]
        jaw = SKULLS[self.face.skull]
        skull = soft([(-60, -90, 40), (60, -90, 40), *jaw, *[(-q[0], *q[1:]) for q in reversed(jaw)]], 30)
        fringe = [Group(f"{i}_fs", y=9, children=[Path(f"{i}_fsp", d=c.children[0].d, fill=dark)]) for c in over if c.id.endswith("_hairf")]        # the hair throws a hard shadow on the forehead
        mass: list[Element] = [*ear(-1), *ear(1), self._cut("skull", skull, skin, *fringe)]
        if "beard" in self.extras:
            mass.append(self._p("beard", curve([(-80, 0, "corner"), (-jaw[1][0] - 4, jaw[1][1] + 2), (-jaw[2][0] - 12, jaw[2][1] + 14, "corner"), (0, jaw[2][1] + 20), (jaw[2][0] + 12, jaw[2][1] + 14, "corner"), (jaw[1][0] + 4, jaw[1][1] + 2), (80, 0, "corner"), (58, 32), (24, 34), (0, 38), (-24, 34), (-58, 32)]), self.hair_color))
        hat: list[Element] = []
        if "beret" in self.extras:
            d = curve([(-84, -58, "corner"), (-74, -104), (-6, -134), (70, -124), (106, -78), (92, -52, "corner"), (10, -72)])
            hat = [self._cut("beret", d, a, self._p("beret_s", place(d, -14, -16) + "M-400 -400H400V400H-400Z", colour.shadow(a, 0.5), rule="evenodd")), self._p("beret_p", soft([(-4, -148), (14, -150), (20, -132), (6, -124), (-8, -132)], 6), colour.light(a, 0.7))]
        elif "beanie" in self.extras:
            hat = [self._p("beanie", curve([(-82, -48, "corner"), (-76, -106), (-14, -140), (52, -130), (84, -84), (84, -48, "corner")]), a), self._p("beanie_b", soft([(-90, -70), (90, -70), (92, -40), (-92, -40)], 9), colour.shadow(a, 0.45))]
        if "headband" in self.extras:
            hat.append(self._p("band", curve([(-88, -44, "corner"), (-62, -88), (0, -108), (62, -88), (88, -44, "corner"), (90, -62, "corner"), (64, -106), (0, -126), (-64, -106), (-90, -62, "corner")]), a))
        if "bow" in self.extras:
            hat += [self._p("bow", place(soft([(0, 0), (38, -24), (34, 0), (40, 22)], 3) + soft([(0, 0), (-38, -22), (-34, 2), (-36, 24)], 3), 62, -96, rotation=24), a), self._p("bowk", place(soft([(-8, -9), (8, -9), (8, 9), (-8, 9)], 4), 62, -96, rotation=24), colour.shadow(a, 0.5))]
        if "earrings" in self.extras:
            mass += [self._p(f"er{s + 1}", place(soft([(0, -10), (7, 3), (0, 14), (-7, 3)], 3), s * 82 - self.turn * 8, 40), a) for s in (-1, 1)]
        if "headphones" in self.extras:
            hat += [self._p("hb", tube([(-92, 0), (-80, -86), (0, -124), (80, -86), (92, 0)], (11, 14, 11)), colour.shadow(a, 0.8)), *[self._p(f"hp{s + 1}", place(soft([(-14, -28), (14, -26), (15, 28), (-13, 30)], 9), s * 90, 12), a) for s in (-1, 1)]]
        k = self.head_size
        inner = [Group(f"{i}_mass", children=mass, finish=self._brush(1)), Group(f"{i}_feat", children=[self._face(duration)], finish=self._brush(2, 0.32))]
        if over or hat:
            inner.append(Group(f"{i}_top", children=[*over, *hat], finish=self._brush(3)))
        inner += draw_effects(self)
        drop = -74 - max(0.0, max(q[1] for q in jaw) - 82)                     # a long jaw does not hide the neck
        make = lambda name, kids: Group(name, y=-HIPS - 24, rotation=tilt, scale_x=k, scale_y=k, children=[Group(f"{name}_c", y=drop, children=kids)])
        more = lambda name, kids, k: make(f"{i}_{name}", [Group(f"{i}_{name[0]}k", children=kids, finish=self._brush(k))]) if kids else None
        return make(i, inner), more("back", behind, 4), more("fall", fall, 8)

    # -- body -------------------------------------------------------------------
    def _torso(self) -> list[Element]:
        """Around the waist line (0, 0), upwards. One side is straighter than the other."""
        m, c, q = self.body, self.top_color, "corner"
        dark, line = colour.shadow(c, 0.34), colour.shadow(c, 0.62)
        h, nw = -HIPS, 12 * m.neck + 11
        # room between body and cloth, how much it hides the waist, where it ends, how much the hem opens
        room, hides, low, flare = {"shirt": (0, 0.25, 6, 0), "tee": (1, 0.25, 25, 0), "sweater": (4, 0.75, 22, -3), "hoodie": (6, 0.9, 29, -2), "jacket": (3, 0.4, 26, 2), "coat": (4, 0.35, 131, 24), "dress": (0, 0, 115, 34)}[self.top]
        waist = m.waist + hides * max(0.0, min(m.chest, m.hip) - m.waist)

        def outline(s: int) -> list[tuple]:
            """From the neck to the hem. The left side is a little straighter."""
            k = 0 if s < 0 else 2
            pts = [(nw, h - 6, q), (m.shoulder + room * 0.5, h + 14, q), (m.chest + room + 5 * m.bust + k, -112), (waist + room, -60 - k)]
            if low > 60:
                pts += [(m.hip + room + 1, 12), (m.hip + flare, low - k, q)]
            else:
                pts += [(m.hip + room + flare - k * 0.5, low + k * 0.5, q)] if not m.belly else [(max(m.hip, waist) + room, -14), (m.hip + room + flare, low, q)]
            return [(s * x, *r) for x, *r in pts]

        if m.curve:
            body, slack = self._profile(), {"sweater": 0.35, "hoodie": 0.5, "coat": 0.12, "jacket": 0.12}.get(self.top, 0.0)
            low = {"shirt": -28, "tee": -24, "sweater": 4, "hoodie": 12, "jacket": 2}.get(self.top, low)      # it ends at the waist, so the hips are seen

            def outline(s: int) -> list[tuple]:
                k = 0 if s < 0 else 1.5
                wide = lambda y: body(y) + room + slack * max(0.0, min(m.chest, m.hip) * 0.9 - body(y))
                last = [low] if low < 60 else [48, low]
                ys = [y for y in (-138, -122, -106, -91, -76, -60, -44, -18, 14) if y < last[0] - 8]
                end = wide(low) if low < 60 else m.hip + room + flare * 0.4
                bust = m.bust if self._crossed[(s + 1) // 2] else 0           # an arm that crosses in front covers it: no tip behind the arm
                return [(s * x, *r) for x, *r in [(nw, h - 6, q), (m.shoulder + room * 0.5, h + 14, q), *[(wide(y) + k - bust * {-122: 6, -106: 8.5, -91: 6}.get(y, 0), y) for y in ys], *[(wide(y), y) for y in last[:-1]], (end, low - k, q)]]

        d = curve([*outline(-1), *reversed(outline(1))])
        inside: list[Element] = [self._p("t_side", curve([(m.shoulder * 0.46, h + 40, q), (220, h, q), (220, low + 20, q), (m.hip * 0.6, low + 20, q), (m.waist * 0.46, -40)]), dark)]
        if m.bust and m.curve:                                                 # the outline tells it; inside, only the shade that it leaves on the cloth
            x, y = body(-106) - 5, -86
            inside.append(self._p("t_bust", curve([(-x, y - 12, q), (-x * 0.5, y + 1), (0, y - 5), (x * 0.5, y + 1), (x, y - 12, q), (x * 0.62, y + 9), (0, y + 5 + 5 * m.bust), (-x * 0.62, y + 9)]), colour.shadow(c, 0.24)))
        elif m.bust:
            x, y = m.chest * 0.86, -100 + 6 * m.bust
            inside.append(self._p("t_bust", "".join(tube([(s * x * 0.92, y - 13), (s * x * 0.5, y), (s * x * 0.12, y - 7)], (1, 4.5, 1)) for s in (-1, 1)), line, opacity=0.25 + 0.4 * m.bust))
        if m.belly and not m.curve and self.top in ("tee", "shirt", "sweater"):
            inside.append(self._p("t_belly", tube([(-m.waist * 0.6, -20), (-m.waist * 0.1, -8), (m.waist * 0.4, -16)], (1, 4, 1)), line, opacity=0.4))
        stroke = lambda name, pts, width=4.5: self._p(name, tube(pts, (width, width, width * 0.6)), line)
        over: list[Element] = []
        neck = self.skin
        nx = max(1.0, (1 + m.neck) / 2)                                        # collars open with the neck
        fit = lambda pts: [(p[0] * nx, *p[1:]) for p in pts]
        if self.top in ("shirt", "coat", "jacket"):
            x = 4 if self.top == "shirt" else 14
            inside.append(stroke("t_front", [(x, h + 24), (x + 3, -80), (x + 1, low)]))
            inside += [self._p(f"t_b{k}", soft([(-5, -4), (5, -5), (5, 4), (-4, 5)], 2.5), self.accent if self.top != "shirt" else line, x=x - (0 if self.top == "shirt" else 14), y=h + 52 + 36 * k) for k in range(4 if self.top != "coat" else 6)]
            if self.top == "jacket":                                           # a stiff collar that stands
                over = [self._p("collar", soft(fit([(-34, h - 26), (-4, h + 22), (-10, h + 34), (-46, h + 14)]), 3), colour.light(c, 0.1)), self._p("collar2", soft(fit([(34, h - 26), (4, h + 22), (12, h + 36), (46, h + 14)]), 3), dark)]
            else:
                lap = soft(fit([(-26, h - 18), (0, h + 20), (-26, h + 46), (-52, h + 10)]), 4)
                over = [self._p("collar", lap, colour.light(c, 0.2)), self._p("collar2", mirror(lap), dark)]
        elif self.top == "hoodie":
            inside += [self._p("t_pocket", soft([(-38, -52), (34, -50), (48, 2), (-52, -2)], 9), dark)]
            over = [self._p("hood", curve(fit([(-52, h + 8, q), (-36, h - 24), (0, h + 2), (36, h - 24), (52, h + 8, q), (24, h + 32), (0, h + 44, q), (-24, h + 32)])), dark), stroke("cord1", [(-12, h + 36), (-15, h + 62), (-12, h + 84)]), stroke("cord2", [(12, h + 36), (14, h + 58), (12, h + 76)])]
        elif self.top == "sweater":
            zig = lambda y, k: self._p(f"t_z{k}", "".join(place(soft([(-9, 0), (0, -9), (9, 0), (0, 9)], 2), x, y) for x in range(-24 * (int(m.chest + 30) // 24), int(m.chest + 30), 24)), line)
            inside += [zig(-112, 0), zig(-62, 1), Rect(f"{self.id}_t_h", y=20, w=260, h=26, fill=dark)]
            over = [self._p("collar", soft(fit([(-28, h - 20), (28, h - 20), (32, h + 6), (0, h + 18), (-32, h + 6)]), 6), dark)]
        else:
            over = [self._p("scoop", curve(fit([(-24, h - 10, q), (0, h + 20), (24, h - 10, q)])), neck)]
        if self.top == "dress":
            inside += [stroke("t_f1", [(-14, -40), (-26, 30), (-44, 116)]), stroke("t_f2", [(12, -40), (20, 30), (34, 116)]), self._p("t_belt", soft([(-160, -62), (160, -60), (160, -46), (-160, -48)], 2), self.accent)]
        nk = self._cut("neck", soft([(-13 * m.neck, h - 60), (13 * m.neck, h - 60), (14 * m.neck + 4, h + 26), (0, h + 40), (-14 * m.neck - 4, h + 26)], 5), neck, Rect(f"{self.id}_nsh", y=h - 24, w=90, h=34, fill=colour.shadow(self.skin, 0.46)))
        out: list[Element] = []
        if self.top in ("shirt", "coat"):
            out = [self._cut("torso", d, c, *inside), nk, *over]
        elif self.top in ("jacket", "sweater"):
            out = [nk, self._cut("torso", d, c, *inside), *over]
        else:
            out = [self._cut("torso", d, c, *inside), *(over[:1] if self.top != "hoodie" else []), nk, *(over if self.top == "hoodie" else [])]
        if "belt" in self.extras and self.top != "coat":
            if m.curve:                                                        # at the waist
                w = body(-36) + room + 1
                out.append(Group(f"{self.id}_waist", y=-36, children=[self._p("belt", soft([(-w, -8), (w, -7), (w + 3, 7), (-w - 3, 6)], 2), self.accent), self._p("buckle", "M-8 -9H12V9H-8ZM-2 -3H6V3H-2Z", colour.light(self.accent, 0.6), rule="evenodd")]))
            else:
                out += [self._p("belt", soft([(-m.hip - room, -6), (m.hip + room, -4), (m.hip + room, 12), (-m.hip - room, 10)], 2), self.accent), self._p("buckle", "M-8 -9H12V14H-8ZM-2 -2H6V8H-2Z", colour.light(self.accent, 0.6), rule="evenodd")]
        if "scarf" in self.extras:
            a = self.accent
            out += [self._p("sc2", soft([(8, h + 6), (40, h + 4), (46, h + 98), (32, h + 92), (24, h + 102), (12, h + 94)], 3), colour.shadow(a, 0.4)), self._p("sc1", soft(fit([(-46, h - 16), (-10, h - 28), (44, h - 20), (50, h + 8), (6, h + 24), (-44, h + 14)]), 12), a)]
        if "backpack" in self.extras:
            r = m.shoulder / 58
            strap = lambda s: soft([(px * r, *rest) for px, *rest in [(s * 30, h - 2), (s * 44, h + 4), (s * 42, h + 96), (s * 54, h + 120), (s * 44, h + 124), (s * 31, h + 98)]], 3)
            out += [self._p("st1", strap(-1), self.accent), self._p("st2", strap(1), colour.shadow(self.accent, 0.4))]
        return out

    def _curves(self, s: int, foot: float, k: float) -> tuple[Callable[[float], float], Callable[[float], float], float]:
        """The two sides of a leg with `curve`, by height, and the middle of its knee: hip, thigh, knee, calf, ankle."""
        m = self.body
        thick, top = 8 + 9 * m.leg + 1.6 * m.leg ** 2, m.hip / 2
        knee = s * (top + (abs(foot) - top) * 0.5) if foot * s > 0 else foot * 0.5
        calf, ankle = knee + (foot - knee) * 0.45, 8 + 2.8 * m.leg
        gap = 9 * (1 - m.curve)                                                # air between slim thighs
        side = self._profile()
        waist = [(y, s * side(y)) for y in (-46, -18, 14)]
        outer = _through([*waist, (54, s * m.hip), (90, s * m.hip * 0.97), (0.4 * k, s * m.hip * 0.97 * 0.6 + (knee + s * thick) * 0.4), (0.53 * k, knee + s * thick), (0.67 * k, calf + s * thick * 1.12), (k - 16, foot + s * ankle)])
        inner = _through([(-46, -s * 2), (48, -s * 2 + s * gap * 0.3), (90 + 12 * m.curve * m.leg, s * (1 + gap)), (0.53 * k, knee - s * thick * 0.86), (0.66 * k, calf - s * thick * 0.8), (k - 16, foot - s * ankle)])
        return outer, inner, knee

    def _shoe(self, s: int, x: float, y: float, side: int, bare: bool) -> list[Element]:
        """On the floor at (x, y), pointing to `side`."""
        sc, dk, n, q = self.shoe_color, colour.shadow(self.shoe_color, 0.5), s + 1, "corner"
        if self.shoes == "flats":
            foot_d = curve([(-9, -20, q), (8, -20, q), (15, -8), (44, 7), (47, 13, q), (14, 9), (-9, 2, q)])
            shoe = [self._p(f"foot{n}", place(foot_d, x, y - 4, sx=side, sy=1, rotation=0), self.skin if bare else dk), self._p(f"shoe{n}", place(curve([(-10, -10, q), (4, -3), (16, -7), (46, 7), (50, 14, q), (14, 11), (-10, 4, q)]), x, y - 4, sx=side, sy=1), sc)]
        elif self.shoes == "boots":
            shoe = [self._p(f"boot{n}", place(soft([(-17, -66), (18, -64), (19, -24), (42, -8), (44, 8), (-19, 8)], 6), x, y - 6, sx=side, sy=1), sc), self._p(f"sole{n}", place(soft([(-20, 3), (46, 3), (47, 13), (-20, 13)], 3), x, y - 6, sx=side, sy=1), dk),
                    *[self._p(f"lace{n}{r}", place(tube([(2, -54 + 13 * r), (19, -50 + 13 * r)], (4, 4)), x, y - 6, sx=side, sy=1), self.accent) for r in range(3)]]
        else:
            shoe = [self._p(f"shoe{n}", place(soft([(-15, -28), (12, -28), (22, -14), (44, -4), (46, 8), (-16, 8)], 8), x, y - 6, sx=side, sy=1), sc), self._p(f"sole{n}", place(soft([(-17, 3), (47, 3), (47, 12), (-17, 12)], 4), x, y - 6, sx=side, sy=1), colour.light(self.accent, 0.4))]
        return shoe

    def _leg(self, s: int, foot: float, turnout: float) -> Group:
        b, q, c, k = self.body.leg, "corner", self.bottom_color, 330 * self.legs
        i, dress, y0 = f"{self.id}_leg{s + 1}", self.top == "dress", WAISTBAND.get(self.top, 0)
        kind = "skirt" if dress else self.bottom
        bare = kind in ("skirt", "shorts")
        hip = s * max(self.body.hip - 28 * b, 16.0)
        mid, x = (hip + foot) / 2 + s * 2, foot
        limb = lambda wide, knee, end, top=y0: curve([(hip - s * wide * 0.62, top, q), (mid - s * knee * 0.5, k * 0.46), (x - s * end * 0.5, k - 16, q), (x + s * end * 0.5, k - 16, q), (mid + s * knee * 0.58, k * 0.42), (hip + s * wide * 0.62, top, q)])
        els: list[Element] = []
        if self.body.curve:
            outer, inner, mid = self._curves(s, foot, k)

            def limb(wide, knee, end, top=y0):
                ys = [y for y in (48, 84, 0.36 * k, 0.45 * k, 0.53 * k, 0.61 * k, 0.69 * k, 0.8 * k) if y > top]
                return curve([(inner(top), top, q), *[(inner(y), y) for y in ys], (inner(k - 16), k - 16, q), (outer(k - 16), k - 16, q), *[(outer(y), y) for y in reversed(ys)], (outer(top), top, q)])
        rise = [(hip + 4, 0, q)] if not self.body.curve else [(-5, 52, q)] if s < 0 else [(self.body.hip * 0.6, 70), (self.body.hip * 0.62, 0, q)]
        shade = lambda color, name: self._p(name, curve([(x + s * 4 - 9, k, q), (mid + 6, k * 0.5 if self.body.curve else k * 0.46), *rise, (hip + 200, 0, q), (x + 200, k, q)]), colour.shadow(color, 0.32))
        if bare:
            els.append(self._cut(f"skin{s + 1}", limb(42 * b, 32 * b, 12 + 6 * b), self.skin, shade(self.skin, f"sks{s + 1}"), Rect(f"{i}_hem", y=112 if kind == "shorts" else 118 if dress else 158, w=400, h=22 if kind == "shorts" else 40, fill=colour.shadow(self.skin, 0.5))))
        if kind == "trousers":
            els.append(self._cut(f"cloth{s + 1}", limb(46 * b, 34 * b, 18 + 8 * b), c, shade(c, f"cls{s + 1}")))
        elif kind == "wide":
            y = k * 0.86
            if self.body.curve:                                                # close to the thigh, open from the knee
                w = 30 + 12 * b
                d = curve([(inner(y0), y0, q), (inner(48), 48), (inner(90), 90), (inner(0.42 * k), 0.42 * k), (x - s * w, y, q), (x + s * (w + 9), y - 5, q), (outer(0.46 * k) + s * 5, 0.46 * k), (outer(0.36 * k) + s * 2, 0.36 * k), (outer(84), 84), (outer(48), 48), (outer(y0), y0, q)])
            else:
                d = curve([(hip - s * 26 * b, y0, q), (mid - s * 24 * b, k * 0.5), (x - s * 30 * b, y, q), (x + s * 38 * b, y - 5, q), (mid + s * 30 * b, k * 0.42), (hip + s * 28 * b, y0, q)])
            els += [self._p(f"ankle{s + 1}", tube([(x, y - 10), (x, k - 12)], (19, 16), "flat"), colour.shadow(self.skin, 0.3)), self._cut(f"cloth{s + 1}", d, c, shade(c, f"cls{s + 1}"))]
        elif kind == "shorts":
            if self.body.curve:
                d = curve([(inner(y0), y0, q), (inner(48), 48), (inner(100) - s * 2, 106, q), (outer(100) + s * 5, 100, q), (outer(78) + s * 2, 78), (outer(48), 48), (outer(y0), y0, q)])
            else:
                d = curve([(hip - s * 27 * b, y0, q), (mid - s * 25 * b, 104, q), (mid + s * 33 * b, 100, q), (hip + s * 28 * b, y0, q)])
            els.append(self._cut(f"cloth{s + 1}", d, c, shade(c, f"cls{s + 1}")))
        shoe, y = self._shoe(s, x, k, s, bare), k
        els += [Group(f"{i}_shoe", x=x, y=y, rotation=s * turnout, children=[Group(f"{i}_shoe_in", x=-x, y=-y, children=shoe)])]
        return Group(i, children=els, finish=self._brush(10 + s))

    def _jointed(self, s: int, gait: Gait, side: int) -> Group:
        """A leg of three pieces, for somebody who moves over the floor. side: where the feet point, 0 is each one to its own."""
        m, q, n, i = self.body, "corner", 0 if s < 0 else 1, f"{self.id}_leg{s + 1}"
        b, c, kind = m.leg, self.bottom_color, "skirt" if self.top == "dress" else self.bottom
        bare, long, low = kind in ("skirt", "shorts"), gait.thigh, gait.shin
        if m.curve:
            top, knee, ankle = m.hip * 0.5 + 1, 8 + 9 * b + 1.6 * b * b, 8 + 2.8 * b
            calf = knee * 1.12
        else:
            top, knee, ankle = 27 * b, (16 if bare else 18) * b, (6 + 3 * b) if bare else 9 + 4 * b
            calf = knee * 0.94
        hip = s * gait.hip
        top *= 0.8 if kind == "skirt" else 1                                   # inside the cloth
        dark = lambda color, name, x, h: self._p(name, curve([(x, -60, q), (x + 3, h * 0.5), (x - 1, h + 60, q), (200, h + 60, q), (200, -60, q)]), colour.shadow(color, 0.3))
        thigh = lambda w, end: curve([(-top * 0.7, -16, q), (-top * w, 16), (-(top * 0.45 + knee * 0.55) * w, long * 0.6), (-knee * w, end, q) if end < long else (-knee, long), *([] if end < long else [(0, long + knee * 0.8)]), (knee * w, end, q) if end < long else (knee, long), ((top * 0.45 + knee * 0.55) * w, long * 0.6), (top * w, 16), (top * 0.7, -16, q)])
        color, name = (self.skin, "sk") if bare else (c, "cl")
        upper = [self._cut(f"{name}{s + 1}_t", thigh(1, long), color, dark(color, f"{name}{s + 1}_ts", top * 0.25, long))]
        if kind == "shorts":
            half = top * 0.5 + knee * 0.5 + 5
            upper.append(self._cut(f"cloth{s + 1}", curve([(-top * 0.7, -16, q), (-top - 1, 16), (-half, 90, q), (half, 86, q), (top + 1, 16), (top * 0.7, -16, q)]), c, dark(c, f"cls{s + 1}", top * 0.25, 90)))
        if kind == "wide":
            foot = 24 + 11 * b
            lower = [self._p(f"ankle{s + 1}", tube([(0, low - 40), (0, low + 4)], (19, 16), "flat"), colour.shadow(self.skin, 0.3)),
                     self._cut(f"wide{s + 1}", curve([(0, -knee * 0.9), (-knee, 0), (-foot, low - 26, q), (foot, low - 30, q), (knee, 0)]), c, dark(c, f"cl{s + 1}_ls", knee * 0.25, low))]
        else:
            lower = [self._cut(f"{name}{s + 1}_l", curve([(0, -knee * 0.9), (-knee, 0), (-calf, low * 0.3), (-ankle, low + 2, q), (ankle, low + 2, q), (calf, low * 0.3), (knee, 0)]), color, dark(color, f"{name}{s + 1}_ls", knee * 0.25, low))]
        turn = lambda j: Fn(lambda t: gait.leg(n, hip, t)[j])
        brush = lambda j: self._brush(30 + 3 * n + j)
        shoe = Group(f"{i}_shoe", y=low, rotation=turn(2), finish=brush(2), children=[Group(f"{i}_shoe_in", y=ANKLE, children=self._shoe(s, 0, 0, side or s, bare))])
        shin = Group(f"{i}_shin", y=long, rotation=turn(1), children=[Group(f"{i}_shin_p", children=lower, finish=brush(1)), shoe])
        return Group(i, x=hip, y=JOINT, rotation=turn(0), children=[shin, Group(f"{i}_thigh", children=upper, finish=brush(0))])

    def _arm(self, s: int, ks: list[tuple[float, tuple]]) -> Group:
        n, q = (0 if s < 0 else 1), "corner"
        i, c, b = f"{self.id}_arm{n}", self.top_color, self.body.arm
        if self._rear[n]:
            c = colour.shadow(c, 0.18)                                         # the chest separates from the sleeve
        long = self.top not in ("tee", "dress", "shirt")
        loose = self.top in ("sweater", "hoodie", "coat")

        def turn(k: int) -> Any:
            rows = [(t, -s * (g[n][k] - (g[n][0] if k else 0))) for t, g in ks]
            if len({v for _, v in rows}) == 1:
                return rows[0][1]
            out = [Key(0, rows[0][1])]
            for t, v in rows[1:]:
                t += 0.06 * k
                out += [Key(max(t, out[-1].t + 0.001), out[-1].value, "hold"), Key(max(t, out[-1].t) + 0.42, v, (0.25, 1.16, 0.45, 1.0))]
            return Anim(out)

        hands = [(t + (0.16 if t > 0 else 0), f"{g[n][2]}{'_up' if abs(g[n][1]) > 60 else ''}") for t, g in ks]
        waves = [(t, g) for t, g in ks if g == GESTURES["wave"]]
        palm = Group(f"{i}_hand", y=FOREARM - 2, rotation=_rock([t for t, _ in waves], s, [t for t, _ in ks]) if waves and s > 0 else 0)
        for h in dict.fromkeys(x for _, x in hands):
            shape, _, up = h.partition("_")
            palm.add(Group(f"{i}_h_{h}", opacity=_switch(hands, h), children=[hand(f"{i}_hh_{h}", shape, self.skin, 0.42 + 0.1 * b, thumb=(s if up else -s))]))
        if self.held is not None and s > 0:
            palm.children.insert(0, Group(f"{i}_held", y=20, children=[self.held]))
        dark = colour.shadow(c, 0.34)
        end = FOREARM
        wide, wrist = (40 if loose else 28) * (0.5 + 0.5 * b), 5 + 3 * b
        bone = curve([(-13 * b, -8), (12 * b, -10), (13 * b, 14), (wrist, end - 2, q), (-wrist, end - 2, q), (-14 * b, 22)])
        cloth = curve([(-15 * b, -10), (14 * b, -12), (16 * b, 18), (wide / 2, end - 6, q), (-wide / 2, end - 2, q), (-17 * b, 26)])
        fore = Group(f"{i}_fore", y=ARM, rotation=turn(1), children=[palm, self._cut(f"arm{n}_f", cloth, c, self._p(f"arm{n}_fs", soft([(3, -30), (60, -30), (60, end + 20), (4, end + 20)], 2), dark)) if long else self._cut(f"arm{n}_f", bone, self.skin)])
        if long:
            upper = self._cut(f"arm{n}_u", curve([(-17 * b, -8), (2, -20), (19 * b, -8), (18 * b, 50), (14 * b, ARM + 8), (0, ARM + 14), (-15 * b, ARM + 6), (-18 * b, 44)]), c, self._p(f"arm{n}_us", soft([(5, -40), (60, -40), (60, ARM + 30), (3, ARM + 30)], 2), dark))
        else:                                                                  # it covers the arm with a little cloth to spare, and is short
            hem = 35 if self.body.curve else 42                               # above the bust, so its outline is seen against the arm
            sleeve = curve([(-14 * b - 4, -8), (1, -18), (14 * b + 4, -8), (14 * b + 6, 14), (13 * b + 7, hem, q), (-14 * b - 7, hem + 3, q), (-14 * b - 6, 14)])
            upper = Group(f"{i}_sl", children=[self._p(f"arm{n}_sk", curve([(-13 * b, hem - 14), (12 * b, hem - 14), (13 * b, 60), (11 * b, ARM + 4), (0, ARM + 3 + 8 * b), (-12 * b, ARM + 4), (-14 * b, 56)]), self.skin), self._p(f"arm{n}_sh", soft([(-13.4 * b, hem - 8), (13 * b, hem - 8), (12.6 * b, hem + 12), (-13.4 * b, hem + 8)], 2), colour.shadow(self.skin, 0.42)),
                                               self._cut(f"arm{n}_u", sleeve, c, self._p(f"arm{n}_us", soft([(5 * b, -40), (60, -40), (60, 90), (4 * b, 90)], 2), dark))])
        folded = any(g[n][1] < -90 for _, g in ks)
        swing = turn(0)
        if self._gait:
            free = self._free(n, ks)
            swing = Layered(swing, Fn(lambda t: (-1 if n else 1) * -26 * self._gait.state(t).swing * free(t)))
            fore.rotation = Layered(fore.rotation, Fn(lambda t: -(self._gait.state(t).knees or -s) * 72 * self._gait.state(t).bent * free(t)))
        return Group(i, x=s * (self.body.shoulder - 13 * b + 3), y=-HIPS + 24, rotation=swing, children=[upper, fore] if folded else [fore, upper], finish=self._brush(20 + s))

    @staticmethod
    def _free(n: int, ks: list[tuple[float, tuple]]) -> Callable[[float], float]:
        """1 while the arm has nothing to do, so it can swing."""
        rest = [(t, float(g[n][2] == "relaxed" and abs(g[n][0]) < 30 and abs(g[n][1]) < 20)) for t, g in ks]

        def at(t: float) -> float:
            v = rest[0][1]
            for when, r in rest[1:]:
                v += (r - v) * ease((t - when) / 0.35)
            return v

        return at

    def _behind(self, n: int, ks: list[tuple[float, tuple]]) -> bool:
        """Beside a body with `curve` an arm passes behind the bust, or it would hide the outline; one that comes back to it (hands on hips, folded) stays in front."""
        return self.body.curve > 0 and all(g[n][1] >= -20 for _, g in ks)

    def element(self, duration: float) -> Group:
        """The finished figure, in local time of the scene."""
        i, k = self.id, 330 * self.legs
        ks = sorted(self.gestures or [(0.0, GESTURES["rest"])], key=lambda r: r[0])
        ks = self._spread(ks if ks[0][0] <= 0 else [(0.0, GESTURES["rest"]), *ks])
        # weight on one leg: the hip goes to that side, the chest leans back over it and the head answers
        left, right, lean, shift = {"easy": (-20, 58, -3.0, -5), "still": (-22, 22, 0.0, 0), "wide": (-66, 66, 0.0, 0)}[self.stance]
        m = self.body
        more = max(0.0, m.hip - 28 * m.leg - 18) + 16 * max(0.0, m.leg - 1.05)    # thick legs need their feet further apart
        left, right = left - more, right + more * 0.7
        if m.curve:                                                            # wide above and narrow below
            stand = 13 + 0.17 * m.hip
            left, right = {"easy": (-stand - 2, stand + 16), "still": (-stand, stand), "wide": (-stand - 32, stand + 32)}[self.stance]
        aim = next((v.side for v in self.moves if v.kind in ("walk", "sit")), 0)
        gait = self._gait = Gait((left, right), k, self.moves, m.hip * (0.36 if aim else 0.47) if m.curve else max(m.hip - 28 * m.leg, 16.0) * (0.7 if aim else 1)) if self.moves else None
        rows = self._rows()
        tilt = _sum(-lean * 0.8, self._track(rows, "tilt", 0.0), loop((0, 0.0), (1.8, 1.1, "sine_in_out"), (3.6, 0.0, "sine_in_out")))
        head, behind, fall = self._head2(duration, tilt)
        breath = loop((0, 1.0), (1.6, 1.01, "sine_in_out"), (3.2, 1.0, "sine_in_out"))
        up = Group(f"{i}_up", x=shift, rotation=lean, scale_y=breath)
        if gait:
            up.x, up.rotation = 0, gait.anim(lambda v: v.lean)
            for hair in (behind, fall):                                        # loose tails and braids arrive late
                if hair and self.hair in TIED:
                    hair.rotation = Layered(hair.rotation, Fn(lambda t: 4 * gait.state(t - 0.12).swing - 2.5 * gait.state(t - 0.1).lean * (t > 0.1) * 0.3))
        if "backpack" in self.extras:
            up.add(Group(f"{i}_bagg", finish=self._brush(5), children=[self._p("bag", soft([(-72, -HIPS + 40), (66, -HIPS + 34), (92, -40), (80, 14), (-78, 10)], 18), colour.shadow(self.accent, 0.6))]))
        self._rear = [self._behind(n, ks) for n in (0, 1)]
        if aim:                                                                # the arm of the far side passes behind the body
            self._rear = [aim == (1 if n else -1) and all(g[n][1] >= -20 for _, g in ks) for n in (0, 1)]
        self._crossed = [any(g[n][1] < -60 for _, g in ks) for n in (0, 1)]
        chest, arms = Group(f"{i}_chest", children=self._torso(), finish=self._brush(6)), [self._arm(-1, ks), self._arm(1, ks)]
        rear = [a for n, a in enumerate(arms) if self._rear[n]]
        up.add(*([behind] if behind else []), *rear, chest, *([fall] if fall else []), head, *[a for a in arms if a not in rear])
        els: list[Element] = [self._leg(1, right, 14 if self.stance == "easy" else 6), self._leg(-1, left, 6)] if not gait else [self._jointed(aim or 1, gait, aim)]
        if self.bottom == "skirt" and self.top != "dress":
            b, c, q, y0 = m.hip, self.bottom_color, "corner", WAISTBAND.get(self.top, -10)
            line = [(-b + 1, y0, q), (-b - 9, 50), (-b - 20, 160, q), (b + 17, 166, q), (b + 8, 50), (b - 1, y0, q)]
            if m.curve:
                side = self._profile()
                line = [(-side(-46), -46, q), (-side(-18) - 1, -18), (-side(14) - 2, 14), (-b - 3, 52), (-b - 2, 100), (4 - b, 160, q), (b - 5, 165, q), (b + 2, 100), (b + 3, 52), (side(14) + 2, 14), (side(-18) + 1, -18), (side(-46), -46, q)]
            els.append(Group(f"{i}_skirt", finish=self._brush(7), children=[self._cut("skirt_c", curve(line), c, self._p("skirt_s", curve([(16, -20, q), (28, 70), (30, 180, q), (120, 180, q), (120, -20, q)]), colour.shadow(c, 0.32)))]))
        elif self.top not in ("dress", "coat") and m.curve:
            side, c = self._profile(), self.bottom_color
            half = lambda s: [(s * (side(y) - (5 if y < -30 else 0)), y, *r) for y, *r in ((-40, "corner"), (-18,), (14,), (48, "corner"))]
            els.append(Group(f"{i}_hips", finish=self._brush(7), children=[self._cut("hip", curve([*half(-1), (-m.hip * 0.5, 66), (0, 54), (m.hip * 0.5, 66), *reversed(half(1))]), c, self._p("hip_s", curve([(m.waist * 0.5, -60, "corner"), (m.hip * 0.6, 10), (m.hip * 0.6, 90, "corner"), (240, 90, "corner"), (240, -60, "corner")]), colour.shadow(c, 0.32)))]))
        elif self.top not in ("dress", "coat"):
            els.append(self._p("hip", soft([(1 - m.hip, WAISTBAND[self.top] - 3), (m.hip - 1, WAISTBAND[self.top] - 3), (m.hip + 1, 28), (0, 42), (-m.hip - 1, 28)], 8), self.bottom_color))
        if gait:
            els.insert(2 if aim else 1, self._jointed(-(aim or 1), gait, aim))
        floor = contact(f"{i}_floor", 150 + abs(right - left) * 0.7, x=(left + right) / 2, y=2, opacity=0.24)
        x, body = self.x, Group(f"{i}_body", y=-k, children=[*els, up])
        if gait:
            body.x, body.y = gait.anim(lambda v: v.x), gait.anim(lambda v: v.drop - k)
            floor.x = gait.anim(lambda v: (v.x + sum(p[0] for p in v.feet)) / 3 if v.knees else v.x)
            floor.scale(gait.anim(lambda v: 1 - 0.45 * min(1.0, max(0.0, -v.drop) / 160)))
            if any(v.kind == "walk" and not v.v["spot"] for v in self.moves):
                x = Layered(self.x, Fn(gait.travel))
        g = Group(i, x=x, y=self.y, children=[floor, body]).scale(self.size)
        g.person = self.traits
        return g
