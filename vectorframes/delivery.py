"""What already left: which version of a project was sent to the user, and what was measured on this machine.

`status` starts from here. A video that was delivered owes nothing, and one that has not changed is not painted again to be judged.
MP4s are not in git, so a fresh clone can only know that a video was made if production.json says so.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from pathlib import Path

from vectorframes import gates, skills

HERE = Path(__file__).resolve().parent
_MD = ("script.md", "storyboard.md", "song.md")                                 # the other .md explain the video; these make it


def sources(project: str | Path) -> list[Path]:
    """The files that a change of the video would touch."""
    d = Path(project)
    return sorted({*d.glob("*.py"), *(d / f for f in (*_MD, "words.json", "repo.json") if (d / f).is_file()), *(p for p in (d / "assets").rglob("*") if p.is_file())})


def version(project: str | Path) -> str:
    """Fingerprint of what the video is made from. Line endings do not count: git changes them on Windows."""
    d, h = Path(project), hashlib.sha256()
    for p in sources(d):
        h.update(p.relative_to(d).as_posix().encode() + b"\0" + p.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()[:16]


# ----------------------------------------------------------------------------- rendered and delivered
def record(project: str | Path, what: str, **more: str) -> None:
    """An event of production.json with the version it speaks of."""
    log = skills.load_log(project)
    log["events"].append({"at": skills.now(), "what": what, "version": version(project), **{k: v for k, v in more.items() if v}})
    skills.save_log(project, log)


def last(project: str | Path) -> dict | None:
    """The last delivery, or None."""
    part = gates.setting(project, "Deliver", "video").split()[0].lower()             # who had the script and now wants the video is owed the video
    return next((e for e in reversed(skills.load_log(project)["events"]) if e["what"] == "delivered" and e.get("part", "video") == part), None)


def deliver(project: str | Path, where: str = "", note: str = "") -> None:
    record(project, "delivered", part=gates.deliverable(project), where=where, note=note)


def rendered(project: str | Path) -> dict | None:
    """The last final render of this very version, wherever it was made; or None. Drafts and renders that skipped the checks do not count."""
    now = version(project)
    return next((e for e in reversed(skills.load_log(project)["events"])
                 if e["what"].startswith("rendered, ") and "draft" not in e["what"] and "skipped" not in e["what"] and e.get("version") == now), None)


def changed(project: str | Path) -> bool:
    e = last(project)
    return bool(e) and e.get("version") != version(project)


def line(project: str | Path) -> str:
    """'delivered 2026-12-23: /path (note)', or nothing."""
    e = last(project)
    if not e:
        return ""
    return f"delivered {e['at'][:10]}" + (f": {e['where']}" if e.get("where") else "") + (f" ({e['note']})" if e.get("note") else "")


# ----------------------------------------------------------------------------- what was measured here
def _engine() -> str:
    """Changes when VectorFrames or a style does: an old measure would then say nothing."""
    files = sorted(p for home in (HERE, HERE.parent / "styles") for p in home.rglob("*") if p.suffix in (".py", ".js", ".json", ".dat"))
    return hashlib.sha256(repr([(str(p), s.st_size, s.st_mtime_ns) for p in files for s in [p.stat()]]).encode()).hexdigest()[:16]


def measured(project: str | Path, measure: Callable[[], dict] | None) -> dict | None:
    """The result of `measure()` for this version of the project and of the engine, kept in build/ (which is not in git).
    measure=None: only what is already known."""
    d = Path(project)
    f, key = d / "build" / "measured.json", f"{version(d)}-{_engine()}"
    try:
        kept = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        kept = {}
    if kept.get("key") == key:
        return kept["found"]
    if measure is None:
        return None
    found = measure()
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps({"key": key, "found": found}, ensure_ascii=False), encoding="utf-8")
    return found


__all__ = ["changed", "deliver", "last", "line", "measured", "record", "rendered", "sources", "version"]
