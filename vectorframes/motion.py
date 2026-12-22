"""Choreography: a timeline with relative positions, staggers with an origin, follow-through, held poses and text by pieces.

Everything ends in the same `Anim`s as writing `keys(...)` by hand, so preview and render stay identical.
"""

from __future__ import annotations

import math
import random
import re
from collections.abc import Callable
from typing import Any

from vectorframes.animation import Anim, Key
from vectorframes.captions import measure
from vectorframes.easing import resolve
from vectorframes.elements import Element, Group, Rect, Text


class Timeline:
    """Sequence movements by relation instead of by absolute seconds, so retiming one moves the ones that depend on it.

        tl = Timeline(ease=look.EASE)
        tl.to(card, 0.5, y=900)                      # after the previous one ends
        tl.to(shadow, 0.5, at="<0.08", opacity=0.4)  # 0.08 s after the previous one started
        tl.label("read", s.T("léelo"))
        tl.to(clause, 0.3, at="read-=0.2", scale=1.1)

    at: seconds | "+=0.3" / "-=0.2" (from the end of the whole timeline) | "<", "<0.1" (previous start) | ">", ">-0.1" (previous end) |
    "label", "label+=0.2". `to` starts from the value that the element has at that moment. `scale` sets both axes.
    """

    def __init__(self, start: float = 0.0, *, ease: Any = "smooth") -> None:
        self.ease, self.end, self._prev = ease, start, (start, start)
        self.labels: dict[str, float] = {}
        self._keys: dict[tuple[int, str], list[Key]] = {}
        self._owners: list[Element] = []  # keeps the elements alive: _keys is indexed by id()

    def time(self, at: float | str | None) -> float:
        if at is None:
            return self.end
        if not isinstance(at, str):
            return float(at)
        if m := re.fullmatch(r"([+-])=(\d*\.?\d+)", at):
            return self.end + float(m.group(1) + m.group(2))
        if m := re.fullmatch(r"([<>])([+-]?\d*\.?\d+)?", at):
            return self._prev["<>".index(m.group(1))] + float(m.group(2) or 0)
        if (m := re.fullmatch(r"(.+?)(?:([+-])=(\d*\.?\d+))?", at)) and m.group(1) in self.labels:
            return self.labels[m.group(1)] + float((m.group(2) or "+") + (m.group(3) or "0"))
        raise ValueError(f"timeline position {at!r}: use seconds, '+=0.3', '<0.1', '>', or a label ({', '.join(self.labels) or 'none defined'})")

    def label(self, name: str, at: float | str | None = None) -> Timeline:
        self.labels[name] = self.time(at)
        return self

    def wait(self, seconds: float) -> Timeline:
        """Stillness, on purpose."""
        self.end += seconds
        self._prev = (self.end, self.end)
        return self

    def to(self, el: Element, dur: float, *, at: float | str | None = None, ease: Any = None, **props: float) -> Timeline:
        t0 = self.time(at)
        if t0 < 0:
            raise ValueError(f"{el.id!r} would start at {t0:.2f} s, before the scene")
        if "scale" in props:
            v = props.pop("scale")
            props = {"scale_x": v, "scale_y": v, **props}
        for name, value in props.items():
            if not hasattr(el, name):
                raise ValueError(f"{el.id!r} has no property {name!r}")
            ks = self._keys.get((id(el), name))
            if ks is None:
                now = getattr(el, name)
                if isinstance(now, Anim):
                    raise ValueError(f"{el.id!r}.{name} is already animated outside this timeline")
                ks = self._keys[(id(el), name)] = [Key(0.0, float(now))]
                self._owners.append(el)
            if t0 < ks[-1].t - 1e-6:
                raise ValueError(f"{el.id!r}.{name}: this movement starts at {t0:.2f} s and the previous one ends at {ks[-1].t:.2f} s")
            if t0 > ks[-1].t:
                ks.append(Key(t0, ks[-1].value, "hold"))
            ks.append(Key(t0 + max(dur, 1e-3), float(value), self.ease if ease is None else ease))
            setattr(el, name, Anim(list(ks)))
        self._prev = (t0, t0 + dur)
        self.end = max(self.end, t0 + dur)
        return self

    def set(self, el: Element, *, at: float | str | None = None, **props: float) -> Timeline:
        """Change from one frame to the next: a switch, a print, a cut."""
        return self.to(el, 0.0, at=at, ease="hold", **props)


def spread(n: int, t0: float, total: float, *, origin: str | int = "start", ease: Any = "linear", seed: int = 1) -> list[float]:
    """Start times of n items inside `total` seconds, by distance to a cause: start | end | center | edges | random, or the index of the item it leaves from.

    `ease="in"` gathers speed at the end of the wave, `"out"` begins in a burst.
    """
    if n < 1:
        return []
    if origin == "random":
        order = list(range(n))
        random.Random(seed).shuffle(order)
        dist = [float(k) for k in order]
    elif isinstance(origin, int):
        dist = [abs(i - origin) for i in range(n)]
    else:
        mid = (n - 1) / 2
        try:
            dist = [{"start": i, "end": n - 1 - i, "center": abs(i - mid), "edges": mid - abs(i - mid)}[origin] for i in range(n)]
        except KeyError:
            raise ValueError(f"origin {origin!r}: use start, end, center, edges, random or an index") from None
    lo, hi, f = min(dist), max(dist), resolve(ease)
    return [round(t0 + (total * f((d - lo) / (hi - lo)) if hi > lo else 0.0), 4) for d in dist]


class _Derived(Anim):
    def __init__(self, fn: Callable[[float], float]) -> None:
        super().__init__([])
        self.fn = fn

    def value(self, t: float) -> float:
        return self.fn(t)


def follow(lead: Anim, delay: float = 0.08, *, gain: float = 1.0, rest: float | None = None) -> Anim:
    """What is attached arrives later: the same movement `delay` s after, multiplied by `gain` around `rest` (default: its value at 0)."""
    base = lead.value(0.0) if rest is None else rest
    return _Derived(lambda t: base + (lead.value(t - delay) - base) * gain)


def drag(lead: Anim, amount: float, *, window: float = 0.1) -> Anim:
    """A value proportional to the speed of `lead` (units per second × amount): tilt of a card that is carried, lean of a character, stretch."""
    return _Derived(lambda t: (lead.value(t) - lead.value(t - window)) / window * amount)


def on_twos(anim: Anim, fps: float = 12) -> Anim:
    """Held poses, as in stop motion, cel animation or pixel art. The camera and the light stay smooth."""
    return _Derived(lambda t: anim.value(math.floor(t * fps + 1e-6) / fps))


def snapped(anim: Anim, step: float) -> Anim:
    """Positions in whole multiples of `step`: pixel art only moves in whole pixels."""
    return _Derived(lambda t: round(anim.value(t) / step) * step)


# ----------------------------------------------------------------------------- text
def fit_size(text: str, width: float, *, weight: int = 800, family: str = "Inter", largest: float = 220, letter_spacing: float = 0.0) -> float:
    """The largest size at which `text` (its longest line) fits in `width`."""
    lines = text.split("\n")
    widest = max(measure(x, 100, weight, family) for x in lines) or 1.0
    n = max(len(x) for x in lines)
    return round(min(largest, (width - letter_spacing * n) / widest * 100), 1)


def wrap(text: str, width: float, size: float, *, weight: int = 800, family: str = "Inter") -> list[str]:
    """Lines that fit in `width`. Explicit line breaks are kept."""
    out: list[str] = []
    for para in text.split("\n"):
        line = ""
        for word in para.split():
            longer = f"{line} {word}".strip()
            if line and measure(longer, size, weight, family) > width:
                out.append(line)
                line = word
            else:
                line = longer
        out.append(line)
    return out


class SplitText(Group):
    """Text in pieces that move on their own: `parts` are the letters, words or lines, each one with its pivot at its centre.

        title = SplitText("t", text="Este disco\\nfuncionaba ayer", by="word", size=120, x=90, y=700)
        for part, t in zip(title.parts, spread(len(title.parts), 0.2, 0.4)):
            part.opacity = keys((t, 0), (t + 0.2, 1))

    `mask=True` hides each line outside its own band, so pieces can rise from behind an edge: see `rise`.
    """

    def __init__(self, id: str, *, text: str, by: str = "word", size: float = 100, weight: int = 800, family: str = "Inter", fill: Any = "#ffffff",
                 align: str = "start", leading: float = 1.12, letter_spacing: float = 0.0, width: float | None = None, mask: bool = False, **kw: Any) -> None:
        super().__init__(id, **kw)
        if by not in ("char", "word", "line"):
            raise ValueError("by must be char, word or line")
        self.size, self.parts, self.line_height = size, [], size * leading
        lines = wrap(text, width, size, weight=weight, family=family) if width else text.split("\n")
        long = lambda s: measure(s, size, weight, family) + letter_spacing * len(s)
        for r, line in enumerate(lines):
            left = {"start": 0.0, "middle": -long(line) / 2, "end": -long(line)}[align]
            row = Group(f"{id}_l{r}", y=r * self.line_height)
            if mask:
                row.clip = Rect(f"{id}_l{r}m", x=left - size, y=-size * 0.62, w=long(line) + 2 * size, h=size * 1.24, anchor="top_left")
            spans = {"char": r"\S", "word": r"\S+", "line": r".+"}[by]
            for k, m in enumerate(re.finditer(spans, line)):
                a, b = long(line[: m.start()]), long(line[: m.end()])
                part = Text(f"{id}_l{r}_{k}", text=m.group(0), x=left + (a + b - letter_spacing) / 2, size=size, weight=weight, family=family, fill=fill,
                            letter_spacing=letter_spacing)
                row.add(part)
                self.parts.append(part)
            self.add(row)


def rise(text: SplitText, t0: float, *, total: float = 0.35, dur: float = 0.5, ease: Any = "expo_out", origin: str | int = "start", leave: float | None = None) -> SplitText:
    """Every piece rises from behind the edge of its line (needs mask=True), and leaves upwards at `leave`."""
    n, h = len(text.parts), text.size * 1.25
    out = spread(n, leave, total * 0.6, origin=origin) if leave is not None else [0.0] * n
    for p, t, gone in zip(text.parts, spread(n, t0, total, origin=origin), out, strict=True):
        ks = [Key(t, h), Key(t + dur, 0.0, ease)]
        if leave is not None:
            ks += [Key(max(gone, t + dur), 0.0), Key(max(gone, t + dur) + dur * 0.6, -h, "in")]
        p.y = Anim(ks)
    return text


def typed(text: SplitText, t0: float, *, cps: float = 18, seed: int = 3) -> SplitText:
    """Letters printed one by one with the uneven rhythm of a person (by="char")."""
    rng, t = random.Random(seed), t0
    for p in text.parts:
        p.opacity = Anim([Key(0.0, 0.0), Key(t, 0.0, "hold"), Key(t + 0.001, 1.0, "hold")])
        t += rng.uniform(0.55, 1.45) / cps
    return text


def counter(id: str, start: float, end: float, t0: float, dur: float, *, fps: int = 15, form: Callable[[float], str] = lambda v: f"{v:,.0f}".replace(",", " "),
            ease: Any = "out", **text: Any) -> Group:
    """A figure that rolls to its value and stops exactly on it. Give `family` a mono, or the digits will dance."""
    f, n = resolve(ease), max(2, round(dur * fps))
    shown: list[tuple[float, str]] = []
    for k in range(n + 1):
        s = form(end if k == n else start + (end - start) * f(k / n))
        if not shown or shown[-1][1] != s:
            shown.append((t0 + dur * k / n if k else 0.0, s))
    g = Group(id, x=text.pop("x", 0.0), y=text.pop("y", 0.0))
    for i, (t, s) in enumerate(shown):
        ks = [Key(0.0, 0.0), Key(t, 0.0, "hold"), Key(t + 0.001, 1.0, "hold")] if t > 0 else [Key(0.0, 1.0)]
        if i + 1 < len(shown):
            ks += [Key(shown[i + 1][0], 1.0, "hold"), Key(shown[i + 1][0] + 0.001, 0.0, "hold")]
        g.add(Text(f"{id}_{i}", text=s, opacity=Anim(ks), **text))
    return g
