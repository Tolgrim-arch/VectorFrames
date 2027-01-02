"""Structural checks on the written deliverables: research, story, script, art direction and storyboard.

These are measurements and heuristics, never a quality score. `error` blocks the pipeline: a missing decision, an
unsourced figure, platform policy, a scene nobody could draw. `warn` means look again, and keep it if it is on
purpose. A deliverable with no findings is complete, not good: whether it is good is argued in the gates (gates.py).
"""

from __future__ import annotations

import itertools
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from vectorframes.align import estimate_words
from vectorframes.captions import STOPWORDS
from vectorframes.project import narration_text
from vectorframes.text import normalize


@dataclass
class Finding:
    level: str  # error | warn
    code: str
    message: str
    where: str = ""

    def __str__(self) -> str:
        return f"[{self.level}] {self.code}{f' · {self.where}' if self.where else ''}: {self.message}"


# ----------------------------------------------------------------------------- reading markdown
def strip(md: str) -> str:
    return re.sub(r"<!--.*?-->", "", md, flags=re.DOTALL)


def section(md: str, title: str) -> str:
    """Text under '## <title>...', without comments."""
    m = re.search(rf"^## {re.escape(title)}[^\n]*\n(.*?)(?=^## |\Z)", strip(md), flags=re.MULTILINE | re.DOTALL | re.IGNORECASE)
    return m.group(1).strip() if m else ""


def field_of(md: str, label: str) -> str:
    m = re.search(rf"^[-*]\s*{re.escape(label)}[^:\n]*:[ \t]*(.*)$", strip(md), flags=re.MULTILINE | re.IGNORECASE)
    return m.group(1).strip() if m else ""


def items(text: str) -> list[str]:
    """Top-level list items ('- ', '1. ', '### ') with their continuation lines."""
    parts = re.split(r"^(?:[-*]|\d+[.)]|###)\s+", text, flags=re.MULTILINE)[1:]
    return [re.sub(r"\s+", " ", p).strip() for p in parts if p.strip()]


def _count(s: str) -> int:
    return len(re.findall(r"[\w'’-]+", s))


_GLUE = STOPWORDS | {"from", "into", "that", "this", "than", "then", "while", "over", "under", "como", "cuando", "donde", "pero", "muy", "ese", "esa",
                     "uno", "dos", "are", "its", "his", "her", "their", "has", "have", "was", "were", "not", "but", "all", "one", "two"}


def content(text: str) -> list[str]:
    return [n for w in re.findall(r"[\wÀ-ÿ]+", text) if len(n := normalize(w)) > 2 and n not in _GLUE]


def _thin(md: str, wanted: dict[str, tuple[int, str]]) -> list[Finding]:
    """Sections that are missing or too short to contain the decision: {title: (minimum words, what it must decide)}."""
    out = []
    for title, (least, what) in wanted.items():
        n = _count(section(md, title))
        if n < least:
            out.append(Finding("error", "undecided", f"{'missing' if not n else f'only {n} words'}: {what}", f"## {title}"))
    return out


# ----------------------------------------------------------------------------- research.md
_FILES = "md py js mjs ts tsx jsx json txt pdf toml yaml yml ini cfg csv html css c h cc cpp cs go rs java kt rb php swift lua gd sh sql png jpg jpeg webp gif svg bmp mp4 wav mp3".replace(" ", "|")
_SOURCE = re.compile(rf"https?://\S+|\b[\w./-]+\.(?:{_FILES})\b|\b(?:README|LICENSE|CHANGELOG)\b", re.IGNORECASE)


def facts(research_md: str) -> list[str]:
    return items(section(research_md, "Facts"))


def check_research(md: str) -> list[Finding]:
    rows = facts(md)
    if len(rows) < 3:
        return [Finding("error", "facts", f"{len(rows)} fact(s) under '## Facts'; a script needs at least 3, one per line: '- claim | source | date'")]
    return [Finding("error", "no-source", "no link or file that supports it: find the source or drop the claim", r[:90]) for r in rows if not _SOURCE.search(r)]


# ----------------------------------------------------------------------------- story.md
_STORY = {
    "Viewer now": (12, "what this viewer already believes, knows or feels about the topic"),
    "Viewer after": (10, "what they understand, feel or can do at the end that they could not before"),
    "Why it is interesting": (12, "the tension, oddity or consequence that is in the topic itself"),
    "Chosen": (25, "which option, why it beats the others for this topic, and what it gives up"),
    "Promise and payoff": (15, "what the opening makes the viewer want, and what exactly pays it"),
}


def check_story(md: str, script_md: str = "") -> list[Finding]:
    out = _thin(md, _STORY)
    opts = items(section(md, "Options"))
    if len(opts) < 2:
        out.append(Finding("error", "one-idea", "write at least two different ways to tell this (opening image, order of discovery, ending) before choosing", "## Options"))
    elif any(_alike(a, b) > 0.75 for a, b in itertools.combinations(opts, 2)):
        out.append(Finding("error", "same-idea", "two options are the same idea in other words", "## Options"))
    steps = items(section(md, "Progression"))
    if len(steps) < 3:
        out.append(Finding("error", "progression", "at least 3 steps; each one says what the viewer knows or feels that they did not a step earlier", "## Progression"))
    for a, b in itertools.pairwise(steps):
        if _alike(a, b) > 0.8:
            out.append(Finding("error", "no-progress", "this step leaves the viewer where the previous one did", b[:90]))
    if not field_of(md, "Carried by"):
        out.append(Finding("error", "undecided", "what holds attention here: discovery, evidence, transformation, conflict, comedy...", "Carried by"))
    hero = field_of(md, "Protagonist")
    if not hero:
        out.append(Finding("error", "undecided", "a name, or 'none' if nobody needs to carry it", "Protagonist"))
    elif script_md and normalize(hero.split()[0]) not in ("none", "no", "ninguno", "nadie") and (said := content(narration_text(script_md))):
        who = content(hero)
        if who and who[0] not in said and not any(w.startswith(who[0][:5]) for w in said):
            out.append(Finding("error", "unused-premise", f"story.md declares {hero[:60]!r} as protagonist and the narration never mentions it: "
                               "develop it or write 'none'", "Protagonist"))
    return out


def _alike(a: str, b: str) -> float:
    x, y = set(content(a)), set(content(b))
    return len(x & y) / len(x | y) if x | y else 0.0


# ----------------------------------------------------------------------------- script.md
_BAIT = [
    (r"\b(?i:comenta|comentá|escribe|escribí|pon|comment|type|drop)\b[^.!?\n]{0,25}(?:[\"'“«][^\"'”»]+[\"'”»]|\b[A-ZÁÉÍÓÚÑ]{3,}\b)", "asks for a specific word"),
    (r"\b(?:comenta|comment)\b[^.!?\n]{0,60}\b(?:te (?:paso|envío|mando|doy)|i'?ll send|to get)\b", "gates something behind a comment"),
    (r"\b(?:dale|dame|deja(?:me)?) (?:un )?(?:like|me gusta)\b|\b(?:smash|hit) (?:the |that )?like\b", "asks for likes"),
    (r"\b(?:etiqueta|tag) (?:a )?(?:\d+|tres|dos|un|a|three|two)\b[^.!?\n]{0,12}\b(?:amigos?|friends?)\b", "asks for tags"),
]
_SLOW_OPEN = re.compile(r"^\W*(?:hola|buenas|bienvenid|en este video|hoy (?:te|les|vamos)|sab[ií]as que|hi\b|hey guys|hello|welcome|in this video|today (?:i|we)|did you know)", re.IGNORECASE)
_AND_THEN = re.compile(r"^\W*(?:y (?:luego|después|entonces|también|además)|también|además|luego|después|and then|also|then|next)\b", re.IGNORECASE)
# lines that fit any topic: they take time and say nothing about this one
_STOCK = re.compile(
    r"imagina (?:un mundo|por un momento)|pero eso no es todo|y (?:lo|la) mejor(?: de todo)?\b|lo que nadie te (?:cuenta|dice)|esto lo cambia todo|cambi(?:a|ará) (?:todo|para siempre)|"
    r"en un mundo donde|te (?:sorprenderá|va a sorprender|volará la cabeza)|prepárate para|la respuesta (?:es|te)\b.{0,12}(?:simple|sorprend)|más que un[ao]?\b|"
    r"al siguiente nivel|revolucionari[oa]|el futuro (?:es hoy|ya está aquí)|no vas a creer|quédate hasta el final|sin más preámbulos|"
    r"imagine a world|but that'?s not all|here'?s the (?:thing|kicker)|game[- ]changer|changes everything|you won'?t believe|nobody (?:tells|talks)|"
    r"in a world where|blow your mind|next level|stay (?:tuned|until the end)|let that sink in|more than just a", re.IGNORECASE)


def _sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", text))
    return [s.strip() for s in re.findall(r"[^.!?…\n]+[.!?…]*", text) if re.search(r"\w", s)]


def numbers(text: str) -> set[str]:
    """Figures as digits, separators removed: '1.200.000' and '1,200,000' are the same claim."""
    return {re.sub(r"(?<=\d)[.,\s](?=\d{3}\b)", "", n) for n in re.findall(r"\d+(?:[.,]\d+)*", text)}


# words of a request that say what to make, not what it is about
_ORDER = {
    "haz", "hazme", "hacer", "crea", "crear", "genera", "quiero", "necesito", "video", "videos", "short", "shorts", "reel", "reels", "tiktok", "tiktoks", "youtube", "instagram", "vertical",
    "corto", "segundos", "sobre", "acerca", "tema", "recomienda", "recomendando", "recomendacion", "repositorio", "repositorios", "repo", "repos", "github", "polemica", "noticia", "noticias",
    "tendencia", "explica", "explicando", "explicar", "divulgativo", "espanol", "ingles", "make", "create", "want", "need", "about", "recommend", "recommending", "repository", "repositories",
    "news", "trending", "explain", "explaining", "controversy", "spanish", "english", "seconds", "para", "por", "favor", "que", "con", "https", "http", "com", "www", "vectorframes",
}


def subject_words(request: str) -> list[str]:
    """What the request is about, without the words that ask for a video."""
    return [w for w in dict.fromkeys(content(request)) if w not in _ORDER and not w.isdigit()]


def subject_time(words: list, subject: list[str]) -> float | None:
    """Second at which the narration first says a word of the subject (same first five letters), or None."""
    return next((w.start for w in words if (n := normalize(w.text)) and any(n == x or (len(x) > 4 and n.startswith(x[:5])) for x in subject)), None)


def check_script(script_md: str, *, wpm: float = 160, max_seconds: float = 60, research_md: str = "", request: str = "") -> list[Finding]:
    text = narration_text(script_md)
    sents = _sentences(text)
    if not sents:
        return [Finding("error", "empty", "there is no text under '## Narration'")]
    out: list[Finding] = []
    timed = estimate_words(text, wpm=wpm)
    dur = timed[-1].end
    late = subject_time(timed, subject_words(request))
    if late is not None and late > 10:
        out.append(Finding("warn", "late-subject", f"nothing from the request is named until second {late:.0f}: does a viewer at second 5 know what this is about?"))
    if dur > max_seconds:
        over = max(1, round((dur - max_seconds) / dur * len(timed) + 0.5))
        out.append(Finding("error", "length", f"about {dur:.0f} s at {wpm:.0f} wpm; brief.md allows {max_seconds:.0f} s: cut at least {over} words, or move a fact to the screen"))
    if _SLOW_OPEN.search(sents[0]):
        out.append(Finding("warn", "slow-open", "opens with a greeting or announcement instead of the topic", sents[0]))
    out += [Finding("warn", "stock-phrase", f"{m.group(0)!r} fits any video: say what is true only of this topic", s)
            for s in sents if (m := _STOCK.search(s))]
    added = [s for s in sents if _AND_THEN.search(s)]
    if len(added) >= 2:
        out.append(Finding("warn", "additive", "several sentences are only added on to the previous one; look for the cause, or cut", " / ".join(added)))
    for s in sents:
        if s.count(",") >= 4:
            out.append(Finding("warn", "list", "a list read aloud: the listener keeps one item; show the rest or drop it", s))
        if max(_count(p) for p in re.split(r"[,;:—()]", s)) > 24:
            out.append(Finding("warn", "breath", "more than 24 words with no place to breathe", s))
    if len(sents) >= 6 and sum(_count(s) <= 5 for s in sents) / len(sents) > 0.55:
        out.append(Finding("warn", "telegraphic", "most sentences have 5 words or fewer: it will sound like a list of slogans, not a person talking"))
    full = re.sub(r"\s+", " ", strip(script_md))
    for pat, why in _BAIT:
        for m in re.finditer(pat, full, flags=re.IGNORECASE if "A-Z" not in pat else 0):
            out.append(Finding("error", "engagement-bait", f"{why}; Meta demotes this and may treat gating as spam", m.group(0).strip()))
    if research_md:
        spoken = numbers(text) | numbers(" ".join(re.findall(r'"([^"]+)"', section(script_md, "Channels"))))
        out += [Finding("error", "unsourced-number", f"{n} is not in research.md: add its source or remove it") for n in sorted(spoken - numbers(research_md))]
    if _count(section(script_md, "Voice direction")) < 25:
        out.append(Finding("error", "undecided", "who speaks, to whom, and where and how the delivery changes (it goes to the narrator with the text)", "## Voice direction"))
    said = " ".join(re.findall(r"\w+", text.lower()))
    # A pronunciation line quotes how names sound («dragon éich»), not words of the narration.
    directed = "\n".join(x for x in section(script_md, "Voice direction").splitlines() if not re.match(r"\W*(?:pronunciaci[oó]n|pronunciation|pronounce)\b", x, flags=re.IGNORECASE))
    for q in re.findall(r'[«“"]([^«»“”"]+)[»”"]', directed):
        if _count(q) > 1 and " ".join(re.findall(r"\w+", q.lower())) not in said:
            out.append(Finding("warn", "stale-direction", f"quotes {q!r}, which is not in the narration: the narrator would look for it", "## Voice direction"))
    if len(items(section(script_md, "Channels"))) < 2:
        out.append(Finding("error", "undecided", "which information the picture, on-screen text, sound or silence carries instead of the voice", "## Channels"))
    cta = section(script_md, "Call to action")
    if not cta:
        out.append(Finding("error", "undecided", "the action and how it grows out of the ending, or 'none: why this video is better without one'", "## Call to action"))
    elif re.match(r"\W*(?:none|ninguna|no)\b", cta, flags=re.IGNORECASE) and _count(cta) < 6:
        out.append(Finding("error", "undecided", "say why this video is better without one", "## Call to action"))
    return out


# ----------------------------------------------------------------------------- art.md
_ART = {
    "Idea": (25, "the visual idea in one image, and why this topic asks for it"),
    "Type": (12, "families, weights, sizes and what each level is for"),
    "Shapes and light": (20, "how things are drawn: geometry, edges, shading, texture, depth"),
    "Composition": (20, "how the vertical frame is organised and how that varies along the video"),
    "Motion character": (12, "how this world moves, and what never moves"),
    "Motif": (10, "the element that returns and changes meaning"),
    "Refused defaults": (12, "the generic look this topic invites, and what replaces it"),
}


def palette(art_md: str) -> dict[str, str]:
    """{hex: role} from '## Palette'."""
    return {m.group(1).lower(): m.group(2).strip(" -|:·") for m in re.finditer(r"(#[0-9a-fA-F]{6})\b[`*]*([^\n]*)", section(art_md, "Palette"))}


def check_art(md: str, look_py: str = "") -> list[Finding]:
    out = _thin(md, _ART)
    pal = palette(md)
    if len(pal) < 3:
        out.append(Finding("error", "palette", f"{len(pal)} colour(s); list each as '- #RRGGBB role: what it means here'", "## Palette"))
    out += [Finding("error", "colour-role", "has no role: a colour without a meaning is decoration", h) for h, role in pal.items() if _count(role) < 2]
    if look_py:
        code = look_py.lower()
        if gone := [h for h in pal if h not in code]:
            out.append(Finding("error", "look-differs", f"{', '.join(gone)} in art.md but not in look.py: they describe different videos"))
    return out


# ----------------------------------------------------------------------------- storyboard.md
_PROSE = {
    "picture": (14, "what is in the frame, where, how big and lit how, and what the eye reaches first"),
    "happens": (10, "what changes on screen, in order, and what causes it"),
    "says": (8, "what the viewer understands or feels from the picture, and how it relates to the voice"),
    "carries": (3, "what stays or transforms from the previous scene, or 'nothing: why'"),
}
# words that describe filming, mood or effects: a Picture made of these cannot be drawn
_JARGON = {
    "shot", "close", "medium", "wide", "extreme", "camera", "push", "pull", "zoom", "drift", "shake", "pan", "cut", "transition",
    "energy", "scene", "plano", "primer", "general", "camara", "escena", "toma", "corte", "transicion", "energia", "cinematic",
    "cinematico", "epic", "epico", "dramatic", "dramatico", "dynamic", "dinamico", "impactful", "impactante", "beautiful", "bonito",
    "modern", "moderno", "background", "fondo", "effect", "effects", "efecto", "efectos", "animation", "animacion", "emotion", "emocion",
    "happy", "sad", "proud", "shocked", "angry", "determined", "feliz", "triste", "orgulloso", "orgullosa", "sorprendido", "sorprendida",
    "enojado", "determinado", "asustado", "text", "texto", "captions", "subtitulos", "style", "estilo", "visual", "visuals", "image",
    "imagen", "element", "elements", "elemento", "elementos", "cool", "nice", "glow", "brillo", "particles", "particulas",
}


def check_storyboard(board, *, max_seconds: float = 0) -> list[Finding]:
    """Checks on a resolved `Storyboard` (real or estimated word times)."""
    out: list[Finding] = []
    bs = board.beats
    if max_seconds and bs[-1].end > max_seconds + 0.5:
        out.append(Finding("warn", "length", f"the video lasts {bs[-1].end:.0f} s with its pauses and ending; brief.md allows {max_seconds:.0f} s"))
    for i, b in enumerate(bs):
        w, d = f"scene {b.n} ({b.id})", b.end - b.start
        for name, (least, what) in _PROSE.items():
            if name == "carries" and i == 0:
                continue
            n = _count(b.get(name))
            if n < least:
                out.append(Finding("error", "undrawable", f"'{name.capitalize()}' {'is missing' if not n else f'has only {n} words'}: {what}", w))
        things = {x for x in content(b.get("picture")) if x not in _JARGON}
        if _count(b.get("picture")) >= 14 and len(things) < 7:
            out.append(Finding("error", "no-content", "'Picture' talks about camera, mood or effects and names almost nothing that could be drawn", w))
        spoken = {normalize(x.text) for x in board.words if b.start - 0.3 <= x.start < b.end}
        says = content(b.get("says"))
        if len(says) >= 4 and sum(x in spoken for x in says) / len(says) > 0.6:
            out.append(Finding("warn", "illustrates", "'Says' repeats the narration: what does the picture add that the voice does not?", w))
        if d > 10:
            out.append(Finding("warn", "scene-long", f"lasts {d:.1f} s; is there enough development in 'Happens' to hold it?", w))
        elif d < 0.5:
            out.append(Finding("warn", "scene-short", f"lasts {d:.1f} s; too short to read", w))
        for c in b.text:
            toks = [normalize(x) for x in re.findall(r"\w+", c.what)]
            if len(toks) > 1 and all(x in spoken for x in toks):
                out.append(Finding("warn", "text-repeats-voice", f"{c.what} is already being said; add something new or drop it", w))
        for p in bs[:i]:
            if _alike(p.get("picture"), b.get("picture")) > 0.7:
                out.append(Finding("warn", "same-picture", f"almost the same picture as scene {p.n}: say what is different, or make them one scene", w))
    if len(bs) >= 4:
        for name, rows in (("camera move", [c.what for b in bs for c in b.camera]), ("transition", [b.transition for b in bs[:-1] if b.transition not in ("cut", "match")])):
            top = Counter(rows).most_common(1)
            if top and top[0][1] >= max(3, 0.6 * len(bs)):
                out.append(Finding("warn", "habit", f"{top[0][0]!r} is the {name} of {top[0][1]} of {len(bs)} scenes: is each one motivated?"))
    fl = [b.end for b in bs[:-1] if b.transition == "flash" or b.transition.startswith("whip")]
    if any(b - a < 3 for a, b in itertools.pairwise(fl)):
        out.append(Finding("warn", "transition-noise", "two flashes or whips less than 3 s apart"))
    return out


def report(board, findings: list[Finding]) -> str:
    lines = [f"{'scene':<20}{'time':<16}{'shot':<9}{'out':<11}voice"]
    for b in board.beats:
        said = " ".join(w.text for w in board.words if b.start - 0.1 <= w.start < b.end - 0.1)
        lines.append(f"{b.n} {b.id[:16]:<18}{b.start:5.2f}-{b.end:<9.2f} {b.shot:<9}{b.transition:<11}{said[:70]}")
    return "\n".join([*lines, "", *(map(str, findings) if findings else ["no findings"])])


# ----------------------------------------------------------------------------- music
def music_undecided(project: str | Path) -> str:
    """What is missing in the music decision of storyboard.md, or ""."""
    from vectorframes.storyboard import parse_music

    f = Path(project) / "storyboard.md"
    mood = parse_music(f.read_text(encoding="utf-8")).get("mood", "") if f.is_file() else ""
    if not mood:
        return "storyboard.md does not decide the music: write a mood under '## Music', or 'none: why this video is better without it'"
    if re.match(r"(?:none|no|ninguna)\b", mood, flags=re.IGNORECASE) and _count(mood) < 5:
        return "'## Music' says none: say why this video is better without it"
    return ""


def set_music(project: str | Path, mood: str, *, seed: int = 0, transpose: int = 0, bpm: float = 0,
              volume: float | None = None, ending: str = "", theme: str = "") -> None:
    """Write (or replace) `## Music` in storyboard.md. Volume and ending stay as they were unless given: they belong to the video, not to the mood."""
    from vectorframes.music import FEELS, MOODS
    from vectorframes.storyboard import parse_music

    f = Path(project) / "storyboard.md"
    if not f.is_file():
        raise FileNotFoundError(f"{f} does not exist yet")
    if mood not in (*MOODS, *FEELS, "song") and not re.match(r"none\W+\w+", mood):
        raise ValueError(f"unknown mood {mood!r}: use one of {', '.join((*MOODS, *FEELS))}, or \"none: why\"")
    md = f.read_text(encoding="utf-8")
    old = parse_music(md)
    level, end = old.get("volume", "") if volume is None else f"{volume:g}" if volume else "", ending or old.get("ending", "")
    silence = old.get("silence", "")
    rows = [f"- Mood: {mood}"]
    if theme and mood not in FEELS:
        raise ValueError(f"a theme of yours goes with {', '.join(FEELS)}; for the other moods write the melody in song.md (`music new`)")
    if mood in (*MOODS, *FEELS, "song"):
        rows += [f"- {k}: {v:g}" for k, v in (("Seed", seed), ("Transpose", transpose), ("Bpm", bpm)) if v]
        rows += [f"- {k}: {v}" for k, v in (("Theme", (theme or old.get("theme", "")) if mood in FEELS else ""), ("Volume", level), ("Ending", end), ("Silence", silence)) if v]
    block = "## Music\n" + "\n".join(rows) + "\n\n"
    new, n = re.subn(r"^##[ \t]*Music[ \t]*$.*?(?=^##[ \t]|\Z)", lambda _: block, md, count=1, flags=re.MULTILINE | re.DOTALL | re.IGNORECASE)
    if not n:  # before the scenes, or at the end
        at = m.start() if (m := re.search(r"^##[ \t]*Scenes|^###[ \t]*Scene", md, flags=re.MULTILINE | re.IGNORECASE)) else len(md)
        new = md[:at] + ("" if md[:at].endswith("\n") else "\n") + block + md[at:]
    f.write_text(new.rstrip("\n") + "\n", encoding="utf-8")


def music_report(project: str | Path):
    """(text, Score or None, Storyboard): the curve next to the scenes and the words, and what is worth a second look."""
    from vectorframes.project import animatic
    from vectorframes.storyboard import parse_music

    d = Path(project)
    board = animatic(d)[0]
    if why := music_undecided(d):
        return f"{why}\nMoods: python -m vectorframes music list", None, board
    score = board.score()
    if score is None:
        return f"no music: {board.music['mood']}", None, board
    parts, notes = score.parts(board.duration), []
    lines = [f"{score.name}, seed {score.seed}" + ("" if (d / "words.json").is_file() else "  (times are estimated: the voice is not recorded yet)"),
             f"{'time':<16}{'music':<20}{'scene':<18}starts on"]
    for p in parts:
        b = next(b for b in reversed(board.beats) if b.start <= p.start + 0.05)
        word = next((w.text for w in board.words if w.start >= p.start - 0.05), "(after the voice)")
        lines.append(f"{p.start:5.1f}-{p.end:<10.1f}{('silence', '1 harmony', '2 pulse', '3 full')[p.intensity]:<20}{b.n} {b.id[:14]:<16}{word}")
        if p.intensity and p.end - p.start < 2:
            notes.append(f"the part at {p.start:.1f} s lasts {p.end - p.start:.1f} s: too short to be heard as a change")
        if p.intensity and p.end - p.start >= 2 and abs(p.bpm / score.bpm - 1) > 0.12:
            notes.append(f"the part at {p.start:.1f} s has to play at {p.bpm:.0f} bpm instead of {score.bpm:.0f} to fit: try Bpm: {p.bpm:.0f}")
        talk = sum(max(0.0, min(w.end, p.end) - max(w.start, p.start)) for w in board.words) / (p.end - p.start)
        if p.intensity == 3 and p.end - p.start > 6 and talk > 0.7:
            notes.append(f"the melody (3) at {p.start:.1f} s plays under constant speech: 2, or Volume: -3, leaves the words clearer")
    if not any(b.music for b in board.beats):
        notes.append("this is the default curve: write `Music:` in the scenes where the story changes")
    elif len({p.intensity for p in parts}) == 1:
        notes.append("the same intensity all the time: what in the story should it follow?")
    if len(parts) > max(4, board.duration / 10 + 1):
        notes.append(f"{len(parts) - 1} changes in {board.duration:.0f} s: does each one mark a change in the story?")
    for other in previous_projects(d):
        g = other / "storyboard.md"
        old = parse_music(g.read_text(encoding="utf-8")) if g.is_file() else {}
        if score.name != "song" and old.get("mood", "").lower().startswith(score.name) and (old.get("seed") or "1") == str(score.seed):
            notes.append(f"{other.name} uses the same mood and seed: change Seed")
    return "\n".join([*lines, "", *(f"- {n}" for n in notes or ["nothing to point out"])]), score, board


# ----------------------------------------------------------------------------- the whole project
def previous_projects(project: str | Path) -> list[Path]:
    """Sibling projects, newest first (by the `- Created:` line that `vectorframes new` writes in brief.md)."""
    here, rows = Path(project).resolve(), []
    for d in here.parent.iterdir():
        if d != here and (d / "script.md").is_file() and (d / "brief.md").is_file():
            m = re.search(r"^- Created:\s*(\S+)", (d / "brief.md").read_text(encoding="utf-8"), flags=re.MULTILINE)
            rows.append((m.group(1) if m else "", d.name, d))
    return [d for _, _, d in sorted(rows, reverse=True)]


def check_repeats(project: str | Path) -> list[Finding]:
    """Compare with the last two videos: YouTube denies monetization to channels that look template-made."""
    def of(d: Path) -> tuple[str, str]:
        read = lambda n: (d / n).read_text(encoding="utf-8") if (d / n).is_file() else ""
        first = (_sentences(narration_text(read("script.md"))) or [""])[0]
        return normalize((field_of(read("story.md"), "Carried by").split() or [""])[0]), " ".join(normalize(w) for w in first.split()[:2])

    mine, out = of(Path(project)), []
    for d in previous_projects(project)[:2]:
        theirs = of(d)
        if mine[0] and mine[0] == theirs[0]:
            out.append(Finding("warn", "repeats", f"{d.name} was also carried by {mine[0]!r}: make sure the two videos do not feel interchangeable"))
        if mine[1] and mine[1] == theirs[1]:
            out.append(Finding("warn", "repeats", f"{d.name} opens with the same words"))
    return out


def parse_length(text: str) -> float:
    """Seconds of a Length setting: "up to 60 s", "45 seconds", "5 min", "3 min 30 s", "1:30" or "90". Without a number: 60.
    Before, the last number was taken as seconds, so "5 min" became 5 s and every long video failed the length check."""
    t = text.lower()
    total = 0.0
    for num, unit in re.findall(r"(\d+(?:[.,]\d+)?)\s*(min\w*|m\b|h\w*|s\w*|seg\w*)", t):
        n = float(num.replace(",", "."))
        total += n * (3600 if unit.startswith("h") else 60 if unit.startswith("m") else 1)
    if total:
        return total
    clock = re.search(r"(\d+):(\d{2})", t)
    if clock:
        return float(clock.group(1)) * 60 + float(clock.group(2))
    nums = re.findall(r"\d+", t)
    return float(nums[-1]) if nums else 60.0


def max_seconds(project: str | Path) -> float:
    from vectorframes.gates import setting

    return parse_length(setting(project, "Length"))


def check_stage(project: str | Path, stage: str, *, wpm: float = 160) -> list[Finding]:
    """Findings of one written deliverable: research | story | script | art (art.md alone, before drawing) | look."""
    d = Path(project)
    read = lambda n: (d / n).read_text(encoding="utf-8") if (d / n).is_file() else ""
    if stage == "research":
        return check_research(read("research.md"))
    if stage == "story":
        return check_story(read("story.md"), read("script.md"))
    if stage == "script":
        return check_script(read("script.md"), wpm=wpm, max_seconds=max_seconds(d), research_md=read("research.md"),
                            request=field_of(read("brief.md"), "Request")) + check_repeats(d)
    return check_art(read("art.md"), "" if stage == "art" else read("look.py"))


__all__ = ["Finding", "check_art", "check_repeats", "check_research", "check_script", "check_stage", "check_story", "check_storyboard", "report"]
