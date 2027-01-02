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


def people_of(chosen: list[str] | None = None) -> str:
    """The style that draws the people of a video: the one that the user named, if it has people of its own, or the default one (`people: default` in its STYLE.md)."""
    known = names()
    return next((n for n in chosen or () if known[n].get("people")), next(n for n, h in known.items() if h.get("people") == "default"))


def listing() -> str:
    """Every style in one line, the default people first."""
    rows = sorted(names().items(), key=lambda r: {"default": 0, None: 1}.get(r[1].get("people"), 2))
    note = {"default": " [the people of every video, unless the user names another style]"}
    return "\n".join(f"{n}{note.get(h.get('people', ''), ' [' + h['people'] + ']' if h.get('people') else '')}: {h.get('description', '')}" for n, h in rows)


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


def all_named_in(request: str) -> list[str]:
    """The styles that a request asks for: the name has to come with the word style, because "vecinos" may be the topic. In a mix ("mezcla el estilo pixelbeat, shaders y vecinos") one
    "estilo" is enough for the whole list. The one that decides how the video is drawn goes first; pixelbeat, which is a format and lives inside any other, goes last."""
    link = r"(?:(?:de|visual|grafico|llamado|the|called|named|of|is|es) ){0,2}"
    known, found = names(), []
    for part in re.split(r"[.;:!?\n]+", request) + [request]:
        said = words(part)
        mix = re.search(r"\b(?:mezcl|combin|mix)\w*\b.*\b(?:estilos?|styles?)\b.*", said)
        listed = re.split(r"\b(?:para|sobre|about)\b", mix[0])[0] if mix else ""
        for n, head in known.items():
            for call in map(re.escape, _calls(n, head)):
                if n not in found and (re.search(rf"\b(?:estilo|style) {link}{call}\b|\b{call} style\b", said) or re.search(rf"\b{call}\b", listed)):
                    found.append(n)
    return sorted(found, key=lambda n: known[n].get("format") == "pulse")


def named_in(request: str) -> str:
    """The style that a request asks for, or ""."""
    return next(iter(all_named_in(request)), "")


def of(project: str | Path) -> str:
    """The style of a production: the `- Style:` line of its brief.md, or "". In a mix, the first of them."""
    return next(iter(all_of(project)), "")


def all_of(project: str | Path) -> list[str]:
    """Every style of a production: `- Style: vector-irasutoya, pixelbeat`."""
    from vectorframes.gates import setting

    said = setting(project, "Style")
    return [] if normalize(said) in ("", "own") else [pick(x) for x in said.split(",") if x.strip()]


def command(name: str, project: str | Path | None = None) -> str:
    return f"python -m vectorframes styles {name}" + (f" --project {project}" if project else "")


def read(name: str, project: str | Path | None = None) -> str:
    """STYLE.md, ready to print. With a project it is recorded, written in brief.md, and its look.py is put in place if nothing was drawn yet."""
    name = pick(name)
    path, tail = HOME / name / "STYLE.md", ""
    if project is not None:
        if name not in all_of(project):
            _write_brief(Path(project) / "brief.md", name)
        if name == of(project) and start(project, name):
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
    """The commands that deliver the styles, if this stage draws and the production has not read it."""
    if not set(stage_skills) & set(USED_BY):
        return []
    seen = {r["doc"] for r in skills.load_log(project)["reads"]}
    return [command(name, project) for name in all_of(project) if f"style/{name}" not in seen]


__all__ = ["all_named_in", "all_of", "listing", "named_in", "names", "of", "people_of", "pick", "read", "start", "words"]
