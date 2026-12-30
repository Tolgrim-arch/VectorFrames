"""The skill registry: which knowledge exists, when it applies, and what each production actually consulted.

`.claude/skills/registry.json` is the index and `.claude/skills/<name>/` the only copy of every skill.
`read` prints one document and records its version in the project's production.json. That proves the text was
delivered to the agent, not that it was applied: application is judged by the gates (gates.py).
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = ROOT / ".claude" / "skills"
POINTERS = ROOT / ".agents" / "skills"
MAX_BYTES = 12_000  # one document must fit in one tool result of every agent without being cut
DESCRIPTIONS_BUDGET = 8_000  # all descriptions together: the agents list them at once, and Codex falls back to 8,000 characters


def registry() -> dict:
    return json.loads((HOME / "registry.json").read_text(encoding="utf-8"))


def frontmatter(md: str) -> dict[str, str]:
    m = re.match(r"---\n(.*?)\n---\n", md, flags=re.DOTALL)
    return dict(re.findall(r"^(\w+):\s*(.+)$", m.group(1), flags=re.MULTILINE)) if m else {}


def body(md: str) -> str:
    return re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.DOTALL).strip()


def version(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")


def locate(name: str, ref: str | None = None) -> tuple[str, Path]:
    """(document id, file) for a skill, or for one of its references."""
    skills = registry()["skills"]
    if name not in skills:
        raise ValueError(f"unknown skill {name!r}: use one of {', '.join(skills)}")
    if ref is None:
        return name, HOME / name / "SKILL.md"
    ref = Path(ref).stem
    known = [Path(r).stem for r in skills[name]["references"]]
    if ref not in known:
        raise ValueError(f"{name} has no reference {ref!r}: " + (f"use one of {', '.join(known)}" if known else "it has none"))
    return f"{name}/{ref}", HOME / name / "references" / f"{ref}.md"


# ----------------------------------------------------------------------------- production log
def load_log(project: str | Path) -> dict:
    f = Path(project) / "production.json"
    log = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    return {"reads": [], "approvals": [], "events": [], **log}


def save_log(project: str | Path, log: dict) -> None:
    (Path(project) / "production.json").write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def record_event(project: str | Path, what: str) -> None:
    log = load_log(project)
    log["events"].append({"at": now(), "what": what})
    save_log(project, log)


def record_read(project: str | Path, doc: str, path: Path) -> None:
    log = load_log(project)
    log["reads"] = [r for r in log["reads"] if r["doc"] != doc] + [{"doc": doc, "version": version(path), "at": now()}]
    save_log(project, log)


def read(name: str, ref: str | None = None, project: str | Path | None = None) -> str:
    """The document, ready to print; with a project, the consultation is recorded."""
    doc, path = locate(name, ref)
    md = path.read_text(encoding="utf-8")
    text = body(md)
    tail = []
    refs = registry()["skills"][name]["references"]
    if ref is None and refs:
        p = f" --project {project}" if project else ""
        tail.append("\nReferences of this skill. Read each one whose condition is true for this video:")
        tail += [f"- {'ALWAYS' if r.get('always') else 'when ' + r['when']}: python -m vectorframes read {name} {Path(k).stem}{p}" for k, r in refs.items()]
    if project is not None:
        record_read(project, doc, path)
    return "\n".join([text, *tail, f"\n[end of {doc}, {len(text.splitlines())} lines: if you did not see the start, open {path}]"])


def missing_reads(project: str | Path, names: list[str]) -> list[str]:
    """Commands still to run: the skills and their ALWAYS references that this production has not consulted, its style and the tools that the user named."""
    from vectorframes import catalog, styles

    seen, skills, out = {r["doc"] for r in load_log(project)["reads"]}, registry()["skills"], []
    for n in names:
        if n not in seen:
            out.append(f"python -m vectorframes read {n} --project {project}")
        out += [f"python -m vectorframes read {n} {Path(k).stem} --project {project}"
                for k, r in skills[n]["references"].items() if r.get("always") and f"{n}/{Path(k).stem}" not in seen]
    return [*styles.missing(project, names), *catalog.missing(project, names), *out]


# ----------------------------------------------------------------------------- integrity
def pointer(name: str) -> str:
    """What `.agents/skills/<name>/SKILL.md` must contain (Codex and Antigravity look there)."""
    head = (HOME / name / "SKILL.md").read_text(encoding="utf-8").split("---\n")[1]
    return (f"---\n{head}---\n\nRun `python -m vectorframes read {name} --project <slug>` from the repository root and follow it (without a project,\n"
            f"read `.claude/skills/{name}/SKILL.md`). That is the only copy of this skill; this pointer is generated by\n"
            "`python -m vectorframes skills sync`.\n")


def sync() -> list[Path]:
    """Regenerate the pointers and remove the ones whose skill no longer exists."""
    names, out = registry()["skills"], []
    for n in names:
        f = POINTERS / n / "SKILL.md"
        f.parent.mkdir(parents=True, exist_ok=True)
        if not f.is_file() or f.read_text(encoding="utf-8") != pointer(n):
            f.write_text(pointer(n), encoding="utf-8")
            out.append(f)
    for d in POINTERS.iterdir():
        if d.is_dir() and d.name not in names:
            for f in d.iterdir():
                f.unlink()
            d.rmdir()
            out.append(d)
    return out


def check() -> list[str]:
    """Problems that would let an agent miss a skill: unregistered or missing files, stale pointers, oversized or orphan references."""
    reg, bad = registry(), []
    skills = reg["skills"]
    on_disk = {p.parent.name for p in HOME.glob("*/SKILL.md")}
    bad += [f"{n}: has a folder but is not in registry.json" for n in sorted(on_disk - skills.keys())]
    bad += [f"{n}: is in registry.json but has no SKILL.md" for n in sorted(skills.keys() - on_disk)]
    for n in sorted(on_disk & skills.keys()):
        s, md = skills[n], (HOME / n / "SKILL.md").read_text(encoding="utf-8")
        fm = frontmatter(md)
        if fm.get("name") != n or not 40 <= len(fm.get("description", "")) <= 1024:
            bad.append(f"{n}: frontmatter needs name: {n} and a description of 40-1024 characters")
        files = {f"references/{p.name}" for p in (HOME / n / "references").glob("*.md")}
        bad += [f"{n}: {f} is not registered" for f in sorted(files - s["references"].keys())]
        bad += [f"{n}: registered reference {f} does not exist" for f in sorted(s["references"].keys() - files)]
        bad += [f"{n}: {k} is empty" for k in ("stage", "use_when", "deliverables", "accepted_when") if not s.get(k)]
        bad += [f"{n}: depends on unknown skill {d!r}" for d in s["depends"] if d not in skills]
        for f in [HOME / n / "SKILL.md", *(HOME / n / r for r in files)]:
            text = f.read_text(encoding="utf-8")
            if len(text.encode()) > MAX_BYTES:
                bad.append(f"{f.relative_to(ROOT)}: {len(text.encode())} bytes; split it (limit {MAX_BYTES})")
            bad += [f"{f.relative_to(ROOT)}: mentions unknown skill {m!r}" for m in set(re.findall(r"`(vf-[a-z-]+)`", text)) - skills.keys()]
            for m in re.finditer(r"`(?:(vf-[a-z-]+)/)?references/([\w-]+\.md)`", text):
                if not (HOME / (m.group(1) or n) / "references" / m.group(2)).is_file():
                    bad.append(f"{f.relative_to(ROOT)}: broken reference {m.group(0)}")
        ptr = POINTERS / n / "SKILL.md"
        if not ptr.is_file() or ptr.read_text(encoding="utf-8") != pointer(n):
            bad.append(f"{n}: the pointer in .agents/skills is missing or stale (run `python -m vectorframes skills sync`)")
    total = sum(len(frontmatter((HOME / n / "SKILL.md").read_text(encoding="utf-8")).get("description", "")) for n in on_disk & skills.keys())
    if total > DESCRIPTIONS_BUDGET:
        bad.append(f"the descriptions of the skills add up to {total} characters; the budget is {DESCRIPTIONS_BUDGET}: make them shorter")
    for g, spec in reg["gates"].items():
        bad += [f"gate {g}: unknown skill {n!r}" for n in spec["skills"] if n not in skills]
        if not (HOME / spec["protocol"]).is_file():
            bad.append(f"gate {g}: protocol {spec['protocol']} does not exist")
    bad += [f"{p.parent.name}: pointer without a skill" for p in POINTERS.glob("*/SKILL.md") if p.parent.name not in skills]
    return bad
