"""Quality gates: the agent criticises its own deliverables in rounds, and the tool checks the criticism is real.

A gate reviews one or more deliverables against the questions in its protocol (vf-creative-review/references).
Each round is a file, `reviews/<gate>-<n>.md`. Code cannot judge whether a story is good. It can check that:

- the deliverables have no structural error before anyone reviews them;
- every question has its own answer, with a quote that really is in the deliverable or an image that exists;
- a round with open defects is followed by changed files and another round, never by a ticked box;
- a deliverable edited after its review is reviewed again;
- running out of rounds or time is recorded as unresolved, never as approved.
"""

from __future__ import annotations

import hashlib
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from vectorframes import skills
from vectorframes.text import normalize

MODES = ("autonomous", "assisted", "supervised")
DELIVERABLES = ("video", "script", "storyboard", "boards")  # storyboard: written and reviewed; boards: also drawn
STATUS = ("open", "fixed", "rejected", "unresolved")


# ----------------------------------------------------------------------------- settings (brief.md)
def setting(project: str | Path, label: str, default: str = "") -> str:
    f = Path(project) / "brief.md"
    m = re.search(rf"^- {re.escape(label)}:[ \t]*(.*)$", re.sub(r"<!--.*?-->", "", f.read_text(encoding="utf-8")), flags=re.MULTILINE) if f.is_file() else None
    return (m.group(1).strip() if m else "") or default


def mode(project: str | Path) -> str:
    v = setting(project, "Mode", "autonomous").split()[0].lower()
    if v not in MODES:
        raise ValueError(f"brief.md: unknown mode {v!r}; use {', '.join(MODES)}")
    return v


def deliverable(project: str | Path) -> str:
    """What the user asked for. A production that owes only a script ends when its script passes review."""
    v = setting(project, "Deliver", "video").split()[0].lower()
    if v not in DELIVERABLES:
        raise ValueError(f"brief.md: unknown Deliver {v!r}; use {', '.join(DELIVERABLES)}")
    return v


def mode_error(project: str | Path) -> str:
    """What is wrong with the Mode or Deliver line of brief.md, or nothing."""
    try:
        mode(project)
        deliverable(project)
    except ValueError as exc:
        return str(exc)
    return ""


def asks_user(project: str | Path, gate: str) -> bool:
    """Does this production want the person to approve this gate? Never in autonomous mode."""
    m = mode(project)
    return m == "supervised" or (m == "assisted" and gate in re.findall(r"\w+", setting(project, "Ask approval at").lower()))


def budget(project: str | Path) -> tuple[int, float]:
    """(rounds per gate, minutes per gate)."""
    num = lambda label, d: float((re.search(r"[\d.]+", setting(project, label)) or [d])[0])
    return max(1, int(num("Review rounds", 3))), num("Review minutes", 45)


def names() -> list[str]:
    """The gates of a video with a voice, in order. A gate of another format says so in the registry."""
    return [n for n, g in skills.registry()["gates"].items() if not g.get("format")]


# ----------------------------------------------------------------------------- files
def digest(project: str | Path, files: list[str]) -> str:
    """Fingerprint of the files. 'storyboard.md#prose' covers only what the scenes show, not camera or sound tweaks."""
    h = hashlib.sha256()
    for f in files:
        if f.endswith("#prose"):
            from vectorframes.storyboard import parse

            src = Path(project) / f.removesuffix("#prose")
            beats = parse(src.read_text(encoding="utf-8")) if src.is_file() else []
            h.update(repr([(b.id, b.cue, *(b.get(k) for k in ("picture", "happens", "says", "carries"))) for b in beats]).encode())
            continue
        p = Path(project) / f
        h.update(f.encode() + b"\0" + (p.read_bytes().replace(b"\r\n", b"\n") if p.is_file() else b"-") + b"\0")
    return h.hexdigest()[:16]


@dataclass
class Defect:
    title: str
    fields: dict[str, str]

    @property
    def status(self) -> str:
        return (re.findall(r"[a-z]+", self.fields.get("status", "").lower()) or [""])[0]

    @property
    def reason(self) -> str:
        return self.fields.get("status", "").partition(":")[2].strip()

    @property
    def blocks(self) -> bool:
        return self.status == "unresolved" and "blocks" in self.fields.get("status", "").lower().split(":")[0]


@dataclass
class Review:
    path: Path
    round: int
    inputs: str
    locks: str
    started: str
    reviewer: str
    weakest: str
    answers: dict[str, dict[str, str]]
    defects: list[Defect]
    asked: list[str]                # question ids of this round: a question added to the protocol later does not reopen it


def _fields(block: str) -> dict[str, str]:
    """'- Label: text' lines; indented or plain lines below one continue it."""
    out: dict[str, str] = {}
    last = ""
    for line in block.splitlines():
        m = re.match(r"^\s*[-*]\s*([A-Z][\w ]{2,24}):\s*(.*)$", line)
        if m:
            last = m.group(1).lower()
            out[last] = m.group(2).strip()
        elif last and line.strip():
            out[last] = f"{out[last]} {line.strip()}".strip()
    return out


def _section(md: str, title: str) -> str:
    m = re.search(rf"^## {title}[^\n]*\n(.*?)(?=^## |\Z)", md, flags=re.MULTILINE | re.DOTALL)
    return m.group(1) if m else ""


def _blocks(section: str) -> list[tuple[str, str]]:
    parts = re.split(r"^### +", section, flags=re.MULTILINE)[1:]
    return [(p.partition("\n")[0].strip(), p.partition("\n")[2]) for p in parts]


def parse_review(path: Path) -> Review:
    raw = path.read_text(encoding="utf-8")
    meta = dict(re.findall(r"(\w+)=(\S+)", (re.search(r"<!-- review (.*?) -->", raw) or ["", ""])[1]))
    md = re.sub(r"<!--.*?-->", "", raw, flags=re.DOTALL)
    head = _fields(md.split("\n## ")[0])
    answers = {t.split("]")[0].strip("[ "): _fields(b) for t, b in _blocks(_section(md, "Questions"))}
    return Review(path, int(meta.get("round", 0)), meta.get("inputs", ""), meta.get("locks", ""), meta.get("started", ""),
                  head.get("reviewer", ""), head.get("weakest part", ""), answers, [Defect(t, _fields(b)) for t, b in _blocks(_section(md, "Defects"))],
                  [q for q in meta.get("questions", "").split(",") if q] or list(answers))


def reviews(project: str | Path, gate: str) -> list[Review]:
    rows = [parse_review(p) for p in (Path(project) / "reviews").glob(f"{gate}-*.md")]
    return sorted(rows, key=lambda r: r.round)


def questions(gate: str) -> list[tuple[str, str]]:
    md = (skills.HOME / skills.registry()["gates"][gate]["protocol"]).read_text(encoding="utf-8")
    return re.findall(r"^- \[([\w-]+)\] (.+)$", md, flags=re.MULTILINE)


# ----------------------------------------------------------------------------- evaluation
def _quoted(text: str) -> list[str]:
    return [q for q in re.findall(r'"([^"]+)"|“([^”]+)”|«([^»]+)»', text) for q in q if q.strip()]


def _flat(text: str) -> str:
    return " ".join(w for w in (normalize(x) for x in re.findall(r"[\wÀ-ÿ#']+", text)) if w)


def _evidence(text: str, corpus: str, images: list[str]) -> bool:
    quotes = [_flat(q) for q in _quoted(text)]
    if any(q and (len(q) >= 8 or " " in q) and f" {q} " in f" {corpus} " for q in quotes):
        return True
    return any(name in text for name in images) and len(re.findall(r"\w+", text)) >= 6


def _quotable(d: Path, spec: dict) -> str:
    return "\n".join((d / f).read_text(encoding="utf-8") for f in spec["quotes"] if (d / f).is_file())


def _snapshot(review: Path) -> Path:
    return review.with_suffix(".reviewed.txt")


def problems(project: str | Path, gate: str, r: Review) -> list[str]:
    """What makes this round incomplete or not credible."""
    d, spec = Path(project), skills.registry()["gates"][gate]
    # Correcting a defect removes the sentence that showed it: what was reviewed is kept next to the round and still counts.
    seen_then = _snapshot(r.path)
    corpus = _flat(_quotable(d, spec) + "\n" + (seen_then.read_text(encoding="utf-8") if seen_then.is_file() else ""))
    images = [p.name for k in ("review", "build") for p in (d / k).glob("*.png")] if spec["images"] else []      # build/music.png: the picture of the sound, which a question names
    need = "quote the deliverable" + (" or name an image in review/ or build/ and say what is seen in it" if spec["images"] else "")
    out = []
    if not r.reviewer:
        out.append("'Reviewer' is blank: independent (another agent, clean context) or same agent")
    if not _evidence(r.weakest, corpus, images):
        out.append(f"'Weakest part' must {need}: every version has one")
    seen: dict[str, str] = {}
    for qid in r.asked or [q for q, _ in questions(gate)]:
        a = r.answers.get(qid, {})
        ans, ev = a.get("answer", ""), a.get("evidence", "")
        if len(re.findall(r"\w+", ans)) < 6:
            out.append(f"[{qid}] needs an answer in a sentence, not a tick")
        elif _flat(ans) in seen:
            out.append(f"[{qid}] repeats the answer of [{seen[_flat(ans)]}]")
        elif not _evidence(ev, corpus, images):
            out.append(f"[{qid}] evidence must {need}")
        seen.setdefault(_flat(ans), qid)
    evs = [_flat(a.get("evidence", "")) for a in r.answers.values()]
    if len(evs) >= 4 and len(set(evs)) < len(evs) / 2:
        out.append("most answers share the same evidence: look at the rest of the deliverable")
    stages = skills.registry()["stages"]
    for x in r.defects:
        lacks = [k for k in ("where", "origin", "impact", "fix") if not x.fields.get(k)]
        if lacks:
            out.append(f"defect {x.title!r} lacks {', '.join(lacks)}")
        elif x.fields["origin"].split()[0].lower().rstrip(",.;") not in stages:
            out.append(f"defect {x.title!r}: origin must be one of {', '.join(stages)}")
        if x.status not in STATUS:
            out.append(f"defect {x.title!r}: status must start with {', '.join(STATUS)}")
        elif x.status in ("rejected", "unresolved") and len(x.reason.split()) < 4:
            out.append(f"defect {x.title!r}: write the reason, '{x.status}: why'")
        elif x.status == "unresolved" and not re.match(r"unresolved,? *(ships|blocks)", x.fields["status"].lower()):
            out.append(f"defect {x.title!r}: say whether it 'ships' or 'blocks': 'unresolved, ships: why'")
        elif x.status == "unresolved" and not exhausted(project, gate):
            out.append(f"defect {x.title!r}: there is review budget left, so fix it instead of leaving it unresolved")
    if r.round == 1 and any(x.status == "fixed" for x in r.defects):
        out.append("round 1 cannot mark a defect as fixed: leave it open, correct the files and verify it in round 2")
    return out


def exhausted(project: str | Path, gate: str) -> bool:
    rounds, minutes = budget(project)
    rs = reviews(project, gate)
    if not rs:
        return False
    t0 = datetime.strptime(rs[0].started, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    return len(rs) >= rounds or (datetime.now(timezone.utc) - t0).total_seconds() > minutes * 60


@dataclass
class Gate:
    name: str
    state: str                      # none | incomplete | open | stale | blocked | approval | passed
    problems: list[str] = field(default_factory=list)
    origin: str = ""                # earliest stage a defect comes from
    todo: str = ""
    known: list[str] = field(default_factory=list)  # defects that ship unresolved

    @property
    def passed(self) -> bool:
        return self.state == "passed"


def _taken_over(project: str | Path, name: str) -> bool:
    """A later gate that covers the same files has begun, so their changes are its business: a correction that it orders does not reopen this one."""
    reg, whole = skills.registry()["gates"], lambda g: {f.removesuffix("#prose") for f in reg[g]["locks"]}
    later = list(reg)[list(reg).index(name) + 1:]
    return any(whole(name) <= whole(g) and reviews(project, g) for g in later)


def gate(project: str | Path, name: str) -> Gate:
    spec, stages = skills.registry()["gates"][name], skills.registry()["stages"]
    cmd = f"python -m vectorframes critique {project} {name}"
    rs = reviews(project, name)
    if not rs:
        return Gate(name, "none", todo=cmd)
    r = rs[-1]
    if bad := problems(project, name, r):
        return Gate(name, "incomplete", bad, todo=f"complete {r.path}")
    opened = [x for x in r.defects if x.status == "open"]
    if opened:
        origin = min((x.fields["origin"].split()[0].lower().rstrip(",.;") for x in opened), key=stages.index)
        found = [f"{x.title} (from {x.fields['origin']}): {x.fields['fix']}" for x in opened]
        if exhausted(project, name) and digest(project, spec["inputs"]) == r.inputs:
            return Gate(name, "open", found, origin, f"the review budget is used, which is not an approval. Fix them and run `{cmd} --over-budget`, "
                        f"or write in {r.path} 'unresolved, ships: why' or 'unresolved, blocks: why'")
        return Gate(name, "open", found, origin, f"correct the files, starting at the {origin} stage, then: {cmd}")
    if digest(project, spec["locks"]) != r.locks and not _taken_over(project, name):
        return Gate(name, "stale", [f"changed after round {r.round} (any of: {', '.join(spec['locks'])})"], todo=cmd)
    known = [f"{x.title}: {x.reason}" for x in r.defects if x.status == "unresolved"]
    if any(x.blocks for x in r.defects):
        return Gate(name, "blocked", known, todo="tell the user what blocks the production and what you tried")
    if asks_user(project, name) and not any(a["gate"] == name and a["locks"] == r.locks for a in skills.load_log(project)["approvals"]):
        return Gate(name, "approval", todo=f'show the result to the user and wait; then: python -m vectorframes approve {project} {name} "<their words>"')
    return Gate(name, "passed", known=known)


def require_plan(project: str | Path) -> None:
    """The storyboard is written and reviewed before anything is drawn: correcting words is cheap, redrawing is not."""
    g = gate(project, "plan")
    if not g.passed:
        raise RuntimeError(f"nothing is drawn before the written storyboard has passed its review (state: {g.state}). Write art.md and storyboard.md, then: "
                           f"{g.todo}")


def critique(project: str | Path, name: str, *, measured: list[str] | None = None, over_budget: bool = False) -> Path:
    """Open the next review round (or raise with what has to happen first)."""
    d, reg = Path(project), skills.registry()
    if name not in reg["gates"]:
        raise ValueError(f"unknown gate {name!r}: use one of {', '.join(reg['gates'])}")
    spec = reg["gates"][name]
    if todo := skills.missing_reads(d, [*spec["skills"], "vf-creative-review"]):
        raise RuntimeError("this production has not consulted what the gate judges. Run first:\n  " + "\n  ".join(todo))
    rs = reviews(d, name)
    now = digest(d, spec["inputs"])
    if rs:
        last = rs[-1]
        if bad := problems(d, name, last):
            raise RuntimeError(f"complete {last.path} first:\n- " + "\n- ".join(bad))
        if any(x.status == "open" for x in last.defects) and now == last.inputs:
            raise RuntimeError(f"{last.path} has open defects and {', '.join(spec['inputs'])} have not changed since: correct them first")
        if gate(d, name).passed and not over_budget:
            raise RuntimeError(f"{name} already passed for this version: continue with `python -m vectorframes status {d}` (--over-budget reviews it again)")
        if exhausted(d, name) and not over_budget and any(x.status == "open" for x in last.defects):
            raise RuntimeError(f"the review budget of {name!r} is used: see `python -m vectorframes status {d}` (or --over-budget)")
    n = len(rs) + 1
    asked = questions(name)
    lines = [f"# Review: {name}, round {n}", (f"<!-- review round={n} inputs={now} locks={digest(d, spec['locks'])} started={skills.now()} "
             f"questions={','.join(q for q, _ in asked)} -->"), "",
             f"Reviewed: {', '.join(f for f in spec['inputs'] if (d / f).is_file())}"
             + (f" and the images in {d / 'review'} (open them)" if spec["images"] else ""),
             "", "<!-- Evidence, and the weakest part: "
             + ("name the image file and say in several words what is seen in it, or copy" if spec["images"] else "copy")
             + " a literal phrase from the files, between quotes. -->",
             "- Reviewer:", "- Weakest part:", ""]
    if measured:
        lines += ["## Measured by the tool", "", *(f"- {m}" for m in measured), ""]
    lines += ["## Questions", ""]
    for qid, q in asked:
        lines += [f"### [{qid}] {q}", "- Answer:", "- Evidence:", ""]
    lines += ["## Defects", "",
              "<!-- One block per defect. A quote or image as evidence; the stage where it was born; what the viewer loses; the concrete change.",
              "### What is wrong, in one line", "- Where:", f"- Origin: {' | '.join(reg['stages'])}", "- Impact:", "- Fix:",
              "- Status: open     (later: fixed | rejected: why it was not a defect | unresolved, ships: why | unresolved, blocks: why)", "-->", ""]
    for x in (rs[-1].defects if rs else []):
        if x.status == "open":
            lines += [f"### {x.title}", *(f"- {k.capitalize()}: {x.fields.get(k, '')}" for k in ("where", "origin", "impact", "fix")),
                      "- Status: <!-- open again, or fixed: look at the new version before you say so -->", ""]
    out = d / "reviews" / f"{name}-{n}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    _snapshot(out).write_text(_quotable(d, spec), encoding="utf-8")
    return out


def approve(project: str | Path, name: str, words: str) -> None:
    g = gate(project, name)
    if g.state != "approval":
        raise RuntimeError(f"gate {name!r} is not waiting for the user (state: {g.state})")
    log = skills.load_log(project)
    log["approvals"].append({"gate": name, "locks": reviews(project, name)[-1].locks, "words": words, "at": skills.now()})
    skills.save_log(project, log)


def production_report(project: str | Path) -> str:
    """production.md: what was consulted, reviewed, corrected and left unresolved. Facts only."""
    d, log = Path(project), skills.load_log(project)
    out = [f"# Production record: {d.name}", "", f"- Mode: {mode(d)}", f"- Written: {skills.now()}", "",
           "## Knowledge delivered to the agent", "(proof that the text was printed, not that it was applied)", ""]
    for r in log["reads"]:
        name, _, ref = r["doc"].partition("/")
        try:
            same = skills.version(skills.locate(name, ref or None)[1]) == r["version"]
        except (ValueError, OSError):
            same = False
        out.append(f"- {r['doc']} · {r['version']} · {r['at']}" + ("" if same else " · the skill has changed since"))
    out += ["", "## Reviews", ""]
    for name in names():
        rs, g = reviews(d, name), gate(d, name)
        last = {x.title: x.status for r in rs for x in r.defects}
        n = Counter(last.values())
        out.append(f"- {name}: {g.state}, {len(rs)} round(s), {len(last)} defect(s) found, {n['fixed']} fixed, "
                   f"{n['rejected']} rejected, {n['unresolved']} unresolved" + (f"; reviewer: {rs[-1].reviewer}" if rs else ""))
        out += [f"  - unresolved: {k}" for k in g.known]
    out += ["", "## Approvals by the user", "", *(f"- {a['gate']}: \"{a['words']}\" ({a['at']})" for a in log["approvals"])]
    if not log["approvals"]:
        out.append("- none requested")
    out += ["", "## Events", "", *(f"- {e['at']} {e['what']}" for e in log["events"])]
    return "\n".join(out) + "\n"
