"""The second style of person: a painted paper doll. Angular shapes, a big head with large dark eyes, thin limbs, one flat shadow and dry brush edges.

    leo = Painted("leo", x=540, y=1500, size=1.6, hair="spiky", top="jacket", top_color="#2f3a3a", bottom="wide")
    leo.feel("neutral").feel("surprised", 1.2).gaze(-0.8, 0, at=1.0).pose("point", at=1.4).talk(1.5, 3)
    return [leo.element(s.duration)]

It is directed like `Character` (feel, gaze, pose, talk) and stands in the same place: (x, y) is the floor between the feet, about 700 px tall at size 1.
Use one of the two styles in a video, not both. Quiet palettes suit this one: `soften` takes the shine out of a colour.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, Key, loop
from vectorframes.character import GESTURES, Character, _limit, _mouth, _one_of, _rock, _scaled, _sum, _switch, hand
from vectorframes.drawing import contact, curve, mirror, place, soft, tube
from vectorframes.elements import Element, Ellipse, Group, Path, Rect
from vectorframes.finish import Finish, as_finish

HAIRS = ("short", "bob", "long", "bun", "ponytail", "spiky", "bowl", "curly", "none")
TOPS2 = ("shirt", "tee", "sweater", "hoodie", "jacket", "coat", "dress")
BOTTOMS = ("trousers", "wide", "shorts", "skirt")
SHOES = ("flats", "boots", "sneakers")
STANCES = ("easy", "still", "wide")
EXTRA2 = ("glasses", "beret", "beanie", "headphones", "scarf", "belt", "backpack", "beard", "freckles")
ARM, FOREARM, HIPS = 100, 92, 178                                              # HIPS: from the waist line of the legs up to the shoulders


def soften(color: str, amount: float = 0.35) -> str:
    """The same colour in a cheap paint: less saturated and nearer to the paper."""
    return colour.mix(colour.adjust(color, chroma=1 - 0.6 * amount), "#d9c7b0", amount * 0.25)


class Painted(Character):
    def __init__(self, id: str, *, x: Any = 540, y: Any = 1500, size: float = 1.0, skin: str = "#f0c0a0", hair: str = "short", hair_color: str = "#3a2a26", top: str = "shirt", top_color: str = "#ece6dc",
                 bottom: str = "trousers", bottom_color: str = "#4b4a50", shoes: str = "flats", shoe_color: str = "#2e2a2c", eye_color: str = "#33231f", accent: str = "#a8743c", extras: Sequence[str] = (), stance: str = "easy", lashes: bool = True,
                 build: float = 1.0, legs: float = 1.0, head_size: float = 1.0, turn: float = 0.0, held: Element | None = None, finish: str | Finish | None = "gouache", seed: int = 1) -> None:
        """hair, top, bottom, shoes, extras, stance: see HAIRS, TOPS2, BOTTOMS, SHOES, EXTRA2, STANCES. finish: None leaves clean edges."""
        super().__init__(id, x=x, y=y, size=size, skin=skin, hair_color=hair_color, top_color=top_color, bottom_color=bottom_color, shoe_color=shoe_color, eye_color=eye_color, accent=accent, ink="#3a2723",
                         build=build, legs=legs, head_size=head_size, turn=turn, held=held, seed=seed)
        self.hair, self.top, self.extras = _one_of(hair, HAIRS, "hair"), _one_of(top, TOPS2, "top"), tuple(_one_of(e, EXTRA2, "extra") for e in extras)
        self.bottom, self.shoes, self.stance = _one_of(bottom, BOTTOMS, "bottom"), _one_of(shoes, SHOES, "shoes"), _one_of(stance, STANCES, "stance")
        self.finish, self.lashes = as_finish(finish), lashes

    # -- helpers ----------------------------------------------------------------
    def _brush(self, k: int, fine: float = 1.0) -> Finish | None:
        """The same paint with another stroke for each part; `fine` below 1 keeps small things readable."""
        f = self.finish
        return None if f is None else Finish(f.kind, seed=f.seed + self.seed * 7 + k, **{**f.v, "edge": f.v["edge"] * fine, "wash": f.v["wash"] * (1 if fine > 0.6 else 0)})

    def _cut(self, name: str, d: str, color: str, *inside: Element) -> Group:
        """A flat piece with its shadows and patterns kept inside."""
        i = f"{self.id}_{name}"
        return Group(i, children=[Path(f"{i}_f", d=d, fill=color), *inside], clip=Path(f"{i}_c", d=d)) if inside else Group(i, children=[Path(f"{i}_f", d=d, fill=color)])

    def _p(self, name: str, d: str, fill: str, **kw: Any) -> Path:
        return Path(f"{self.id}_{name}", d=d, fill=fill, **kw)

    # -- head -------------------------------------------------------------------
    def _face(self, duration: float) -> Group:
        i, turn, rows = f"{self.id}_face", self.turn, self._rows()
        shut, gx, gy = self._eyes(rows, duration)
        lid_color, lash = colour.shadow(self.skin, 0.15), colour.mix(self.eye_color, "#1a1012", 0.5)
        g = Group(i, x=turn * 15)
        for s, side in ((-1, 0), (1, 1)):
            e, far = f"{i}_e{side}", 1 - 0.2 * max(0.0, turn * s)
            rx, ry, ex = 27 * far, 23.5, s * 35 * (1 - 0.08 * max(0.0, turn * s))
            look = [(t, {"x": f.get("look", (0, 0))[0], "y": f.get("look", (0, 0))[1]}) for t, f in rows]
            px = _sum(-s * 1.5 + turn * 3, _scaled(gx, rx * 0.3), _scaled(self._track(look, "x", 0), rx * 0.3))
            py = _sum(0.5, _scaled(gy, ry * 0.2), _scaled(self._track(look, "y", 0), ry * 0.2))
            iris = Group(f"{e}_iris", x=px, y=py, children=[Ellipse(f"{e}_i", rx=18.2 * far, ry=19.6, fill=self.eye_color), Ellipse(f"{e}_in", y=6, rx=12 * far, ry=10, fill=colour.light(self.eye_color, 0.22))])
            iris.scale(self._track(rows, "iris", 1.0))
            lid = _sum(-ry * 2.1, _scaled(self._track(rows, "lid", 0.05, side), ry * 2), *([_scaled(shut, ry * 2.1)] if shut else []))
            upper = Group(f"{e}_lid", y=_limit(lid, -ry * 2.1, ry * 0.1), rotation=_scaled(self._track(rows, "slant", 0, side), -s), children=[Rect(f"{e}_ls", w=rx * 4, h=ry * 2.2, fill=lid_color), Rect(f"{e}_ll", y=ry * 1.1, w=rx * 4, h=6, fill=lash)])
            lower = Ellipse(f"{e}_low", y=_scaled(self._track(rows, "low", 0, side), -ry * 2, ry * 2.02), rx=rx * 1.9, ry=ry, fill=self.skin)
            white = curve([(-rx, 2), (-rx * 0.7, -ry * 0.8), (0, -ry), (rx * 0.7, -ry * 0.8), (rx, 2), (rx * 0.62, ry * 0.86), (0, ry), (-rx * 0.62, ry * 0.86)])
            wide, closed = self._track(rows, "open", 1.0), [(t, "shut" if f.get("closed") else "open") for t, f in rows]
            flick = [self._p(f"face_e{side}_k{k}", tube([(s * rx * a, b), (s * (rx * a + 9), b - c)], (5, 1.5)), lash) for k, (a, b, c) in enumerate(((0.92, -8, 5), (0.98, 0, 1)) if self.lashes else ())]
            eye = Group(f"{e}_eye", scale_x=wide, scale_y=wide, opacity=_switch(closed, "open"), children=[
                Group(f"{e}_ball", clip=Path(f"{e}_c", d=white), children=[Rect(f"{e}_w", w=rx * 4, h=ry * 4, fill="#fffaf0"), iris, upper, lower]),
                Path(f"{e}_line", d=tube([(-rx * 1.02, 0), (-rx * 0.66, -ry * 0.84), (0, -ry * 1.04), (rx * 0.66, -ry * 0.84), (rx * 1.02, 0)], (2, 5, 6, 5, 2)), fill=lash), *flick])
            g.add(Group(e, x=ex, children=[eye, Path(f"{e}_arc", d=tube([(-rx, 4), (0, -12), (rx, 4)], (3, 7, 3)), fill=lash, opacity=_switch(closed, "shut"))]))
            g.add(Path(f"{e}_brow", x=ex + s * 2, y=_sum(-39, self._track(rows, "brow", 0, side)), rotation=_scaled(self._track(rows, "angle", 0, side), -s if s > 0 else 1), d=tube([(-s * 19 * far, 0), (s * 2, -5), (s * 22 * far, 3)], (6.5, 6, 2)), fill=colour.shadow(self.hair_color, 0.3)))
            if "beard" not in self.extras:
                g.add(Path(f"{e}_ck", x=ex + s * 15, y=33, d=curve([(-15, 0), (-8, -7), (8, -7), (15, 0), (7, 7), (-8, 7)]), fill=colour.mix(self.skin, "#e0605a", 0.36), opacity=_sum(0.75, _scaled(self._track(rows, "blush", 0.0), 0.4))))
        g.add(Path(f"{i}_nose", x=turn * 7, y=27, d=soft([(-1, -8), (9, 5), (-8, 6)], 3), fill=colour.shadow(self.skin, 0.55)))
        says = self._says(rows)
        for m in dict.fromkeys(n for _, n in says):
            g.add(Group(f"{i}_m_{m}", x=turn * 4, y=49, opacity=_switch(says, m), children=[_mouth(f"{i}_mm_{m}", m, 19, "#a8483f" if "beard" not in self.extras else "#6e2c28", "#74302f", 5)]).scale(0.92))
        if "freckles" in self.extras:
            g.add(*[Ellipse(f"{i}_fr{k}", x=x, y=y, rx=2.2, fill=colour.shadow(self.skin, 0.6)) for k, (x, y) in enumerate([(-48, 28), (-40, 33), (-55, 34), (48, 28), (40, 33), (55, 34)])])
        if "glasses" in self.extras:
            g.add(*[Path(f"{i}_gl{s + 1}", x=s * 35, d=soft([(-31, -27), (31, -27), (29, 25), (-27, 27)], 15), fill="#ffffff22", stroke=self.accent, stroke_width=5) for s in (-1, 1)], Path(f"{i}_gb", d="M-5 -5L5 -5", fill=None, stroke=self.accent, stroke_width=5))
        return g

    def _locks(self, k: int, *lines: Sequence[Sequence[float]]) -> list[Element]:
        """Strokes of a darker brush along the hair."""
        c = colour.shadow(self.hair_color, 0.42) if colour.lch(self.hair_color)[0] > 0.33 else colour.light(self.hair_color, 0.2)
        return [self._p(f"lock{k}_{j}", tube(p, (3, 6, 2)), c) for j, p in enumerate(lines)]

    def _hair2(self) -> tuple[list[Element], list[Element]]:
        c, back = self.hair_color, colour.shadow(self.hair_color, 0.4)
        q = "corner"
        crown = [(-80, -8, q), (-86, -44), (-60, -92), (-6, -106), (52, -96), (84, -48), (80, -8, q)]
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
            return ([self._p("hairb", curve([(-82, -40), (-92, 30), (-104, 74, q), (-52, 78), (40, 80), (80, 72), (118, 58, q), (92, 20), (84, -40), (0, -98)]), back)],
                    [self._cut("hairf", curve([(-70, 76, q), (-98, 56), (-94, -26), (-62, -94), (-4, -112), (58, -96), (92, -30), (96, 40), (122, 66, q), (66, 78, q), (76, 20), (66, -26, q), (40, -56, q), (28, -24, q), (4, -58, q), (-26, -24, q), (-40, -34, q), (-66, 4), (-76, 30)]), c,
                               *self._locks(1, [(6, -104), (-20, -72), (-34, -38)], [(14, -104), (22, -74), (30, -34)], [(40, -96), (66, -58), (80, 0)], [(-40, -90), (-70, -44), (-82, 10)], [(84, -20), (88, 24), (100, 56)], [(-86, 8), (-88, 40), (-80, 66)]))])
        if self.hair == "long":
            return ([self._p("hairb", curve([(-80, -50), (-104, 60), (-126, 200, q), (-84, 186), (-60, 214, q), (0, 186), (64, 212, q), (84, 184), (122, 196, q), (102, 60), (80, -50), (0, -100)]), back)],
                    [self._cut("hairf", curve([(-84, 130, q), (-102, 50), (-92, -26), (-58, -96), (0, -110), (58, -96), (92, -26), (102, 50), (84, 130, q), (76, 14), (56, -42), (2, -86, q), (-54, -42), (-76, 14)]), c,
                               *self._locks(1, [(-10, -100), (-56, -66), (-84, 0)], [(12, -100), (58, -66), (84, 0)], [(-88, 20), (-92, 60), (-86, 104)], [(88, 20), (92, 60), (86, 104)]))])
        if self.hair in ("bun", "ponytail"):
            top = self._cut("hairf", curve([*crown, (70, -26), (30, -66), (-2, -74, q), (-34, -62), (-70, -24)]), c, *self._locks(1, [(-4, -100), (-46, -78), (-72, -32)], [(4, -100), (46, -80), (72, -34)]))
            side = [self._p("lockl", curve([(-79, -20, q), (-70, -22, q), (-70, 26), (-78, 40, q), (-82, 10)]), c), self._p("lockr", curve([(79, -20, q), (70, -22, q), (70, 26), (78, 40, q), (82, 10)]), c)]
            if self.hair == "bun":
                return [self._p("hairb", curve([(-36, -96), (-40, -132), (-14, -156), (22, -152), (44, -126), (34, -96)]), back)], [top, *side]
            return [self._p("hairb", curve([(-10, 60), (-42, 84), (-46, 140), (-66, 232, q), (-24, 214), (-10, 150), (14, 100)]), back)], [top, *side]
        spots = [(-86, 22, 27), (-98, -18, 30), (-86, -62, 32), (-54, -98, 34), (-10, -116, 36), (38, -106, 35), (78, -74, 33), (98, -28, 30), (86, 16, 27)]
        puff = lambda x, y, r, k: soft([(x + r * a, y + r * b) for a, b in ((-0.9, -0.5), (0, -1.05), (0.95, -0.4), (0.8, 0.7), (-0.2, 1), (-1, 0.4))], r * 0.7 + k % 2 * 3)
        return [self._p(f"cb{k}", puff(*s, k), back if k % 2 else c) for k, s in enumerate(spots)], [self._p(f"ct{k}", puff(*s, k), c if k % 2 else colour.light(c, 0.1)) for k, s in enumerate([(-56, -58, 25), (-22, -74, 27), (18, -76, 27), (54, -60, 25)])]

    def _head2(self, duration: float, tilt: Any) -> tuple[Group, Group | None]:
        i, a = f"{self.id}_head", self.accent
        behind, over = self._hair2()
        dark = colour.shadow(self.skin, 0.42)
        ear = lambda s: [self._p(f"ear{s + 1}", place(curve([(0, -18), (16, -20), (22, -4), (12, 16), (0, 20)]), s * 72 - self.turn * 8, 10, sx=s, sy=1), self.skin), self._p(f"ein{s + 1}", place(curve([(4, -10), (13, -11), (14, -1), (6, 9)]), s * 72 - self.turn * 8, 10, sx=s, sy=1), dark)]
        skull = soft([(-60, -90, 40), (60, -90, 40), (82, -14, 34), (66, 48, 30), (22, 78, 26), (-22, 78, 26), (-66, 48, 30), (-82, -14, 34)], 30)
        fringe = [Group(f"{i}_fs", y=9, children=[Path(f"{i}_fsp", d=c.children[0].d, fill=dark)]) for c in over if c.id.endswith("_hairf")]        # the hair throws a hard shadow on the forehead
        mass: list[Element] = [*ear(-1), *ear(1), self._cut("skull", skull, self.skin, *fringe)]
        if "beard" in self.extras:
            mass.append(self._p("beard", curve([(-78, 0, "corner"), (-70, 50), (-34, 92, "corner"), (0, 98), (34, 92, "corner"), (70, 50), (78, 0, "corner"), (58, 32), (24, 34), (0, 38), (-24, 34), (-58, 32)]), self.hair_color))
        hat: list[Element] = []
        if "beret" in self.extras:
            d = curve([(-84, -58, "corner"), (-74, -104), (-6, -134), (70, -124), (106, -78), (92, -52, "corner"), (10, -72)])
            hat = [self._cut("beret", d, a, self._p("beret_s", place(d, -14, -16) + "M-400 -400H400V400H-400Z", colour.shadow(a, 0.5), rule="evenodd")), self._p("beret_p", soft([(-4, -148), (14, -150), (20, -132), (6, -124), (-8, -132)], 6), colour.light(a, 0.7))]
        elif "beanie" in self.extras:
            hat = [self._p("beanie", curve([(-82, -48, "corner"), (-76, -106), (-14, -140), (52, -130), (84, -84), (84, -48, "corner")]), a), self._p("beanie_b", soft([(-90, -70), (90, -70), (92, -40), (-92, -40)], 9), colour.shadow(a, 0.45))]
        if "headphones" in self.extras:
            hat += [self._p("hb", tube([(-92, 0), (-80, -86), (0, -124), (80, -86), (92, 0)], (11, 14, 11)), colour.shadow(a, 0.8)), *[self._p(f"hp{s + 1}", place(soft([(-14, -28), (14, -26), (15, 28), (-13, 30)], 9), s * 90, 12), a) for s in (-1, 1)]]
        k = self.head_size
        inner = [Group(f"{i}_mass", children=mass, finish=self._brush(1)), Group(f"{i}_feat", children=[self._face(duration)], finish=self._brush(2, 0.32))]
        if over or hat:
            inner.append(Group(f"{i}_top", children=[*over, *hat], finish=self._brush(3)))
        make = lambda name, kids: Group(name, y=-HIPS - 24, rotation=tilt, scale_x=k, scale_y=k, children=[Group(f"{name}_c", y=-74, children=kids)])
        return make(i, inner), make(f"{i}_back", [Group(f"{i}_bk", children=behind, finish=self._brush(4))]) if behind else None

    # -- body -------------------------------------------------------------------
    def _torso(self) -> list[Element]:
        """Around the waist line (0, 0), upwards. One side is straighter than the other."""
        b, c, q = self.build, self.top_color, "corner"
        dark, line = colour.shadow(c, 0.34), colour.shadow(c, 0.62)
        h = -HIPS
        w = lambda pts: curve([(p[0] * b, *p[1:]) for p in pts])
        d = {"shirt": w([(-22, h - 6, q), (-58, h + 14, q), (-50, -90), (-40, 6, q), (42, 6, q), (46, -92), (58, h + 14, q), (22, h - 6, q)]),
             "tee": w([(-24, h - 4, q), (-58, h + 14, q), (-50, -90), (-50, 24, q), (48, 26, q), (46, -92), (58, h + 14, q), (24, h - 4, q)]),
             "sweater": w([(-26, h - 6, q), (-62, h + 16, q), (-60, -80), (-60, 20, q), (56, 24, q), (58, -84), (62, h + 16, q), (26, h - 6, q)]),
             "hoodie": w([(-28, h - 4, q), (-64, h + 18, q), (-64, -80), (-66, 26, q), (60, 32, q), (60, -84), (64, h + 18, q), (28, h - 4, q)]),
             "jacket": w([(-26, h - 6, q), (-64, h + 14, q), (-52, -80), (-56, 24, q), (52, 28, q), (48, -80), (64, h + 14, q), (26, h - 6, q)]),
             "coat": w([(-26, h - 6, q), (-64, h + 14, q), (-52, -70), (-84, 128, q), (78, 134, q), (48, -72), (64, h + 14, q), (26, h - 6, q)]),
             "dress": w([(-24, h - 4, q), (-56, h + 16, q), (-42, -54), (-96, 112, q), (92, 118, q), (40, -56), (56, h + 16, q), (24, h - 4, q)])}[self.top]
        low = {"coat": 134, "dress": 118}.get(self.top, 30)
        inside: list[Element] = [self._p("t_side", curve([(26 * b, h + 40, q), (120, h, q), (120, low + 20, q), (30 * b, low + 20, q), (22 * b, -40)]), dark)]
        stroke = lambda name, pts, width=4.5: self._p(name, tube(pts, (width, width, width * 0.6)), line)
        over: list[Element] = []
        neck = self.skin
        if self.top in ("shirt", "coat", "jacket"):
            x = 4 if self.top == "shirt" else 14
            inside.append(stroke("t_front", [(x, h + 24), (x + 3, -80), (x + 1, low)]))
            inside += [self._p(f"t_b{k}", soft([(-5, -4), (5, -5), (5, 4), (-4, 5)], 2.5), self.accent if self.top != "shirt" else line, x=x - (0 if self.top == "shirt" else 14), y=h + 52 + 36 * k) for k in range(4 if self.top != "coat" else 6)]
            if self.top == "jacket":                                           # a stiff collar that stands
                over = [self._p("collar", soft([(-34, h - 26), (-4, h + 22), (-10, h + 34), (-46, h + 14)], 3), colour.light(c, 0.1)), self._p("collar2", soft([(34, h - 26), (4, h + 22), (12, h + 36), (46, h + 14)], 3), dark)]
            else:
                lap = soft([(-26, h - 18), (0, h + 20), (-26, h + 46), (-52, h + 10)], 4)
                over = [self._p("collar", lap, colour.light(c, 0.2)), self._p("collar2", mirror(lap), dark)]
        elif self.top == "hoodie":
            inside += [self._p("t_pocket", soft([(-38, -52), (34, -50), (48, 2), (-52, -2)], 9), dark)]
            over = [self._p("hood", curve([(-52, h + 8, q), (-36, h - 24), (0, h + 2), (36, h - 24), (52, h + 8, q), (24, h + 32), (0, h + 44, q), (-24, h + 32)]), dark), stroke("cord1", [(-12, h + 36), (-15, h + 62), (-12, h + 84)]), stroke("cord2", [(12, h + 36), (14, h + 58), (12, h + 76)])]
        elif self.top == "sweater":
            zig = lambda y, k: self._p(f"t_z{k}", "".join(place(soft([(-9, 0), (0, -9), (9, 0), (0, 9)], 2), x, y) for x in range(-70, 71, 24)), line)
            inside += [zig(-112, 0), zig(-62, 1), Rect(f"{self.id}_t_h", y=20, w=260, h=26, fill=dark)]
            over = [self._p("collar", soft([(-28, h - 20), (28, h - 20), (32, h + 6), (0, h + 18), (-32, h + 6)], 6), dark)]
        else:
            over = [self._p("scoop", curve([(-24, h - 10, q), (0, h + 20), (24, h - 10, q)]), neck)]
        if self.top == "dress":
            inside += [stroke("t_f1", [(-14, -40), (-26, 30), (-44, 116)]), stroke("t_f2", [(12, -40), (20, 30), (34, 116)]), self._p("t_belt", soft([(-90, -64), (90, -62), (90, -46), (-90, -48)], 2), self.accent)]
        nk = self._cut("neck", soft([(-13, h - 44), (13, h - 44), (18, h + 26), (0, h + 40), (-18, h + 26)], 5), neck, Rect(f"{self.id}_nsh", y=h - 24, w=90, h=34, fill=colour.shadow(self.skin, 0.46)))
        out: list[Element] = []
        if self.top in ("shirt", "coat"):
            out = [self._cut("torso", d, c, *inside), nk, *over]
        elif self.top in ("jacket", "sweater"):
            out = [nk, self._cut("torso", d, c, *inside), *over]
        else:
            out = [self._cut("torso", d, c, *inside), *(over[:1] if self.top != "hoodie" else []), nk, *(over if self.top == "hoodie" else [])]
        if "belt" in self.extras and self.top != "coat":
            out += [self._p("belt", soft([(-44 * b, -6), (46 * b, -4), (46 * b, 12), (-44 * b, 10)], 2), self.accent), self._p("buckle", "M-8 -9H12V14H-8ZM-2 -2H6V8H-2Z", colour.light(self.accent, 0.6), rule="evenodd")]
        if "scarf" in self.extras:
            a = self.accent
            out += [self._p("sc2", soft([(8, h + 6), (40, h + 4), (46, h + 98), (32, h + 92), (24, h + 102), (12, h + 94)], 3), colour.shadow(a, 0.4)), self._p("sc1", soft([(-46, h - 16), (-10, h - 28), (44, h - 20), (50, h + 8), (6, h + 24), (-44, h + 14)], 12), a)]
        if "backpack" in self.extras:
            strap = lambda s: soft([(s * 30, h - 2), (s * 44, h + 4), (s * 42, h + 96), (s * 54, h + 120), (s * 44, h + 124), (s * 31, h + 98)], 3)
            out += [self._p("st1", strap(-1), self.accent), self._p("st2", strap(1), colour.shadow(self.accent, 0.4))]
        return out

    def _leg(self, s: int, foot: float, turnout: float) -> Group:
        b, q, c, k = self.build, "corner", self.bottom_color, 330 * self.legs
        i, dress = f"{self.id}_leg{s + 1}", self.top == "dress"
        kind = "skirt" if dress else self.bottom
        bare = kind in ("skirt", "shorts")
        hip = s * 20 * b
        mid, x = (hip + foot) / 2 + s * 2, foot
        limb = lambda wide, knee, end, top=0.0: curve([(hip - s * wide * 0.62, top, q), (mid - s * knee * 0.5, k * 0.46), (x - s * end * 0.5, k - 16, q), (x + s * end * 0.5, k - 16, q), (mid + s * knee * 0.58, k * 0.42), (hip + s * wide * 0.62, top, q)])
        els: list[Element] = []
        shade = lambda color, name: self._p(name, curve([(x + s * 4 - 9, k, q), (mid + 6, k * 0.46), (hip + 4, 0, q), (hip + 200, 0, q), (x + 200, k, q)]), colour.shadow(color, 0.32))
        if bare:
            els.append(self._cut(f"skin{s + 1}", limb(38 * b, 31 * b, 17), self.skin, shade(self.skin, f"sks{s + 1}"), Rect(f"{i}_hem", y=112 if kind == "shorts" else 118 if dress else 158, w=400, h=22 if kind == "shorts" else 40, fill=colour.shadow(self.skin, 0.5))))
        if kind == "trousers":
            els.append(self._cut(f"cloth{s + 1}", limb(46 * b, 34 * b, 26), c, shade(c, f"cls{s + 1}")))
        elif kind == "wide":
            y = k * 0.86
            d = curve([(hip - s * 26 * b, 0, q), (mid - s * 24 * b, k * 0.5), (x - s * 30 * b, y, q), (x + s * 38 * b, y - 5, q), (mid + s * 30 * b, k * 0.42), (hip + s * 28 * b, 0, q)])
            els += [self._p(f"ankle{s + 1}", tube([(x, y - 10), (x, k - 12)], (19, 16), "flat"), colour.shadow(self.skin, 0.3)), self._cut(f"cloth{s + 1}", d, c, shade(c, f"cls{s + 1}"))]
        elif kind == "shorts":
            els.append(self._cut(f"cloth{s + 1}", curve([(hip - s * 27 * b, 0, q), (mid - s * 25 * b, 104, q), (mid + s * 33 * b, 100, q), (hip + s * 28 * b, 0, q)]), c, shade(c, f"cls{s + 1}")))
        sc, dk, y = self.shoe_color, colour.shadow(self.shoe_color, 0.5), k
        if self.shoes == "flats":
            foot_d = curve([(-9, -20, q), (8, -20, q), (15, -8), (44, 7), (47, 13, q), (14, 9), (-9, 2, q)])
            shoe = [self._p(f"foot{s + 1}", place(foot_d, x, y - 4, sx=s, sy=1, rotation=0), self.skin if bare else dk), self._p(f"shoe{s + 1}", place(curve([(-10, -10, q), (4, -3), (16, -7), (46, 7), (50, 14, q), (14, 11), (-10, 4, q)]), x, y - 4, sx=s, sy=1), sc)]
        elif self.shoes == "boots":
            shoe = [self._p(f"boot{s + 1}", place(soft([(-17, -66), (18, -64), (19, -24), (42, -8), (44, 8), (-19, 8)], 6), x, y - 6, sx=s, sy=1), sc), self._p(f"sole{s + 1}", place(soft([(-20, 3), (46, 3), (47, 13), (-20, 13)], 3), x, y - 6, sx=s, sy=1), dk),
                    *[self._p(f"lace{s + 1}{n}", place(tube([(2, -54 + 13 * n), (19, -50 + 13 * n)], (4, 4)), x, y - 6, sx=s, sy=1), self.accent) for n in range(3)]]
        else:
            shoe = [self._p(f"shoe{s + 1}", place(soft([(-15, -28), (12, -28), (22, -14), (44, -4), (46, 8), (-16, 8)], 8), x, y - 6, sx=s, sy=1), sc), self._p(f"sole{s + 1}", place(soft([(-17, 3), (47, 3), (47, 12), (-17, 12)], 4), x, y - 6, sx=s, sy=1), colour.light(self.accent, 0.4))]
        els += [Group(f"{i}_shoe", x=x, y=y, rotation=s * turnout, children=[Group(f"{i}_shoe_in", x=-x, y=-y, children=shoe)])]
        return Group(i, children=els, finish=self._brush(10 + s))

    def _arm(self, s: int, ks: list[tuple[float, tuple]]) -> Group:
        n, q = (0 if s < 0 else 1), "corner"
        i, c, b = f"{self.id}_arm{n}", self.top_color, (1 + self.build) / 2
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
            palm.add(Group(f"{i}_h_{h}", opacity=_switch(hands, h), children=[hand(f"{i}_hh_{h}", shape, self.skin, 0.52, thumb=(s if up else -s))]))
        if self.held is not None and s > 0:
            palm.children.insert(0, Group(f"{i}_held", y=20, children=[self.held]))
        dark = colour.shadow(c, 0.34)
        end = FOREARM
        wide = 40 if loose else 28
        bone = curve([(-13 * b, -8), (12 * b, -10), (13 * b, 14), (8, end - 2, q), (-8, end - 2, q), (-14 * b, 22)])
        cloth = curve([(-15 * b, -10), (14 * b, -12), (16 * b, 18), (wide / 2, end - 6, q), (-wide / 2, end - 2, q), (-17 * b, 26)])
        fore = Group(f"{i}_fore", y=ARM, rotation=turn(1), children=[palm, self._cut(f"arm{n}_f", cloth, c, self._p(f"arm{n}_fs", soft([(3, -30), (60, -30), (60, end + 20), (4, end + 20)], 2), dark)) if long else self._cut(f"arm{n}_f", bone, self.skin)])
        if long:
            upper = self._cut(f"arm{n}_u", curve([(-17 * b, -8), (2, -20), (19 * b, -8), (18 * b, 50), (14 * b, ARM + 8), (0, ARM + 14), (-15 * b, ARM + 6), (-18 * b, 44)]), c, self._p(f"arm{n}_us", soft([(5, -40), (60, -40), (60, ARM + 30), (3, ARM + 30)], 2), dark))
        else:                                                                  # a stiff short sleeve that opens like a bell
            sleeve = curve([(-16 * b, -10), (2, -20), (19 * b, -8), (31 * b, 60, q), (-30 * b, 66, q)])
            upper = Group(f"{i}_sl", children=[self._p(f"arm{n}_sk", curve([(-13, 0), (12, 0), (13, 60), (11, ARM + 4), (0, ARM + 11), (-12, ARM + 4), (-14, 56)]), self.skin), self._p(f"arm{n}_sh", soft([(-14, 50), (15, 50), (15, 78), (-14, 70)], 2), colour.shadow(self.skin, 0.42)),
                                               self._cut(f"arm{n}_u", sleeve, c, self._p(f"arm{n}_us", soft([(6, -40), (60, -40), (60, 90), (12, 90)], 2), dark))])
        folded = any(g[n][1] < -90 for _, g in ks)
        return Group(i, x=s * 50 * self.build, y=-HIPS + 24, rotation=turn(0), children=[upper, fore] if folded else [fore, upper], finish=self._brush(20 + s))

    def element(self, duration: float) -> Group:
        """The finished figure, in local time of the scene."""
        i, k = self.id, 330 * self.legs
        ks = sorted(self.gestures or [(0.0, GESTURES["rest"])], key=lambda r: r[0])
        ks = ks if ks[0][0] <= 0 else [(0.0, GESTURES["rest"]), *ks]
        # weight on one leg: the hip goes to that side, the chest leans back over it and the head answers
        left, right, lean, shift = {"easy": (-20, 58, -3.0, -5), "still": (-22, 22, 0.0, 0), "wide": (-66, 66, 0.0, 0)}[self.stance]
        rows = self._rows()
        tilt = _sum(-lean * 0.8, self._track(rows, "tilt", 0.0), loop((0, 0.0), (1.8, 1.1, "sine_in_out"), (3.6, 0.0, "sine_in_out")))
        head, behind = self._head2(duration, tilt)
        breath = loop((0, 1.0), (1.6, 1.01, "sine_in_out"), (3.2, 1.0, "sine_in_out"))
        up = Group(f"{i}_up", x=shift, rotation=lean, scale_y=breath)
        if "backpack" in self.extras:
            up.add(Group(f"{i}_bagg", finish=self._brush(5), children=[self._p("bag", soft([(-72, -HIPS + 40), (66, -HIPS + 34), (92, -40), (80, 14), (-78, 10)], 18), colour.shadow(self.accent, 0.6))]))
        up.add(*([behind] if behind else []), Group(f"{i}_chest", children=self._torso(), finish=self._brush(6)), head, self._arm(-1, ks), self._arm(1, ks))
        els: list[Element] = [self._leg(1, right, 14 if self.stance == "easy" else 6), self._leg(-1, left, 6)]
        if self.bottom == "skirt" and self.top != "dress":
            b, c, q = self.build, self.bottom_color, "corner"
            els.append(Group(f"{i}_skirt", finish=self._brush(7), children=[self._cut("skirt_c", curve([(-42 * b, -10, q), (-56 * b, 60), (-68 * b, 160, q), (64 * b, 166, q), (54 * b, 60), (42 * b, -10, q)]), c, self._p("skirt_s", curve([(16, -20, q), (28, 70), (30, 180, q), (120, 180, q), (120, -20, q)]), colour.shadow(c, 0.32)))]))
        elif self.top not in ("dress", "coat"):
            els.append(self._p("hip", soft([(-41 * self.build, -12), (42 * self.build, -12), (47 * self.build, 26), (0, 40), (-46 * self.build, 26)], 8), self.bottom_color))
        floor = contact(f"{i}_floor", 190 * self.build, x=(left + right) / 2, y=2, opacity=0.24)
        return Group(i, x=self.x, y=self.y, children=[floor, Group(f"{i}_body", y=-k, children=[*els, up])]).scale(self.size)
