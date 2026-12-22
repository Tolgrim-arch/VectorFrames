"""How each form of `Chronology` is drawn. A form has `parts()`, its elements, and `node(k, t)`, where the mark of a date is at second t."""

from __future__ import annotations

import bisect
import itertools
import math
from typing import TYPE_CHECKING, Any

from vectorframes import colour
from vectorframes.bighand import extent
from vectorframes.captions import measure
from vectorframes.chronology import UNITS, WHOLE, Of, _day, elapsed, mix, odometer, ramp, year_of
from vectorframes.elements import Element, Ellipse, Gradient, Group, Outline, Path, Rect, Text
from vectorframes.motion import fit_size, wrap
from vectorframes.pathmath import flatten

if TYPE_CHECKING:
    from vectorframes.chronology import Chronology

SMALL = 36                                                                     # px: under this nothing is read on a phone


def _face(family: str) -> str:
    return family.split(",")[0].strip(" '\"")


def _year_mark(n: int, lang: str) -> tuple[float, str]:
    """The day in which a round year begins, and how it is written; there was no year 0."""
    return (float(_day(n)), str(n)) if n > 0 else (float(_day(n + 1)), f"{-n}{UNITS[lang]['bc']}" if n else "")


class _Form:
    most = 40                                                                  # dates that fit

    def __init__(self, c: Chronology) -> None:
        self.c, self.n = c, len(c.events)
        self.x0, self.y0, self.x1, self.y1 = c.area
        self.w, self.h = self.x1 - self.x0, self.y1 - self.y0
        if self.n > self.most:
            raise ValueError(f"{c.id!r}: {self.n} dates do not fit in the form {c.form!r} with this area (up to {self.most}): tell fewer, or use another form")
        self.pictures: dict[int, tuple[float, float, float, float]] = {}
        self._memo: dict[tuple[str, float], Any] = {}

    def kept(self, name: str, t: float, make: Any) -> Any:
        key = (name, round(t, 5))
        if (len(self.c._way), key) not in self._memo:
            self._memo[len(self.c._way), key] = make()
        return self._memo[len(self.c._way), key]

    def tone(self, k: int) -> str:
        e = self.c.events[k]
        return e.color or self.c.lanes.get(e.lane) or self.c.color

    def words(self, id: str, text: str, size: float, *, weight: int = 800, fill: str | None = None, align: str = "start", **kw: Any) -> Text:
        return Text(id, text=text, size=size, weight=weight, family=self.c.family, fill=fill or self.c.ink, align=align, **kw)

    def wide(self, text: str, size: float, weight: int = 800) -> float:
        return measure(text, size, weight, _face(self.c.family))

    def lines(self, text: str, width: float, size: float, weight: int = 800) -> list[str]:
        """Wrapped so that no word is left alone: as few lines as fit, and then as even as they can be."""
        face = _face(self.c.family)
        best = wrap(text, width, size, weight=weight, family=face)
        for k in range(1, 12):
            tried = wrap(text, width * (1 - 0.05 * k), size, weight=weight, family=face)
            if len(best) == 1 or len(tried) > len(best) or max(self.wide(x, size, weight) for x in tried) > width:
                break
            best = tried
        return best

    def fit(self, text: str, width: float, largest: float, weight: int = 800) -> float:
        return fit_size(text, width, weight=weight, family=_face(self.c.family), largest=largest)

    def art(self, id: str, k: int, w: float, h: float, shown: Any = None, foot: bool = False) -> tuple[Group, float, float]:
        """The drawing of a date fitted to w x h, centred on its origin (foot: standing on it), its width and its height."""
        el = self.c.events[k].art
        assert el is not None
        box = next((b for t in (0.0, *(a for a, _, to in self.c._way if to == k), *(b for _, b, to in self.c._way if to == k)) if (b := extent(el, t)) is not None), None)
        if box is None or box[2] - box[0] < 1 or box[3] - box[1] < 1:
            raise ValueError(f"the art of {self.c.events[k].title!r} shows nothing")
        s = min(w / (box[2] - box[0]), h / (box[3] - box[1]))
        inner = Group(f"{id}_in", x=-(box[0] + box[2]) / 2, y=-box[3] if foot else -(box[1] + box[3]) / 2, children=[el])
        g = Group(id, scale_x=s, scale_y=s, children=[inner])
        if shown is not None:
            pop = Of(lambda t: s * (0.72 + 0.28 * _over(shown(t))))
            g.scale_x, g.scale_y, g.opacity = pop, pop, Of(lambda t: ramp(shown(t), 0, 0.5))
        return g, (box[2] - box[0]) * s, (box[3] - box[1]) * s

    def story(self, k: int, w: float, h: float, *, align: str = "start", first: float = 0.0, steady: Any = None, centre: bool = False, apart: bool = False) -> tuple[list[Element], float]:
        """Title, text and drawing of a date from y = 0 down, in a width and at most a height; and the height they take. Each line arrives after the one above.
        steady: a function of t that replaces the entrances (a plate that is already written). centre: the drawing goes in the middle. apart: the drawing is only given its room."""
        c, e, id = self.c, self.c.events[k], f"{self.c.id}_{k}"
        out: list[Element] = []
        x = {"start": 0.0, "middle": w / 2, "end": w}[align]
        y, late = 0.0, first

        def enter(delay: float) -> dict[str, Any]:
            return {"opacity": Of(steady if steady else lambda t: c.shown(k, t, delay))}

        size = c.title
        longest = max((self.wide(x, size) for x in e.title.split()), default=0)
        size = min(size, size * w / longest) if longest else size
        rows = self.lines(e.title, w, size) if e.title else []
        while len(rows) > 3 and size > 48:
            size *= 0.92
            rows = self.lines(e.title, w, size)
        for i, row in enumerate(rows):
            g = Group(f"{id}_h{i}", x=x, children=[self.words(f"{id}_ht{i}", row, size, align=align)], **enter(late))
            base = y + size * 0.5
            g.y = base if steady else Of(lambda t, base=base, late=late: base + 34 * (1 - c.shown(k, t, late)))
            out.append(g)
            y, late = y + size * 1.08, late + 0.05
        if not e.sure and c.note:
            y += 14 if rows else 0
            tag = self.wide(c.note, 38, 700) + 44
            left = {"start": 0.0, "middle": (w - tag) / 2, "end": w - tag}[align]
            out.append(Group(f"{id}_u", x=left, y=y, children=[Rect(f"{id}_ur", x=tag / 2, y=33, w=tag - 6, h=60, r=30, fill=None, stroke=self.tone(k), stroke_width=5),
                                                              self.words(f"{id}_ut", c.note, 38, weight=700, align="middle", x=tag / 2, y=34)], **enter(late)))
            y, late = y + 66, late + 0.05
        if e.text:
            y += 14 if rows else 0
            for i, row in enumerate(self.lines(e.text, w, c.body, 500)):
                out.append(self.words(f"{id}_b{i}", row, c.body, weight=500, align=align, x=x, y=y + c.body * 0.6, **enter(late)))
                y += c.body * 1.28
            late += 0.05
        if e.art is not None:
            gap = 30 if y else 0
            room = h - y - gap
            if room < 120:
                raise ValueError(f"{c.id!r}: the text of {e.title!r} leaves {max(0, room):.0f} px for its drawing: shorten the text, use a smaller `title` or `body`, or a larger `area`")
            g, wide, tall = self.art(f"{id}_art", k, w, min(room, 0.42 * self.h), steady or (lambda t, late=late: c.shown(k, t, late, 0.4)))
            g.x, g.y = w / 2 if align == "middle" or centre else wide / 2, y + gap + tall / 2       # beside a line, a drawing begins where the text does
            if apart:
                self.pictures[k] = (float(g.x), float(g.y), wide, tall)
            else:
                out.append(g)
            y += gap + tall
        elif y > h:
            raise ValueError(f"{c.id!r}: the text of {e.title!r} takes {y:.0f} px and there are {h:.0f}: shorten it")
        return out, y

    def mark(self, k: int, r: float, x: Any, y: Any, back: str, grow: float = 0.75, opacity: Any = 1.0) -> Group:
        """The point of a date: grey, then coloured, larger while it is open, with a wave when it arrives. A rumour stays hollow."""
        c, id, tone = self.c, f"{self.c.id}_{k}", self.tone(k)
        big = Of(lambda t: 1 + grow * c.opened(k, t))
        disc = Ellipse(f"{id}_md", rx=r, fill=tone, opacity=Of(lambda t: c.lit(k, t))) if c.events[k].sure else \
            Group(f"{id}_md", opacity=Of(lambda t: c.lit(k, t)), children=[Ellipse(f"{id}_mr", rx=r, fill=tone), Ellipse(f"{id}_mh", rx=r * 0.6, fill=c.card)])
        wave = Ellipse(f"{id}_mw", rx=r, fill=None, stroke=tone, stroke_width=r * 0.3, scale_x=Of(lambda t: 1 + 2.6 * _out(c.pulse(k, t))), scale_y=Of(lambda t: 1 + 2.6 * _out(c.pulse(k, t))),
                       opacity=Of(lambda t: 1 - c.pulse(k, t)))
        return Group(f"{id}_m", x=x, y=y, opacity=opacity, children=[wave, Group(f"{id}_mg", scale_x=big, scale_y=big, children=[Ellipse(f"{id}_mb", rx=r, fill=back), disc])])


def _over(u: float) -> float:
    """0 to 1 passing a little over."""
    u = max(0.0, min(1.0, u)) - 1
    return u * u * (2.4 * u + 1.4) + 1


def _out(u: float) -> float:
    return 1 - (1 - max(0.0, min(1.0, u))) ** 3


# ----------------------------------------------------------------------------- road
class _Road(_Form):
    """Rows on a vertical line. The open one makes room for its content and the camera keeps it in the middle."""

    ROW, HEAD = 112.0, 96.0

    def __init__(self, c: Chronology) -> None:
        super().__init__(c)
        if self.n * 84 > self.h:
            raise ValueError(f"{c.id!r}: {self.n} dates do not fit in {self.h:.0f} px when they are seen whole (up to {int(self.h // 84)}): tell fewer, or give a taller `area`")
        self.nx, self.cx = self.x0 + 34, self.x0 + 104
        self.cw = self.x1 - self.cx
        self.row_all = min(290.0, self.h / self.n)
        self.thumb = min(210.0, self.w * 0.24) if any(e.art for e in c.events) else 0.0
        self.gap = 62.0 if c.gaps else 0.0
        self.big = [min(170.0, self.fit(b, self.cw * 0.98, 170, 900)) for b in c.big]
        self.full: list[float] = []
        self.rows: list[list[Element]] = []

    def _fill(self) -> None:
        """The content is measured when the orders are known: a drawing is measured at the second it arrives."""
        if self.rows:
            return
        for k in range(self.n):
            under = 74 if self.c.beside[k] and self.wide(self.c.big[k], self.big[k], 900) + 28 + self.wide(self.c.beside[k], 56, 700) > self.cw else 0
            inside, tall = self.story(k, self.cw, self.h - self.HEAD * 2 - under - 30, apart=True)
            self.rows.append([Group(f"{self.c.id}_{k}_s", x=self.cx, y=self.HEAD + under, children=inside), *self._picture(k, self.HEAD + under)])
            self.full.append(self.HEAD * 2 + under + tall + (34 if tall else 0))

    def _picture(self, k: int, down: float) -> list[Element]:
        """The drawing: large while its date is open, and small at the end of its row when all are seen."""
        if k not in self.pictures:
            return []
        c, (x, y, w, h) = self.c, self.pictures[k]
        s = min(self.thumb / w, (self.row_all - 26) / h)
        g, _, _ = self.art(f"{c.id}_{k}_art", k, w, h, None)
        whole = float(g.scale_x)
        see = lambda t: max(c.shown(k, t, 0.12, 0.4), ramp(c.wide(t), 0.35, 0.9) * c.lit(k, t), c.wide(t) * (c.shown(k, t - 0.1) > 0.4))
        size = Of(lambda t: whole * mix(0.72 + 0.28 * _over(c.shown(k, t, 0.12, 0.4)), s, ramp(c.wide(t), 0, 0.8)))
        g.x, g.y = Of(lambda t: mix(self.cx + x, self.x1 - self.thumb / 2, ramp(c.wide(t), 0, 0.8))), Of(lambda t: (down + y) * (1 - ramp(c.wide(t), 0, 0.8)))
        g.scale_x, g.scale_y, g.opacity = size, size, Of(lambda t: ramp(see(t), 0, 0.5))
        return [g]

    def _where(self, t: float) -> list[float]:
        """The height of every mark on the screen."""
        def make() -> list[float]:
            self._fill()
            c, wide = self.c, self.c.wide(t)
            row = mix(self.ROW, self.row_all, wide)
            open_ = [c.opened(k, t) for k in range(self.n)]
            tall = [mix(row, f, o) for f, o in zip(self.full, open_, strict=True)]
            top = [0.0]
            gap = self.gap * (1 - wide)
            for v in tall[:-1]:
                top.append(top[-1] + v + gap)
            head = [mix(row / 2, self.HEAD, o) for o in open_]
            total = top[-1] + tall[-1]

            def eye(to: Any) -> float:
                k = 0 if to is None else to
                return total / 2 if k == WHOLE else top[k] + (tall[k] / 2 if to is not None else self.full[0] / 2)

            cam = c.blend(t, eye)
            return [(self.y0 + self.y1) / 2 - cam + a + b for a, b in zip(top, head, strict=True)]

        return self.kept("rows", t, make)

    def node(self, k: int, t: float) -> tuple[float, float]:
        return self.nx, self._where(t)[k]

    def _runner(self, t: float) -> float:
        ys, p = self._where(t), self.c.place(t)
        i = min(self.n - 2, int(p))
        return mix(ys[i], ys[i + 1], p - i)

    def _line(self, name: str, fill: str, end: Any) -> list[Element]:
        """A line from the first date to `end(t)`, that melts away where the area finishes."""
        lo, hi, melt, w, id = self.y0 - 6, self.y1 + 6, 100.0, self.c.thick, self.c.id
        a = lambda t: max(lo, min(hi, self._where(t)[0]))
        b = lambda t: max(a(t), min(hi, end(t)))
        clear = lambda s: Gradient(((0, fill, 0.0), (1, fill, 1.0)) if s < 0 else ((0, fill, 1.0), (1, fill, 0.0)))
        return [Rect(f"{id}_{name}", x=self.nx - w / 2, y=Of(a), w=w, h=100, anchor="top_left", fill=fill, scale_y=Of(lambda t: (b(t) - a(t)) / 100)),
                Rect(f"{id}_{name}u", x=self.nx, y=lo + 0.5, w=w, h=melt, anchor="bottom", fill=clear(-1), scale_y=Of(lambda t: max(0.0, min(1.0, (lo - self._where(t)[0]) / melt)) if end(t) > lo else 0.0)),
                Rect(f"{id}_{name}d", x=self.nx - w / 2, y=hi - 0.5, w=w, h=melt, anchor="top_left", fill=clear(1), scale_y=Of(lambda t: max(0.0, min(1.0, (end(t) - hi) / melt))))]

    def _seen(self, y: float) -> float:
        return ramp(y, self.y0 - 40, self.y0 + 30) * (1 - ramp(y, self.y1 - 30, self.y1 + 40))

    def parts(self) -> list[Element]:
        self._fill()
        c, id = self.c, self.c.id
        out = [*self._line("track", c.muted, lambda t: self._where(t)[-1]), *self._line("done", c.color, self._runner)]
        side = max(self.wide(r, 62, 900) for r in c.row) + 30
        for k, e in enumerate(c.events):
            y = Of(lambda t, k=k: self._where(t)[k])
            seen = lambda t, k=k: self._seen(self._where(t)[k])
            known = lambda t, k=k: c.lit(k, t) if c.ahead != "titles" else 1.0
            there = lambda t, k=k: mix(1.0, c.lit(k, t), c.ahead == "nothing")
            # the date is one text that grows when it opens; if it says something else when closed, one gives way to the other
            same, big = c.row[k] == c.big[k], self.big[k]
            small = 62 / big
            grow = Of(lambda t, k=k, small=small: mix(small, 1, c.opened(k, t)))
            dim = lambda t, k=k: mix(0.45, 1.0, max(c.lit(k, t), c.opened(k, t)))
            row: list[Element] = [self.words(f"{id}_{k}_d", c.big[k], big, weight=900, x=self.cx, scale_x=grow, scale_y=grow, fill=c.ink,
                                             opacity=Of(lambda t, k=k, same=same, dim=dim: dim(t) if same else ramp(c.opened(k, t), 0.4, 0.9)))]
            if not same:
                row.append(self.words(f"{id}_{k}_r", c.row[k], 62, weight=900, x=self.cx, opacity=Of(lambda t, k=k, dim=dim: dim(t) * (1 - ramp(c.opened(k, t), 0.1, 0.5)))))
            if e.title:
                room = self.cw - side - (self.thumb + 24 if self.thumb else 0)
                name = e.short or e.title
                size = max(SMALL, min(48, self.fit(name, room, 48, 600)))
                lines = self.lines(name, room, size, 600)
                if len(lines) > 2:
                    raise ValueError(f"{c.id!r}: {name!r} is too long for its row when it is closed: give the Event a `short` name of two or three words")
                shut = Of(lambda t, k=k, known=known: known(t) * (1 - ramp(c.opened(k, t), 0, 0.05)))
                row.append(Group(f"{id}_{k}_t", x=self.cx + side, opacity=shut, children=[self.words(f"{id}_{k}_t{i}", s, size, weight=600, y=(i - (len(lines) - 1) / 2) * size * 1.05) for i, s in enumerate(lines)]))
            if c.beside[k]:
                w = self.wide(c.big[k], big, 900) + 28
                over = w + self.wide(c.beside[k], 56, 700) > self.cw
                row.append(self.words(f"{id}_{k}_e", c.beside[k], 56, weight=700, x=self.cx + (4 if over else w), y=big * 0.36 + 40 if over else big * 0.36 - 20, fill=self.tone(k), opacity=Of(lambda t, k=k: c.shown(k, t, 0.05))))
            out.append(Group(f"{id}_{k}", y=y, opacity=Of(lambda t, seen=seen, there=there: seen(t) * there(t)), children=[*row, *self.rows[k]]))
            out.append(self.mark(k, 17, self.nx, y, c.muted, opacity=Of(lambda t, seen=seen, there=there: seen(t) * there(t))))
            if c.gaps and k and (s := elapsed(c.dates[k - 1], c.dates[k], c.lang)):
                mid = Of(lambda t, k=k: self._where(t)[k] - mix(self.ROW / 2, self.HEAD, c.opened(k, t)) - self.gap / 2)
                out.append(self.words(f"{id}_{k}_g", f"+ {s}", 40, weight=600, x=self.cx, y=mid, fill=c.color,
                                      opacity=Of(lambda t, k=k, mid=mid: self._seen(mid.value(t)) * c.lit(k, t) * (1 - ramp(c.wide(t), 0, 0.3)))))
        return out


# ----------------------------------------------------------------------------- tape
def _steps(span: float) -> list[tuple[float, float]]:
    return [(a * 10 ** k, b * 10 ** k) for k in range(6) for a, b in ((1, 5), (2, 10), (5, 25))]


class _Tape(_Form):
    """A ruler that passes under a needle: the distance between two dates is the time between them."""

    def __init__(self, c: Chronology) -> None:
        super().__init__(c)
        self.mid = (self.x0 + self.x1) / 2
        self.ruler = self.y1 - min(110.0, self.h * 0.1)
        self.v0, self.v1 = c.span()
        gaps = [b.value - a.value for a, b in itertools.pairwise(c.dates) if b.value > a.value]
        if not gaps:
            raise ValueError(f"{c.id!r}: all its dates are the same")
        self.px = min(230 / min(gaps), 9000 / (self.v1 - self.v0))
        self.px = max(self.px, 1.2 * self.w / (self.v1 - self.v0))
        digits = max(len(str(abs(d.year if d.year > 0 else 1 - d.year))) for d in c.dates)
        wide = "00:00" if c.wheels == "clock" else "0" * digits if c.wheels else max(c.big, key=lambda b: self.wide(b, 100, 900))
        self.digits, self.head = digits, self.fit(wide, self.w * 0.8, min(330.0, self.h * 0.27), 900)
        self.flag = max(self.wide(r, 44, 800) for r in c.row) + 24

    def _x(self, v: float, t: float) -> float:
        near = self.mid + (v - self.c.day(t)) * self.px
        far = self.x0 + 14 + (v - self.v0) / (self.v1 - self.v0) * (self.w - self.flag - 20)
        return mix(near, far, self.c.wide(t))

    def node(self, k: int, t: float) -> tuple[float, float]:
        return self._x(self.c.dates[k].value, t), self.ruler

    def _ticks(self) -> tuple[str, list[tuple[float, str]]]:
        """The marks of the ruler, in px from the first date, and what is written under some. Under three years there is no even step that is true, so it only has the dates."""
        c, pad = self.c, self.w / self.px
        if c.wheels == "clock":
            unit, name = 1 / 1440, lambda n: f"{n // 60 % 24:02d}:{n % 60:02d}"
            base = math.floor(self.v0)
            lo, hi = (round((self.v0 - base) * 1440 - pad * 1440), round((self.v1 - base) * 1440 + pad * 1440))
            steps, at = [(1, 5), (5, 15), (10, 60), (30, 120), (60, 240)], lambda n: base + n / 1440
        elif self.v1 - self.v0 > 3 * 365:
            unit = 365.25
            lo, hi = year_of(self.v0 - pad), year_of(self.v1 + pad)
            steps, at, name = _steps(hi - lo), lambda n: _year_mark(n, c.lang)[0], lambda n: _year_mark(n, c.lang)[1]
        else:
            return "", []
        small, large = next((s for s in steps if s[0] * unit * self.px >= 24 and s[1] * unit * self.px >= 190), steps[-1])
        small, large = int(small), int(large)
        d, names = [], []
        for n in range(math.ceil(lo / small) * small, int(hi) + 1, small):
            x = (at(n) - self.v0) * self.px
            d.append(f"M{x:.1f} 0V{46 if n % large == 0 else 24}")
            if n % large == 0:
                names.append((x, name(n)))
        return "".join(d), names

    def parts(self) -> list[Element]:
        c, id, y = self.c, self.c.id, self.ruler
        near = Of(lambda t: 1 - ramp(c.wide(t), 0, 0.45))
        ticks, names = self._ticks()
        slide = Of(lambda t: self.mid + (self.v0 - c.day(t)) * self.px)
        fw = c.frame[0]
        out: list[Element] = [Group(f"{id}_tape", x=slide, y=y, opacity=near, children=[*([Path(f"{id}_ticks", d=ticks, fill=None, stroke=c.muted, stroke_width=5, cap="butt")] if ticks else []),
                                                                                       *(self.words(f"deco_{id}_y{i}", s, 38, weight=600, x=x, y=80, align="middle", fill=colour.mix(c.muted, c.ink, 0.45)) for i, (x, s) in enumerate(names))]),
                              Rect(f"{id}_line", x=0, y=y - c.thick / 2, w=fw, h=c.thick, anchor="top_left", fill=c.muted)]
        a, b = (lambda t: max(0.0, self._x(self.v0, t))), (lambda t: max(0.0, min(fw, mix(self.mid, self._x(c.day(t), t), c.wide(t)))))
        out.append(Rect(f"{id}_done", x=Of(a), y=y - c.thick / 2, w=100, h=c.thick, anchor="top_left", fill=c.color, scale_x=Of(lambda t: max(0.0, b(t) - a(t)) / 100)))
        # the dates as flags: in the whole view, inside a crowd, the first is the highest, so no pole crosses a text
        level = [0] * self.n
        far = [self.x0 + 14 + (d.value - self.v0) / (self.v1 - self.v0) * (self.w - self.flag - 20) for d in c.dates]
        for k in range(self.n - 2, -1, -1):
            level[k] = level[k + 1] + 1 if far[k + 1] - far[k] < self.wide(c.row[k], 44, 800) + 22 else 0
        for k in range(self.n):
            x = Of(lambda t, k=k: self._x(c.dates[k].value, t))
            tall = 62 + 60 * level[k]
            up = lambda t: ramp(c.wide(t), 0.45, 1)
            there = Of(lambda t, k=k: mix(1.0, c.lit(k, t), c.ahead == "nothing"))
            out.append(Group(f"{id}_{k}_f", x=x, y=y, opacity=Of(lambda t, up=up: up(t)), children=[
                Rect(f"{id}_{k}_fp", w=5, h=tall + 16, anchor="bottom", fill=self.tone(k), scale_y=Of(lambda t, up=up: max(0.001, up(t)))), self.words(f"{id}_{k}_ft", c.row[k], 44, x=12, y=-tall)]))
            out.append(self.mark(k, 20, x, y, c.muted, 0.5, there))
        out.append(Path(f"{id}_needle", d="M0 -34L-26 -86Q0 -98 26 -86Z", x=self.mid, y=y, fill=c.ink, opacity=near))
        # above: the figure, and what happened
        top = self.y0 + self.head * 0.5
        old = c.wheels == "year" and c.dates[0].year < 1
        if c.wheels:
            out.append(odometer(f"{id}_wheels", Of(c.figure), digits=self.digits, clock=c.wheels == "clock", size=self.head, family=c.family, fill=c.ink, x=self.mid, y=top, opacity=near, before=UNITS[c.lang]["bc"].strip() if old else ""))
        under = self.y0 + self.head * (1.02 if c.wheels else 1.14)                                              # letters go lower than figures
        begin = under + (74 if any(c.beside) or old else 0) + 8
        for k in range(self.n):
            if not c.wheels:
                out.append(self.words(f"{id}_{k}_d", c.big[k], self.head, weight=900, align="middle", x=self.mid, y=top, opacity=Of(lambda t, k=k: c.shown(k, t))))
            if c.beside[k]:
                out.append(self.words(f"{id}_{k}_e", c.beside[k], 56, weight=700, align="middle", x=self.mid, y=under + 30, fill=self.tone(k), opacity=Of(lambda t, k=k: c.shown(k, t, 0.05))))
            inside, tall = self.story(k, self.w * 0.94, y - 130 - begin, align="middle")
            # it comes and goes with the tape
            out.append(Group(f"{id}_{k}_s", x=Of(lambda t, k=k: self.x0 + self.w * 0.03 + max(-260.0, min(260.0, (c.dates[k].value - c.day(t)) * self.px)) * (1 - c.wide(t))), y=begin + 0.35 * max(0.0, y - 130 - begin - tall), children=inside))
            if c.gaps and k and (s := elapsed(c.dates[k - 1], c.dates[k], c.lang)) and far[k] - far[k - 1] > self.wide(s, 38, 700) + 34:
                mid, long = (far[k] + far[k - 1]) / 2, far[k] - far[k - 1] - 26
                out.append(Group(f"{id}_{k}_g", x=mid, y=y, opacity=Of(lambda t: ramp(c.wide(t), 0.6, 1)), children=[
                    Path(f"{id}_{k}_gl", d=f"M{-long / 2:.1f} 34V46H{long / 2:.1f}V34", fill=None, stroke=c.ink, stroke_width=4), self.words(f"{id}_{k}_gt", s, 38, weight=700, align="middle", y=78)]))
        total = elapsed(c.dates[0], c.dates[-1], c.lang)
        wide = lambda late: Of(lambda t: ramp(c.wide(t), 0.5 + late, 0.9 + late))
        size = self.fit(total, self.w * 0.94, self.head, 900) if total else 0
        high = (self.y0 + y - 62 - 60 * max(level)) / 2
        out += [self.words(f"{id}_total", total, size, weight=900, align="middle", x=self.mid, y=high, opacity=wide(0)),
                self.words(f"{id}_range", f"{c.row[0]} – {c.row[-1]}", 60, weight=700, align="middle", x=self.mid, y=high + size * 0.5 + 56, fill=c.color, opacity=wide(0.1))] if total else []
        return out


# ----------------------------------------------------------------------------- path
class _Route:
    """A path measured once, to ask for many of its points."""

    def __init__(self, d: str) -> None:
        self.pts = flatten(d)[0]
        self.at = [0.0, *itertools.accumulate(math.dist(a, b) for a, b in itertools.pairwise(self.pts))]
        self.long = self.at[-1]

    def point(self, s: float) -> tuple[float, float, float, float]:
        """x, y and the direction at a distance from the beginning."""
        s = max(0.0, min(self.long, s))
        i = max(1, min(len(self.at) - 1, bisect.bisect_left(self.at, s)))
        (ax, ay), (bx, by), n = self.pts[i - 1], self.pts[i], max(1e-9, self.at[i] - self.at[i - 1])
        u = (s - self.at[i - 1]) / n
        return ax + (bx - ax) * u, ay + (by - ay) * u, (bx - ax) / n, (by - ay) / n


class _Path(_Form):
    """Rows joined by turns, as in a board game. Nothing is hidden: who moves is the traveller."""

    def __init__(self, c: Chronology) -> None:
        self.most = int((c.area[3] - c.area[1]) // 150)
        super().__init__(c)
        self.row = min(380.0, self.h / self.n)
        self.road = max(34.0, min(60.0, self.row * 0.26))
        r, top = self.row / 2, self.y0 + (self.h - self.row * self.n) / 2
        edge = self.road / 2 + 4
        self.lx, self.rx = self.x0 + min(r, 110) + edge, self.x1 - min(r, 110) - edge
        self.ys = [top + self.row * (k + 1) - self.road / 2 - 8 for k in range(self.n)]
        d = f"M{self.lx} {self.ys[0]}"
        for k, y in enumerate(self.ys):
            right = k % 2 == 0
            far, out = (self.rx, 1) if right else (self.lx, -1)
            d += f"H{far:.1f}"
            if k < self.n - 1:
                b = min(r, 110) * 1.33 * out
                d += f"C{far + b:.1f} {y:.1f} {far + b:.1f} {y + self.row:.1f} {far:.1f} {y + self.row:.1f}"
        self.d, self.route = d, _Route(d)
        self.stop = []
        for k, y in enumerate(self.ys):
            x = self.lx + 34 if k % 2 == 0 else self.rx - 34
            hits = [s for s, p in zip(self.route.at, self.route.pts, strict=True) if abs(p[1] - y) < 0.1]
            begin = min(hits)
            self.stop.append(begin + abs(x - self.route.point(begin)[0]))

    def node(self, k: int, t: float) -> tuple[float, float]:
        return self.route.point(self.stop[k])[:2]

    def _gone(self, t: float) -> float:
        p = self.c.place(t)
        i = min(self.n - 2, int(p))
        return mix(self.stop[i], self.stop[i + 1], p - i)

    def tone(self, k: int) -> str:
        return self.c.events[k].color or self.c.ink                             # on a road of `color`, a mark of the same colour is not seen

    def parts(self) -> list[Element]:
        c, id = self.c, self.c.id
        lane = colour.mix(c.muted, c.card, 0.75)
        dash, s = [], 24.0
        while s < self.route.long - 30:
            (ax, ay, _, _), (bx, by, _, _) = self.route.point(s), self.route.point(s + 26)
            dash.append(f"M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}")
            s += 56
        out: list[Element] = [Path(f"{id}_road", d=self.d, fill=None, stroke=c.muted, stroke_width=self.road),
                              Path(f"{id}_done", d=self.d, fill=None, stroke=c.color, stroke_width=self.road, draw=Of(lambda t: self._gone(t) / self.route.long)),
                              Path(f"{id}_dash", d="".join(dash), fill=None, stroke=lane, stroke_width=5, opacity=0.8)]
        for k, e in enumerate(c.events):
            left = k % 2 == 0
            x, y = self.node(k, 0)
            room = self.row - self.road - 14
            has_art = e.art is not None
            aw = min(self.w * 0.27, room * 1.25) if has_art else 0
            aside = 34 + self.road * 1.36 + 14 if c.runner is not None else -8.0       # who arrives does not stop in front of the title
            width = (self.rx - self.lx - aw - aside + (0 if has_art else 40)) / 1.1            # it grows a little when its date arrives
            ds = min(room * 0.52, self.fit(c.row[k], width, 104, 900))
            size, lines = 0.0, []
            name = e.short or e.title
            if name:
                size = min(room * 0.36, 58.0)
                lines = self.lines(name, width, size, 700)
                while (len(lines) * size * 1.08 + ds * 0.92 > room or max(self.wide(s, size, 700) for s in lines) > width) and size > SMALL - 2:
                    size -= 1
                    ds = max(48.0, ds - 0.8)
                    lines = self.lines(name, width, size, 700)
                if len(lines) * size * 1.08 + ds * 0.92 > room + 6 or max(self.wide(s, size, 700) for s in lines) > width + 2:
                    raise ValueError(f"{c.id!r}: {name!r} does not fit in a row of the path: give the Event a `short` name, tell fewer dates or use the form 'road'")
            side, tx = ("start", self.lx + aside) if left else ("end", self.rx - aside)
            base = y - self.road / 2 - 14
            there = lambda t, k=k: mix(1.0, c.lit(k, t), c.ahead == "nothing") * mix(0.45, 1, c.lit(k, t))
            known = lambda t, k=k: c.lit(k, t, 0.35) if c.ahead != "titles" else mix(0.45, 1, c.lit(k, t))
            bump = Of(lambda t, k=k: 1 + 0.1 * c.opened(k, t))
            head = base - len(lines) * size * 1.08
            label: list[Element] = [self.words(f"{id}_{k}_d", c.row[k], ds, weight=900, align=side, y=head - base - ds * 0.44, opacity=Of(there), fill=c.ink)]
            label += [self.words(f"{id}_{k}_t{i}", s, size, weight=700, align=side, y=head - base + (i + 0.5) * size * 1.08, opacity=Of(known)) for i, s in enumerate(lines)]
            out.append(Group(f"{id}_{k}_l", x=tx, y=base, scale_x=bump, scale_y=bump, children=label))
            if has_art:
                g, _, _ = self.art(f"{id}_{k}_art", k, aw, room, Of(lambda t, k=k: c.lit(k, t, 0.4)).value, foot=True)
                g.x, g.y = (self.rx - aw / 2 + 30 if left else self.lx + aw / 2 - 30), y - self.road / 2 + 3
                out.append(g)
            out.append(self.mark(k, self.road * 0.3, x, y, c.card, 0.25))
            out.append(Ellipse(f"{id}_{k}_mi", x=x, y=y, rx=self.road * 0.17, fill=c.card, opacity=Of(lambda t, k=k: c.lit(k, t))))
        out.append(self._traveller())
        return out

    def _traveller(self) -> Group:
        c, id = self.c, self.c.id
        at = lambda t: self.route.point(self._gone(t))
        who: Element
        if c.runner is None:
            r = self.road * 0.62
            who, high = Group(f"{id}_who", children=[Ellipse(f"{id}_who1", rx=r, fill=c.ink), Ellipse(f"{id}_who2", rx=r * 0.45, fill=c.card)]), 0.0
        else:
            box = extent(c.runner, 0.0)
            if box is None:
                raise ValueError(f"{c.id!r}: the runner shows nothing at 0 s")
            s = min(self.road * 2.6 / (box[2] - box[0]), self.road * 2.1 / (box[3] - box[1]))
            # it looks where it goes, and turns round in the bends
            who = Group(f"{id}_who", scale_x=Of(lambda t: s * max(-1.0, min(1.0, at(t)[2] * 2.2))), scale_y=s, children=[Group(f"{id}_who0", x=-(box[0] + box[2]) / 2, y=-box[3], children=[c.runner])])
            high = self.road * 0.16
        return Group(f"{id}_runner", x=Of(lambda t: at(t)[0]), y=Of(lambda t: at(t)[1] + high), children=[who])


# ----------------------------------------------------------------------------- depth
class _Depth(_Form):
    """Plates standing on a road that goes to the horizon. The camera advances one date each time, and the one that was read passes by."""

    PAD, FAR = 54.0, 1.9

    def __init__(self, c: Chronology) -> None:
        super().__init__(c)
        self.cols = 2 if self.h > self.w else 3
        self.pw = min(self.w - 40, 840.0)
        self.mid = (self.x0 + self.x1) / 2
        self.horizon, self.floor = self.y0 + self.h * 0.03, self.y1
        self.plates: list[Group] = []
        self.tall: list[float] = []

    def _size(self, z: float) -> float:
        return 1 / (1 + self.FAR * max(-0.4, z))

    def _z(self, k: int, t: float) -> float:
        return k - self.c.place(t)

    def _cell(self, k: int) -> tuple[float, float, float]:
        """Centre and scale of a plate when all are seen."""
        rows = -(-self.n // self.cols)
        cw, ch = self.w / self.cols, self.h / rows
        s = min((cw - 26) / self.pw, (ch - 26) / max(self.tall))
        r, q = divmod(k, self.cols)
        last = self.n - (rows - 1) * self.cols
        off = (self.cols - last) * cw / 2 if r == rows - 1 else 0
        used = min(ch, max(self.tall) * s + 40)
        return self.x0 + cw * (q + 0.5) + off, (self.y0 + self.y1) / 2 + (r - (rows - 1) / 2) * used, s

    def node(self, k: int, t: float) -> tuple[float, float]:
        x, y, _ = self._put(k, t)
        return x, y

    def _put(self, k: int, t: float) -> tuple[float, float, float]:
        """The foot of a plate and its scale."""
        self._fill()
        z, w = self._z(k, t), self.c.wide(t)
        s = self._size(z)
        side = (1 if k % 2 else -1) * 430 * max(-0.4, min(1.0, z))
        side += (1 if k % 2 else -1) * 1500 * ramp(-z, 0, 0.5) if z < 0 else 0                 # what has been read leaves by one side, whole: two texts are never mixed
        x, y = self.mid + side * s, self.horizon + (self.floor - self.horizon) * s
        cx, cy, cs = self._cell(k)
        return mix(x, cx, w), mix(y, cy + (self.tall[k] - max(self.tall) / 2) * cs, w), mix(s, cs, w)

    def _fill(self) -> None:
        if self.plates:
            return
        c, id, p, pw = self.c, self.c.id, self.PAD, self.pw
        for k in range(self.n):
            band = 230.0
            size = self.fit(c.big[k], pw - 2 * p - (self.wide(c.beside[k], 50, 700) + 24 if c.beside[k] else 0), 200, 900)
            written = lambda t, k=k: c.lit(k, t, 0.3) if c.ahead != "titles" else 1.0
            inside, tall = self.story(k, pw - 2 * p, self.h * 0.84 - band - 2 * p, steady=written, centre=True)
            tall = max(tall, 150.0)
            h = band + tall + 2 * p - 10
            tone = self.tone(k)
            on = "#ffffff" if colour.grey(tone) < 0.72 else c.ink
            left = -pw / 2 + p
            face: list[Element] = [Rect(f"{id}_{k}_p", w=pw, h=h, r=40, anchor="bottom", fill=c.card), Path(f"{id}_{k}_pb", d=f"M{-pw / 2} {band - h}V{40 - h}a40 40 0 0 1 40 -40H{pw / 2 - 40}a40 40 0 0 1 40 40V{band - h}Z", fill=tone),
                                   self.words(f"{id}_{k}_d", c.big[k], size, weight=900, x=left, y=band / 2 - h, fill=on)]
            if c.beside[k]:
                face.append(self.words(f"{id}_{k}_e", c.beside[k], 50, weight=700, align="end", x=-left, y=band / 2 - h + size * 0.24, fill=on, opacity=Of(lambda t, k=k: ramp(self._put(k, t)[2], 0.68, 0.8))))
            face.append(self.words(f"deco_{id}_{k}_q", "?", 260, weight=900, align="middle", y=-(h - band) / 2, fill=c.muted, opacity=Of(lambda t, written=written: 1 - ramp(written(t), 0, 0.4))))
            face.append(Group(f"{id}_{k}_s", x=left, y=band - h + p, children=inside))
            self.plates.append(Group(f"{id}_{k}_pl", children=face))
            self.tall.append(h)

    def parts(self) -> list[Element]:
        self._fill()
        c, id = self.c, self.c.id
        bottom, fall = c.frame[1], self.floor - self.horizon
        s = (bottom - self.horizon) / fall
        flat = Of(lambda t: 1 - 0.65 * c.wide(t))
        out: list[Element] = [Path(f"{id}_road", d=f"M{self.mid - 5} {self.horizon}H{self.mid + 5}L{self.mid + 500 * s:.0f} {bottom}H{self.mid - 500 * s:.0f}Z", fill=c.muted, opacity=flat)]

        def dashes(t: float) -> str:
            y = lambda z: min(bottom, self.horizon + fall / (1 + self.FAR * z))
            r = lambda z: 11 * (y(z) - self.horizon) / fall
            gone, d = c.place(t) % 0.5, []
            for i in range(-1, 16):
                a, b = (max(-0.24, 0.5 * i - gone + v) for v in (0.0, 0.22))
                d.append(f"M{self.mid - r(a):.1f} {y(a):.1f}H{self.mid + r(a):.1f}L{self.mid + r(b):.1f} {y(b):.1f}H{self.mid - r(b):.1f}Z")
            return "".join(d)

        out.append(Path(f"{id}_dash", d=Outline(dashes), fill=c.card, opacity=flat))
        for k in reversed(range(self.n)):
            put = lambda i, k=k: Of(lambda t: self._put(k, t)[i])

            def seen(t: float, k: int = k) -> float:
                z = self._z(k, t)
                return max(float(z > -0.95) * (1 - ramp(z, 4.6, 6)) * mix(1.0, c.lit(k, t), c.ahead == "nothing"), ramp(c.wide(t), 0, 0.08))

            bump = Of(lambda t, k=k: self._put(k, t)[2] * (1 + 0.035 * math.sin(math.pi * c.pulse(k, t, 0.3)) * (c.pulse(k, t, 0.3) < 1)))
            shade = Ellipse(f"{id}_{k}_sh", rx=self.pw * 0.54, ry=26, fill=c.ink, opacity=Of(lambda t: 0.22 * (1 - c.wide(t))))
            out.append(Group(f"{id}_{k}", x=put(0), y=put(1), scale_x=bump, scale_y=bump, opacity=Of(seen), children=[shade, self.plates[k]]))
        return out


# ----------------------------------------------------------------------------- lanes
class _Lanes(_Form):
    """Periods on one axis, true to the years. A line of the present sweeps them, and each bar grows while it lasts."""

    AFTER = ("#d9573f", "#3f6f9a", "#e0a030", "#4f8f6f", "#8a5a9a")

    def __init__(self, c: Chronology) -> None:
        super().__init__(c)
        if c.wheels == "":
            raise ValueError(f"{c.id!r}: the form 'lanes' compares years or hours; for days of one year use 'tape'")
        self.v0, self.v1 = c.span()
        self.a, self.b = self.x0 + 4, self.x1 - 8
        self.head, self.text = (210.0, 52.0) if self.h > 900 else (130.0, 44.0)
        names = list(dict.fromkeys([*c.lanes, *(e.lane for e in c.events)]))
        names = [n for n in names if any(e.lane == n for e in c.events)]
        self.paint = {n: c.lanes.get(n) or (self.AFTER[i % len(self.AFTER)] if len(names) > 1 else c.color) for i, n in enumerate(names)}
        self.rows: list[tuple[str, list[int]]] = []
        self.first: dict[int, str] = {}
        for n in names:
            begin = len(self.rows)
            for k in (k for k, e in enumerate(c.events) if e.lane == n):
                lo, hi = self._reach(k)
                free = next((r for r in range(begin, len(self.rows)) if all(self._reach(j)[1] + 24 < lo or self._reach(j)[0] - 24 > hi for j in self.rows[r][1])), None)
                if free is None:
                    self.rows.append((n, [k]))
                else:
                    self.rows[free][1].append(k)
            if n:
                self.first[begin] = n
        extra = 66.0
        top = self.y0 + self.head * 1.0 + 24
        room = self.y1 - 70 - top
        self.row = min(260.0, (room - extra * len(self.first)) / len(self.rows))
        if self.row < 92:
            raise ValueError(f"{c.id!r}: {len(self.rows)} rows do not fit in {room:.0f} px: compare fewer, or give a taller `area`")
        slack = room - extra * len(self.first) - self.row * len(self.rows)
        self.top, self.y, y = top, {}, top + slack * 0.3
        self.titles: dict[str, float] = {}
        for r, (_, ks) in enumerate(self.rows):
            if r in self.first:
                self.titles[self.first[r]] = y + 34
                y += extra
            for k in ks:
                self.y[k] = y + 60 + self._bar() / 2
            y += self.row
        self.bottom = y + 18

    def tone(self, k: int) -> str:
        return self.c.events[k].color or self.paint[self.c.events[k].lane]

    def _bar(self) -> float:
        return min(92.0, getattr(self, "row", 120) * 0.36)

    def _x(self, v: float) -> float:
        return mix(self.a, self.b, (v - self.v0) / (self.v1 - self.v0))

    def _label(self, k: int) -> tuple[str, str]:
        c = self.c
        return c.events[k].short or c.events[k].title, c.events[k].label or (f"{c.big[k]}–{self._end(k)}" if c.ends[k] else c.big[k])

    def _end(self, k: int) -> str:
        e = self.c.ends[k]
        assert e is not None
        return e.clock if self.c.wheels == "clock" else e.named(self.c.lang)

    def _reach(self, k: int) -> tuple[float, float]:
        """From where to where a period and its label go."""
        name, years = self._label(k)
        w = self.wide(name, self.text, 800) + 16 + self.wide(years, SMALL, 600)
        if w > self.w:
            raise ValueError(f"{self.c.id!r}: the name {name!r} is wider than the area: shorten it")
        end = self.c.ends[k]
        a, b = self._x(self.c.dates[k].value), self._x((end or self.c.dates[k]).value)
        left = min(a, self.x1 - w)
        return left, max(b, left + w)

    def node(self, k: int, t: float) -> tuple[float, float]:
        return self._x(self.c.dates[k].value), self.y[k]

    def _axis(self) -> list[tuple[float, str]]:
        c = self.c
        if c.wheels == "clock":
            base = math.floor(self.v0)
            lo, hi, choose = round((self.v0 - base) * 1440), round((self.v1 - base) * 1440), (5, 10, 15, 30, 60, 120, 180, 240, 360)
            at, name = (lambda n: base + n / 1440), (lambda n: f"{n // 60 % 24:02d}:{n % 60:02d}")
        else:
            lo, hi, choose = year_of(self.v0), year_of(self.v1), tuple(int(a) for a, _ in _steps(0))
            at, name = (lambda n: _year_mark(n, c.lang)[0]), (lambda n: _year_mark(n, c.lang)[1])
        step = next(s for s in choose if (hi - lo) / s <= 5.5 or s == choose[-1])
        return [(self._x(at(n)), name(n)) for n in range(math.ceil(lo / step) * step, hi + 1, step) if at(n) >= self.v0]

    def parts(self) -> list[Element]:
        c, id = self.c, self.c.id
        now = lambda t: max(self.a, min(self.b, self._x(c.day(t))))
        axis = self._axis()
        out: list[Element] = [Path(f"{id}_grid", d="".join(f"M{x:.1f} {self.top:.1f}V{self.bottom:.1f}" for x, _ in axis), fill=None, stroke=c.muted, stroke_width=3, opacity=0.6)]
        out += [self.words(f"{id}_ax{i}", s, 38, weight=600, align="middle", x=max(self.x0 + self.wide(s, 38, 600) / 2, min(self.x1 - self.wide(s, 38, 600) / 2, x)), y=self.bottom + 36, fill=colour.mix(c.muted, c.ink, 0.55)) for i, (x, s) in enumerate(axis)]
        out += [self.words(f"{id}_ln{i}", n, 50, weight=900, x=self.a, y=y, fill=self.paint[n]) for i, (n, y) in enumerate(self.titles.items())]
        # the line of the present passes behind what is written
        out.append(Rect(f"{id}_now", x=Of(lambda t: now(t) - 3), y=self.top, w=6, h=self.bottom - self.top, anchor="top_left", fill=c.ink, opacity=0.35))
        bar = self._bar()
        for k in range(self.n):
            tone, y, end = self.tone(k), self.y[k], c.ends[k]
            a = self._x(c.dates[k].value)
            left = self._reach(k)[0]
            name, years = self._label(k)
            come = lambda t, k=k: c.lit(k, t, 0.3)
            rows: list[Element] = []
            if end is not None:
                b = max(a + 2, self._x(end.value))
                w = min(bar, b - a)
                d = f"M{a + w / 2:.1f} {y:.1f}H{max(a + w / 2 + 1, b - w / 2):.1f}"
                grown = Of(lambda t, a=a, b=b, w=w: max(0.0, min(1.0, (now(t) - a - w) / max(1.0, b - a - w))) or 0.001)
                begun = Of(lambda t, a=a, w=w, come=come: ramp(now(t) - a, 0, w) * come(t))                     # it ends in the line of the present, not after it
                rows.append(Path(f"{id}_{k}_b", d=d, fill=None, stroke=tone if c.events[k].sure else colour.mix(tone, c.card, 0.55), stroke_width=w, draw=grown, opacity=begun))
            else:
                rows.append(self.mark(k, bar * 0.42, a, y, c.muted, 0.2, Of(come)))
            text = Group(f"{id}_{k}_l", x=left, y=Of(lambda t, y=y, come=come: y - bar / 2 - 32 + 18 * (1 - come(t))), opacity=Of(come),
                         children=[self.words(f"{id}_{k}_t", name, self.text), self.words(f"{id}_{k}_y", years, SMALL, weight=600, x=self.wide(name, self.text) + 16, y=3, fill=colour.mix(c.muted, c.ink, 0.6))])
            out += [*rows, text]
        digits = max(len(c.dates[0].named("en").split()[0]), len(str(abs(year_of(self.v1)))))
        size = self.head
        half = self.wide("00:00" if c.wheels == "clock" else "0" * digits, size, 900) / 2
        follow = Of(lambda t: max(self.x0 + half, min(self.x1 - half, now(t))))
        out.append(Path(f"{id}_head", d="M-17 -24H17L0 0Z", x=Of(now), y=self.top + 2, fill=c.ink))
        out.append(odometer(f"{id}_wheels", Of(c.figure), digits=digits, clock=c.wheels == "clock", size=size, family=c.family, fill=c.ink, x=follow, y=self.y0 + size * 0.45,
                            before=UNITS[c.lang]["bc"].strip() if c.wheels == "year" and c.dates[0].year < 1 else ""))
        return out


DRAW = {"road": _Road, "tape": _Tape, "path": _Path, "depth": _Depth, "lanes": _Lanes}
