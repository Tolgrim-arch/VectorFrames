"""People as jointed silhouettes, seen from the side, and seated people seen from above.

    who = person("ana", [(0, "sit"), (1.2, "sit"), (1.7, pose("point", head=-10))], x=540, y=1400, size=1.6, color="#223344")

A pose is a dict of angles. Each angle says where that bone points, away from the body, in degrees clockwise from up,
with the figure facing right: 90 is forward, 180 is down, 270 is back. `thigh shin foot arm fore` are the near side,
the same names with a 2 the far side (a missing one follows the near side), `torso` and `head` lean from vertical.
"""

from __future__ import annotations

import math
import random
from itertools import pairwise
from typing import Any

from vectorframes.animation import Anim, keys
from vectorframes.elements import Element, Ellipse, Group, Path
from vectorframes.technical import shade

LEG, UPPER, FORE = 98, 74, 72                    # lengths of thigh and shin, upper arm, forearm; a standing person is about 400 px tall
SOLE = 14                                        # from the ankle to the ground
NEAR = ("thigh", "shin", "foot", "arm", "fore")

Pose = dict[str, float]


def _p(torso: float, head: float, arm: float, fore: float, arm2: float, fore2: float, thigh: float, shin: float, thigh2: float, shin2: float, **more: float) -> Pose:
    return {"torso": torso, "head": head, "arm": arm, "fore": fore, "arm2": arm2, "fore2": fore2,
            "thigh": thigh, "shin": shin, "thigh2": thigh2, "shin2": shin2, "foot": 0, "foot2": 0, **more}


POSES: dict[str, Pose] = {
    "stand": _p(0, 0, 184, 174, 176, 166, 178, 181, 183, 185),
    "walk_a": _p(5, 2, 206, 190, 152, 128, 152, 170, 204, 220, foot2=24),
    "walk_b": _p(5, 2, 152, 128, 206, 190, 204, 220, 152, 170, foot=24),
    "run": _p(18, 6, 226, 140, 128, 52, 118, 186, 216, 262, foot2=60),
    "sit": _p(-2, 0, 164, 104, 158, 98, 92, 180, 88, 174),
    "type": _p(10, 14, 146, 88, 138, 82, 92, 184, 88, 178),
    "slump": _p(30, 58, 162, 128, 156, 120, 92, 182, 88, 176),
    "sit_floor": _p(4, 6, 130, 88, 122, 80, 46, 166, 40, 158),
    "hug_knees": _p(22, 50, 124, 62, 116, 56, 46, 166, 40, 158),
    "ledge": _p(-8, 0, 205, 192, 160, 120, 92, 175, 88, 168, foot=16, foot2=24),
    "lean_back": _p(-34, -48, 218, 204, 208, 196, 94, 160, 86, 146, foot=14, foot2=20),
    "crouch": _p(42, 20, 150, 110, 142, 102, 104, 214, 96, 206, foot=6),
    "reach": _p(8, 4, 100, 84, 170, 150, 176, 184, 190, 194),
    "point": _p(0, 0, 84, 84, 182, 172, 178, 181, 184, 186),
    "push": _p(26, 12, 96, 84, 90, 78, 150, 176, 206, 214, foot2=16),
    "cheer": _p(-4, -14, 24, 8, 336, 350, 176, 181, 186, 188),
    "clap": _p(-2, -4, 126, 44, 120, 40, 178, 181, 183, 185),
    "head_in_hands": _p(30, 52, 134, 8, 128, 2, 92, 182, 88, 176),
    "phone": _p(2, 26, 152, 50, 180, 168, 178, 181, 184, 186),
}

HEADS: dict[str, str] = {
    "round": "M-10 2C-12 -9 -5 -14 2 -13.5C9 -13 12.5 -8 12.5 -2C12.5 4 11 10 5 12L3 17H-7L-6 9C-9 7 -10 5 -10 2Z",
    "profile": "M-10 2C-12 -9 -5 -14 2 -13.5C8 -13 11 -9 11.5 -4L14.5 1L11.5 3C11.5 7 10 11 5 12L3 17H-7L-6 9C-9 7 -10 5 -10 2Z",
    "hood": "M-17 25C-18 14 -17 6 -17 -1C-18 -9 -22 -14 -20 -19C-10 -23 5 -21 11 -13C15.5 -6 15 3 12 9C10 14 10 19 13 25Z",
    "bun": "M-10 2C-11 0 -11 -2 -11 -4C-19 -3 -21 -12 -15 -15C-11 -17 -7 -15 -6 -12C-3 -14 0 -14 2 -13.5C8 -13 11 -9 11.5 -4L14.5 1L11.5 3C11.5 7 10 11 5 12L3 17H-7L-6 9C-9 7 -10 5 -10 2Z",
    "long": "M-15 22C-17 10 -16 2 -13 -7C-10 -15 -3 -17 3 -16C9 -15 12 -10 11.5 -4L14.5 1L11.5 3C11.5 7 10 11 5 12L3 17L1 22Z",
    "cap": "M-10 2C-11 -1 -12 -4 -11 -7C-9 -14 -3 -16 3 -15C8 -14 11 -11 11.5 -8L22 -6V-3L11.5 -4L14.5 1L11.5 3C11.5 7 10 11 5 12L3 17H-7L-6 9C-9 7 -10 5 -10 2Z",
}
_HOLE = "M8 -13.5C13.5 -8 14 2 10.5 9.5C6.5 5 5 -7 8 -13.5Z"                       # the opening of the hood: no face to be seen
_TORSO = "M-26 14L-33 -60L-32 -112L-16 -132H14L28 -108L27 -50L24 14L10 24H-14Z"
_SHOE = "M-16 -8L-14 -18H12L22 -6L44 4V14H-16Z"


def pose(base: str | Pose, **changes: float) -> Pose:
    """A pose of POSES (or yours) with some angles changed: pose("sit", head=-40)."""
    if isinstance(base, str) and base not in POSES:
        raise ValueError(f"no pose {base!r}: {', '.join(POSES)}")
    out = {**(POSES[base] if isinstance(base, str) else base), **changes}
    for k in NEAR:
        out.setdefault(k + "2", out.get(k, 0) - (6 if k != "foot" else 0))
    missing = [k for k in POSES["stand"] if k not in out]
    unknown = [k for k in out if k not in POSES["stand"]]
    if missing or unknown:
        raise ValueError("a pose " + " and ".join([f"needs {', '.join(missing)}"] * bool(missing) + [f"has no bone {', '.join(unknown)}"] * bool(unknown)))
    return out


def walk(t0: float, t1: float, step: float = 0.45, end: str | Pose = "stand") -> list[tuple[float, str | Pose, str]]:
    """Poses of a walk from t0 to t1, `step` seconds each step. Use anchor="ground" and move x
    linearly by about 165 * size px per step, or the feet slide."""
    n = max(1, round((t1 - t0) / step))
    return [(t0 + i * (t1 - t0) / n, end if i == n else ("walk_a", "walk_b")[i % 2], "sine_in_out") for i in range(n + 1)]


def _bone(id: str, length: float, w0: float, w1: float, fill: Any) -> Path:
    """Cut paper: from (0, 0) upwards, w0 wide at the joint and w1 at the end."""
    a, b, n = w0 / 2, w1 / 2, length
    return Path(id, d=f"M{-a} 0L{-b} {-n}L{-b * .6:.1f} {-n - b * .8:.1f}H{b * .6:.1f}L{b} {-n}L{a} 0L{a * .6:.1f} {a * .8:.1f}H{-a * .6:.1f}Z", fill=fill)


def person(id: str, poses: Any = "stand", x: Any = 0, y: Any = 0, size: float = 1.0, color: str = "#223344", far: str | None = None,
           head: str = "round", flip: bool = False, anchor: str = "foot", build: float = 1.0, held: Element | None = None) -> Group:
    """A person from the side, facing right (flip: left), about 400 px tall standing with size 1.

    poses: a pose, or [(time, pose, ease)], where a pose is a name of POSES or a dict; hold one by repeating it.
    (x, y) depends on anchor: "foot", the ground under the near foot, which stays planted while the rest moves; "ground", the ground
    under the hip, for walking (the lower foot is always on it); "hip", the seat, for chairs, ledges and people in the air.
    far: colour of the far arm and leg (default: a darker `color`). build: width of the limbs. held: an element in the near hand."""
    if head not in HEADS:
        raise ValueError(f"no head {head!r}: {', '.join(HEADS)}")
    if anchor not in ("foot", "ground", "hip"):
        raise ValueError("anchor is 'foot', 'ground' or 'hip'")
    raw = [(0.0, poses)] if isinstance(poses, (str, dict)) else list(poses)
    ks = [(p[0], pose(p[1]), p[2] if len(p) > 2 else "smooth") for p in raw]
    far = far or shade(color, -0.24)

    def turn(child: str, parent: str | None = None) -> Any:
        rows = [(t, p[child] - (p[parent] if parent else 0), e) for t, p, e in ks]
        return rows[0][1] if len(rows) == 1 else keys(*rows)

    def leg(k: str, fill: str) -> Group:
        shoe = Path(f"{id}_shoe{k}", y=-LEG, d=_SHOE, fill=fill, rotation=_flat(turn("foot" + k), turn("shin" + k)))
        shin = Group(f"{id}_shin{k}", y=-LEG, rotation=turn("shin" + k, "thigh" + k), children=[_bone(f"{id}_sb{k}", LEG, 34 * build, 24 * build, fill), shoe])
        return Group(f"{id}_thigh{k}", rotation=turn("thigh" + k), children=[_bone(f"{id}_hb{k}", LEG, 46 * build, 34 * build, fill), shin])

    def arm(k: str, fill: str, extra: list) -> Group:
        fore = Group(f"{id}_fore{k}", y=-UPPER, rotation=turn("fore" + k, "arm" + k), children=[_bone(f"{id}_fb{k}", FORE, 24 * build, 17 * build, fill), *extra])
        return Group(f"{id}_arm{k}", x=8 if k else 0, y=-112, rotation=turn("arm" + k, "torso"), children=[_bone(f"{id}_ab{k}", UPPER, 32 * build, 24 * build, fill), fore])

    hand = [Group(f"{id}_held", y=-FORE - 6, children=[held])] if held is not None else []
    skull = [Path(f"{id}_skull", y=-28, d=HEADS[head], fill=color, scale_x=2.1, scale_y=2.1)]
    if head == "hood":
        skull.append(Path(f"{id}_hole", y=-28, d=_HOLE, fill=shade(color, 0.22), scale_x=2.1, scale_y=2.1))
    trunk = Path(f"{id}_trunk", d=_TORSO, fill=color, scale_x=build)
    top = Group(f"{id}_torso", rotation=turn("torso"), children=[trunk, Group(f"{id}_head", y=-124, rotation=turn("head", "torso"), children=skull), arm("", color, hand)])
    back = Group(f"{id}_back", rotation=turn("torso"), children=[arm("2", far, [])])
    hip = Group(f"{id}_hip", children=[back, leg("2", far), leg("", color), top])
    if anchor != "hip":
        hip.x, hip.y = _planted([(turn("thigh" + k), turn("shin" + k)) for k in ("", "2")], [k[0] for k in ks])
        if anchor == "ground":
            hip.x = 0
    body = Group(id, x=x, y=y, children=[hip])
    body.scale(size)
    if flip:
        body.scale_x = -size
    return body


def _at(v: Any, t: float) -> float:
    return v.value(t) if isinstance(v, Anim) else v


def _sampled(f: Any, times: list[float]) -> Any:
    """f(t) as an Anim: exact enough between the poses, still outside them."""
    ts = sorted({a + (b - a) * i / 12 for a, b in pairwise(times) for i in range(13)})
    return f(times[0]) if not ts else keys(*[(t, f(t), "linear") for t in ts])


def _flat(foot: Any, shin: Any) -> Any:
    """The shoe keeps its angle with the ground, whatever the leg does."""
    if not isinstance(foot, Anim):
        return foot - shin
    return _sampled(lambda t: foot.value(t) - shin.value(t), [k.t for k in foot.keys])


def _planted(legs: list[tuple[Any, Any]], times: list[float]) -> tuple[Any, Any]:
    """Where the hip has to be for the near ankle to stay over x = 0, and the lower of the two feet on the ground."""
    def reach(leg: tuple[Any, Any], f: Any, t: float) -> float:
        return LEG * sum(f(math.radians(_at(bone, t))) for bone in leg)

    return (_sampled(lambda t: -reach(legs[0], math.sin, t), times),
            _sampled(lambda t: min(reach(leg, math.cos, t) for leg in legs) - SOLE, times))


_CHAIR = "M-34 -34H-24V-28H24V-34H34V24H-34ZM-26 24H-16V36H-26ZM16 24H26V36H16ZM-40 36H40V48H-40Z"
_THIGHS = ("M-25 2L-23 -44L-24 -58H-8L-7 -44L-3 2ZM3 2L7 -44L8 -58H24L23 -44L25 2Z",
           "M-27 2L-32 -40L-35 -53L-20 -58L-15 -44L-3 2ZM3 2L15 -44L20 -58L35 -53L32 -40L27 2Z",
           "M-25 2L-10 -46L-6 -59L9 -55L6 -40L-3 2ZM3 2L9 -36L10 -50H26L24 -36L25 2Z")


def chair_above(id: str, color: str, **kw: Any) -> Path:
    """A chair from above, 80 x 82 px, whose sitter looks up the screen."""
    return Path(id, d=_CHAIR, fill=color, **kw)


def person_above(id: str, color: str, dark: str, x: float = 0, y: float = 0, seed: int = 0, size: float = 1.0) -> Group:
    """Somebody seated, from above: thighs, shoes, shoulders and head, on a `chair_above` at the same (x, y). seed: posture, never two equal in a row.

    Head and legs are `dark`, shoulders `color`: a disc inside a disc is read as an eye. Light the floor in tiles, not in rings around them."""
    r = random.Random(seed)
    g = Group(id, x=x, y=y + 4 * size, rotation=r.uniform(-6, 6), children=[
        Path(f"{id}_legs", d=_THIGHS[seed % 3], fill=dark),
        Path(f"{id}_sh", d="M-46 8L-38 -8L-14 -14H14L38 -8L46 8L42 26L18 24H-18L-42 26Z", fill=color, rotation=r.uniform(-8, 8)),
        Ellipse(f"{id}_head", x=r.uniform(-7, 7), y=r.uniform(-8, 0), rx=17, ry=20, fill=dark)])
    return g.scale(size)
