"""Story checks: objective problems in a script or storyboard that usually cost viewers.

These are measurements and heuristics, never a quality score. `error` blocks the render: platform
policy, over 60 s, or a story decision left blank. `warn` means look again, and keep it if it is on purpose.
Reasons and sources: docs/research/STORYTELLING.md.
"""

from __future__ import annotations

import itertools
import re
from dataclasses import dataclass
from pathlib import Path

from vectorframes.align import estimate_words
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


_BAIT = [
    (r"\b(?i:comenta|comentá|escribe|escribí|pon|comment|type|drop)\b[^.!?\n]{0,25}(?:[\"'“«][^\"'”»]+[\"'”»]|\b[A-ZÁÉÍÓÚÑ]{3,}\b)", "asks for a specific word"),
    (r"\b(?:comenta|comment)\b[^.!?\n]{0,60}\b(?:te (?:paso|envío|mando|doy)|i'?ll send|to get)\b", "gates something behind a comment"),
    (r"\b(?:dale|dame|deja(?:me)?) (?:un )?(?:like|me gusta)\b|\b(?:smash|hit) (?:the |that )?like\b", "asks for likes"),
    (r"\b(?:etiqueta|tag) (?:a )?(?:\d+|tres|dos|un|a|three|two)\b[^.!?\n]{0,12}\b(?:amigos?|friends?)\b", "asks for tags"),
]
_SLOW_OPEN = re.compile(r"^\W*(?:hola|buenas|bienvenid|en este video|hoy (?:te|les|vamos)|sab[ií]as que|hi\b|hey guys|hello|welcome|in this video|today (?:i|we)|did you know)", re.IGNORECASE)
_AND_THEN = re.compile(r"^\W*(?:y (?:luego|después|entonces|también|además)|también|además|luego|después|and then|also|then|next)\b", re.IGNORECASE)
_TURN = re.compile(r"\b(?:pero|sino|aunque|así que|entonces|por eso|hasta que|excepto|salvo|sin embargo|but|so|until|except|instead|yet|therefore|because)\b|\?", re.IGNORECASE)


def _sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", text))
    return [s.strip() for s in re.findall(r"[^.!?…\n]+[.!?…]*", text) if re.search(r"\w", s)]


def _count(s: str) -> int:
    return len(re.findall(r"[\w'’-]+", s))


def check_script(script_md: str, *, wpm: float = 160, max_gap: float = 8.0) -> list[Finding]:
    text = narration_text(script_md)
    sents = _sentences(text)
    if not sents:
        return [Finding("error", "empty", "there is no text under '## Narration'")]
    out: list[Finding] = []
    words = estimate_words(text, wpm=wpm)
    dur = words[-1].end
    if dur > 60:
        out.append(Finding("error", "length", f"about {dur:.0f} s at {wpm:.0f} wpm; the limit is 60 s"))
    elif dur > 48:
        out.append(Finding("warn", "length", f"about {dur:.0f} s; 30–45 s is the default unless every beat still turns"))
    n = _count(sents[0])
    if n > 12:
        out.append(Finding("warn", "hook-long", f"the first sentence has {n} words (aim for 12 or fewer)", sents[0]))
    if _SLOW_OPEN.search(sents[0]):
        out.append(Finding("warn", "hook-slow", "opens with a greeting or announcement; start inside the problem", sents[0]))
    for s in sents:
        if _AND_THEN.search(s):
            out.append(Finding("warn", "and-then", "this beat is only added on; connect it with BUT or SO, or cut it", s))
        if s.count(",") >= 3:
            out.append(Finding("warn", "list", "reads as a list; keep the one item the story needs and move the rest to the description", s))
        if _count(s) > 20:
            out.append(Finding("warn", "sentence-long", f"{_count(s)} words in one breath", s))
    full = re.sub(r"\s+", " ", re.sub(r"<!--.*?-->", "", script_md, flags=re.DOTALL))
    for pat, why in _BAIT:
        for m in re.finditer(pat, full, flags=re.IGNORECASE if "A-Z" not in pat else 0):
            out.append(Finding("error", "engagement-bait", f"{why}; Meta demotes this and may treat gating as spam", m.group(0).strip()))
    # longest stretch without a turn (but / so / question)
    k, last_t, worst = 0, 0.0, (0.0, 0.0, "")
    for s in sents:
        t0 = words[min(k, len(words) - 1)].start
        if _TURN.search(s):
            if t0 - last_t > worst[0]:
                worst = (t0 - last_t, last_t, s)
            last_t = t0
        k += len(estimate_words(s))
    if dur - last_t > worst[0]:
        worst = (dur - last_t, last_t, sents[-1])
    if worst[0] > max_gap:
        out.append(Finding("warn", "no-turn", f"{worst[0]:.0f} s without a reversal, consequence or question (from {worst[1]:.0f} s)"))
    plan = {label: plan_field(script_md, label) for label in PLAN}
    for label, value in plan.items():
        if not value:
            out.append(Finding("error", "plan", f"'{label}' is not filled in: decide it before writing"))
    if plan["Story engine"] and engine_of(script_md) is None:
        out.append(Finding("error", "engine", f"unknown story engine {plan['Story engine']!r}; use one of {', '.join(ENGINES)}"))
    last = {normalize(w) for w in re.findall(r"\w+", plan["Last line"])} - {""}
    if last and not last <= {normalize(w) for s in sents[-3:] for w in re.findall(r"\w+", s)}:
        out.append(Finding("warn", "payoff-moved", "the planned last line is not in the final three sentences"))
    hooks = hook_options(script_md)
    if len(hooks) < 3:
        out.append(Finding("error", "hooks", f"{len(hooks)} hook option(s) under '## Hook'; write 3, one per line as '- (type) text'"))
    elif len({t for t, _ in hooks}) < 3:
        out.append(Finding("warn", "hooks", "the hook options repeat a type; three different types give a real choice"))
    if hooks and normalize(hooks[0][1].split()[0]) != normalize(re.findall(r"\w+", sents[0])[0]):
        out.append(Finding("warn", "hook-mismatch", "the narration does not start with the first (recommended) hook"))
    return out


PLAN = ("Story engine", "Who", "Wants", "Obstacle", "Viewer's question", "Last line", "Send-to-a-friend moment")
ENGINES = ("transformation", "mystery", "quest", "duel", "myth-bust", "ticking clock", "confession")


def plan_field(script_md: str, label: str) -> str:
    m = re.search(rf"^[-*]\s*{re.escape(label)}[^:\n]*:[ \t]*(.*)$", script_md, flags=re.MULTILINE | re.IGNORECASE)
    return re.sub(r"<!--.*?-->", "", m.group(1)).strip() if m else ""


def engine_of(script_md: str) -> str | None:
    v = plan_field(script_md, "Story engine").lower()
    return next((e for e in ENGINES if v.startswith(e)), None)


def hook_options(script_md: str) -> list[tuple[str, str]]:
    """[(type, line)] listed under '## Hook'; the first one is the recommended hook."""
    m = re.search(r"^##\s*Hook[^\n]*\n(.*?)(?=^##\s|\Z)", re.sub(r"<!--.*?-->", "", script_md, flags=re.DOTALL), flags=re.MULTILINE | re.DOTALL)
    return [(t.strip().lower(), x.strip()) for t, x in re.findall(r"^[-*]\s*\(([^)]+)\)\s*(\S.*)$", m.group(1) if m else "", flags=re.MULTILINE)]


def check_repeats(script_md: str, previous: list[tuple[str, str]]) -> list[Finding]:
    """Compare with the channel's recent scripts [(name, script_md), ...], newest first."""
    out = []
    engine, hook = engine_of(script_md), (hook_options(script_md) or [("", "")])[0][0]
    for name, md in previous[:2]:
        if engine and engine == engine_of(md):
            out.append(Finding("warn", "repeat-engine", f"{name} also used {engine!r}; YouTube denies monetization to channels that look template-made"))
        ph = hook_options(md)
        if hook and ph and ph[0][0] == hook:
            out.append(Finding("warn", "repeat-hook", f"{name} also opened with a {hook!r} hook"))
    return out


def previous_scripts(project: str | Path) -> list[tuple[str, str]]:
    """Sibling projects, newest first (by the `- Created:` line that `vectorframes new` writes in brief.md)."""
    here, rows = Path(project).resolve(), []
    for d in here.parent.iterdir():
        if d != here and (d / "script.md").is_file() and (d / "brief.md").is_file():
            m = re.search(r"^- Created:\s*(\S+)", (d / "brief.md").read_text(encoding="utf-8"), flags=re.MULTILINE)
            rows.append((m.group(1) if m else "", d.name, (d / "script.md").read_text(encoding="utf-8")))
    return [(n, s) for _, n, s in sorted(rows, reverse=True)]


def check_project(project: str | Path, *, wpm: float = 160) -> list[Finding]:
    """Script checks plus comparison with the previous videos in the same folder."""
    md = (Path(project) / "script.md").read_text(encoding="utf-8")
    return check_script(md, wpm=wpm) + check_repeats(md, previous_scripts(project))


def check_storyboard(board) -> list[Finding]:
    """Checks on a resolved `Storyboard` (real or estimated word times)."""
    out: list[Finding] = []
    bs = board.beats
    flow = ("match", "slide")
    for i, b in enumerate(bs):
        w, d = f"scene {b.n} ({b.id})", b.end - b.start
        change = [normalize(p) for p in re.split(r"→|->", b.get("change")) if p.strip()]
        if len(change) < 2 or change[0] == change[-1]:
            out.append(Finding("error", "no-change", "nothing changes here; write 'before → after' or cut the scene", w))
        if not b.get("question") and i < len(bs) - 1:
            out.append(Finding("error", "no-question", "the viewer is not waiting for anything during this scene", w))
        if b.energy is None:
            out.append(Finding("error", "no-energy", "energy (1–5) is missing", w))
        if d > 7:
            out.append(Finding("warn", "scene-long", f"lasts {d:.1f} s; split it or give it a turn", w))
        elif d < 0.7:
            out.append(Finding("warn", "scene-short", f"lasts {d:.1f} s; too short to read", w))
        if not (b.camera or b.acting):
            out.append(Finding("warn", "static", "no camera and no acting: the scene may freeze", w))
        spoken = {normalize(x.text) for x in board.words if b.start - 0.3 <= x.start < b.end}
        for c in b.text:
            toks = [normalize(x) for x in re.findall(r"\w+", c.what)]
            if len(toks) > 1 and all(x in spoken for x in toks):
                out.append(Finding("warn", "text-repeats-voice", f"{c.what} is already being said; add something new or drop it", w))
        if i == 0:
            continue
        p = bs[i - 1]
        if b.joint not in ("but", "so"):
            out.append(Finding("error", "no-joint", "say whether this scene is a BUT or a SO of the previous one", w))
        elif b.joint == "but" and p.transition.split("-")[0] in flow:
            out.append(Finding("warn", "joint-transition", f"a BUT should break the flow, and {p.transition!r} continues it", w))
        if b.shot == p.shot and b.focus == p.focus and p.transition == "cut":
            out.append(Finding("warn", "jump-cut", f"same framing ({b.shot}) as the previous scene across a hard cut", w))
    e = [b.energy for b in bs]
    if all(e) and len(e) >= 4:
        for i in range(len(e) - 2):
            if e[i] == e[i + 1] == e[i + 2]:
                out.append(Finding("warn", "flat-energy", f"scenes {bs[i].n}–{bs[i + 2].n} share energy {e[i]}; contrast holds attention better than constant intensity"))
                break
        peak = len(e) - 1 - e[::-1].index(max(e))
        if peak < len(e) / 2:
            out.append(Finding("warn", "early-peak", f"the peak is scene {bs[peak].n}; the payoff should be at least as strong"))
        elif peak > 1 and min(e[max(0, peak - 2):peak]) > 2:
            out.append(Finding("warn", "no-breath", f"no quiet scene (energy 1–2) just before the peak in scene {bs[peak].n}"))
    fl = [b.end for b in bs[:-1] if b.transition == "flash" or b.transition.startswith("whip")]
    if any(b - a < 3 for a, b in itertools.pairwise(fl)):
        out.append(Finding("warn", "transition-noise", "two flashes or whips less than 3 s apart"))
    return out


def ledger(board) -> list[tuple[str, float, float]]:
    """(question, opens, closes) as the viewer experiences them, from each scene's `Question` field."""
    rows: list[tuple[str, float, float]] = []
    for b in board.beats:
        q = b.get("question")
        if q and rows and normalize(rows[-1][0]) == normalize(q):
            rows[-1] = (rows[-1][0], rows[-1][1], b.end)
        elif q:
            rows.append((q, b.start, b.end))
    return rows


def report(board, findings: list[Finding]) -> str:
    lines = [f"{'scene':<18}{'time':<15}{'energy':<9}{'shot':<9}{'joint':<6}transition out"]
    for b in board.beats:
        bar = "#" * (b.energy or 0)
        lines.append(f"{b.id[:16]:<18}{b.start:5.2f}–{b.end:<8.2f}{bar:<9}{b.shot:<9}{(b.joint or '-'):<6}{b.transition}")
    lines += ["", "questions the viewer is holding:"] + [f"  {a:5.2f}–{z:<6.2f} {q}" for q, a, z in ledger(board)]
    return "\n".join([*lines, "", *(str(f) for f in findings)] if findings else [*lines, "", "no findings"])


__all__ = ["ENGINES", "Finding", "check_project", "check_repeats", "check_script", "check_storyboard", "ledger", "report"]
