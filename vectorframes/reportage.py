"""Reportage pieces: the picture is built from evidence. Words that are the layout and not a caption, things made of pixels, figures of dots, a search that types itself, marks that find a face, and a wall with all that the film has shown.

    from vectorframes.reportage import night, spoken, pixels, dotted, peaks, search, target, hud, icons, fan, riffle, recap
    words = heard_words("voice.json")                                          # `voice lines.txt --test`, or words.json of a project
    spoken("s1", "abrió en *directo* / una página", words, since=3.0)          # each word on its own second, and the line makes room for it

Learnt frame by frame from a reference of this kind (docs/research/REPORTAGE.md). Every piece keeps its `Hit`s: `kinetic_sound.score` and `over_song` play them.
"""

from __future__ import annotations

import json
import math
import random
import tempfile
import unicodedata
from collections.abc import Callable, Sequence
from functools import cache
from pathlib import Path as File
from typing import Any

from vectorframes.align import Word
from vectorframes.animation import Anim, Fn, Key, keys
from vectorframes.composition import Composition, Scene
from vectorframes.easing import resolve
from vectorframes.elastic import Feel, feeling
from vectorframes.elements import Element, Ellipse, Gradient, Group, Outline, Path, Rect, Text
from vectorframes.kinetic import H, Hit, W, _shown, heard
from vectorframes.motion import fit_size
from vectorframes.outline import text_path

MONO = "DejaVu Sans Mono, monospace"
NOTHING = "M0 0"


def _u(t: float, a: float, dur: float) -> float:
    return max(0.0, min(1.0, (t - a) / dur))


def _span(at: float, leave: float | None, out: float = 0.0) -> Any:
    """Seen from `at` to `leave`, on its exact frames."""
    if leave is None:
        return _shown(at)
    start = [Key(0, 1.0)] if at <= 0 else [Key(0, 0), Key(at, 0, "hold"), Key(at + 0.001, 1, "hold")]
    return Anim([*start, Key(leave, 1, "hold"), Key(leave + out + 0.001, 0, "linear" if out else "hold")])


# ----------------------------------------------------------------------------- words that are the layout
def heard_words(src: str | File) -> list[Word]:
    """The words of a voice with their seconds: the .json that `voice lines.txt --test` leaves, or the words.json of a project."""
    rows = json.loads(File(src).read_text(encoding="utf-8"))
    rows = rows["words"] if isinstance(rows, dict) else rows
    return [Word(r["text"], r["start"], r["end"], r.get("sentence", 0), r.get("pause_after", 0.0)) for r in rows]


def _bare(s: str) -> str:
    s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))
    return "".join(c for c in s if c.isalnum())


def cue(words: Sequence[Word], phrase: str, since: float = 0.0) -> list[float]:
    """The second of each word of a phrase, the first time that it is said whole from `since` on."""
    want = [b for w in phrase.split() if (b := _bare(w))]
    have = [(b, w.start) for w in words if w.start >= since - 0.02 and (b := _bare(w.text))]
    for i in range(len(have) - len(want) + 1):
        if [b for b, _ in have[i:i + len(want)]] == want:
            return [t for _, t in have[i:i + len(want)]]
    raise ValueError(f"nobody says {phrase!r} from {since:g} s on. What is said there: {' '.join(w.text for w in words if w.start >= since - 0.02)[:120]}")


def spoken(id: str, text: str, words: Sequence[Word] | None = None, since: float = 0.0, *, start: float = 0.0, x: float = W / 2, y: float = 760, w: float = 880, size: float = 92, align: str = "middle", fill: str = "#f6f2ff", accent: str = "#ff3b4e",
           weight: int = 700, family: str = "Inter", lead: float = 1.12, leave: float | None = None, early: float = 0.04, sound: str | None = "tick", shade: str | None = None, feel: str | Feel | None = "jolly", enter: str = "jump") -> Group:
    """What the voice says, written by the voice: each word comes into focus on its second and the line makes room for it. It takes the place of captions.
    For a whole video nothing of this is written by hand: `CAPTIONS = "dynamic"` (dynamic_text.py). Without `words` nobody has to say it: it writes itself from `since`, at the pace of a voice.

    text: as it is said, with marks. "/" begins a row; *word* goes in the colour `accent`; ^word is twice as large; "veinte=20" says one thing and writes another ("~" in what is written is a space; "de=" says it and writes nothing).
    since: second of the film from which the phrase is looked for. start: second of the film where the scene begins; `leave`, in seconds of the scene.
    A row that is wider than `w` gets smaller, so it is always inside. feel: of what rubber the words are (`elastic.FEELS`; "crisp" for a serious subject, None only to focus). enter: how they come in (ENTRANCES). shade: colour of a soft shadow, for a picture that is light and dark. (x, y) is the middle of the block; with align="start", x is its left edge."""
    rows = [r.split() for r in text.split("/") if r.split()]
    said, shown, rows_n = [], [], []
    for k, row in enumerate(rows):
        for q in row:
            big, q = q.startswith("^"), q.lstrip("^")
            hot, q = q.startswith("*"), q.replace("*", "")
            say, eq, show = q.partition("=")
            said.append(say)
            shown.append(((show if eq else q).replace("~", " "), hot, big))
            rows_n.append(k)
    times = paced([s for s in said if _bare(s)], since) if words is None else cue(words, " ".join(s for s in said if _bare(s)), since)
    it = iter(times)
    at = []
    for s in said:                                                             # a sign alone arrives with the word before it
        at.append(next(it) - start - early if _bare(s) else at[-1] if at else times[0] - start - early)
    return written(id, shown, rows_n, at, x=x, y=y, w=w, size=size, align=align, fill=fill, accent=accent, weight=weight, family=family, lead=lead, leave=leave, sound=sound, shade=shade, feel=feel, enter=enter)


def paced(said: Sequence[str], since: float = 0.0) -> list[float]:
    """Seconds for words that nobody says, at the pace of a voice: a long word takes longer."""
    out, t = [], since
    for s in said:
        out.append(t)
        t += 0.1 + 0.035 * len(_bare(s)) + (0.18 if s[-1] in ".,;:?!" else 0)
    return out


ENTRANCES = ("jump", "drop", "slide", "squeeze")                               # what a word does before it lands; a large one always falls on the frame as a blow
FLIGHT = 0.085                                                                 # seconds of it: the word is read as soon as it is heard


def _body(feel: Feel, enter: str, lands: float, px: float, side: int, blows: Sequence[tuple[float, float]], leave: float | None) -> Callable[[float], tuple[float, float, float, float, float]]:
    """A word as a body of rubber: dx, dy, turn, scale in x and in y at each second. It gathers in flight, is crushed when it lands, goes past its shape and comes back.
    blows: (second, how much) at which another word lands beside it and it gives way."""
    def shock(v: float) -> float:
        return feel.soft * math.exp(-feel.calm * 1.05 * v) * math.cos(math.tau * feel.wobble * v) * min(1.0, v / 0.03) if v > 0 else 0.0

    @cache
    def at(t: float) -> tuple[float, float, float, float, float]:
        v = t - lands
        k = max(0.0, min(1.0, -v / FLIGHT))                                    # 1 when it appears, 0 when it lands
        dx = dy = turn = 0.0
        long = feel.soft * 2.2 * k                                             # stretched along its way
        sx, sy = 1 / (1 + long), 1 + long
        if enter in ("jump", "drop"):
            dy, turn = (1 if enter == "jump" else -1) * k * k * px * 1.15, side * 13 * k
        elif enter == "slide":
            dx, sx, sy = side * k * k * px * 1.7, 1 + long * 1.3, 1 / (1 + long)
        elif enter == "squeeze":
            sx, sy = 1 - 0.86 * k, 1 + 2.4 * feel.soft * k
        else:                                                                  # slam
            sx = sy = 1 + 1.1 * k
        q = 1.25 * shock(v) * (-1 if enter in ("slide", "squeeze") else 1) + sum(m * shock(t - b) for b, m in blows if t > b > lands)
        sx, sy = sx * (1 + 0.6 * q), sy * (1 - q)
        if v > 0:
            turn -= side * 7 * feel.over * math.exp(-feel.calm * v) * math.sin(math.tau * feel.wobble * v)
            dy -= sum(0.3 * m * px * feel.over * math.exp(-7 * (t - b)) * max(0.0, math.sin(math.tau * 2.6 * (t - b))) for b, m in blows if t > b > lands)
            turn += 0.55 * feel.soft / 0.35 * math.sin(3.1 * t + lands * 7) * min(1.0, v)           # it never is quite still
            sy *= 1 + 0.012 * math.sin(4.3 * t + lands * 5) * min(1.0, v)
        if leave is not None and t > leave:                                    # it takes impulse upwards and is crushed against its line
            u = min(1.0, (t - leave) / 0.12)
            sy *= 1 + 0.3 * math.sin(math.pi * min(1.0, u / 0.4)) if u < 0.4 else max(0.04, 1 - ((u - 0.4) / 0.6) ** 1.6)
            sx *= 1 + 0.35 * u * u
        return dx, dy + 0.36 * px * (1 - sy), turn, sx, sy                     # its foot stays on the line
    return at


def _ink(id: str, s: str, a: float, px: float, soft: dict[str, Any], shade: str | None, ghost: float) -> list[Element]:
    """The text, and under it what is out of focus until it is read."""
    out: list[Element] = [Text(f"{id}b", text=s, blur=px * 0.09, opacity=keys((a, ghost), (a + 0.13, 0, "linear")), **soft), Text(f"{id}t", text=s, opacity=keys((a, 0.12), (a + 0.11, 1, "linear")) if ghost > 0.9 else keys((a, 0.5), (a + 0.06, 1, "linear")), **soft)]
    if shade:
        out.insert(0, Text(f"{id}s", text=s, blur=px * 0.07, opacity=keys((a, 0), (a + 0.12, 0.75, "linear")), **{**soft, "fill": shade, "stroke": shade, "stroke_width": px * 0.09}))
    return out


def written(id: str, shown: Sequence[tuple[str, bool, bool]], rows_n: Sequence[int], at: Sequence[float], *, x: float = W / 2, y: float = 760, w: float = 880, size: float = 92, align: str = "middle", fill: str = "#f6f2ff", accent: str = "#ff3b4e",
            weight: int = 700, family: str = "Inter", lead: float = 1.12, leave: float | None = None, sound: str | None = "tick", shade: str | None = None, feel: str | Feel | None = "jolly", enter: str = "jump") -> Group:
    """What `spoken` and the captions `dynamic` draw. shown: (word, in the accent colour, twice as large) for each word; rows_n: the row of each one; at: its second."""
    from vectorframes.captions import measure

    if enter not in ENTRANCES:
        raise ValueError(f"enter={enter!r}: use {', '.join(ENTRANCES)}")
    rubber = feeling(feel) if feel is not None else None
    rows = range(max(rows_n) + 1)
    g, hit, sizes = Group(id, x=x, y=y), [], []
    for k in range(len(rows)):
        part = [(s, b) for (s, _, b), r in zip(shown, rows_n, strict=True) if r == k and s]
        wide = sum(measure(s + " ", size * (2 if b else 1), weight, family) for s, b in part) or 1
        tall = 2.0 if any(b for _, b in part) else 1.0
        sizes.append((min(1.0, w / wide), tall if part else 0.0))
    high = [size * s * t * lead for s, t in sizes]
    top, ease = -sum(high) / 2, resolve("expo_out")
    lands = [a + FLIGHT for a in at]

    def settle(v: float) -> float:
        """How much of its room a word has taken, v seconds after it comes: with rubber it pushes the others too far, and they come back."""
        return 0.0 if v <= 0 else ease(min(1.0, v / 0.26)) if rubber is None else 1 - math.exp(-17 * v) * (math.cos(math.tau * 2.7 * v) + 0.4 * math.sin(math.tau * 2.7 * v)) if v < 1 else 1.0
    for k in range(len(rows)):
        mine = [(i, *shown[i]) for i in range(len(shown)) if rows_n[i] == k and shown[i][0]]
        fits = sizes[k][0]
        wide = {i: measure(s, size * fits * (2 if b else 1), weight, family) for i, s, _, b in mine}
        space = measure("a a", size * fits, weight, family) - 2 * measure("a", size * fits, weight, family)
        mid = top + high[k] / 2
        top += high[k]

        def place(t: float, i: int, mine: list = mine, wide: dict = wide, space: float = space) -> float:
            left = total = 0.0
            for j, *_ in mine:
                grown = (wide[j] + space) * (settle(t - at[j] + 0.02) if j != mine[0][0] and align == "middle" else 1.0)
                if j < i:
                    left += grown
                total += grown
            return left + wide[i] / 2 - ((total - space) / 2 if align == "middle" else 0)

        for i, s, hot, big in mine:
            a, px, color = at[i], size * fits * (2 if big else 1), accent if hot else fill
            soft = {"size": px, "weight": weight, "family": family, "fill": color}
            if rubber is None:
                one = Group(f"{id}_{i}", x=Fn(lambda t, i=i, f=place: f(t, i)), y=Anim([Key(a, mid + px * 0.16), Key(a + 0.2, mid, "expo_out")]), opacity=_shown(a), children=_ink(f"{id}_{i}", s, a, px, soft, shade, 0.95))
                one.scale(keys((a, 1.5 if big else 1.14), (a + (0.3 if big else 0.18), 1, "expo_out")))
            else:
                side = 1 if (i + k) % 2 else -1
                blows = [(lands[j], (0.55 if shown[j][2] else 0.3) / (1 + 0.5 * abs(j - i))) for j in range(len(shown)) if j != i and shown[j][0] and (rows_n[j] == k or shown[j][2])]
                out = None if leave is None else leave + 0.04 * i / len(shown)
                letters = list(s) if big and 1 < len(s) <= 12 else [s]
                one = Group(f"{id}_{i}", x=Fn(lambda t, i=i, f=place: f(t, i)), y=mid, opacity=_shown(a))
                for n, c in enumerate(letters):                                # the letters of a large word land one behind another
                    if c == " ":
                        continue
                    left = measure("".join(letters[:n + 1]), px, weight, family) - measure(c, px, weight, family) / 2 - wide[i] / 2
                    move = _body(rubber, "slam" if big else enter, lands[i] + 0.024 * n, px, side if len(letters) == 1 else (1 if n % 2 else -1), blows, out)
                    late = a + 0.024 * n
                    one.add(Group(f"{id}_{i}_{n}", x=Fn(lambda t, m=move, x0=left: x0 * (1 + 0.6 * (m(t)[3] - 1)) + m(t)[0]), y=Fn(lambda t, m=move: m(t)[1]), rotation=Fn(lambda t, m=move: m(t)[2]), scale_x=Fn(lambda t, m=move: m(t)[3]), scale_y=Fn(lambda t, m=move: m(t)[4]),
                                  opacity=_shown(late), children=_ink(f"{id}_{i}_{n}", c, late, px, soft, shade, 0.5)))
            g.add(one)
            if sound:
                hit.append(Hit(max(0.0, a if rubber is None else lands[i]), "thump" if big else sound, W / 2, 0.55 if big else 0.3))
    if leave is not None:
        if rubber is None:
            g.opacity, g.scale_x = keys((leave, 1), (leave + 0.13, 0, "linear")), keys((leave, 1), (leave + 0.13, 0.94, "in"))
            g.scale_y = g.scale_x
        else:
            g.opacity = keys((leave + 0.1, 1), (leave + 0.16, 0, "linear"))
    return heard(g, *hit)


# ----------------------------------------------------------------------------- pixels
def _grid(box: Sequence[float], cell: float, seed: int, origin: Sequence[float] | None, grain: float) -> list[tuple[float, float, float]]:
    """Cells of a box with the moment (0 to 1) at which each one turns on."""
    x0, y0, x1, y1 = box
    rng = random.Random(seed)
    nx, ny = max(1, math.ceil((x1 - x0) / cell)), max(1, math.ceil((y1 - y0) / cell))
    coarse = {(i, j): rng.random() for i in range(nx // 4 + 2) for j in range(ny // 4 + 2)}
    ox, oy = origin or ((x0 + x1) / 2, (y0 + y1) / 2)
    far = max(math.hypot(cx - ox, cy - oy) for cx in (x0, x1) for cy in (y0, y1)) or 1
    out = [(x0 + i * cell, y0 + j * cell, (1 - grain) * math.hypot(x0 + (i + 0.5) * cell - ox, y0 + (j + 0.5) * cell - oy) / far + grain * (0.55 * rng.random() + 0.45 * coarse[i // 4, j // 4])) for j in range(ny) for i in range(nx)]
    low, high = min(p for *_, p in out), max(p for *_, p in out)
    return [(a, b, (p - low) / max(1e-6, high - low)) for a, b, p in out]


def _tiles(cells: Sequence[tuple[float, float, float]], cell: float, u: float, box: Sequence[float], soft: float = 0.16) -> str:
    """The cells that are on when the front has gone as far as `u`; those next to it are still small."""
    if u <= 0:
        return NOTHING
    if u >= 1:
        return f"M{box[0]:.0f} {box[1]:.0f}H{box[2]:.0f}V{box[3]:.0f}H{box[0]:.0f}Z"
    front, out = u * (1 + soft), []
    for x, y, p in cells:
        k = min(1.0, (front - p) / soft)
        if k > 0.08:
            s = (cell + 0.8) * (1 if k > 0.75 else round(k * 4 + 0.5) / 4)
            out.append(f"M{x + (cell - s) / 2:.0f} {y + (cell - s) / 2:.0f}h{s:.0f}v{s:.0f}h-{s:.0f}Z")
    return "".join(out) or NOTHING


def pixels(id: str, children: Sequence[Element], at: float, *, dur: float = 0.5, leave: float | None = None, box: Sequence[float] = (-400, -400, 400, 400), cell: float = 30, origin: Sequence[float] | None = None, grain: float = 0.6,
           spray: str | None = "#f6f2ff", seed: int = 1, sound: str | None = "data", **kw: Any) -> Group:
    """Anything is assembled out of squares, and with `leave` comes apart into them: a person, a map, a logo, a photograph.
    box: x0, y0, x1, y1 of what is assembled, in the coordinates of the children (what is outside is cut). origin: where it begins. grain: 0 a clean front, 1 all over at once. spray: colour of the squares that fly loose at the front, or None."""
    cells, rng = _grid(box, cell, seed, origin, grain), random.Random(seed + 9)
    out = dur * 0.7

    def far(t: float) -> float:
        u = 1 - (1 - _u(t, at, dur)) ** 1.7
        return u if leave is None or t < leave else 1 - _u(t, leave, out) ** 1.3

    body = Group(f"{id}_in", children=list(children), mask=Path(f"{id}_m", d=Outline(lambda t: _tiles(cells, cell, far(t), box))))
    g = Group(id, children=[body], **kw)
    if spray:
        loose = [(x, y, p, rng.uniform(-1, 1), rng.uniform(-1, 1), rng.choice((0.3, 0.45, 0.8))) for x, y, p in rng.sample(cells, min(len(cells), 150))]
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2

        def flies(t: float) -> str:
            f, d = far(t), []
            if not 0 < f < 1:
                return NOTHING
            for x, y, p, dx, dy, s in loose:
                k = abs(f * 1.16 - p)
                if k < 0.3:
                    a = cell * s * (1 - k / 0.3)
                    push = 1 + 2.2 * k
                    d.append(f"M{cx + (x - cx) * push + dx * 260 * k:.0f} {cy + (y - cy) * push + dy * 260 * k:.0f}h{a:.0f}v{a:.0f}h-{a:.0f}Z")
            return "".join(d) or NOTHING
        g.add(Path(f"{id}_s", d=Outline(flies), fill=spray))
    return heard(g, *([Hit(at, sound, W / 2, 0.8, dur)] if sound else []), *([Hit(leave, sound, W / 2, 0.6, out)] if sound and leave is not None else []))


# ----------------------------------------------------------------------------- figures
@cache
def _dots(w: int, h: int, cell: float, share: float) -> str:
    s = cell * share
    return "".join(f"M{-w / 2 + i * cell:.1f} {-h / 2 + j * cell:.1f}h{s:.1f}v{s:.1f}h-{s:.1f}Z" for j in range(int(h / cell) + 1) for i in range(int(w / cell) + 1))


def dotted(id: str, value: float | str, at: float, *, unit: str = "", dur: float = 0.9, w: float = 900, size: float = 420, cell: float = 11, share: float = 0.74, fill: Any = "#e9e4dc", weight: int = 700, family: str = "Inter",
           form: Callable[[float], str] | None = None, x: float = W / 2, y: float = 760, sound: bool = True) -> Group:
    """A figure on a panel of small lights that runs up to its value and lands with a blow: dotted("n", 790, 0.4, unit="%"). With a text instead of a number, the text in lights.
    form: how a number is written, by default with the points of thousands."""
    form = form or (lambda v: f"{round(v):,}".replace(",", "."))
    last = (form(float(value)) if not isinstance(value, str) else value) + unit
    size = fit_size(last, w, weight=weight, family=family, largest=size)
    writes = cache(lambda s: text_path(s, size, weight, family))

    def now(t: float) -> str:
        if t < at:
            return NOTHING
        if isinstance(value, str):
            return writes(last)
        return writes(form(float(value) * (1 - (1 - _u(round(t * 20) / 20 if t < at + dur else t, at, dur)) ** 2.6)) + unit)
    g = Group(id, x=x, y=y, children=[Group(f"{id}_l", children=[Path(f"{id}_d", d=_dots(int(w + 60), int(size * 1.3), cell, share), fill=fill)], mask=Path(f"{id}_m", d=Outline(now)))])
    end = at + (0 if isinstance(value, str) else dur)
    g.scale(keys((at, 0.9), (end, 1.0, "out"), (end + 0.05, 1.08, "out"), (end + 0.34, 1, "elastic_out")))
    return heard(g, *(([Hit(at, "roll", x, 0.8, dur)] if end > at else []) + [Hit(end, "thump", x, 0.9)])) if sound else g


def peaks(id: str, at: float, *, dur: float = 1.0, w: float = 900, h: float = 460, color: Any = "#ff1f35", line: str | None = "#ffb3ba", x: float = W / 2, y: float = 760, n: int = 30, seed: int = 1) -> Group:
    """A jagged curve that climbs from left to right and goes on trembling at its tip: attention, sales, anger. A drawing, not data: for true figures, `charts.line`. (x, y): middle of its base."""
    rng = random.Random(seed)
    ps = [(-w / 2 + w * i / n, -h * ((i / n) ** 1.5 * 0.92 + 0.08 * rng.random() + (0.07 * rng.random() if i % 3 == 0 else 0))) for i in range(n + 1)]

    def run(t: float) -> list[tuple[float, float]]:
        u = (1 - (1 - _u(t, at, dur)) ** 1.8) * n
        k = min(n - 1, int(u))
        f = u - k
        tip = (ps[k][0] + (ps[k + 1][0] - ps[k][0]) * f, ps[k][1] + (ps[k + 1][1] - ps[k][1]) * f)
        return [(a, b * (1 + 0.025 * math.sin(7 * t + 1.7 * i))) for i, (a, b) in enumerate([*ps[:k + 1], tip])]
    draw = lambda t: "M" + "L".join(f"{a:.0f} {b:.0f}" for a, b in run(t)) if t > at else NOTHING
    g = Group(id, x=x, y=y, children=[Path(f"{id}_a", d=Outline(lambda t: f"M{-w / 2:.0f} 0L" + "L".join(f"{a:.0f} {b:.0f}" for a, b in run(t)) + f"L{run(t)[-1][0]:.0f} 0Z" if t > at else NOTHING), fill=color)])
    if line:
        g.add(Path(f"{id}_l", d=Outline(draw), fill=None, stroke=line, stroke_width=6))
    return heard(g, Hit(at + dur * 0.5, "rush", x, 0.5, dur))


# ----------------------------------------------------------------------------- the desk of an investigation
def search(id: str, query: str, at: float, *, cps: float = 15, w: float = 940, x: float = W / 2, y: float = 760, up: tuple[float, float] | None = None, glass: str = "#3a3658", ink: str = "#ffffff", halo: Sequence[str] = ("#ff3b4e", "#ffc42e", "#2fd36b", "#3fa0ff")) -> Group:
    """A box in which somebody types, with a light of four colours that runs around it while it thinks. up=(second, y): then it goes up and leaves the place to the answer.
    Each letter is heard. What is typed is what somebody asked for, not an interface copied from a brand."""
    from vectorframes.captions import measure

    h, rng = 128.0, random.Random(len(query))
    size = min(62.0, 62 * (w - 190) / max(1, measure(query, 62, 500, "Inter")))
    times, t = [], at + 0.24
    for c in query:
        times.append(t)
        t += rng.uniform(0.6, 1.4) / cps * (1.5 if c == " " else 1)
    done = t
    typed = Group(f"{id}_q", x=-w / 2 + 62)
    for k, a in enumerate(times):
        z = times[k + 1] if k + 1 < len(times) else None
        typed.add(Text(f"{id}_{k}", text=query[:k + 1], size=size, weight=500, align="start", fill=ink, opacity=_span(a, z)))
    ends = [0.0, *(measure(query[:k + 1], size, 500, "Inter") for k in range(len(query)))]
    typed.add(Rect(f"{id}_c", w=5, h=size * 1.1, fill=ink, x=Fn(lambda t: 8 + ends[sum(a <= t for a in times)]), opacity=Fn(lambda t: 1.0 if t < done or (t - done) % 0.7 < 0.4 else 0.0)))
    lights = Group(f"{id}_h")
    for k, c in enumerate(halo):                                               # they run around the pill, each one a quarter behind
        def spot(t: float, k: int = k) -> tuple[float, float]:
            a = math.tau * (0.42 * t + k / len(halo))
            return (w / 2 - 50) * max(-1.0, min(1.0, 1.35 * math.cos(a))), h * 0.5 * max(-1.0, min(1.0, 1.35 * math.sin(a)))
        lights.add(Ellipse(f"{id}_h{k}", rx=190, ry=56, fill=c, blur=34, opacity=0.9, x=Fn(lambda t, f=spot: f(t)[0]), y=Fn(lambda t, f=spot: f(t)[1])))
    g = Group(id, x=x, y=y, opacity=_shown(at), children=[lights, Rect(f"{id}_b", w=w, h=h, r=h / 2, fill=glass, stroke="#ffffff", stroke_width=2.5), Rect(f"{id}_g", y=-h * 0.22, w=w - 60, h=h * 0.34, r=h * 0.17, fill="#ffffff", opacity=0.09), typed,
                                                          Path(f"{id}_i", d="M0 -16A16 16 0 1 1 -0.1 -16M12 12L26 26", x=w / 2 - 74, y=-4, fill=None, stroke=ink, stroke_width=6)])
    wide = [Key(at, 0.12), Key(at + 0.3, 1.0, "punch")]
    if up:
        g.y = keys((up[0] - 0.1, y), (up[0], y + 22, "in_out"), (up[0] + 0.36, up[1], "expo_out"))
        wide += [Key(up[0], 1.0, "hold"), Key(up[0] + 0.1, 0.8, "out"), Key(up[0] + 0.4, 0.86, "punch")]
    g.scale_x = Anim(wide)
    g.scale_y = Anim([Key(at, 0.5), Key(at + 0.3, 1.0, "punch"), *([Key(up[0], 1.0, "hold"), Key(up[0] + 0.1, 1.1, "out"), Key(up[0] + 0.4, 0.86, "punch")] if up else [])])
    return heard(g, Hit(at, "pop", x), *(Hit(a, "key", x, 0.8) for a, c in zip(times, query, strict=True) if c != " "), *([Hit(up[0] + 0.05, "rush", x, 0.7, 0.4)] if up else []))


def target(id: str, x: Any, y: Any, w: float, h: float, at: float, label: str = "", *, color: str = "#ffffff", tag: str = "#ffc42e", leave: float | None = None, arm: float = 46, side: str = "right") -> Group:
    """Four corners that look for something, find it and stay breathing on it, with its name on a tag: a face, a button, a proof. x and y can move (`element.x`): the mark follows late, as a camera does."""
    from vectorframes.captions import measure

    follow = lambda v: Fn(lambda t, v=v: v.value(t - 0.07)) if isinstance(v, Anim) else v
    g = Group(id, x=follow(x), y=follow(y), opacity=_span(at, leave))
    size = keys((at, 2.3), (at + 0.16, 0.86, "expo_out"), (at + 0.24, 1.08, "out"), (at + 0.36, 1, "in_out"))
    frame = Group(f"{id}_f", rotation=keys((at, 24), (at + 0.3, 0, "expo_out")))
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        frame.add(Path(f"{id}_{k}", d=f"M0 {-sy * arm}V0H{-sx * arm}", fill=None, stroke=color, stroke_width=8, x=Fn(lambda t, s=sx: s * (w / 2 * size.value(t) + 5 * math.sin(5 * t))), y=Fn(lambda t, s=sy: s * (h / 2 * size.value(t) + 5 * math.sin(5 * t)))))
    g.add(frame)
    hit = [Hit(at + 0.16, "shutter", float(x) if isinstance(x, int | float) else W / 2, 0.8)]
    if label:
        wide, t0, s = measure(label, 40, 800, "Inter") + 40, at + 0.24, 1 if side == "right" else -1
        g.add(Group(f"{id}_t", x=s * (w / 2 - 20), y=h / 2 + 4, opacity=_shown(t0), rotation=-3 * s, scale_x=keys((t0, 0), (t0 + 0.3, 1, "punch")), children=[Rect(f"{id}_tb", x=s * 0, w=wide, h=62, r=8, fill=tag), Text(f"{id}_tt", text=label, size=40, weight=800, fill="#14101f")]))
        hit.append(Hit(t0, "tick", W / 2, 0.8))
    return heard(g, *hit)


def hud(id: str, notes: Sequence[str] = (), *, color: str = "#f6f2ff", x: float = 0, y: float = 0, w: float = W, h: float = H, n: int = 16, opacity: float = 0.75, seed: int = 1, fps: float = 7, at: tuple[float, float] = (128, 1170)) -> Group:
    """The small life at the edges of a dark frame: squares that come and go, marks, a counter of seconds, and the notes (sources, dates: true ones) in small type. It is what keeps alive a second in which one reads; it never competes.
    It leaves the middle free. at: where the notes begin, in a place where nothing else is."""
    g, rng = Group(id, x=x, y=y, opacity=opacity), random.Random(seed)
    spots = []
    while len(spots) < n:
        px, py = rng.uniform(0.05, 0.95), rng.uniform(0.1, 0.9)
        if abs(px - 0.5) > 0.42 or abs(py - 0.5) > 0.35:                            # nowhere a word may be: a small square beside one reads as a hyphen
            spots.append((px * w, py * h, rng.choice((7, 10, 14, 20)), rng.randrange(97)))

    def squares(t: float) -> str:
        k, d = int(t * fps + 1e-6), []
        for px, py, s, q in spots:
            r = random.Random(q * 1000 + k // 3)
            if r.random() < 0.62:
                wide = s * r.choice((1, 1, 2.6))
                d.append(f"M{px + r.choice((-2, -1, 0, 1, 2)) * s * 1.4:.0f} {py + r.choice((-1, 0, 1)) * s * 1.4:.0f}h{wide:.0f}v{s}h-{wide:.0f}Z")
        return "".join(d) or NOTHING
    g.add(Path(f"{id}_s", d=Outline(squares), fill=color))
    cross = "".join(f"M{a * w - 14:.0f} {b * h:.0f}h28M{a * w:.0f} {b * h - 14:.0f}v28" for a in (0.07, 0.93) for b in (0.13, 0.86))
    g.add(Path(f"{id}_x", d=cross, fill=None, stroke=color, stroke_width=3))
    for k, s in enumerate(notes):
        t0 = 0.12 + 0.16 * k
        g.add(Text(f"{id}_n{k}", text=s, x=keys((t0, at[0] - 80), (t0 + 0.3, at[0], "expo_out")), y=at[1] + 38 * k, size=27, weight=500, align="start", fill=color, family=MONO, opacity=keys((t0, 0), (t0 + 0.1, 1, "linear"))))
    return g


def icons(id: str, drawing: str | Callable[[str], Element], *, color: str = "#8f83c9", gap: float = 170, size: float = 0.6, opacity: float = 0.35, waves: Sequence[float] = (0.0,), x: float = W / 2, y: float = H * 0.42, speed: float = 1.0) -> Group:
    """A wallpaper of one small thing repeated, that slides, nods and jumps in a ring on each of `waves` (seconds). drawing: the `d` of a path around (0, 0), about 100 px, or a function that makes an element from its id."""
    g, k = Group(id, opacity=opacity), 0
    for j in range(-1, int(H / gap) + 2):
        for i in range(-1, int(W / gap) + 2):
            px, py = (i + 0.5 + 0.5 * (j % 2)) * gap, (j + 0.5) * gap
            far = math.hypot(px - x, py - y) / 2600

            def grow(t: float, f: float = far) -> float:
                return size * (1 + sum(0.95 * math.sin(math.pi * _u(t, b + f, 0.34)) for b in waves))
            e = Path(f"{id}_{k}p", d=drawing, fill=None, stroke=color, stroke_width=7) if isinstance(drawing, str) else drawing(f"{id}_{k}p")
            g.add(Group(f"{id}_{k}", children=[e], x=Fn(lambda t, p=px, s=1 if j % 2 else -1: p + s * ((34 * speed * t) % (gap * 2)) - s * gap), y=py, rotation=Fn(lambda t, q=i + j: 11 * math.sin(2.4 * speed * t + q)), scale_x=Fn(grow), scale_y=Fn(grow)))
            k += 1
    return g


def fan(id: str, cards: Sequence[Element], at: float, *, each: float = 0.09, open: float = 26, radius: float = 1150, x: float = W / 2, y: float = 900) -> Group:
    """Cards that open as a hand of cards, one after another with their overshoot, and go on swaying. Each one is drawn around (0, 0). The last of the list is in front and in the middle."""
    n, g, hit = len(cards), Group(id, x=x, y=y + radius), []
    order = [0.0]
    for k in range(1, n):
        order.append(((k + 1) // 2) * (1 if k % 2 else -1))
    step = open / max(1, n - 1)
    for k, c in enumerate(cards):
        q = n - 1 - k                                                          # the front one arrives first
        t, angle = at + each * q, order[q] * step
        turn = keys((t, -4), (t + 0.5, angle, "back_out"))
        c.y = -radius
        g.add(Group(f"{id}_{k}", children=[c], opacity=_shown(t), rotation=Fn(lambda s, a=turn, q=q: a.value(s) + 0.9 * math.sin(1.9 * s + q)), y=keys((t, 900), (t + 0.42, 26 * abs(order[q]), "snappy"))))
        hit.append(Hit(t + 0.1, "shutter", x + order[q] * 90, 0.6))
    return heard(g, *hit)


def riffle(id: str, pages: Sequence[Element], at: float, *, step: float = 0.1, sound: str | None = "shutter") -> Group:
    """Pictures that pass as the pages of a comic under a thumb, each one still coming closer, before what matters lands. Each page covers the frame. Six at the most, and not of opposite brightness: it is not a strobe."""
    if len(pages) > 6:
        raise ValueError("a riffle has six pages at the most")
    g = Group(id)
    for k, p in enumerate(pages):
        a = at + k * step
        s, left = keys((a, 1.0), (a + step * 1.6, 1.16, "linear")), k % 2 * 2 - 1
        g.add(Group(f"{id}_{k}", children=[p], opacity=_span(a, a + step if k + 1 < len(pages) else None), scale_x=s, scale_y=s, x=Fn(lambda t, s=s, d=left, a=a: W / 2 * (1 - s.value(t)) + d * 26 * (1 - _u(t, a, 0.14))), y=Fn(lambda t, s=s: H / 2 * (1 - s.value(t)))))
    return heard(g, *([Hit(at + k * step, sound, W / 2, 0.7) for k in range(len(pages))] if sound else []))


# ----------------------------------------------------------------------------- places
def night(id: str, *, glow: Sequence[str] = ("#4a2bd6", "#c4122f"), opacity: float = 0.55, dots: str | None = "#ffffff", speed: float = 1.0) -> Group:
    """The dark room of this kind of film, which never stops: two lights that wander behind everything, and fine dots that slide. Over a scene of a colour almost black (#0c0820)."""
    g = Group(id)
    for k, c in enumerate(glow):
        r = (980, 760)[k % 2]
        g.add(Ellipse(f"{id}_{k}", rx=r, ry=r, fill=Gradient(((0, c, opacity), (0.5, c, opacity * 0.34), (1, c, 0)), radial=True), x=Fn(lambda t, k=k: W * ((0.3, 0.86)[k % 2] + 0.2 * math.sin(0.8 * speed * t + 2.1 * k))), y=Fn(lambda t, k=k: H * ((0.2, 0.8)[k % 2] + 0.11 * math.cos(0.63 * speed * t + k)))))
    if dots:
        d = "".join(f"M{i} {j}h4v4h-4Z" for j in range(-90, H + 91, 90) for i in range(-90, W + 91, 90))
        g.add(Path(f"{id}_d", d=d, fill=dots, opacity=0.16, x=Fn(lambda t: (t * 40 * speed) % 90), y=Fn(lambda t: -((t * 24 * speed) % 90))))
    return g


def wires(id: str, at: float = 0.0, *, color: str = "#ffffff", n: int = 26, opacity: float = 0.8, beats: Sequence[float] = ()) -> Group:
    """Horizontal lines stretched across the frame that are plucked on each of `beats` and wave until they rest: a pause that is tense, "meanwhile"."""
    g = Group(id, opacity=opacity)
    for k in range(n):
        y0, v = H * (k + 0.5) / n, (k + 0.5) / n * 2 - 1

        def line(t: float, y0: float = y0, v: float = v, k: int = k) -> str:
            amp = 26 + sum(150 * math.exp(-3.2 * (t - b)) * math.cos(math.tau * 2.1 * (t - b) - 1.3) for b in (at, *beats) if t >= b)
            out = _u(t, at + 0.008 * abs(k - n / 2), 0.3)
            wide = W / 2 * (1 - (1 - out) ** 3) + 1
            ps = []
            for i in range(13):
                px = W / 2 + wide * 1.05 * (i / 6 - 1)
                ps.append(f"{px:.0f} {y0 + v * 120 * math.cos((px - W / 2) / W * 2.6) + amp * math.sin(px / 210 + 1.7 * t + 0.34 * k) * (0.3 + 0.7 * abs(v)):.1f}")
            return "M" + "L".join(ps)
        g.add(Path(f"{id}_{k}", d=Outline(line), fill=None, stroke=color, stroke_width=3))
    return heard(g, *(Hit(b, "rush", W / 2, 0.6, 0.5) for b in (at, *beats)))


# ----------------------------------------------------------------------------- all that the film has shown
def snapshot(scene: Scene, t: float, *, width: int = 360, crop: float = 0.62) -> str:
    """A scene of this film at one second, as a small PNG: the path of a file for `Picture`. crop: share of its height that is kept, around what is read."""
    import hashlib

    from PIL import Image

    from vectorframes.preview import frame_png

    made = frame_png(Composition(scenes=[scene]), t, scale=width / W)
    f = File(tempfile.gettempdir()) / f"vectorframes-snap-{hashlib.sha1(made).hexdigest()[:16]}.png"
    f.write_bytes(made)
    with Image.open(f) as im:
        top = round(im.height * (0.42 - crop / 2))
        im.convert("RGB").crop((0, max(0, top), im.width, max(0, top) + round(im.height * crop))).quantize(128).save(f)
    return str(f)


def recap(id: str, moments: Sequence[tuple[Scene, float]], at: float, *, cols: int = 4, rows: int = 7, tilt: float = -9, dim: tuple[float, float] | None = None, back: str = "#0c0820", seed: int = 1, w: float = 380) -> Group:
    """A wall with the scenes that the film has already shown, that is assembled in a wave while the camera goes over it: the breath before the conclusion. moments: (scene, second of it), six to twelve, BEFORE `join`.
    dim=(second, share): the wall darkens there, so that a question can be read over it."""
    from vectorframes.images import Picture

    shots = [snapshot(s, t) for s, t in moments]
    rng, g = random.Random(seed), Group(id)
    order = list(range(len(shots)))
    probe = Picture(f"{id}_probe", src=shots[0], w=w)
    h, gap = probe.h, 26
    wall = Group(f"{id}_w", rotation=tilt, x=Fn(lambda t: W / 2 - 46 * (t - at)), y=Fn(lambda t: H / 2 + 30 * (t - at)))
    wall.scale(Anim([Key(at, 2.3), Key(at + 0.6, 1.0, "expo_out"), Key(at + 4, 0.9, "linear")]))
    hit = [Hit(at, "rush", W / 2, 0.9, 0.5)]
    for j in range(rows):
        rng.shuffle(order)
        for i in range(cols):
            k = j * cols + i
            px, py = (i - (cols - 1) / 2) * (w + gap), (j - (rows - 1) / 2) * (h + gap) + (i % 2) * h * 0.35
            t = at + 0.02 + math.hypot(px, py) / 3400
            run = 1 if i % 2 else -1
            tile = Group(f"{id}_{k}", x=px, y=Fn(lambda s, p=py, r=run: p + r * 52 * (s - at)), clip=Rect(f"{id}_{k}c", w=w, h=h, r=20), children=[Picture(f"{id}_{k}p", src=shots[order[i % len(order)]], w=w + 2)])
            tile.scale(keys((t, 0), (t + 0.34, 1, "punch")))
            wall.add(tile)
            if k % 5 == 0:
                hit.append(Hit(t + 0.06, "shutter", W / 2 + px / 3, 0.45))
    g.add(wall)
    if dim:
        g.add(Rect(f"{id}_k", w=W, h=H, anchor="top_left", fill=back, opacity=keys((dim[0], 0), (dim[0] + 0.25, dim[1], "out"))))
    return heard(g, *sorted(hit, key=lambda q: q.at))


__all__ = ["cue", "dotted", "fan", "heard_words", "hud", "icons", "night", "peaks", "pixels", "recap", "riffle", "search", "snapshot", "spoken", "target", "wires"]
