"""The names of what is seen: a white dot on the thing, a line, and its name, that follows it while it moves. Nobody has to know what a little red ball is.

    v.name(9, 12.9, "red")                                             # GLÓBULO ROJO / lleva el oxígeno: the usual name of the pieces of `Body`
    v.name(17, 20, "platelet:0", "PLAQUETA", note="tapa la herida")    # that one: the first that was drawn, or the one drawn with who=0
    v.say(20, 22, "¡Yo lo tapo!", "platelet:4")                        # what it says, over its head

The pieces of `Body` say where they are each time they are drawn (`Canvas.marks`); what you draw yourself says it with `view.mark("crust", x, y, r)`. The place of the
card is found alone: near the thing, inside the safe area, over nothing that matters. `Pulse.check` says which pieces are seen and never named.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any

from vectorframes import platforms, speech

if TYPE_CHECKING:
    from vectorframes.pulse.video import Pulse

Point = tuple[float, float]
Mark = tuple[str, Any, float, float, float]                                    # kind, which one, x, y and radius on the canvas of 360x640

# What each piece is, in the words of somebody who has never studied it: name, and what it does
KNOWN: dict[str, dict[str, tuple[str, str]]] = {
    "es": {"red": ("GLÓBULO ROJO", "lleva el oxígeno"), "white": ("GLÓBULO BLANCO", "te defiende"), "platelet": ("PLAQUETA", "tapa las heridas"), "germ": ("BACTERIA", "puede infectarte"),
           "fibrin": ("FIBRINA", "hilos que sujetan"), "crust": ("COSTRA", "protege la herida"), "skin": ("PIEL", "tu barrera"), "fat": ("GRASA", "amortigua golpes"),
           "dermis": ("DERMIS", "la piel profunda"),
           "vessel": ("VASO SANGUÍNEO", "por aquí va la sangre"), "thread": ("COLÁGENO", "sostiene el vaso"), "toxin": ("TOXINA", "rompe lo que toca"), "drop": ("VENENO", ""),
           "antibody": ("ANTICUERPO", "atrapa la toxina"), "fang": ("COLMILLO", "es hueco"), "tube": ("SANGRE", "en un tubo")},
    "en": {"red": ("RED BLOOD CELL", "carries oxygen"), "white": ("WHITE BLOOD CELL", "defends you"), "platelet": ("PLATELET", "plugs wounds"), "germ": ("BACTERIUM", "can infect you"),
           "fibrin": ("FIBRIN", "threads that hold"), "crust": ("SCAB", "protects the wound"), "skin": ("SKIN", "your barrier"), "fat": ("FAT", "softens blows"),
           "dermis": ("DERMIS", "the deep skin"),
           "vessel": ("BLOOD VESSEL", "blood runs here"), "thread": ("COLLAGEN", "holds the vessel"), "toxin": ("TOXIN", "breaks what it touches"), "drop": ("VENOM", ""),
           "antibody": ("ANTIBODY", "grabs the toxin"), "fang": ("FANG", "it is hollow"), "tube": ("BLOOD", "in a tube")},
}
SAFE = tuple(round(q / 3) for q in platforms.SAFE)                               # as in video.py: what the apps do not cover
RIGHT = tuple(round(q / 3) for q in platforms.RAIL)
LONG = 2.0                                                                       # beats: what is seen for longer has to have a name
LATE = 5.0                                                                       # beats from when a thing is seen until its name


def of(what: str) -> tuple[str, str]:
    kind, _, who = what.partition(":")
    return kind, who


def default(v: Pulse, what: str) -> tuple[str, str]:
    table = KNOWN.get(v.language, KNOWN["en"])
    kind = of(what)[0]
    if kind not in table:
        raise ValueError(f"{kind!r} has no usual name: write it, v.name(a, b, {what!r}, \"SU NOMBRE\", note=\"qué hace\"). With a name: {', '.join(table)}")
    return table[kind]


# ----------------------------------------------------------------------------- where the things are
def _windows(elements: list, t: float, m: tuple = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)):
    """The windows of pixels that are seen at a moment, with the matrix that takes them to the frame."""
    from vectorframes.pulse.film import Pixels

    for e in elements:
        if e.prop("opacity", t) < 0.5:
            continue
        r, sx, sy, x, y = (e.prop(p, t) for p in ("rotation", "scale_x", "scale_y", "x", "y"))
        c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
        a, b, d, f = sx * c, sx * s, -sy * s, sy * c
        q = (m[0] * a + m[2] * b, m[1] * a + m[3] * b, m[0] * d + m[2] * f, m[1] * d + m[3] * f, m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5])
        if isinstance(e, Pixels):
            yield e, q
        elif kids := getattr(e, "children", None):
            yield from _windows(kids, t, q)


def marks(v: Pulse, t: float) -> list[Mark]:
    """What the pieces say of where they are at a moment, on the canvas of 360x640."""
    if not v.film:
        return v.painting(v._draw, t)[1] if v._draw else []
    i, local = v.film.scene_at(min(t + 1e-6, v.clock.duration - 1e-6))
    out = []
    for e, m in _windows([*v.film.scenes[i].elements], local):
        k = e.w / 1080
        for kind, who, x, y, r in v.painting(e.draw, local + e.start, e.sharp)[1]:
            px, py = (x * 3 - 540) * k, (y * 3 - 960) * k
            out.append((kind, who, (m[0] * px + m[2] * py + m[4]) / 3, (m[1] * px + m[3] * py + m[5]) / 3, r * k * math.hypot(m[0], m[1])))
    return out


def _inside(m: Mark) -> bool:
    """In sight. It may be lower than a text can go: the balls of fat are seen under the buttons of the app, and somebody asks what they are."""
    return 8 < m[2] < 352 and 52 < m[3] < 625


def _moments(v: Pulse, a: float, b: float) -> list[float]:
    """Moments of a sign, in seconds of the video."""
    t0, t1 = v.clock.at(a) + 0.12, v.clock.at(b) - 0.1
    n = max(2, min(7, round((t1 - t0) / 0.4)))
    return [(t0 + (t1 - t0) * k / (n - 1)) % v.clock.duration for k in range(n)]


def chosen(v: Pulse, s: Any, what: str) -> Any:
    """Which one of its kind a name follows: the one that was asked for, or the one that is in sight during the whole name, near the middle."""
    kind, who = of(what)
    if who:
        return who
    if (key := (id(s), what)) not in v._chosen:
        seen: dict[Any, list[Mark]] = {}
        ts = _moments(v, s.a, s.b)
        for t in ts:
            for m in marks(v, t):
                if m[0] == kind and _inside(m):
                    seen.setdefault(m[1], []).append(m)
        far = lambda ms: sum(math.dist(m[2:4], (180, 330)) for m in ms) / len(ms) - 2 * ms[0][4]
        v._chosen[key] = max(seen, key=lambda q: (len(seen[q]), -far(seen[q]))) if seen else None
    return v._chosen[key]


def where(v: Pulse, s: Any, what: str, t: float) -> Mark | None:
    """The mark of the thing that a sign follows, or None if it is not there."""
    kind, who = of(what)[0], chosen(v, s, what)
    return next((m for m in marks(v, t) if m[0] == kind and str(m[1]) == str(who)), None)


def target(v: Pulse, s: Any, at: Any, t: float) -> tuple[float, float, float] | None:
    """x, y and radius of what a sign points at: the name of a piece, a point, or a function of the seconds."""
    if isinstance(at, str):
        m = where(v, s, at, t)
        return m and m[2:]
    x, y = at(t) if callable(at) else at
    return x, y, 0.0


def rim(p: tuple[float, float, float], to: Point) -> Point:
    """Where the dot goes: on the thing, on the side of its card, so that it does not cover a face."""
    far = math.dist(p[:2], to) or 1.0
    return p[0] + (to[0] - p[0]) / far * 0.6 * p[2], p[1] + (to[1] - p[1]) / far * 0.6 * p[2]


# ----------------------------------------------------------------------------- where the card goes
def size(v: Pulse, text: str, note: str) -> Point:
    """Of the card of a name, on the canvas."""
    if v.film:
        from vectorframes.callouts import card_size

        w, h = card_size(text, note, family=v.letters)
        return w / 3, h / 3
    from vectorframes.pulse import letters

    return max(letters.width(text), letters.width(note) if note else 0) + 12, 13 + (12 if note else 0)


def _box(x: float, y: float, w: float, h: float) -> tuple[float, float, float, float]:
    return x - w / 2, y - h / 2, x + w / 2, y + h / 2


def _over(a: tuple, b: tuple) -> float:
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def _together(v: Pulse, s: Any, o: Any) -> bool:
    n = v.clock.beats
    return any(s.a < o.b + k and o.a + k < s.b for k in (-n, 0, n))


def taken(v: Pulse, s: Any) -> list[tuple]:
    """The boxes of the other signs that are open at some moment of this one."""
    out = []
    for o in v.signs:
        if o is s or not _together(v, s, o):
            continue
        if o.kind == "sign":
            n = len(o.data["lines"])
            out.append((0.0, 40.0, 360.0, v.sign_y(o) + 36 * n + (24 if o.data["note"] else 0)))
        elif o.kind == "tag" and (o.data["to"] is not None or id(o) in v._places):
            x, y = place(v, o, v.clock.at(o.a))
            out.append(_box(x, y, *size(v, o.data["text"], o.data["note"])))
    return out


def place(v: Pulse, s: Any, t: float) -> Point:
    """The middle of the card of a name. It does not move while it is read."""
    to = s.data["to"]
    if to is not None:
        return to(t) if callable(to) else to
    if id(s) in v._places:
        return v._places[id(s)]
    w, h = size(v, s.data["text"], s.data["note"])
    ts = _moments(v, s.a, s.b)
    things = [marks(v, q) for q in ts]
    goal = [p for q in ts if (p := target(v, s, s.data["at"], q))]
    boxes = taken(v, s)
    # what somebody says is over the head of who speaks
    for o in v.signs:
        if o.kind == "say" and _together(v, s, o) and (spot := speech.on_beat(v, o)):
            boxes.append(tuple(q / 3 for q in spot.box))
        elif o.kind == "say" and _together(v, s, o) and (p := target(v, o, o.data["at"], v.clock.at(o.a) + 0.2)):
            x, y = o.data["to"] or (p[0], p[1] - p[2] - 21)
            boxes.append((x - 60, y - 21, x + 60, y + 21))
    best, found = math.inf, (180.0, 440.0)
    for y in range(round(SAFE[1] + h / 2) + 1, round(SAFE[3] - h / 2), 9):
        right = RIGHT[0] if y + h / 2 > RIGHT[1] else SAFE[2]
        for x in {SAFE[0] + 4 + w / 2, right - 4 - w / 2, (SAFE[0] + right) / 2, SAFE[0] + 40 + w / 2, right - 40 - w / 2}:
            b = _box(x, y, w, h)
            if b[0] < SAFE[0] or b[2] > right:
                continue
            cost = sum(60.0 + _over(b, o) for o in boxes if _over(b, o))
            for ms in things:
                cost += sum((8 if kind == "_text" else 1) * _over(b, (mx - r, my - r, mx + r, my + r)) for kind, _, mx, my, r in ms if kind not in ("skin", "fat", "dermis")) / (250 * len(ts))
            for gx, gy, r in goal:
                gap = math.dist((gx, gy), (min(b[2], max(b[0], gx)), min(b[3], max(b[1], gy)))) - r
                cost += (0.02 * max(0.0, gap - 26) + (3.0 + 0.2 * (14 - gap) if gap < 14 else 0.0)) / len(goal)
            if cost < best:
                best, found = cost, (float(x), float(y))
    v._places[id(s)] = found
    return found


def settle(v: Pulse) -> None:
    """Every choice, made once before the frames are shared among processes."""
    for s in v.signs:
        if s.kind == "tag":
            place(v, s, v.clock.at(s.a))
        if s.kind in ("tag", "say") and isinstance(s.data["at"], str) and (s.kind == "tag" or not speech.on_beat(v, s)):
            chosen(v, s, s.data["at"])


# ----------------------------------------------------------------------------- what is missing
def outside(v: Pulse) -> list[str]:
    """The cards of a video with scenes that an app would cover: one that was put by hand, or one for which there was no room."""
    out = []
    for s in v.signs:
        if s.kind == "tag":
            x, y = place(v, s, v.clock.at(s.a))
            b = _box(x, y, *size(v, s.data["text"], s.data["note"]))
            if b[0] < SAFE[0] - 1 or b[1] < SAFE[1] or b[3] > SAFE[3] or b[2] > (RIGHT[0] if b[3] > RIGHT[1] else SAFE[2]) + 1:
                out.append(f"the name {s.data['text']!r} leaves the safe area at beat {s.a:g} (box {', '.join(f'{q:.0f}' for q in b)}; safe {SAFE}, and under y {RIGHT[1]} left of {RIGHT[0]})")
    return out


def problems(v: Pulse) -> list[str]:
    ck, out = v.clock, []
    table = KNOWN.get(v.language, KNOWN["en"])
    seen: dict[str, list[float]] = {}
    for k in range(ck.beats * 2):                                                 # twice per beat
        for kind in {m[0] for m in marks(v, ck.at(k / 2 + 0.2)) if _inside(m) and m[4] >= 4 and m[0] != "_text"}:
            seen.setdefault(kind, []).append(k / 2)
    named = {}
    for s in v.signs:
        if s.kind != "tag":
            continue
        if isinstance(s.data["at"], str):
            kind = of(s.data["at"])[0]
            named[kind] = min(s.a, named.get(kind, s.a))
            gone = [t for t in _moments(v, s.a, s.b) if where(v, s, s.data["at"], t) is None]
            if gone:
                out.append(f"the name {s.data['text']!r} points at nothing at beat {ck.to_beat(gone[0]):.1f}: {s.data['at']!r} is not in the picture then. Move it, or say which one with v.name(..., \"{kind}:3\")")
    for kind, bs in sorted(seen.items(), key=lambda q: q[1][0]):
        if len(bs) / 2 <= LONG or kind in v.plain or kind == "dermis":
            continue
        name, first = table.get(kind, (kind.upper(), ""))[0], bs[0]
        if kind not in named:
            out.append(f"nobody says what this is: {kind!r} is seen from beat {first:g} without a name. v.name({first:g}, {first + 4:g}, \"{kind}\") writes {name!r}, with a line to it")
        elif named[kind] > first + LATE:
            out.append(f"{name!r} is seen from beat {first:g} and its name comes at {named[kind]:g}: name a thing when it appears, at most {LATE:g} beats later")
    return out


__all__ = ["KNOWN", "chosen", "default", "marks", "outside", "place", "problems", "rim", "settle", "size", "target", "where"]
