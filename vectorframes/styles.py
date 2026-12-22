"""Named styles: the look of a video that the user asks for by name ("use the style Vecinos to make a video about...").

Each one is a folder in `styles/`: `STYLE.md` (what it is, what never changes and what each video decides), `look.py` (its palette
and pieces, copied into the project) and `images/`. The folder is the name; `aliases:` in the header of STYLE.md are other ways to call it.
"""

from __future__ import annotations

import re
from pathlib import Path

from vectorframes import skills
from vectorframes.text import normalize

HOME = skills.ROOT / "styles"
USED_BY = ("vf-pulse", "vf-art-direction", "vf-storyboarding", "vf-video-build", "vf-illustration")     # whoever reads these draws, so also needs the style


def names() -> dict[str, dict[str, str]]:
    """name -> header of its STYLE.md (description, aliases)."""
    return {p.parent.name: skills.frontmatter(p.read_text(encoding="utf-8")) for p in sorted(HOME.glob("*/STYLE.md"))}


def _calls(name: str, head: dict[str, str]) -> list[str]:
    return [words(n) for n in (name, *head.get("aliases", "").split(",")) if n.strip()]


def words(text: str) -> str:
    """Plain words with one space between them, so "Vector-Irasutoya" and "vector irasutoya" are the same name."""
    return " ".join(filter(None, (normalize(w) for w in re.findall(r"[^\W_]+", text))))


def pick(name: str) -> str:
    """The style called `name`, whatever its capitals or accents."""
    known = names()
    for n, head in known.items():
        if words(name) in _calls(n, head):
            return n
    raise ValueError(f"no style {name!r}: use {', '.join(known)} (python -m vectorframes styles)")


def named_in(request: str) -> str:
    """The style that a request asks for, or "": the name has to come with the word style, because "vecinos" may be the topic."""
    said = words(request)
    link = r"(?:(?:de|visual|grafico|llamado|the|called|named|of|is|es) ){0,2}"
    for n, head in names().items():
        for call in map(re.escape, _calls(n, head)):
            if re.search(rf"\b(?:estilo|style) {link}{call}\b|\b{call} style\b", said):
                return n
    return ""


def of(project: str | Path) -> str:
    """The style of a production: the `- Style:` line of its brief.md, or ""."""
    from vectorframes.gates import setting

    said = setting(project, "Style")
    return "" if normalize(said) in ("", "own") else pick(said)


def command(name: str, project: str | Path | None = None) -> str:
    return f"python -m vectorframes styles {name}" + (f" --project {project}" if project else "")


def read(name: str, project: str | Path | None = None) -> str:
    """STYLE.md, ready to print. With a project it is recorded, written in brief.md, and its look.py is put in place if nothing was drawn yet."""
    name = pick(name)
    path, tail = HOME / name / "STYLE.md", ""
    if project is not None:
        if of(project) != name:
            _write_brief(Path(project) / "brief.md", name)
        if start(project, name):
            tail = f"\n{Path(project) / 'look.py'} now has the palette and the pieces of this style."
        skills.record_read(project, f"style/{name}", path)
    return f"{skills.body(path.read_text(encoding='utf-8'))}\n{tail}\n[end of style {name}. Its images: {HOME / name / 'images'}]"


def _write_brief(brief: Path, name: str) -> None:
    md = brief.read_text(encoding="utf-8")
    line = f"- Style: {name}"
    new = re.sub(r"^- Style:.*$", line, md, count=1, flags=re.MULTILINE)
    if new == md:                                                              # a brief from before styles existed
        new = re.sub(r"^(- Request:.*)$", lambda m: f"{m[1]}\n{line}", md, count=1, flags=re.MULTILINE)
    brief.write_text(new, encoding="utf-8")


def start(project: str | Path, name: str) -> bool:
    """Put the look.py of the style in the project, unless it already has decisions of its own."""
    look = Path(project) / "look.py"
    if look.is_file() and not re.search(r"^PALETTE = \{\} ", look.read_text(encoding="utf-8"), flags=re.MULTILINE):
        return False
    look.write_text((HOME / name / "look.py").read_text(encoding="utf-8"), encoding="utf-8")
    return True


def missing(project: str | Path, stage_skills: list[str]) -> list[str]:
    """The command that delivers the style, if this stage draws and the production has not read it."""
    if not (name := of(project)) or not set(stage_skills) & set(USED_BY):
        return []
    return [] if any(r["doc"] == f"style/{name}" for r in skills.load_log(project)["reads"]) else [command(name, project)]


__all__ = ["named_in", "names", "of", "pick", "read", "start", "words"]
