"""What past productions taught, kept in the repository: projects/LESSONS.md.

A session ends and its context is lost; a committed file is not. `status` shows the titles that belong to the current stage (short), and
`lessons show` gives the detail (on demand), so remembering does not fill the context of an agent.
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass
from pathlib import Path

from vectorframes.text import normalize

STAGES = ("research", "story", "script", "look", "storyboard", "motion", "build", "music", "sound", "voice", "any")
_HEAD = "# Lessons\n\nWhat past videos and the user's comments taught. Written with `python -m vectorframes lessons add`; edit or delete what stops being true. Commit it.\n"
_ENTRY = re.compile(r"^## (L\d+) · (\w+) · (\S+) · (.+?)[ \t]*\n(.*?)(?=^## L\d+ · |\Z)", re.MULTILINE | re.DOTALL)
# words in the stage names that `status` prints
_CLUES = (("storyboard", "storyboard"), ("script", "script"), ("research", "research"), ("story", "story"), ("look", "look"), ("art direction", "look"), ("styleframes", "look"),
          ("movement", "motion"), ("final", "motion"), ("scene images", "motion"), ("music", "music"), ("sound", "sound"), ("voice", "voice"), ("intake", "voice"), ("render", "build"))


@dataclass
class Lesson:
    id: str
    stage: str
    date: str
    title: str
    body: str

    def __str__(self) -> str:
        return f"{self.id} [{self.stage}] {self.title}"


def path(root: str | Path = "projects") -> Path:
    return Path(root) / "LESSONS.md"


def load(root: str | Path = "projects") -> list[Lesson]:
    f = path(root)
    return [Lesson(*(g.strip() for g in m.groups())) for m in _ENTRY.finditer(f.read_text(encoding="utf-8"))] if f.is_file() else []


def add(title: str, *, stage: str, why: str, project: str = "", root: str | Path = "projects") -> Lesson:
    title = re.sub(r"\s+", " ", title).strip()
    if stage not in STAGES:
        raise ValueError(f"unknown stage {stage!r}: use one of {', '.join(STAGES)}")
    if len(title.split()) < 4 or len(title) > 140:
        raise ValueError("the title is what the next agent reads: one instruction of 4 words to 140 characters")
    if len(why.split()) < 5:
        raise ValueError("--why needs what happened and how it was noticed: without evidence nobody can tell when the lesson stops being true")
    rows = load(root)
    if twin := next((x for x in rows if normalize(x.title) == normalize(title)), None):
        raise ValueError(f"already written as {twin.id}")
    new = Lesson(f"L{max((int(x.id[1:]) for x in rows), default=0) + 1:03d}", stage, datetime.datetime.now(datetime.timezone.utc).date().isoformat(), title, why.strip())
    f = path(root)
    f.parent.mkdir(parents=True, exist_ok=True)
    text = f.read_text(encoding="utf-8").rstrip("\n") + "\n" if f.is_file() else _HEAD
    seen = f"- Seen in: {project}\n" if project else ""
    # a line of the detail that looks like a heading would be read as another entry
    detail = re.sub(r"^#+[ \t]*", "", new.body, flags=re.MULTILINE)
    f.write_text(f"{text}\n## {new.id} · {stage} · {new.date} · {title}\n{seen}{detail}\n", encoding="utf-8")
    return new


def search(query: str, root: str | Path = "projects") -> list[Lesson]:
    """Lessons that contain every word of the query, or an id."""
    want = [normalize(w) for w in query.split()]
    return [x for x in load(root) if x.id.lower() == query.strip().lower() or all(w in " ".join(map(normalize, f"{x.id} {x.stage} {x.title} {x.body}".split())) for w in want)]


def for_status(label: str, root: str | Path) -> list[Lesson]:
    """Newest first, the ones for the stage that `status` names."""
    stage = next((s for clue, s in _CLUES if clue in label.lower()), "")
    return [x for x in reversed(load(root)) if x.stage in (stage, "any")][:6]
