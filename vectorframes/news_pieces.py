"""What a video about news needs, in the drawing of vector-irasutoya: the front page with its source, the stamp that says how sure a thing is, the calendar whose pages fly from date to date,
the balance of two sides, and the bar of a goal. Skill: vf-news-short.

Times are seconds of the scene (`s.at(beat)`). Nothing here imitates a real newspaper, channel or logo.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from vectorframes import colour
from vectorframes.elements import Element, Ellipse, Group, Path, Rect, Text
from vectorframes.irasuto_props import FONT
from vectorframes.motion import fit_size
from vectorframes.pulse.film import Beat
from vectorframes.repo_pieces import count_up, popped

INK, SOFT, PAPER = "#4a4048", "#8d8690", "#fffdf6"
# how sure a thing is: the word that is stamped, and its colour. The words change with the language; the meaning does not
SURE = {
    "confirmed": ("CONFIRMADO", "#2f9e58"),              # a document, an official statement, a recording
    "one-side": ("LO DICE UNA PARTE", "#d98a1f"),        # and what the other one says, or that it did not answer
    "ongoing": ("EN CURSO", "#3b82c4"),
    "unknown": ("NO SE SABE", "#7d7885"),
    "rumour": ("RUMOR", "#a565b8"),
    "denied": ("DESMENTIDO", "#d63b33"),
    "no": ("NO", "#d63b33"),
}
MONTHS = {"es": ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"], "en": ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]}


def _hit(at: float, size: float = 0.9) -> Beat:
    """It comes from near, strikes on `at` and stays."""
    return Beat(lambda t: 1 + size * (1 - min(1.0, max(0.0, (t - at + 0.1) / 0.1))) if t < at else 1 - 0.1 * math.exp(-(t - at) / 0.06) * math.cos(30 * (t - at)))


def stamp(id: str, sure: str, at: float, *, text: str = "", w: float = 460, tilt: float = -8, **kw: Any) -> Group:
    """It strikes on `at` and says how sure a thing is: a key of SURE (confirmed, one-side, ongoing, unknown, rumour, denied, no). text: the word in another language. 0.27 w high."""
    if sure not in SURE:
        raise ValueError(f"stamp {sure!r}: use one of {', '.join(SURE)}")
    word, tone = text or SURE[sure][0], SURE[sure][1]
    h, z = w * 0.27, _hit(at)
    return Group(id, rotation=tilt, scale_x=z, scale_y=z, opacity=Beat(lambda t: float(t >= at - 0.08)), children=[
        Rect(f"{id}_b", w=w, h=h, r=h * 0.2, fill=PAPER, stroke=tone, stroke_width=h * 0.09), Rect(f"{id}_i", w=w - h * 0.32, h=h * 0.68, r=h * 0.1, fill=PAPER, stroke=tone, stroke_width=h * 0.03),
        Text(f"{id}_t", text=word, y=h * 0.01, size=fit_size(word, w - h * 0.6, family=FONT, largest=h * 0.52), weight=800, family=FONT, fill=tone)], **kw)


def front_page(id: str, headline: Sequence[str], at: float, *, date: str, source: str, picture: Element | None = None, name: str = "NOTICIAS", w: float = 800, tone: str = "#c0392b", **kw: Any) -> Group:
    """A front page that arrives turning and lands on `at`: 0.72 w high. headline: one or two lines of yours, never the literal headline of a newspaper as if it were a picture of it.
    date: of the event. source: who published it ("según PC Gamer"). picture: drawn round (0, 0), within 0.36 w x 0.3 w."""
    h, lines = w * 0.72, list(headline)[:2]
    k = lambda t: min(1.0, max(0.0, (t - at + 0.42) / 0.42)) ** 2
    z = Beat(lambda t: 0.12 + 0.88 * k(t) if t < at else 1 + 0.07 * math.exp(-(t - at) / 0.08) * math.cos(28 * (t - at)))
    size = min(fit_size(x, w * 0.88, family=FONT, largest=w * 0.115) for x in lines)
    top = -h / 2
    kids: list[Element] = [
        Rect(f"{id}_s", x=10, y=16, w=w, h=h, r=10, fill=INK, opacity=0.2), Rect(f"{id}_u", x=7, y=7, w=w, h=h, r=8, fill="#e6e0d2"), Rect(f"{id}_p", w=w, h=h, r=8, fill=PAPER, stroke="#d8d0bf", stroke_width=4),
        Rect(f"{id}_m", y=top + w * 0.06, w=w * 0.94, h=w * 0.075, fill=tone), Text(f"{id}_n", text=name, x=-w * 0.45, y=top + w * 0.0615, size=w * 0.05, weight=800, family=FONT, align="start", fill=PAPER),
        Text(f"{id}_d", text=date, x=w * 0.45, y=top + w * 0.0615, size=w * 0.042, weight=800, family=FONT, align="end", fill=PAPER),
        *[Text(f"{id}_h{i}", text=x, x=-w * 0.45, y=top + w * 0.175 + i * size * 1.12, size=size, weight=800, family=FONT, align="start", fill=INK) for i, x in enumerate(lines)]]
    y = top + w * 0.175 + (len(lines) - 0.5) * size * 1.12 + w * 0.03
    room = h / 2 - w * 0.08 - y                                                           # what is left for the picture and the columns
    if picture is not None:
        kids += [Rect(f"{id}_f", x=-w * 0.27, y=y + room / 2, w=w * 0.36, h=room, r=6, fill="#dfeaf0"), Group(f"{id}_pic", x=-w * 0.27, y=y + room / 2, children=[picture])]
    left, wide = (-w * 0.05, w * 0.5) if picture is not None else (-w * 0.45, w * 0.9)
    n = max(2, int(room / (w * 0.038)))
    kids += [Rect(f"{id}_l{i}", x=left + wide * (0.5 if i < n - 1 else 0.3), y=y + (i + 0.5) * room / n, w=wide * (1 if i < n - 1 else 0.6), h=w * 0.014, r=4, fill="#cfc8ba") for i in range(n)]
    kids.append(Text(f"{id}_o", text=source, x=-w * 0.45, y=h / 2 - w * 0.038, size=max(30.0, w * 0.038), weight=800, family=FONT, align="start", fill=SOFT))
    return Group(id, scale_x=z, scale_y=z, rotation=Beat(lambda t: -4 - 380 * (1 - k(t))), opacity=Beat(lambda t: float(t > at - 0.42)), children=kids, **kw)


def calendar(id: str, dates: Sequence[tuple[str, float]], *, w: float = 300, tone: str = "#e8606a", language: str = "es", **kw: Any) -> Group:
    """A calendar that jumps from date to date: ("2024-03", second) or ("2024-03-31", second). The page of the past flies off on each second. 1.12 w high, round its middle."""
    h, kids = w * 1.12, []
    faces = []
    for k, (day, at) in enumerate(dates):
        year, month, *d = day.split("-")
        name = MONTHS[language][int(month) - 1]
        end = dates[k + 1][1] if k + 1 < len(dates) else math.inf
        gone = lambda t, end=end: max(0.0, t - end)
        big = [Text(f"{id}_{k}d", text=str(int(d[0])), y=h * 0.06, size=w * 0.4, weight=800, family=FONT, fill=INK), Text(f"{id}_{k}m", text=name, y=h * 0.355, size=w * 0.17, weight=800, family=FONT, fill=tone)] if d else [
            Text(f"{id}_{k}m", text=name, y=h * 0.14, size=w * 0.36, weight=800, family=FONT, fill=INK)]
        faces.append(Group(f"{id}_{k}", x=Beat(lambda t, g=gone: 900 * g(t)), y=Beat(lambda t, g=gone: -700 * g(t) + 2600 * g(t) ** 2), rotation=Beat(lambda t, g=gone: 260 * g(t)),
                           opacity=Beat(lambda t, q=at, g=gone, first=k == 0: float((first or t >= q - 0.35) and g(t) < 0.6)),
                           children=[Rect(f"{id}_{k}p", w=w, h=h, r=w * 0.08, fill=PAPER, stroke="#d5cfc4", stroke_width=5), Path(f"{id}_{k}t", d=f"M{-w / 2} {-h * 0.22}V{-h / 2 + w * 0.08}Q{-w / 2} {-h / 2} {-w / 2 + w * 0.08} {-h / 2}H{w / 2 - w * 0.08}Q{w / 2} {-h / 2} {w / 2} {-h / 2 + w * 0.08}V{-h * 0.22}Z", fill=tone),
                                     Text(f"{id}_{k}y", text=year, y=-h * 0.355, size=w * 0.2, weight=800, family=FONT, fill=PAPER), *big]))
    kids += [Rect(f"{id}_sh", x=8, y=14, w=w, h=h, r=w * 0.08, fill=INK, opacity=0.18), Rect(f"{id}_b", y=8, w=w, h=h, r=w * 0.08, fill="#e9e3d6"), *reversed(faces)]
    kids += [Rect(f"{id}_r{i}", x=x, y=-h / 2, w=w * 0.06, h=w * 0.17, r=w * 0.03, fill="#7d7885") for i, x in enumerate((-w * 0.28, w * 0.28))]
    beat = Beat(lambda t: 1 + sum(0.07 * math.exp(-(t - q) / 0.08) for _, q in dates if t >= q))
    return Group(id, scale_x=beat, scale_y=beat, children=kids, **kw)


def balance(id: str, left: Element, right: Element, weighs: Sequence[tuple[float, float]], *, w: float = 760, color: str = "#8a6f52", **kw: Any) -> Group:
    """Two sides on a pair of scales. weighs: (second, lean): -1 the left one goes down, 1 the right one, 0 level; it swings a little and stays there.
    left, right: what lies on each pan, drawn with its base at (0, 0), within 0.36 w x 0.34 w. (x, y) is the floor; it is 0.8 w high."""
    def lean(t: float) -> float:
        now = 0.0
        for at, to in weighs:
            if t >= at:
                now = to + (now - to) * math.exp(-(t - at) / 0.22) * math.cos(9 * (t - at))
        return now * 11

    arm, high, dark = w * 0.34, w * 0.72, colour.shadow(color, 0.35)
    kids: list[Element] = [Rect(f"{id}_f", y=-w * 0.02, w=w * 0.34, h=w * 0.045, r=w * 0.02, fill=dark), Rect(f"{id}_c", y=-high / 2, w=w * 0.036, h=high, r=w * 0.018, fill=color)]
    for side, thing in ((-1, left), (1, right)):
        a = lambda t, side=side: math.radians(lean(t)) * side
        kids.append(Group(f"{id}_{'lr'[side > 0]}", x=Beat(lambda t, a=a, side=side: side * arm * math.cos(a(t))), y=Beat(lambda t, a=a: -high + arm * math.sin(a(t))), children=[
            Path(f"{id}_h{side}", d=f"M0 0L{-w * 0.15} {w * 0.4}M0 0L{w * 0.15} {w * 0.4}", fill=None, stroke=dark, stroke_width=5), Group(f"{id}_g{side}", y=w * 0.4, children=[thing]),
            Path(f"{id}_p{side}", d=f"M{-w * 0.18} {w * 0.4}H{w * 0.18}Q{w * 0.13} {w * 0.47} 0 {w * 0.47}Q{-w * 0.13} {w * 0.47} {-w * 0.18} {w * 0.4}Z", fill=color)]))
    kids += [Rect(f"{id}_a", y=-high, w=arm * 2, h=w * 0.03, r=w * 0.015, fill=color, rotation=Beat(lean)), Ellipse(f"{id}_o", y=-high, rx=w * 0.036, fill="#e8b64a", stroke=dark, stroke_width=5)]
    return Group(id, children=kids, **kw)


def goal(id: str, to: int, needed: int, start: float, end: float, *, label: str = "", w: float = 640, size: float = 130, color: str = "#2f9e58", **kw: Any) -> Group:
    """A figure that climbs, and under it the bar that shows how much was needed: it changes colour when it gets there. label: what the mark means ("hacía falta 1 millón")."""
    share = lambda t: 1 - (1 - min(1.0, max(0.0, (t - start) / (end - start)))) ** 2
    top = max(to, needed) * 1.04
    mark = -w / 2 + w * needed / top
    long = Beat(lambda t: max(24.0, w * to * share(t) / top))
    done = lambda t: float(to * share(t) >= needed)
    bars = [Rect(f"{id}_v{i}", x=Beat(lambda t: -w / 2 + long.value(t) / 2), y=size * 0.95, w=long, h=44, r=22, fill=tone, opacity=Beat(lambda t, i=i: 1 - done(t) if i == 0 else done(t))) for i, tone in enumerate(("#f0a63a", color))]
    return Group(id, children=[count_up(f"{id}_n", to, start, end, steps=16, size=size, color=INK), Rect(f"{id}_b", y=size * 0.95, w=w, h=44, r=22, fill="#ffffff", stroke="#cfc8d2", stroke_width=4), *bars,
                               Path(f"{id}_m", d=f"M{mark} {size * 0.95 - 40}V{size * 0.95 + 40}", fill=None, stroke=INK, stroke_width=8), Text(f"{id}_l", text=label, y=size * 0.95 + 72, size=min(42.0, fit_size(label or " ", w, family=FONT)), weight=800, family=FONT, fill=INK)], **kw)


def verdict(id: str, text: str, sure: str, at: float, *, w: float = 620, word: str = "", **kw: Any) -> Group:
    """One line of what is known today: the thing, and on `at` its stamp. 116 px high, round its middle; several go one under another every 135 px."""
    z = popped(at - 0.45)
    room = w * 0.5
    return Group(id, scale_x=z, scale_y=z, children=[Rect(f"{id}_s", y=8, w=w, h=116, r=26, fill=INK, opacity=0.14), Rect(f"{id}_b", w=w, h=116, r=26, fill="#ffffff", stroke="#d9d3dc", stroke_width=4),
                                                     Text(f"{id}_t", text=text, x=-w / 2 + 28, y=2, size=fit_size(text, room - 20, family=FONT, largest=46), weight=800, family=FONT, align="start", fill=INK),
                                                     stamp(f"{id}_k", sure, at, text=word, w=w * 0.43, tilt=-4, x=w * 0.26)], **kw)


__all__ = ["MONTHS", "SURE", "balance", "calendar", "front_page", "goal", "stamp", "verdict"]
