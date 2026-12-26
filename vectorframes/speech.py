"""Where a balloon goes. Whoever writes a scene says who speaks and what; the place, the lines, the tail and the mouth come alone.

    line = leo.say("¡Pero si lo pagué!", at=1, until=3, to=ana)         # any scene: put `line` in it, with the people
    v.say(5, 7, "¡Pero si lo pagué!", "leo")                            # a video on the beat: the id of somebody (or of any element) of that scene

The balloon does not move while it is read. Its place is the cheapest one of a grid: near the head of who speaks, off every face, off the headline, the cards and the letters, inside what the apps leave free,
and nearer to who speaks than to anybody else.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from vectorframes import balloons, platforms
from vectorframes.anchor import STILL, _name, _people, _sign, chain, extent, matrix, times
from vectorframes.callouts import FONT, balloon, balloon_size
from vectorframes.elements import Element, Extent, Group

LINE = 16                                                                        # letters of a line that is read at a glance


def lines(text: str, most: int = LINE) -> str:
    """The text in up to three lines of a similar length. One that already has its line breaks stays as it is."""
    words = text.split()
    if "\n" in text or len(text) <= most or len(words) < 2:
        return text
    n = min(3, len(words), math.ceil(len(text) / most))

    def cut(ws: list[str], k: int) -> list[str]:
        if k == 1:
            return [" ".join(ws)]
        return min(([" ".join(ws[:i]), *cut(ws[i:], k - 1)] for i in range(1, len(ws) - k + 2)), key=lambda rows: max(map(len, rows)))
    return "\n".join(cut(words, n))


def reading(text: str) -> float:
    """The seconds that a balloon needs to be read."""
    return max(1.2, 0.5 + 0.06 * len(text))


def spoken(text: str) -> float:
    """The seconds that it takes to say it."""
    return 0.4 + 0.07 * len(text)


def _seen(elements: Sequence[Element], id: str, t: float) -> Extent | None:
    """The box in the picture of a piece, or None if it is not there."""
    for top in elements:
        if way := chain(top, id):
            m = STILL
            for e in way[:-1]:
                if e.prop("opacity", t) < 0.02:
                    return None
                m = times(m, matrix(e, t))
            return extent(way[-1], t, _sign, m)
    return None


def head(elements: Sequence[Element], who: str, t: float) -> Extent | None:
    """The box of the head of somebody. Of what has no head (a thing that speaks), all of it."""
    for part in ("head", "head_back"):
        if b := _seen(elements, f"{who}_{part}", t):
            return b
    return _seen(elements, who, t)


def speakers(elements: Sequence[Element]) -> list[str]:
    return [_name(p) for e in elements for _, p in _people(e)]


def tone(elements: Sequence[Element], who: str) -> str:
    """The colour of the balloons of somebody: one that they wear and that no other person of the scene has."""
    rows = [(_name(p), p.person.get("colours", ())) for e in elements for _, p in _people(e)]
    return balloons.tones(rows).get(who, "")


def there(elements: Sequence[Element], who: str) -> bool:
    return any(chain(e, who) for e in elements)


def _things(elements: Sequence[Element], t: float, area: float) -> list[Extent]:
    """What else is in the picture and is small enough to be something: a table, a television, a tree. Not the background."""
    out: list[Extent] = []

    def walk(e: Element, m: Any, deep: int) -> None:
        if len(out) >= 60 or getattr(e, "person", None) or isinstance(e, Said) or e.id.startswith("deco") or (b := extent(e, t, _sign, m)) is None:
            return
        if (b[2] - b[0]) * (b[3] - b[1]) < area:
            out.append(b)
        elif deep < 6:
            for c in reversed(getattr(e, "children", ())):
                walk(c, times(m, matrix(e, t)), deep + 1)
    for e in reversed(elements):                                               # from the front: a room of hundreds of pieces does not leave a card uncounted
        walk(e, STILL, 0)
    return out


def _over(a: Extent, b: Extent) -> float:
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def _gap(a: Extent, b: Extent) -> float:
    return math.hypot(max(0.0, a[0] - b[2], b[0] - a[2]), max(0.0, a[1] - b[3], b[1] - a[3]))


def _size(b: Extent) -> float:
    return max(1.0, (b[2] - b[0]) * (b[3] - b[1]))


def _tip(h: Extent, to: tuple[float, float]) -> tuple[float, float]:
    """Where the tail ends: on the edge of the head, on the way from the balloon to the mouth."""
    cx, cy, rx, ry = (h[0] + h[2]) / 2, (h[1] + h[3]) / 2, (h[2] - h[0]) / 2, (h[3] - h[1]) / 2
    mx, my = cx, cy + 0.35 * ry
    dx, dy = to[0] - mx, to[1] - my
    a, b, c = (dx / rx) ** 2 + (dy / ry) ** 2, 2 * (my - cy) * dy / ry**2, ((my - cy) / ry) ** 2 - 1
    k = (-b + math.sqrt(max(0.0, b * b - 4 * a * c))) / (2 * a) if a else 0.0
    k = min(k * 0.98, 0.8)
    return mx + dx * k, my + dy * k


@dataclass
class Place:
    to: tuple[float, float]                                                      # the middle of the balloon
    heads: list[tuple[float, Extent]]
    size: tuple[float, float]
    tone: str = ""                                                               # the colour of who speaks, that nobody else of the scene has

    def tip(self, t: float) -> tuple[float, float]:
        """The end of the tail at t: it follows the head."""
        rows = self.heads
        k = next((i for i in range(1, len(rows)) if rows[i][0] >= t), len(rows) - 1)
        (t0, a), (t1, b) = rows[max(0, k - 1)], rows[k]
        u = min(1.0, max(0.0, (t - t0) / (t1 - t0))) if t1 > t0 else 0.0
        return _tip(tuple(p + (q - p) * u for p, q in zip(a, b, strict=True)), self.to)  # type: ignore[arg-type]

    @property
    def box(self) -> Extent:
        (x, y), (w, h) = self.to, self.size
        return x - w / 2, y - h / 2, x + w / 2, y + h / 2


def place(elements: Sequence[Element], who: str, start: float, end: float, text: str, *, size: float = 50, family: str = FONT, taken: Sequence[Extent] = (), ceiling: float = 0.0,
          frame: tuple[float, float] = (1080, 1920), style: str = "", name: str = "") -> Place | None:
    """The best place for what `who` says between two seconds of the scene. taken: other boxes that have to be seen. ceiling: the y where the headline ends. None if they are not seen."""
    from vectorframes.layout import text_boxes

    w, h = balloon_size(text, size, family, style, name)
    n = max(3, min(7, round((end - start) / 0.4)))
    ts = [start + 0.05 + max(0.0, end - start - 0.1) * k / (n - 1) for k in range(n)]
    heads = [(t, b) for t in ts if (b := head(elements, who, t))]
    if not heads:
        return None
    look = [heads[round(k * (len(heads) - 1) / 2)] for k in range(3)] if len(heads) > 2 else heads
    people = speakers(elements)
    (W, H), rail = frame, None
    x0, y0, x1, y1 = 30.0, 30.0, W - 30, H - 30
    if platforms.vertical(W, H):
        (x0, y0, x1, y1), rail = platforms.scaled(W, H)
        x0, x1 = x0 - 25, x1 + 25                                              # its letters begin some 27 px inside
    y0 = max(y0, ceiling)
    air = 34 if balloons.style_of(style) == "classic" else 62                  # the tail of the others bends: it likes some room, but never at the price of covering something
    scenes = []
    for t, mine in look:
        faces = [b for p in people if p != who and (b := head(elements, p, t))]
        bodies = [b for p in people if (b := _seen(elements, p, t))]
        cards = [b for e in elements for _, p in _people(e) for _, shown, at in p.person.get("shows", ()) if at < end and (b := _seen(elements, shown, t))]
        words = [(q.x0, q.y0, q.x1, q.y1) for q in text_boxes([e for e in elements if not isinstance(e, Said)], t)]
        things = _things(elements, t, 0.25 * W * H)
        read = [b for b in things if any(_over(b, q) > 0.6 * _size(q) for q in words)]     # cards: their pictures count as much as their words
        scenes.append((mine, faces, bodies, [*cards, *words, *read, *taken], [b for b in things if b not in read]))

    def cost(cx: float, cy: float) -> float:
        b, out = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 0.0
        hides = doubt = 0.0                                                             # the worst moment: a card that comes at the end has to be read too
        for mine, faces, bodies, solid, things in scenes:
            far = _gap(b, mine)
            out += 0.012 * max(0.0, far - air) + (0.05 * (30 - far) if far < 30 else 0.0) + 0.01 * max(0.0, air - 4 - max(30.0, far)) + (1.2 if far < 10 else 0.0) + (2.0 if _over(b, mine) else 0.0) + 60 * _over(b, mine) / _size(mine)
            tip = _tip(mine, (cx, cy))
            crosses = lambda f, tip=tip: any(f[0] < tip[0] + (cx - tip[0]) * u < f[2] and f[1] < tip[1] + (cy - tip[1]) * u < f[3] for u in (0.05, 0.2, 0.35, 0.5, 0.65, 0.8))
            for f in faces:
                if q := _over(b, f):
                    out += 6 + 60 * q / _size(f)
                doubt = max(doubt, 4.0 * (_gap(b, f) < far))                   # whose is it?
                if b[3] < f[3]:                                                # the air over another head is for what that one says
                    out += 1.5 * max(0.0, min(b[2], f[2]) - max(b[0], f[0])) / (f[2] - f[0])
                if crosses(f):
                    out += 8
            hides = max(hides, sum(5 + 12 * q / _size(b) for s in solid if (q := _over(b, s))) + sum(6 for s in solid if crosses(s)) + 1.5 * min(1.0, sum(_over(b, s) for s in things) / _size(b)))
            out += 1.2 * min(1.0, sum(_over(b, s) for s in bodies) / _size(b))
            out += 2.0 * max(0.0, cy - (mine[1] + mine[3]) / 2) / (mine[3] - mine[1])      # what is said comes from above
            out += 0.6 * abs(cx - (mine[0] + mine[2]) / 2) / (mine[2] - mine[0])
        return out / len(scenes) + hides + doubt

    best, found = math.inf, (0.0, 0.0)
    for top in (y0, min(y0, 0.1 * H)):                                         # with no room at all, higher
        for i in range(41):
            cy = top + h / 2 + (y1 - h - top) * i / 40
            right = rail[0] + 25 if rail and cy + h / 2 > rail[1] else x1
            for k in range(29):
                cx = x0 + w / 2 + (right - x0 - w) * k / 28 if right - x0 > w else (x0 + right) / 2
                if (c := cost(cx, cy)) < best:
                    best, found = c, (cx, cy)
        if best < math.inf:
            break
    return Place(found, heads, (w, h), tone(elements, who))


class Said(Group):
    """The balloon of `say()`. The scene tells it who else is there, and it finds its place the first time that it is drawn."""


def said(id: str, who: str, text: str, start: float, end: float, *, size: float = 50, family: str = FONT, frame: tuple[float, float] = (1080, 1920), style: str = "", name: str | None = None) -> Said:
    text, kept, name = lines(text), {}, balloons.title(who) if name is None else name
    ceiling = platforms.HEADLINE.get()

    def spot() -> Place:
        if "spot" not in kept:
            every = kept.get("around")
            if every is None:
                raise ValueError(f"what {who!r} says has to be in the same scene as {who!r}: return [..., {who}.element(D), line]")
            before = []
            for e in every:                                                      # two balloons at once: the second one makes room for the first
                for q in e.iter():
                    if isinstance(q, Said) and q.kept is kept:
                        break
                    if isinstance(q, Said) and q.when[0] < end and start < q.when[1]:
                        before.append(q.spot().box)
                else:
                    continue
                break
            found = place(every, who, start, end, text, size=size, family=family, taken=before, ceiling=ceiling, frame=frame, style=style, name=name)
            if found is None:
                raise ValueError(f"{who!r} says {text!r} at {start:g} s and is not in the scene then: put {who}.element(D) in it. There are: {', '.join(speakers(every)) or 'nobody'}")
            kept["spot"] = found
        return kept["spot"]

    b = balloon(id, text, lambda t: spot().tip(t), lambda t: spot().to, start=start, end=end, size=size, family=family, style=style, name=name)
    out = Said(id, x=b.x, y=b.y, scale_x=b.scale_x, scale_y=b.scale_y, opacity=b.opacity, children=b.children)
    out.kept, out.when, out.spot, out.who, out.dye = kept, (start, end), spot, who, getattr(b, "dye", None)
    return out


def gather(elements: Sequence[Element]) -> None:
    """A scene tells its balloons who is in it."""
    for top in elements:
        for e in top.iter():
            if isinstance(e, Said):
                if e.dye and "around" not in e.kept and (c := tone(elements, e.who)):
                    e.dye(c)
                e.kept.setdefault("around", elements)                            # the first one that asks: a shot is complete before it is copied to another time


# ----------------------------------------------------------------------------- a video on the beat
def windows(v: Any, a: float, b: float) -> dict[str, list[tuple[float, float]]]:
    """Who speaks between two beats, in seconds from the first one, so that their mouth moves."""
    out: dict[str, list[tuple[float, float]]] = {}
    for s in v.signs:
        if s.kind == "say" and isinstance(s.data["at"], str) and a <= s.a < b:
            out.setdefault(s.data["at"], []).append((since := v.clock.at(s.a - a), min(v.clock.at(min(s.b, b) - a), since + spoken(s.data["text"]))))
    return out


def named(v: Any, s: Any) -> str:
    """What the plate of a balloon of v.say says."""
    who, name = s.data["at"], s.data["name"]
    if name is not None or not isinstance(who, str):
        return name or ""
    if who in v.called:
        return v.called[who]
    people = (p for sc in v.film.scenes for e in sc.elements for _, p in _people(e) if _name(p) == who)
    found = next(people, None)                                                   # a thing that speaks has no name
    return (found.person.get("called") or balloons.title(who)) if found is not None else ""


def on_beat(v: Any, s: Any) -> Place | None:
    """The place of a balloon of v.say(a, b, text, "leo"), or None if it does not name somebody of the scene."""
    from vectorframes.pulse import film, names

    who = s.data["at"]
    if not isinstance(who, str) or not v.film:
        return None
    key = "place"
    if s.data.get(key, (None,))[0] is not v.film:
        t = v.clock.at(s.a) % v.clock.duration
        sc, start = next((sc, a) for sc, (a, b) in zip(v.film.scenes, v.film.windows(), strict=True) if a <= t < b + 1e-6)
        found = None
        if there(sc.elements, who):
            a, b = t - start, min(sc.duration, t - start + v.clock.at(s.b - s.a))
            before = [p.box for o in v.signs[:v.signs.index(s)] if o.kind == "say" and o.a < s.b and s.a < o.b and (p := on_beat(v, o))]
            if found := place(sc.elements, who, a, b, lines(s.data["text"]), family=v.letters, taken=before, ceiling=film.headline(v, s.a, s.b), style=s.data["style"] or v.balloons, name=named(v, s)):
                found.heads = [(q + start, h) for q, h in found.heads]
        elif ":" not in who and names.chosen(v, s, who) is None:
            raise ValueError(f"v.say({s.a:g}, ..., {s.data['text']!r}, {who!r}): nobody is called {who!r} in the scene of beat {s.a:g}. There are: {', '.join(speakers(sc.elements)) or 'no people'}")
        s.data[key] = (v.film, found)
    return s.data[key][1]


__all__ = ["LINE", "Place", "Said", "gather", "head", "lines", "named", "on_beat", "place", "reading", "said", "speakers", "spoken", "there", "tone", "windows"]

