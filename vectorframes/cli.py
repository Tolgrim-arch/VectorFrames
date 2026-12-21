"""CLI: vectorframes build|preview|lint|render <script.py> (script must define `composition`)."""

from __future__ import annotations

import argparse
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

from vectorframes.composition import Composition, compile_hyperframes

HYPERFRAMES = "hyperframes@0.10.58"


def load(script: str) -> Composition:
    ns = runpy.run_path(script)
    comp = ns.get("composition")
    if not isinstance(comp, Composition):
        raise SystemExit(f"{script}: must define a module-level `composition` (vectorframes.Composition)")
    return comp


def _npx(args: list[str], cwd: Path) -> int:
    if shutil.which("npx") is None:
        print("npx not found: install Node.js >= 22 to use HyperFrames", file=sys.stderr)
        return 3
    return subprocess.call(["npx", "-y", HYPERFRAMES, *args], cwd=cwd)


def _story(a: argparse.Namespace) -> int:
    from vectorframes import story
    from vectorframes.project import animatic, scene_sheets
    from vectorframes.storyboard import StoryboardError, parse

    proj = Path(a.project)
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
    ap = argparse.ArgumentParser(prog="vectorframes")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("build", "preview", "lint", "render"):
        p = sub.add_parser(name)
        p.add_argument("script")
        p.add_argument("-o", "--out", default="build")
        if name == "preview":
            p.add_argument("--count", type=int, default=8)
        if name == "render":
            p.add_argument("--quality", default="standard")
            p.add_argument("--skip-story-check", action="store_true", help="render a project even if `check` reports errors")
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
    rv.add_argument("script")
    rv.add_argument("-o", "--out")
    ck = sub.add_parser("check", help="narrative checks on script.md and storyboard.md (exit 1 on errors)")
    ck.add_argument("project")
    ck.add_argument("--wpm", type=float, default=160)
    an = sub.add_parser("animatic", help="placeholder video from storyboard.md, before any artwork or voice exists")
    an.add_argument("project")
    an.add_argument("--video", action="store_true", help="also write a small MP4 (build/, ignored by git)")
    a = ap.parse_args(argv)
    if a.cmd in ("check", "animatic"):
        return _story(a)
    if a.cmd == "new":
        from vectorframes.project import new_project

        print(new_project(a.root, a.name, request=a.request, language=a.language))
        return 0
    if a.cmd == "intake":
        from vectorframes.project import intake

        proj = Path(a.project)
        audio = Path(a.audio) if a.audio else next(p for p in sorted((proj / "audio").glob("*")) if p.is_file())
        rep = intake(audio, (proj / "script.md").read_text(encoding="utf-8"), proj, backend=a.backend)
        print(rep.markdown())
        return 0
    if a.cmd == "review":
        from vectorframes.project import scene_sheets

        out = a.out or str(Path(a.script).parent / "review")
        for p in scene_sheets(load(a.script), out):
            print(p)
        return 0
    if a.cmd == "sfx":
        from vectorframes import sfx

        if a.action == "list":
            for p in sfx.presets():
                print(f"{p['id']:16s} {p['category']:16s} {p['description']}")
            return 0
        if not a.name:
            raise SystemExit("sfx render needs a preset name")
        print(sfx.render_to_wav(a.name, a.out or f"{a.name}.wav", seed=a.seed, pitch=a.pitch, length=a.length))
        return 0
    if a.cmd == "models":
        from vectorframes import models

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
    proj = Path(a.script).resolve().parent
    if a.cmd == "render" and not a.skip_story_check and (proj / "brief.md").is_file() and main(["check", str(proj)]):
        print("render stopped: fix the errors above (or --skip-story-check)", file=sys.stderr)
        return 1
    comp = load(a.script)
    out = Path(a.out)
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
        return _npx(["render", "-o", "video.mp4", "--quality", a.quality], out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
