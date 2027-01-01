"""Living Lyrics (Letra Viva): words that are sung with their body, on the beat of a song, and the pictures that go with them.

    from vectorframes.lyric import doodles, flash, hours, split, word
    wall  = word("life", "VIVA", 0.4, w=980, h=900, shape="wedge", fill="#1effc8", beats=[0.8, 1.2])      # fills its box, whatever its letters
    line  = word("sing", [(0.1, "es"), (0.3, "pe"), (0.5, "ra")], y=420, w=None, h=90, lit="#ffee22")      # syllables on the voice; the last one in colour
    over  = Blend("x", [word("no", "NO", 1.0, by="slab")], "difference")                                 # it turns over the colours of what is under it

`word` bends the real outlines of the letters between two edges that move, so that a word is a shape and not a caption. Seconds come from `python -m vectorframes song song.mp3`.
Learnt from a lyric video that the user sent (docs/research/LYRICS.md): none of its pictures, words or sounds is here.
"""

from __future__ import annotations

import functools
import math
import random
import unicodedata
from collections.abc import Callable, Sequence
from typing import Any

from vectorframes.animation import Anim, Fn, Key
from vectorframes.colour import colours
from vectorframes.elements import Element, Ellipse, Group, Outline, Path, Rect
from vectorframes.kinetic import H, Hit, W, heard
from vectorframes.outline import pieces, text_path
from vectorframes.pathmath import bounds, transform, write
from vectorframes.shaders import Shader, flat, retimed

TAU = math.tau


def _ring(s: float, calm: float = 8.0, hz: float = 3.2) -> float:
    """1 at the blow, and then a trembling that dies."""
    return math.exp(-calm * s) * math.cos(TAU * hz * s) if s >= 0 else 0.0


def _window(a: float, b: float | None) -> Any:
    ks = [Key(0, 1.0)] if a <= 0 else [Key(0, 0), Key(a - 0.002, 0, "hold"), Key(a - 0.001, 1, "hold")]
    return Anim(ks + ([Key(b - 0.002, 1, "hold"), Key(b - 0.001, 0, "hold")] if b is not None else []))


# ----------------------------------------------------------------------------- the word
# where the upper and the lower edge of a word are at u (0 left, 1 right), in heights of the word: 0 top, 1 bottom
SHAPES: dict[str, Callable[[float, float], tuple[float, float]]] = {
    "flat": lambda u, t: (0.0, 1.0),
    "wedge": lambda u, t: (0.26 * (1 - u), 1 - 0.1 * (1 - u)),                                       # it comes towards us on the right
    "wedge_left": lambda u, t: (0.26 * u, 1 - 0.1 * u),
    "belly": lambda u, t: (0.24 * (2 * u - 1) ** 2, 1 - 0.14 * (2 * u - 1) ** 2),                    # tall in the middle
    "waist": lambda u, t: (0.24 - 0.24 * (2 * u - 1) ** 2, 0.84 + 0.16 * (2 * u - 1) ** 2),          # tall at the ends: it frames who stands in the middle
    "arch": lambda u, t: (0.3 * (2 * u - 1) ** 2, 0.72 + 0.28 * (2 * u - 1) ** 2),
    "flag": lambda u, t: (0.1 + 0.1 * math.sin(TAU * (u - 0.45 * t)), 0.9 + 0.1 * math.sin(TAU * (u - 0.45 * t) + 0.5)),
    "stairs": lambda u, t: (0.24 * (1 - u), 0.76 + 0.24 * (1 - u)),
}
ARRIVALS = ("over", "slab", "burst", "rise", "drop", "cut")


@functools.lru_cache(maxsize=512)
def _glyph(ch: str, top: float, low: float, weight: int, family: str, curved: bool) -> tuple[tuple, float]:
    """The outline of a letter in a square of side 1, and how wide it is for its height."""
    d = text_path(ch, 100, weight, family)
    x0, y0, x1, y1 = bounds(d)
    if ch.isupper() and (bare := unicodedata.normalize("NFD", ch)[0]) != ch:                         # É is as tall as E, with its accent over the edge
        _, y0, _, y1 = bounds(text_path(bare, 100, weight, family))
    y0, y1 = (y0, y1) if ch.isupper() or ch.isdigit() or ch in "!¡?¿&" else (top, low)               # capitals fill the height; a comma stays a comma
    d = transform(d, (1 / (x1 - x0), 0, 0, 1 / (y1 - y0), -x0 / (x1 - x0), -y0 / (y1 - y0)), 5)
    return pieces(d, 0.2, straight=not curved), (x1 - x0) / (y1 - y0)


def word(id: str, text: str | Sequence[tuple[float, str]], at: float = 0.0, *, x: float = W / 2, y: float = 800, w: float | None = 960, h: float = 400, shape: str = "flat", by: str = "over",
         fill: Any = "#ffffff", lit: str | None = None, gap: float = 0.05, wide: float = 1.0, even: float = 0.5, rough: float = 0.0, boil: float = 0.0, sway: float = 1.0, beats: Sequence[float] = (), kick: float = 1.0,
         leave: float | None = None, stroke: str | None = None, stroke_width: float = 0.0, sound: str | None = "thump", weight: int = 900, family: str = "Inter", seed: int = 1) -> Group:
    """A word as one body of letters that fill a box of `w` x `h` with its middle in (x, y), bent between the two edges of `shape`.

    text: a word, or its syllables with their seconds, [(1.2, "ES"), (1.4, "TO")]: each one pushes the others to make room. A space is a space, and a syllable can have several words.
    w=None: the letters keep their own proportions (multiplied by `wide`) and the line grows from its middle: for lines that are read. lit: colour of the syllable that is being sung.
    by: "over" (too large, and it shrinks: a blow), "slab" (a thin sheet from the left that opens), "burst" (from the middle), "rise", "drop", "cut" (it is there).
    shape: a name of SHAPES. even: 0 the letters keep their widths, 1 all alike. rough: cut with scissors, 0 to 0.1. boil: new cuts per second (6 to 8: drawn by hand).
    beats: seconds of the scene at which it jumps, `kick` how much. sway: how much its edges breathe; 0 to be read calmly. leave: when it is crushed and goes.
    Two words one on the other: put the second in `Blend(..., "difference")`. Behind a person, put it before them in the scene: the gap they cover is understood."""
    if shape not in SHAPES:
        raise ValueError(f"shape={shape!r}: use {', '.join(SHAPES)}")
    if by not in ARRIVALS:
        raise ValueError(f"by={by!r}: use {', '.join(ARRIVALS)}")
    parts = [(at, text)] if isinstance(text, str) else [(float(a), s) for a, s in text]
    if not any(s.strip() for _, s in parts):
        raise ValueError("a word needs letters")
    if [a for a, _ in parts] != sorted(a for a, _ in parts):
        raise ValueError("the syllables go in the order in which they are heard")
    at = parts[0][0]
    whole = "".join(s for _, s in parts)
    _, top, _, low = bounds(text_path(whole.replace(" ", "") + "H", 100, weight, family))
    _, cap0, _, cap1 = bounds(text_path("H", 100, weight, family))
    plain = shape == "flat" and not rough
    chars = [(k, c) for k, (_, s) in enumerate(parts) for c in s]
    glyphs = [None if c.isspace() else _glyph(c, top, low, weight, family, not plain) for _, c in chars]
    tall_line = h * (low - top) / (cap1 - cap0) if w is None else h                                   # with w=None, h is the height of a capital
    natural = [0.24 if g is None else (_side(c, top, low, weight, family) if w is None else g[1]) for (_, c), g in zip(chars, glyphs, strict=True)]
    mean = sum(natural) / len(natural)
    own = [n * wide if w is None else n ** (1 - even) * mean ** even for n in natural]
    edge, late = SHAPES[shape], 0.014

    def grown(k: int, t: float) -> float:
        """How much room a syllable takes: none before it is heard, a bit too much when it arrives."""
        if k == 0:
            return 1.0
        s = t - parts[k][0] + 1e-3
        return 0.0 if s < 0 else 1 - math.exp(-38 * s) + 0.22 * math.sin(min(1.0, s / 0.22) * math.pi) if s < 0.22 else 1.0

    def blow(s: float) -> tuple[float, float, float, float]:
        """Scale in x, in y and displacement in sizes of the word, s seconds after it arrives."""
        r = _ring(s)
        if by == "over":
            return 1 + 0.34 * r, 1 + 0.5 * _ring(s, 9, 2.7), 0.0, 0.0
        if by == "slab":
            return 1 + 0.5 * math.exp(-26 * s), max(0.05, 1 - 0.94 * math.exp(-(s / 0.05) ** 2) + 0.2 * math.exp(-9 * s) * math.sin(TAU * 3 * s)), -0.32 * math.exp(-17 * s), 0.0
        if by == "burst":
            g = 1 - 0.85 * math.exp(-(s / 0.045) ** 2) + 0.3 * math.exp(-8 * s) * math.sin(TAU * 3.2 * s)
            return g, g, 0.0, 0.0
        if by in ("rise", "drop"):
            far = (1 - min(1.0, s / 0.13)) ** 2
            v = s - 0.13
            hit = -0.34 * math.exp(-8 * v) * math.cos(TAU * 3.2 * v) * min(1.0, v / 0.03) if v > 0 else 0.35 * far
            return 1 - 0.4 * hit, 1 + hit, 0.0, (1.7 if by == "rise" else -2.4) * far
        return 1.0, 1.0, 0.0, 0.0

    def corner(i: int, c: int, t: float) -> float:
        k = math.floor(t * boil + 1e-6) % 5 if boil else 0
        return random.Random(f"{id}{seed}{i}{c}{k}").uniform(-1, 1) * rough

    def outline(part: int, t: float) -> str:
        s = t - at + 1e-3
        if s < 0 or (leave is not None and t > leave + 0.13) or t < parts[part][0] - 1e-3:
            return "M0 0"
        sx, _, dx, _ = blow(s)
        pulse = lambda v: sum(0.15 * kick * math.exp(-8 * (v - b)) * math.cos(TAU * 3 * (v - b)) for b in beats if 0 <= v - b < 0.8)
        sx *= 1 - 0.45 * pulse(t)
        flatten = min(1.0, max(0.0, (t - leave) / 0.11)) ** 2 if leave is not None else 0.0
        room = [o * grown(k, t) for (k, _), o in zip(chars, own, strict=True)]
        space = gap * mean * (1.0 if w is not None else wide)
        total = sum(room) + space * sum(1 for r in room if r > 0.01)
        line = w if w is not None else total * tall_line
        unit, left, segs = line / max(1e-6, total), -line / 2, []
        a1, a2, a3, a4 = (0.022 * sway * math.sin(TAU * f * t + p) for f, p in ((0.31, seed), (0.37, 2 + seed), (0.29, 4), (0.41, 1 + 2 * seed)))
        for i, ((k, _), g, r) in enumerate(zip(chars, glyphs, room, strict=True)):
            cell = r * unit
            if r > 0.01:
                left += space * unit / 2
            if g is not None and k == part and r > 0.01:
                mine = max(0.0, s - late * i)
                _, sy, _, dy = blow(mine)
                sy = max(0.03, (sy + pulse(t - late * i)) * (1 - 0.96 * flatten))
                c = [corner(i, q, t) for q in range(8)]

                def bent(p: tuple[float, float], x0: float = left, cell: float = cell, sy: float = sy, dy: float = dy, c: list[float] = c) -> tuple[float, float]:
                    a, b = p
                    px = x0 + a * cell
                    u = min(1.0, max(0.0, px / line + 0.5))
                    e0, e1 = edge(u, t)
                    e0, e1 = e0 + a1 * (1 - u) + a2 * u, e1 + a3 * (1 - u) + a4 * u
                    q = ((1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b)
                    jx, jy = sum(m * n for m, n in zip(q, c[:4], strict=True)), sum(m * n for m, n in zip(q, c[4:], strict=True))
                    v = e0 + (e1 - e0) * b + jy - 0.5
                    return (px + jx * tall_line * 0.6) * sx * (1 + 0.25 * flatten) + dx * line, v * tall_line * sy + dy * tall_line

                segs += [(cmd, tuple(bent(p) for p in ps)) for cmd, ps in g[0]]
            left += cell + (space * unit / 2 if r > 0.01 else 0)
        return write(segs, 1) if segs else "M0 0"

    g = Group(id, x=x, y=y)
    for k, (a, s) in enumerate(parts):
        if not s.strip():
            continue
        paint = fill[k % len(fill)] if isinstance(fill, (list, tuple)) else fill
        if lit and k + 1 < len(parts):
            paint = colours((0, lit), (parts[k + 1][0] - 0.001, lit, "hold"), (parts[k + 1][0], paint, "hold"))
        elif lit:
            paint = colours((0, lit), (a + 0.449, lit, "hold"), (a + 0.45, paint, "hold"))
        g.add(Path(f"{id}_{k}", d=Outline(functools.partial(outline, k)), fill=paint, stroke=stroke, stroke_width=stroke_width, opacity=_window(a, None if leave is None else leave + 0.13)))
    g.beaten = list(beats)
    if sound:
        loud = 1.0 if h > 250 else 0.5
        heard(g, Hit(at + (0.13 if by in ("rise", "drop") else 0.0), sound, x, loud), *(Hit(a, "tick", x, 0.6) for a, s in parts[1:] if s.strip()))
    return g


def _side(c: str, top: float, low: float, weight: int, family: str) -> float:
    x0, _, x1, _ = bounds(text_path(c, 100, weight, family))
    return (x1 - x0) / (low - top)


# ----------------------------------------------------------------------------- what goes with it
def flash(id: str, at: float, subjects: Sequence[Element], colors: Sequence[tuple[str, str]] = (("#ffee00", "#ff1f3d"), ("#0a0a12", "#ff1f3d")), *, step: float = 0.084, x: float = W / 2, y: float = H / 2, w: float = W, h: float = H, lines: bool = True) -> Group:
    """The drawn blow of comics and anime: for two frames and a half each, everybody is a flat shape on a flat colour, and then the scene goes on. At the instant of THE strike, once or twice in a video.
    subjects: the same elements that are in the scene. colors: (background, shapes), three at most: more is a danger for people with epilepsy."""
    if not 1 <= len(colors) <= 3:
        raise ValueError("flash takes from one to three pairs of colours: more flashes in a second can harm people with epilepsy")
    g, rng = Group(id, clip=Rect(f"{id}c", x=x, y=y, w=w, h=h)), random.Random(id)
    for k, (paper, ink) in enumerate(colors):
        a = at + k * step
        page = Group(f"{id}{k}", opacity=_window(a, a + step), children=[Rect(f"{id}{k}b", x=x, y=y, w=w, h=h, fill=paper)])
        if lines:
            d = ""
            for _ in range(26):
                q, r0, r1, wide = rng.uniform(0, TAU), rng.uniform(0.24, 0.5) * max(w, h), max(w, h), rng.uniform(0.008, 0.03)
                d += f"M{x + r0 * math.cos(q):.0f} {y + r0 * math.sin(q):.0f}L{x + r1 * math.cos(q - wide):.0f} {y + r1 * math.sin(q - wide):.0f}L{x + r1 * math.cos(q + wide):.0f} {y + r1 * math.sin(q + wide):.0f}Z"
            page.add(Path(f"{id}{k}l", d=d, fill=ink))
        page.add(Shader(f"{id}{k}s", [_mute(retimed(e, lambda t: t, f"_{id}{k}")) for e in subjects], flat(ink)))
        g.add(page)
    return heard(g, Hit(at, "slam", x))


def _mute(e: Element) -> Element:
    for q in e.iter():
        q.sounds, q.struck, q.beaten = [], [], []
    return e


def split(id: str, left: Sequence[Element], right: Sequence[Element], at: Any = W / 2, *, line: str | None = None) -> Group:
    """The frame in two worlds: the same person as they are, and as they feel. at: where the border is, and it can move. For the second world, `retimed(ana, lambda t: t, "_b")` inside `Shader(..., flat("#a8ff3e"))`."""
    now = at if isinstance(at, Anim) else Fn(lambda t: float(at))
    move, back = Fn(lambda t: now.value(t)), Fn(lambda t: -now.value(t))       # the window goes with the border, and what is seen through it stays
    half = lambda k, side, what: Group(f"{id}{k}", x=move, clip=Rect(f"{id}{k}c", x=side * 2000, y=H / 2, w=4000, h=H + 80), children=[Group(f"{id}{k}i", x=back, children=list(what))])
    g = Group(id, children=[half("a", -1, left), half("b", 1, right)])
    if line:
        g.add(Rect(f"{id}l", x=now, y=H / 2, w=7, h=H + 80, fill=line))
    return g


_SCRIBBLES = ("M-50 8C-50 -40 46 -58 50 -4C54 46 -40 60 -52 14", "M-44 44L-6 -52L36 46L-54 -12L54 -18L-40 42", "M0 -58C4 -16 12 -8 52 0C12 8 4 18 0 60C-6 16 -14 8 -54 2C-12 -6 -4 -18 2 -56",
              "M-6 -70L4 70M10 -66L-4 60", "M-8 -4C4 -20 24 0 8 16C-14 36 -46 8 -30 -22C-10 -58 50 -44 52 4", "M6 -60L-26 6L10 0L-10 62M12 -56L-20 8", "M-60 20L-36 -20L-12 20L12 -20L36 20L60 -18")


def doodles(id: str, n: int = 9, colors: Sequence[str] = ("#ff7be9", "#7ad1ff", "#fff1a8"), *, x: float = 0, y: float = 0, w: float = W, h: float = H, size: float = 90, fps: float = 4, width: float = 6, hole: float = 0.28, seed: int = 1) -> Group:
    """Scribbles that somebody draws anew `fps` times a second around the subject: stars, circles, spirals. hole: share of the middle that they leave free."""
    g = Group(id, x=x, y=y)
    spots = []
    rng = random.Random(seed)
    while len(spots) < n:
        u, v = rng.uniform(0.05, 0.95), rng.uniform(0.05, 0.95)
        if (abs(u - 0.5) > hole or abs(v - 0.5) > hole) and (len(spots) > 60 or all(math.hypot((u - a) * w, (v - b) * h) > size * 1.5 for a, b in spots[-8:])) or rng.random() < 0.01:
            spots.append((u, v))

    def draw(i: int, t: float) -> str:
        k = math.floor(t * fps + i * 0.37)
        r = random.Random(f"{seed}{i}{k % 24}")
        a, s = math.radians(r.uniform(-40, 40)), size / 100 * r.uniform(0.7, 1.25)
        d = _SCRIBBLES[(i + k // 3) % len(_SCRIBBLES)]
        return transform(d, (s * math.cos(a), s * math.sin(a), -s * math.sin(a), s * math.cos(a), r.uniform(-14, 14), r.uniform(-14, 14)), 1)

    for i, (u, v) in enumerate(spots):
        g.add(Path(f"{id}{i}", d=Outline(functools.partial(draw, i)), x=u * w, y=v * h, fill=None, stroke=colors[i % len(colors)], stroke_width=width, opacity=0.85))
    return g


HOURS: dict[str, dict[str, Any]] = {
    "dawn": {"sky": ("#ffb199", "#ffd9a0"), "cloud": ("#fff0e0", "#ff9f9a"), "far": "#7f8fd0", "near": ("#58c08a", "#3a9a78"), "sun": ("#fff6c8", 250, 0.60)},
    "day": {"sky": ("#2f8fe0", "#8fd8ff"), "cloud": ("#ffffff", "#bfe6ff"), "far": "#2f7f8a", "near": ("#3fe07a", "#27b066"), "sun": None},
    "dusk": {"sky": ("#a05cf0", "#ff9ae6"), "cloud": ("#7a5ce0", "#ff8fd0"), "far": "#4a3f8f", "near": ("#2f8f92", "#256f80"), "sun": ("#fff4ff", 250, 0.52)},
    "night": {"sky": ("#1c1766", "#3f6fd8"), "cloud": None, "far": "#1f3a66", "near": ("#1f5a68", "#17465a"), "sun": ("#dfe6ff", 140, 0.16)},
}


def hours(id: str, when: Sequence[tuple[float, str]], *, y: float = 0, h: float = H, ground: float = 0.72, seed: int = 1) -> Group:
    """A drawn hill under a wide sky whose hour jumps on the beat: hours("sky", [(0, "day"), (1.2, "dusk"), (2.1, "night")]). Somebody waits and time goes by. From `y`, `h` tall; who stands on it has the feet near y + h * (ground + 0.1)."""
    g, rng = Group(id, clip=Rect(f"{id}c", x=W / 2, y=y + h / 2, w=W, h=h)), random.Random(seed)
    edge = y + h * ground

    def grass(t: float, base: float, tall: float, seed: int, step: int = 46) -> str:
        """A hill of pointed leaves that the wind leans."""
        out = [f"M-60 {y + h + 20:.0f}"]
        for i, px in enumerate(range(-60, W + 100, step)):
            top = base + 44 * math.sin(px / W * 3.1 + seed)
            wind = 10 * math.sin(TAU * (0.5 * t) + px / 160)
            out.append(f"L{px} {top:.1f}L{px + step * 0.45 + wind:.1f} {top - tall * (0.6 + 0.4 * ((i * 7 + seed) % 5) / 4):.1f}")
        return "".join(out) + f"L{W + 100} {y + h + 20:.0f}Z"

    for k, (a, name) in enumerate(when):
        if name not in HOURS:
            raise ValueError(f"an hour is one of {', '.join(HOURS)}, not {name!r}")
        c, tag, end = HOURS[name], f"{id}{k}", when[k + 1][0] if k + 1 < len(when) else None
        page = Group(tag, opacity=_window(a, end), children=[Rect(f"{tag}s", x=W / 2, y=y + h / 2, w=W, h=h, fill=c["sky"][0])])
        for j in range(3):
            page.add(Rect(f"{tag}g{j}", x=W / 2, y=edge + 40, w=W, h=2 * h * ground * (0.72 - 0.22 * j), fill=c["sky"][1], opacity=0.3))
        if name == "night":
            page.add(Path(f"{tag}w", d=f"M-60 {edge - 0.16 * h:.0f}C250 {edge - 0.3 * h:.0f} 560 {edge - 0.32 * h:.0f} 1140 {edge - 0.62 * h:.0f}L1140 {edge - 0.36 * h:.0f}C700 {edge - 0.16 * h:.0f} 420 {edge - 0.2 * h:.0f} -60 {edge:.0f}Z", fill="#8fc8ff", opacity=0.45))
            for j in range(26):
                sx, sy, big = rng.uniform(20, W - 20), y + rng.uniform(0.03, 0.8) * h * ground, rng.choice((5, 6, 8, 20))
                star = f"M0 {-big * 1.6}L{big * .3} {-big * .3}L{big * 1.3} 0L{big * .3} {big * .3}L0 {big * 1.6}L{-big * .3} {big * .3}L{-big * 1.3} 0L{-big * .3} {-big * .3}Z"
                page.add(Path(f"{tag}t{j}", d=star, x=sx, y=sy, fill="#fff6b0", scale_x=Fn(lambda t, p=j: 0.8 + 0.35 * math.sin(7 * t + p * 1.7)), scale_y=Fn(lambda t, p=j: 0.8 + 0.35 * math.sin(7 * t + p * 1.7))))
        if c["sun"]:
            color, r, v = c["sun"]
            page.add(Ellipse(f"{tag}h", x=W * (0.5 if name != "night" else 0.24), y=y + h * v, rx=r * 0.8, fill=color, opacity=0.25), Ellipse(f"{tag}o", x=W * (0.5 if name != "night" else 0.24), y=y + h * v, rx=r * 0.5, fill=color))
        if c["cloud"]:
            for j, (cx, cy, s) in enumerate(((190, 0.16, 1.25), (880, 0.36, 1.7), (560, 0.07, 0.8))):
                puff = "M-150 40C-196 40 -196 -14 -146 -18C-150 -66 -76 -84 -52 -48C-30 -106 62 -100 66 -40C112 -70 160 -34 142 0C186 8 178 40 144 40Z"
                drift = Fn(lambda t, j=j, a=a: (26 + 16 * j) * (t - a) * (1 if j % 2 else -1))
                page.add(Group(f"{tag}c{j}", x=cx, y=y + h * cy + 60, children=[Path(f"{tag}c{j}p", d=puff, x=drift, scale_x=s, scale_y=s, fill=c["cloud"][0], stroke=c["cloud"][1], stroke_width=12)]))
        page.add(Path(f"{tag}f", d=Outline(lambda t: grass(t, edge - 30, 46, 2)), fill=c["far"]), Path(f"{tag}n", d=Outline(lambda t: grass(t + 0.4, edge + 20, 30, 4, 62)), fill=c["near"][0]), Path(f"{tag}m", d=Outline(lambda t: grass(t + 0.9, edge + 0.19 * h, 90, 6, 84)), fill=c["near"][1]))
        g.add(page)
        if k:
            heard(g, Hit(a, "clack", W / 2, 0.7))
    return g


# ----------------------------------------------------------------------------- the film to begin from
class Cuts:
    """The seconds of a song, seen from each scene. cuts: where the scenes begin, and the end. `c.long(k)` lasts scene k, `c.on(k)` are its beats and `c.at(k, 12.4)` a second of the song, in its own seconds."""

    def __init__(self, cuts: Sequence[float], beats: Sequence[float]) -> None:
        self.cuts, self.beats = [round(round(t * 30) / 30, 5) for t in cuts], list(beats)

    @classmethod
    def on_clock(cls, clock: Any, beats: Sequence[float]) -> Cuts:
        """The same for a song composed here: `beats` are those where each scene begins, and the last. Cuts.on_clock(Clock(1800 / 14, 8), [0, 4, 12, 32])."""
        return cls([clock.at(b) for b in beats], [clock.at(b) for b in range(clock.beats)])

    def __len__(self) -> int:
        return len(self.cuts) - 1

    def long(self, k: int) -> float:
        return round(self.cuts[k + 1] - self.cuts[k], 5)

    def on(self, k: int) -> list[float]:
        return [round(b - self.cuts[k], 3) for b in self.beats if self.cuts[k] - 0.02 <= b < self.cuts[k + 1] - 0.1]

    def at(self, k: int, t: float) -> float:
        return t - self.cuts[k]


FILM = '''"""A film on a song. Skill: vf-lyrics. Change WORDS, then each scene for one of its own: the loop is only so that it moves from the first minute.

    python -m vectorframes preview {film} --count 32
    python -m vectorframes dissect {film}                       # where nothing strikes, before rendering
    python -m vectorframes song {song} --over {film} --level 0.85 -o {mix}   # the song and every strike; this file finds it
    python -m vectorframes render {film} --parts -o film.mp4
"""

from pathlib import Path

from vectorframes import Composition, Scene
from vectorframes.composition import Audio
from vectorframes.kinetic import backdrop, handheld, join
from vectorframes.lyric import Cuts, word

CUTS = {cuts}      # each one on a strong accent of the song, and the end
BEATS = {beats}
c = Cuts(CUTS, BEATS)
WORDS = {words}      # one for each scene: words of your own. Or [(second, "SYL"), (second, "LABLE")], in seconds of the scene: c.at(k, 12.4)
LOOKS = [("#f0123c", "#1effc8", "waist", "over", "burst"), ("#fbfbfd", "#08080f", "flat", "slab", "dots"), ("#1200ff", "#d8ff00", "wedge", "burst", "stripes"),
         ("#07060e", "#14ff8c", "belly", "rise", "squares"), ("#ffee22", "#ff1266", "arch", "drop", "waves")]      # background, letters, shape, by, backdrop

scenes = []
for k in range(len(c)):
    ground, ink, shape, by, behind = LOOKS[k % len(LOOKS)]
    on = c.on(k)
    s = Scene(f"s{{k}}", c.long(k), ground, [backdrop(f"b{{k}}", behind, color=ink, opacity=0.25), word(f"w{{k}}", WORDS[k], 0.0, y=800, w=880, h=700, shape=shape, by=by, fill=ink, beats=[t for t in on if t > 0.2])])
    scenes.append(handheld(s, kicks=on))
composition = Composition(scenes=join(scenes, "cut"), shutter=0.5)
if (mix := Path(__file__).with_name("mix.m4a")).is_file():
    composition.audio = Audio(str(mix))
'''


def scaffold(song: Any, out: str) -> str:
    """Write the first version of a film for a song that `rhythm.beats` has read: a cut on its strong accents, every 1 to 3 seconds."""
    from pathlib import Path as File

    f = File(out)
    if f.exists():
        raise FileExistsError(f"{f} exists already: choose another name, or delete it to begin again")
    cuts, end = [0.0], int(song.duration * 30) / 30
    while end - cuts[-1] > 3:
        near = [(s + 0.15 * (kind == "both"), t) for t, s, kind in song.accents if cuts[-1] + 1 <= t <= min(cuts[-1] + 3, end - 1)]
        cuts.append(round(max(near)[1] if near else cuts[-1] + 2, 2))
    cuts.append(round(end, 4))
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(FILM.format(film=f, mix=f.with_name("mix.m4a"), song=song.path, cuts=cuts, beats=song.beats, words=[["UNO", "DOS", "TRES", "CUATRO", "CINCO", "SEIS", "SIETE", "OCHO"][k % 8] for k in range(len(cuts) - 1)]), encoding="utf-8")
    return str(f)


__all__ = ["ARRIVALS", "HOURS", "SHAPES", "Cuts", "doodles", "flash", "hours", "scaffold", "split", "word"]
