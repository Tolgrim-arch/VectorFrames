"""Animals on four legs for the style vector-irasutoya: dogs, cats, rabbits, foxes, cows, pigs and horses, seen from the side with the face towards us.

    toby = Pet("toby", "shiba", x=200, y=1500, size=1.4).walk(700, at=0.3).sit(at=4).wag(at=4.2)
    misu = Pet("misu", "calico", x=900, side=-1).crouch().pounce(500, at=1.5)
    nube = Pet("nube", "lop", x=300).walk(800)                                # a rabbit hops, it does not walk

(x, y) is the floor under the middle of the body and `side` where it looks (1 right, -1 left). At the same `size` it has the real scale next to an `Irasuto`:
a dog is about 310 px tall when a person is 680. Feelings, gaze and talk are those of `Irasuto`; in `gaze(1, 0)`, 1 is always ahead of the animal.
Every breed is a row of BREEDS and every body a row of BODIES: a new animal is data, not code.

How it works: hips, chest, head and the four feet are points that depend on the time; the legs are solved between them and a planted foot does not slide.
The body is a chain of flat round pieces of one colour, so it bends without visible joints.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import partial
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim
from vectorframes.drawing import curve, place, soft
from vectorframes.elements import Element, Ellipse, Group, Path
from vectorframes.faces import one_of, total
from vectorframes.finish import Finish
from vectorframes.gait import GRAVITY, Fn, ease
from vectorframes.irasuto import EYE, FEELINGS3, WHITE_LINE, Irasuto, ink, pale
from vectorframes.irasuto_views import view_of, x_of

Q = "corner"
TAU = 2 * math.pi
Pose = dict[str, float]
FEET = ("bf", "bn", "ff", "fn")                                               # back far, back near, front far, front near


@dataclass(frozen=True)
class Build:
    """The body of a species at size 1, facing right. Points are (x, y) from the floor, y negative upwards."""

    hip: tuple[float, float]
    chest: tuple[float, float]
    r: tuple[float, float, float]                  # half thickness at the rump, the middle and the chest
    back: tuple[float, float, float]               # thigh, shin, and from the hock to the toes
    front: tuple[float, float]                     # upper arm, forearm
    leg: tuple[float, float]                       # half thickness of a back and a front leg at the top
    paw: float                                     # half length of a paw
    head: tuple[float, float, float]               # from the chest to the middle of the eyes, and its scale
    heel: float = 14                               # angle of the hock at rest: 0 stands over the toes, 90 lies on the floor
    arch: float = 0                                # how round the back is
    tail: tuple[float, float, float] = (150, 12, 26)     # length, half thickness at the base and at the tip
    steps: tuple[float, float, float] = (128, 215, 400)  # px that it advances in a cycle of walk, trot and run
    speed: tuple[float, float, float] = (165, 400, 820)  # px per second


BODIES: dict[str, Build] = {
    "dog": Build((-72, -126), (58, -130), (43, 42, 49), (46, 43, 32), (52, 54), (27, 21), 21, (40, -92, 0.62), tail=(118, 13, 10)),
    "cat": Build((-62, -98), (50, -98), (35, 33, 35), (37, 34, 25), (38, 39), (22, 16), 17, (38, -72, 0.53), heel=16, tail=(178, 11, 9), steps=(108, 180, 370), speed=(135, 340, 800)),
    "rabbit": Build((-32, -56), (34, -62), (50, 44, 34), (40, 36, 34), (26, 28), (28, 13), 13, (34, -70, 0.47), heel=74, arch=12, tail=(20, 19, 19), steps=(170, 230, 330), speed=(230, 420, 760)),
    "cow": Build((-132, -252), (112, -248), (88, 88, 90), (90, 84, 62), (105, 107), (46, 33), 31, (104, -112, 0.84), heel=8, tail=(170, 9, 7), steps=(225, 330, 560), speed=(190, 480, 900)),
    "pig": Build((-70, -98), (62, -98), (64, 68, 64), (36, 34, 22), (38, 39), (27, 22), 17, (54, -34, 0.66), heel=10, tail=(96, 9, 8), steps=(110, 180, 320), speed=(135, 340, 640)),
    "horse": Build((-122, -341), (112, -343), (74, 68, 78), (120, 112, 96), (152, 158), (43, 30), 28, (122, -176, 0.8), heel=7, tail=(230, 14, 10), steps=(300, 470, 860), speed=(290, 700, 1450)),
    "fox": Build((-68, -116), (54, -118), (36, 34, 39), (43, 40, 30), (47, 49), (22, 16), 18, (40, -84, 0.56), tail=(176, 16, 9), speed=(165, 400, 850)),
}

CREAM, DARK = "#fff6ea", "#4a3a36"
# species, coat: base, and what it has besides. ears: point big floppy long lop curly. tail: curl plume whip stub puff brush pompom. `body` changes the build
BREEDS: dict[str, dict[str, Any]] = {
    "shiba": {"kind": "dog", "coat": "#e2a35e", "belly": CREAM, "socks": CREAM, "mask": CREAM, "ears": "point", "tail": "curl", "spots": CREAM},
    "retriever": {"kind": "dog", "coat": "#e9c07c", "belly": "#f6dcaa", "ears": "floppy", "ear": "#cf9a52", "tail": "plume"},
    "corgi": {"kind": "dog", "coat": "#e6a45c", "belly": CREAM, "socks": CREAM, "mask": CREAM, "blaze": CREAM, "ears": "big", "tail": "stub", "body": {"short": 0.56, "long": 1.12}},
    "dachshund": {"kind": "dog", "coat": "#9a6240", "belly": "#c98d5a", "socks": "#c98d5a", "mask": "#dba873", "ears": "floppy", "ear": "#744730", "tail": "whip", "body": {"short": 0.46, "long": 1.42, "thin": 0.84}},
    "poodle": {"kind": "dog", "coat": "#d9b9a0", "ears": "curly", "ear": "#c9a085", "tail": "pompom", "curls": "#e6cdb8"},
    "husky": {"kind": "dog", "coat": "#8b96a5", "belly": "#ffffff", "socks": "#ffffff", "mask": "#ffffff", "ears": "point", "tail": "curl", "eyes": "#3d7fb8"},
    "dalmatian": {"kind": "dog", "coat": "#ffffff", "ears": "floppy", "ear": DARK, "tail": "whip", "dots": DARK},
    "tabby": {"kind": "cat", "coat": "#efb26c", "belly": CREAM, "socks": CREAM, "stripes": "#cf8638"},
    "grey": {"kind": "cat", "coat": "#a9a5a4", "belly": "#f1eeea", "stripes": "#85807f"},
    "black": {"kind": "cat", "coat": "#4b464c", "eyes": "#f4c944", "mask": "#6a646b"},
    "white": {"kind": "cat", "coat": "#ffffff"},
    "calico": {"kind": "cat", "coat": "#fffaf2", "saddle": (("#e8a052", (1, 2), (0.5, 0.62)), ("#4f4648", (4, 5), (0.6, 0.42))), "patch": ("#e8a052", "#4f4648"), "tailtip": "#4f4648"},
    "siamese": {"kind": "cat", "coat": "#f1e2cd", "points": "#6e5348", "eyes": "#3f86c4"},
    "tuxedo": {"kind": "cat", "coat": "#454047", "belly": "#ffffff", "socks": "#ffffff", "mask": "#ffffff", "blaze": "#ffffff", "tailtip": "#ffffff"},
    "bunny": {"kind": "rabbit", "coat": "#ffffff", "ears": "long"},
    "hare": {"kind": "rabbit", "coat": "#c99e72", "belly": CREAM, "ears": "long"},
    "lop": {"kind": "rabbit", "coat": "#d9b48c", "belly": CREAM, "ears": "lop", "ear": "#b88a5e"},
    "dutch": {"kind": "rabbit", "coat": "#ffffff", "rear": "#8a7f7c", "ears": "long", "ear": "#8a7f7c", "patch": ("#8a7f7c", "#8a7f7c")},
    "red_fox": {"kind": "fox", "coat": "#ec9a4a", "belly": CREAM, "mask": CREAM, "socks": "#5a3a2c", "ears": "big", "tail": "brush", "tailtip": CREAM},
    "holstein": {"kind": "cow", "coat": "#ffffff", "blots": DARK, "saddle": ((DARK, (2, 3), (0.5, 0.58)), (DARK, (5, 6), (0.4, 0.24))), "patch": (DARK, DARK), "ear": DARK, "muzzle": "#f6bcb4", "hoof": "#5b4a45", "tail": "tuft", "tuft": DARK, "horns": "#efe0bd", "udder": "#f6bcb4"},
    "jersey": {"kind": "cow", "coat": "#c98f5a", "ear": "#a56f40", "muzzle": "#f3dcc0", "hoof": "#4a3a36", "tail": "tuft", "tuft": "#6b4630", "horns": "#efe0bd", "udder": "#f0b8ae"},
    "pig": {"kind": "pig", "coat": "#f8bfc0", "muzzle": "#ee9ba2", "hoof": "#b9747a", "tail": "corkscrew"},
    "black_pig": {"kind": "pig", "coat": "#5a5156", "muzzle": "#c58d92", "hoof": "#3a3236", "tail": "corkscrew"},
    "bay": {"kind": "horse", "coat": "#a9683d", "mane": "#3d2c28", "muzzle": "#c79168", "blaze": "#fff6ea", "hoof": "#3a2f2d", "socks": "#4d3630", "tail": "hair"},
    "palomino": {"kind": "horse", "coat": "#e4b469", "mane": "#fff3d6", "muzzle": "#f3d9a8", "socks": "#fffaf0", "hoof": "#8a7460", "tail": "hair"},
    "white_horse": {"kind": "horse", "coat": "#ffffff", "mane": "#d5d3d6", "muzzle": "#f3d8d4", "hoof": "#8b8587", "tail": "hair"},
}
HOOFED = ("cow", "pig", "horse")
CHIN = {"cow": 126, "horse": 150}                                             # how far the chin is under the eyes
FIRST = {"cow": "holstein", "horse": "bay", "dog": "shiba", "cat": "tabby", "rabbit": "bunny", "fox": "red_fox"}
EXTRA4 = ("collar", "bell", "bow", "scarf", "glasses", "crown", "cap", "beanie")
POSTURES = ("stand", "sit", "lie", "sleep", "bow", "crouch", "beg", "sniff")
NOT_FOR = {"cow": ("sit", "bow", "crouch", "beg", "paw", "push", "scratch", "wash", "dig"), "horse": ("sit", "bow", "crouch", "push", "scratch", "wash", "dig"), "pig": ("beg", "crouch", "paw", "push", "scratch", "wash")}
ACTS = ("paw", "push", "wag", "shake", "scratch", "wash", "dig")
GAITS = ("walk", "trot", "run", "hop", "stalk")
# rotation of the ears (positive: back and down), and how the tail feels: lift in degrees, times per second and size of its swing
MOODS: dict[str, tuple[float, float, float, float]] = {
    **dict.fromkeys(("happy", "joyful", "laugh", "excited", "dazzled", "in_love", "flirty", "moved", "blerp", "delighted", "wink", "smug", "sheepish", "relieved", "greedy", "hungry"), (-4, 14, 3.2, 1.0)),
    **dict.fromkeys(("curious", "surprised", "determined", "awestruck"), (-8, 10, 0.8, 0.4)), **dict.fromkeys(("sad", "worried", "crying", "embarrassed", "gloomy", "tired", "blushing", "pleading", "exhausted", "dejected", "queasy", "flushed", "sombre", "vacant", "bored", "speechless"), (30, -42, 0.5, 0.25)),
    **dict.fromkeys(("scared", "panicked", "shivering"), (46, -70, 6, 0.12)), **dict.fromkeys(("angry", "furious", "annoyed", "disgusted", "stern", "enraged", "seething", "grumpy", "sinister", "cackling"), (38, 0, 1.6, 0.8)), "asleep": (14, -20, 0.3, 0.1),
}


def _mix(a: Pose, b: Pose, w: float) -> Pose:
    return a if w <= 0 else b if w >= 1 else {k: v + (b[k] - v) * w for k, v in a.items()}


def _polar(x: float, y: float, r: float, deg: float) -> tuple[float, float]:
    """The point at r px in a direction: 0 ahead, 90 up."""
    return x + r * math.cos(math.radians(deg)), y - r * math.sin(math.radians(deg))


def _joint(a: tuple[float, float], z: tuple[float, float], one: float, two: float, bend: int) -> tuple[tuple[float, float], tuple[float, float]]:
    """The knee between two points, and the end that the leg really reaches. bend 1: the knee points ahead."""
    dx, dy = z[0] - a[0], z[1] - a[1]
    far = math.hypot(dx, dy) or 1.0
    d = min(max(far, abs(one - two) + 1), one + two - 0.1)
    base, k = math.atan2(dy, dx), math.acos(max(-1.0, min(1.0, (one * one + d * d - two * two) / (2 * one * d))))
    end = z if d == far else (a[0] + dx * d / far, a[1] + dy * d / far)
    return (a[0] + one * math.cos(base - bend * k), a[1] + one * math.sin(base - bend * k)), end


class Beast(Irasuto):
    """What `Pet` and `Bird` share: which way they look, moods, and bodies made of chains."""

    def _face_to(self, side: int, at: float) -> Any:
        if side != self.turns[-1][1]:
            self.turns.append((at if at > 0 else -1.0, side))
        return self

    def look_back(self, at: float) -> Any:
        """Turn round to the other side."""
        return self._face_to(-self.turns[-1][1], at)

    def facing(self, to: Any, at: float = 0.0, profile: bool = False, *, until: float | None = None, mutual: bool = False) -> Any:
        """Turn to "left" or "right", or to who or what they look at, as people do: dog.facing(ana, at=2). They are always seen from the side, so profile changes nothing."""
        before = self.turns[-1][1]
        if isinstance(to, str):
            view = view_of(to, "left" if before < 0 else "right")
            if not view.endswith(("left", "right")):
                raise ValueError(f"{self.id!r} is an animal, always seen from the side: use left, right, or who they look at")
            side = 1 if view.endswith("right") else -1
        else:
            side = (1 if to > 0 else -1) if isinstance(to, (int, float)) and 0 < abs(to) <= 1 else 1 if x_of(to)(at) >= x_of(self)(at) else -1
        self._face_to(side, at)
        if until is not None:
            self._face_to(before, until)
        if mutual:
            to.facing(self, at, profile, until=until)
        return self

    def _flip(self, t: float) -> float:
        """1 right, -1 left; in between it is a piece of paper that turns over."""
        now = float(self.turns[0][1])
        for at, s in self.turns[1:]:
            now += (s - now) * (1.0 if at < 0 else ease((t - at + 0.06) / 0.2))
        return now if abs(now) > 0.06 else 0.06

    def _part(self, name: str, kids: list[Element], brush: int, ride: Callable[[Pose], tuple[float, float, float]], half: float, fine: float = 1.0) -> Group:
        """A piece with its own chalk. The filter rides on the point and the angle that `ride` reads from the pose, and the drawing inside undoes it: so the grain and
        the ragged edge stay on the body. Without it the body slides under a still grain, and its outline boils. half: how far from that point the piece reaches."""
        i, at = f"{self.id}_{name}", lambda k, s: Fn(lambda t: s * ride(self.state(t))[k])
        inner = Group(f"{i}_still", rotation=at(2, -1), children=[Group(f"{i}_undo", x=at(0, -1), y=at(1, -1), children=kids)])
        g = Group(i, x=at(0, 1), y=at(1, 1), rotation=at(2, 1), children=[inner], finish=self._brush(brush, fine))
        g._area = (-half, -half, 2 * half, 2 * half)
        return g

    def _can(self, name: str) -> None:
        """Raises if this animal does not do that."""

    def anchor(self, name: str, t: float | None = None) -> Any:
        raise ValueError(f"anchor() knows the body of people. For {self.id!r} use where(figure, id, t) or extent(figure, t) of vectorframes.anchor, with figure = {self.id}.element(seconds)")

    def fit(self, width: float, height: float, shot: str | None = None, *, x: float | None = None) -> Any:
        """Place and size them for a picture of these measures, on their floor, with air around: cat.fit(720, 720). Only the whole body: for a close-up, give x, y and size. Say it before the walks, the jumps and the flights, that are measured from here."""
        one_of(shot or "full", ("full",), "shot")
        if any(getattr(self, way, None) for way in ("trips", "leaps", "flights")):
            raise ValueError(f"{self.id}.fit() goes before it walks, jumps or flies: those are measured from where it is")
        self.x, self.y = 0.0, 0.0
        self._sized(1.0)
        x0, y0, x1, _ = self._seen_box()
        self._sized(min(width * 0.8 / (x1 - x0), height * 0.8 / -y0))
        self.x = (width / 2 if x is None else x) - (x0 + x1) / 2 * self.size
        self.y = height * 0.9 - max(0.0, height * 0.8 + y0 * self.size) / 2                       # a low animal is not left at the bottom of a tall picture
        return self

    def _sized(self, size: float) -> None:
        self.size = size

    def _seen_box(self) -> Any:
        from vectorframes.anchor import extent

        return extent(self.element(1.0), 0.0)

    @property
    def height(self) -> float:
        """Px from the floor to the highest point, at the beginning."""
        return self.y - self._seen_box()[1] if not isinstance(self.y, Anim) else 0.0

    def _act(self, name: str, at: float, until: float | None, long: float) -> Any:
        self._can(name)
        self.acts.append((name, at, until if until is not None else at + long))
        return self

    def _mood(self, t: float) -> tuple[float, float, float, float]:
        rest = (0.0, 0.0, 0.45, 0.35)
        rows = self._rows()
        name = {id(r): n for n, r in FEELINGS3.items()}
        out = rest
        for n, (at, r) in enumerate(rows):
            now = MOODS.get(self._names.get(at, name.get(id(r), "")), rest)
            w = 1.0 if n == 0 else ease((t - at) / 0.25)
            out = tuple(a + (b - a) * w for a, b in zip(out, now, strict=True))
        return out                                                             # type: ignore[return-value]

    def feel(self, name: str, at: float = 0.0, **changes: Any) -> Any:
        self.__dict__.setdefault("_names", {})[at] = name
        if changes.get("shade", FEELINGS3.get(name, {}).get("shade")):         # a coat goes blue whole: it has marks that a band would cross
            changes = {"tint": "#5f97d8", "flush": 1.0, **changes}
        elif changes.get("dusk", FEELINGS3.get(name, {}).get("dusk")):
            changes = {"tint": "#4d4766", "flush": 0.95, **changes}
        super().feel(name, at, **changes)
        return self

    def _wagging(self, t: float) -> float:
        """The swing that each feeling gives to the tail. The phase is added up, so a change of speed does not jump."""
        rest, rows = (0.0, 0.0, 0.45, 0.35), self._rows()
        moods = [(at, MOODS.get(self._names.get(at, ""), rest)) for at, _ in rows]
        phase, size = 0.0, moods[0][1][3]
        for n, (at, m) in enumerate(moods):
            end = moods[n + 1][0] if n + 1 < len(moods) else 1e9
            phase += m[2] * max(0.0, min(t, end) - max(at, 0.0))
            if n:
                size += (m[3] - size) * ease((t - at) / 0.3)
        return 22 * size * math.sin(TAU * phase)

    def _is(self, f: Callable[[Pose], float]) -> Fn:
        return Fn(lambda t: f(self.state(t)))

    def _chain(self, name: str, points: Sequence[str], radii: Sequence[float], fill: str, *, off: Sequence[float] | None = None, ends: bool = True) -> list[Element]:
        """A soft body through points of the state: a disc at each one and a wedge between them, all in one colour. off: px that each one moves towards the belly (negative: towards the back)."""
        at = lambda p, c: (p[f"{c}x"], p[f"{c}y"])

        moved = dict(zip(points, off or (), strict=False))

        def side(p: Pose, c: str) -> tuple[float, float]:
            x, y = at(p, c)
            if not (o := moved.get(c)):
                return x, y
            a = math.radians(p.get(f"{c}r", 0.0))
            return x - math.sin(a) * o, y + math.cos(a) * o

        els: list[Element] = []
        for j, (c, r) in enumerate(zip(points, radii, strict=True)):
            if ends or 0 < j < len(points) - 1:
                els.append(Ellipse(f"{self.id}_{name}{j}", x=self._is(lambda p, c=c: side(p, c)[0]), y=self._is(lambda p, c=c: side(p, c)[1]), rx=r, fill=fill))
        for j in range(len(points) - 1):
            a, z, r, s = points[j], points[j + 1], radii[j], radii[j + 1]

            def gap(p: Pose, a: str = a, z: str = z) -> tuple[float, float]:
                (x0, y0), (x1, y1) = side(p, a), side(p, z)
                return x1 - x0, y1 - y0

            els.append(Path(f"{self.id}_{name}w{j}", d=f"M0 {-r:.1f}L100 {-s:.1f}V{s:.1f}L0 {r:.1f}Z", fill=fill, x=self._is(lambda p, a=a: side(p, a)[0]), y=self._is(lambda p, a=a: side(p, a)[1]),
                            rotation=self._is(lambda p, g=gap: math.degrees(math.atan2(g(p)[1], g(p)[0]))), scale_x=self._is(lambda p, g=gap: max(0.01, math.hypot(*g(p)) / 100))))
        return els

    def _outlined(self, name: str, points: Sequence[str], radii: Sequence[float], fill: str, **kw: Any) -> tuple[list[Element], list[Element]]:
        """The grey contour that a white animal needs, and the body over it."""
        return self._chain(f"{name}o", points, [r + 3.2 for r in radii], WHITE_LINE) if pale(fill) else [], self._chain(name, points, radii, fill, **kw)

    @staticmethod
    def _dark(c: str) -> bool:
        """A coat on which black eyes would not be seen."""
        return colour.lch(c)[0] < 0.42


class Pet(Beast):
    known = tuple(BODIES)

    def __init__(self, id: str, breed: str = "shiba", *, x: Any = 540, y: Any = 1500, size: float = 1.0, side: int = 1, coat: str | None = None, extras: Sequence[str] = (), accent: str = "#e0566a", eye_color: str | None = None,
                 head_size: float = 1.0, young: bool = False, turn: float = 0.8, carry: Element | None = None, shadow: bool = True, facing: Any = None, finish: str | Finish | None = "soft_chalk", seed: int = 1, **look: Any) -> None:
        """breed: one of BREEDS, or a species (dog cat rabbit fox). coat: another main colour. `look`: any other value of a breed (belly, socks, mask, ears, ear, tail, tailtip, stripes, dots...).
        young: a puppy, with a bigger head and a shorter body. turn: how much the face looks ahead, 0 to us. carry: an element in the mouth, drawn around the point where it is bitten."""
        breed = FIRST.get(breed, breed)
        self.breed, row = breed, BREEDS[one_of(breed, BREEDS, "breed")]
        if unknown := set(look) - {k for r in BREEDS.values() for k in r} - {"dots", "stripes"}:
            raise ValueError(f"a pet has no {', '.join(sorted(unknown))}: use {', '.join(sorted({k for r in BREEDS.values() for k in r}))}")
        self.look = {**row, **look, **({"coat": coat} if coat else {})}
        fur = self.look["coat"]
        super().__init__(id, x=x, y=y, size=size, kind=self.look["kind"], skin=fur, eye_color=eye_color or (self.look.get("eyes", "#f6ead2") if self._dark(fur) else EYE), accent=accent, extras=[e for e in extras if e in ("bow", "scarf", "glasses", "crown", "cap", "beanie")], turn=turn, shadow=shadow, finish=finish, seed=seed)
        for e in extras:
            one_of(e, EXTRA4, "extra")
        self.extras, self.side, self.carry = tuple(extras), 1 if side >= 0 else -1, carry
        b, shape = BODIES[self.kind], self.look.get("body", {})
        short, long, thin = shape.get("short", 1.0) * (0.86 if young else 1), shape.get("long", 1.0) * (0.84 if young else 1), shape.get("thin", 1.0)
        self.k_head = b.head[2] * head_size * (1.14 if young else 1)
        # the paw does not shrink with the legs, so the body goes down by what the bones lose
        lose = (1 - short) * (b.back[0] + b.back[1] + (b.back[2] if b.heel < 45 else 0)) * 0.9
        self.b = Build((b.hip[0] * long, b.hip[1] + lose), (b.chest[0] * long, b.chest[1] + lose), tuple(v * thin for v in b.r), tuple(v * short for v in b.back), tuple(v * short for v in b.front), b.leg, b.paw, (*b.head[:2], self.k_head), b.heel, b.arch, b.tail,
                       tuple(v * (0.35 + 0.65 * short) for v in b.steps), tuple(v * (0.45 + 0.55 * short) for v in b.speed))
        self.sits: list[tuple[float, str]] = [(0.0, "stand")]
        self.trips: list[dict[str, Any]] = []
        self.leaps: list[dict[str, float]] = []
        self.acts: list[tuple[str, float, float]] = []
        self.turns: list[tuple[float, int]] = [(-1.0, self.side)]
        self._seen: dict[float, Pose] = {}
        self.links = 13 if self._tail() == "curl" else 9                       # pieces of the tail
        if facing is not None:
            self.facing(facing)

    # -- direction --------------------------------------------------------------
    def _can(self, name: str) -> None:
        if name in NOT_FOR.get(self.kind, ()):
            raise ValueError(f"a {self.kind} does not {name}: use {', '.join(n for n in (*POSTURES, *ACTS) if n not in NOT_FOR[self.kind])}, jump")

    def _to(self, name: str, at: float) -> Pet:
        self._can(name)
        self.sits.append((at, name))
        return self

    def stand(self, at: float = 0.0) -> Pet:
        """On its four feet. It also ends any other posture."""
        return self._to("stand", at)

    def sit(self, at: float = 0.0, *_: Any) -> Pet:
        """On its hindquarters, with the front legs straight. `at` 0: already seated."""
        return self._to("sit", at)

    def lie(self, at: float = 0.0) -> Pet:
        """A dog with its front legs ahead; a cat or a rabbit with them tucked under, like a loaf."""
        return self._to("lie", at)

    def sleep(self, at: float = 0.0) -> Pet:
        """Lying, with the head on the floor and the eyes closed."""
        self.feel("asleep", at)
        return self._to("sleep", at)

    def bow(self, at: float = 0.0) -> Pet:
        """Chest down and rump up: a dog that wants to play, a cat that stretches."""
        return self._to("bow", at)

    def crouch(self, at: float = 0.0) -> Pet:
        """Flat against the floor, before a jump or to hide. A walk after it is a stalk."""
        return self._to("crouch", at)

    def beg(self, at: float = 0.0) -> Pet:
        """On the hind legs, with the front paws in the air: begging, or a rabbit that watches."""
        return self._to("beg", at)

    def sniff(self, at: float = 0.0) -> Pet:
        """The nose on the floor: it smells or eats what is ahead, until another posture."""
        return self._to("sniff", at)

    eat = graze = sniff
    rear = beg                                                                 # what a horse does on its hind legs

    def _posture(self, at: float) -> str:
        return [n for t, n in sorted(self.sits, key=lambda r: r[0]) if t <= at][-1]

    def _x_at(self) -> float:
        x = self.x.value(0) if hasattr(self.x, "value") else self.x
        return float(x) + sum(m["go"] for m in self.trips if not m["spot"]) + sum(m["go"] for m in self.leaps)

    def _free(self, name: str, at: float, until: float) -> None:
        for m in (*self.trips, *self.leaps):
            if at < m["until"] - 1e-6 and until > m["at"] + 1e-6:
                raise ValueError(f"{name} at {at:g} s begins before the movement that ends at {m['until']:.2f} s")

    def walk(self, to: float | None = None, at: float = 0.0, until: float | None = None, *, speed: float | None = None, run: bool = False, gait: str | None = None) -> Pet:
        """To x = `to`, or on the spot at `speed` px per second for a background that goes back. gait: walk trot run hop stalk; without it, the natural one for that speed and that animal."""
        k = self.size
        go = None
        if to is not None:
            go = to - self._x_at()
            if abs(go) < 1:
                raise ValueError(f"walk({to:g}): {self.id!r} is already there")
            v = abs(speed) if speed else abs(go) / max(0.05, until - at - 0.3) if until else self.b.speed[2 if run else 0] * k
        elif until is None:
            raise ValueError("a walk on the spot needs `until`, the end of the scene")
        else:
            v = abs(speed) if speed else self.b.speed[2 if run else 0] * k
        now = self._posture(at)
        if gait is None:
            s = self.b.speed
            gait = "stalk" if now == "crouch" else "run" if run or v / k > (s[1] + s[2]) / 2 else "hop" if self.kind == "rabbit" else "trot" if v / k > (s[0] + s[1]) / 2 else "walk"
        one_of(gait, GAITS, "gait")
        if to is None:
            go = v * (until - at) * (1 if (speed or self.side) > 0 else -1)
        until = until or at + abs(go) / v + 0.3
        self._free("a walk", at, until)
        step = self.b.steps[{"walk": 0, "trot": 1, "run": 2, "hop": 0, "stalk": 0}[gait]] * (0.8 if gait == "stalk" else 1) * k
        cycles = max(1, round(abs(go) / step))
        self.trips.append({"at": at, "until": until, "go": go, "spot": to is None, "gait": gait, "n": cycles, "step": abs(go) / cycles / k})
        if now not in ("stand", "crouch"):
            self._to("stand", at)
        return self._face_to(1 if go > 0 else -1, at)

    def jump(self, at: float, to: float | None = None, height: float = 120, up: float = 0.0, twist: bool = False) -> Pet:
        """Over `height` px at size 1, to x = `to`, landing `up` px of the scene above the floor where it is (a sofa; negative to come down). It leaves the floor 0.28 s after `at`. twist: the happy kick of a rabbit."""
        go = 0.0 if to is None else to - self._x_at()
        top = max(height * self.size, up + 40 * self.size)
        g = GRAVITY * self.size
        rise, fall = math.sqrt(2 * top / g), math.sqrt(2 * (top - up) / g)
        self._free("a jump", at, at + 0.28 + rise + fall)
        self.leaps.append({"at": at, "until": at + 0.28 + rise + fall, "go": go, "top": top, "up": up, "rise": rise, "fall": fall, "twist": float(twist), "g": g})
        if go:
            self._face_to(1 if go > 0 else -1, at)
        now = self._posture(at)
        return self if now == "stand" else self._to("stand", at + 0.2)

    def pounce(self, to: float, at: float) -> Pet:
        """From the crouch to its prey: the rump wiggles, it flies and lands on it with its front paws."""
        return self.crouch(at).jump(at + 0.7, to, height=110)

    def paw(self, at: float, until: float | None = None) -> Pet:
        """Gives its paw, or touches something with it. Better seated."""
        return self._act("paw", at, until, 1.4)

    def push(self, at: float, until: float | None = None) -> Pet:
        """Seated, it pushes slowly with a paw what is in front of it, near the floor: the cup on the edge of a table."""
        return self._act("push", at, until, 1.2)

    def wag(self, at: float = 0.0, until: float | None = None) -> Pet:
        """The tail, fast. It already moves by itself with every feeling."""
        return self._act("wag", at, until, 1e6)

    def shake(self, at: float) -> Pet:
        """Shakes its whole body, like a wet dog."""
        return self._act("shake", at, None, 0.9)

    def scratch(self, at: float, until: float | None = None) -> Pet:
        """A hind foot behind the ear. It has to be seated."""
        return self._act("scratch", at, until, 1.3)

    def wash(self, at: float, until: float | None = None) -> Pet:
        """Cleans its face with a paw (with both, a rabbit that is in `beg`)."""
        return self._act("wash", at, until, 1.8)

    def dig(self, at: float, until: float | None = None) -> Pet:
        """The front paws throw the earth back. Better in `sniff`."""
        return self._act("dig", at, until, 1.5)

    @property
    def traits(self) -> dict[str, Any]:
        return {**super().traits, "style": "Pet", "tells": {"breed": self.breed, "colour": self.skin, "extras": self.extras}}

    # -- postures ---------------------------------------------------------------
    def _pose(self, name: str) -> Pose:
        """Where everything is. h: hips, c: chest, n: head from the chest, t: tail; feet: x, height, angle of the paw and of the hock."""
        b, kind = self.b, self.kind
        (hx, hy), (cx, cy), (rr, _, rc) = b.hip, b.chest, b.r
        nx, ny, _ = b.head
        lift = {"curl": 108, "plume": 150, "whip": 146, "stub": 150, "tuft": 262, "hair": 236, "corkscrew": 150, "puff": 170, "brush": 196, "pompom": 118}.get(self._tail(), 138)
        p: Pose = {"hx": hx, "hy": hy, "cx": cx, "cy": cy, "arch": b.arch, "nx": nx, "ny": ny, "nod": 0, "tail": lift, "curl": {"curl": -24, "whip": -6, "plume": -8, "brush": -5, "pompom": -4, "tuft": 1, "hair": 5, "corkscrew": -50}.get(self._tail(), -6), "wrap": 0, "wide": 1, "roll": 0, "sx": 0, "sy": 0}
        flat, tall_ = kind == "rabbit", kind in ("cow", "horse")
        for n, foot in enumerate(FEET):
            far = foot[1] == "f"
            home = (hx + (18 if flat else -6) if n < 2 else cx + 6) + (17 if far else -5) * (0.6 if flat else 1.9 if tall_ else 1)
            p |= {f"{foot}x": home, f"{foot}y": 0, f"{foot}a": 0, f"{foot}h": b.heel if n < 2 else 0}
        low, s, chin = -rr + 4, b.back[0] / 46 if kind in HOOFED else 1.0, CHIN.get(kind, 104)
        feet = lambda which, x, y=0, a=0, h=None: {k: v for f in which for k, v in {f"{f}x": x + (14 if f[1] == "f" else 0), f"{f}y": y, f"{f}a": a, **({} if h is None else {f"{f}h": h})}.items()}
        if name == "sit":
            tall = 0.98 * (b.front[0] + b.front[1])
            up = max(-(tall + b.paw * 0.82 + 12), cy - 18) if not flat else cy - 14
            top = 0.46 * (cx - hx)
            p |= {"hy": low, "hx": hx + (26 if not flat else 6), "cx": hx + 26 + top + (18 if not flat else 34), "cy": up, "nx": nx * 0.72, "ny": ny * 0.98, "wide": 1.05}
            p |= feet(("bf", "bn"), p["hx"] + 40, h=82) | feet(("ff", "fn"), p["cx"] + 12)
            p["tail"] = {"cat": 196, "rabbit": 170, "fox": 194}.get(kind, lift + 22)
            p["curl"] = p["curl"] if kind == "dog" else -7
        elif name in ("lie", "sleep"):
            p |= {"hy": low, "cy": -rc + 3, "wide": 1.05, "cx": cx - 4}
            tuck = kind in ("cat", "rabbit", *HOOFED)
            p |= feet(("bf", "bn"), hx + 44 * s, h=86) | feet(("ff", "fn"), cx + (30 * s if tuck else 78), a=0)
            p["ny"] = ny * (0.94 if not flat else 0.9)
            p["tail"], p["curl"] = {"cat": 188, "rabbit": 170, "fox": 190, "cow": 240, "horse": 225, "pig": 150}.get(kind, 168), -6 if kind not in ("dog", "pig") else p["curl"] * (0.6 if kind == "dog" else 1)
            if name == "sleep":
                k = b.head[2]
                p |= {"nx": nx + 26 + 14 * k, "ny": rc - 3 - chin * k, "nod": 5, "arch": b.arch + 10}
        elif name == "bow":
            p |= {"cy": -rc - 2, "cx": cx + 4, "hy": hy - 4, "nx": nx + 14, "ny": ny * 0.72, "tail": lift - 8} | feet(("ff", "fn"), cx + 84)
        elif name == "crouch":
            drop = 0.52 if not flat else 0.86
            p |= {"hy": min(low - 6, hy * drop - 14), "cy": min(-rc - 5, cy * drop), "nx": nx + 20, "ny": ny * 0.5, "nod": -3, "tail": 190, "curl": -4}
            p |= {f"{f}h": 50 for f in ("bf", "bn")} if not flat else {}
        elif name == "beg":
            tall = math.hypot(cx - hx, cy - hy)
            p |= {"hx": -14, "hy": hy * (0.8 if not flat else 1) - (4 if flat else 0), "nx": nx * 0.3, "ny": ny * 0.96, "arch": 6}
            p |= {"cx": p["hx"] + tall * 0.24, "cy": p["hy"] - tall * 0.97}
            p |= feet(("bf", "bn"), p["hx"] + (16 if flat else 4), h=b.heel) | feet(("ff", "fn"), p["cx"] + rc + 16, -(p["cy"] + rc * 0.9), 58)
            p["tail"] = lift + 38
            if kind == "horse":                                                # it rears: half way up, with its hoofs in the air
                p |= {"hx": hx + 30, "hy": hy + 26, "cx": hx + 30 + tall * 0.66, "cy": hy + 26 - tall * 0.75, "nx": nx * 0.7, "ny": ny * 0.86, "arch": 0, "nod": -4, "tail": lift - 14}
                p |= feet(("bf", "bn"), hx + 26, h=b.heel) | {"fnx": p["cx"] + 120, "fny": -p["cy"] - 150, "fna": 50, "ffx": p["cx"] + 96, "ffy": -p["cy"] - 60, "ffa": 60}
        elif name == "sniff":
            k = b.head[2]
            stoop = 0.86 if not tall_ else 0.96
            p |= {"cy": cy * stoop, "nx": nx + 34, "ny": -cy * stoop - (chin + 8) * k, "nod": 12 if s < 1.2 else 4} | feet(("ff", "fn"), cx + 16)
            if s > 1.2:                                                        # a long neck that goes down to the grass
                p |= {"nx": nx + (40 if kind == "cow" else 70)}
        return p

    def _tail(self) -> str:
        return self.look.get("tail", "puff" if self.kind == "rabbit" else "long")

    # -- time -------------------------------------------------------------------
    @staticmethod
    def _gone(m: dict[str, Any], t: float) -> float:
        n = m["until"] - m["at"]
        if m["spot"]:
            return (t - m["at"]) / n
        a, u = min(0.25, n / 3), min(max(t - m["at"], 0.0), n)
        return (u * u / (2 * a) if u < a else u - a / 2 if u < n - a else n - a - (n - u) ** 2 / (2 * a)) / (n - a)

    def _turned(self, m: dict[str, Any], t: float) -> float:
        """How many cycles it has done. A rabbit rests a little between one hop and the next."""
        c = self._gone(m, t) * m["n"]
        if m["gait"] != "hop":
            return c
        return c - 0.8 * math.sin(TAU * c) / TAU

    def travel(self, t: float) -> float:
        out = sum(m["go"] * self._turned(m, t) / m["n"] for m in self.trips if not m["spot"] and t > m["at"])
        for m in self.leaps:
            out += m["go"] * min(1.0, max(0.0, (t - m["at"] - 0.28) / (m["rise"] + m["fall"])))
        return out

    def lift(self, t: float) -> float:
        """How far above its floor it is, in px of the scene."""
        out = 0.0
        for m in self.leaps:
            u = t - m["at"] - 0.28
            if u >= m["rise"] + m["fall"]:
                out += m["up"]
            elif u > 0:
                out += m["top"] - m["g"] * (u - m["rise"]) ** 2 / 2
        return out

    def _ground(self, t: float) -> float:
        """The height of what is under it, for its shadow."""
        return sum(m["up"] for m in self.leaps if t - m["at"] - 0.28 > m["rise"] * 1.15)

    def _step(self, m: dict[str, Any], t: float, base: Pose) -> Pose:
        """One moment of a gait over the posture `base`."""
        gait, c, p = m["gait"], self._turned(m, t), dict(base)
        # when each foot lands (part of the cycle), how long it stays, how high it goes
        lands, stay, high = {
            "walk": ((0.0, 0.5, 0.25, 0.75), 0.62, 20), "stalk": ((0.0, 0.5, 0.25, 0.75), 0.7, 15), "trot": ((0.0, 0.5, 0.5, 0.0), 0.44, 30),
            "run": ((0.0, 0.09, 0.42, 0.52), 0.24, 44), "hop": ((-0.12, -0.12, 0.5, 0.57), 0.46, 24)}[gait]
        size = self.b.back[0] / 47
        high, w = high * size * (0.62 if self.kind in ("cow", "horse") else 1), m["step"] * stay
        for n, foot in enumerate(FEET):
            q = (c - lands[n]) % 1.0
            front = n > 1
            if q < stay:
                u = q / stay
                x, y, a = w * (0.5 - u), 0.0, 40 * max(0.0, u - 0.8) / 0.2
                heel = -34 * ease((u - 0.35) / 0.65)
            else:
                u = (q - stay) / (1 - stay)
                far = 30 * size if gait == "run" else 22 if gait == "hop" and not front else 0
                x, y, a = -(w / 2 + far * math.sin(math.pi * u)) * math.cos(math.pi * u), high * math.sin(math.pi * u ** 0.85), 40 * (1 - ease(u * 1.15))
                heel = -34 + 40 * math.sin(math.pi * u * 0.75) + 6 * u
            p[f"{foot}x"] += x + (10 if gait == "hop" and not front else 0)
            p[f"{foot}y"] += y
            p[f"{foot}a"] += a
            if not front:
                p[f"{foot}h"] = max(-10.0, min(88.0, p[f"{foot}h"] + heel * (1.0 if self.kind != "rabbit" else 1.7)))
        beat = TAU * c
        if self.kind in ("cow", "horse"):                                      # it stands on straight legs: to take a step they need some slack
            p["hy"] += 16 if gait == "walk" else 26
            p["cy"] += 13 if gait == "walk" else 24
        if gait in ("walk", "stalk"):
            p["hy"] += 4 + 2.5 * math.cos(2 * beat)
            p["cy"] += 4 - 2.5 * math.cos(2 * beat)
            p["ny"] += (3 if gait == "walk" else 0) * math.cos(2 * beat + 0.8)
            p["nod"] += 1.5 * math.sin(2 * beat) if gait == "walk" else 0
            p["sy"] = 0
        elif gait == "trot":
            up = 7 * size * abs(math.sin(beat - 0.5))
            p["hy"] += 6 - up
            p["cy"] += 6 - up
            p["ny"] += 3 * math.sin(2 * beat + 0.6)
        elif gait == "run":
            gather = math.cos(beat - TAU * 0.86)                               # 1 all the feet under the body, -1 stretched
            p["arch"] += 15 * size * gather
            p["hx"] += 13 * size * gather
            p["cx"] -= 9 * size * gather
            rock, up = math.sin(beat - TAU * 0.04), 10 * size * abs(math.sin(beat - TAU * 0.1))
            p["hy"] += 8 + 9 * size * rock - up
            p["cy"] += 8 - 11 * size * rock - up
            p["ny"] += 5 * size * rock + 8
            if self.kind == "rabbit":                                          # its long hind legs lift the rump
                p["hy"] -= 20
                p["cy"] -= 8
            p["nx"] += 10 * size
            p["tail"] += 22 - 10 * gather
        else:                                                                  # hop: push with both hind feet, fly, land on the front ones
            q = c % 1.0
            fly = max(0.0, math.sin(math.pi * (q - 0.16) / 0.52)) if 0.16 < q < 0.68 else 0.0
            tip = math.sin(TAU * (q - 0.08))
            p["hy"] -= 30 * fly - 7 * tip * 1.4
            p["cy"] -= 30 * fly + 13 * tip
            p["arch"] += 9 * math.cos(TAU * q)
            p["cx"] += 9 * tip
            p["ny"] += 6 * math.sin(TAU * (q - 0.2))
            p["ear"] = 24 * tip
            for f in FEET:
                p[f"{f}y"] += (22 if f[0] == "f" else 14) * fly
            p["hy"] -= 12 * max(0.0, math.sin(TAU * (q + 0.02)))
        return p

    def state(self, t: float) -> Pose:
        """Everything at one moment, with the joints solved."""
        key = round(t, 4)
        if key in self._seen:
            return self._seen[key]
        rows = sorted(self.sits, key=lambda r: r[0])
        p = self._poses["stand"]
        for at, name in rows:
            p = _mix(p, self._poses[name], ease((t - at) / (0.42 if name != "sleep" else 0.9)) if at > 0 else 1.0)
        p = {**p, "ear": 0.0}
        for m in self.trips:
            if m["spot"] or m["at"] <= t <= m["until"]:
                w = 1.0 if m["spot"] else min(ease((t - m["at"]) / 0.2), ease((m["until"] - t) / 0.2))
                p = _mix(p, self._step(m, t, p), w)
        p = self._leap(p, t)
        for name, a, z in self.acts:
            if a <= t <= z:
                p = self._doing(name, p, t - a, min(ease((t - a) / 0.22), ease((z - t) / 0.22)))
        self._seen[key] = p = self._solve(p, t)
        return p

    def _leap(self, p: Pose, t: float) -> Pose:
        s = self.b.back[0] / 47
        for m in self.leaps:
            u, air = t - m["at"], m["rise"] + m["fall"]
            if not 0 < u < 0.28 + air + 0.3:
                continue
            p = dict(p)
            if u < 0.28:                                                       # down, then the hind legs push
                k = ease(u / 0.18) if u < 0.18 else 1 - 1.5 * ease((u - 0.18) / 0.1)
                p["hy"] += 26 * s * k
                p["cy"] += (24 * k if u < 0.18 else 24 - 60 * ease((u - 0.18) / 0.1)) * s
            elif u < 0.28 + air:
                k = (u - 0.28) / air
                tip = math.cos(math.pi * k)                                    # 1 going up, -1 coming down
                p["cy"] -= 36 * s * tip * (1 - (2 * k - 1) ** 8)
                p["hy"] += 12 * s * tip
                out, tuck = 1 - math.sin(math.pi * k), math.sin(math.pi * k)
                for f in ("bf", "bn"):
                    p[f"{f}x"] += -44 * s * tip * (0.4 + 0.6 * out)
                    p[f"{f}y"] += 20 * s * tuck + 10 * s * (tip > 0) * tip
                    p[f"{f}a"] += 46 * max(0.0, tip) + 10 * tuck
                    p[f"{f}h"] = max(0.0, p[f"{f}h"] - 40 * max(0.0, tip))
                for f in ("ff", "fn"):
                    p[f"{f}x"] += 34 * s * (0.5 + 0.5 * tuck)
                    p[f"{f}y"] += (38 * tuck + 30 * max(0.0, tip)) * s
                    p[f"{f}a"] += 30 * tuck
                p["arch"] += 8 * tuck
                if m["twist"]:
                    p["roll"] += 26 * math.sin(TAU * k)
                    p["nod"] += 18 * math.sin(TAU * k + 1)
                p["ear"] += 30 * tip
            else:
                k = (u - 0.28 - air) / 0.3
                dip = ease(k / 0.3) if k < 0.3 else 1 - ease((k - 0.3) / 0.7)
                p["cy"] += 26 * s * dip
                p["hy"] += 17 * s * dip
        return p

    def _doing(self, name: str, p: Pose, u: float, w: float) -> Pose:
        q, k = dict(p), self.k_head
        face = (p["cx"] + p["nx"], p["cy"] + p["ny"])
        if name == "paw" and self.kind == "horse":                             # it paws the ground
            c = (u * 1.4) % 1.0
            q |= {"fnx": p["fnx"] + 46 * math.cos(TAU * c), "fny": p["fny"] + 44 * max(0.0, math.sin(TAU * c)), "fna": 30 * max(0.0, math.sin(TAU * c)), "nod": p["nod"] + 5 * math.sin(TAU * c)}
        elif name == "paw":
            q |= {"fnx": p["cx"] + self.b.front[0] + self.b.front[1] * 0.62, "fny": -p["cy"] - 14 + 10 * math.sin(TAU * 1.1 * u), "fna": 24, "nod": p["nod"] - 4, "cx": p["cx"] - 3}
        elif name == "push":
            far = self.b.front[0] + self.b.front[1]
            q |= {"fnx": p["cx"] + far * (0.62 + 0.3 * ease((u - 0.2) / 0.8)), "fny": far * 0.42, "fna": -8, "nx": p["nx"] + 6, "nod": p["nod"] + 5}
        elif name == "shake":
            a = math.sin(TAU * 5.5 * u)
            q |= {"nod": p["nod"] + 17 * a, "sx": 4 * a, "roll": p["roll"] + 2.4 * math.sin(TAU * 5.5 * u + 1), "ear": p["ear"] + 26 * math.sin(TAU * 5.5 * u - 1), "tail": p["tail"] + 16 * a}
        elif name == "scratch":
            a = math.sin(TAU * 5 * u)
            hx, hy = face[0] - 34 * k, face[1] + 74 * k                        # the head comes down to the foot, whose toes look up
            q |= {"bnx": hx - 108 * k + 5 * a, "bny": -(hy + 50 * k) + 11 * a, "bna": -66, "bnh": 100, "nod": p["nod"] - 11, "nx": p["nx"] - 34 * k, "ny": p["ny"] + 74 * k, "hx": p["hx"] + 14, "hy": p["hy"] - 6}
        elif name == "wash":
            a = 0.5 - 0.5 * math.cos(TAU * 1.5 * u)
            both = ("fn", "ff") if self.kind == "rabbit" else ("fn",)
            for f in both:
                q |= {f"{f}x": face[0] + (66 - 10 * a) * k, f"{f}y": -(face[1] + (96 - 74 * a) * k), f"{f}a": 96}
            q |= {"nod": p["nod"] + 9 + 5 * a, "ny": p["ny"] + 12}
        elif name == "dig":
            for f, o in (("fn", 0.0), ("ff", 0.5)):
                c = (u * 3.2 + o) % 1.0
                q |= {f"{f}x": p[f"{f}x"] + 26 * math.cos(TAU * c), f"{f}y": p[f"{f}y"] + 22 * max(0.0, math.sin(TAU * c))}
            q["cy"] = p["cy"] + 4 * math.sin(TAU * 6.4 * u)
        return _mix(p, q, w)

    def _solve(self, p: Pose, t: float) -> Pose:
        b, out, hoof = self.b, dict(p), self.kind in HOOFED
        ear, lift, _, _ = self._mood(t)
        out["ears"] = ear + p["ear"] + 2 * math.sin(TAU * t / 3.1)
        breath = math.sin(TAU * t / 2.9)
        out["wave"] = math.sin(TAU * t / 1.3)
        hx, hy, cx, cy = p["hx"] + p["sx"], p["hy"], p["cx"] + p["sx"], p["cy"] - 1.1 * breath
        if any(m["at"] - 0.45 < t < m["at"] and any(n == "crouch" and a < m["at"] and a > m["at"] - 1.5 for a, n in self.sits) for m in self.leaps):
            hx += 5 * math.sin(TAU * 4 * t)                                    # the wiggle before a pounce
        out |= {"hx": hx, "hy": hy, "cx": cx, "cy": cy, "headx": cx + p["nx"], "heady": cy + p["ny"] - 0.8 * breath}
        for n, f in enumerate(FEET):
            a = math.radians(p[f"{f}a"])
            tx, ty = p[f"{f}x"], -p[f"{f}y"] - b.paw * 0.52
            if n < 2:
                top = (hx + 2, hy + 8)
                h = math.radians(p[f"{f}h"] - p[f"{f}a"] * 0.9)
                hock = (tx - b.paw * 0.4 - b.back[2] * math.sin(h), ty - b.back[2] * math.cos(h))
                knee, end = _joint(top, hock, b.back[0], b.back[1], 1)
                tx, ty = tx + end[0] - hock[0], ty + end[1] - hock[1]
                knee = (knee[0], min(knee[1], -b.leg[0] * 0.8))
                pts = (top, knee, end, (tx - b.paw * 0.4, ty) if not hoof else (tx - 1, ty - b.leg[0] * 0.4))
            else:
                top = (cx + 4, cy + 12)
                wrist = (tx - b.paw * 0.35, ty - b.paw * 0.3)
                elbow, end = _joint(top, wrist, b.front[0], b.front[1], 1 if hoof else -1)    # a hoofed leg folds its knee ahead
                tx, ty = tx + end[0] - wrist[0], ty + end[1] - wrist[1]
                elbow = (elbow[0], min(elbow[1], -b.leg[1] * 0.78))
                pts = (top, elbow, end, (tx - b.paw * 0.35, ty) if not hoof else (tx - 1, ty - b.leg[1] * 0.4))
            a_, z_, u = (pts[2], pts[3], 0.3) if n < 2 else (pts[1], pts[2], 0.74)     # where a sock begins
            pts = (*pts, (a_[0] + (z_[0] - a_[0]) * u, a_[1] + (z_[1] - a_[1]) * u))
            for j, (x, y) in enumerate(pts):
                out[f"{f}{j}x"], out[f"{f}{j}y"] = x, y
            out[f"{f}px"], out[f"{f}py"], out[f"{f}pr"] = tx, ty, math.degrees(a)
        # the spine, a curve that goes from the hips to the chest over its middle point
        mx, my = (hx + cx) / 2, (hy + cy) / 2
        d = math.hypot(cx - hx, cy - hy) or 1.0
        ux, uy = (cx - hx) / d, (cy - hy) / d
        ax, ay = mx + uy * p["arch"] * 2, my - ux * p["arch"] * 2
        for j in range(SPINE):
            u = j / (SPINE - 1)
            x, y = (1 - u) ** 2 * hx + 2 * u * (1 - u) * ax + u * u * cx, (1 - u) ** 2 * hy + 2 * u * (1 - u) * ay + u * u * cy
            sx, sy = 2 * (1 - u) * (ax - hx) + 2 * u * (cx - ax), 2 * (1 - u) * (ay - hy) + 2 * u * (cy - ay)
            out[f"s{j}x"], out[f"s{j}y"], out[f"s{j}r"] = x, y, math.degrees(math.atan2(sy, sx))
        for j in range(3):                                                     # the neck, up to the back of the skull
            u = j / 2
            out[f"n{j}x"], out[f"n{j}y"] = cx + 6 + (out["headx"] - 8 - cx - 6) * u, cy - 8 + (out["heady"] + 44 * self.k_head - cy + 8) * u
        for j in range(3):
            out[f"n{j}r"] = math.degrees(math.atan2(out["n2y"] - out["n0y"], out["n2x"] - out["n0x"]))
        x, y = out["s0x"] - b.r[0] * 0.62 * math.cos(math.radians(out["s0r"])), out["s0y"] - b.r[0] * 0.62 * math.sin(math.radians(out["s0r"])) - b.r[0] * 0.38
        a = p["tail"] - lift * 0.7
        fast = max((min(ease((t - s) / 0.3), ease((z - t) / 0.3)) for n, s, z in self.acts if n == "wag" and s <= t <= z), default=0.0)
        swing = self._wagging(t) + 26 * fast * math.sin(TAU * 4.2 * t)
        seg = b.tail[0] * (1.45 if self._tail() == "curl" else 1) / (self.links - 1)
        for j in range(self.links):
            out[f"t{j}x"], out[f"t{j}y"] = x, y
            bend = (0.35 + 0.65 * j / self.links) if self.kind in ("cat", "fox") else 0.8 if j == 0 else 0.12
            a += p["curl"] * (j > 0) + swing * bend * (1 if self.kind == "dog" else math.cos(0.7 * j))
            x, y = _polar(x, y, seg, a)
            if y > -p["sy"] - b.tail[1] and self.lift(t) < 1:                # it rests on the floor
                y = -b.tail[1]
        return out

    # -- drawing ----------------------------------------------------------------
    def _leg4(self, f: str) -> Group:
        """One leg with its paw. The far ones are a little darker."""
        b, far, back = self.b, f[1] == "f", f[0] == "b"
        shade = (lambda c: colour.mix(c, "#9a8f94", 0.2) if pale(c) else colour.shadow(c, 0.16)) if far else (lambda c: c)
        points = self.look.get("points")
        coat = self.look.get("rear", self.skin) if back else self.skin
        base = shade(coat)
        low, hoof = shade(points or self.look.get("socks", coat)), self.look.get("hoof")
        w = b.leg[0 if back else 1]
        radii = (w, w * 0.74, w * 0.46, w * 0.5) if back else (w, w * 0.74, w * 0.62, w * 0.62)
        if self.kind == "rabbit" and back:
            radii = (w * 1.12, w * 0.7, w * 0.4, w * 0.38)
        if self.kind in ("cow", "horse"):
            radii = (w, w * 0.62, w * 0.34, w * 0.36) if back else (w, w * 0.6, w * 0.5, w * 0.46)
        pts = [f"{f}{j}" for j in range(4)]
        under, _ = self._outlined(f"{f}_", pts[1:] if not far else pts, radii[1:] if not far else radii, base)
        els = [*under]
        paw = b.paw * (1.7 if back and self.kind == "rabbit" else 1)
        shape = curve([(-paw * 0.9, paw * 0.2), (-paw * 0.55, -paw * 0.5), (paw * 0.3, -paw * 0.62), (paw * 0.98, -paw * 0.05), (paw * 0.86, paw * 0.5, Q), (-paw * 0.7, paw * 0.52, Q)])
        if paw != b.paw:                                                       # the long foot of a rabbit is not taller
            shape = place(shape, 0, 0, sy=0.66)
        if hoof:
            shape, foot = soft([(-paw * 0.62, -paw * 0.5), (paw * 0.42, -paw * 0.5), (paw * 0.72, paw * 0.52), (-paw * 0.72, paw * 0.52)], paw * 0.16), shade(hoof)
        else:
            foot = low
        place_ = {"x": self._is(lambda p: p[f"{f}px"]), "y": self._is(lambda p: p[f"{f}py"]), "rotation": self._is(lambda p: p[f"{f}pr"])}
        if pale(foot):
            els.append(Path(f"{self.id}_{f}_pawo", d=shape, fill=WHITE_LINE, stroke=WHITE_LINE, stroke_width=6.4, **place_))
        els += self._chain(f"{f}_", pts, radii, base)
        if low != base:
            way, wide = ((f"{f}4", pts[3]), (radii[2], radii[3])) if back else ((f"{f}4", *pts[2:]), (radii[1] * 0.26 + radii[2] * 0.74, *radii[2:]))
            els += self._chain(f"{f}_s", way, [r + 0.4 for r in wide], low)[1:]        # without the first disc: its edge is straight
        els.append(Path(f"{self.id}_{f}_paw", d=shape, fill=foot, **place_))
        if not far:
            line = {"fill": None, "stroke": ink(foot), "stroke_width": 2.6}
            els += [] if hoof else [Path(f"{self.id}_{f}_toe{j}", d=f"M{paw * u:.1f} {-paw * 0.12:.1f}V{paw * 0.34:.1f}", **line, **place_) for j, u in enumerate((0.34, 0.66))]
            if back:                                                          # the round of the thigh over the belly
                els.append(Path(f"{self.id}_{f}_hip", d=_arc(w * 1.02, -52, 74), fill=None, stroke=ink(coat), stroke_width=3.2, x=self._is(lambda p: p[f"{f}1x"] * 0.5 + p[f"{f}0x"] * 0.5), y=self._is(lambda p: p[f"{f}1y"] * 0.5 + p[f"{f}0y"] * 0.5),
                                rotation=self._is(lambda p: math.degrees(math.atan2(p[f"{f}1y"] - p[f"{f}0y"], p[f"{f}1x"] - p[f"{f}0x"])) - 50)))
            else:
                els.append(Path(f"{self.id}_{f}_elb", d=f"M{-w * 0.98:.1f} {-w * 0.1:.1f}Q{-w * 1.02:.1f} {w * 0.7:.1f} {-w * 0.8:.1f} {w * 1.3:.1f}", fill=None, stroke=ink(coat), stroke_width=3.2, x=self._is(lambda p: p[f"{f}0x"]), y=self._is(lambda p: p[f"{f}0y"]),
                                rotation=self._is(lambda p: math.degrees(math.atan2(p[f"{f}1y"] - p[f"{f}0y"], p[f"{f}1x"] - p[f"{f}0x"])) - 90)))
        return Group(f"{self.id}_{f}", children=els)

    def _trunk4(self) -> list[Element]:
        b, l, i = self.b, self.look, self.id
        rr, rm, rc = b.r
        us = [j / (SPINE - 1) for j in range(SPINE)]
        radii = [rr + (rm - rr) * ease(2 * u) if u < 0.5 else rm + (rc - rm) * ease(2 * u - 1) for u in us]
        spine = [f"s{j}" for j in range(SPINE)]
        neck = (rc * 0.8, rc * 0.74, rc * 0.62)
        u1, o1 = self._outlined("body", spine, radii, self.skin)
        u2, o2 = self._outlined("neck", ("n0", "n1", "n2"), neck, self.skin)
        els = [*u1, *u2, *o1, *o2]
        if rear := l.get("rear"):
            els += self._chain("rear", spine[:4], [r + 0.4 for r in radii[:4]], rear)
        for c, js, parts in l.get("saddle", ()):                                # it hangs from the back, whose edge it shares
            wide = [radii[j] * v for j, v in zip(js, parts, strict=True)]
            els += self._chain(f"sad{js[0]}", [spine[j] for j in js], wide, c, off=[w - radii[j] for j, w in zip(js, wide, strict=True)])
        if belly := l.get("belly"):                                            # the underside, from the groin to the throat: it shares its edge with the body and thins out behind
            points, whole = [*spine[1:], "n0", "n1"], [*radii[1:], *neck[:2]]
            wide = [r * v for r, v in zip(whole, (0.12, 0.3, 0.38, 0.4, 0.4, 0.42, 0.5, 0.44), strict=True)]
            off = [r - w + 0.4 for r, w in zip(whole, wide, strict=True)]
            if pale(belly) and not pale(self.skin):
                els[:0] = self._chain("bellyo", points, [w + 3.2 for w in wide], WHITE_LINE, off=off)
            els += self._chain("belly", points, wide, belly, off=off)
        if stripes := l.get("stripes"):
            for j in range(1, SPINE - 1):
                r = radii[j]
                els.append(Path(f"{i}_str{j}", d=curve([(-6, -r + 1, Q), (6, -r + 1, Q), (4, -r * 0.55), (0, -r * 0.16, Q), (-5, -r * 0.55)]), fill=stripes, x=self._is(lambda p, j=j: p[f"s{j}x"]), y=self._is(lambda p, j=j: p[f"s{j}y"]), rotation=self._is(lambda p, j=j: p[f"s{j}r"])))
        if dots := l.get("dots"):
            for n, (j, x, y, r) in enumerate(((0, -14, -29, 8), (1, 6, -27, 6), (2, 2, 6, 7), (2, 14, -24, 9), (3, 0, 22, 8), (3, 12, -4, 6), (4, 8, -27, 7), (4, 6, 14, 6), (5, 0, -10, 7), (6, 6, -32, 8))):
                els.append(Ellipse(f"{i}_dot{n}", x=self._is(lambda p, j=j, x=x, y=y: p[f"s{j}x"] + x * math.cos(math.radians(p[f"s{j}r"])) - y * math.sin(math.radians(p[f"s{j}r"]))), y=self._is(lambda p, j=j, x=x, y=y: p[f"s{j}y"] + x * math.sin(math.radians(p[f"s{j}r"])) + y * math.cos(math.radians(p[f"s{j}r"]))), rx=r, ry=r * 0.86, fill=dots))
        if blots := l.get("blots"):
            for n, (j, x, y, size) in enumerate(((0, -58, -34, 21), (3, 18, 46, 27))):      # clear of the legs, which would cut them
                turned = lambda p, j=j, x=x, y=y: (p[f"s{j}x"] + x * math.cos(math.radians(p[f"s{j}r"])) - y * math.sin(math.radians(p[f"s{j}r"])), p[f"s{j}y"] + x * math.sin(math.radians(p[f"s{j}r"])) + y * math.cos(math.radians(p[f"s{j}r"])))
                els.append(Path(f"{i}_blot{n}", d=place(curve([(-30, -4), (-14, -24), (10, -20), (30, -8), (24, 16), (2, 14), (-14, 26)]), 0, 0, sx=size / 28, sy=size / 28), x=self._is(lambda p, f=turned: f(p)[0]), y=self._is(lambda p, f=turned: f(p)[1]), rotation=self._is(lambda p, j=j: p[f"s{j}r"]), fill=blots))
        if udder := l.get("udder"):
            at = {"x": self._is(lambda p: p["s1x"] + 26), "y": self._is(lambda p: min(p["s1y"] + rr * 0.88, -64))}
            els[:0] = [Path(f"{i}_ud", d=curve([(-40, -20), (40, -20), (34, 14), (18, 24), (14, 40), (6, 40), (4, 26), (-14, 26), (-16, 40), (-24, 40), (-28, 20)]), fill=udder, **at)]
        if curls := l.get("curls"):
            els += [Ellipse(f"{i}_cu{n}", x=self._is(lambda p, x=x: p["cx"] + x), y=self._is(lambda p, y=y: p["cy"] + y), rx=r, fill=curls) for n, (x, y, r) in enumerate(((-14, -26, 24), (20, -30, 24), (32, 0, 24), (18, 26, 22), (-14, 24, 22), (4, 0, 34)))]
        return els

    def _tail4(self) -> list[Element]:
        kind, b, l = self._tail(), self.b, self.look
        _, a, z = b.tail
        c = l.get("points") or l.get("rear") or self.skin
        c = l["mane"] if kind == "hair" else c if pale(c) else colour.shadow(c, 0.1)
        pts = [f"t{j}" for j in range(self.links)]
        if kind == "puff":
            c = "#ffffff" if l.get("belly") else c
            return [*([Ellipse(f"{self.id}_tpo", x=self._is(lambda p: p["t0x"] - 20), y=self._is(lambda p: p["t0y"] + 16), rx=a + 3.2, fill=WHITE_LINE)] if pale(c) else []), Ellipse(f"{self.id}_tp", x=self._is(lambda p: p["t0x"] - 20), y=self._is(lambda p: p["t0y"] + 16), rx=a, fill=c)]
        if kind == "corkscrew":
            d = "M8 4C-14 4 -36 -2 -38 -18C-39 -32 -20 -34 -20 -21C-20 -8 -46 -8 -58 -24"
            return [Path(f"{self.id}_tail", d=d, fill=None, stroke=colour.shadow(c, 0.2), stroke_width=9, x=self._is(lambda p: p["t0x"]), y=self._is(lambda p: p["t0y"]), rotation=self._is(lambda p: math.degrees(math.atan2(p["t0y"] - p["t1y"], p["t0x"] - p["t1x"])) * 0.6 - 18))]
        if kind == "stub":
            return self._chain("tail", pts[:2], (13, 9), c)
        shape = {"curl": (13, 13, 14, 14, 14, 14, 13, 13, 12, 12, 11, 10, 8), "plume": (11, 15, 19, 22, 23, 22, 18, 12, 6), "brush": (13, 18, 24, 30, 33, 33, 29, 20, 8), "whip": (10, 5), "pompom": (8, 6), "tuft": (9, 6), "corkscrew": (8, 5), "hair": (15, 24, 30, 33, 34, 32, 27, 18, 7)}.get(kind, (a, z))
        w = shape if len(shape) == self.links else [shape[0] + (shape[1] - shape[0]) * j / (self.links - 1) for j in range(self.links)]
        under, over = self._outlined("tail", pts, w, c)
        els = [*under, *over]
        if tuft := l.get("tuft"):
            els += self._chain("tuft", pts[-3:], (9, 17, 9), tuft)
        if stripes := l.get("stripes"):
            els += [Path(f"{self.id}_tr{j}", d=f"M0 {-w[j]:.1f}V{w[j]:.1f}", fill=None, stroke=stripes, stroke_width=8, cap="butt", x=self._is(lambda p, j=j: p[f"t{j}x"]), y=self._is(lambda p, j=j: p[f"t{j}y"]), rotation=self._is(lambda p, j=j: math.degrees(math.atan2(p[f"t{j + 1}y"] - p[f"t{j - 1}y"], p[f"t{j + 1}x"] - p[f"t{j - 1}x"])))) for j in range(1, self.links - 1, 2)]
        if tip := l.get("tailtip"):
            if pale(tip) and not pale(c):
                els = [*self._chain("tipo", pts[-3:], [v + 3.2 for v in w[-3:]], WHITE_LINE), *els]
            els += self._chain("tip", pts[-3:], [v + 0.4 for v in w[-3:]], tip)
        if kind == "pompom":
            els.append(Ellipse(f"{self.id}_pom", x=self._is(lambda p: p[f"t{self.links - 2}x"]), y=self._is(lambda p: p[f"t{self.links - 2}y"]), rx=25, fill=l.get("curls", c)))
        return els

    def _skull(self) -> str:
        half = {"cat": [(0, -112), (62, -108), (110, -66), (134, 0), (130, 50), (94, 96), (44, 113), (0, 115)], "rabbit": [(0, -128), (56, -117), (94, -70), (112, 0), (112, 54), (84, 100), (40, 118), (0, 121)],
                "cow": [(0, -116), (58, -110), (90, -66), (94, -6), (84, 46), (90, 98), (60, 134), (0, 140)], "pig": [(0, -106), (62, -102), (108, -62), (126, 0), (122, 54), (88, 98), (42, 113), (0, 115)],
                "horse": [(0, -122), (48, -114), (80, -70), (84, -6), (70, 50), (70, 108), (50, 150), (0, 160)], "dog": [(0, -126), (62, -118), (106, -76), (124, -8), (128, 50), (96, 98), (46, 117), (0, 120)], "fox": [(0, -116), (62, -110), (108, -68), (136, 6), (134, 52), (88, 98), (42, 117), (0, 120)]}[self.kind]
        return curve([*half, *[(-x, y) for x, y in half[-2:0:-1]]])

    def _ears4(self) -> tuple[list[Element], list[Element]]:
        """Behind the skull and over it. Each one turns on its root with the feelings."""
        kind = self.look.get("ears", {"cow": "side", "horse": "small", "pig": "fold"}.get(self.kind, "point"))
        own = self.look.get("points") or self.look.get("ear") or (self.look.get("patch") or [None, None])[1]
        c, i = own or self.skin, f"{self.id}_ear"
        inner = colour.mix(self.skin if not pale(self.skin) else "#ffffff", "#f28d92", 0.6) if self.kind != "fox" else "#5a3a2c"
        big = kind == "big" or self.kind in ("cat", "fox")
        root, out, hole = {
            "point": ((74, -92), [(26, -106, Q), (68, -168 if not big else -180), (87, -196 if not big else -214, Q), (102, -160 if not big else -172), (108, -50, Q)], [(54, -112, Q), (88, -168 if not big else -180, Q), (108, -72, Q)]),
            "floppy": ((92, -98), [(56, -114, Q), (112, -120), (156, -62), (162, 34), (134, 62), (108, 18), (92, -44)], None),
            "curly": ((98, -84), [(70, -108), (112, -122), (146, -98), (166, -56), (160, -14), (174, 28), (148, 62), (112, 60), (94, 24), (98, -30)], None),
            "long": ((48, -104), [(18, -104, Q), (20, -200), (46, -292), (78, -290), (88, -204), (78, -96, Q)], [(38, -124), (40, -206), (54, -266), (68, -256), (70, -196), (60, -122)]),
            "side": ((82, -58), [(66, -74, Q), (112, -98), (168, -84), (186, -58, Q), (150, -34), (104, -30), (70, -40, Q)], [(96, -68), (134, -80), (166, -62), (134, -46)]),
            "small": ((44, -100), [(24, -96, Q), (30, -166), (50, -190, Q), (72, -160), (78, -88, Q)], [(36, -112), (44, -152), (52, -168, Q), (62, -146), (62, -104)]),
            "fold": ((78, -88), [(36, -100, Q), (62, -140), (112, -146), (140, -112), (134, -60, Q), (106, -88), (84, -78, Q)], None),
            "lop": ((84, -104), [(44, -118, Q), (104, -132), (146, -72), (158, 40), (142, 118), (112, 122), (98, 50), (92, -44)], None)}["point" if kind == "big" else kind]
        groups = []
        for s in (-1, 1):
            shift = -12 * self.turn - (8 * self.turn if s > 0 else 0)
            put = lambda pts, s=s: curve([(s * (x - root[0]), y - root[1], *r) for x, y, *r in pts])
            kids: list[Element] = [Path(f"{i}{s + 1}_o", d=put(out), fill=WHITE_LINE, stroke=WHITE_LINE, stroke_width=7 if pale(c) else 0)] if pale(c) else []
            kids.append(Path(f"{i}{s + 1}_f", d=put(out), fill=c))
            if hole:
                kids.append(Path(f"{i}{s + 1}_h", d=put(hole), fill=inner))
            sway = (s if hole and self.kind != "rabbit" else -1 if hole else s) * (0.75 if hole else -0.35)
            groups.append(Group(f"{i}{s + 1}", x=s * root[0] + shift, y=root[1] + (14 if hole and self.kind != "rabbit" else 8 if hole else 0), rotation=self._is(lambda p, sway=sway: sway * p["ears"]), children=kids))
        if self.kind == "cow":
            tip = [Path(f"{i}h{s + 1}", d=curve([(s * 40 - 8 * self.turn, -96, Q), (s * 62 - 8 * self.turn, -132), (s * 58 - 8 * self.turn, -166, Q), (s * 88 - 8 * self.turn, -140), (s * 82 - 8 * self.turn, -84, Q)]), fill=self.look["horns"], stroke=ink(self.look["horns"]), stroke_width=3) for s in (-1, 1)] if self.look.get("horns") else []
            return [*tip, *groups], []
        return (groups, []) if hole else ([], groups)

    def _says(self, rows: list) -> list[tuple[float, str]]:
        return [(t, "omega" if m == "smile" and self.kind not in HOOFED else m) for t, m in super()._says(rows)]

    def _marks(self, d: str) -> list[Element]:
        """What is painted on the skull: mask, blaze, patches, stripes."""
        l, i, fx, out = self.look, f"{self.id}_mk", self.turn * 24, []
        if patch := l.get("patch"):
            out += [Path(f"{i}p{n}", d=curve([(s * 14 + fx * 0.6, -150), (s * 34 + fx * 0.6, -60), (s * 70 + fx * 0.4, 16 if self.kind == "rabbit" else -14), (s * 150, 30), (s * 160, -150)]), fill=c) for n, (s, c) in enumerate(zip((-1, 1), patch, strict=True))]
        if self.breed == "husky":
            out.append(Path(f"{i}h", d=curve([(fx, -34, Q), (fx + 40, -58), (fx + 92, -34), (150, 20), (150, 140), (-150, 140), (-150, 20), (fx - 92, -34), (fx - 40, -58)]), fill=l["mask"]))
        elif self.kind in ("dog", "fox") and (mask := l.get("mask")):
            out.append(Path(f"{i}m", d=curve([(fx, 30, Q), (fx + 34, 14), (fx + 80, 26), (150, 6, Q), (150, 140), (-150, 140), (-150, 6, Q), (fx - 80, 26), (fx - 34, 14)]), fill=mask))
        if blaze := l.get("blaze"):
            low = 40 if self.kind != "horse" else 96
            out.append(Path(f"{i}b", d=curve([(fx * 0.6 - 4, -140, Q), (fx * 0.6 + 6, -140, Q), (fx + 15, -40), (fx + (40 if self.kind != "horse" else 18), low, Q), (fx - (40 if self.kind != "horse" else 18), low, Q), (fx - 15, -40)]), fill=blaze))
        if stripes := l.get("stripes"):
            out += [Path(f"{i}s{n}", d=curve([(x + fx * 0.6 - 7, -130, Q), (x + fx * 0.6 + 7, -130, Q), (x * 0.86 + fx * 0.8, h, Q)]), fill=stripes) for n, (x, h) in enumerate(((-34, -66), (0, -54), (34, -66)))]
            out += [Path(f"{i}c{s + 1}{n}", d=curve([(s * 150, y - 6, Q), (s * 150, y + 6, Q), (s * 104 + 4 * self.turn, y + 1, Q)]), fill=stripes) for s in (-1, 1) for n, y in enumerate((14, 42))]
        if points := l.get("points"):
            out.append(Path(f"{i}t", d=curve([(fx, -34), (fx + 26, 8), (fx + 62, 34), (fx + 60, 78), (fx + 34, 104), (fx, 109), (fx - 34, 104), (fx - 60, 78), (fx - 62, 34), (fx - 26, 8)]), fill=colour.mix(self.skin, points, 0.62)))
        return out

    def _dye(self, rows: list, e: Element) -> None:
        """The marks of the coat take the colour of the feeling with it: a red dog with a white mask would be half angry."""
        for k in getattr(e, "children", ()):
            self._dye(rows, k)
        if isinstance(fill := getattr(e, "fill", None), str) and re.search(r"_(mk\w+|muzzle|muz|ear\d_f|sp\d|top\d)$", e.id):
            own, self.skin = self.skin, fill
            e.fill = self._tinted(rows)                                        # type: ignore[attr-defined]
            self.skin = own

    def _head4(self, duration: float) -> Group:
        i, k, rows, l, a = f"{self.id}_head", self.k_head, self._rows(), self.look, self.accent
        skin, line, d, fx = self._tinted(rows), ink(self.skin), self._skull(), self.turn * 24
        low, high = self._ears4()
        mass: list[Element] = [*low, *self._edge("skull_w", d, self.skin), self._p("skull", d, skin)]
        if marks := self._marks(d):
            mass.append(Group(f"{i}_marks", children=marks, clip=Path(f"{i}_mc", d=d)))
        if l.get("curls"):
            mass += [Ellipse(f"{i}_top{n}", x=x, y=y, rx=r, fill=l["curls"]) for n, (x, y, r) in enumerate(((-52, -112, 38), (0, -138, 46), (52, -112, 38), (0, -100, 48)))]
        muzzle = l.get("mask") if self.breed != "siamese" else None
        if self.kind in HOOFED:
            c = l["muzzle"]
            at = {"cow": (fx * 0.7, 98, 74, 42), "horse": (fx * 0.7, 122, 56, 40), "pig": (fx, 46, 41, 30)}[self.kind]
            holes = {"cow": (30, -14, 8, 6), "horse": (26, -8, 7, 9), "pig": (14, 0, 6, 9)}[self.kind]
            nose = Ellipse(f"{i}_muz", x=at[0], y=at[1], rx=at[2], ry=at[3], fill=c)
            mass += [Group(f"{i}_muzc", children=[nose], clip=Path(f"{i}_muzk", d=d)), *[Ellipse(f"{i}_no{s + 1}", x=at[0] + s * holes[0], y=at[1] + holes[1], rx=holes[2], ry=holes[3], fill=ink(c)) for s in (-1, 1)]]
        elif self.kind in ("cat", "rabbit"):
            c = muzzle or (l["belly"] if l.get("belly") else None)
            if c:
                mass.append(self._p("muzzle", curve([(fx, 24), (fx + 34, 34), (fx + 48, 66), (fx + 30, 94), (fx, 100), (fx - 30, 94), (fx - 48, 66), (fx - 34, 34)]), c))
        elif not muzzle:
            mass.append(self._p("muzzle", curve([(fx, 16), (fx + 44, 32), (fx + 58, 70), (fx + 36, 102), (fx, 110), (fx - 36, 102), (fx - 58, 70), (fx - 44, 32)]), l.get("belly") or colour.light(self.skin, 0.45)))
        if spots := l.get("spots"):
            mass += [Ellipse(f"{i}_sp{s + 1}", x=fx + s * 40, y=-44, rx=11, ry=8, fill=spots) for s in (-1, 1)]
        if any(r.get("flush") for _, r in rows):
            for e in (*mass, *high):
                self._dye(rows, e)
        extra: list[Element] = []
        if mane := l.get("mane"):                                              # the hair that falls on the forehead
            extra.append(self._p("forelock", curve([(-34 + fx * 0.4, -128, Q), (4 + fx * 0.4, -142), (40 + fx * 0.4, -124, Q), (32 + fx * 0.6, -76), (14 + fx * 0.8, -34, Q), (2 + fx * 0.7, -66, Q), (-14 + fx * 0.7, -40, Q), (-26 + fx * 0.5, -82)]), mane))
        if self.kind == "cat":
            hair = {"fill": None, "stroke": "#8d8488" if not pale(self.skin) else WHITE_LINE, "stroke_width": 3.4}
            extra += [Path(f"{i}_wh{s + 1}{n}", d=f"M{fx + s * 92:.0f} {52 + 15 * n}L{fx + s * (142 - 10 * (s * self.turn > 0)):.0f} {44 + 22 * n}", **hair) for s in (-1, 1) for n in (0, 1)]
        if "cap" in self.extras:
            extra.append(self._p("cap", curve([(-104, -82, Q), (-88, -138), (-46, -166), (20, -164), (80, -134), (104, -82, Q), (160, -70), (150, -58, Q), (0, -72)]), a))
        if "beanie" in self.extras:
            extra += [self._p("bea", curve([(-96, -92, Q), (-80, -150), (0, -178), (80, -150), (96, -92, Q)]), a), self._p("bean", soft([(-104, -112), (104, -112), (106, -76), (-106, -76)], 16), ink(a)), Ellipse(f"{i}_beap", y=-184, rx=24, fill=colour.light(a, 0.7))]
        if "crown" in self.extras:
            extra.append(self._p("crown", soft([(-52, -108), (-62, -184), (-28, -152), (0, -196), (28, -152), (62, -184), (52, -108)], 7), "#f6c544"))
        if "bow" in self.extras:
            wing = lambda s: curve([(0, 0, Q), (s * 26, -34), (s * 58, -32), (s * 56, 26), (s * 26, 22)])
            extra.append(Group(f"{i}_bow", x=72, y=-104, rotation=24, children=[self._p("bow1", wing(1), a), self._p("bow2", wing(-1), a), Ellipse(f"{i}_bowk", rx=13, ry=15, fill=ink(a))]))
        kids: list[Element] = [Group(f"{i}_mass", children=mass, finish=self._brush(1))]
        if high or extra:
            kids.append(Group(f"{i}_top", children=[*high, *extra], finish=self._brush(3)))
        face = self._features(duration, rows, line, fx)
        for eye in face.children:                                              # light irises, and the pupils of a dark coat; they follow the gaze and blink
            for dot in getattr(eye, "children", ()):
                if dot.id.endswith("_dot"):
                    if self._dark(self.skin):
                        dot.children[0].rx, dot.children[0].ry = 14, 16
                        dot.children.append(Ellipse(f"{dot.id}_pu", rx=5.5, ry=11 if self.kind == "cat" else 8, fill=EYE))
                    elif l.get("eyes"):
                        dot.children.insert(0, Ellipse(f"{dot.id}_ir", rx=17, ry=19, fill=l["eyes"]))
        if self.kind in ("cow", "horse"):                                      # a long face is narrow for the blush
            for e in face.children:
                if "_ck" in e.id:
                    side_, (out_, wide_) = 1 if e.x > 0 else -1, (50, 34) if self.kind == "cow" else (44, 28)
                    e.x, e.y, e.rx, e.ry = side_ * out_ - self.turn * 14, 40, wide_, 28
        if self.kind in HOOFED:                                                # their mouth is under a big nose
            down = {"cow": 46, "horse": 66, "pig": 21}[self.kind]
            face.children = [e for e in face.children if not e.id.endswith("_nose")]
            for e in face.children:
                if "_face_m_" in e.id:
                    e.y, e.x = e.y + down, -fx * 0.3 if self.kind != "pig" else 0
        face, cheeks = self._apart(face)
        kids[:0] = self._effects(rows, True)
        kids += [cheeks, face] if not high else [face]
        if high:                                                               # hanging ears fall over the cheeks
            kids.insert(next(n for n, e in enumerate(kids) if e.id == f"{i}_top"), cheeks)
        if self.carry is not None:
            kids.append(Group(f"{i}_carry", x=fx * 1.2, y=88, children=[self.carry]).scale(1 / k))
        fxs = self._effects(rows)
        if fxs:                                                                # letters and signs are not read backwards
            kids.append(Group(f"{i}_signs", scale_x=Fn(lambda t: 1 if self._flip(t) > 0 else -1), children=fxs))
        tilt = total(self._track(rows, "tilt", 0.0), self._is(lambda p: p["nod"]))
        return Group(i, x=self._is(lambda p: p["headx"]), y=self._is(lambda p: p["heady"]), rotation=tilt, children=kids).scale(k)

    def _collar(self) -> list[Element]:
        if not {"collar", "bell", "scarf"} & set(self.extras):
            return []
        i, k, a = f"{self.id}_collar", self.k_head, self.accent
        scarf = "scarf" in self.extras
        kids: list[Element] = [Path(f"{i}_b", d=curve([(-74, 70), (-60, 122), (0, 146), (62, 122), (76, 70), (0, 84)]) if not scarf else curve([(-90, 64), (-74, 134), (0, 164), (76, 134), (92, 64), (0, 80)]), fill=a)]
        if scarf:
            kids.append(Path(f"{i}_e", d=curve([(-58, 128, Q), (-18, 146, Q), (-30, 236, Q), (-76, 222, Q)]), fill=ink(a)))
        if "bell" in self.extras:
            kids += [Ellipse(f"{i}_d", x=8, y=148, rx=20, fill="#f6c544"), Path(f"{i}_l", d="M-10 146H26M8 150V160", fill=None, stroke="#b98718", stroke_width=4.5)]
        return [Group(i, x=self._is(lambda p: p["headx"] - 4), y=self._is(lambda p: p["heady"]), rotation=self._is(lambda p: p["nod"] * 0.4 + 8), children=kids).scale(k)]

    def element(self, duration: float) -> Group:
        """The finished animal, in local time of the scene."""
        i = self.id
        self.__dict__.setdefault("_names", {})
        self._poses = {n: self._pose(n) for n in {"stand", *(n for _, n in self.sits)}}
        self._seen = {}
        n = max(2, round(duration * 12))
        seen = [self.state(duration * k / n) for k in range(n + 1)]

        def part(name: str, kids: list[Element], brush: int, points: Sequence[str]) -> Group:
            """points: those of the pose that it covers. It rides on the first one, and turns with the line from there to the last."""
            a, z = points[0], points[-1]
            far = max(math.hypot(p[f"{c}x"] - p[f"{a}x"], p[f"{c}y"] - p[f"{a}y"]) for p in seen for c in points)
            return self._part(name, kids, brush, lambda p: (p[f"{a}x"], p[f"{a}y"], math.degrees(math.atan2(p[f"{z}y"] - p[f"{a}y"], p[f"{z}x"] - p[f"{a}x"]))), far + max(self.b.r) + 30)

        def leg(f: str, tail: str = "") -> Group:
            g = self._leg4(f)
            return part(f"{f}_part{tail}", [_copy(g, tail) if tail else g], 20 + FEET.index(f), [f"{f}{j}" for j in range(4)])

        spine = [f"s{j}" for j in range(SPINE)]
        hair: list[Element] = []
        if mane := self.look.get("mane"):
            k = self.b.r[2]                                                     # in the axes of the neck, 100 px long: it grows on its upper edge and falls in locks
            tips = [q for n in range(5) for q in ((92 - 20 * n, -k * (0.44 + 0.045 * n)), (80 - 20 * n, -k * (0.06 + 0.06 * n), Q))]
            d = curve([(-12, -k * 0.7, Q), (6, -k * 0.88), (40, -k * 0.9), (104, -k * 0.78, Q), (104, -k * 0.4, Q), *tips, (-8, -k * 0.6)])
            long = lambda p: math.hypot(p["n2x"] - p["n0x"], p["n2y"] - p["n0y"])
            hair = [Path(f"{i}_mane", d=d, fill=mane, x=self._is(lambda p: p["n0x"]), y=self._is(lambda p: p["n0y"]), rotation=self._is(lambda p: p["n0r"] + 0.8 * p["wave"]), scale_x=self._is(lambda p: long(p) / 100))]
        crest_ = lambda tail="": [part(f"crest{tail}", [_copy(e, tail) if tail else e for e in hair], 7, ("n0", "n1", "n2"))] if hair else []
        body = [part("tail_part", self._tail4(), 4, [f"t{j}" for j in range(self.links)]), leg("ff"), leg("bf"), part("trunk", self._trunk4(), 6, [*spine[:-1], "n0", "n2", spine[-1]]), *crest_(), leg("bn"), leg("fn"), *self._collar()]
        head = self._head4(duration)
        over = [n for n, s, z in self.acts if n in ("wash", "scratch")]
        kids = [*body, head]
        if over:                                                               # the paw goes in front of the face while it washes or scratches
            for act, feet in (("scratch", ("bn",)), ("wash", ("fn",))):
                busy = [(s, z) for n, s, z in self.acts if n == act]
                if busy:
                    kids.append(Group(f"{i}_{act}_up", opacity=Fn(lambda t, busy=busy: 1.0 if any(s + 0.08 <= t <= z - 0.08 for s, z in busy) else 0.0), children=[leg(f, "_up") for f in feet]))
        inner = Group(f"{i}_flip", scale_x=Fn(self._flip) if len(self.turns) > 1 else float(self.turns[0][1]), rotation=0, children=[Group(f"{i}_roll", y=-self.b.r[2], rotation=self._is(lambda p: p["roll"]), children=[Group(f"{i}_all", y=self.b.r[2], children=kids)])])
        moved = bool(self.leaps)
        inner.y = Fn(lambda t: -self.lift(t) / self.size) if moved else 0.0
        floor: list[Element] = []
        if self.shadow:
            wide = (self.b.chest[0] - self.b.hip[0]) / 2 + 52
            f = Ellipse(f"{i}_floor", y=1, rx=wide, ry=10, fill="#5a4a5a", opacity=0.13)
            f.x = Fn(lambda t: self._flip(t) * (self.state(t)["hx"] + self.state(t)["cx"]) / 2)
            if moved:
                f.y = Fn(lambda t: 1 - self._ground(t) / self.size)
                f.scale(Fn(lambda t: 1 - 0.5 * min(1.0, max(0.0, self.lift(t) - self._ground(t)) / (200 * self.size))))
            floor = [f]
        x = self.x
        if self.trips or self.leaps:
            start = self.x
            x = Fn(lambda t: (start.value(t) if hasattr(start, "value") else start) + self.travel(t))
        g = Group(i, x=x, y=self.y, children=[*floor, inner]).scale(self.size)
        g.person = self.traits
        return g


SPINE = 7                                                             # pieces of the chains


def _arc(r: float, a: float, z: float) -> str:
    """A piece of a circle around (0, 0), from angle a to z (0 ahead, clockwise)."""
    p = [(r * math.cos(math.radians(v)), r * math.sin(math.radians(v))) for v in (a, z)]
    return f"M{p[0][0]:.1f} {p[0][1]:.1f}A{r:.1f} {r:.1f} 0 0 1 {p[1][0]:.1f} {p[1][1]:.1f}"


def _copy(e: Element, tail: str) -> Element:
    """The same drawing with other ids."""
    from copy import copy
    c = copy(e)
    c.id = e.id + tail
    if isinstance(c, Group):
        c.children = [_copy(k, tail) for k in c.children]
    return c


dog, cat, rabbit, fox = (partial(Pet, breed=k) for k in ("dog", "cat", "rabbit", "fox"))
__all__ = ["ACTS", "BODIES", "BREEDS", "EXTRA4", "GAITS", "HOOFED", "POSTURES", "Beast", "Build", "Pet", "cat", "dog", "fox", "rabbit"]
