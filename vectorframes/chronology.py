"""Lines of time for vertical video: what happened, in order, at the word that says it.

    story = Chronology("story", [
        Event("1972", "Magnavox Odyssey", "La primera consola", art=odyssey),
        Event("1983-07-15", "Famicom", "Nintendo entra en las casas", art=famicom),
        Event("2027", "La siguiente", sure=False)], form="road", color=RED, ink=INK)
    story.play(at=[s.T("setenta"), s.T("Famicom")]).go("1972", at=6.0).whole(at=8.5)
    scene.add(story.element(s.duration))

Five forms (FORMS): "road" a line that is walked, "tape" a ruler of true time, "path" a winding road seen whole, "depth" a road towards the horizon, "lanes" periods side by side.
`at` is always the second in which the date arrives. This module reads the dates and directs; `chronology_forms` draws.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from vectorframes.animation import Anim
from vectorframes.easing import resolve
from vectorframes.elements import Element, Group, Rect, Text
from vectorframes.platforms import scaled, vertical

__all__ = ["FORMS", "Chronology", "Event", "elapsed", "odometer", "read_date"]
FORMS = {
    "road": "a vertical line that is walked: each date opens when it arrives and closes when it is left",
    "tape": "a ruler of true time under a needle, with the year rolling: long waits are seen as long",
    "path": "a winding road seen whole, with somebody who travels along it",
    "depth": "a road towards the horizon: each date comes from far away",
    "lanes": "periods side by side on the same axis: who lived at the same time as whom",
}
MONTHS = {"es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
          "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]}
UNITS = {"es": {"year": ("año", "años"), "month": ("mes", "meses"), "day": ("día", "días"), "and": " y ", "bc": " a. C.", "unsure": "por confirmar"},
         "en": {"year": ("year", "years"), "month": ("month", "months"), "day": ("day", "days"), "and": " and ", "bc": " BC", "unsure": "unconfirmed"}}
ALSO = {"camino": "road", "cinta": "tape", "sendero": "path", "horizonte": "depth", "epocas": "lanes", "épocas": "lanes"}      # as the user asks for them
YEAR, MONTH, DAY, MINUTE = range(4)
WHOLE = -1


class Of(Anim):
    """An animation from a function of time."""

    def __init__(self, fn: Callable[[float], float]) -> None:
        super().__init__([])
        self.fn = fn

    def value(self, t: float) -> float:
        return self.fn(t)


def ramp(v: float, a: float = 0.0, b: float = 1.0) -> float:
    """0 before a, 1 after b, soft in between."""
    u = max(0.0, min(1.0, (v - a) / (b - a)))
    return u * u * (3 - 2 * u)


def mix(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


# ----------------------------------------------------------------------------- dates
def _day(y: int, m: int = 1, d: int = 1) -> int:
    """Days on one continuous count (Gregorian, also before it existed). Years are astronomical: 1 BC is 0."""
    a = (14 - m) // 12
    y, m = y + 4800 - a, m + 12 * a - 3
    return d + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045


@dataclass(frozen=True)
class Date:
    year: int                         # astronomical: 44 BC is -43
    month: int = 1
    day: int = 1
    minute: int = 0
    fine: int = YEAR                  # how much of it is known

    @property
    def value(self) -> float:
        """Days."""
        return _day(self.year, self.month, self.day) + self.minute / 1440

    @property
    def clock(self) -> str:
        return f"{self.minute // 60:02d}:{self.minute % 60:02d}"

    def named(self, lang: str) -> str:
        """The year as it is written."""
        return str(self.year) if self.year > 0 else f"{1 - self.year}{UNITS[lang]['bc']}"

    def of_year(self, lang: str, long: bool = False) -> str:
        """The day and the month: "21 oct"; a month alone is written whole."""
        m = MONTHS[lang][self.month - 1]
        if self.fine < DAY:
            return m if long else m[:3]
        m = m if long else m[:3]
        return f"{self.day} {'de ' if long and lang == 'es' else ''}{m}" if lang == "es" else f"{m} {self.day}"


def read_date(d: Any) -> Date:
    """1997 · "1997" · "1997-10" · "1997-10-21" · "1997-10-21 14:32" · "14:32" · "44 BC" · "44 a. C." · -44."""
    s = str(d).strip()
    if m := re.fullmatch(r"-(\d+)|(\d+)\s*(?:a\.?\s*(?:de\s*)?c\.?|bce?|b\.c\.)", s, re.IGNORECASE):
        return Date(1 - max(1, int(m[1] or m[2])))
    if m := re.fullmatch(r"(\d{1,2}):(\d\d)", s):
        y, mo, da, hh, mm = 1, 1, 1, int(m[1]), int(m[2])
        fine = MINUTE
    elif m := re.fullmatch(r"(\d{1,5})(?:-(\d\d?)(?:-(\d\d?)(?:[ T](\d\d?):(\d\d))?)?)?", s):
        y, mo, da, hh, mm = (int(v) if v else k for v, k in zip(m.groups(), (0, 1, 1, 0, 0), strict=True))
        fine = MINUTE if m[4] else DAY if m[3] else MONTH if m[2] else YEAR
    else:
        y = 0
    if not y:
        raise ValueError(f"date {d!r}: write 1997, '1997-10', '1997-10-21', '1997-10-21 14:32', '14:32' or '44 BC'; what is read on screen can be changed with Event(label=)")
    long = _day(y + mo // 12, mo % 12 + 1) - _day(y, mo) if 1 <= mo <= 12 else 0
    if not (1 <= mo <= 12 and 1 <= da <= long and hh < 24 and mm < 60):
        raise ValueError(f"date {d!r} does not exist")
    return Date(y, mo, da, hh * 60 + mm, fine)


def elapsed(a: Any, b: Any, lang: str = "es") -> str:
    """The time between two dates, with no more detail than both have: "11 años", "3 meses", "2 h 5 min"; "" when it cannot be known."""
    a, b = (x if isinstance(x, Date) else read_date(x) for x in (a, b))
    if b.value < a.value:
        a, b = b, a
    u, fine = UNITS[lang], min(a.fine, b.fine)
    say = lambda n, k: f"{n} {u[k][n != 1]}"
    if fine == YEAR:
        return say(b.year - a.year, "year") if b.year > a.year else ""
    if fine == MINUTE and b.value - a.value < 2 - 1e-9:
        n = round((b.value - a.value) * 1440)
        return " ".join(x for x in (f"{n // 60} h" if n >= 60 else "", f"{n % 60} min" if n % 60 else "") if x)
    months = (b.year - a.year) * 12 + b.month - a.month - (fine >= DAY and (b.day, b.minute if fine == MINUTE else 0) < (a.day, a.minute if fine == MINUTE else 0))
    if months >= 12:
        years, rest = divmod(months, 12)
        return say(years, "year") + (u["and"] + say(rest, "month") if rest and years < 3 else "")
    if fine == MONTH or months >= 2:
        return say(months, "month") if months else ""
    days = math.floor(b.value) - math.floor(a.value)                            # as people count them: from the 16th to the 20th there are 4, whatever the hour
    return say(days, "day") if days else ""


@dataclass
class Event:
    """One date. art: any element (a drawing, a Picture, a character), at any size: it is fitted. until: the end of a period ("lanes"). lane: whose it is.
    sure=False: a rumour or a plan, drawn hollow and labelled. label: what is read instead of the date ("Hoy"). short: the title where there is little room (a closed row, the "path", the "lanes")."""

    date: Any
    title: str = ""
    text: str = ""
    art: Element | None = None
    color: str | None = None
    until: Any = None
    lane: str = ""
    sure: bool = True
    label: str = ""
    short: str = ""


# ----------------------------------------------------------------------------- the figure that rolls
def odometer(id: str, value: Any, *, digits: int = 4, clock: bool = False, size: float = 300, weight: int = 900, family: str = "Inter", fill: Any = "#23262d", before: str = "", **kw: Any) -> Group:
    """A figure on wheels, centred: a year (value = an Anim in years) or an hour (clock=True, value in minutes). Each wheel turns only when the one on its right goes from 9 to 0.
    A year of 0 or less is before Christ (0 is 1 BC) and `before`, such as "a. C.", is written under it. Its ids begin with deco, so that the layout check does not read the hidden digits."""
    from vectorframes.captions import measure

    given = value.value if isinstance(value, Anim) else lambda t: float(value)
    now = given if clock else lambda t: given(t) if given(t) >= 1 else max(1.0, 1 - given(t))
    name = id if id.startswith("deco") else f"deco_{id}"
    cell = max(measure(str(d), size, weight, family) for d in range(10))
    if clock:
        carry = lambda v, every: v // every + max(0.0, v % every - (every - 1))
        wheels = [([f"{h:02d}" for h in range(24)], cell * 2, lambda t: carry(now(t), 60), None),
                  ([":"], cell * 0.45, lambda t: 0.0, None),
                  ([str(d) for d in range(6)], cell, lambda t: carry(now(t) % 60, 10), None), ([str(d) for d in range(10)], cell, lambda t: now(t) % 60, None)]
    else:
        def wheel(p: int) -> Callable[[float], float]:
            return lambda t: now(t) // p + max(0.0, now(t) % p - (p - 1)) if p > 1 else now(t)

        wheels = [([str(d) for d in range(10)], cell, wheel(10 ** k), 10 ** k if k else None) for k in reversed(range(digits))]
    # with fewer digits it stays in the middle
    empty = lambda t: sum(1 - ramp(now(t), w[3] - 1, w[3]) for w in wheels if w[3])
    row = Group(f"{name}_row", x=0.0 if clock else Of(lambda t: -empty(t) * cell / 2))
    step, x, g = size * 1.1, -sum(w[1] for w in wheels) / 2, Group(name, **kw).add(row)
    for i, (faces, w, turn, least) in enumerate(wheels):
        n = len(faces)
        strip: list[Element] = [Text(f"{name}_{i}_{j}", text=faces[j % n], y=j * step, size=size, weight=weight, family=family, fill=fill) for j in range(n + 1 if n > 1 else 1)]
        roll: Any = Of(lambda t, turn=turn, n=n: -(turn(t) % n) * step) if n > 1 else 0.0
        shown: Any = Of(lambda t, least=least: ramp(now(t), least - 1, least)) if least else 1.0       # no zeros on the left
        row.add(Group(f"{name}_{i}", x=x + w / 2, opacity=shown, clip=Rect(f"{name}_{i}c", w=w * 1.12, h=size * 0.98), children=[Group(f"{name}_{i}s", y=roll, children=strip)]))
        x += w
    if before:
        g.add(Text(f"{name}_bc", text=before, y=size * 0.62, size=max(44.0, size * 0.2), weight=700, family=family, fill=fill, opacity=Of(lambda t: 1.0 if given(t) < 1 else 0.0)))
    return g


# ----------------------------------------------------------------------------- direction
class Chronology:
    """form: one of FORMS. area: x0, y0, x1, y1 where it lives; by default what the platform and the captions leave free in `frame`.
    color: what has already happened (each Event can have its own). muted: what has not. ink: text. card: plates and the inside of a hollow mark. note: text of the unsure ones.
    ahead: what is seen of a date before it arrives: "dates", "titles" or "nothing". gaps: writes the time between dates. runner: who travels along the "path".
    lanes: name -> colour, in order. title, body: sizes of the text; thick: of the line. lang: "es" or "en"."""

    def __init__(self, id: str, events: Sequence[Event], *, form: str = "road", frame: tuple[float, float] = (1080, 1920), area: tuple[float, float, float, float] | None = None,
                 color: str = "#d9573f", muted: str = "#b4bac1", ink: str = "#23262d", card: str = "#ffffff", family: str = "Inter, 'Helvetica Neue', Arial, sans-serif", title: float = 78, body: float = 46,
                 thick: float = 12, ahead: str = "dates", gaps: bool = False, runner: Element | None = None, lanes: dict[str, str] | None = None, lang: str = "es", note: str | None = None, finish: Any = None) -> None:
        from vectorframes import chronology_forms as forms

        form = ALSO.get(form, form)
        if form not in FORMS:
            raise ValueError(f"no form {form!r}: use " + "; ".join(f"{k} ({v})" for k, v in FORMS.items()))
        if ahead not in ("dates", "titles", "nothing"):
            raise ValueError(f"ahead={ahead!r}: use dates, titles or nothing")
        if lang not in MONTHS:
            raise ValueError(f"lang={lang!r}: use {' or '.join(MONTHS)}; other languages: Event(label=)")
        if len(events) < 2:
            raise ValueError("a line of time needs at least two dates")
        w, h = frame
        self.id, self.events, self.form, self.frame = id, list(events), form, frame
        (x0, y0, x1, _), (beside, _) = scaled(w, h)                               # captions begin at 0.57 of the height; the buttons of the apps are at the right
        self.area = area or ((x0, y0, x1 if form in ("road", "path") else beside, 0.568 * h) if vertical(w, h) else (0.065 * w, 0.065 * h, 0.935 * w, 0.935 * h))
        self.color, self.muted, self.ink, self.card, self.family, self.title, self.body, self.thick = color, muted, ink, card, family, title, body, thick
        self.ahead, self.gaps, self.runner, self.lanes, self.lang, self.finish = ahead, gaps, runner, lanes or {}, lang, finish
        self.note = UNITS[lang]["unsure"] if note is None else note
        self.dates = [read_date(e.date) for e in self.events]
        for a, b, e in zip(self.dates, self.dates[1:], self.events[1:], strict=False):
            if b.value < a.value:
                raise ValueError(f"{e.date!r} ({e.title}) is before the one above it: write the dates in order, and use go() to jump between them")
        self.ends = [None if e.until is None else read_date(e.until) for e in self.events]
        for e, a, b in zip(self.events, self.dates, self.ends, strict=True):
            if b is not None and b.value <= a.value:
                raise ValueError(f"{e.title!r} ends ({e.until}) before it begins ({e.date})")
        self._name()
        self._way: list[tuple[float, float, int | float]] = []                  # start, arrival, which one (int), WHOLE or a day (float)
        self._lit: dict[int, list[float]] = {}
        self._drawn = forms.DRAW[form](self)

    def _name(self) -> None:
        """What is read of each date: big, beside it, and alone in a row. What all share is not repeated."""
        ds, lang = self.dates, self.lang
        same_day = all(d.fine == MINUTE for d in ds) and len({(d.year, d.month, d.day) for d in ds}) == 1
        same_year = all(d.fine >= MONTH for d in ds) and len({d.year for d in ds}) == 1
        self.wheels = "clock" if same_day else "" if same_year else "year"
        years = [d.year for d in ds]
        self.big, self.beside, self.row = [], [], []
        for e, d in zip(self.events, ds, strict=True):
            if same_day:
                big, beside, row = d.clock, "", d.clock
            elif same_year:
                big = row = d.of_year(lang)
                beside = d.clock if d.fine == MINUTE else ""
            else:
                big, beside = d.named(lang), d.of_year(lang, long=d.fine == MONTH) if d.fine > YEAR else ""
                row = f"{d.of_year(lang)[-3:] if lang == 'es' else d.of_year(lang)[:3]} {big}" if d.fine > YEAR and years.count(d.year) > 1 else big
            self.big.append(e.label or big)
            self.beside.append(beside)
            self.row.append(e.label or row)

    # -- orders -----------------------------------------------------------------
    def _which(self, what: Any) -> int | float:
        n = len(self.events)
        if isinstance(what, int) and not isinstance(what, bool) and 0 <= what < n:
            return what
        said = str(what).strip().lower()
        hits = [k for k, e in enumerate(self.events) if said in (str(e.date).lower(), e.title.lower(), e.label.lower(), self.big[k].lower(), self.row[k].lower())]
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            raise ValueError(f"{self.id!r}: {what!r} is said by {len(hits)} dates; use the title or the number: {', '.join(f'{k} {self.events[k].title!r}' for k in hits)}")
        if self.form in ("tape", "lanes"):
            try:
                return float(read_date(what).value)
            except ValueError:
                pass
        raise ValueError(f"{self.id!r} has no {what!r}: use a number from 0 to {n - 1}, a date or a title: {', '.join(f'{r} {e.title}'.strip() for r, e in zip(self.row, self.events, strict=True))}")

    def _order(self, to: float, at: float, dur: float | None) -> Chronology:
        before = self._way[-1][1] if self._way else 0.0
        if at < before or (self._way and at - before < 0.1):
            raise ValueError(f"{self.id!r}: it arrives at {at:.2f} s and the order before ends at {before:.2f} s; leave at least 0.1 s, in order")
        room = at - before
        if dur is None:
            dur = min(0.8, room * (0.6 if self._way else 1))
        elif not self._way:
            dur = min(dur, room)                                                # a line that begins on its first date is already there
        elif dur > room + 1e-6:
            raise ValueError(f"{self.id!r}: to arrive at {at:.2f} s in {dur:.2f} s it has to leave at {at - dur:.2f} s, and the order before ends at {before:.2f} s; use a shorter `dur`")
        self._way.append((at - dur, at, to))
        self._lit.clear()
        return self

    def go(self, to: Any, at: float, dur: float | None = None) -> Chronology:
        """Be on a date at second `at`: its number (from 0), its date or its title. It can also go back: the line rewinds. "tape" and "lanes" accept dates without an event."""
        return self._order(self._which(to), at, dur)

    def play(self, at: float | Sequence[float] = 0.5, every: float = 1.4, dur: float | None = None) -> Chronology:
        """One after another: `at` = the second of each one (put them on the words), or the first second and `every`."""
        n = len(self.events)
        times = [at + k * every for k in range(n)] if isinstance(at, (int, float)) else list(at)
        if len(times) > n:
            raise ValueError(f"{self.id!r}: {len(times)} seconds for {n} dates")
        for k, t in enumerate(times):
            self._order(k, t, dur)
        return self

    def whole(self, at: float, dur: float | None = None) -> Chronology:
        """Move back until all the dates are seen. If it is the last order, it also tells the ones that had not arrived."""
        return self._order(WHOLE, at, dur)

    def arrivals(self) -> list[tuple[float, str]]:
        """(second, title) of each arrival, for the sound."""
        return [(at, self.events[k].title if isinstance(k, int) and k >= 0 else "") for _, at, k in self._way]

    # -- state at a moment --------------------------------------------------------
    def _legs(self, t: float) -> tuple[int, float]:
        """The current order and how far it is, 0 to 1. Order -1: nothing has begun."""
        for i in range(len(self._way) - 1, -1, -1):
            a, b, _ = self._way[i]
            if t >= a:
                return i, 1.0 if t >= b else resolve("smooth")((t - a) / (b - a))
        return -1, 1.0

    def blend(self, t: float, of: Callable[[int | float | None], float]) -> float:
        """A value that depends on where it is, on its way from one place to the next. of(None): before the first order."""
        i, u = self._legs(t)
        here = of(None if i < 0 else self._way[i][2])
        if u >= 1:
            return here
        return mix(of(self._way[i - 1][2] if i else None), here, u)

    def opened(self, k: int, t: float) -> float:
        return self.blend(t, lambda to: float(isinstance(to, int) and to == k))

    def wide(self, t: float) -> float:
        return self.blend(t, lambda to: float(isinstance(to, int) and to == WHOLE))

    def _along(self, t: float, of: Callable[[int], float], first: float, last: float) -> float:
        """Like `blend`, for what stays where it was during `whole`. A date without an event is given as -2 - k: just after k."""
        i, u = self._legs(t)

        def at(j: int) -> float:
            while j >= 0 and self._way[j][2] == WHOLE and isinstance(self._way[j][2], int):
                if j == len(self._way) - 1:
                    return last
                j -= 1
            if j < 0:
                return first
            to = self._way[j][2]
            return of(to) if isinstance(to, int) else of_day(to)

        of_day = getattr(of, "day", lambda v: of(max([0, *(k for k, d in enumerate(self.dates) if d.value <= v)])))
        return at(i) if u >= 1 else mix(at(i - 1), at(i), u)

    def place(self, t: float) -> float:
        """Where the traveller is, counting dates: 1.5 is half way from the second to the third."""
        return self._along(t, float, 0.0, len(self.events) - 1.0)

    def day(self, t: float) -> float:
        """The same in days, for the forms that measure time."""
        def of(k: int) -> float:
            return self.dates[k].value

        of.day = float                                                          # type: ignore[attr-defined]
        first, last = self.span()
        return self._along(t, of, first, last if self.form == "lanes" else self.dates[-1].value)

    def span(self) -> tuple[float, float]:
        ends = [e.value for e in self.ends if e is not None] if self.form == "lanes" else []
        return self.dates[0].value, max([self.dates[-1].value, *ends])

    def figure(self, t: float) -> float:
        """What the wheels read: years, or minutes."""
        def of(k: int) -> float:
            return self.dates[k].minute if self.wheels == "clock" else self.dates[k].year

        of.day = lambda v: (v % 1) * 1440 if self.wheels == "clock" else year_of(v)     # type: ignore[attr-defined]
        last = self.span()[1]
        return self._along(t, of, of(0), of.day(last) if self.form == "lanes" else of(len(self.events) - 1))  # type: ignore[attr-defined]

    def told(self, k: int) -> float:
        """The second in which the traveller reaches a date for the first time; far away if it never does."""
        if not self._lit:
            n, rate = len(self.events), 60
            when = [1e9] * n
            true = self.form in ("tape", "lanes")
            goes = [w for w in self._way if w[2] != WHOLE or w is self._way[-1]]
            if goes:
                a, b, to = goes[0]
                when[0] = (b if to == 0 and isinstance(to, int) else a) if b > 0 else -1.0
                for f in range(round(self._way[-1][1] * rate) + 2):
                    t = f / rate
                    now = self.day(t) if true else self.place(t)
                    for j in range(1, n):
                        if when[j] > 1e8 and t >= a and now >= (self.dates[j].value - 1e-6 if true else j - 0.02):
                            when[j] = max(t, when[0]) if t > 0 else when[0]
            self._lit[0] = when
        return self._lit[0][k]

    def lit(self, k: int, t: float, dur: float = 0.25) -> float:
        a = self.told(k)
        return 1.0 if a < 0 and t >= 0 else ramp(t, a - 0.12, a - 0.12 + dur)

    def shown(self, k: int, t: float, late: float = 0.0, dur: float = 0.32) -> float:
        """How much of the content of an open date is seen: it begins just before the arrival and goes at once when it is left."""
        i = self._legs(t)[0]
        for j in range(i, max(-1, i - 2), -1):
            _, b, to = self._way[j]
            if to != k or not isinstance(to, int):
                continue
            come = 1.0 if b <= 0 else ramp(t, b - 0.24 + late, b - 0.24 + late + dur)
            again = j + 1 <= i and self._way[j + 1][2] == k
            gone = 1.0 if j == i or again else 1 - ramp(t, self._way[j + 1][0], self._way[j + 1][0] + 0.18)
            return come * gone
        return 0.0

    def pulse(self, k: int, t: float, dur: float = 0.55) -> float:
        """0 to 1 after each arrival at k; 1 the rest of the time."""
        since = [t - b for _, b, to in self._way if to == k and isinstance(to, int) and 0 < b <= t]
        return min(1.0, min(since) / dur) if since else 1.0

    def point(self, which: Any, t: float) -> tuple[float, float]:
        """Where the mark of a date is on the screen at second t, to aim a hand, particles or a camera."""
        return self._drawn.node(self._which(which), t)

    def element(self, duration: float) -> Group:
        """All of it, as one Group in the coordinates of the scene. duration: seconds of the scene."""
        if not self._way:
            raise ValueError(f"{self.id!r} has no orders: use play(), go() or whole()")
        if self._way[-1][1] > duration + 1e-6:
            raise ValueError(f"{self.id!r}: the last order arrives at {self._way[-1][1]:.2f} s and the scene lasts {duration:.2f} s")
        return Group(self.id, finish=self.finish, children=self._drawn.parts())


def year_of(day: float) -> int:
    """The year that contains a day of the count."""
    y = math.floor((day - _day(1)) / 365.2425) + 1
    while _day(y + 1) <= day + 1e-9:
        y += 1
    while _day(y) > day + 1e-9:
        y -= 1
    return y
