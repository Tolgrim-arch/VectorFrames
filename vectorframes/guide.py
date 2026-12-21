"""Where am I and what is missing: `vectorframes doctor` (this machine) and `vectorframes status` (a project).

Both are stdlib-only and work from a fresh clone before anything is installed, so an agent without context can
start with either one. `status` derives the stage from the files, never from a saved state that could go stale.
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
    from vectorframes.tools import find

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
        Check("resvg_py and Pillow", has("resvg_py") and has("PIL"), "animatic, preview, review", f'{pip} ".[preview]"'),
        Check("Node.js >= 22 with npx", (node or 0) >= 22 and bool(shutil.which("npx")),
              f"lint and render (found: {f'v{node}' if node else 'none'})", _install_node()),
        Check("edge-tts", has("edge_tts"), "synthetic narration, only when the user asks for it (needs internet)", setup, required=False),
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
@dataclass
class Status:
    project: Path
    done: list[str] = field(default_factory=list)
    stage: str = ""
    todo: str = ""
    skill: str = ""
    problems: list[str] = field(default_factory=list)

    def __str__(self) -> str:
        lines = [f"{self.project}", *(f"  [x] {d}" for d in self.done), f"  [ ] {self.stage}"]
        lines += [f"      - {p}" for p in self.problems]
        lines += [f"Next: {self.todo}"]
        if self.skill:
            lines.append(f"Read: .claude/skills/{self.skill}/SKILL.md")
        return "\n".join(lines)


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
    sources = [project / n for n in ("words.json", "storyboard.md", "sound_design.py", "video.py")]
    return mix.is_file() and any(s.is_file() and s.stat().st_mtime > mix.stat().st_mtime + 5 for s in sources)


def status(project: str | Path) -> Status:
    from vectorframes import story
    from vectorframes.project import animatic, voice_files
    from vectorframes.storyboard import StoryboardError, parse

    d = Path(project)
    st = Status(d)
    cmd = "python -m vectorframes"

    def stop(stage: str, todo: str, skill: str = "", problems: list[str] | None = None) -> Status:
        st.stage, st.todo, st.skill, st.problems = stage, todo, skill, problems or []
        return st

    errs = [str(f) for f in story.check_project(d) if f.level == "error"]
    if errs:
        return stop("script", f"fill in brief.md, write script.md, then run: {cmd} check {d}", "vf-scriptwriting", errs)
    st.done.append("script passes check")
    has_words = (d / "words.json").is_file()
    voices = voice_files(d)
    if not voices:
        return stop("voice-over (GATE 1: the user approves the script and records it)",
                    f"send the user the script and wait; their recording goes in {d / 'audio'}. If they ask for a synthetic voice instead: {cmd} voice {d}", "vf-video-workflow",
                    ["words.json exists but its recording is not here (audio may be left out of git): ask the user for it"] if has_words else [])
    if not has_words:
        return stop("intake", f"{cmd} intake {d}", "vf-video-workflow")
    if not words_match_script(d):
        return stop("intake", f"get a recording of the current script, then run: {cmd} intake {d}", "vf-video-workflow",
                    ["the narration in script.md is not the one timed in words.json"])
    st.done.append("voice-over recorded and timed")
    md = (d / "storyboard.md").read_text(encoding="utf-8") if (d / "storyboard.md").is_file() else ""
    errs = [] if parse(md) else ["no scenes yet"]
    if not errs:
        try:
            errs = [str(f) for f in story.check_storyboard(animatic(d)[0]) if f.level == "error"]
        except StoryboardError as exc:
            errs = [str(exc)]
    if errs:
        return stop("storyboard", f"write storyboard.md, then run: {cmd} check {d} and {cmd} animatic {d}", "vf-storyboarding", errs)
    st.done.append("storyboard passes check (GATE 2: needs the user's approval)")
    from vectorframes.cli import load

    comp = load(str(d / "video.py"))
    if comp.placeholders:
        return stop("scenes", f"draw them in {d / 'video.py'} with @board.scene(name), before board.build()", "vf-video-build",
                    [f"still a placeholder: {', '.join(comp.placeholders)}"])
    st.done.append("every scene is drawn")
    if not (d / "mix.m4a").is_file() or mix_is_stale(d):
        return stop("sound mix", f"python {d / 'sound_design.py'}", "vf-sound-design",
                    ["mix.m4a is older than the files it is made from"] if (d / "mix.m4a").is_file() else [])
    st.done.append("sound mix")
    sheets = list((d / "review").glob("*.png"))
    if not sheets or max(p.stat().st_mtime for p in sheets) + 5 < (d / "video.py").stat().st_mtime:
        return stop("scene review", f"{cmd} review {d}, look at the PNGs, then show them to the user", "vf-video-workflow")
    st.done.append("review sheets (GATE 3: needs the user's approval)")
    if not (d / "build" / "video.mp4").is_file():
        return stop("render", f"{cmd} render {d}", "vf-video-build")
    st.done.append("rendered")
    return stop("delivery (GATE 4)", f"watch {d / 'build' / 'video.mp4'} and send it to the user; never commit it", "vf-video-workflow")
