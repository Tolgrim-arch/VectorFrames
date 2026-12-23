"""The face of the ShapeGuys: eyes, pupils and brows that are a set of numbers, so that any expression turns into any other.

An eye is a disc (or a rounded square) that two straight lids cut; the pupil is cut by the same lids. Shut, it becomes one line that bends up (joy) or down (calm).
Lids are never curved inwards: a bite in the white of an eye reads as a damaged drawing, not as a feeling. Everything is measured in eye radii.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, fields
from typing import Any

Two = Any                                                                       # a number, or (left eye, right eye) as they are seen on the screen
NOTHING = "M0 0"


@dataclass(frozen=True)
class Mood:
    """One expression. Pairs are (left, right) of the screen."""

    open: Two = 1.0        # the upper lid: 1 up, 0.5 half way, 0 shut
    low: Two = 0.0         # the lower lid, 0 to 0.5
    tilt: Two = 0.0        # degrees of the upper lid: positive goes down towards the nose (anger), negative away from it (sorrow)
    shut: Two = -0.35      # the line of a shut eye: 1 an arch (joy), 0 straight, -1 a cup (calm)
    size: Two = 1.0
    tall: Two = 1.0
    pupil: Two = 0.5       # its radius, in eye radii
    brow: Two = 0.0        # how much the brow goes up, in eye radii
    slant: Two = 0.0       # degrees: positive goes down towards the nose
    bend: Two = 0.22       # how arched it is
    look: tuple[float, float] = (0.0, 0.0)   # where the eyes go by themselves when nobody says where to look
    kind: str = ""         # another drawing in the place of the eyes: wince, cross, heart, star
    energy: float = 1.0    # how lively the body is while it lasts
    sink: float = 0.0      # how much the body lowers and widens (negative: grows)
    lean: float = 0.0      # degrees
    shake: float = 0.0     # trembling, 0 to 1
    sign: str = ""         # what `feel(..., sign=True)` puts beside the head


M = Mood
MOODS: dict[str, Mood] = {
    "neutral": M(brow=0.16, bend=0.34),
    "happy": M(open=0, shut=0.8, brow=0.3, bend=0.5, energy=1.5, sink=-0.02),
    "joyful": M(size=1.12, pupil=0.62, low=0.14, brow=0.6, bend=0.6, energy=2.0, sink=-0.04, sign="sparkle"),
    "laughing": M(open=0, shut=1.1, brow=0.62, bend=0.62, slant=-8, energy=2.6, sink=0.03, sign="sparkle"),
    "content": M(open=0, shut=-0.75, brow=0.12, bend=0.4, energy=0.8),
    "relieved": M(open=0, shut=-0.6, brow=0.42, slant=-12, bend=0.4, energy=0.6, sink=0.04),
    "proud": M(open=0.42, low=0.06, brow=0.42, bend=0.45, look=(0, -0.2), energy=0.8, sink=-0.06, lean=-3),
    "sly": M(open=(0.46, 0.56), low=0.16, tilt=8, brow=(-0.12, 0.5), slant=(14, -6), bend=(0.05, 0.5), look=(0.75, 0.1), energy=0.8, lean=4),
    "cool": M(open=0.5, pupil=0.52, brow=(0.0, 0.34), slant=(4, -9), bend=0.05, energy=0.7, lean=-3),
    "bored": M(open=0.44, brow=-0.18, bend=0.0, look=(0, 0.1), energy=0.35, sink=0.05),
    "tired": M(open=0.32, tilt=-6, brow=-0.05, slant=-12, bend=0.1, look=(0, 0.35), energy=0.3, sink=0.08, sign="sweat"),
    "sleepy": M(open=(0.2, 0.3), brow=(-0.05, 0.1), slant=-8, look=(0, 0.6), energy=0.3, sink=0.09, sign="zzz"),
    "asleep": M(open=0, shut=-0.8, brow=-0.12, slant=-6, energy=0.55, sink=0.1, lean=5, sign="zzz"),
    "sad": M(open=0.66, tilt=-18, pupil=0.54, brow=0.12, slant=-24, bend=0.12, look=(0, 0.55), energy=0.35, sink=0.08),
    "crying": M(open=0.5, tilt=-20, low=0.12, pupil=0.56, brow=0.2, slant=-32, bend=0.1, look=(0, 0.4), energy=0.5, sink=0.1, shake=0.3, sign="tears"),
    "pleading": M(size=1.18, pupil=0.74, tilt=-8, open=0.92, brow=0.36, slant=-30, bend=0.2, look=(0, -0.35), energy=0.6, sink=0.05),
    "worried": M(open=0.9, tilt=-10, pupil=0.4, brow=0.22, slant=-20, bend=0.2, energy=1.1, sink=0.03, sign="sweat"),
    "afraid": M(size=1.14, tall=1.04, pupil=0.26, brow=0.42, slant=-26, bend=0.1, energy=1.2, sink=0.08, shake=0.7, sign="sweat"),
    "surprised": M(size=1.14, tall=1.12, pupil=0.4, brow=0.72, bend=0.6, sink=-0.06, sign="exclaim"),
    "shocked": M(size=1.3, tall=1.2, pupil=0.2, brow=0.62, bend=0.5, sink=-0.1, shake=0.25, sign="exclaim"),
    "angry": M(open=0.64, tilt=24, pupil=0.46, brow=-0.25, slant=26, bend=0.0, energy=0.8, sink=0.03, lean=2, sign="anger"),
    "furious": M(open=0.52, low=0.14, tilt=27, pupil=0.34, brow=-0.5, slant=33, bend=0.0, energy=1.2, sink=0.05, shake=1.0, sign="steam"),
    "annoyed": M(open=0.46, tilt=5, brow=(-0.3, -0.05), slant=(12, 4), bend=0.0, look=(0.5, -0.3), energy=0.5, sink=0.02, sign="anger"),
    "suspicious": M(open=(0.3, 0.42), low=0.24, brow=(-0.3, 0.05), slant=(10, 2), bend=0.05, look=(0.8, 0.0), energy=0.4, lean=5),
    "sceptical": M(open=(0.46, 0.92), brow=(-0.25, 0.68), slant=(8, -8), bend=(0.0, 0.6), look=(0.15, 0.0), energy=0.6, lean=-4, sign="question"),
    "curious": M(open=(0.92, 1), size=(1.0, 1.16), pupil=0.58, brow=(0.12, 0.62), slant=(-4, -8), bend=0.45, energy=1.2, lean=7, sign="question"),
    "thinking": M(open=0.84, brow=(-0.1, 0.5), slant=(8, -10), bend=(0.1, 0.45), look=(0.6, -0.85), energy=0.7, lean=4, sign="dots"),
    "confused": M(size=(0.84, 1.16), pupil=(0.5, 0.36), brow=(-0.06, 0.5), slant=(-20, 12), bend=(0.1, 0.4), energy=0.8, lean=9, sign="question"),
    "determined": M(open=0.72, low=0.07, tilt=13, pupil=0.52, brow=-0.12, slant=17, bend=0.0, energy=1.0, sink=-0.03),
    "in_love": M(kind="heart", size=1.12, brow=0.55, bend=0.55, energy=1.7, sink=-0.03, sign="hearts"),
    "starstruck": M(kind="star", size=1.16, brow=0.66, bend=0.55, energy=1.8, sink=-0.05, sign="sparkle"),
    "dizzy": M(kind="cross", brow=(0.3, 0.05), slant=(-12, -4), energy=1.3, sink=0.08, lean=-6, sign="stars"),
    "hurt": M(kind="wince", brow=-0.02, slant=14, bend=0.0, energy=0.6, sink=0.1, shake=0.25),
    "winking": M(open=(1, 0), shut=0.75, pupil=0.55, brow=(0.45, 0.05), bend=0.5, energy=1.3, lean=5, sign="sparkle"),
    "embarrassed": M(open=0.7, low=0.1, brow=0.26, slant=-18, look=(-0.75, 0.55), energy=0.7, sink=0.07, lean=-5, sign="sweat"),
    "disgusted": M(open=(0.36, 0.5), low=(0.26, 0.18), tilt=6, pupil=0.42, brow=(-0.3, 0.12), slant=(16, 4), bend=0.0, look=(0.6, 0.15), energy=0.4, sink=0.03, lean=-8),
}
KINDS = ("wince", "cross", "heart", "star")
_NUM = [f.name for f in fields(Mood) if f.name not in ("look", "kind", "sign", "energy", "sink", "lean", "shake")]
_BODY = ("energy", "sink", "lean", "shake")


@dataclass
class Eye:
    """One eye at one instant: all numbers."""

    open: float
    low: float
    tilt: float
    shut: float
    size: float
    tall: float
    pupil: float
    brow: float
    slant: float
    bend: float


@dataclass
class Face:
    eyes: tuple[Eye, Eye]
    look: tuple[float, float]
    kinds: dict[str, float]       # how much of each special drawing is there, 0 to 1
    energy: float
    sink: float
    lean: float
    shake: float


def _side(v: Any, i: int) -> float:
    return float(v[i] if isinstance(v, (tuple, list)) else v)


def still(m: Mood) -> Face:
    return Face(tuple(Eye(*(_side(getattr(m, k), i) for k in _NUM)) for i in (0, 1)), m.look, {m.kind: 1.0} if m.kind else {}, *(getattr(m, k) for k in _BODY))


def between(a: Face, b: Face, u: float, over: float) -> Face:
    """From a to b. `u` goes from 0 to 1; `over` is the same with a little overshoot, for brows and sizes, which are light."""
    if u <= 0:
        return a
    m = lambda p, q, w=u: p + (q - p) * w
    eyes = []
    for p, q in zip(a.eyes, b.eyes, strict=True):
        e = Eye(*(m(getattr(p, k), getattr(q, k), over if k in ("size", "tall", "brow", "slant", "bend") else u) for k in _NUM))
        if p.open < 0.1 <= q.open or q.open < 0.1 <= p.open:                    # a shut eye does not change its line while it opens or before it is shut
            e.shut = q.shut if q.open < 0.1 else p.shut
        eyes.append(e)
    kinds = {k: m(a.kinds.get(k, 0.0), b.kinds.get(k, 0.0)) for k in {*a.kinds, *b.kinds}}
    return Face(tuple(eyes), (m(a.look[0], b.look[0]), m(a.look[1], b.look[1])), kinds, *(m(getattr(a, k), getattr(b, k)) for k in _BODY))


# ----------------------------------------------------------------------------- the outline of an eye
def _lids(e: Eye, r: float) -> tuple[float, float, float]:
    """The height of the upper lid at the centre, its slope (right eye of the screen: mirrored by the caller) and the height of the lower lid."""
    o = max(0.0, min(1.0, e.open))
    low = r * (1 - 2 * max(e.low, 0.3 * (1 - o) ** 2))
    if o > 0.985:
        top = -r * 1.6                                                          # away from the eye, whatever its slope
        top += (1 - o) / 0.015 * (r * 0.6)
    else:
        top = -r + (1 - o / 0.985) * (low + r)
    slope = math.tan(math.radians(e.tilt))
    room = max(0.0, low - max(top, -r)) / r * 0.8
    return top, max(-room, min(room, slope)), low


def _chord(cx: float, cy: float, r: float, y: float, slope: float) -> tuple[float, float] | None:
    """The angles (left, right) at which the line y + slope * x crosses a circle; None if it does not."""
    k = math.hypot(1, slope)
    d = (y + slope * cx - cy) / k                                              # signed distance from the centre: negative above it
    if abs(d) >= r:
        return None
    foot, half = math.atan2(1, -slope), math.acos(d / r)                       # the direction of the normal that looks down
    return foot + half, foot - half


def disc(cx: float, cy: float, r: float, top: float, slope: float, low: float) -> str:
    """A circle between two lids: always the commands M A A L A A Z (as arcs), so that the shape can move."""
    a, b = _chord(cx, cy, r, top, slope), _chord(cx, cy, r, low, 0.0)
    k = math.hypot(1, slope)
    if (a is None and (top + slope * cx - cy) / k >= r) or (b is None and low <= cy - r) or r <= 0.05:
        return NOTHING
    al, ar = a or (1.5 * math.pi, -0.5 * math.pi)
    bl, br = b or (math.pi / 2, math.pi / 2)
    turn = lambda v: (v + math.pi) % math.tau - math.pi
    ar, br, al, bl = turn(ar), turn(br), al % math.tau, bl % math.tau           # the right side goes from -180 to 180, the left one from 0 to 360
    if br < ar or bl > al:
        return NOTHING                                                         # one lid has reached the other
    at = lambda v: f"{cx + r * math.cos(v):.2f} {cy + r * math.sin(v):.2f}"
    mid = (ar + br) / 2, (bl + al) / 2
    arc = lambda v: f"A{r:.2f} {r:.2f} 0 0 1 {at(v)}"
    return f"M{at(ar)}{arc(mid[0])}{arc(br)}L{at(bl)}{arc(mid[1])}{arc(al)}Z"


def block(cx: float, cy: float, r: float, top: float, slope: float, low: float, corner: float = 0.42) -> str:
    """A rounded square between two lids, always with the same number of points."""
    if r <= 0.05:
        return NOTHING
    c, pts = r * corner, []
    for k, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        for j in range(6):
            v = math.radians(-90 + 90 * k + 18 * j)
            pts.append((cx + sx * (r - c) + c * math.cos(v), cy + sy * (r - c) + c * math.sin(v)))
    count = len(pts) + 4
    for inside in (lambda p: p[1] - top - slope * p[0], lambda p: low - p[1]):
        out = []
        for p, q in zip(pts, pts[1:] + pts[:1], strict=True):
            a, b = inside(p), inside(q)
            if a >= 0:
                out.append(p)
            if (a >= 0) != (b >= 0):
                u = a / (a - b)
                out.append((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u))
        pts = out
        if len(pts) < 3:
            return NOTHING
    pts += [pts[-1]] * (count - len(pts))
    return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"


def white(e: Eye, r: float, mirrored: bool, square: bool) -> str:
    top, slope, low = _lids(e, r)
    return (block if square else disc)(0, 0, r, top, -slope if mirrored else slope, low)


def pupil(e: Eye, r: float, look: tuple[float, float], mirrored: bool, square: bool) -> str:
    """It touches the edge when it looks to one side, never leaves the eye, and the lids cut it too, but at least half of it is always seen."""
    top, slope, low = _lids(e, r)
    slope = -slope if mirrored else slope
    p, (x, y) = r * e.pupil, look
    far = math.hypot(x, y)
    if far > 1:
        x, y = x / far, y / far
    room = (r - p) * 0.94
    x, y = x * room, y * room

    def seen(px: float) -> float | None:
        """The height nearest to the wanted one at which the pupil shows, if there is any."""
        py = min(max(y, top + slope * px + 0.12 * p), low - 0.12 * p)
        return py if py >= top + slope * px and (abs(px) <= room if square else math.hypot(px, py) <= room + 1e-6) else None

    if (py := seen(x)) is None:                                                # the lid is too low there: it goes as far as it can
        a, b = 0.0, 1.0
        for _ in range(16):
            m = (a + b) / 2
            a, b = (m, b) if seen(x * m) is not None else (a, m)
        x = x * a
        py = seen(x)
        if py is None:                                                         # nearly shut
            py = min(max(y, top), low)
    return (block if square else disc)(x, py, p, top, slope, low)


def lid_line(e: Eye, r: float) -> str:
    """The line of a shut eye."""
    k, w = e.shut, r * (0.86 - 0.08 * abs(e.shut))
    y = r * (0.36 + 0.24 * k)                                                  # an arch sits lower than it peaks, so the eye stays in its place
    return f"M{-w:.2f} {y:.2f}Q0 {y - 1.7 * k * r:.2f} {w:.2f} {y:.2f}"


def brow_line(e: Eye, r: float, mirrored: bool) -> str:
    """The brow with its turn already in the numbers, over the upper edge of the eye."""
    a = math.radians(-e.slant if mirrored else e.slant)
    y = -r * (e.size * e.tall * (0.62 + 0.38 * min(1.0, max(0.0, e.open) * 1.7)) + 0.52 + e.brow)   # it comes down with the lid
    w, c, s = r * 0.84, math.cos(a), math.sin(a)
    put = lambda px, py: f"{px * c - py * s:.2f} {y + px * s + py * c:.2f}"
    return f"M{put(-w, 0)}Q{put(0, -2 * r * 0.42 * e.bend)} {put(w, 0)}"


# ----------------------------------------------------------------------------- special eyes and mouths
def star(r: float, inner: float = 0.5, n: int = 5, turn: float = -90, round_: float = 0.12) -> str:
    from vectorframes.drawing import soft

    return soft([(k * math.cos(v), k * math.sin(v)) for j in range(2 * n) for k, v in ((r * (inner if j % 2 else 1), math.radians(turn + 180 * j / n)),)], r * round_)


def heart(r: float) -> str:
    p = lambda *v: " ".join(f"{r * x:.2f}" for x in v)
    return f"M{p(0, 0.92)}C{p(-0.35, 0.6, -1.08, 0.2, -1.08, -0.32)}C{p(-1.08, -0.98, -0.28, -1.08, 0, -0.48)}C{p(0.28, -1.08, 1.08, -0.98, 1.08, -0.32)}C{p(1.08, 0.2, 0.35, 0.6, 0, 0.92)}Z"


def special(kind: str, r: float, mirrored: bool) -> tuple[str, bool]:
    """(path, is it a line?)"""
    if kind == "heart":
        return heart(r * 0.92), False
    if kind == "star":
        return star(r * 1.1), False
    k = r * 0.62
    if kind == "cross":
        return f"M{-k:.2f} {-k:.2f}L{k:.2f} {k:.2f}M{k:.2f} {-k:.2f}L{-k:.2f} {k:.2f}", True
    s = -1 if mirrored else 1
    return f"M{-s * r * .72:.2f} {-r * .52:.2f}L{s * r * .62:.2f} 0L{-s * r * .72:.2f} {r * .52:.2f}", True


# name: half width, curve (positive smiles), how open, up to 1. In eye radii.
MOUTHS: dict[str, tuple[float, float, float]] = {
    "smile": (0.55, 0.42, 0.0), "grin": (0.62, 0.3, 0.75), "flat": (0.42, 0.0, 0.0), "frown": (0.5, -0.42, 0.0), "oh": (0.2, 0.0, 0.7), "laugh": (0.8, 0.34, 1.25), "small": (0.24, 0.2, 0.0),
}


def mouth(shape: Sequence[float], r: float) -> str:
    w, c, o = (r * v for v in shape)
    top, low = 2 * c - o * 0.7 * (1 if shape[1] <= 0 else 0), 2 * c + o * 1.35
    lift = -c * 0.6
    return f"M{-w:.2f} {lift:.2f}Q0 {lift + top:.2f} {w:.2f} {lift:.2f}Q0 {lift + low:.2f} {-w:.2f} {lift:.2f}Z"
