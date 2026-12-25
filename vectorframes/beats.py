"""Projects without a voice, made on the beat: `vectorframes.pulse` inside the usual commands.

`new --request "... estilo pixelbeat ..."` scaffolds one (brief.md says `Format: pulse`). Then the same words as in any project: `status`, `check`, `boards`, `preview`,
`mix`, `critique <slug> pulse` and `render`. There is no narration, so story.md, script.md, storyboard.md and the voice do not exist here: `beats.md` replaces them.

This module works before anything is installed; numpy is needed only to draw and to sound.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

FORMAT = "pulse"
COMMANDS = ("check", "preview", "boards", "look", "review", "mix", "render", "build", "lint", "music", "critique", "gif")
NO_VOICE = {"voice": "", "intake": "", "hooks": "", "animatic": " Its plan is beats.md; its images: python -m vectorframes boards {d}"}

TEMPLATES = {
    "beats.md": """# Beats: {name}

<!-- Skill: vf-pulse. Written before any drawing. -->

## Question
<!-- What the viewer wants to know in the first second, and in which beat they know it. -->

## Tempo
<!-- - Bpm, bars and seconds, and where they come from: the real speed of the thing, halved until it gives one hit per beat (tempo_for), or the pace that the topic asks. -->

## Map
<!-- One line per part, in order, covering all the beats: - 0..8: what is seen | what is heard
Say which action falls on which beat, and what the music does. Something happens on nearly every beat; the music never goes silent. -->

## Loop
<!-- Why the last frame leads into the first. -->
""",
    "video.py": '''"""{name}. The plan is beats.md. Look at it: python -m vectorframes boards {name}. Make it: python -m vectorframes render {name}"""

import math  # noqa: F401
from pathlib import Path

from vectorframes.project import project_look
from vectorframes.pulse import Camera, Clock, Pulse, Song, Spin, box, cylinder, gear, hud, join, track  # noqa: F401

look = project_look(Path(__file__).parent)      # materials, skies and signs of the style: change them for this video
ck = Clock(120, 16)                             # bpm, bars: 32 s
song = Song(ck, "engine", [(0, "kick hat bass")])
v = Pulse(ck, song, theme=look.THEME, line=look.LINE)

# Declare what happens: v.on("name", [beats], "clack"), v.sign(0, 7.75, ["TITLE"]), v.tag(...). Then draw it with the same names: v.glow("name", t).


@v.draw
def picture(c, t):
    c.sky(look.SKY)


pulse = v
''',
}

MIXED = '''"""{name}. The plan is beats.md. Sharp scenes on the beat, with pixelbeat inside (vectorframes/pulse/film.py).
Look at it: python -m vectorframes boards {name}. Make it: python -m vectorframes render {name}"""

from pathlib import Path

from vectorframes import styles
from vectorframes.project import project_look
from vectorframes.pulse import Clock, Pulse, Song

look = project_look(Path(__file__).parent)      # the style that draws the scenes
px = project_look(styles.HOME / "pixelbeat")    # materials, skies and signs of pixelbeat
ck = Clock(120, 16)                             # bpm, bars: 32 s
song = Song(ck, "arcade", [(0, "kick hat bass")])
v = Pulse(ck, song, theme=px.THEME, line=px.LINE)

# Declare what happens: v.on("name", [beats], "clack"), v.sign(0, 7.75, ["TITLE"]). Then draw it with the same names.


def machine(c, t):
    c.sky(px.SKY)


@v.scene(0, 64)                                 # one function for each part; together they cover every beat
def part(s):
    return [s.pixels("window", machine)]


pulse = v
'''


# A style that is not pixelbeat, without pixels: only sharp scenes.
SCENES = re.sub(r"(?m)^from vectorframes import styles\n|^px = .*\n|^def machine.*\n    c\.sky.*\n\n\n", "", MIXED).replace(", with pixelbeat inside", "").replace(", theme=px.THEME, line=px.LINE", "").replace(
    '    return [s.pixels("window", machine)]', '    return []                                     # elements of VectorFrames at 1080 x 1920')

_MUSIC = r"(?:musica|cancion|ritmo|beat|music|song)"
_ASKED = (r"\bformato pulse\b", r"\bpulse format\b", rf"\bsincroni[zc]\w*(?: \w+){{0,3}} {_MUSIC}\b", rf"\bal (?:ritmo|compas|son)(?: \w+){{0,2}} {_MUSIC}\b", rf"\b(?:synced|synchroni[sz]ed) (?:to|with)(?: \w+){{0,2}} {_MUSIC}\b", r"\b(?:on|to) the beat\b",
          r"\bsin (?:voz|narracion|locucion|narrador|texto ni voz)\b", r"\b(?:without|no) (?:a )?(?:voice|narration|voice ?over)\b")


def asked_in(request: str) -> bool:
    """Does a request describe this format without naming it? "todo sincronizado con una musica buenisima", "sin voz, al ritmo de la musica"."""
    from vectorframes.styles import words

    return any(re.search(p, words(request)) for p in _ASKED)


_MEDICAL = (r"\b(?:shorts?|videos?|reels?|clips?|tiktoks?|animacion(?:es)?)(?: (?!sobre\b)\w+)? (?:medic[oa]s?|de medicina)\b", r"\bmedical (?:shorts?|videos?|reels?|clips?|animations?)\b", r"\b(?:shorts?|videos?|reels?) (?:de|con|of|with) (?:informacion medica|medical information)\b",
            r"\bscience in 8 ?bits?\b", r"\b(?:como|igual que|estilo|like) (?:\w+ ){0,5}(?:mordedura|snake ?bite)\b", r"\b(?:pasa|ocurre|sucede|hace|happens)(?: \w+){0,3} (?:en|dentro de|in|inside) (?:tu|el|su|nuestro|your|the) (?:cuerpo|body)\b")
_SPOKEN = r"\b(?:con (?:mi |una |tu )?(?:voz|narracion|locucion|narrador)|voz en off|narrad[oa]s?|with (?:a |my )?(?:voice|narration)|voice ?over|narrated)\b"
MEDICAL = ("vector-irasutoya", "pixelbeat")                                           # characters outside the body, pixels inside it


def medical_in(request: str) -> bool:
    """Does a request ask for a short like the one of the snakebite ("un short medico de como se cierra un corte", "que pasa en tu cuerpo si...")? Not if it wants a voice."""
    from vectorframes.styles import words

    said = words(request)
    return any(re.search(p, said) for p in _MEDICAL) and not re.search(_SPOKEN, said)


# ----------------------------------------------------------------------------- which projects are of this kind
def _defines(script: Path) -> bool:
    return script.is_file() and re.search(r"^pulse\s*=", script.read_text(encoding="utf-8"), flags=re.MULTILINE) is not None


def is_pulse(project: str | Path) -> bool:
    from vectorframes.gates import setting

    d = Path(project)
    return setting(d, "Format").lower() == FORMAT or (not (d / "script.md").is_file() and _defines(d / "video.py"))


def find(arg: str) -> Path | None:
    """video.py of the pulse project called `arg` (a folder, a name under projects/ or the script), or None."""
    p = Path(arg)
    if p.suffix == ".py":
        return p if _defines(p) else None
    return next((d / "video.py" for d in (p, Path("projects") / arg) if d.is_dir() and is_pulse(d)), None)


def all_projects() -> list[Path]:
    return [d for d in sorted(Path("projects").glob("*/")) if is_pulse(d)]


def scaffold(project: Path, name: str, *, mixed: bool = False, sharp: bool = False, medical: bool = False) -> None:
    """Leave in a new project the files of this kind only. mixed: pixelbeat together with another style. sharp: another style alone, or a look of its own.
    medical: the starter of a medical short (skill vf-medical-short)."""
    for f in ("story.md", "script.md", "art.md", "storyboard.md", "sound_design.py"):
        (project / f).unlink(missing_ok=True)
    (project / "audio").rmdir()
    for f, text in TEMPLATES.items():
        (project / f).write_text((text if f != "video.py" else SCENES if sharp else MIXED if mixed else text).format(name=name), encoding="utf-8")
    if medical:                                                                       # a whole film that works, to be told again with another story
        home = Path(__file__).parent / "starters" / "medical"
        for f in ("beats.md", "video.py"):
            (project / f).write_text((home / f).read_text(encoding="utf-8").replace("{name}", name), encoding="utf-8")
        look = project / "look.py"
        look.write_text(look.read_text(encoding="utf-8").rstrip() + "\n" + (home / "look.py").read_text(encoding="utf-8"), encoding="utf-8")
    brief = project / "brief.md"
    md = brief.read_text(encoding="utf-8")
    more = f"\n- Format: {FORMAT}" + ("\n- Recipe: vf-medical-short" if medical else "")
    brief.write_text(re.sub(r"^(- Style:.*)$", lambda m: m[1] + more, md, count=1, flags=re.MULTILINE), encoding="utf-8")


def load(script: str | Path):
    import runpy
    import traceback

    from vectorframes.pulse import Pulse

    if not Path(script).is_file():
        raise FileNotFoundError(f"{script} not found")
    try:
        v = runpy.run_path(str(script)).get("pulse")
    except ModuleNotFoundError:                                                 # this machine is not ready: the command says how to prepare it
        raise
    except Exception as exc:
        traceback.print_exc()
        raise RuntimeError(f"{script} failed: {type(exc).__name__}: {exc}") from exc
    if not isinstance(v, Pulse):
        raise RuntimeError(f"{script} must define `pulse`, a vectorframes.pulse.Pulse")  # noqa: TRY004
    return v


# ----------------------------------------------------------------------------- the plan
def plan_problems(md: str) -> list[str]:
    """What beats.md lacks."""
    md = re.sub(r"<!--.*?-->", "", md, flags=re.DOTALL)
    part = {m[1]: m[2].strip() for m in re.finditer(r"^## (\w+)\s*\n(.*?)(?=^## |\Z)", md, flags=re.MULTILINE | re.DOTALL)}
    out = [f"beats.md: '## {s}' is empty" for s in ("Question", "Tempo", "Map", "Loop") if not part.get(s)]
    rows = re.findall(r"^\s*- *(\d+(?:\.\d+)?)(?: *(?:\.\.|-|to) *(\d+(?:\.\d+)?))? *: *(.*(?:\n(?!\s*- )[^\n]+)*)", part.get("Map", ""), flags=re.MULTILINE)
    if part.get("Map") and len(rows) < 3:
        out.append("beats.md: '## Map' needs a line per part, as in '- 0..8: what is seen | what is heard'")
    last = 0.0
    for a, b, text in rows:
        seen, _, heard = text.partition("|")
        if not seen.strip() or not heard.strip():
            out.append(f"beats.md: beat {a} says what is {'heard' if seen.strip() else 'seen'} but not what is {'seen' if heard.strip() else 'heard'} (seen | heard)")
        if float(a) < last - 1e-6:
            out.append(f"beats.md: beat {a} comes after {last:g}: write them in order")
        elif b and float(a) > last + 1e-6 and rows[0][0] != a:
            out.append(f"beats.md: nothing between beats {last:g} and {a}")
        last = float(b or a)
    return out


# ----------------------------------------------------------------------------- where it is
def measured(script: Path, v=None, *, known_only: bool = False) -> dict | None:
    """{"facts", "events", "problems"} of a video. Painting it to know them takes up to a minute, so they are kept while nothing changes."""
    from vectorframes import delivery

    def measure() -> dict:
        film = v or load(script)
        return {"facts": film.facts(), "events": bool(film.events), "problems": film.check() if film.events else []}

    if not (script.parent / "brief.md").is_file():                               # a loose script may read anything: nothing is kept
        return None if known_only else measure()
    return delivery.measured(script.parent, None if known_only else measure)


def status(project: Path, *, quick: bool = False):
    """The same answer as for a project with a voice: stage, what is wrong, what to read, the next command."""
    from vectorframes import catalog, gates, lessons, skills, story, styles
    from vectorframes.guide import Status
    from vectorframes.project import is_fresh

    d, st, cmd = Path(project), Status(Path(project)), "python -m vectorframes"
    how = (*filter(None, [gates.setting(d, "Recipe")]), "vf-pulse")                  # a recipe is the skill of a whole kind of video

    def stop(stage: str, todo: str, skill: tuple = (), problems: list[str] | None = None):
        st.stage, st.todo, st.problems = stage, todo, problems or []
        st.lessons = [str(x) for x in lessons.for_status(stage, d.parent)]
        st.read = skills.missing_reads(d, list(skill))
        return st

    if bad := gates.mode_error(d):
        return stop("brief", "fix that line of brief.md", problems=[bad])
    try:
        style = ", ".join(styles.all_of(d))
    except ValueError as exc:
        return stop("brief", "fix the Style line of brief.md", problems=[str(exc)])
    if not any((d / "reviews").glob("*.md")):
        st.notes += catalog.hints(d)
    st.done.append(f"brief ({gates.mode(d)} mode, format pulse: no voice, every action on the music{f', style {style}' if style else ''})")
    errs = [str(f) for f in story.check_stage(d, "research") if f.level == "error"]
    if errs:
        return stop("research", f"fill in brief.md, write {d / 'research.md'}, then: {cmd} check {d}", ("vf-research",), errs)
    st.done.append("research")
    errs = plan_problems((d / "beats.md").read_text(encoding="utf-8") if (d / "beats.md").is_file() else "")
    if errs:
        return stop("beats, written", f"write {d / 'beats.md'} (no drawing yet), then: {cmd} check {d}", how, errs)
    st.done.append("beats written")
    if (d / "video.py").is_file() and re.search(r"^# STARTER:", (d / "video.py").read_text(encoding="utf-8"), flags=re.MULTILINE):
        return stop("video", f"tell the story of beats.md in {d / 'video.py'}, part by part, looking at each one: {cmd} preview {d} --beats 0 2 5. When nothing of the starter is left, delete its line '# STARTER:'", how,
                    ["video.py still tells the story of the starter (a scraped knee)"])
    try:
        now = measured(d / "video.py", known_only=quick)
    except RuntimeError as exc:
        return stop("video", f"correct {d / 'video.py'}", how, [str(exc)])
    if now is None:
        return stop("video", f"{cmd} status {d}", (), ["not measured on this machine yet: ask for this project alone (it takes up to a minute the first time)"])
    if not now["events"]:
        return stop("video", f"declare the events of beats.md in {d / 'video.py'} and draw them, part by part, looking at each one: {cmd} preview {d} --beats 0 0.5 1", how,
                    ["nothing happens in video.py yet"])
    if errs := now["problems"]:
        return stop("video", f"correct {d / 'video.py'}, then: {cmd} check {d}", how, errs)
    st.done.append("video drawn: " + now["facts"])
    if not is_fresh(d, "beats"):
        return stop("images", f"{cmd} boards {d}, then open {d / 'review'}/beats_*.png", how)
    g = gates.gate(d, "pulse")
    if not g.passed:
        label = {"none": "not reviewed yet", "incomplete": "the review is not complete", "open": "defects to correct", "stale": "changed since its review", "blocked": "BLOCKED",
                 "approval": "waiting for the user's approval, as brief.md asks"}[g.state]
        return stop(f"review: {label}", g.todo, ("vf-creative-review",), g.problems)
    st.done.append(f"reviewed ({len(gates.reviews(d, 'pulse'))} rounds)")
    st.notes += [f"ships with a known defect: {k}" for k in g.known]
    out, sources = d / "build" / "video.mp4", [d / "video.py", d / "look.py"]
    if not out.is_file() or any(s.is_file() and s.stat().st_mtime > out.stat().st_mtime for s in sources):
        return stop("render", f"{cmd} render {d}")
    st.done.append(f"rendered: {out}")
    return stop("delivery", f"send {out} with the facts of `{cmd} rhythm {out}`. Say that the sound was measured and not listened to. Then: {cmd} deliver {d} --where <where the user has it>")


# ----------------------------------------------------------------------------- commands
def refuse(cmd: str, d: Path) -> str:
    return f"{d} has no voice: its format is pulse (picture and music on the beat), so `{cmd}` does not apply.{NO_VOICE[cmd].format(d=d)} See: python -m vectorframes status {d}"


def run(a: argparse.Namespace, script: Path) -> int:
    from vectorframes import project as pj

    d, cmd = script.parent, a.cmd
    is_project = (d / "brief.md").is_file()
    if cmd == "check":
        errs = plan_problems((d / "beats.md").read_text(encoding="utf-8") if (d / "beats.md").is_file() else "") if is_project else []
        if is_project:
            from vectorframes import story

            errs = [str(f) for f in story.check_stage(d, "research") if f.level == "error"] + errs
        now = measured(script)
        errs += now["problems"] if now["events"] else ["video.py: nothing happens yet"]
        print(now["facts"])
        print("\n".join(errs) or "no measured problems. That is not the same as good: look at every beat with `boards`")
        return int(bool(errs))
    v = load(script)
    if cmd in ("build", "lint"):
        print(f"{v.facts()}\nThis format has no HTML to {cmd}: `check` it, look at it with `boards` and `render` it")
        return 0
    if cmd == "music":
        print(f"{v.facts()}\nThe music is written in {script}: Song(clock, style, sections). Styles:")
        from vectorframes.pulse import STYLES

        print("\n".join(f"{n:9s} {s.use}" for n, s in STYLES.items()) + f"\nHear it: python -m vectorframes mix {d}")
        return 0
    if cmd in ("boards", "review", "look"):
        for p in v.sheets(d / "review"):
            print(p)
        if is_project:
            pj.stamp(d, "beats")
        print("\n".join(measured(script, v)["problems"]) or "no measured problems")
        print("Now open the image(s) above and look at them before going on.")
        return 0
    if cmd == "preview":
        beats = getattr(a, "beats", None)
        if a.at:
            times = a.at
        elif beats:
            times = [v.clock.at(b) for b in beats]
        else:
            t0, t1 = a.t0 or 0.0, v.clock.duration if a.t1 is None else a.t1
            times = [t0 + (t1 - t0) * (i + 0.5) / a.count for i in range(a.count)]
        if bad := [t for t in times if not 0 <= t < v.clock.duration]:
            raise ValueError(f"{bad[0]:g} s is outside the video, which lasts {v.clock.duration:.2f} s ({v.clock.beats} beats)")
        print(v.sheet((Path(a.out) if a.out else d / "build") / "sheet.png", times=times, columns=min(6, len(times))))
        return 0
    if cmd == "gif":
        out = Path(a.out) if a.out else d / "build" / "video.gif"
        print(v.gif(out, start=a.start or 0.0, end=a.end, width=a.width, fps=a.fps, colors=a.colors))
        print(f"{out.stat().st_size / 1e6:.1f} MB")
        return 0
    if cmd == "mix":
        out = v.export_audio(d / "mix.m4a")
        lufs, peak = pj._ebur128(out)
        print(f"{out}: {v.clock.duration:.2f} s, {lufs} LUFS, true peak {peak} dBTP. {v.facts()}")
        from vectorframes import musiclab

        print(musiclab.report(out, d / "build" / "music.png"))
        print(v.balance())
        return 0
    if cmd == "critique":
        return _critique(a, d, v)
    return _render(a, d, script, v, is_project)


def _critique(a, d: Path, v) -> int:
    from vectorframes import gates
    from vectorframes.project import is_fresh

    if a.gate not in (None, "pulse", "final"):
        raise ValueError(f"a pulse project has one review: python -m vectorframes critique {d} pulse")
    if a.gate is None:
        print(f"pulse: {gates.gate(d, 'pulse').state}")
        return 0
    if errs := plan_problems((d / "beats.md").read_text(encoding="utf-8")) + measured(d / "video.py", v)["problems"]:
        raise RuntimeError("correct the measured problems before reviewing:\n- " + "\n- ".join(errs))
    if not is_fresh(d, "beats"):
        raise RuntimeError(f"the images are not of the current version: python -m vectorframes boards {d}")
    path = gates.critique(d, "pulse", measured=[v.facts(), "nobody has listened to this mix: timing and level are measured, taste is not"], over_budget=a.over_budget)
    print(f"{path}\nAnswer every question in it with evidence, list the defects, correct them and run critique again.\n")
    print(path.read_text(encoding="utf-8"))
    return 0


def _render(a, d: Path, script: Path, v, is_project: bool) -> int:
    from vectorframes import delivery, gates, rhythm

    errs = measured(script, v)["problems"]
    if is_project and a.quality != "draft" and not a.skip_story_check:
        g = gates.gate(d, "pulse")
        if errs or not g.passed:
            print("\n".join(errs + ([] if g.passed else [f"review: {g.state}. Next: {g.todo}"])), file=sys.stderr)
            print(f"error: not rendered. Correct that, or use --quality draft for a test (status: python -m vectorframes status {d})", file=sys.stderr)
            return 2
    elif errs:
        print("warning: " + "\nwarning: ".join(errs), file=sys.stderr)
    out = (Path(a.out) if a.out else d / "build") / "video.mp4"
    print(f"{v.facts()}\nrendering {v.clock.frames} frames...", flush=True)
    v.render(out)
    print(f"{out} ({out.stat().st_size / 1e6:.1f} MB)\n{rhythm.measure(out).report()}")
    from vectorframes import musiclab

    print(musiclab.report(out, out.with_name("music.png")))
    print(v.balance())
    if is_project:
        delivery.record(d, f"rendered, quality {a.quality}" + (", checks and reviews skipped" if a.skip_story_check else ""))
    return 0


__all__ = ["all_projects", "find", "is_pulse", "load", "medical_in", "plan_problems", "refuse", "run", "scaffold", "status"]
