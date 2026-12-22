"""Compare candidate openings of a script: `vectorframes hooks <project>`.

It reads the optional `## Openings` of script.md ("- format: the line, as it would be said") and prints what can be measured of each one. There is
no score: a table cannot say which one is worth hearing. The catalogue of formats is vf-scriptwriting/references/hooks.md.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from vectorframes import story
from vectorframes.align import estimate_words
from vectorframes.project import narration_text
from vectorframes.text import normalize

CATALOGUE = Path(__file__).resolve().parent.parent / ".claude" / "skills" / "vf-scriptwriting" / "references" / "hooks.md"


@dataclass
class Opening:
    format: str
    line: str
    seconds: float = 0.0
    by_three: str = ""             # what has been heard when the thumb decides
    subject: float | None = None   # when the topic is named
    chosen: bool = False           # the narration starts like this
    notes: list[str] = field(default_factory=list)


def formats() -> list[str]:
    """Names of the catalogue, from its headings: the document is the only list."""
    return re.findall(r"^### (.+?)\s*$", CATALOGUE.read_text(encoding="utf-8"), flags=re.MULTILINE) if CATALOGUE.is_file() else []


def openings(script_md: str) -> list[tuple[str, str]]:
    out = []
    for row in story.items(story.section(script_md, "Openings")):
        name, colon, line = row.partition(":")
        out.append((name.strip(" *`"), line.strip(" «»“”\"")) if colon and len(name) < 50 else ("", row))
    return [(n, x) for n, x in out if re.search(r"\w", x)]


def _said(text: str) -> list[str]:
    return [normalize(w) for w in re.findall(r"[\wÀ-ÿ]+", re.sub(r"\[[^\]]*\]", " ", text))]


def _is_start(line: str, narration: str) -> bool:
    a = _said(line)[:8]
    return bool(a) and _said(narration)[: len(a)] == a


def compare(project: str | Path, *, wpm: float = 160) -> list[Opening]:
    d = Path(project)
    read = lambda n: (d / n).read_text(encoding="utf-8") if (d / n).is_file() else ""
    script, subject = read("script.md"), story.subject_words(story.field_of(read("brief.md"), "Request"))
    narration, rows = narration_text(script) if "## Narration" in script else "", openings(script)
    if not any(_is_start(x, narration) for _, x in rows) and (first := " ".join(story._sentences(narration)[:2])):
        rows.append(("(the narration now)", first))
    before = {}
    for p in story.previous_projects(d)[:3]:
        md = (p / "script.md").read_text(encoding="utf-8")
        for name, line in openings(md):
            if name and _is_start(line, narration_text(md)):
                before.setdefault(normalize(name), p.name)
    out: list[Opening] = []
    for name, line in rows:
        words = estimate_words(line, wpm=wpm)
        o = Opening(name, line, words[-1].end, " ".join(w.text for w in words if w.end <= 3.05), story.subject_time(words, subject), _is_start(line, narration))
        if story._SLOW_OPEN.search(line):
            o.notes.append("greets or announces instead of starting")
        if m := story._STOCK.search(line):
            o.notes.append(f"{m.group(0)!r} fits any video")
        if normalize(name) in before:
            o.notes.append(f"{before[normalize(name)]} opened with this format")
        if twin := next((p for p in out if story._alike(p.line, line) > 0.6), None):
            o.notes.append(f"nearly the same words as {twin.format or 'another candidate'!r}: try another image")
        out.append(o)
    return out


def report(rows: list[Opening]) -> str:
    if not rows:
        return ("no openings yet: write candidates in script.md under '## Openings', one per line: '- format: the line as it would be said'\n"
                f"Formats (python -m vectorframes read vf-scriptwriting hooks): {', '.join(formats())}")
    lines = []
    for o in rows:
        when = "not named" if o.subject is None else f"named at {o.subject:.1f} s"
        lines += [f"{'>' if o.chosen else '-'} {o.format or 'no format'} · {o.seconds:.1f} s · topic {when}", f"    {o.line}",
                  f"    by second 3: {o.by_three or '(not one whole word)'}", *(f"    note: {n}" for n in o.notes)]
    ask = "'>' is how the narration starts. Read only the 'by second 3' lines: which one would stop you, knowing nothing? Then: does the ending pay exactly what it promises?"
    return "\n".join([*lines, "", ask])
