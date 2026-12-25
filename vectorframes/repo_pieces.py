"""What a video about a program needs, in the drawing of vector-irasutoya: the card of a repository, a number that counts up, a belt on which a thing changes as it goes
through each step, and the window of an editor. Skill: vf-repo-short.

Times are seconds of the scene (`s.at(beat)`). The figures come from repo.json (`python -m vectorframes repo owner/name --project <slug>`): one that is not known (null) is not drawn.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from vectorframes import colour
from vectorframes.elements import Element, Ellipse, Group, Path, Rect, Text
from vectorframes.irasuto_props import FONT
from vectorframes.motion import fit_size, wrap
from vectorframes.pulse.film import Beat

INK, SOFT, PAPER, SUN = "#4a4048", "#8d8690", "#ffffff", "#f0b03a"
STAR = "M0 -20L6 -7L20 -6L9 4L13 18L0 10L-13 18L-9 4L-20 -6L-6 -7Z"


def short(n: float) -> str:
    """12480 is read as 12.4k: rounded down, so that it never says more than there is."""
    for size, mark in ((1e6, "M"), (1e3, "k")):
        if n >= size:
            v = n / size
            return (f"{math.floor(v * 10) / 10:g}" if v < 100 else f"{math.floor(v)}") + mark
    return f"{n:g}"


def popped(at: float) -> Beat:
    """The size of what is born on `at`: nothing before, then it passes its size and settles."""
    return Beat(lambda t: 0.0 if t < at - 0.04 else 1 - math.exp(-max(0.0, t - at + 0.04) / 0.07) * math.cos(20 * max(0.0, t - at + 0.04)))


def count_up(id: str, to: int, start: float, end: float, *, steps: int = 12, form: Any = None, size: float = 150, color: str = INK, **kw: Any) -> Group:
    """A number that climbs from `start` to `end`, slower at the end, and stays. It starts at 0 and ends in the true figure."""
    form = form or (lambda n: f"{n:,}".replace(",", " "))
    values = sorted({round(to * (1 - (1 - k / steps) ** 2)) for k in range(steps + 1)})
    times = [start + (end - start) * k / max(1, len(values) - 1) for k in range(len(values))]
    shown = lambda t: max((k for k, q in enumerate(times) if t >= q - 1e-6), default=0)
    return Group(id, children=[Text(f"{id}_{k}", text=form(v), size=size, weight=800, family=FONT, fill=color, opacity=Beat(lambda t, k=k: float(shown(t) == k))) for k, v in enumerate(values)], **kw)


def chip(id: str, text: str, at: float, *, color: str = "#eef3f7", ink: str = INK, star: bool = False, size: float = 40, **kw: Any) -> Group:
    """A small label that pops on `at`. (x, y) is its middle; `chip_width` says how wide it is."""
    w, k = chip_width(text, star, size), popped(at)
    kids: list[Element] = [Rect(f"{id}_b", w=w, h=size * 1.75, r=size * 0.87, fill=color)]
    if star:
        kids.append(Path(f"{id}_s", d=STAR, x=-w / 2 + size * 1.0, fill=SUN).scale(size / 44))
    return Group(id, scale_x=k, scale_y=k, children=[*kids, Text(f"{id}_t", text=text, x=size * 0.42 if star else 0, size=size, weight=800, family=FONT, fill=ink)], **kw)


def chip_width(text: str, star: bool = False, size: float = 40) -> float:
    from vectorframes.captions import measure

    return measure(text, size, 800, FONT) + size * (2.3 if star else 1.4)


def repo_card(id: str, repo: dict, at: float, *, says: str = "", chips: Sequence[float] = (), w: float = 840, color: str = "#6fa8d6", no_license: str = "sin licencia", **kw: Any) -> Group:
    """The repository as a card that pops on `at`, 470 px high: who makes it, its name, `says` (one line in the language of the video; without it, its own description) and up to three labels
    (stars if it has any, language, licence), one on each second of `chips`."""
    owner, name = repo["name"].split("/")
    says = says or repo.get("description") or ""
    size, lines = 44.0, wrap(says, w - 110, 44, family=FONT)[:2] if says else []
    k = popped(at)
    kids: list[Element] = [Rect(f"{id}_sh", y=14, w=w, h=470, r=46, fill=INK, opacity=0.16), Rect(f"{id}_bg", w=w, h=470, r=46, fill=PAPER, stroke="#d9d3dc", stroke_width=5),
                           Rect(f"{id}_top", y=-201, w=w - 5, h=66, r=42, fill=color), Rect(f"{id}_top2", y=-184, w=w - 5, h=34, fill=color),
                           Text(f"{id}_o", text=f"github.com/{owner}", x=-w / 2 + 50, y=-197, size=min(34.0, fit_size(f"github.com/{owner}", w - 120, family=FONT)), weight=800, family=FONT, align="start", fill=PAPER),
                           Text(f"{id}_n", text=name, x=-w / 2 + 50, y=-100, size=fit_size(name, w - 100, family=FONT, largest=104), weight=800, family=FONT, align="start", fill=INK)]
    kids += [Text(f"{id}_d{i}", text=x, x=-w / 2 + 52, y=(16 if len(lines) == 1 else -8) + i * 54, size=size, weight=800, family=FONT, align="start", fill=SOFT) for i, x in enumerate(lines)]
    main = next(iter(repo.get("languages") or {}), "")
    known = [(short(repo["stars"]), True) if repo.get("stars") else None, (main, False) if main else None, (repo["license"] or no_license, False) if repo.get("license") is not None else None]
    x = -w / 2 + 50
    for i, (what, q) in enumerate(zip([c for c in known if c], chips, strict=False)):
        wide = chip_width(*what)
        kids.append(chip(f"{id}_c{i}", what[0], q, star=what[1], color="#fff3d2" if what[1] else ("#e3f1e4" if what[0] == main else "#f1e9f7"), x=x + wide / 2, y=158))
        x += wide + 20
    return Group(id, scale_x=k, scale_y=k, children=kids, **kw)


def editor(id: str, cuts: Sequence[float], *, w: float = 840, broken: float | None = None, **kw: Any) -> Group:
    """The timeline of an editor, 330 px high: three rows of clips, and a hand that drags one more into its place on each second of `cuts`. On `broken` all of them slip."""
    tones = ("#6fa8d6", "#e8808a", "#7fb77e", "#f0b95a", "#a78bc4")
    kids: list[Element] = [Rect(f"{id}_bg", w=w, h=330, r=30, fill="#39424d", stroke="#ffffff", stroke_width=6)]
    for j in range(3):
        kids.append(Rect(f"{id}_r{j}", y=-88 + 92 * j, w=w - 50, h=74, r=12, fill="#4a5560"))
    slots, x = [], [-w / 2 + 40.0] * 3
    for n in range(len(cuts)):
        j, wide = n % 3, (150, 210, 120, 180, 240)[n % 5]
        wide = min(wide, w / 2 - 40 - x[j])
        if wide < 60:
            break
        slots.append((x[j] + wide / 2, -88 + 92 * j, wide - 12, tones[(n * 2 + j) % 5]))
        x[j] += wide
    slip = lambda t, n: 0.0 if broken is None or t < broken else (34 + 23 * (n * 7 % 5)) * (-1) ** n * (1 - math.exp(-(t - broken) / 0.06))
    for n, (sx, sy, wide, tone) in enumerate(slots):
        q = cuts[n]
        come = lambda t, q=q: min(1.0, max(0.0, (t - q + 0.34) / 0.34)) ** 2
        kids.append(Group(f"{id}_k{n}", x=Beat(lambda t, sx=sx, n=n, come=come: sx + 230 * (1 - come(t)) + slip(t, n)), y=Beat(lambda t, sy=sy, n=n, come=come: sy + 190 * (1 - come(t)) + 0.35 * abs(slip(t, n))),
                          rotation=Beat(lambda t, n=n: slip(t, n) * 0.12), opacity=Beat(lambda t, q=q: float(t > q - 0.34)),
                          children=[Rect(f"{id}_k{n}b", w=wide, h=62, r=10, fill=tone), Rect(f"{id}_k{n}l", y=-20, w=wide, h=14, r=6, fill=colour.light(tone, 0.45))]))
    hand = lambda t: next(((sx, sy, q) for (sx, sy, _, _), q in zip(slots, cuts, strict=False) if t <= q + 0.05), (slots[-1][0], slots[-1][1], cuts[-1]))
    part = lambda t: 1 - min(1.0, max(0.0, (t - hand(t)[2] + 0.34) / 0.34)) ** 2
    kids.append(Path(f"{id}_cur", d="M0 0L0 58L15 45L26 70L38 64L27 40L46 38Z", fill="#ffffff", stroke=INK, stroke_width=5, x=Beat(lambda t: hand(t)[0] + 230 * part(t)), y=Beat(lambda t: hand(t)[1] + 190 * part(t))))
    return Group(id, children=kids, **kw)


def belt(id: str, steps: Sequence[tuple[str, float]], stages: Sequence[Element], *, y: float = 1300, gap: float = 1000, travel: float = 0.55, turn: float = 0.5, colors: Sequence[str] = ("#6fa8d6", "#e8808a", "#7fb77e", "#f0b95a")) -> Group:
    """How it works, as a factory: the thing stays in the middle of the frame, the belt runs, and each machine changes it.

    steps: (what the machine does in one word, the second in which the thing is under it and changes). stages: the thing before the first machine, and after each one: `len(steps) + 1` elements
    drawn with their base at (0, 0), within 440 px wide and 420 high. y: the top of the belt. travel: seconds from a machine to the next, which arrives exactly on its second."""
    if len(stages) != len(steps) + 1:
        raise ValueError(f"belt {id!r}: {len(steps)} steps need {len(steps) + 1} stages (the thing before them, and after each one), not {len(stages)}")
    ats = [q for _, q in steps]

    def where(t: float) -> float:
        """How far the belt has gone, in machines: 0 under the first one."""
        out = -1.0
        for q in ats:
            u = min(1.0, max(0.0, (t - q + travel) / travel))
            out += u * u * (3 - 2 * u)
        last = max(0.0, t - ats[-1] - turn)
        return out + 0.75 * (1 - math.exp(-last / 0.35))                            # it leaves the last machine, to be seen

    kids: list[Element] = [Rect(f"{id}_b", x=540, y=y + 34, w=1200, h=68, fill="#5d6873"), Rect(f"{id}_bl", x=540, y=y + 6, w=1200, h=12, fill="#8794a0"), Rect(f"{id}_leg", x=540, y=y + 84, w=1200, h=34, fill="#46525c")]
    kids += [Rect(f"{id}_m{k}", x=Beat(lambda t, k=k: (k * 150 - where(t) * gap) % 1200 - 60), y=y + 40, w=16, h=36, r=8, fill="#8794a0") for k in range(8)]
    squeeze = lambda t: 1 + sum(0.16 * math.exp(-(t - q) / 0.09) * math.cos(30 * (t - q)) for q in ats if q <= t < q + 0.6)
    now = lambda t: sum(t >= q for q in ats)
    kids += [Group(f"{id}_s{k}", x=540, y=y, scale_x=Beat(squeeze), scale_y=Beat(lambda t: 2 - squeeze(t)), opacity=Beat(lambda t, k=k: float(now(t) == k)), children=[e]) for k, e in enumerate(stages)]
    for k, ((name, q), tone) in enumerate(zip(steps, colors * 3, strict=False)):
        dark = colour.shadow(tone, 0.4)
        lit = Beat(lambda t, q=q: 0.25 + 0.75 * math.exp(-(t - q) / 0.35) if t >= q else 0.25)
        press = Beat(lambda t, q=q: -170 + 150 * math.exp(-abs(t - q) / 0.07))                 # it comes down on its second
        size = fit_size(name, 420, family=FONT, largest=74)
        kids.append(Group(f"{id}_a{k}", x=Beat(lambda t, k=k: 540 + (k - where(t)) * gap), y=y, children=[
            Rect(f"{id}_a{k}l", x=-272, y=-250, w=56, h=500, fill=dark), Rect(f"{id}_a{k}r", x=272, y=-250, w=56, h=500, fill=dark),
            Rect(f"{id}_a{k}p", x=0, y=Beat(lambda t, p=press: -430 + p.value(t) + 100), w=300, h=60, r=16, fill="#cfd8df"),
            Rect(f"{id}_a{k}t", y=-545, w=640, h=170, r=40, fill=tone), Text(f"{id}_a{k}n", text=name, y=-545, size=size, weight=800, family=FONT, fill=PAPER),
            *[Ellipse(f"{id}_a{k}o{i}", x=x, y=-545, rx=17, fill="#fff3b0", opacity=lit) for i, x in enumerate((-275, 275))]]))
    return Group(id, children=kids)


__all__ = ["belt", "chip", "chip_width", "count_up", "editor", "popped", "repo_card", "short"]
