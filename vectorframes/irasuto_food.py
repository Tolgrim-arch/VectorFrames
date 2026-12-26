"""Food for the style vector-irasutoya, and the act of eating it: the hand that takes the chopsticks, the noodles that go up, the mouth that opens, sucks and chews.

    ana = Irasuto("ana", hair="bob", top="sweater").eat(ramen("bowl")).fit(720, 720)
    composition = illustration(ana, width=720, height=720, background="#fdf3dd", duration=3.2)          # one bite, and the loop closes

Dishes (`id`, width in px at size 1): ramen (noodles; other colours make udon, soba or spaghetti), rice, soup. They stand on the floor of (x, y), so they serve in any scene.
What is eaten with the hand, onigiri and burger, or any other thing: eat(burger("b")). `Irasuto.eat` has the options.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from itertools import pairwise
from typing import Any

from vectorframes import colour
from vectorframes.anchor import spot
from vectorframes.drawing import curve, soft
from vectorframes.elements import Element, Ellipse, Group, Outline, Path, Rect
from vectorframes.faces import _Cycle
from vectorframes.gait import Fn, ease
from vectorframes.irasuto import FEELINGS3, FORE, GRIPS, HAND, OUT, PAIRS, SHOULDER, UPPER, _bend, _kind
from vectorframes.irasuto_props import _Kit

Q = "corner"
NOODLE, BROTH, RICE, WOOD = "#f7dc8f", "#e0a04c", "#fffdf6", "#c89058"
DEEP = 0.3                                                                      # half the height of a rim seen from above, against half its width
SLEEVE = 22                                                                     # half the width of a sleeve, and some air
BASE = -6.0                                                                    # where a dish stands, from the waist


# ----------------------------------------------------------------------------- the dishes
def _dish(id: str, w: float, color: str, inside: Callable[[_Kit], None], *, tall: float = 44, tool: str, food: str, band: str = "", **kw: Any) -> Group:
    """A bowl in two halves, what is behind the food and what is in front of it. `inside` draws over the liquid, around the middle of the rim."""
    back, front = _Kit(f"{id}_back", w), _Kit(f"{id}_front", w)
    dark = colour.shadow(color, 0.55, warm=True)
    ry = 50 * DEEP
    back.dot(0, -tall, 50, dark, ry)
    inside(back)
    # the wall, from the near half of the rim to the foot
    front.fill(soft([(-19, -7), (19, -7), (17, 0), (-17, 0)], 1.5), dark)
    wall = f"M-50 {-tall}A50 {ry} 0 0 0 50 {-tall}C49 {-tall * 0.42:.1f} 34 -5 18 -4H-18C-34 -5 -49 {-tall * 0.42:.1f} -50 {-tall}Z"
    front.fill(wall, color)
    if band:
        at = lambda y, r: f"M{-r} {y}Q0 {y + 2 * ry * r / 50 * 0.93:.1f} {r} {y}"
        front.line(at(-tall * 0.8, 47.6), band, 4)
    front.line(f"M-49 {-tall}A49 {ry} 0 0 0 49 {-tall}", colour.light(color, 0.55), 3.2)
    g = Group(id, children=[back.done(), front.done()], **kw)
    g.meal = {"tool": tool, "food": food, "rim": -tall * w / 100, "w": w}
    return g


def ramen(id: str, w: float = 190, color: str = "#d9483f", *, broth: str = BROTH, noodles: str = NOODLE, toppings: bool = True, **kw: Any) -> Group:
    """Noodles with egg, naruto, pork, nori and spring onion. toppings=False: only noodles."""

    def inside(k: _Kit) -> None:
        y = -44
        k.dot(0, y + 1, 45, broth, 12.4).dot(0, y + 1.5, 41, colour.light(broth, 0.25), 10.6)
        k.line(f"M-34 {y + 3}C-26 {y - 5} -20 {y + 8} -10 {y + 1}S6 {y - 4} 12 {y + 5}S28 {y + 8} 34 {y}M-26 {y + 8}C-16 {y + 2} -8 {y + 12} 4 {y + 8}S20 {y + 4} 26 {y + 8}M-30 {y - 3}C-20 {y - 8} -10 {y} 0 {y - 4}S18 {y - 8} 30 {y - 4}", colour.shadow(noodles, 0.35, warm=True), 4.4)
        k.line(f"M-34 {y + 3}C-26 {y - 5} -20 {y + 8} -10 {y + 1}S6 {y - 4} 12 {y + 5}S28 {y + 8} 34 {y}M-26 {y + 8}C-16 {y + 2} -8 {y + 12} 4 {y + 8}S20 {y + 4} 26 {y + 8}M-30 {y - 3}C-20 {y - 8} -10 {y} 0 {y - 4}S18 {y - 8} 30 {y - 4}", noodles, 3)
        if toppings:
            k.fill(soft([(-24, y - 27), (-5, y - 29), (-3, y - 2), (-21, y + 1)], 1.5), "#2f4a3c").line(f"M-18 {y - 24}L-16 {y - 4}M-11 {y - 25}L-9 {y - 5}", "#456553", 1.6)
            k.dot(-23, y + 1, 11, "#fffaf0", 7).dot(-23, y + 1, 6, "#f5a63a", 4)
            k.dot(27, y - 1, 13, "#d98a72", 7.4).dot(27, y - 1.6, 10, "#efb39d", 5.2).line(f"M20 {y - 2}Q27 {y - 6} 34 {y - 1}", "#d98a72", 1.8)
            k.dot(5, y - 5, 9, "#fffdf8", 6).line(f"M2 {y - 5}C2 {y - 9} 9 {y - 9} 9 {y - 5}C9 {y - 2} 4 {y - 2} 5 {y - 5}", "#ec7f97", 1.8)
            for x, dy in ((-6, 4), (14, 6), (-10, -8), (18, -8)):
                k.dot(x, y + dy, 2.4, "#79b356", 1.7)

    return _know(_dish(id, w, color, inside, tool="chopsticks", food="noodles", band="#fbe3b0", **kw), noodles)


def _know(g: Group, color: str) -> Group:
    g.meal["color"] = color
    return g


def rice(id: str, w: float = 150, color: str = "#5f94c4", **kw: Any) -> Group:
    """White rice in a mound."""

    def inside(k: _Kit) -> None:
        k.fill(curve([(-45, -43, Q), (-36, -60), (-14, -70), (12, -71), (35, -61), (45, -43, Q), (0, -32)]), RICE, True)
        k.line("M-22 -58l5 -2M-6 -64l5 1M12 -62l5 2M24 -54l4 3M-30 -48l5 -1M-10 -52l5 2M6 -50l5 -2M-2 -42l5 1M18 -45l5 -1", "#cfc8b8", 1.8)

    return _know(_dish(id, w, color, inside, tall=46, tool="chopsticks", food="bite", **kw), RICE)


def soup(id: str, w: float = 180, color: str = "#f0b95a", *, broth: str = "#e8743c", **kw: Any) -> Group:
    """Any soup, stew or cereal, by its colour."""

    def inside(k: _Kit) -> None:
        k.dot(0, -39, 45, broth, 12.4).dot(-6, -38, 34, colour.light(broth, 0.3), 8)
        for x, y, c in ((-20, -40, "#8fbf62"), (12, -35, "#f7cf6a"), (24, -42, "#8fbf62"), (-4, -45, "#f7cf6a"), (-10, -33, "#fff0d2")):
            k.dot(x, y, 4, c, 2.8)

    return _know(_dish(id, w, color, inside, tall=40, tool="spoon", food="bite", **kw), broth)


def _bitten_at(g: Group, u: float, v: float) -> Group:
    g.bite = (u, v)
    return g


def onigiri(id: str, w: float = 100, *, filling: str = "#e8606a", **kw: Any) -> Group:
    """A ball of rice with its nori, around its middle."""
    k = _Kit(id, w, **kw).fill(soft([(0, -52), (54, 42), (-54, 42)], 22), RICE, True)
    k.line("M-8 -28l5 2M10 -20l4 3M-20 -4l5 -1M20 2l5 1M-6 -10l5 1", "#cfc8b8", 2).fill(soft([(-20, 8), (20, 8), (22, 43), (-22, 43)], 2), "#2f4a3c").dot(0, -14, 5, filling)
    return _bitten_at(k.done("card"), 0.45, 0.06)


def burger(id: str, w: float = 120, **kw: Any) -> Group:
    """Around its middle."""
    k = _Kit(id, w, **kw).fill(soft([(-46, 16), (46, 16), (42, 38), (-42, 38)], 9), "#e0a052").fill(soft([(-49, 4), (49, 4), (47, 19), (-47, 19)], 7), "#8a4b30")
    k.fill("M-50 2H50L40 8L30 3L16 11L4 3L-12 10L-24 3L-38 9Z", "#f9c846").fill(curve([(-52, -3), (-38, -9), (-20, -4), (0, -9), (20, -4), (38, -9), (52, -3), (38, 5), (18, 1), (0, 5), (-20, 1), (-38, 5)]), "#8fbf62")
    k.fill(curve([(-48, -6, Q), (-46, -26), (-24, -42), (24, -42), (46, -26), (48, -6, Q)]), "#e9ab5c")
    for x, y in ((-22, -28), (-4, -34), (14, -29), (28, -22), (-34, -18), (2, -22)):
        k.dot(x, y, 2.8, "#fff0cf", 1.9)
    return _bitten_at(k.done("wrap", by=(0.93, 0.55)), 0.07, 0.42)


# ----------------------------------------------------------------------------- what they are eaten with: the tip looks to the left, and (0, 0) is where the hand takes it
def chopsticks(id: str, w: float = 160, color: str = "#a5552f", **kw: Any) -> Group:
    """They lie flat; turn them with rotation=."""
    far = _Kit(id, w, **kw)
    stick = lambda a, b: f"M-62 {a - 1.6:.1f}L38 {b - 2.7:.1f}V{b + 2.7:.1f}L-62 {a + 1.6:.1f}Z"
    far.fill(stick(-1.2, -4.2), colour.shadow(color, 0.4, warm=True)).fill(stick(1.6, 3.2), color)
    return _tool(far.done(), w, "pinch")


def spoon(id: str, w: float = 140, color: str = "#aab4bd", **kw: Any) -> Group:
    k = _Kit(id, w, **kw).fill("M-40 -2.500L36 -3.500Q40 0 36 3.500L-40 2.500Z", color).fill(curve([(-66, -3), (-52, -7), (-38, -3), (-40, 6), (-52, 10), (-63, 6)]), color).dot(-52, -3.4, 13, colour.shadow(color, 0.4), 3.2)
    return _tool(k.done(), w, "pinch", 0.54)


def _tool(g: Group, w: float, grip: str, tip: float = 0.62) -> Group:
    b = g._outer_box()
    g.held = {"grip": grip, "by": (-b[0] / (b[2] - b[0]), -b[1] / (b[3] - b[1])), "mirror": True}
    g.tip = tip * w
    return g


TOOLS: dict[str, Callable[..., Group]] = {"chopsticks": chopsticks, "spoon": spoon}


# ----------------------------------------------------------------------------- the act
def _smooth(a: float, b: float, u: float) -> float:
    return ease((u - a) / (b - a))


def _away(point: tuple[float, float], arm: tuple[float, float], turn: float) -> tuple[float, float]:
    """Where the hand has to be for a point of what it holds to be there: `arm` goes from that point to the hand, and `turn` is what the thing has turned."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return point[0] + arm[0] * c - arm[1] * s, point[1] + arm[0] * s + arm[1] * c


class Meal:
    """One person who eats: a bite every `every` seconds. Everything depends on `u`, the part of the bite, from 0 to 1, and the end of a bite is its beginning."""

    UP, AT_MOUTH, DONE, DOWN = 0.10, 0.34, 0.64, 0.86

    def __init__(self, who: Any, food: Group, at: float, until: float | None, every: float, hand: str, table: Any, mood: str, steam: bool, wide: float = 3000) -> None:
        if every < 1.6:
            raise ValueError("a bite needs at least 1.6 s: every=3.2 is calm")
        self.who, self.food, self.at, self.until, self.every, self.mood, self.table, self.steam, self.wide = who, food, at, until, every, mood, table, steam, wide
        self.start = at + (0.6 if at > 0 else 0.0)                              # first the hand goes for the tool
        self.n = 0 if hand == "left" else 1
        self.s = 1 if self.n else -1
        self.dish = getattr(food, "meal", None)
        k = who.head_size
        self.mouth = (0.0, 8 + who.crown + (who.head_shape.eyes + who.mouth_y) * k)                 # with the head already bent
        self.cup = False
        if self.dish:
            tool = TOOLS[self.dish["tool"]](f"{who.id}_{self.dish['tool']}")
            soup = (12.0, BASE + self.dish["rim"] + 6)
            lows, high = ((-52, -58, -64, -70, -76), 14) if self.dish["tool"] == "chopsticks" else ((-40, -48, -56, -64), 6)
            ways, b = [(low, _away(soup, (tool.tip, 0), low)) for low in lows], _away((3.0, self.mouth[1] + 9), (tool.tip, 0), high)
            self.tool, grip, by = tool, tool.held["grip"], tool.held["by"]
        else:
            box = food._outer_box() or (0.0, 0.0, 1.0, 1.0)
            w, h = box[2] - box[0], box[3] - box[1]
            knows = getattr(food, "held", {})
            grip = knows.get("grip", "card" if w < 120 else "wrap")
            if grip in PAIRS:
                raise ValueError(f"{food.id!r} is taken with both hands: it cannot be eaten")
            self.cup = grip == "handle"
            near = (0.14, 0.03) if self.cup else getattr(food, "bite", (0.12, 0.2))          # the point that goes to the mouth
            self.tool = food if self.cup else bitten(food, near)               # it has been begun: so the bite does not come and go
            u, v = by = knows.get("by") or GRIPS[grip](w, h)
            high = -34.0 if self.cup else -8.0
            ways, b = [(0.0, (x, y)) for y in (-132.0, -142.0, -152.0, -162.0) for x in (48.0, 36.0, 60.0, 24.0, 72.0)], _away((0.0, self.mouth[1]), ((u - near[0]) * w, (v - near[1]) * h), high)
        wide = SHOULDER[0] * (who.broad - 1)                                   # the shoulders of a wide body are further out
        self.kind, self.wider, self.b = grip, wide, (b[0] - wide, b[1])
        low, a = self._elbows(ways)
        self.turn = float(high - low)
        who.hold(self.tool, grip, at, until, hand=hand, to=a, by=by, angle=low)
        held = who.holds[-1]
        held["meal"] = self
        self.mouthful()                                                        # after `hold`, which measures the tool alone
        held["flip"] = self.n == 0                                              # what goes to the mouth, and a handle, are on their side
        if held["arm"][2] != grip:                                              # a hand that measures what it takes
            self.kind = held["arm"][2]
            self._elbows(ways)
        self.low_arm, self.high_arm, self._arms = self._arm(0.0), self._arm(1.0), {}
        held["arm"] = self.low_arm
        when, arms = who.gestures[-1]
        who.gestures[-1] = (when, tuple(self.low_arm if k == self.n else g for k, g in enumerate(arms)))
        if self.dish or table is not None:                                      # the other hand holds the dish, or lies on the table
            rest = _bend(self.dish["w"] / 2 - 6 - wide, BASE - 40, "relaxed") if self.dish else _bend(84 - wide, BASE - 30, "relaxed")
            who.gestures.append((at, (rest, None) if self.n else (None, rest)))

    # -- the arm: the hand goes in a straight line between two points, and the elbow almost rests ------------------------
    def _path(self, w: float) -> tuple[float, float]:
        return self.a[0] + (self.b[0] - self.a[0]) * w, self.a[1] + (self.b[1] - self.a[1]) * w

    def _elbow(self, up: float, w: float) -> tuple[float, float]:
        r, long = math.radians(up), UPPER * self._upper(w)
        return SHOULDER[0] + long * math.sin(r), SHOULDER[1] + long * math.cos(r)

    def _upper(self, w: float) -> float:
        """How long the upper arm is seen: one that hangs comes towards us as the hand goes up."""
        return 1.0 if self.dish else 1 - 0.42 * w

    def _fore(self, up: float, w: float) -> tuple[float, float]:
        """Where the forearm points, in degrees, and how long it is seen, for an upper arm that is known."""
        (x, y), (ex, ey) = self._path(w), self._elbow(up, w)
        dx, dy = x - ex, y - ey
        return math.degrees(math.atan2(dx, dy)), (math.hypot(dx, dy) - HAND - OUT.get(_kind(self.kind), 8)) / FORE

    def _sunk(self, up: float, w: float) -> float:
        """How many px of the arm are over the opening or the wall of the dish. The near half of the dish is drawn over the arm: an elbow there looks dipped in the soup."""
        if not self.dish:
            return 0.0
        (x, y), (ex, ey), out, rx, rim = self._path(w), self._elbow(up, w), 0.0, self.dish["w"] / 2, BASE + self.dish["rim"]
        for k in range(9):                                                      # from the middle of the upper arm to the elbow, and on to the wrist
            q = k / 4 - 1
            px, py = (ex + (SHOULDER[0] - ex) * -q * 0.6, ey + (SHOULDER[1] - ey) * -q * 0.6) if q < 0 else (ex + (x - ex) * q * 0.7, ey + (y - ey) * q * 0.7)
            side = abs(px + self.wider) / (rx + SLEEVE)
            if side < 1:
                out = max(out, py - (rim - (rx * DEEP + SLEEVE) * math.sqrt(1 - side * side)))
        return out

    def _elbows(self, ways: list[tuple[float, tuple[float, float]]]) -> tuple[float, tuple[float, float]]:
        """The upper arm at the dish and at the mouth: outside the body and the dish, and so that the forearm neither vanishes nor goes round on the way.
        ways: how the tool can enter the dish, its angle and where the hand is then, the best first. It gives back the chosen one."""
        # over a dish the elbow is lifted, out to the side; with nothing in between it hangs low, beside the body
        rest: Callable[[float], float] = (lambda a: abs(a - 62) / 60) if self.dish else (lambda a: abs(a - 14) / 60 + max(0.0, a - 30) / 12)
        best, step = (math.inf,), 0.08 if self.dish else 0.01
        for n, (low, a) in enumerate(ways):
            self.a = (a[0] - self.wider, a[1])
            for p in range(2, 94, 4):
                if self._sunk(p, 0.0) * 0.15 > best[0]:
                    continue
                for q in range(2, 94, 4):
                    way = [self._fore(p + (q - p) * k / 6, k / 6) for k in range(7)]
                    turns = sum(abs((n[0] - m[0] + 180) % 360 - 180) for m, n in pairwise(way))
                    long = [v for _, v in way]
                    cost = 6 * max(0.0, 0.34 - min(long)) + 4 * max(0.0, max(long) - 1.25) + 0.5 * abs(long[0] - 0.86) + 0.5 * abs(long[-1] - 0.86) + turns / 110 + abs(p - q) / 60 + rest(p) + rest(q) + n * step
                    if cost < best[0]:
                        cost += 0.15 * max(self._sunk(p + (q - p) * k / 6, k / 6) for k in range(7))
                    if cost < best[0]:
                        best = cost, (float(p), float(q)), low, a
        _, self.ups, low, a = best
        self.a = (a[0] - self.wider, a[1])
        return low, a

    def _arm(self, w: float) -> tuple:
        up = self.ups[0] + (self.ups[1] - self.ups[0]) * w
        first = self._fore(self.ups[0], 0.0)[0]
        f, long = self._fore(up, w)
        return up, first + (f - first + 180) % 360 - 180, self.kind, self._upper(w), max(0.12, long)

    # -- the time -----------------------------------------------------------------
    def bites(self, end: float) -> list[float]:
        """When each bite begins, up to `end`."""
        last = end if self.until is None else min(end, self.until)
        n = 1 if self.until is None else 0                                      # the picture may end in the middle of one; the meal does not
        return [self.start + k * self.every for k in range(max(1, math.floor((last - self.start) / self.every + 1e-6) + (n if (last - self.start) / self.every % 1 > 1e-6 else 0)))]

    def phase(self, t: float) -> float:
        if t < self.start or self.until is not None and t >= self.start + math.floor(max(1.0, (self.until - self.start) / self.every + 1e-6)) * self.every:
            return 0.0
        return (t - self.start) / self.every % 1.0

    def up(self, t: float) -> float:
        """0 at the dish, 1 at the mouth."""
        u = self.phase(t)
        pull = 0.05 * math.sin((u - self.AT_MOUTH) / (self.DONE - self.AT_MOUTH) * 6 * math.pi) if self.dish and self.dish["food"] == "noodles" and self.AT_MOUTH < u < self.DONE - 0.06 else 0.0
        return _smooth(self.UP, self.AT_MOUTH, u) - _smooth(self.DONE, self.DOWN, u) + pull * 0.4

    def rows(self, end: float) -> list[tuple[float, dict]]:
        """The face of each moment."""
        after = {**FEELINGS3[self.mood], "mouth": "chew"}
        calm = {"mouth": "smile", "eyes": "dot", "look": (0, 0.9), "brow": -3}
        noodles = self.dish and self.dish["food"] == "noodles"
        out: list[tuple[float, dict]] = []
        for t in self.bites(end):
            shut = 0.60 if noodles else 0.43
            out += [(t, calm), (t + 0.2 * self.every, {"mouth": "gulp", "eyes": "dot", "look": (0, 0.6), "brow": -8, "blush": 0.1}),
                    *([(t + 0.36 * self.every, {"mouth": "slurp", "eyes": "closed", "brow": -5, "blush": 0.2})] if noodles or self.cup else []),
                    (t + shut * self.every, after), (t + 0.93 * self.every, calm)]
        return out

    # -- the drawing ----------------------------------------------------------------
    def arm(self, k: int, value: Callable[[tuple, int], float]) -> Fn:
        """What each joint of the arm adds to go from the dish to the mouth."""
        def at(t: float) -> float:
            w = round(self.up(t), 4)
            if w not in self._arms:
                self._arms[w] = self._arm(w)
            return value(self._arms[w], k) - value(self.low_arm, k)

        return Fn(at)

    def bow(self) -> Fn:
        return Fn(lambda t: 8 * self.up(t))

    def spin(self) -> Fn:
        return Fn(lambda t: self.s * self.turn * self.up(t))

    def furniture(self) -> list[Element]:
        """The table and the far half of the dish: they go before the arms."""
        i, out = f"{self.who.id}_meal", []
        if isinstance(self.table, str):
            c, w = self.table, self.wide
            out = [Rect(f"{i}_panel", y=12, w=w, h=1400, r=0, anchor="top_left", x=-w / 2, fill=colour.shadow(c, 0.55, warm=True)), Rect(f"{i}_edge", x=-w / 2, y=4, w=w, h=22, anchor="top_left", fill=c), Rect(f"{i}_top", x=-w / 2, y=-20, w=w, h=28, anchor="top_left", fill=colour.light(c, 0.35))]
        elif self.table is not None:
            box = self.table._outer_box()
            out = [Group(f"{i}_table", x=-(box[0] + box[2]) / 2, y=BASE - 4 - box[1], children=[self.table])]
        if self.dish:
            back, _ = self.food.children
            out += [Ellipse(f"{i}_shade", y=BASE + 1, rx=self.dish["w"] * 0.27, ry=7, fill="#5a3a3a", opacity=0.22), Group(f"{i}_back", y=BASE, children=[back])]
        return out

    def over(self, arms: Group, body: Group) -> list[Element]:
        """What goes over the arms: the food on its way and the near half of the dish."""
        if not self.dish:
            return []
        i, _front = f"{self.who.id}_meal", self.food.children[1]
        out: list[Element] = []
        if self.dish["food"] == "noodles":
            out += self._noodles(i, spot(arms, self.tool.id, -self.tool.tip + 5, 0), spot(body, f"{self.who.id}_face", 0, self.who.mouth_y))
        out.append(Group(f"{i}_front", y=BASE, children=[_front]))
        if self.steam:
            rim, p = BASE + self.dish["rim"], self.every / 2
            for k, x in enumerate((-46, 8, 52)):
                out.append(Path(f"{i}_steam{k}", d="M0 0C-12 -14 12 -24 0 -40S-10 -62 2 -74", fill=None, stroke="#ffffff", stroke_width=7, x=x, y=_Cycle(p, k / 3, lambda u: rim - 6 - 46 * u), opacity=_Cycle(p, k / 3, lambda u: 0.62 * math.sin(math.pi * u) ** 1.5)))
        return out

    def mouthful(self) -> None:
        """A bite of rice or a spoonful, on the tip of the tool."""
        if not self.dish or self.dish["food"] != "bite":
            return
        c, r, t = self.dish["color"], f"{self.tool.id}_bite", -self.tool.tip
        k = _Kit(r, 100)
        if self.dish["tool"] == "spoon":
            k.dot(0, -4, 17, c, 5)
            x, y = t + 3, -1
        else:
            k.fill(curve([(-19, 2), (-13, -13), (2, -17), (16, -9), (18, 4), (4, 12), (-12, 11)]), c, True)
            x, y = t + 6, -2
        seen = Fn(lambda t: 1.0 if 0.08 < self.phase(t) < 0.42 else 0.0)
        self.tool.add(Group(f"{r}_g", x=x, y=y, opacity=seen, children=[k.done()]))

    def _noodles(self, i: str, tip: Callable[[float], tuple[float, float]], mouth: Callable[[float], tuple[float, float]]) -> list[Element]:
        low, c = BASE + self.dish["rim"] + 9, self.dish["color"]
        line = colour.shadow(c, 0.6, warm=True)

        def strand(k: int) -> Outline:
            side = (k - 1.5) * 6.5

            def at(t: float) -> str:
                u, (x, y), (mx, my) = self.phase(t), tip(t), mouth(t)
                into = _smooth(self.AT_MOUTH - 0.03, self.AT_MOUTH + 0.04, u)
                gone = max(0.0, min(1.0, (u - 0.37 - 0.012 * k) / 0.21)) ** 1.6     # the ends come out of the soup and go up
                x0, y0 = x + side + (mx + side * 0.45 - x - side) * into, y - 5 + (my + 1 - y + 5) * into
                xe, ye = 12 + side * 1.7, low + 3 * math.cos(k * 2.1)
                xe, ye = xe + (x0 - xe) * gone + 9 * math.sin(u * 60 + k) * gone * (1 - gone) * 2, ye + (y0 - ye) * gone
                h, sway = ye - y0, 5 * math.sin(u * 34 + k * 1.3) * min(1.0, abs(ye - y0) / 90)
                return f"M{x0:.1f} {y0:.1f}C{x0 + sway + side * 0.2:.1f} {y0 + h * 0.34:.1f} {xe - sway:.1f} {y0 + h * 0.62:.1f} {xe:.1f} {ye:.1f}"

            return Outline(at)

        seen = Fn(lambda t: 1.0 if 0.115 < self.phase(t) < 0.6 else 0.0)
        shapes = [strand(k) for k in range(4)]
        return [Group(f"{i}_noodles", opacity=seen, children=[e for k, d in enumerate(shapes) for e in (Path(f"{i}_n{k}b", d=d, fill=None, stroke=line, stroke_width=9), Path(f"{i}_n{k}", d=d, fill=None, stroke=c, stroke_width=6))])]


def bitten(food: Group, by: tuple[float, float] = (0.12, 0.2)) -> Group:
    """The same food with a bite taken out around `by`: (0, 0) is the top left corner of its box, (1, 1) the other one."""
    b = food._outer_box()
    w, h = b[2] - b[0], b[3] - b[1]
    r, x, y = 0.13 * w, b[0] + by[0] * w, b[1] + by[1] * h
    marks = [Ellipse(f"{food.id}_bite{k}", x=x + dx * r, y=y + dy * r, rx=r) for k, (dx, dy) in enumerate(((0.0, 0.0), (0.9, -0.5), (0.75, 0.75), (-0.75, 0.75), (-0.9, -0.5)))]
    g = Group(f"{food.id}_eaten", children=[food], hole=Group(f"{food.id}_marks", children=marks))
    g.held = getattr(food, "held", {})
    return g


__all__ = ["Meal", "bitten", "burger", "chopsticks", "onigiri", "ramen", "rice", "soup", "spoon"]
