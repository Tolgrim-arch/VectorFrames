"""Dynamic text: what the voice says IS the layout of the frame, and nobody writes it, times it or places it.

    CAPTIONS = "dynamic"                                   # in look.py of a project: that is all. `new` already leaves it so
    dynamic_text(composition, words)                       # in a film of one file, after `join`

From the words of the voice come the phrases, their rows, the words in colour, the figure twice as large, the ink that is read over each scene and the second in which each word lands, as a body of rubber (squash, overshoot, and its neighbours give way).
The user chose it for the Shorts of the channel (docs/research/REPORTAGE.md says where it comes from). What may be changed, all of it optional, is in `dynamic`.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from vectorframes.align import Word
from vectorframes.composition import Composition
from vectorframes.elastic import Feel
from vectorframes.elements import Element
from vectorframes.platforms import SAFE, row
from vectorframes.reportage import ENTRANCES, written

LIGHT, DARK = "#f6f2ff", "#17121f"
HIGH, LOW = 470, 640                                                           # the middle of the block: over the picture, or under what a scene writes at the top
LONGEST = 7                                                                    # words that are read at a glance
ACCENTS = {LIGHT: "#ffd23e", DARK: "#e0203a"}
NUMBERS = frozenset("""diez once doce trece catorce quince veinte treinta cuarenta cincuenta sesenta setenta ochenta noventa cien ciento doscientos trescientos quinientos mil millon millones billon billones ten twenty thirty forty fifty hundred thousand million billion""".split())  # noqa: SIM905


def _figure(w: str) -> bool:
    from vectorframes.text import normalize

    return any(c.isdigit() for c in w) or normalize(w) in NUMBERS


def _written(words: Sequence[Word]) -> list[str]:
    """The words as they are read: without the commas, and with the signs of a question, which the times of a voice keep apart."""
    from vectorframes.text import normalize

    spanish = any(set(w.text.lower()) & set("ñáéíóú") or normalize(w.text) in ("que", "el", "los", "una") for w in words)
    out = []
    for i, w in enumerate(words):
        s = w.text.rstrip(".,;:") or w.text
        for asked, opens, closes in ((w.question, "¿", "?"), (w.exclaim, "¡", "!")):
            if asked and spanish and (i == 0 or words[i - 1].sentence != w.sentence) and not s.startswith(opens):
                s = opens + s
            if asked and (i + 1 == len(words) or words[i + 1].sentence != w.sentence) and not s.endswith(closes):
                s += closes
        out.append(s)
    return out


def _tied(w: str) -> bool:
    """A word that leans on the next one: no row and no phrase ends with it."""
    from vectorframes.captions import STOPWORDS
    from vectorframes.text import normalize

    return normalize(w) in STOPWORDS and w[-1] not in ".,;:?!…"


def phrases(words: Sequence[Word], cuts: Sequence[float] = ()) -> list[list[int]]:
    """Indices of the words that are on screen together: what is said without stopping, in one scene, and never more than is read at a glance."""
    parts: list[list[int]] = []
    for i, w in enumerate(words):
        before = words[i - 1] if i else None
        if before is None or before.pause_after > 0 or before.sentence != w.sentence or w.start - before.end > 0.35 or any(before.start < c - 0.1 <= w.start for c in cuts):
            parts.append([])
        parts[-1].append(i)
    joined: list[list[int]] = []
    for p in parts:                                                            # "Mientras tanto," does not stay alone if what follows fits with it
        q = joined[-1] if joined else None
        near = q and words[q[-1]].sentence == words[p[0]].sentence and words[p[0]].start - words[q[-1]].end <= 0.35 and not any(words[q[0]].start < c - 0.1 <= words[p[0]].start for c in cuts)
        if near and len(q) + len(p) <= LONGEST and min(len(q), len(p)) <= 2:
            q += p
        else:
            joined.append(p)
    out = []
    for p in joined:
        while len(p) > LONGEST:
            n = -(-len(p) // LONGEST)
            k = round(len(p) / n)
            k = min((j for j in range(2, min(LONGEST, len(p) - 2) + 1)), key=lambda j: abs(j - k) + 3 * _tied(words[p[j - 1]].text))
            out.append(p[:k])
            p = p[k:]
        out.append(p)
    return out


def rows(widths: Sequence[float], tied: Sequence[bool], big: Sequence[bool], space: float, w: float) -> list[int]:
    """The row of each word: the fewest rows that fit, all about as long, and a large word never squeezed."""
    from functools import cache

    n = len(widths)
    wide = lambda a, b: sum(widths[a:b]) + space * (b - a - 1)
    least = max(1, -(-int(wide(0, n)) // int(w * 0.94)))
    goal = wide(0, n) / least

    @cache
    def best(a: int) -> tuple[float, tuple[int, ...]]:
        if a == n:
            return 0.0, ()
        found = []
        for b in range(a + 1, n + 1):
            over = max(0.0, wide(a, b) / w - 1)
            alone = any(big[a:b]) and over > 0
            cost = 1 + 9 * over + 20 * alone * over + abs(wide(a, b) - goal) / w + (1.3 if b < n and tied[b - 1] else 0)
            rest, more = best(b)
            found.append((cost + rest, (b, *more)))
        return min(found)

    out, a = [], 0
    for k, b in enumerate(best(0)[1]):
        out += [k] * (b - a)
        a = b
    return out


def _ink(background: str) -> str:
    from vectorframes.layout import _luminance

    if not (background.startswith("#") and len(background) == 7):
        return LIGHT
    return DARK if _luminance(tuple(int(background[j:j + 2], 16) for j in (1, 3, 5))) > 0.5 else LIGHT


def dynamic(words: Sequence[Word], *, scenes: Sequence[tuple[str, float, float, str, bool]] = (), until: float | None = None, keywords: Sequence[str] | None = None, at: dict[str, Any] | None = None, y: float | None = None, x: float | None = None,
            size: float = 96, weight: int = 700, family: str = "Inter", color: str | None = None, accent: str | None = None, max_width: float | None = None, big: bool = True, feel: str | Feel | None = "jolly", enter: str | None = None, sound: str | None = "tick", id_prefix: str = "cap") -> list[Element]:
    """The elements, in the seconds of the film. scenes: (id, start, end, background, whether it writes at the top by itself) for each one.
    keywords: words that go in colour besides figures, names and the ends of sentences. color, accent: by default, what is read over the background of each scene.
    feel: the words are of rubber (squash, overshoot, one pushes the others): "jolly", "rubber" (more), "crisp" (a serious subject), None (they only come into focus). enter: one of ENTRANCES; by default each phrase brings another.
    at: what changes in one scene: {"hook": {"y": 1060, "color": "#17121f"}, "title": None}. None: nothing is written there, because the scene writes what is said (`lyric.word`, `dotted`)."""
    from vectorframes.captions import emphasis, measure

    at = at or {}
    if scenes and (wrong := set(at) - {s[0] for s in scenes}):
        raise ValueError(f"`at` names {', '.join(sorted(wrong))}, which is no scene: they are {', '.join(s[0] for s in scenes)}")
    hot, out = emphasis(list(words), list(keywords or [])), []
    text = _written(words)
    groups = phrases(words, [s[1] for s in scenes])
    last_big = -2
    for n, idx in enumerate(groups):
        t0 = words[idx[0]].start
        sc = next((s for s in scenes if s[1] - 0.1 <= t0 < s[2] - 0.1), None)
        mine = at.get(sc[0], {}) if sc else {}
        if mine is None:
            continue
        o = {"y": (LOW if sc and sc[4] else HIGH) if y is None else y, "x": x, "size": size, "color": color or _ink(sc[3] if sc else ""), "accent": accent, "max_width": max_width, "big": big, "feel": feel, "enter": enter, **mine}
        ink = o["color"]
        light = ink.startswith("#") and len(ink) == 7 and _ink(ink) == DARK
        shown = [text[i] for i in idx]
        accents = [hot[i] or _figure(words[i].text) for i in idx]
        if not any(accents):                                                   # every phrase has one word that carries it: the last one that means something
            free = [j for j, i in enumerate(idx) if not _tied(words[i].text) and len(shown[j]) > 2]
            accents = [j == (free or [len(idx) - 1])[-1] for j in range(len(idx))]
        if sum(accents) > 2:                                                   # a phrase with everything in colour has nothing in colour
            keep = sorted((j for j, h in enumerate(accents) if h), key=lambda j: (not _figure(shown[j]), -len(shown[j])))[:2]
            accents = [j in keep for j in range(len(idx))]
        figure = next((j for j, s in enumerate(shown) if _figure(s)), None)
        large = figure if figure is not None else next((j for j in reversed(range(len(idx))) if accents[j] and len(shown[j]) <= 10 and n - last_big > 1), None)
        if not o["big"] or len(idx) == 1 and figure is None:
            large = None
        if large is not None:
            last_big = n
        centre, free = row(o["y"] + 1.9 * o["size"])
        wide = o["max_width"] or free
        if "size" not in mine:                                                 # a phrase of two or three words fills its place, as a title
            o["size"] = size * max(1.0, min(1.4, wide * 0.94 / measure(" ".join(shown), size, weight, family)))
        each = [measure(s, o["size"] * (2 if j == large else 1), weight, family) for j, s in enumerate(shown)]
        lines = rows(each, [_tied(words[i].text) for i in idx], [j == large for j in range(len(idx))], measure("a a", o["size"], weight, family) - 2 * measure("a", o["size"], weight, family), wide)
        high = 1.12 * o["size"] * (lines[-1] + 1 + (large is not None))
        top = max(o["y"], SAFE[1] + 8 + high / 2)                              # a tall block goes down, never under the tabs of the apps
        end = min(words[groups[n + 1][0]].start - 0.16 if n + 1 < len(groups) else (until or words[idx[-1]].end + 1.5), words[idx[-1]].end + 1.5)
        if sc and sc[2] < (until or 1e9) - 0.01:
            end = min(end, sc[2] - 0.1)
        out.append(written(f"{id_prefix}{n}", [(s, a, j == large) for j, (s, a) in enumerate(zip(shown, accents, strict=True))], lines, [max(0.0, words[i].start - 0.04) for i in idx], x=centre if o["x"] is None else o["x"], y=top, w=wide, size=o["size"],
                           fill=ink, accent=o["accent"] or ACCENTS[LIGHT if light else DARK], weight=weight, family=family, leave=max(end, words[idx[-1]].start + 0.1), sound=sound, feel=o["feel"], enter=o["enter"] or ENTRANCES[n % len(ENTRANCES)], shade=DARK if light else LIGHT))
    return out


def scenes_of(comp: Composition, writes: Sequence[str] = ()) -> list[tuple[str, float, float, str, bool]]:
    """What `dynamic` has to know of a film. writes: ids of the scenes that have a text of their own at the top."""
    return [(s.id, a, b, s.background, s.id in writes) for s, (a, b) in zip(comp.scenes, comp.windows(), strict=True)]


def dynamic_text(comp: Composition, words: Sequence[Word], **options: Any) -> Composition:
    """Put it over a whole film, after `join`. options: those of `dynamic`."""
    return comp.overlay(*dynamic(words, scenes=scenes_of(comp), until=comp.duration, **options))


__all__ = ["dynamic", "dynamic_text", "phrases", "rows", "scenes_of"]
