"""A giant hand that comes into the frame and handles things: it pinches people, words and cards, carries them, drops them, taps and flicks.

    hand = BigHand("hand", arm="top right", skin="#e8a27c", sleeve="#2f4858")
    hand.grab(card, at=1.0).move(540, 700, at=1.4).release(at=2.2, fall=300).leave(at=2.6)
    scene.add(hand.element(s.duration))                  # it also draws `card`: do not add it to the scene

Every position is where the fingers close (or the fingertip, when it points), in the coordinates of the scene. The hand works out the rest: where
the arm is, how the joints bend, what goes in front of what, and how the thing it holds swings.
Flat art: one colour for the skin, one shade of it, no nails, no knuckles.
"""

from __future__ import annotations

import functools
import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from vectorframes import colour
from vectorframes.animation import Anim
from vectorframes.captions import measure
from vectorframes.easing import resolve
from vectorframes.elements import Element, Extent, Group, Outline, Path, Text

if TYPE_CHECKING:
    from vectorframes.bigtools import BigTool

__all__ = ["ARMS", "POSES", "BigHand", "Of", "extent"]
Pt = tuple[float, float]

# The hand hangs from its wrist at (0, 0), seen from the side of the thumb: fingers down, thumb and palm to the left. In px at size 1.
FINGERS = ("index", "middle", "ring", "pinky")
DIGITS = (*FINGERS, "thumb")
#         joint in the palm, length of the three bones, width at each joint and at the tip
BONES: dict[str, tuple[Pt, tuple[float, float, float], tuple[float, float, float, float]]] = {
    "index": ((62, 168), (118, 80, 58), (92, 82, 75, 64)),
    "middle": ((66, 160), (131, 88, 60), (80, 82, 75, 64)),
    "ring": ((68, 146), (124, 82, 58), (72, 78, 70, 60)),
    "pinky": ((68, 130), (102, 62, 50), (62, 66, 60, 52)),
    "thumb": ((-12, 62), (112, 96, 66), (112, 86, 78, 62)),
}
# Angles of the bones: the first from "straight down", the others from the bone before; positive bends towards the palm (to the left).
# wrist: the hand against the forearm. on: the point that is taken to the positions, "pinch", "grip", "tip" or "hand" (its middle).
POSES: dict[str, dict[str, Any]] = {
    "relaxed": {"index": (0, 24, 18), "middle": (0, 32, 24), "ring": (0, 40, 28), "pinky": (0, 46, 32), "thumb": (30, -16, -8), "on": "pinch"},
    "open": {"index": (-4, 4, 4), "middle": (-19, 4, 4), "ring": (-34, 5, 5), "pinky": (-52, 6, 6), "thumb": (66, -12, -6), "on": "pinch"},
    "reach": {"index": (-6, 34, 26), "middle": (-20, 27, 20), "ring": (-34, 25, 18), "pinky": (-50, 24, 18), "thumb": (56, -20, -14), "on": "pinch"},
    "pinch": {"index": (3, 53, 34), "middle": (-19, 40, 28), "ring": (-35, 36, 25), "pinky": (-52, 32, 22), "thumb": (34, -23, -21), "tuck": 0.8, "on": "pinch"},
    "spread": {"index": (-14, 28, 24), "middle": (-20, 28, 24), "ring": (-27, 28, 24), "pinky": (-36, 28, 22), "thumb": (74, -26, -22), "on": "grip"},
    "grip": {"index": (-6, 46, 42), "middle": (-11, 46, 42), "ring": (-17, 46, 40), "pinky": (-25, 46, 40), "thumb": (62, -32, -32), "on": "grip"},
    "point": {"index": (0, 4, 4), "middle": (12, 104, 78), "ring": (8, 104, 78), "pinky": (4, 104, 78), "thumb": (76, -14, -10), "on": "tip"},
    "fist": {"index": (20, 112, 84), "middle": (10, 100, 80), "ring": (4, 100, 78), "pinky": (-2, 100, 78), "thumb": (30, -52, -34), "tuck": 1, "on": "hand"},
    "thumb": {"index": (20, 112, 84), "middle": (10, 100, 80), "ring": (4, 100, 78), "pinky": (-2, 100, 78), "thumb": (56, 16, 24), "on": "hand"},
    "cocked": {"index": (10, 82, 66), "middle": (-19, 36, 26), "ring": (-34, 33, 24), "pinky": (-50, 30, 20), "thumb": (28, -24, -30), "tuck": 1, "on": "tip"},
}
ARMS = {"top": 0, "top right": 40, "right": 90, "bottom right": 140, "bottom": 180, "bottom left": -140, "left": -90, "top left": -40}
OPEN_BEFORE = {"pinch": "reach", "grip": "spread", "drag": "point"}


# ----------------------------------------------------------------------------- one bending limb
@functools.lru_cache(maxsize=4096)
def _limb(base: Pt, bones: Sequence[float], angles: Sequence[float], n: int = 15) -> list[tuple[float, float, float, float]]:
    """The middle line of a digit as (x, y, heading x, heading y): it turns around each joint, not at it, so the skin has no corners."""
    total = sum(bones)
    joints, s = [], 0.0
    for k in range(1, len(bones)):
        s += bones[k - 1]
        joints.append((s, 0.42 * min(bones[k - 1], bones[k]), angles[k]))

    def heading(at: float) -> float:
        a = angles[0]
        for where, r, turn in joints:
            u = max(0.0, min(1.0, (at - where + r) / (2 * r)))
            a += turn * u * u * (3 - 2 * u)
        return math.radians(a)

    out, (x, y), fine = [], base, 4
    step = total / (n * fine)
    for k in range(n * fine + 1):
        a = heading(k * step)
        if k % fine == 0:
            out.append((x, y, -math.sin(a), math.cos(a)))
        m = heading((k + 0.5) * step)
        x, y = x - math.sin(m) * step, y + math.cos(m) * step
    return out


def _tip(digit: str, angles: Sequence[float]) -> Pt:
    base, bones, _ = BONES[digit]
    x, y, _, _ = _limb(base, bones, angles)[-1]
    return x, y


@functools.lru_cache(maxsize=64)
def _half(digit: str, n: int) -> list[float]:
    """Half the width along the digit; the pad of the last bone is a little fuller."""
    _, bones, w = BONES[digit]
    total, at, out = sum(bones), [0.0, bones[0], bones[0] + bones[1], sum(bones)], []
    for k in range(n):
        s = total * k / (n - 1)
        i = next(i for i in range(3) if s <= at[i + 1] + 1e-6)
        u = (s - at[i]) / (at[i + 1] - at[i])
        pad = 3.5 * math.sin(math.pi * u) if i == 2 else 0
        out.append((w[i] + (w[i + 1] - w[i]) * u * u * (3 - 2 * u)) / 2 + pad)
    return out


def _round(points: Sequence[Pt]) -> str:
    """A closed soft line that follows the points, always with the same commands."""
    mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(points, [*points[1:], points[0]], strict=True)]
    f = lambda p: f"{p[0]:.1f} {p[1]:.1f}"
    return f"M{f(mid[-1])}" + "".join(f"Q{f(p)} {f(m)}" for p, m in zip(points, mid, strict=True)) + "Z"


def _skin(digit: str, angles: Sequence[float], off: float = 0.0) -> str:
    """The outline of a digit. off: how far its tip is displaced, down and to the right, for the shadow of a thumb that rests on something."""
    base, bones, _ = BONES[digit]
    line = _limb(base, bones, angles)
    if off:
        line = [(x + 8 * off * k / 14, y + 12 * off * k / 14, hx, hy) for k, (x, y, hx, hy) in enumerate(line)]
    half = [h * (min(1.0, 0.3 + 0.1 * k) if off else 1.0) for k, h in enumerate(_half(digit, len(line)))]   # a shadow is born inside, or it leaves a hair line
    side = lambda s: [(x - s * hy * h, y + s * hx * h) for (x, y, hx, hy), h in zip(line, half, strict=True)]
    x, y, hx, hy = line[-1]
    r = half[-1]
    cap = [(x + r * 1.12 * (math.cos(a) * hx - math.sin(a) * hy), y + r * 1.12 * (math.cos(a) * hy + math.sin(a) * hx)) for a in (0.95, 0.32, -0.32, -0.95)]
    return _round([*side(1), *cap, *reversed(side(-1))])


def _shade(digit: str, angles: Sequence[float], side: int, start: float, deep: float) -> str:
    """The plane without light: a strip along one side of the digit, thin at its ends."""
    base, bones, _ = BONES[digit]
    line = _limb(base, bones, angles)
    half = _half(digit, len(line))
    n = len(line)
    out, back = [], []
    deep *= 1 - max(0.0, min(1.0, (sum(angles[1:]) - 100) / 50))                 # a closed finger has no room for it
    for k in range(round(start * n), n):
        x, y, hx, hy = line[k]
        u = (k / (n - 1) - start) / (1 - start)
        d = deep * math.sin(math.pi * max(0.0, u) ** 0.8)
        for to, h in ((out, half[k]), (back, half[k] * (1 - 2 * d))):
            to.append((x - side * hy * h, y + side * hx * h))
    return _round([*out, *reversed(back)])


PALM = "M-60 -30C-62 10 -66 40 -70 80C-72 112 -60 138 -34 156C-6 174 30 206 74 208C104 206 114 180 111 150C107 100 70 50 62 -30Z"


def _web(angles: Sequence[float], index: Sequence[float]) -> str:
    """The skin between the thumb and the index finger, which stretches when they open."""
    t, i = _limb(*BONES["thumb"][:2], angles), _limb(*BONES["index"][:2], index)
    a, b = t[7], i[4]
    ha, hb = _half("thumb", len(t))[7], _half("index", len(i))[4]
    p = (a[0] + a[3] * ha * 0.86, a[1] - a[2] * ha * 0.86)                      # the side of the thumb that looks to the finger, and the same on the finger
    q = (b[0] - b[3] * hb * 0.86, b[1] + b[2] * hb * 0.86)
    c = ((p[0] + q[0]) / 2 * 0.45 + 14 * 0.55, (p[1] + q[1]) / 2 * 0.45 + 150 * 0.55)
    f = lambda z: f"{z[0]:.1f} {z[1]:.1f}"
    return f"M{f(p)}Q{f(c)} {f(q)}L70 150L-20 60Z"


# ----------------------------------------------------------------------------- where things are
def extent(el: Element, t: float = 0.0) -> Extent | None:
    """x0, y0, x1, y1 of what an element shows at time t, in the coordinates of its parent."""
    if el.prop("opacity", t) < 0.02:
        return None
    if isinstance(el, Text):
        w = measure(el.text, el.size, el.weight, el.family.split(",")[0].strip(" '\"")) + el.letter_spacing * len(el.text)
        x = {"start": 0.0, "middle": -w / 2, "end": -w}[el.align]
        box: Extent | None = (x, -el.size * 0.4, x + w, el.size * 0.4)
    elif isinstance(el, Group) and el.clip is None:
        inside = [b for c in el.children if (b := extent(c, t)) is not None]
        box = (min(b[0] for b in inside), min(b[1] for b in inside), max(b[2] for b in inside), max(b[3] for b in inside)) if inside else None
    else:
        box = el._local_box()
    if box is None:
        return None
    x, y, r, sx, sy = (el.prop(p, t) for p in ("x", "y", "rotation", "scale_x", "scale_y"))
    c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
    pts = [(x + px * sx * c - py * sy * s, y + px * sx * s + py * sy * c) for px in (box[0], box[2]) for py in (box[1], box[3])]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


class Of(Anim):
    """An animation from a function of time."""

    def __init__(self, fn: Callable[[float], float]) -> None:
        super().__init__([])
        self.fn = fn

    def value(self, t: float) -> float:
        return self.fn(t)


@dataclass
class _Held:
    el: Element
    how: str
    at: float
    point: Pt
    swing: float
    hang: bool
    size: float                       # px: half of its diagonal, to take it out of the frame
    middle: Pt
    end: float | None = None
    fall: float = 0.0
    push: Pt | None = None
    spin: float = 0.0
    back: bool = False                # it falls to the height at which it was taken
    brought: bool = False             # it came in with the hand
    _angles: list[float] | None = None


class BigHand:
    """arm: where the arm comes from, a name of ARMS or degrees (0 above, 90 right, 180 below, -90 left). size: at 1 the hand is about 480 px long.
    skin, sleeve and cuff: colours; `sleeve=None`, a bare arm. shade: colour of the plane without light (default, the skin's own).
    flip: the thumb on the other side. frame: size of the picture, to know when the hand is out of it. finish: "gouache", "cutout"..."""

    def __init__(self, id: str, *, arm: str | float = "top right", size: float = 1.25, skin: str = "#e8a27c", sleeve: str | None = "#2f4858", cuff: str | None = "#f3ece0",
                 shade: str | None = None, flip: bool | None = None, frame: tuple[float, float] = (1080, 1920), finish: Any = None) -> None:
        if isinstance(arm, str) and arm not in ARMS:
            raise ValueError(f"unknown arm {arm!r}: choose from {', '.join(ARMS)}, or degrees")
        self.id, self.size, self.skin, self.sleeve, self.cuff, self.frame, self.finish = id, size, skin, sleeve, cuff, frame, finish
        self.angle = float(ARMS[arm] if isinstance(arm, str) else arm)
        self.flip, self._side = self.angle < 0 if flip is None else flip, flip
        self.dark = shade or colour.shadow(skin, 0.32)
        a = math.radians(self.angle)
        self.ahead: Pt = (-math.sin(a), math.cos(a))                            # where the fingers look
        self._way: list[tuple[float, float, Pt, Pt, Any, float]] = []            # start, end, from, to, ease, arc
        self._poses: list[tuple[float, float, dict[str, Any], Any]] = []
        self._held: list[_Held] = []
        self._tools: list[BigTool] = []

    # -- direction --------------------------------------------------------------
    @property
    def end(self) -> float:
        """When the last order finishes; after letting go, the fingers need a moment to open."""
        let_go = [h.end + 0.12 for h in self._held if h.end is not None] + [min(tool.taken[1] + 0.12, max(tool.end, tool.taken[0])) for tool in self._tools]
        return max([0.0, *(w[1] for w in self._way[-1:]), *let_go])

    @property
    def sign(self) -> int:
        """1, or -1 with the thumb on the other side."""
        return -1 if self.flip else 1

    def _go(self, to: Pt, start: float, end: float, ease: Any = "smooth", arc: float = 0.06) -> None:
        if self._tools and self._tools[-1].taken[1] == math.inf:
            raise ValueError(f"{self.id!r} is holding {self._tools[-1].id!r} until the end: give the orders to the tool ({self._tools[-1].id}.move, .leave), or take it with use(..., until=seconds)")
        if not self._way:
            self._way.append((start, start, self._outside(to), self._outside(to), "linear", 0.0))
        last = self._way[-1]
        if start < last[1] - 1e-6:
            raise ValueError(f"{self.id!r}: this movement starts at {start:.2f} s and the hand is busy until {last[1]:.2f} s; start it later or give the one before a shorter `dur`")
        if end - start < 0.05:
            raise ValueError(f"{self.id!r}: there are only {end - start:.2f} s to go from ({last[3][0]:.0f}, {last[3][1]:.0f}) to ({to[0]:.0f}, {to[1]:.0f}); the hand is busy until {last[1]:.2f} s")
        self._way.append((start, end, last[3], to, ease, arc))

    def _outside(self, p: Pt, extra: float = 0.0) -> Pt:
        """The first point back along the arm from which nothing is seen."""
        room, (w, h) = 170 * self.size + extra, self.frame
        x, y = p
        for _ in range(400):
            if x < -room or y < -room or x > w + room or y > h + room:
                break
            x, y = x - self.ahead[0] * 20, y - self.ahead[1] * 20
        return x, y

    def pose(self, name: str | dict[str, Any], at: float = 0.0, dur: float = 0.25, ease: Any = "smooth") -> BigHand:
        """Change the fingers from `at`: a name of POSES, or your own angles over one of them: `pose({"like": "point", "thumb": (20, -10, 0)})`."""
        if isinstance(name, str):
            if name not in POSES:
                raise ValueError(f"unknown pose {name!r}: choose from {', '.join(POSES)}, or give the angles of {', '.join(DIGITS)}")
            p = POSES[name]
        else:
            if wrong := set(name) - {*DIGITS, "wrist", "tuck", "on", "like"}:
                raise ValueError(f"a pose has {', '.join(DIGITS)}, wrist, tuck, on and like; not {', '.join(sorted(wrong))}")
            if name.get("like", "relaxed") not in POSES or name.get("on", "hand") not in ANCHORS:
                raise ValueError(f"like is a pose ({', '.join(POSES)}) and on is one of {', '.join(ANCHORS)}")
            p = {**POSES[name.get("like", "relaxed")], **{k: v for k, v in name.items() if k != "like"}}
        self._poses.append((at, at + max(0.02, dur), p, ease))
        return self

    def move(self, x: float | None = None, y: float | None = None, at: float | None = None, dur: float = 0.6, ease: Any = "smooth", arc: float = 0.06) -> BigHand:
        """Take the fingers to (x, y), with whatever they hold; what is left out stays as it was. The first one comes from outside the frame."""
        start = self.end if at is None else at
        if not self._way and (x is None or y is None):
            raise ValueError(f"{self.id!r}: the first movement needs x and y")
        last = self._way[-1][3] if self._way else (0.0, 0.0)
        self._go((last[0] if x is None else x, last[1] if y is None else y), start, start + dur, ease, arc)
        return self

    def grab(self, el: Element, at: float, how: str = "pinch", by: str | Pt | None = None, dur: float = 0.55, swing: float = 0.45, hang: bool = False) -> BigHand:
        """Come for an element and close on it exactly at `at`. From then on it goes with the hand until `release`.

        how: "pinch" (index and thumb), "grip" (the whole hand, for thick things) or "drag" (the fingertip on top of it, as on a touch screen).
        by: where it is taken: "top" "bottom" "left" "right" "centre", or a point of the scene. Without it, the side that the arm finds first.
        swing: 0 stiff, 1 loose. hang: its weight goes under the fingers, as when a card is taken by a corner. The element must be still while it is held."""
        if how not in OPEN_BEFORE:
            raise ValueError(f"how={how!r}: choose pinch, grip or drag")
        box = self._free(el, at)
        p = self._point(box, how, by)
        start = max(self.end, at - dur) if self._way else at - dur
        self._go(p, start, at, "smooth")
        self.pose(OPEN_BEFORE[how], start - (0 if self._poses else 1), min(0.3, (at - start) * 0.6))
        if how != "drag":
            self.pose(how, at - 0.1, 0.1, "in")
        self._held.append(self._take(el, how, at, p, box, swing, hang))
        return self

    def bring(self, el: Element, at: float, how: str = "pinch", by: str | Pt | None = None, dur: float = 0.7, swing: float = 0.45, hang: bool = False) -> BigHand:
        """Come in with an element already held, and have it at `at` in the place where it is drawn. Then `release`, or `move` it. Options as in `grab`."""
        if how not in OPEN_BEFORE:
            raise ValueError(f"how={how!r}: choose pinch, grip or drag")
        box = self._free(el, at)
        p, start = self._point(box, how, by), at - dur
        if start < self.end - 1e-6:
            raise ValueError(f"{self.id!r}: to be there at {at:.2f} s it has to start at {start:.2f} s, and it is busy until {self.end:.2f} s; use a shorter `dur` or a later `at`")
        if self._way and not self._hidden(self._way[-1][3]):
            raise ValueError(f"{self.id!r} is in the picture at {start:.2f} s and cannot appear with {el.id!r}: call `leave` first, or use another BigHand")
        away = self._outside(p, math.dist(box[:2], box[2:]))
        self._way.append((start, start, away, away, "linear", 0.0))
        self._go(p, start, at, "smooth", 0.03)
        self.pose("point" if how == "drag" else how, start - (0 if self._poses else 1), 0.02)
        h = self._take(el, how, start, p, box, swing, hang)
        h.brought = True
        self._held.append(h)
        return self

    def use(self, tool: BigTool, at: float | None = None, until: float | None = None) -> BigHand:
        """Hold a tool of `vectorframes.bigtools` and follow it: the orders are given to the tool, before this call. The hand draws it: do not add it to the scene as well.

        Without `at` it comes in with it; with `at`, it takes it then from where it is. Without `until` it keeps it, and they leave together; with `until`, it lets it go there."""
        if tool.hand is not None:
            raise ValueError(f"{tool.id!r} is already in the hand {tool.hand.id!r}")
        if not tool._way:
            raise ValueError(f"give {tool.id!r} its orders before {self.id!r} takes it: {tool.id}.move(...), then {self.id}.use({tool.id})")
        if at is None and self._way:
            raise ValueError(f"{self.id!r} is already in the scene: say when it takes {tool.id!r}, use(..., at=seconds)")
        if self._held and self._held[-1].end is None:
            raise ValueError(f"{self.id!r} is still holding {self._held[-1].el.id!r}: release it before taking {tool.id!r}")
        if self._side is None and not self._tools and abs(math.sin(math.radians(self.angle))) > 0.1:
            self.flip = (self.angle > 0) == tool.down
        tool.hand = self
        tool.taken = (-math.inf if at is None else at, math.inf if until is None else until)
        wrist = self.sign * (tool.tilt - self.angle - self.sign * tool.lean)
        if abs(wrist) > 50:
            raise ValueError(f"{self.id!r} would have to break its wrist ({wrist:.0f} degrees): change `tilt` of {tool.id!r} to about {self.angle + self.sign * tool.lean:.0f}, or the `arm`")
        hold, ready = ({"like": p} if isinstance(p, str) else p for p in (tool.hold, tool.ready))
        if at is None:
            self.pose({**hold, "wrist": wrist}, -1, 0.02)
        else:
            start = max(self.end, at - 0.55) if self._way else at - 0.55
            self._go(tool.held_at(at), start, at)
            self.pose({**ready, "wrist": wrist}, start - (0 if self._poses else 1), min(0.3, (at - start) * 0.6)).pose({**hold, "wrist": wrist}, at - 0.1, 0.1, "in")
        self._tools.append(tool)
        if until is not None:
            p = tool.held_at(until)
            self._way.append((until, until, p, p, "linear", 0.0))
            self.pose(ready, until, 0.16, "out")
        return self

    def _tool(self, t: float) -> BigTool | None:
        return next((k for k in self._tools if k.taken[0] <= t <= k.taken[1]), None)

    def _turn(self, t: float) -> float:
        """The angle of the whole hand. With a tool, the one that the tool has; it changes softly from one to the other."""
        free = self.angle + self._lean(t) + self.sign * self._mix(t, 0.0, lambda p: (p.get("wrist", 0),))[0]
        for k in self._tools:
            a, b = k.taken
            u = min((t - a) / 0.15 + 1, (b - t) / 0.15 + 1, 1.0)
            if u > 0:
                return free + (k.turn(t) - self.sign * k.lean - free) * u
        return free

    def _hidden(self, p: Pt) -> bool:
        room, (w, h) = 165 * self.size, self.frame
        return p[0] < -room or p[1] < -room or p[0] > w + room or p[1] > h + room

    def _free(self, el: Element, at: float) -> Extent:
        """The hand can take this: it holds nothing, and there is something to take."""
        if self._held and self._held[-1].end is None:
            raise ValueError(f"{self.id!r} is still holding {self._held[-1].el.id!r}: release it before taking {el.id!r}")
        if any(h.el is el for h in self._held):
            raise ValueError(f"{self.id!r} already carried {el.id!r}: use another hand, or keep it held and only `move`")
        box = extent(el, at)
        if box is None:
            raise ValueError(f"{el.id!r} shows nothing at {at:.2f} s: there is nothing to take")
        return box

    def _take(self, el: Element, how: str, at: float, p: Pt, box: Extent, swing: float, hang: bool) -> _Held:
        mid = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
        return _Held(el, how, at, p, 0.0 if how == "drag" else swing, hang and how != "drag", math.dist(box[:2], box[2:]) / 2, mid)

    def _point(self, box: Extent, how: str, by: str | Pt | None) -> Pt:
        x0, y0, x1, y1 = box
        cx, cy, inset = (x0 + x1) / 2, (y0 + y1) / 2, min((26 if how == "pinch" else 60) * self.size, 0.3 * min(x1 - x0, y1 - y0))
        if by is not None and not isinstance(by, str):
            return float(by[0]), float(by[1])
        if by is None:
            a = abs(self.angle)
            by = "centre" if how == "drag" else "top" if a <= 60 or (a < 120 and y1 - y0 > 1.25 * (x1 - x0)) else "bottom" if a >= 120 else "right" if self.angle > 0 else "left"
        sides = {"top": (cx, y0 + inset), "bottom": (cx, y1 - inset), "left": (x0 + inset, cy), "right": (x1 - inset, cy), "centre": (cx, cy)}
        if by not in sides:
            raise ValueError(f"by={by!r}: choose {', '.join(sides)}, or a point (x, y) of the scene")
        return sides[by]

    def _holding(self, what: str, at: float) -> _Held:
        if not self._held or self._held[-1].end is not None:
            raise ValueError(f"{self.id!r}: there is nothing in the hand to {what}; `grab` comes first")
        if at < self._held[-1].at:
            raise ValueError(f"{self.id!r}: it cannot {what} at {at:.2f} s what it takes at {self._held[-1].at:.2f} s")
        return self._held[-1]

    def release(self, at: float | None = None, fall: float | str = 0.0) -> BigHand:
        """Let go. The thing stays where it is, straight, or falls `fall` px and bounces once; "back": to the height at which it was taken, its own floor."""
        at = self.end if at is None else at
        h = self._holding("release", at)
        if isinstance(fall, str):
            if fall != "back":
                raise ValueError(f"fall={fall!r}: give pixels or 'back'")
            h.back, fall = True, 0.0
        h.end, h.fall = at, fall
        return self.pose(OPEN_BEFORE[h.how], at, 0.16, "out")

    def throw(self, at: float | None = None, to: Pt = (1500, -900), spin: float = 160) -> BigHand:
        """Let go with speed (px per second): it leaves in a curve, turning."""
        at = self.end if at is None else at
        h = self._holding("throw", at)
        h.end, h.push, h.spin = at, to, spin
        return self.pose("open", at - 0.03, 0.12, "out")

    def flick(self, el: Element, at: float, speed: float = 2600, spin: float = 220, dur: float = 0.55, by: str | Pt | None = None) -> BigHand:
        """The index finger springs at `at` and sends the element out of the frame, away from the arm."""
        box = self._free(el, at)
        p = self._point(box, "pinch", by)
        near = (p[0] - self.ahead[0] * 46 * self.size, p[1] - self.ahead[1] * 46 * self.size)
        start = max(self.end, at - 0.16 - dur) if self._way else at - 0.16 - dur
        self._go(near, start, at - 0.1)
        self._go(p, max(self.end, at - 0.05), at + 0.06, "out", 0)
        self.pose("cocked", start - (0 if self._poses else 1), 0.3).pose("point", at - 0.04, 0.06, "in")
        mid = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
        self._held.append(_Held(el, "drag", at, mid, 0, False, 0, mid, end=at, push=(self.ahead[0] * speed, self.ahead[1] * speed - 500), spin=-spin if self.ahead[0] < 0 else spin))
        return self

    def tap(self, x: float, y: float, at: float, dur: float = 0.55) -> BigHand:
        """The fingertip touches (x, y) at `at`, as a button is pressed, and goes back a little."""
        back = (x - self.ahead[0] * 60 * self.size, y - self.ahead[1] * 60 * self.size)
        start = max(self.end, at - 0.12 - dur) if self._way else at - 0.12 - dur
        if math.dist(back, self._way[-1][3] if self._way else (1e9, 0)) > 1:
            self._go(back, start, at - 0.12)
            self.pose("point", start - (0 if self._poses else 1), 0.3)
        self._go((x, y), at - 0.12, at, "in", 0)
        self._go(back, at + 0.08, at + 0.3, "out", 0)
        return self

    def leave(self, at: float | None = None, dur: float = 0.5) -> BigHand:
        """Go out the way it came, with what it holds."""
        at = self.end if at is None else at
        if not self._way:
            raise ValueError(f"{self.id!r} has not come in yet")
        held = self._held[-1] if self._held and self._held[-1].end is None else None
        self._go(self._outside(self._way[-1][3], 2 * held.size if held else 0.0), at, at + dur, "in", 0)
        return self if held else self.pose("relaxed", at, 0.3)

    # -- state at a moment --------------------------------------------------------
    def where(self, t: float) -> Pt:
        """The point of the fingers in the scene at time t."""
        if (tool := self._tool(t)) is not None:
            return tool.held_at(t)
        for a, b, p, q, ease, arc in reversed(self._way):
            if t >= a:
                if t >= b:
                    return q
                u = resolve(ease)((t - a) / (b - a))
                k = arc * math.sin(math.pi * max(0.0, min(1.0, u)))
                return p[0] + (q[0] - p[0]) * u + (q[1] - p[1]) * k, p[1] + (q[1] - p[1]) * u - (q[0] - p[0]) * k
        return self._way[0][2]

    def _mix(self, t: float, late: float, get: Callable[[dict[str, Any]], Sequence[float]]) -> list[float]:
        """Something of the poses at time t; each change starts from wherever the one before had arrived."""
        now = list(get(self._poses[0][2]))
        for k, (a, b, pose, ease) in enumerate(self._poses[1:], 1):
            a, b = a + late, b + late
            if t <= a:
                break
            stop = min(t, self._poses[k + 1][0] + late) if k + 1 < len(self._poses) else t
            u = resolve(ease)(max(0.0, min(1.0, (stop - a) / (b - a))))
            now = [v + (w - v) * u for v, w in zip(now, get(pose), strict=True)]
        return now

    def angles(self, digit: str, t: float) -> tuple[float, ...]:
        # the far fingers arrive a little later: a hand does not close like a trap
        late = {"middle": 0.025, "ring": 0.05, "pinky": 0.075}.get(digit, 0.0)
        return tuple(round(v, 2) for v in self._mix(t, late, lambda p: p[digit]))

    def _anchor(self, t: float) -> Pt:
        return tuple(self._mix(t, 0.0, lambda p: ANCHORS[p["on"]]))  # type: ignore[return-value]

    def _lean(self, t: float) -> float:
        """The hand goes in front and the arm drags behind."""
        a, b = self.where(t - 0.1), self.where(t + 0.02)
        across = ((b[0] - a[0]) * self.ahead[1] - (b[1] - a[1]) * self.ahead[0]) / 0.12
        return max(-9.0, min(9.0, across * -0.006))

    def _swing(self, h: _Held, t: float) -> float:
        """Degrees of what hangs from the fingers: a damped pendulum that the movement of the hand pushes."""
        rate = 120
        if h._angles is None:
            stop, dt, a, speed = (h.end if h.end is not None else self.end + 3), 1 / rate, 0.0, 0.0
            dx, dy = h.middle[0] - h.point[0], h.middle[1] - h.point[1]
            rest = math.atan2(dx, dy) if h.hang and math.hypot(dx, dy) > 1 else 0.0
            h._angles = [0.0]
            loose = h.swing * (1.0 if h.hang or abs(dx) <= max(dy, 1) else 0.4)     # what is held by its side is held flat: it nods, it does not hang
            for k in range(max(1, round((stop - h.at) * rate))):
                now = max(h.at + 0.04, h.at + k * dt)
                x0, x1, x2 = (self.where(now + d)[0] for d in (-0.035, 0.0, 0.035))
                pull = (x2 - 2 * x1 + x0) / 0.035 ** 2 / 122 * loose
                speed += (-46 * math.sin(a - rest) + pull * math.cos(a) - 3.4 * speed) * dt
                a += speed * dt
                most = max(1e-6, 0.9 * loose)                                   # however fast the hand goes, it does not turn over
                h._angles.append(a if abs(a) < abs(rest) else rest + most * math.tanh((a - rest) / most))
        if h.swing <= 0 and not h.hang:
            return 0.0
        v = math.degrees(h._angles[max(0, min(len(h._angles) - 1, round((t - h.at) * rate)))])
        if h.end is None or h.push is not None or h.fall or h.back:
            return v
        u = max(0.0, min(1.0, (h.end - t) / 0.22))                               # it is put down straight
        return v * u * u * (3 - 2 * u)

    def _placed(self, h: _Held, t: float) -> tuple[float, float, float]:
        """x, y and turn of the point by which a thing was taken."""
        if t <= h.at:
            return (*(self.where(h.at) if h.brought else h.point), 0.0)
        if h.end is None or t < h.end:
            return (*self.where(t), self._swing(h, t)) if h.end is None or h.end > h.at else (*h.point, 0.0)
        x, y = self.where(h.end) if h.end > h.at else h.point
        turn, s = self._swing(h, h.end) if h.end > h.at else 0.0, t - h.end
        if h.push is not None:
            return x + h.push[0] * s, y + h.push[1] * s + 1500 * s * s, turn + h.spin * s
        fall = h.point[1] - y if h.back else h.fall
        if fall > 0:
            g = 5200.0
            down = math.sqrt(2 * fall / g)
            turn *= max(0.0, 1 - s / down)
            if s < down:
                return x, y + g * s * s / 2, turn
            up = (s - down) / (down * 0.7)                                       # one bounce, an eighth as high
            return x, y + fall - (fall * 0.12 * 4 * up * (1 - up) if up < 1 else 0), 0.0
        return x, y, turn

    # -- drawing ----------------------------------------------------------------
    def _path(self, name: str, fill: str, make: Callable[[float], str], duration: float) -> Path:
        """A shape that bends, or a fixed one when it never does."""
        cache: dict[float, str] = {}
        first = make(0.0)
        still = all(make(k / 15) == first for k in range(round(duration * 15) + 2))
        return Path(f"{self.id}_{name}", d=first if still else Outline(lambda t: cache.setdefault(t, make(t))), fill=fill)

    def _arm(self) -> Group:
        i, long = self.id, 2600 / self.size
        parts: list[Element] = [Path(f"{i}_arm", d=f"M-60 10C-62 -60 -72 -130 -78 -220L-90 {-long:.0f}H92L80 -220C74 -130 64 -60 62 10Z", fill=self.skin),
                                Path(f"{i}_armd", d=f"M62 10C64 -60 74 -130 80 -220L92 {-long:.0f}H56L44 -220C44 -130 48 -60 62 10Z", fill=self.dark)]
        if self.sleeve:
            dark = colour.shadow(self.sleeve, 0.35)
            parts += [Path(f"{i}_slv", d=f"M-103 -136L-132 {-long:.0f}H134L105 -136Z", fill=self.sleeve), Path(f"{i}_slvd", d=f"M105 -136L134 {-long:.0f}H66L62 -136Z", fill=dark)]
            if self.cuff:
                parts += [Path(f"{i}_cuf", d="M-92 -96Q0 -76 94 -96Q104 -98 104 -108L108 -158Q0 -138 -106 -158L-102 -108Q-102 -98 -92 -96Z", fill=self.cuff),
                          Path(f"{i}_cufd", d="M94 -96Q104 -98 104 -108L108 -158Q84 -153 62 -150L58 -89Q76 -92 94 -96Z", fill=colour.shadow(self.cuff, 0.25))]
        return Group(f"{i}_arml", rotation=Of(lambda t: -self._mix(t, 0.0, lambda p: (p.get("wrist", 0),))[0]), children=parts)

    def element(self, duration: float) -> Group:
        """The hand and everything it touches, as one Group in the coordinates of the scene. duration: seconds of the scene."""
        if not self._way and not self._tools:
            raise ValueError(f"{self.id!r} never comes in: use grab, bring, move, tap or flick")
        if not self._poses:
            self.pose("relaxed", -1)
        self._poses.sort(key=lambda p: p[0])
        i, sx = self.id, -self.size if self.flip else self.size
        far = {n: colour.mix(self.skin, self.dark, k) for n, k in (("middle", 0.55), ("ring", 0.85), ("pinky", 1.0))}
        skin = lambda n, fill: self._path(n, fill, lambda t, n=n: _skin(n, self.angles(n, t)), duration)
        shade = lambda n, side, start, deep: self._path(f"{n}d", self.dark, lambda t: _shade(n, self.angles(n, t), side, start, deep), duration)
        back = [self._arm(), *(skin(n, far[n]) for n in reversed(FINGERS[1:])), Path(f"{i}_palm", d=PALM, fill=self.skin), skin("index", self.skin), shade("index", 1, 0.3, 0.3),
                self._path("web", self.skin, lambda t: _web(self.angles("thumb", t), self.angles("index", t)), duration)]
        if any(p[2].get("tuck") for p in self._poses):                          # a thumb folded over the fingers needs an edge, or they are one blot
            press = lambda t: self._mix(t, 0.0, lambda p: (p.get("tuck", 0),))[0]
            back.append(self._path("tuck", self.dark, lambda t: _skin("thumb", self.angles("thumb", t), press(t)), duration))
        front = [skin("thumb", self.skin), shade("thumb", -1, 0.3, 0.22)]

        def tree(name: str, parts: list[Element]) -> Group:
            held = Group(f"{i}_{name}o", x=Of(lambda t: -self._anchor(t)[0]), y=Of(lambda t: -self._anchor(t)[1]), children=parts)
            return Group(f"{i}_{name}", x=Of(lambda t: self.where(t)[0]), y=Of(lambda t: self.where(t)[1]), rotation=Of(self._turn),
                         children=[Group(f"{i}_{name}s", scale_x=sx, scale_y=self.size, finish=self.finish, children=[held])])

        def carried(k: int, h: _Held) -> Group:
            return Group(f"{i}_it{k}", x=Of(lambda t: self._placed(h, t)[0]), y=Of(lambda t: self._placed(h, t)[1]), rotation=Of(lambda t: self._placed(h, t)[2]),
                         children=[Group(f"{i}_it{k}o", x=-h.point[0], y=-h.point[1], children=[h.el])])

        things = [(h.how == "drag", carried(k, h)) for k, h in enumerate(self._held)]
        return Group(i, children=[*(g for under, g in things if under), *(e for k in self._tools for e in k.under(duration)), tree("back", back), *(g for under, g in things if not under),
                                  *(e for k in self._tools for e in k.body(duration)), tree("front", front)])


def _between(a: Pt, b: Pt) -> Pt:
    return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2


# in the hand: where the pads meet, the hollow of the whole hand, and the fingertip that points
ANCHORS: dict[str, Pt] = {
    "hand": (15.0, 160.0),
    "pinch": _between(_tip("index", POSES["pinch"]["index"]), _tip("thumb", POSES["pinch"]["thumb"])),
    "grip": _between(_tip("index", POSES["grip"]["index"]), _tip("thumb", POSES["grip"]["thumb"])),
    "tip": _tip("index", POSES["point"]["index"]),
}
