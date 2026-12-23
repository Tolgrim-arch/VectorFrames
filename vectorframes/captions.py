"""Kinetic captions: word-by-word subtitles with personality, driven by word timings + the script.

Pipeline:  words (align.py) -> emphasis (keywords, brand names, numbers, sentence ends, questions)
           -> pages (1-3 words, break on pauses, hero words alone) -> vector elements in global time.

Every word lands slightly *before* it is spoken (`lead`), the way motion designers cut captions, and
its colored "active" layer follows the voice like karaoke.
"""

from __future__ import annotations

import functools
import re
import shutil
import subprocess
from dataclasses import dataclass, field, replace

from vectorframes.align import Word
from vectorframes.animation import Anim, Key, keys, wiggle
from vectorframes.elements import Element, Group, Rect, Text
from vectorframes.text import normalize

STOPWORDS = frozenset({"a", "al", "ante", "bajo", "con", "contra", "de", "del", "desde", "el", "en", "entre", "hacia", "hasta", "la", "las", "le", "lo", "los", "mas", "me", "mi", "mis", "no", "nos", "o", "para", "pero", "por", "que", "se", "si", "sin", "sobre", "su", "sus", "te", "tu", "tus", "un", "una", "uno", "unos", "unas", "y", "ya", "es", "son", "eso", "esto", "este", "esta", "the", "of", "and", "to", "in", "on", "for", "with", "your", "you", "is", "it", "as", "at", "by", "an", "or", "be"})


# ----------------------------------------------------------------------------- text measuring
_FC_WEIGHT = {100: 0, 200: 40, 300: 50, 400: 80, 500: 100, 600: 180, 700: 200, 800: 205, 900: 210}


@functools.lru_cache(maxsize=64)
def _font_path(family: str, weight: int) -> str | None:
    if not shutil.which("fc-match"):
        return None
    fams = ",".join(part.strip().strip("'\"") for part in family.split(",") if part.strip().strip("'\""))
    if not fams:
        return None
    nearest = min(_FC_WEIGHT, key=lambda w: abs(w - weight))
    try:
        out = subprocess.run(["fc-match", "-f", "%{file}", f"{fams}:weight={_FC_WEIGHT[nearest]}"],
                             capture_output=True, text=True, timeout=5, check=False)
        return out.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


@functools.lru_cache(maxsize=4096)
def measure(text: str, size: float, weight: int = 800, family: str = "Inter") -> float:
    """Advance width in px. Uses Pillow + the installed font when available, else an Inter-like estimate."""
    path = _font_path(family, weight)
    if path:
        try:
            from PIL import ImageFont

            return float(ImageFont.truetype(path, 200).getlength(text)) * size / 200
        except (ImportError, OSError):
            path = None  # fall back to the estimate
    w = 0.0
    for c in text:
        if c in "il.,:;!'|Iíj":
            w += 0.30
        elif c in "mwMW":
            w += 0.90
        elif c.isupper() or c.isdigit():
            w += 0.70
        elif c == " ":
            w += 0.28
        else:
            w += 0.58
    return w * size * (1.0 + (weight - 400) / 2000)


# ----------------------------------------------------------------------------- meaning
def emphasis(words: list[Word], keywords: list[str] | None = None) -> list[bool]:
    """Which words carry the message: explicit keywords, brand-like tokens, numbers, sentence-final content words."""
    keys_n = {normalize(k) for kw in (keywords or []) for k in kw.split()}
    out = []
    for i, w in enumerate(words):
        n = normalize(w.text)
        if n in STOPWORDS or len(n) <= 2 and not any(c.isdigit() for c in n):
            out.append(n in keys_n and n != "")
            continue
        brand = bool(re.search(r"[a-z][A-Z]|[A-Z]{2,}", w.text)) or (w.text[:1].isupper() and i > 0 and words[i - 1].sentence == w.sentence)
        out.append(n in keys_n or brand or any(c.isdigit() for c in w.text) or (w.pause_after >= 1.0 and len(n) >= 5))
    return out


def pages(words: list[Word], emph: list[bool], *, max_words: int = 3, max_chars: int = 18) -> list[list[int]]:
    """Group word indices into on-screen pages."""
    out: list[list[int]] = []
    cur: list[int] = []

    def flush() -> None:
        nonlocal cur
        if cur:
            out.append(cur)
            cur = []

    for i, w in enumerate(words):
        chars = sum(len(words[j].text) + 1 for j in cur) + len(w.text)
        gap = i > 0 and w.start - words[i - 1].end > 0.35
        if cur and (len(cur) >= max_words or chars > max_chars or gap or (emph[i] and len(w.text) >= 7)):
            flush()
        cur.append(i)
        if w.pause_after > 0 or (emph[i] and len(w.text) >= 7):
            flush()
    flush()
    return out


# ----------------------------------------------------------------------------- styles
@dataclass
class CaptionStyle:
    family: str = "Inter, 'Helvetica Neue', Arial, sans-serif"
    weight: int = 900
    size: float = 104
    hero_size: float = 150
    color: str = "#ffffff"
    active: str = "#ffe14d"
    hero_colors: tuple[str, ...] = ("#ff4d6d", "#3ccfa5", "#5b6cff", "#ffb000")
    hero_text: str = "#ffffff"
    plate: str | None = "#000000"     # pill behind normal pages (None = no plate)
    plate_opacity: float = 0.55
    uppercase: bool = True
    y: float = 1330                   # page center (inside TikTok/Reels safe area)
    max_width: float = 900
    lead: float = 0.06                # seconds a word appears before it is spoken
    pop: str = "punch"
    tilt: float = 3.0                 # hero rotation (deg)
    karaoke: bool = True
    enter: float = 0.4                # scale each word starts from (1 = no pop)


PRESETS: dict[str, CaptionStyle] = {
    "bold_pop": CaptionStyle(),
    "clean": CaptionStyle(weight=700, size=76, hero_size=76, plate=None, active="#ffffff", hero_colors=(), uppercase=False, tilt=0.0, pop="snappy",
                          karaoke=False, enter=1.0),
    "neon": CaptionStyle(family="'JetBrains Mono', monospace", weight=800, size=84, hero_size=120, active="#39ff88",
                         hero_colors=("#00e5ff", "#39ff88", "#ff2bd6"), hero_text="#0b0f14", plate="#0b0f14", plate_opacity=0.8,
                         tilt=0.0, pop="snappy"),
}


@dataclass
class Captions:
    words: list[Word]
    style: CaptionStyle = field(default_factory=CaptionStyle)
    keywords: list[str] = field(default_factory=list)
    id_prefix: str = "cap"
    max_words: int = 3

    def plan(self) -> tuple[list[bool], list[list[int]]]:
        emph = emphasis(self.words, self.keywords)
        return emph, pages(self.words, emph, max_words=self.max_words)

    def elements(self, *, until: float | None = None) -> list[Element]:
        st, words = self.style, self.words
        emph, pgs = self.plan()
        out: list[Element] = []
        hero_n = 0
        for pi, idx in enumerate(pgs):
            t_in = max(0.0, words[idx[0]].start - st.lead)
            nxt = words[pgs[pi + 1][0]].start - st.lead if pi + 1 < len(pgs) else (until or words[idx[-1]].end + 0.6)
            t_out = min(nxt, words[idx[-1]].end + 1.2)
            hero = bool(st.hero_colors) and len(idx) == 1 and emph[idx[0]]
            pid = f"{self.id_prefix}{pi}"
            vis = Anim([Key(0, 0), Key(t_in, 0, "hold"), Key(t_in + 0.001, 1, "hold"), Key(t_out, 1, "hold"), Key(t_out + 0.001, 0, "hold")])
            g = Group(pid, x=540, y=st.y, opacity=vis)
            if hero:
                out.append(self._hero(g, words[idx[0]], t_in, hero_n))
                hero_n += 1
            else:
                out.append(self._line(g, idx, emph, t_in))
        return out

    # -- page builders --------------------------------------------------------
    def _txt(self, w: Word) -> str:
        return w.text.upper() if self.style.uppercase else w.text

    def _line(self, g: Group, idx: list[int], emph: list[bool], t_in: float) -> Group:
        st = self.style
        texts = [self._txt(self.words[i]) for i in idx]
        size = st.size
        space = max(measure(" ", size, st.weight, st.family), size * 0.28)
        widths = [measure(t, size, st.weight, st.family) for t in texts]
        total = sum(widths) + space * (len(texts) - 1)
        if total > st.max_width:  # auto-fit
            k = st.max_width / total
            size, space, widths, total = size * k, space * k, [w * k for w in widths], st.max_width
        if st.plate:
            pad = size * 0.32
            g.add(Rect(f"{g.id}p", w=total + 2 * pad, h=size * 1.35, r=size * 0.3, fill=st.plate,
                       opacity=st.plate_opacity, scale_x=keys((t_in, 0.85), (t_in + 0.18, 1, "snappy"))))
        x = -total / 2
        for k, (i, t, wd) in enumerate(zip(idx, texts, widths, strict=True)):
            w = self.words[i]
            ts = max(t_in, w.start - st.lead) if st.karaoke or st.enter < 1 else t_in  # a calm style shows the whole page at once
            cx = x + wd / 2
            wid = f"{g.id}w{k}"
            word = Group(wid, x=cx, children=[Text(f"{wid}b", text=t, size=size, weight=st.weight, family=st.family, fill=st.color)])
            if st.enter < 1:
                word.scale(keys((ts, st.enter), (ts + 0.22, 1, st.pop)))
                word.y = keys((ts, size * 0.25), (ts + 0.2, 0, "snappy"))
            word.opacity = Anim([Key(0, 0), Key(ts, 0, "hold"), Key(ts + 0.001, 1, "hold")])
            if st.karaoke or emph[i]:
                end = w.end if st.karaoke and not emph[i] else 1e6
                word.add(Text(f"{wid}a", text=t, size=size, weight=st.weight, family=st.family, fill=st.active,
                              opacity=Anim([Key(0, 0), Key(w.start, 0, "hold"), Key(w.start + 0.001, 1, "hold"),
                                            Key(end, 1, "hold"), Key(end + 0.001, 0, "hold")])))
            g.add(word)
            x += wd + space
        return g

    def _hero(self, g: Group, w: Word, t_in: float, n: int) -> Group:
        st = self.style
        t = self._txt(w)
        size = st.hero_size
        wd = measure(t, size, st.weight, st.family)
        if wd > st.max_width:
            size *= st.max_width / wd
            wd = st.max_width
        color = st.hero_colors[n % len(st.hero_colors)]
        tilt = st.tilt * (1 if n % 2 == 0 else -1)
        block = Rect(f"{g.id}blk", w=wd + size * 0.6, h=size * 1.3, r=size * 0.12, fill=color, rotation=tilt * 0.6,
                     scale_x=keys((t_in, 0), (t_in + 0.2, 1, "snappy")))
        txt = Group(f"{g.id}t", children=[Text(f"{g.id}tx", text=t, size=size, weight=st.weight, family=st.family, fill=st.hero_text)])
        txt.scale(keys((t_in + 0.04, 1.6), (t_in + 0.3, 1, st.pop)))
        txt.opacity = Anim([Key(0, 0), Key(t_in + 0.04, 0, "hold"), Key(t_in + 0.041, 1, "hold")])
        txt.rotation = wiggle(1.5, 1.2, seed=n + 1, base=tilt) if tilt else 0.0
        g.add(block, txt)
        return g


def caption_elements(words: list[Word], style: str | CaptionStyle = "bold_pop", *, keywords: list[str] | None = None,
                     until: float | None = None, **overrides) -> list[Element]:
    st = PRESETS[style] if isinstance(style, str) else style
    if overrides:
        st = replace(st, **overrides)
    return Captions(words, st, keywords or []).elements(until=until)


def find_phrase(words: list[Word], phrase: str, *, after: float = 0.0) -> tuple[float, float]:
    """(start, end) of the first occurrence of `phrase` (normalized match) at or after `after`."""
    target = [normalize(p) for p in phrase.split() if normalize(p)]
    norm = [normalize(w.text) for w in words]
    for i in range(len(words) - len(target) + 1):
        if words[i].start >= after and norm[i:i + len(target)] == target:
            return words[i].start, words[i + len(target) - 1].end
    raise KeyError(phrase)
