"""Where something is: the point or the box of any piece inside groups that turn, grow and walk, in the coordinates of the picture.

    x, y = where(figure, "ana_head", 1.2)                    # figure: what `ana.element(4)` returned
    box = extent(figure, 1.2)                                # what is seen of it: x0, y0, x1, y1
    for line in cut_heads(composition): print(line)          # who is out of the frame

For the people of vector-irasutoya there is something shorter: `ana.anchor("mouth")`.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterator
from typing import Any

from vectorframes.elements import Element, Extent, Group, union

Matrix = tuple[float, float, float, float, float, float]                       # a b c d e f, as in SVG
STILL: Matrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def matrix(e: Element, t: float) -> Matrix:
    """What an element does to what it holds."""
    x, y, r, sx, sy = (e.prop(p, t) for p in ("x", "y", "rotation", "scale_x", "scale_y"))
    c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
    return c * sx, s * sx, -s * sy, c * sy, x, y


def times(m: Matrix, n: Matrix) -> Matrix:
    """First n, then m."""
    a, b, c, d, e, f = m
    return a * n[0] + c * n[1], b * n[0] + d * n[1], a * n[2] + c * n[3], b * n[2] + d * n[3], a * n[4] + c * n[5] + e, b * n[4] + d * n[5] + f


def carry(m: Matrix, x: float, y: float) -> tuple[float, float]:
    return m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]


def chain(root: Element, id: str) -> list[Element]:
    """The groups from `root` to the element called `id`, both included."""
    if root.id == id or getattr(root, "was", None) == id:                      # `was`: the name before a copy in another time (shaders.retimed)
        return [root]
    for c in getattr(root, "children", ()):
        if found := chain(c, id):
            return [root, *found]
    return []


def spot(root: Element, id: str, x: float = 0.0, y: float = 0.0) -> Callable[[float], tuple[float, float]]:
    """The same as `where`, as a function of the time, that looks for the piece only once."""
    way = chain(root, id)
    if not way:
        raise ValueError(f"there is no {id!r} inside {root.id!r}")

    def at(t: float) -> tuple[float, float]:
        m = STILL
        for e in way:
            m = times(m, matrix(e, t))
        return carry(m, x, y)

    return at


def where(root: Element, id: str, t: float = 0.0, x: float = 0.0, y: float = 0.0) -> tuple[float, float]:
    """Where the origin of a piece is at t, or its point (x, y)."""
    return spot(root, id, x, y)(t)


def extent(e: Element, t: float = 0.0, skip: Callable[[Element], bool] = lambda e: False, m: Matrix = STILL) -> Extent | None:
    """The box of what is seen of an element at t. skip: pieces that do not count."""
    if skip(e) or e.prop("opacity", t) < 0.02:
        return None
    m = times(m, matrix(e, t))
    if isinstance(e, Group) and e.clip is None and not hasattr(e, "edge"):         # `edge`: a cut that bends (deform)
        return union([b for c in e.children if (b := extent(c, t, skip, m)) is not None])
    if (box := e._box_at(t)) is None:
        return None
    ps = [carry(m, x, y) for x in (box[0], box[2]) for y in (box[1], box[3])]
    return min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)


def box(root: Element, id: str, t: float = 0.0) -> Extent | None:
    """The same of one piece inside `root`, without the signs of a feeling around a head; None if it is not there or is not seen."""
    way = chain(root, id)
    m = STILL
    for e in way[:-1]:
        m = times(m, matrix(e, t))
    return extent(way[-1], t, _sign, m) if way else None


_sign = lambda e: "_fx" in e.id                                                # the signs of a feeling, around a head, are not the head


def _name(e: Element) -> str:
    return getattr(e, "was", e.id)


def _people(e: Element, m: tuple[Element, ...] = ()) -> Iterator[tuple[tuple[Element, ...], Element]]:
    if getattr(e, "person", None):
        yield m, e
    else:
        for c in getattr(e, "children", ()):
            yield from _people(c, (*m, e))


def _out(b: Extent, comp: Any) -> bool:
    return b[2] < 0 or b[0] > comp.width or b[3] < 0 or b[1] > comp.height


def cut_heads(comp: Any, moments: int = 7) -> list[str]:
    """The people whose head is never whole in the picture: one that enters or leaves is not here, one that was placed too high or too large is."""
    out: list[str] = []
    for sc in comp.scenes:
        ts = [sc.duration * (k + 0.5) / moments for k in range(moments)]
        for over, who in (p for e in sc.elements for p in _people(e)):
            way = chain(who, f"{_name(who)}_head")
            if not way:
                continue
            worst: dict[str, float] = {}
            for t in ts:
                if any(e.prop("opacity", t) < 0.02 for e in (*over, *way)):
                    continue
                m = STILL
                for e in (*over, *way[:-1]):
                    m = times(m, matrix(e, t))
                if (b := extent(way[-1], t, _sign, m)) is None:
                    continue
                if _out(b, comp):                                              # is the rest of the body in the picture, without a head?
                    m = STILL
                    for e in over:
                        m = times(m, matrix(e, t))
                    if (body := extent(who, t, _sign, m)) is None or _out(body, comp):
                        continue
                gone = {"top": -b[1], "bottom": b[3] - comp.height, "left": -b[0], "right": b[2] - comp.width}
                side = max(gone, key=gone.__getitem__)
                if gone[side] <= 0.01 * max(comp.width, comp.height):
                    worst = {}
                    break
                worst[side] = max(worst.get(side, 0.0), gone[side])
            if worst:
                side = max(worst, key=worst.__getitem__)
                out.append(f"the head of {who.id!r} is never whole: {worst[side]:.0f} px of it are beyond the {side} of the picture. (x, y) is the floor between the feet"
                           + (f"; `{who.id}.fit({comp.width}, {comp.height})` places it" if who.person.get("style") == "Irasuto" else "") + ". If the close-up is on purpose, leave it")
    return out


def not_looking(comp: Any) -> list[str]:
    """Two people who talk to each other and look at the camera: the user rejected it. And who was turned over a dish, where nobody turns."""
    out: list[str] = []
    for sc in comp.scenes:
        there = [who for e in sc.elements for _, who in _people(e) if getattr(who, "looks", None)]
        out += [f"{w.id!r} eats, and who eats is seen from the front: its facing() is not used" for w in there if w.looks["eats"] and w.looks["asked"]]
        talk = sorted((w for w in there if w.looks["speech"]), key=lambda w: w.looks["speech"][0][0])
        if len(talk) > 1 and not any(w.looks["asked"] or w.looks["eats"] for w in talk) and all(v == "front" for w in talk for _, v in w.looks["sides"]):
            a, b = talk[0].id, talk[1].id
            out.append(f"{a!r} and {b!r} both talk and look at the camera. If they talk to each other: `{a}.talk(start, end, to={b})` turns both (profile=True for a dispute). If they talk to us, leave it")
    return out


def not_shown(comp: Any) -> list[str]:
    """What somebody presents and is not in the scene as it should be, or covers a face."""
    out: list[str] = []
    for sc in comp.scenes:
        every = {n: e for top in sc.elements for e in top.iter() for n in (e.id, _name(e))}
        there = [w for e in sc.elements for w in _people(e)]
        for _, who in there:
            for name, result, at in who.person.get("shows", ()):
                if result not in every:
                    out.append(f"{who.id!r} presents {name!r} and " + ("the scene has the drawing that you gave, which does not enter" if name in every else "it is not in the scene") + f": put what present() returns, `{name} = {who.id}.present({name}, at={at:g})`")
                    continue
                t = min(at + 0.9, sc.duration)
                card = _in(sc, result, t)
                if card is None:
                    continue
                if card[0] < -8 or card[1] < -8 or card[2] > comp.width + 8 or card[3] > comp.height + 8:
                    out.append(f"{name!r}, that {who.id!r} presents, is partly out of the picture: draw it around (0, 0) without x or y, and present() finds its place")
                for _, p in there:
                    face = _in(sc, f"{_name(p)}_face", t)
                    if face and (min(card[2], face[2]) - max(card[0], face[0])) > 0.3 * (face[2] - face[0]) and (min(card[3], face[3]) - max(card[1], face[1])) > 0.3 * (face[3] - face[1]):
                        out.append(f"{name!r} covers the face of {p.id!r}: draw it around (0, 0) without x or y, and present() finds its place")
    return out


def _in(sc: Any, id: str, t: float) -> Extent | None:
    """The box of a piece of a scene, in the picture."""
    for top in sc.elements:
        if way := chain(top, id):
            m = STILL
            for e in way[:-1]:
                if e.prop("opacity", t) < 0.02:
                    return None
                m = times(m, matrix(e, t))
            return extent(way[-1], t, _sign, m)
    return None


def people_notes(comp: Any) -> list[str]:
    """Everything that an agent should know about the people of a composition before it goes on."""
    return [*not_looking(comp), *not_shown(comp)]


def under(sc: Any, boxes: list[Extent], t: float) -> list[tuple[str, str]]:
    """What the boxes (of a sign, a balloon) cover at t in a scene: ("face", who) and ("card", what somebody presents)."""
    out = []
    for _, who in (p for e in sc.elements for p in _people(e)):
        things = [("face", _name(who), _in(sc, f"{_name(who)}_face", t))] + [("card", name, _in(sc, result, t)) for name, result, at in who.person.get("shows", ()) if at + 0.3 < t]
        for kind, name, b in things:
            if b and any(min(b[2], q[2]) - max(b[0], q[0]) > 0.25 * (b[2] - b[0]) and min(b[3], q[3]) - max(b[1], q[1]) > 0.2 * (b[3] - b[1]) for q in boxes):
                out.append((kind, name))
    return out
