"""Signs, counters and labels in pixels. They are drawn on a `Canvas` and enter on the beat.

Every function takes the seconds since it appeared (`since`), so that the same event moves the picture, writes the word and makes the sound.
Text is written with *asterisks* around what goes in the accent colour.
"""

from __future__ import annotations

import functools
import math
import re
import unicodedata
from dataclasses import dataclass, field

import numpy as np

from vectorframes.pulse import letters
from vectorframes.pulse.canvas import Canvas, Coarse, rgb
from vectorframes.pulse.clock import back

TYPE = 38.0                                                    # letters per second when text types itself


@dataclass(frozen=True)
class Theme:
    """Colours of the signs of one video. Each video chooses its own."""

    paper: str = "#fff3d6"
    ink: str = "#1a1436"
    accent: str = "#e03a3a"
    second: str = "#2f63c9"
    frame: str = "#d9962b"
    frame_light: str = "#ffd873"
    dark: str = "#1a1436"
    light: str = "#fff3d6"
    lcd: str = "#8fe8b4"
    lcd_ink: str = "#12402e"
    stripes: tuple[str, str] = field(default=("#ffc92e", "#1a1436"))


def _legible(f):
    """In a picture of large pixels, what carries letters is drawn later, on the canvas of the signs."""
    @functools.wraps(f)
    def g(c: Canvas, *a, **kw):
        if not isinstance(c, Coarse):
            return f(c, *a, **kw)
        c.late.append(lambda fine: f(fine, *a, **kw))
        return f(Canvas(), *a, **kw)
    return g


@_legible
def write(c: Canvas, text: str, x: float, y: float, colour: str, *, size: str = "small", align: str = "left", accent: str = "", shadow: str = "", outline: str = "",
          letters_shown: float | None = None, alpha: float = 1.0) -> tuple[int, int, int, int]:
    """A line of text; y is the top of its capitals. Returns its box."""
    plain = text.replace("*", "")
    m = letters.line(plain, size)
    k = letters.height(size) // 7
    x0 = round(x - (m.shape[1] / 2 if align == "center" else m.shape[1] if align == "right" else 0))
    y0 = round(y) - letters.TOP * k
    box = (x0, round(y), x0 + m.shape[1], round(y) + letters.height(size))
    c.texts.append((plain, box))
    n = len(plain) if letters_shown is None else int(letters_shown)
    if n <= 0:
        return box
    if n < len(plain):
        m = np.pad(letters.line(plain[:n], size), ((0, 0), (0, m.shape[1])))[:, :m.shape[1]]
    tone = np.full(m.shape, False)
    at = 0
    for part in re.split(r"(\*[^*]*\*)", text):
        t = part.strip("*")
        if not t:
            continue
        if part.startswith("*"):
            a = letters.line(plain[:at], size).shape[1]
            tone[:, a:letters.line(plain[:at + len(t)], size).shape[1]] = True
        at += len(t)
    p = np.pad(m, 1)
    if outline or shadow:
        halo = np.zeros_like(p)
        for dy, dx in ((1, 0), (1, 1)) if shadow else ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            halo |= np.roll(p, (dy, dx), (0, 1))
        _put(c, halo & ~p, x0 - 1, y0 - 1, shadow or outline, alpha)
    _put(c, m & ~tone, x0, y0, colour, alpha)
    _put(c, m & tone, x0, y0, accent or colour, alpha)
    return box


def _put(c: Canvas, m: np.ndarray, x: int, y: int, colour: str, alpha: float = 1.0) -> None:
    a, b, r, d = max(0, x), max(0, y), min(c.w, x + m.shape[1]), min(c.h, y + m.shape[0])
    if r > a and d > b:
        q = m[b - y:d - y, a - x:r - x]
        s = c.px[b:d, a:r]
        s[q] = s[q] * (1 - alpha) + np.array(rgb(colour), np.float32) * alpha


def _framed(c: Canvas, x: float, y: float, w: float, h: float, th: Theme, fill: str) -> None:
    c.rect(x + 2, y + 3, w, h, th.dark, 0.55)
    c.rect(x - 1, y - 1, w + 2, h + 2, th.dark)
    c.rect(x, y, w, h, th.frame)
    c.rect(x, y, w, 1, th.frame_light)
    c.rect(x + 2, y + 2, w - 4, h - 4, fill)


@_legible
def plate(c: Canvas, lines: list[str], y: float, since: float, th: Theme, *, number: int | None = None, note: str = "", note_since: float | None = None, x: float | None = None,
          until: float | None = None, size: str = "big", bare: bool = False) -> float:
    """The sign that says what is being seen: one or two big lines, a numbered seal and a small second line. It opens in three frames and rings once.

    until: seconds left before it leaves. Returns the y under it.
    """
    if since < 0 or (until is not None and until <= 0):
        return y
    grow = min(back(min(since / 0.13, 1)), 1.06)
    if until is not None and until < 0.07:
        grow = until / 0.07
    x = c.w / 2 if x is None else x
    if bare:
        y += round(6 * math.exp(-since / 0.05))
        for t in lines:
            now = "big" if t.startswith("*") and t.endswith("*") and t.count("*") == 2 and size == "bold" else size
            if letters.width(t.replace("*", ""), now) > c.w - 12:
                raise ValueError(f"the line {t!r} does not fit in the canvas: shorten it, split it in two or use size='bold'")
            write(c, t, x, y, th.light, size=now, align="center", accent=th.frame_light, outline=th.dark)
            y += letters.height(now) + 10
        if note and (since if note_since is None else note_since) >= 0:
            write(c, note, x, y, th.light, align="center", accent=th.frame_light, outline=th.dark)
        return y
    big = letters.height(size)
    inner = max(letters.width(t.replace("*", ""), size) for t in lines)
    tall = [0, *[5 if any(len(unicodedata.normalize("NFD", ch)) > 1 for ch in t) else 0 for t in lines[1:]]]      # room for the accents under another line
    w, h = inner + 34, len(lines) * (big + 6) + 10 + sum(tall)
    if w > c.w - 12:
        raise ValueError(f"the sign {' / '.join(lines)!r} is {w} px wide and the canvas has {c.w - 12}: shorten it, split it in two lines or use size='bold'")
    gh = max(3, h * grow)
    y0 = y + (h - gh) / 2
    _framed(c, round(x - w / 2), round(y0), w, round(gh), th, th.paper)
    if grow < 0.8:
        return y + h
    a, b = (np.array(rgb(s), np.float32) for s in th.stripes)
    for sx in (round(x - w / 2) + 3, round(x + w / 2) - 10):
        yy, xx = np.mgrid[round(y0) + 3:round(y0 + gh) - 3, sx:sx + 7]
        ok = (xx >= 0) & (xx < c.w)
        c.px[yy[ok], xx[ok]] = np.where((((xx + yy + int(since * 14)) // 4) % 2 == 0)[ok][:, None], a, b)
    for i, t in enumerate(lines):
        write(c, t, x, y0 + 8 + i * (big + 6) + sum(tall[:i + 1]), th.ink if since > 0.1 else th.accent, size=size, align="center", accent=th.accent)
    if number is not None:
        r = 9 + 5 * max(0.0, 1 - since / 0.16)
        c.disc(x - w / 2 + 1, y0 + 1, r + 2, th.dark).disc(x - w / 2 + 1, y0 + 1, r + 1, th.frame_light).disc(x - w / 2 + 1, y0 + 1, r - 1, th.accent)
        write(c, str(number), x - w / 2 + 2, y0 - 2, th.light, size="bold", align="center")
    if note:
        s = since if note_since is None else note_since
        if s >= 0:
            nw = letters.width(note.replace("*", "")) + 14
            open_ = min(back(min(s / 0.12, 1)), 1.05) * nw
            c.rect(x - open_ / 2 - 1, y + h + 4, open_ + 2, 15, th.dark).rect(x - open_ / 2, y + h + 5, open_, 13, th.accent)
            if s > 0.06:
                write(c, note, x, y + h + 8, th.light, align="center", accent=th.frame_light, letters_shown=(s - 0.06) * TYPE * 1.6)
        return y + h + 20
    return y + h


@_legible
def label(c: Canvas, text: str, at: tuple[float, float], to: tuple[float, float], since: float, th: Theme, *, colour: str = "", until: float | None = None, side: str = "", note: str = "") -> None:
    """A name with a thin line to what it names. at: the thing; to: the middle of the near edge of the label. The line runs, the box opens, the word types. note: a second row, what it does."""
    if since < 0 or (until is not None and until <= 0):
        return
    colour = colour or th.accent
    line = min(since / 0.1, 1.0)
    end = (at[0] + (to[0] - at[0]) * line, at[1] + (to[1] - at[1]) * line)
    c.stroke([(at[0] + 1, at[1] + 1), (end[0] + 1, end[1] + 1)], th.dark, alpha=0.6).stroke([at, end], th.light)
    c.rect(round(at[0]) - 2, round(at[1]) - 2, 5, 5, th.dark).rect(round(at[0]) - 1, round(at[1]) - 1, 3, 3, th.light)
    if since < 0.08:
        return
    w = max(letters.width(text), letters.width(note) if note else 0) + 12
    more = 12 if note else 0
    open_ = w * min((since - 0.08) / 0.08, 1.0)
    side = side or ("left" if to[0] < at[0] else "right")
    x = to[0] - w if side == "left" else to[0]
    x = min(max(x, 6), c.w - 6 - w)
    x0 = x + w - open_ if side == "left" else x
    y = to[1] - 7 - more / 2
    c.rect(x0 + 1, y + 2, open_, 14 + more, th.dark, 0.6).rect(x0 - 1, y - 1, open_ + 2, 15 + more, th.dark).rect(x0, y, open_, 13 + more, th.paper)
    if open_ > 5:
        c.rect(x, y, 3, 13 + more, colour)
    write(c, text, x + 7, y + 3, th.ink, letters_shown=(since - 0.14) * TYPE * 1.4)
    if note:
        write(c, note, x + 7, y + 15, th.accent, letters_shown=(since - 0.24) * TYPE * 1.4)


@_legible
def badge(c: Canvas, text: str, x: float, y: float, since: float, th: Theme, *, fill: str = "", colour: str = "", w: float = 0, align: str = "left") -> float:
    """A small plate for a state that changes ("64x MÁS LENTO"): it closes to a line and opens again when the text changes."""
    w = w or letters.width(text) + 12
    x = x - w if align == "right" else x - w / 2 if align == "center" else x
    k = min(max(since / 0.12, 0.08), 1.0)
    c.rect(x - 1, y - 1, w + 2, 17, th.dark).rect(x, y, w, 15, th.frame)
    h = 11 * k
    c.rect(x + 2, y + 7.5 - h / 2, w - 4, h, fill or th.frame_light)
    if k > 0.7:
        write(c, text, x + w / 2, y + 4, colour or th.ink, align="center")
    return w


@_legible
def counter(c: Canvas, value: float, x: float, y: float, th: Theme, *, name: str = "", digits: int = 4, unit: str = "", align: str = "right") -> float:
    """A figure on a small screen, with its zeros on the left faint, as in a machine."""
    n = letters.width(name) + 6 if name else 0
    w = n + digits * 6 + 10 + (letters.width(unit) + 4 if unit else 0)
    x = x - w if align == "right" else x
    c.rect(x - 1, y - 1, w + 2, 17, th.dark).rect(x, y, w, 15, th.frame)
    if name:
        write(c, name, x + 4, y + 4, th.ink)
    c.rect(x + n + 2, y + 2, w - n - 4, 11, th.lcd)
    s = f"{round(value):0{digits}d}"
    lead = len(s) - len(s.lstrip("0")) if round(value) else digits - 1
    for i, ch in enumerate(s):
        write(c, ch, x + n + 6 + i * 6 + (1 if ch == "1" else 0), y + 4, th.lcd_ink, alpha=0.25 if i < lead else 1)
    if unit:
        write(c, unit, x + w - 4, y + 4, th.lcd_ink, align="right")
    return w


def levels(c: Canvas, value: float, count: int, x: float, y: float, th: Theme, since: float = 9.0) -> None:
    """Bars that grow: in which step of the climb we are."""
    for i in range(count):
        h = 3 + round(i * 9 / max(1, count - 1))
        on = i < value
        hot = on and i == math.ceil(value) - 1 and since < 0.2
        c.rect(x + i * 5 - 1, y + 14 - h - 1, 5, h + 2, th.dark).rect(x + i * 5, y + 14 - h, 3, h, "#ffffff" if hot else th.accent if on and i == count - 1 else th.frame_light if on else "#4a4668")


def gauge(c: Canvas, value: float, x: float, y: float, r: float, th: Theme) -> None:
    """A half dial with its needle, 0..1."""
    a = np.linspace(math.pi, 0, 30)
    half = lambda q: [(x + q * math.cos(k), y - q * math.sin(k)) for k in a] + [(x + q, y + 3), (x - q, y + 3)]
    c.shape(half(r + 2), th.frame).any()
    c.shape(half(r), th.paper, outline=None)
    for i in range(9):
        k = math.pi * (1 - i / 8)
        c.stroke([(x + (r - 2) * math.cos(k), y - (r - 2) * math.sin(k)), (x + (r - 5) * math.cos(k), y - (r - 5) * math.sin(k))], th.accent if i > 6 else th.ink)
    k = math.pi * (1 - min(max(value, 0), 1.03))
    c.stroke([(x, y), (x + (r - 4) * math.cos(k), y - (r - 4) * math.sin(k))], th.accent, width=2)
    c.disc(x, y, 2.6, th.ink)


@_legible
def chips(c: Canvas, names: list[str], current: int, y: float, since: float, th: Theme, *, x: float | None = None) -> None:
    """The steps of a process in a row; the current one lights up."""
    ws = [letters.width(n) + 8 for n in names]
    total = sum(ws) + 4 * (len(ws) - 1)
    x = (c.w if x is None else 2 * x) / 2 - total / 2
    for i, (n, w) in enumerate(zip(names, ws, strict=True)):
        on, lift = i == current, 2 * max(0.0, 1 - since / 0.15) if i == current else 0
        c.rect(x - 1, y - 1 - lift, w + 2, 13, th.dark).rect(x, y - lift, w, 11, th.frame_light if on else th.frame if i < current else "#38335c")
        write(c, n, x + w / 2, y + 2 - lift, th.ink if i <= current else "#8a84b0", align="center")
        x += w + 4


@_legible
def shout(c: Canvas, text: str, x: float, y: float, since: float, th: Theme, *, life: float = 0.45, colour: str = "", size: str = "big") -> None:
    """A word of comic: it is born white and larger, and rises as it leaves (×2, CLAC, BUM)."""
    if not 0 <= since < life:
        return
    rise = 7 * (since / life) ** 0.5
    blink = since > life * 0.75 and int(since * 60) % 4 < 2
    if not blink:
        write(c, text, x, y - rise, "#ffffff" if since < 0.07 else colour or th.frame_light, size="huge" if since < 0.034 and size == "big" else size, align="center", outline=th.dark)


@_legible
def balloon(c: Canvas, text: str, x: float, y: float, since: float, th: Theme, *, until: float | None = None) -> None:
    """What a character says: a small box with a tail. x, y: where the tail points."""
    if since < 0 or (until is not None and until <= 0):
        return
    w = (letters.width(text) + 12) * min(back(min(since / 0.13, 1)), 1.05)
    c.rect(x - w / 2 - 1, y - 23, w + 2, 17, th.dark).rect(x - w / 2, y - 22, w, 15, th.paper)
    c.shape([(x - 4, y - 8), (x + 4, y - 8), (x, y)], th.paper, outline=None)
    write(c, text, x, y - 18, th.ink, align="center", letters_shown=(since - 0.05) * TYPE * 1.4)


def face(c: Canvas, x: float, y: float, *, look: tuple[float, float] = (0, 0), blink: float = 0.0, mood: str = "calm", size: float = 1.0, gap: float = 9, line: str = "#1a1030") -> None:
    """Two round eyes and a mouth: a thing becomes somebody. moods: calm, happy, wow, angry, tired. blink: 0 open .. 1 shut."""
    r = 5 * size
    for s in (-1, 1):
        ex = x + s * gap * size
        if mood == "happy":
            c.stroke([(ex - r * 0.8, y + 1), (ex, y - r * 0.6), (ex + r * 0.8, y + 1)], line, width=max(1, round(size * 1.4)))
            continue
        if blink > 0.6:
            c.stroke([(ex - r * 0.8, y), (ex + r * 0.8, y)], line, width=max(1, round(size * 1.4)))
            continue
        big = r * (1.2 if mood == "wow" else 1)
        c.disc(ex, y, big + 1, line).disc(ex, y, big, "#ffffff")
        px, py = ex + look[0] * r * 0.4, y + look[1] * r * 0.4
        c.disc(px, py, big * (0.42 if mood == "wow" else 0.6), line).rect(px - 1, py - 2, 1, 1, "#ffffff")
        if mood in ("angry", "tired"):
            lid = r * (0.9 if mood == "tired" else 0.55)
            c.shape([(ex - r - 1, y - r - 1), (ex + r + 1, y - r - 1), (ex + r + 1, y - r + lid + (s * 2 if mood == "angry" else 0) * -1), (ex - r - 1, y - r + lid + (s * 2 if mood == "angry" else 0))], line, outline=None)
    m = y + r * 1.9
    if mood == "wow":
        c.disc(x, m + 1, 2.4 * size, line)
    else:
        d = {"happy": 3, "calm": 1.5, "angry": -1.6, "tired": 0}[mood] * size
        c.stroke([(x - 4 * size, m), (x - 1.5 * size, m + d), (x + 1.5 * size, m + d), (x + 4 * size, m)], line)


def sparks(c: Canvas, x: float, y: float, since: float, *, n: int = 12, reach: float = 40, colour: str = "#ffe98a", life: float = 0.45, seed: int = 1, gravity: float = 60) -> None:
    """Loose pixels thrown by a hit."""
    if not 0 <= since < life:
        return
    r = np.random.default_rng(seed)
    a, v = r.uniform(0, math.tau, n), r.uniform(0.35, 1, n)
    u = 1 - (1 - since / life) ** 2
    for k, q in zip(a, v, strict=True):
        s = 2 if q > 0.7 and since < life * 0.6 else 1
        if q > since / life * 0.9:
            c.rect(x + math.cos(k) * q * reach * u, y + math.sin(k) * q * reach * u + gravity * since**2, s, s, colour if since > 0.05 else "#ffffff")


def wave(c: Canvas, x: float, y: float, since: float, *, reach: float = 90, colour: str = "#fff2b0", life: float = 0.5, squash: float = 1.0) -> None:
    """The ring that leaves from a hit."""
    if 0 <= since < life:
        u = since / life
        c.circle(x, y, 4 + reach * (1 - (1 - u) ** 2.2), colour, alpha=1 - u**2, width=2 if u < 0.25 else 1, squash=squash)


__all__ = ["Theme", "badge", "balloon", "chips", "counter", "face", "gauge", "label", "levels", "plate", "shout", "sparks", "wave", "write"]
