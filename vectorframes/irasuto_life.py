"""What makes a person of `irasuto.py` alive between one pose and the next. Nobody asks for it: every person has it.

    impulse     before a gesture the body and the arms go a little the other way (`before`, in `Acting` and in the arms)
    drag        hair, skirts, coats, ties, earrings, tails and arms that hang arrive after the body, pass their place and settle (`Dangle`)
    sight       the eyes go first, the head after them, and both to what is being told (`Sight`)

    Irasuto("ana", life=0.5)                               # half of it; 0: stiff, as a paper figure

What hangs is a point tied to the body by a spring, in the air: it is late when they start, passes when they stop, stays behind while they run and flies up when they fall.
The drawing between its root and that point is bent with `deform.Deform`, and only a few different outlines are stored: a skirt at rest costs one.
"""

from __future__ import annotations

import copy
import math
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from vectorframes.animation import Anim, Fn
from vectorframes.deform import ID, Deform, Map, Warp, matrix_at
from vectorframes.elements import Element, Extent, Group, Outline, Path, Rect
from vectorframes.gait import ease

if TYPE_CHECKING:
    from vectorframes.irasuto import Irasuto

Drive = Callable[[float], tuple[float, float, float]]                          # where the root is at a second, in px of the figure, and how much it is turned, in degrees
RATE = 60                                                                      # times per second that the body is looked at


# ----------------------------------------------------------------------------- before a gesture
WIND = 0.2                                                                     # seconds that the impulse takes; it ends when the gesture begins, so `at` is still the word


def before(at: float, since: float, busy: float = 0.42) -> float:
    """How long the impulse of a gesture at `at` can be, if the one before began at `since` and needs `busy` seconds to arrive."""
    room = min(WIND, at - max(0.0, since + busy if since > 0 else 0.0))
    return room if room >= 0.08 else 0.0


# ----------------------------------------------------------------------------- what hangs
@dataclass(frozen=True)
class Hang:
    """top, end: from which height to which one a thing is loose, in the px where it is drawn; `end` above `top` for what stands up, as a lock on the crown.
    hertz: how fast it swings. calm: how soon it stops (0.2 much swinging, 1 none). much: how far it goes. falls: how much of it hangs straight down when its root turns. air: how much it stays behind while they run. wide: px that it can leave its place."""

    top: float
    end: float
    hertz: float = 2.0
    calm: float = 0.26
    much: float = 1.0
    falls: float = 0.5
    air: float = 0.5
    wide: float = 0.42

    @property
    def long(self) -> float:
        return self.end - self.top


class Dangle:
    """How far the loose end is from its place, across and down, in the px where it is drawn. scale: of that drawing in the figure. loops: seconds after which the body does the same again."""

    def __init__(self, drive: Drive, hang: Hang, scale: float = 1.0, much: float = 1.0, loops: float = 0.0) -> None:
        self.hang, self.scale, self.much = hang, scale, much * hang.much
        self._drive, self.loops = drive, loops
        self._now: list[float] | None = None
        self._out: list[tuple[float, float]] = []

    def _goal(self, n: int) -> tuple[float, float, float, float, float]:
        """Where the end would be if it were tied to nothing but its weight, where it is drawn, and the turn of its root."""
        x, y, turn = self._drive(n / RATE)
        long, hangs = self.hang.long * self.scale, math.radians(turn * (1 - self.hang.falls))
        a = math.radians(turn)
        return x - long * math.sin(hangs), y + long * math.cos(hangs), x - long * math.sin(a), y + long * math.cos(a), a

    def _run(self, n: int) -> None:
        """One step more: the end goes to its goal as a weight on a spring."""
        w, ways = math.tau * self.hang.hertz, 4
        gx, gy, *_ = self._goal(n)
        px, py, *_ = self._goal(n - 1) if n > 0 or self.loops else (gx, gy)
        assert self._now is not None
        x, y, vx, vy = self._now
        if math.hypot(gx - px, gy - py) > 60:                                  # nobody moves so fast: the picture has jumped, and the hair with it
            x, y, vx, vy = x + gx - px, y + gy - py, 0.0, 0.0
        else:
            h, keep = 1 / RATE / ways, 1 - self.hang.air
            sx, sy = (gx - px) * RATE, (gy - py) * RATE
            for k in range(ways):
                u = (k + 1) / ways
                vx += h * (w * w * (px + (gx - px) * u - x) - 2 * self.hang.calm * w * (vx - keep * sx))
                vy += h * (w * w * (py + (gy - py) * u - y) - 2 * self.hang.calm * w * (vy - keep * sy))
                x, y = x + h * vx, y + h * vy
        self._now = [x, y, vx, vy]

    def _begin(self) -> None:
        gx, gy, *_ = self._goal(0)
        self._now = [gx, gy, 0.0, 0.0]
        if self.loops:                                                         # it has been moving for a while when the picture begins
            around, base = max(1, round(self.loops * RATE)), self._goal
            self._goal = lambda n: base(n % around)                            # type: ignore[method-assign]
            for n in range(1 - around * max(1, math.ceil(2.0 / self.loops)), 1):
                self._run(n)

    def at(self, t: float) -> tuple[float, float]:
        if not self.much:
            return 0.0, 0.0
        if self._now is None:
            self._begin()
        u = max(0.0, t) * RATE
        while len(self._out) < int(u) + 2:
            n = len(self._out)
            if n:
                self._run(n)
            assert self._now is not None
            _, _, rx, ry, a = self._goal(n)
            dx, dy = (self._now[0] - rx) / self.scale, (self._now[1] - ry) / self.scale
            self._out.append((dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a)))
        (ax, ay), (bx, by), k = self._out[int(u)], self._out[int(u) + 1], u - int(u)
        big = self.hang.wide * abs(self.hang.long)
        soft = lambda v, m: m * math.tanh(v * self.much / m)
        return soft(ax + (bx - ax) * k, big), soft(ay + (by - ay) * k, big * 0.6)

    def turn(self, t: float) -> float:
        """The same as degrees around the root."""
        return -math.degrees(math.atan2(self.at(t)[0], abs(self.hang.long))) * (1 if self.hang.long > 0 else -1)


Way = Callable[[float, float, float, float], tuple[float, float]]              # x, y, and how far the end is across and down: where that point goes


def loose(h: Hang) -> Way:
    """Everything under the root follows its end, more the further it is; what falls opens, and what rises closes."""
    top, long, size = h.top, h.long, abs(h.long)

    def go(x: float, y: float, dx: float, dy: float) -> tuple[float, float]:
        v = (y - top) / long
        if v <= 0 or not (dx or dy):
            return x, y
        w = min(v, 1.2) ** 1.5
        side = dx * w
        return x * (1 - 0.5 * w * dy / size) + side, y + dy * w - math.copysign(side * side / (2 * size * max(0.3, v)), long)

    return go


def both(*ways: Way) -> Way:
    def go(x: float, y: float, dx: float, dy: float) -> tuple[float, float]:
        for w in ways:
            x, y = w(x, y, dx, dy)
        return x, y

    return go


_STRIPE = re.compile(r"_b\d$")
CALM = 2.5                                                                     # px that a hair does not notice: breathing costs no outlines


class Swung(Deform):
    """Drawings that follow the end of something that hangs, px by px, so that few outlines are different.
    In the pieces of `Painted._cut` only the edge bends: the colour under it fills everything, and its stripes turn around the root."""

    def __init__(self, id: str, children: Sequence[Element], dangle: Dangle, way: Way, fade: Callable[[float], float] | None = None, turns: bool = True) -> None:
        self.dangle, self.way, self.fade, self.turns = dangle, way, fade, turns
        self._keys: dict[float, tuple[float, float]] = {}
        super().__init__(id, children, Warp(self._made), detail=max(34.0, abs(dangle.hang.long) / 4), box=(0.0, 0.0, 1.0, 1.0))

    def key(self, t: float) -> tuple[float, float]:
        t = round(t, 5)
        if t not in self._keys:
            dx, dy = self.dangle.at(t)
            far = math.hypot(dx, dy)
            k = (self.fade(t) if self.fade else 1.0) * max(0.0, 1 - (CALM / far) ** 2 if far else 0.0)
            self._keys[t] = float(round(dx * k)), float(round(dy * k))
        return self._keys[t]

    def _made(self, t: float, box: Extent) -> Map:
        dx, dy = self.key(t)
        return lambda x, y: self.way(x, y, dx, dy)

    def _copy(self, e: Element, chain: tuple[Element, ...], owner: tuple[str, ...]) -> Element:
        if not isinstance(e, Group) or not isinstance(e.clip, Path) or e.children[:1] == [] or not (first := e.children[0]).id.endswith("_f") or getattr(first, "d", None) != e.clip.d or any(x.animated_props() or matrix_at(x, 0) != ID for x in (*chain, e)):
            return super()._copy(e, chain, owner)
        stripes = [c for c in e.children if _STRIPE.search(c.id) and isinstance(c, Path)]
        rest = copy.copy(e)
        rest.children = [c for c in e.children[1:] if c not in stripes]
        done = super()._copy(rest, chain, owner)
        top, long = self.dangle.hang.top, self.dangle.hang.long
        turn = Fn(lambda t: -math.degrees(math.atan2(self.key(t)[0], long))) if self.turns else 0.0
        cut = done.children[0]                                                 # type: ignore[attr-defined]
        cut.children = [Rect(first.id, w=1400, h=1800, fill=first.fill), *([Group(f"{e.id}_bs", y=top, rotation=turn, children=[Group(f"{e.id}_bt", y=-top, children=stripes)])] if stripes else []), *cut.children]
        return done

    def _bent(self, shape: Element, chain: tuple[Element, ...], owner: tuple[str, ...]) -> Outline:
        made = super()._bent(shape, chain, owner)
        if shape._changes() or any(e.animated_props() for e in chain) or getattr(shape, "morphs", bool)():
            return made
        done: dict[tuple[float, float], str] = {}

        def draw(t: float) -> str:
            if (k := self.key(t)) not in done:
                done[k] = made.fn(t)
            return done[k]

        return Outline(draw, made.times)


# what is loose in each cut: `back`, and what of it falls to the front
BACKS: dict[str, Hang] = {
    "bob": Hang(44, 140, 2.3, 0.3, 0.8), "medium": Hang(40, 156, 2.1, 0.28), "long": Hang(20, 306, 1.45, 0.25), "wavy": Hang(20, 306, 1.4, 0.23), "half_up": Hang(20, 300, 1.45, 0.25), "curly": Hang(10, 178, 2.2, 0.24, 0.8),
    "wolf": Hang(36, 176, 2.1, 0.28, 0.9), "mullet": Hang(46, 184, 2.0, 0.27, 0.9), "low_tail": Hang(66, 268, 1.7, 0.22), "ponytail": Hang(-112, 168, 1.6, 0.2, 1.1), "high_ponytail": Hang(-164, 112, 1.5, 0.19, 1.1), "twintails": Hang(-30, 184, 1.7, 0.2, 1.1),
    "drills": Hang(-14, 218, 2.4, 0.15, 0.9), "bun": Hang(-140, -226, 3.2, 0.28, 0.6, 0.0), "odango": Hang(-100, -194, 3.2, 0.28, 0.5, 0.0), "afro": Hang(-20, -240, 2.6, 0.2, 0.7, 0.0),
}
FALLS = {"low_twintails": Hang(82, 244, 1.8, 0.21), "braids": Hang(80, 240, 1.7, 0.2), "side_braid": Hang(80, 262, 1.6, 0.2), "low_tail": BACKS["low_tail"]}
LOCKS = {"short": Hang(-20, 90, 2.7, 0.3, 0.7), "blunt": Hang(-20, 92, 2.7, 0.3, 0.7), "long": Hang(-10, 226, 1.8, 0.24, 0.9)}
CROWNS = {"smooth": 0.3, "tuft": 0.9, "spiky": 0.9, "messy": 0.9, "quiff": 1.0, "volume": 0.8, "ahoge": 1.7, "flat": 0.6, "curly": 0.9, "mohawk": 1.2}          # how much the top of each cut moves
CROWN, FRINGE = Hang(-140, -230, 3.3, 0.18, 1.0, 0.0, 0.4, 0.3), (-108.0, 62.0)
_FACE = {"front": (0.0, 104.0), "quarter": (28.0, 92.0), "profile": (74.0, 48.0)}                                             # the middle of the forehead, and how far the fringe goes from it
_KNOTS = re.compile(r"_(hairn|hairbl)$")
_OVER = ("bob", "medium", "long", "wavy", "wolf", "mullet", "curly", "half_up")   # from behind, these and the hair of the head are one


def _cap(view: str, dome: str) -> Way:
    """The hair on the head: its edge on the forehead and its highest locks move, and the rest is the head."""
    (middle, half), much, crest = _FACE.get(view, (0.0, 0.0)), CROWNS.get(dome, 0.0), loose(CROWN)

    def go(x: float, y: float, dx: float, dy: float) -> tuple[float, float]:
        if y < CROWN.top:
            return crest(x, y, dx * much, max(-6.0, min(4.0, dy * much)) if dome == "smooth" else dy * much)
        w = max(0.0, min(1.0, (y - FRINGE[0]) / FRINGE[1])) * max(0.0, min(1.0, (half - abs(x - middle)) / 34)) if half else 0.0
        return (x + 0.5 * dx * w, y + 0.4 * dy * w) if w else (x, y)           # late to the same side as the crown

    return go


class Body:
    """The movement of one view of a person: what its loose pieces ask. Everything is in the px of the figure, looking to the side that is drawn."""

    def __init__(self, who: Irasuto, much: float, chest: Drive, head: Drive, loops: float) -> None:
        self.who, self.much, self.chest, self.head, self.loops = who, much, self._kept(chest), self._kept(head), loops
        self._made: dict[tuple, Dangle] = {}

    @staticmethod
    def _kept(drive: Drive) -> Drive:
        done: dict[float, tuple[float, float, float]] = {}

        def at(t: float) -> tuple[float, float, float]:
            if t not in done:
                done[t] = drive(t)
            return done[t]

        return at

    def dangle(self, hang: Hang, of: str = "head", scale: float = 1.0) -> Dangle:
        k = (hang, of, scale)
        if k not in self._made:
            self._made[k] = Dangle(self.head if of == "head" else self.chest, hang, scale, self.much, self.loops)
        return self._made[k]

    def swing(self, e: Element, hang: Hang, of: str = "head", way: Way | None = None, fade: Callable[[float], float] | None = None) -> Element:
        return Swung(f"{e.id}_sw", [e], self.dangle(hang, of, self.who.head_size if of == "head" else 1.0), way or loose(hang), fade, way is None)

    # -- the head -------------------------------------------------------------------
    def hair(self, els: list[Element]) -> list[Element]:
        who, out = self.who, []
        for e in els:
            n = e.id.removeprefix(f"{who.id}_").removesuffix("_low")
            hang = way = None
            if re.match(r"(fall|falll|fallt)\d", n) or n.startswith("tie") and who.back in FALLS and who.back != "low_tail":
                hang = FALLS.get(who.back)
            elif re.match(r"lock\d$", n):
                hang = LOCKS.get(who.locks)
            elif n == "hairf" and who.dome == "wisp":
                hang = Hang(-138, -180, 2.6, 0.12, 1.4, 0.0, wide=0.5)
            elif n == "hairf" and who._view == "back" and who.back in _OVER:
                hang = BACKS[who.back]
            elif n == "hairf" and who.dome not in ("buzz", "sides", "combover"):
                hang, way = CROWN, _cap(who._view, who.dome)
            elif re.match(r"(hairb|hairl|hairt|tie)", n) and (not _KNOTS.search(e.id) or n == "hairbl" and who.back != "bun"):
                hang = BACKS.get(who.back)
            out.append(self.swing(e, hang, way=way) if hang else e)
        return out

    def ears(self, els: list[Element]) -> list[Element]:
        """The long ears of a rabbit, those of a dog, and an antenna."""
        hang = {"rabbit": Hang(-120, -300, 2.1, 0.17, 1.0, 0.0), "dog": Hang(-110, 48, 2.3, 0.22, 1.0, 0.4), "robot": Hang(-140, -200, 4.0, 0.1, 1.0, 0.0)}.get(self.who.kind)
        return [self.swing(e, hang) if hang and re.search(r"_(ant|antb)$" if self.who.kind == "robot" else r"_(ear|ein)\d$", e.id) else e for e in els]

    def jewels(self, els: list[Element]) -> list[Element]:
        """Earrings: they hang by themselves."""
        d = self.dangle(Hang(0, 60, 2.6, 0.13, 0.8, 0.8, wide=0.3), scale=self.who.head_size)
        for e in els:
            if re.search(r"_er\d$", e.id) and self.much:
                x, y = e.x, e.y
                e.x, e.y = Fn(lambda t, x=x: x + 0.5 * d.at(t)[0]), Fn(lambda t, y=y: y + 0.4 * d.at(t)[1])
        return els

    # -- the clothes ------------------------------------------------------------------
    def cloth(self, els: list[Element]) -> list[Element]:
        """The ends of a tie and of a scarf, the cords of a hood, the tails of a coat, an apron."""
        out = []
        for e in els:
            n, hang = e.id.removeprefix(f"{self.who.id}_"), None
            if n == "tie_":
                hang = Hang(-168, -24, 2.0, 0.2, 0.8)
            elif n == "sc2":
                hang = Hang(-186, -100, 2.3, 0.2)
            elif re.match(r"t_c\d$", n):
                hang = Hang(-166, -120, 2.8, 0.16, 0.9)
            elif n in ("ap", "app", "apt"):
                hang = Hang(-40, 112, 2.2, 0.3, 0.6)
            elif n in ("torso", "torso_w") and self.who.top in ("coat", "robe"):
                hang = Hang(-20, 118, 2.0, 0.28, 0.75)
            out.append(self.swing(e, hang, "chest") if hang else e)
        return out

    def skirt(self, els: list[Element], top: float, hem: float, fade: Callable[[float], float] | None) -> list[Element]:
        hang = Hang(top, hem, 2.3, 0.26, 1.1, 0.0, 0.7)
        return [self.swing(e, hang, "chest", fade=fade) for e in els]

    def arms(self) -> Dangle:
        """An arm with nothing to do."""
        return self.dangle(Hang(-166, 0, 1.7, 0.27, 0.62, 0.55, 0.3, 0.3), "chest")


# ----------------------------------------------------------------------------- where they look
# a gesture that shows something takes the eyes to it, and then they come back to us: to the side of the hand, and up or down
GLANCES: dict[str, tuple[float, float]] = {"point": (0.95, 0.0), "point_up": (0.45, -0.95), "present": (0.85, 0.1), "invite": (0.8, 0.2), "serve": (0.75, 0.3), "grab": (0.9, 0.1), "grab_up": (0.6, -0.9), "scold": (0.8, 0.0)}
JUMP, TURN, LATE = 0.09, 0.32, 0.07                                            # the eyes jump; the head takes its time, and begins after them


class Sight:
    """Where the eyes point at each second, -1 to 1 across and down, and the head behind them."""

    def __init__(self, rows: Sequence[tuple[float, Callable[[float], tuple[float, float]]]]) -> None:
        self.rows = sorted(rows, key=lambda r: r[0])

    def _at(self, t: float, late: float, dur: float) -> tuple[float, float]:
        x, y = 0.0, 0.0
        for at, to in self.rows:
            if at <= 0:
                x, y = to(t)
            elif t > at + late:
                k = ease((t - at - late) / dur)
                gx, gy = to(t)
                x, y = x + (gx - x) * k, y + (gy - y) * k
        return x, y

    def eyes(self, t: float) -> tuple[float, float]:
        return self._at(t, 0.0, JUMP)

    def head(self, t: float) -> tuple[float, float]:
        return self._at(t, LATE, TURN)

    def jumps(self) -> list[float]:
        """The seconds in which they look far away from where they were: people blink on the way."""
        out, was = [], (0.0, 0.0)
        for at, to in self.rows:
            now = to(at)
            if at > 0 and math.dist(was, now) > 0.7:
                out.append(at + 0.03)
            was = now
        return out

    @property
    def still(self) -> bool:
        return not self.rows


def center_of(thing: Any) -> Callable[[float], tuple[float, float]]:
    """Where a thing is, to look at it or to point at it: a person (their face), an element (the middle of what is seen of it), a point, or an x at the height of the eyes."""
    from vectorframes.irasuto_views import x_of

    if isinstance(thing, (tuple, list)):
        px, py = (v if isinstance(v, Anim) else float(v) for v in thing[:2])
        return lambda t: (px.value(t) if isinstance(px, Anim) else px, py.value(t) if isinstance(py, Anim) else py)
    if callable(getattr(thing, "sees_from", None)):
        return thing.sees_from
    if isinstance(thing, Element):
        def at(t: float) -> tuple[float, float]:
            box = thing._box_at(t)
            if box is None or min(abs(thing.prop("scale_x", t)), abs(thing.prop("scale_y", t))) < 0.05:
                return thing.prop("x", t), thing.prop("y", t)
            x0, y0, x1, y1 = thing._carried(box, t)
            return (x0 + x1) / 2, (y0 + y1) / 2
        return at
    x = x_of(thing)
    y = getattr(thing, "y", None)
    if y is None:
        return lambda t: (x(t), math.nan)
    tall = 120.0 * float(getattr(thing, "size", 1.0))                          # an animal: over its feet
    return lambda t: (x(t), (y.value(t) if isinstance(y, Anim) else float(y)) - tall)


# ----------------------------------------------------------------------------- what they do when nobody says it
_DOWN = None                                                                   # an arm with nothing to do
_LOW, _WIDE, _OPEN, _UP = (30.0, 95.0, "open"), (42.0, 104.0, "palm"), (30.0, 92.0, "open"), (48.0, 156.0, "point")
SPEECH: dict[str, tuple[Any, ...]] = {                                          # the hands of who talks: (left arm, right arm), or the name of a pose
    "calm": ((_DOWN, _LOW), (_OPEN, _OPEN), (_LOW, _DOWN), (_DOWN, _WIDE), (_DOWN, _UP), (_WIDE, _WIDE)),
    "hard": ("scold", "hips", (_DOWN, _UP), (_WIDE, _WIDE), "crossed"),
    "low": ("clasp", (_DOWN, _LOW), "clasp", (_LOW, _DOWN)),
    "doubt": ("chin", (_DOWN, _WIDE), "shrug", (_OPEN, _OPEN)),
}
TEMPER = {"hard": "cross angry furious enraged seething annoyed grumpy stern sinister disgusted arrogant", "low": "sad crying embarrassed blushing worried tired exhausted gloomy dejected sombre sheepish flushed scared shivering queasy pleading bored vacant",
          "doubt": "thinking confused curious sceptic speechless"}
# a feeling that arrives while the arms do nothing brings its own gesture, and the seconds that it lasts (inf: until something else)
REACTS: dict[str, tuple[str, float]] = {
    "surprised": ("startled", 1.6), "awestruck": ("cheeks", 2.4), "scared": ("cheeks", math.inf), "panicked": ("cheeks", math.inf), "crying": ("despair", math.inf), "excited": ("cheer", 2.2), "joyful": ("banzai", 2.2),
    "dazzled": ("clasp", 2.6), "moved": ("clasp", 2.6), "in_love": ("cheeks", 2.6), "proud": ("hips", math.inf), "arrogant": ("crossed", math.inf), "smug": ("chin", math.inf), "determined": ("guts", 2.0), "thinking": ("ponder", math.inf), "confused": ("scratch_head", 2.6),
    "curious": ("chin", 2.6), "sceptic": ("crossed", math.inf), "angry": ("hips", math.inf), "furious": ("hips", math.inf), "enraged": ("hips", math.inf), "grumpy": ("crossed", math.inf), "stern": ("crossed", math.inf), "embarrassed": ("shy", 2.6), "blushing": ("shy", 2.6),
    "flushed": ("cover", 2.6), "speechless": ("shrug", 2.2), "delighted": ("clap", 2.4), "disgusted": ("stop", 2.0), "pleading": ("pray", math.inf), "relieved": ("clasp", 2.0),
}


def temper(feeling: str) -> str:
    return next((k for k, v in TEMPER.items() if feeling in v.split()), "calm")


def beats(start: float, end: float, rng: Any) -> list[float]:
    """The seconds in which the hands of who talks change: some 1.5 s, never like a clock."""
    out, t = [], start + rng.uniform(0.05, 0.25)
    while t < end - 0.7:
        out.append(round(t, 3))
        t += rng.uniform(1.15, 1.95)
    return out


__all__ = ["BACKS", "GLANCES", "REACTS", "SPEECH", "Body", "Dangle", "Hang", "Sight", "Swung", "beats", "before", "center_of", "loose", "temper"]
