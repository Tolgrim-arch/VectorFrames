"""The recipes: whole kinds of video that the user approved, each with a request that calls it, a skill that explains it and a starter, a film that already works to begin from.

To add one: a folder in `vectorframes/starters/` (beats.md, video.py with its line `# STARTER:`, look.py, and any other file that the film reads), a skill, and a line in RECIPES. Nothing else has to know it:
`new` recognises the request and copies the starter, brief.md says `Recipe: <skill>`, and `status` does not let the starter through as if it were the video.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

HOME = Path(__file__).parent / "starters"
_SPOKEN = r"\b(?:con (?:mi |una |tu )?(?:voz|narracion|locucion|narrador)|voz en off|narrad[oa]s?|with (?:a |my )?(?:voice|narration)|voice ?over|narrated)\b"
_AS_A_TOOL = r"\b(?:us(?:a|ando|e|ing)|utiliz\w+|aprovech\w+|integr\w+|funcionalidades|funciones|features|con|with)(?: (?!sobre\b|about\b|de un\b)\w+){0,8} (?:mi|mis|tu|my|your) repo\w*"   # a repository that helps to make the video is not its subject
_KIND = r"(?:shorts?|videos?|reels?|clips?|tiktoks?|animacion(?:es)?|animations?)"


@dataclass(frozen=True)
class Recipe:
    skill: str
    folder: str                      # in starters/
    label: str                       # what `new` calls it
    story: str                       # what the starter tells, to know when nothing of it is left
    styles: tuple[str, ...]          # the drawing it was made with. A request that names another style does not call it
    asks: tuple[str, ...]            # patterns over the request in lower case and without accents: one is enough
    unless: str = ""                 # and this one must not be there

    def files(self) -> list[Path]:
        return sorted(p for p in (HOME / self.folder).iterdir() if p.is_file() and p.name != "look.py")


RECIPES = (
    Recipe("vf-medical-short", "medical", "medical short", "a scraped knee", ("vector-irasutoya", "pixelbeat"), (
        rf"\b{_KIND}(?: (?!sobre\b)\w+)? (?:medic[oa]s?|de medicina)\b", rf"\bmedical {_KIND}\b", rf"\b{_KIND} (?:de|con|of|with) (?:informacion medica|medical information)\b",
        r"\bscience in 8 ?bits?\b", r"\b(?:como|igual que|estilo|like) (?:\w+ ){0,5}(?:mordedura|snake ?bite)\b", r"\b(?:pasa|ocurre|sucede|hace|happens)(?: \w+){0,3} (?:en|dentro de|in|inside) (?:tu|el|su|nuestro|your|the) (?:cuerpo|body)\b")),
    Recipe("vf-repo-short", "repo", "short about a GitHub repository", "VectorFrames itself, and the video of a dog", ("vector-irasutoya", "pixelbeat"), (
        r"\brepo(?:s|sitor(?:io|ios|y|ies))?\b", r"\bgithub com \w+ \w+", r"\b(?:proyectos?|herramientas?|librerias?|projects?|tools?|tendencias?|trending)(?: \w+){0,3} github\b", r"\bgithub(?: \w+){0,2} (?:tendencias?|trending|projects?)\b"),
        r"\b(?:polemic\w+|controvers\w+|noticias?|news|demandas?|lawsuits?|en mi repo\w*|in my repo\w*|(?:sube|guarda|push|commit)\w*(?: \w+){0,4} repo\w*)\b|" + _AS_A_TOOL),
    Recipe("vf-news-short", "news", "short about news or a controversy", "a game that was switched off (The Crew)", ("vector-irasutoya", "pixelbeat"), (
        r"\b(?:polemic\w+|controvers\w+|escandalos?|scandals?|noticias?|news)\b", r"\btendencias?(?: \w+){0,3} (?:video ?juegos?|juegos|gaming|consolas?)\b", r"\b(?:trends?|trending)(?: \w+){0,3} (?:games?|gaming|videogames?)\b",
        r"\b(?:demanda|demando|cierre|cerro|despidos?|cancelo|cancelacion|lawsuit|layoffs?|shut ?down|shuts down)\b.*\b(?:video ?juegos?|juegos?|estudio|games?|studio|ubisoft|nintendo|sony|playstation|xbox|microsoft|electronic arts|ea|activision|blizzard|bioware|rockstar|valve|steam|epic|sega|capcom|konami|square enix|bethesda|riot)\b")),
)


def find(request: str, styles: Sequence[str] = ()) -> Recipe | None:
    """The recipe that a request calls, or None. Not if it wants a voice, nor if it names (`styles`) a drawing that the starter does not have."""
    from vectorframes.styles import words

    said = words(request)
    if re.search(_SPOKEN, said):
        return None
    return next((r for r in RECIPES if any(re.search(p, said) for p in r.asks) and not (r.unless and re.search(r.unless, said)) and set(styles) <= set(r.styles)), None)


def of(project: str | Path) -> Recipe | None:
    """The one written in brief.md."""
    from vectorframes.gates import setting

    name = setting(Path(project), "Recipe")
    return next((r for r in RECIPES if r.skill == name), None)


def start(project: Path, recipe: Recipe, name: str) -> None:
    """Copy its film into a new project, where its styles are already in look.py."""
    for f in recipe.files():
        (project / f.name).write_text(f.read_text(encoding="utf-8").replace("{name}", name), encoding="utf-8")
    look, more = project / "look.py", HOME / recipe.folder / "look.py"
    if more.is_file():
        look.write_text(look.read_text(encoding="utf-8").rstrip() + "\n" + more.read_text(encoding="utf-8"), encoding="utf-8")


def todo(project: str | Path) -> str:
    """What this recipe needs and the project still lacks, before anything is written; or ""."""
    from vectorframes import gates, github

    d, r = Path(project), of(project)
    if not r or r.folder != "repo":
        return ""
    if (d / github.FILE).is_file() and not github.load(d).get("starter"):
        return ""
    return f"python -m vectorframes repo {github.named_in(gates.setting(d, 'Request')) or '<owner/name>'} --project {d}"


__all__ = ["RECIPES", "Recipe", "find", "of", "start", "todo"]
