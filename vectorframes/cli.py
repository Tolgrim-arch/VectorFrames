"""CLI: `vectorframes <command> <project>`; a project is a folder, a name under projects/, or a video script.

Expected problems end in one `error:` line that says what to do next (exit code 2); VECTORFRAMES_DEBUG=1 shows
the traceback. An exception inside the user's own video.py keeps its traceback.
"""

from __future__ import annotations

import argparse
import json
import os
import runpy
import shutil
import subprocess
import sys
import traceback
from pathlib import Path

from vectorframes.composition import Composition, compile_hyperframes
from vectorframes.tools import find

HYPERFRAMES = "hyperframes@0.10.58"


def load(script: str) -> Composition:
    from vectorframes.storyboard import StoryboardError

    if not Path(script).is_file():
        raise FileNotFoundError(f"{script} not found: pass a project folder or a Python file that defines `composition`")
    try:
        ns = runpy.run_path(script)
    except StoryboardError:
        raise
    except Exception as exc:
        traceback.print_exc()
        raise RuntimeError(f"{script} failed: {type(exc).__name__}: {exc}") from exc
    comp = ns.get("composition")
    if not isinstance(comp, Composition):
        raise SystemExit(f"{script}: must define a module-level `composition` (vectorframes.Composition)")
    return comp


def _npx(args: list[str], cwd: Path) -> int:
    if shutil.which("npx") is None:
        print("npx not found: install Node.js >= 22 to use HyperFrames (see `vectorframes doctor`)", file=sys.stderr)
        return 3
    quiet = {"HYPERFRAMES_NO_TELEMETRY": "1", "HYPERFRAMES_NO_UPDATE_CHECK": "1", "NPM_CONFIG_UPDATE_NOTIFIER": "false"}
    paths = {f"HYPERFRAMES_{n.upper()}_PATH": exe for n in ("ffmpeg", "ffprobe") if (exe := find(n))}
    return subprocess.call([shutil.which("npx"), "-y", HYPERFRAMES, *args], cwd=cwd, env={**quiet, **paths, **os.environ})


def resolve_project(arg: str) -> Path:
    """A project folder, or the name of one under projects/."""
    for d in (Path(arg), Path("projects") / arg):
        if (d / "script.md").is_file():
            return d
    known = sorted(p.parent.name for p in Path("projects").glob("*/script.md"))
    have = f"projects here: {', '.join(known)}" if known else "there are no projects under ./projects"
    raise FileNotFoundError(f"no project at {arg!r} (a folder with script.md); {have}. Create one: python -m vectorframes new <name>")


def resolve_script(arg: str) -> Path:
    """video.py of a project, or the script itself."""
    p = Path(arg)
    return p if p.suffix == ".py" else resolve_project(arg) / "video.py"


def _render_blockers(proj: Path, comp: Composition, a: argparse.Namespace) -> list[str]:
    from vectorframes.project import voice_files

    out = []
    if not (proj / "words.json").is_file():
        out.append(f"the voice is not timed yet, so cuts and captions are estimates: run `intake {proj}` (for a silent draft use `animatic {proj} --video`)")
    elif comp.audio is None and not voice_files(proj):
        out.append(f"there is no mix.m4a and no recording in {proj / 'audio'}: the video would be silent")
    if comp.placeholders and a.quality != "draft" and not a.allow_placeholders:
        out.append(f"scenes without artwork: {', '.join(comp.placeholders)}. Draw them with @board.scene(name) above board.build(), "
                   "or use --quality draft / --allow-placeholders")
    return out


def verify_video(path: Path, comp: Composition) -> list[str]:
    """Print what ffprobe measures and return what does not match the composition."""
    ffprobe = find("ffprobe")
    if not ffprobe:
        print("ffprobe not found: the MP4 was not checked", file=sys.stderr)
        return []
    raw = subprocess.run([ffprobe, "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=False).stdout
    info = json.loads(raw or "{}")
    streams = {s["codec_type"]: s for s in info.get("streams", [])}
    video, dur = streams.get("video", {}), float(info.get("format", {}).get("duration", 0))
    print(f"{path}: {video.get('width')}x{video.get('height')}, {dur:.2f} s, audio: {'yes' if 'audio' in streams else 'no'}")
    bad = []
    if (video.get("width"), video.get("height")) != (comp.width, comp.height):
        bad.append(f"size is not {comp.width}x{comp.height}")
    if abs(dur - comp.duration) > 0.25:
        bad.append(f"duration should be {comp.duration:.2f} s")
    if comp.audio is not None and "audio" not in streams:
        bad.append("the audio track is missing")
    return bad


def _story(a: argparse.Namespace) -> int:
    from vectorframes import story
    from vectorframes.project import animatic, scene_sheets
    from vectorframes.storyboard import StoryboardError, parse

    proj = resolve_project(a.project)
    md = (proj / "storyboard.md").read_text(encoding="utf-8") if (proj / "storyboard.md").is_file() else ""
    errors = 0
    if a.cmd == "check":
        found = story.check_project(proj, wpm=a.wpm)
        errors = sum(f.level == "error" for f in found)
        print("script.md\n" + ("\n".join(map(str, found)) or "no findings") + "\n")
        if not parse(md):
            print("storyboard.md: no scenes yet")
            return int(errors > 0)
    try:
        board, comp = animatic(proj)
    except StoryboardError as exc:
        print(exc, file=sys.stderr)
        return 1
    if not (proj / "words.json").is_file():
        print("(word times are estimated: the voice is not recorded yet)")
    if a.cmd == "check":
        found = story.check_storyboard(board)
        errors += sum(f.level == "error" for f in found)
        print(story.report(board, found))
        return int(errors > 0)
    for p in scene_sheets(comp, proj / "build" / "animatic"):
        print(p)
    if a.video:
        from vectorframes.preview import render_mp4

        print(render_mp4(comp, proj / "build" / "animatic.mp4", scale=0.4))
    return 0


def main(argv: list[str] | None = None) -> int:
    from vectorframes.storyboard import StoryboardError

    try:
        return _main(argv)
    except BrokenPipeError:  # `vectorframes ... | head`
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 1
    except StoryboardError as exc:
        print(exc, file=sys.stderr)
        return 1
    except (RuntimeError, ValueError, FileNotFoundError, FileExistsError, subprocess.CalledProcessError) as exc:
        if os.environ.get("VECTORFRAMES_DEBUG"):
            raise
        text = f"{Path(exc.cmd[0]).name} failed (its message is above)" if isinstance(exc, subprocess.CalledProcessError) else str(exc)
        print(f"error: {text}", file=sys.stderr)
        return 2


def _main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="vectorframes")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("build", "preview", "lint", "render"):
        p = sub.add_parser(name)
        p.add_argument("script", help="project (folder or name) or a Python file that defines `composition`")
        p.add_argument("-o", "--out", help="default: <project>/build, or ./build for a loose script")
        if name == "preview":
            p.add_argument("--count", type=int, default=8)
        if name == "render":
            p.add_argument("--quality", default="standard")
            p.add_argument("--skip-story-check", action="store_true", help="render a project even if `check` reports errors")
            p.add_argument("--allow-placeholders", action="store_true", help="render scenes that have no artwork yet")
            p.add_argument("--verbose", action="store_true", help="show HyperFrames' frame-by-frame progress")
    c = sub.add_parser("convert", help="convert audio between formats (wav, mp3, m4a, aac, ogg, opus, flac)")
    c.add_argument("src")
    c.add_argument("dst")
    c.add_argument("--rate", type=int)
    c.add_argument("--mono", action="store_true")
    c.add_argument("--normalize", action="store_true", help="loudness -14 LUFS (social media)")
    c.add_argument("--start", type=float, help="trim: start time in seconds")
    c.add_argument("--duration", type=float, help="trim: duration in seconds")
    tr = sub.add_parser("transcribe", help="word-by-word timestamps (ASR if installed, else offline script alignment)")
    tr.add_argument("audio")
    tr.add_argument("--script", help="text file with the narration script (recommended)")
    tr.add_argument("--backend", default="auto", choices=["auto", "faster-whisper", "vosk", "align"])
    tr.add_argument("--model", default="small", help="whisper size/path or vosk model dir")
    tr.add_argument("--language", default="es")
    tr.add_argument("-o", "--out", default="words.json")
    tr.add_argument("--srt", help="also write subtitles (.srt)")
    tr.add_argument("--srt-words", type=int, default=1, help="words per SRT cue (1 = word by word)")
    mo = sub.add_parser("models", help="install/list local speech models (offline use)")
    mo.add_argument("action", choices=["install", "list", "verify"])
    mo.add_argument("name", nargs="?", default="small")
    mo.add_argument("--force", action="store_true")
    sx = sub.add_parser("sfx", help="procedural sound effects (49 presets)")
    sx.add_argument("action", choices=["list", "render"])
    sx.add_argument("name", nargs="?")
    sx.add_argument("-o", "--out")
    sx.add_argument("--seed", type=int)
    sx.add_argument("--pitch", type=float, default=0.0)
    sx.add_argument("--length", type=float, default=1.0)
    nw = sub.add_parser("new", help="scaffold a video project (brief, script, storyboard, video.py, sound_design.py)")
    nw.add_argument("name")
    nw.add_argument("--request", default="")
    nw.add_argument("--language", default="es")
    nw.add_argument("--root", default="projects")
    it = sub.add_parser("intake", help="check a delivered voice-over and write word timings next to script.md")
    it.add_argument("project")
    it.add_argument("--audio", help="audio file (default: the file in <project>/audio/)")
    it.add_argument("--backend", default="auto", choices=["auto", "faster-whisper", "vosk", "align"])
    rv = sub.add_parser("review", help="per-scene PNG sheets for user approval before the final render")
    rv.add_argument("script", help="project (folder or name) or a Python file that defines `composition`")
    rv.add_argument("-o", "--out")
    ck = sub.add_parser("check", help="narrative checks on script.md and storyboard.md (exit 1 on errors)")
    ck.add_argument("project")
    ck.add_argument("--wpm", type=float, default=160)
    an = sub.add_parser("animatic", help="placeholder video from storyboard.md, before any artwork or voice exists")
    an.add_argument("project")
    an.add_argument("--video", action="store_true", help="also write a small MP4 (build/, ignored by git)")
    vo = sub.add_parser("voice", help="synthetic narration of script.md with edge-tts (online), when the user asks for it")
    vo.add_argument("project")
    vo.add_argument("--voice", help="for example es-ES-AlvaroNeural (all: `edge-tts --list-voices`); default: by project language")
    vo.add_argument("--rate", default="+0%", help="speed; write negative values with =, as in --rate=-10%%")
    sub.add_parser("setup", help="prepare this machine: .venv, all Python packages, ffmpeg, ffprobe and edge-tts")
    sub.add_parser("doctor", help="check this machine: what is missing, what it is for and how to install it")
    ss = sub.add_parser("status", help="where a project is in the pipeline and the exact next step (no name: all projects)")
    ss.add_argument("project", nargs="?")
    a = ap.parse_args(argv)
    if a.cmd == "setup":
        from vectorframes.tools import setup

        return setup()
    if a.cmd == "voice":
        from vectorframes.tts import synthesize

        proj = resolve_project(a.project)
        print(synthesize(proj, voice=a.voice, rate=a.rate))
        print(f"Next: python -m vectorframes intake {proj}", file=sys.stderr)
        return 0
    if a.cmd == "doctor":
        from vectorframes.guide import doctor

        checks = doctor()
        print("\n".join(map(str, checks)))
        bad = any(c.required and not c.ok for c in checks)
        print("\nInstall what is missing and run doctor again." if bad else "\nReady. Next: python -m vectorframes status")
        return int(bad)
    if a.cmd == "status":
        from vectorframes.guide import status

        found = [resolve_project(a.project)] if a.project else sorted(p.parent for p in Path("projects").glob("*/script.md"))
        print("\n\n".join(str(status(p)) for p in found) or
              "No projects yet.\nNext: python -m vectorframes new <name> --request \"<what the user asked for>\" --language es\n"
              "Read: .claude/skills/vf-video-workflow/SKILL.md")
        return 0
    if a.cmd in ("check", "animatic"):
        return _story(a)
    if a.cmd == "new":
        from vectorframes.project import new_project

        d = new_project(a.root, a.name, request=a.request, language=a.language)
        print(d)
        print(f"Next: python -m vectorframes status {d}", file=sys.stderr)
        return 0
    if a.cmd == "intake":
        from vectorframes.project import find_voice, intake, project_language, voice_files

        proj = resolve_project(a.project)
        if a.audio:
            audio = Path(a.audio)
            if not audio.is_file():
                raise FileNotFoundError(f"audio file not found: {audio}")
            if audio.resolve().parent != (proj / "audio").resolve():  # video.py and sound_design.py look for it there
                kept = proj / "audio" / audio.name
                if kept.exists() and kept.read_bytes() != audio.read_bytes():
                    raise FileExistsError(f"{kept} is a different recording: rename one of them")
                kept.parent.mkdir(exist_ok=True)
                audio = Path(shutil.copyfile(audio, kept))
        elif len(files := voice_files(proj)) > 1:
            raise RuntimeError(f"several recordings in {proj / 'audio'} ({', '.join(f.name for f in files)}): choose one with --audio <file>")
        else:
            audio = find_voice(proj)
        rep = intake(audio, (proj / "script.md").read_text(encoding="utf-8"), proj, backend=a.backend, language=project_language(proj))
        print(rep.markdown())
        return 0
    if a.cmd == "review":
        from vectorframes.project import scene_sheets

        script = resolve_script(a.script)
        comp = load(str(script))
        for p in scene_sheets(comp, a.out or script.parent / "review"):
            print(p)
        if comp.placeholders:
            print(f"warning: these scenes are still placeholders: {', '.join(comp.placeholders)}", file=sys.stderr)
        return 0
    if a.cmd == "sfx":
        from vectorframes import sfx

        if a.action == "list":
            for p in sfx.presets():
                print(f"{p['id']:16s} {p['category']:16s} {p['description']}")
            return 0
        if not a.name:
            raise SystemExit("sfx render needs a preset name")
        if a.name not in {p["id"] for p in sfx.presets()}:
            raise ValueError(f"unknown sound {a.name!r}: see `python -m vectorframes sfx list`")
        print(sfx.render_to_wav(a.name, a.out or f"{a.name}.wav", seed=a.seed, pitch=a.pitch, length=a.length))
        return 0
    if a.cmd == "models":
        from vectorframes import models

        if a.name not in models.MODELS:
            raise ValueError(f"unknown model {a.name!r}: use one of {', '.join(models.MODELS)}")
        if a.action == "install":
            print(models.install(a.name, force=a.force))
        elif a.action == "list":
            for n in models.MODELS:
                print(n, models.find_model(n) or "(not installed)")
        else:
            path = models.find_model(a.name)
            bad = models.verify(Path(path), a.name) if path else ["not installed"]
            print("ok" if not bad else f"problem: {bad}")
            return 0 if not bad else 1
        return 0
    if a.cmd == "convert":
        from vectorframes.audio import convert

        print(convert(a.src, a.dst, sample_rate=a.rate, mono=a.mono, normalize=a.normalize, start=a.start, duration=a.duration))
        return 0
    if a.cmd == "transcribe":
        from vectorframes.align import save_words, to_srt, transcribe

        script = Path(a.script).read_text(encoding="utf-8") if a.script else None
        words, method = transcribe(a.audio, script, language=a.language, model=a.model, backend=a.backend)
        print(save_words(words, a.out, method=method), f"({len(words)} words, method={method})")
        if a.srt:
            Path(a.srt).write_text(to_srt(words, max_words=a.srt_words), encoding="utf-8")
            print(a.srt)
        return 0
    script = resolve_script(a.script)
    proj = script.parent
    is_project = (proj / "brief.md").is_file()
    if a.cmd == "render" and is_project and not a.skip_story_check and main(["check", str(proj)]):
        print("render stopped: fix the errors above (or --skip-story-check)", file=sys.stderr)
        return 1
    comp = load(str(script))
    out = Path(a.out) if a.out else (proj / "build" if is_project else Path("build"))
    if a.cmd == "render" and is_project:
        from vectorframes.guide import mix_is_stale

        if blockers := _render_blockers(proj, comp, a):
            print("render stopped:\n- " + "\n- ".join(blockers), file=sys.stderr)
            return 1
        if not (proj / "mix.m4a").is_file() or mix_is_stale(proj):
            print(f"warning: mix.m4a is missing or out of date; run `python {proj / 'sound_design.py'}` for the sound effects", file=sys.stderr)
    if a.cmd == "preview":
        from vectorframes.preview import contact_sheet

        out.mkdir(parents=True, exist_ok=True)
        print(contact_sheet(comp, out / "sheet.png", count=a.count))
        return 0
    html = compile_hyperframes(comp, out)
    print(html)
    if a.cmd == "lint":
        return _npx(["lint"], out)
    if a.cmd == "render":
        (out / "video.mp4").unlink(missing_ok=True)  # a failed render must not leave the previous video looking new
        rc = _npx(["render", "-o", "video.mp4", "--quality", a.quality, *([] if a.verbose else ["--quiet"])], out)
        if rc:
            print(f"render failed (exit code {rc}). HyperFrames' own check: npx -y {HYPERFRAMES} doctor", file=sys.stderr)
            return rc
        if bad := verify_video(out / "video.mp4", comp):
            print("the MP4 does not match the composition: " + "; ".join(bad), file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
