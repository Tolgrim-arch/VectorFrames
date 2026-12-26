"""Where am I and what is missing: `vectorframes doctor` (this machine) and `vectorframes status` (a project).

Both are stdlib-only and work from a fresh clone before anything is installed, so an agent without context can
start with either one. `status` derives the stage from the files, never from a saved state that could go stale.
It also decides when the production is ready to move on, so nobody has to: see `gates.py`.
"""

from __future__ import annotations

import importlib.util
import platform
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# ----------------------------------------------------------------------------- doctor
@dataclass
class Check:
    name: str
    ok: bool
    needed_for: str
    fix: str
    required: bool = True

    def __str__(self) -> str:
        mark = "ok     " if self.ok else ("MISSING" if self.required else "absent ")
        return f"[{mark}] {self.name}: {self.needed_for}" + ("" if self.ok else f"\n          fix: {self.fix}")


def _install_node() -> str:
    return {"Darwin": "brew install node", "Windows": "winget install OpenJS.NodeJS.LTS"}.get(
        platform.system(), "install Node.js 22 or newer from https://nodejs.org")


def node_major() -> int | None:
    exe = shutil.which("node")
    if not exe:
        return None
    m = re.match(r"v(\d+)", subprocess.run([exe, "--version"], capture_output=True, text=True, check=False).stdout)
    return int(m.group(1)) if m else None


def doctor() -> list[Check]:
    from vectorframes.models import find_model
    from vectorframes.tools import FONTS, find, has_font

    def has(mod: str) -> bool:
        return importlib.util.find_spec(mod) is not None

    in_venv = sys.prefix != sys.base_prefix
    activate = ".venv\\Scripts\\activate" if platform.system() == "Windows" else ". .venv/bin/activate"
    enter = "" if in_venv else f'"{sys.executable}" -m venv .venv && {activate} && '
    pip = f'cd "{ROOT}" && {enter}python -m pip install -e'
    setup = f'cd "{ROOT}" && "{sys.executable}" -m vectorframes setup'
    node = node_major()
    return [
        Check("Python >= 3.10", sys.version_info >= (3, 10), f"everything (this is {platform.python_version()})", "use a newer Python"),
        Check("vectorframes package", has("vectorframes") and _installed(), "running video.py and sound_design.py from any folder",
              setup),
        Check("ffmpeg and ffprobe", bool(find("ffmpeg") and find("ffprobe")), "intake, sound mix, render, MP4 checks", setup),
        Check("resvg_py, Pillow and fontTools", has("resvg_py") and has("PIL") and has("fontTools"), "animatic, preview, review, letters that bend or fill", f'{pip} ".[preview]"'),
        Check("numpy", has("numpy"), "the style pixelbeat (vectorframes.pulse), `dither` and `rhythm`", f'{pip} ".[preview]"'),
        Check("Node.js >= 22 with npx", (node or 0) >= 22 and bool(shutil.which("npx")),
              f"lint and render (found: {f'v{node}' if node else 'none'})", _install_node()),
        Check("edge-tts", has("edge_tts"), "test voice for drafts and benchmarks, never for a final video (needs internet)", setup, required=False),
        Check("letters", all(map(has_font, FONTS)), "the rounded letters of vector-irasutoya and those of the balloons comic and juego; without them they fall back to another font", setup, required=False),
        Check("Whisper and its model", has("faster_whisper") and find_model("small") is not None,
              "more exact word times; without it intake uses the offline aligner",
              f'{pip} ".[asr]" && python -m vectorframes models install (needs access to the GitHub repository)', required=False),
    ]


def _installed() -> bool:
    from importlib.metadata import PackageNotFoundError, version

    try:
        return bool(version("vectorframes"))
    except PackageNotFoundError:
        return False


# ----------------------------------------------------------------------------- status
DELIVERED = "delivered"


@dataclass
class Status:
    project: Path
    done: list[str] = field(default_factory=list)
    stage: str = ""
    todo: str = ""
    read: list[str] = field(default_factory=list)      # commands that deliver the knowledge this stage needs
    problems: list[str] = field(default_factory=list)
    waiting: str = ""                                   # what the user owes, while work continues
    notes: list[str] = field(default_factory=list)
    lessons: list[str] = field(default_factory=list)    # titles that past videos left for this stage

    def __str__(self) -> str:
        lines = [f"{self.project}", *(f"  [x] {d}" for d in self.done), *([f"  [ ] {self.stage}"] if self.stage != DELIVERED else [])]
        lines += [f"      - {p}" for p in self.problems]
        if self.waiting:
            lines.append(f"Waiting for the user (keep working): {self.waiting}")
        lines += [f"Note: {n}" for n in self.notes]
        if self.lessons:
            lines += ["Learned in past videos (detail: python -m vectorframes lessons show <id>):", *(f"  {x}" for x in self.lessons)]
        if self.read:
            lines += ["Read first (this production has not consulted it yet):", *(f"  {r}" for r in self.read)]
        return "\n".join([*lines, f"Next: {self.todo}"])


def words_match_script(project: Path) -> bool:
    """False when script.md was edited after intake, so words.json times text nobody will say."""
    from vectorframes.align import load_words
    from vectorframes.project import narration_text
    from vectorframes.text import normalize, tokenize_script

    said = [normalize(w.text) for w in load_words(project / "words.json")]
    return said == [normalize(w.text) for w in tokenize_script(narration_text((project / "script.md").read_text(encoding="utf-8")))]


def mix_is_stale(project: Path) -> bool:
    """mix.m4a is clearly older than something it was made from (5 s slack: a git clone writes files in any order)."""
    mix = project / "mix.m4a"
    sources = [project / n for n in ("words.json", "storyboard.md", "sound_design.py", "video.py", "song.md")]
    return mix.is_file() and any(s.is_file() and s.stat().st_mtime > mix.stat().st_mtime + 5 for s in sources)


_WRITTEN = (("research", "research.md", "vf-research"), ("story", "story.md", "vf-storytelling"), ("script", "script.md", "vf-scriptwriting"))


def delivery_todo(d: Path, made: dict) -> str:
    """This version was rendered in another machine, and its MP4 is not in git."""
    cmd = "python -m vectorframes"
    return (f"this version was rendered on {made['at'][:10]}, in another machine. If the user has it: {cmd} deliver {d} --where <where>. "
            f"If not, or you are not sure: {cmd} render {d}, and send it")


def overview(found: list[Path]) -> str:
    """Every project: in full what is owed, and in one line what the user already has. It paints nothing, so it answers at once."""
    from vectorframes import delivery

    sent = [p for p in found if delivery.last(p)]
    parts = [str(status(p, quick=True)) for p in found if p not in sent]
    if sent:
        rows = [f"  {p.name}: {delivery.line(p)}" + (f". CHANGED SINCE: python -m vectorframes status {p.name}" if delivery.changed(p) else "") for p in sent]
        parts.append("\n".join(["Delivered: the user has these videos. Do not do them again; open one only if the user asks for a change.", *rows]))
    if sent and len(sent) == len(found):
        parts.append('Nothing is owed. For a new video: python -m vectorframes new <name> --request "<what the user asked for>" --language es')
    return "\n\n".join(parts)


def status(project: str | Path, *, quick: bool = False) -> Status:
    """quick: do not paint a video that was not measured on this machine."""
    from vectorframes import beats, delivery, gates

    d = Path(project)
    if delivery.last(d) and not delivery.changed(d):
        return Status(d, [delivery.line(d)], DELIVERED, f"nothing: the user has it. If they ask for a change: edit it, python -m vectorframes check {d}, and `status` goes on from there")
    if not gates.mode_error(d) and not (d / "build" / "video.mp4").is_file() and (made := delivery.rendered(d)):
        return Status(d, [f"rendered on {made['at'][:10]}, with every check and review passed"], "delivery", delivery_todo(d, made))
    st = beats.status(d, quick=quick) if beats.is_pulse(d) else _status(d)
    if delivery.last(d):
        st.notes.insert(0, f"{delivery.line(d)}, and changed since: what follows is about the new version")
    return st


def _status(d: Path) -> Status:
    from vectorframes import catalog, gates, lessons, skills, story, styles
    from vectorframes.project import animatic, is_fresh, timed_audio, tts_command, voice_files
    from vectorframes.storyboard import StoryboardError, parse

    st = Status(d)
    cmd = "python -m vectorframes"

    def stop(stage: str, todo: str, skill: str | tuple = (), problems: list[str] | None = None) -> Status:
        st.stage, st.todo, st.problems = stage, todo, problems or []
        st.lessons = [str(x) for x in lessons.for_status(stage, d.parent)]
        st.read = skills.missing_reads(d, [skill] if isinstance(skill, str) else list(skill))
        return st

    def gate(name: str) -> Status | None:
        g = gates.gate(d, name)
        if g.passed:
            n = len(gates.reviews(d, name))
            st.done.append(f"{name} reviewed ({n} round{'s' if n > 1 else ''})")
            st.notes += [f"{name} ships with a known defect: {k}" for k in g.known]
            return None
        label = {"none": "not reviewed yet", "incomplete": "the review is not complete", "open": "defects to correct", "stale": "changed since its review",
                 "blocked": "BLOCKED by an unresolved defect", "approval": "waiting for the user's approval, as brief.md asks"}[g.state]
        return stop(f"review of {name}: {label}", g.todo, "vf-creative-review", g.problems)

    if gates.mode_error(d):
        return stop("brief", "fix that line of brief.md", problems=[gates.mode_error(d)])
    try:
        style, tools = styles.of(d), [t.name for t in catalog.of(d)]
    except ValueError as exc:
        st.problems = [str(exc)]
        st.stage, st.todo = "brief", "fix the Style or Tools line of brief.md"
        return st
    if not gates.reviews(d, "plan"):                                           # once the storyboard is reviewed it is decided
        st.notes += catalog.hints(d)
    st.done.append(f"brief ({gates.mode(d)} mode{f', style {style}' if style else ''}{', tools: ' + ', '.join(tools) if tools else ''})")
    for stage, file, skill in _WRITTEN:
        errs = [str(f) for f in story.check_stage(d, stage) if f.level == "error"]
        if errs:
            first = "fill in brief.md, " if stage == "research" else ""
            return stop(stage, f"{first}write {d / file}, then: {cmd} check {d}", skill, errs)
        st.done.append(stage)
    if blocked := gate("script"):
        return blocked
    only = gates.deliverable(d)
    go_on = f"Then: {cmd} deliver {d}. If they then want the video, change Deliver to video in brief.md"
    if only == "script":
        return stop("delivery", f"send the narration of {d / 'script.md'} to the user, with its sources and any known defect. {go_on}")

    # From here the voice can arrive at any time: cues are words, so everything is built on estimated times meanwhile.
    voices, final, has_words = voice_files(d), voice_files(d, final=True), (d / "words.json").is_file()
    need_voice = ""
    if not final and tts_command(d):
        return stop("voice-over (a local engine is configured)", f"{cmd} voice {d}")
    if not voices:
        need_voice = f"the voice-over. `{cmd} voice {d}` prints the message to send once"
        st.waiting = need_voice
        if has_words:
            st.notes.append("words.json exists but its recording is not here (audio may be left out of git): ask the user for it")
    elif not has_words:
        return stop("intake", f"{cmd} intake {d}")
    elif final and timed_audio(d) not in ("", *(f.name for f in final)):
        return stop("intake", f"{cmd} intake {d}", problems=[f"words.json times {timed_audio(d)}, not {final[0].name}"])
    elif not words_match_script(d):
        return stop("intake", f"get a recording of the current script, then: {cmd} intake {d}", problems=["the narration in script.md is not the one timed in words.json"])
    elif final:
        st.done.append("voice-over recorded and timed")
    else:
        st.done.append("edge-tts test voice timed (never the final one)")
        need_voice = st.waiting = f"the final voice-over. `{cmd} voice {d}` prints the message to send once"

    # On paper first: idea and storyboard are written and reviewed before anything is drawn.
    errs = [str(f) for f in story.check_stage(d, "art") if f.level == "error"]
    if errs:
        pick = f"run `{cmd} styles` and `{cmd} tools` to pick or combine built-in styles and tools, then " if not style else ""
        return stop("art direction, written", f"{pick}write {d / 'art.md'} (no drawing yet), then: {cmd} check {d}", "vf-art-direction", errs)
    md = (d / "storyboard.md").read_text(encoding="utf-8") if (d / "storyboard.md").is_file() else ""
    errs = [] if parse(md) else ["no scenes yet"]
    if not errs:
        try:
            errs = [str(f) for f in story.check_storyboard(animatic(d)[0]) if f.level == "error"]
        except StoryboardError as exc:
            errs = [str(exc)]
    if errs:
        return stop("storyboard, written", f"write {d / 'storyboard.md'} (no drawing yet), then: {cmd} check {d}", "vf-storyboarding", errs)
    st.done.append("storyboard written")
    if blocked := gate("plan"):
        return blocked
    if only == "storyboard":
        return stop("delivery", f"send {d / 'storyboard.md'} to the user, with any known defect. {go_on}")

    errs = [str(f) for f in story.check_stage(d, "look") if f.level == "error"]
    if errs:
        return stop("art direction, drawn", f"write {d / 'look.py'} with the colours of art.md, then: {cmd} look {d} and open the image", "vf-art-direction", errs)
    if not is_fresh(d, "look") and not gates.gate(d, "look").passed:
        return stop("styleframes", f"{cmd} look {d}, then open {d / 'review' / 'look.png'}", "vf-art-direction")
    st.done.append("art direction with styleframes")
    if blocked := gate("look"):
        return blocked
    from vectorframes.cli import load

    try:
        comp = load(str(d / "video.py"), quiet=True)
    except RuntimeError as exc:  # one project that does not run must not hide the others
        missing = "optional package" in str(exc) or "ModuleNotFoundError" in str(exc)
        return stop("the code does not run", f"{cmd} doctor, and install what is missing" if missing else f"{cmd} check {d}, which shows where it fails", "vf-video-build", [str(exc)])
    if comp.placeholders:
        return stop("storyboard drawings", f"draw the key pose of each scene in {d / 'video.py'} with the pieces of look.py, then: {cmd} boards {d}",
                    ("vf-storyboarding", "vf-video-build"), [f"not drawn: {', '.join(comp.placeholders)}"])
    if not is_fresh(d, "boards") and not gates.gate(d, "storyboard").passed:
        return stop("storyboard drawings", f"{cmd} boards {d}, then open {d / 'review'}/boards_*.png", ("vf-storyboarding", "vf-video-build"))
    st.done.append("every scene is drawn")
    if blocked := gate("storyboard"):
        return blocked
    if only == "boards":
        return stop("delivery", f"send {d / 'review'}/boards_*.png and {d / 'storyboard.md'} to the user, with any known defect. {go_on}")
    if skills.missing_reads(d, ["vf-motion-design", "vf-motion-fx"]):
        return stop("movement", f"run `{cmd} moves` and animate the scenes in {d / 'video.py'}, checking ranges with: {cmd} preview {d} --from 2 --to 3",
                    ("vf-motion-design", "vf-motion-fx"))
    if skills.missing_reads(d, ["vf-music"]) or story.music_undecided(d):
        return stop("music", f"{cmd} music set {d} <mood>, write its curve with `Music:` in the scenes, then: {cmd} music check {d}", "vf-music",
                    [w] if (w := story.music_undecided(d)) else [])
    st.done.append("music decided")
    if need_voice:
        st.waiting = ""
        return stop("voice-over", f"{cmd} voice {d}, send that message if it was not sent, and wait for the recording: it is the only thing missing to time and mix. "
                    f"For a test video: {cmd} voice {d} --test, intake, mix and render --quality draft")
    if not (d / "mix.m4a").is_file() or mix_is_stale(d):
        return stop("sound", f"write {d / 'sound_design.py'}, then: {cmd} mix {d}", "vf-sound-design",
                    ["mix.m4a is older than the files it is made from"] if (d / "mix.m4a").is_file() else [])
    st.done.append("sound mix")
    if not is_fresh(d, "scenes"):
        return stop("scene images", f"{cmd} review {d}, then open {d / 'review'}/scene_*.png")
    if blocked := gate("final"):
        return blocked
    if not (d / "build" / "video.mp4").is_file():
        return stop("render", f"{cmd} lint {d} && {cmd} render {d}")
    st.done.append("rendered")
    return stop("delivery", f"send {d / 'build' / 'video.mp4'} to the user with the facts of production.md; never commit the video. Then: {cmd} deliver {d} --where <where the user has it>")
