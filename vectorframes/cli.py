"""CLI: `vectorframes <command> <project>`; a project is a folder, a name under projects/, or a video script.

Expected problems end in one `error:` line that says what to do next (exit code 2); VECTORFRAMES_DEBUG=1 shows
the traceback. An exception inside the user's own video.py keeps its traceback.
"""

from __future__ import annotations

import argparse
import json
import linecache
import os
import runpy
import shutil
import subprocess
import sys
import traceback
from pathlib import Path

from vectorframes.composition import Composition, compile_hyperframes
from vectorframes.tools import find, need

HYPERFRAMES = "hyperframes@0.10.58"


def load(script: str, *, quiet: bool = False) -> Composition:
    from vectorframes.storyboard import StoryboardError

    if not Path(script).is_file():
        raise FileNotFoundError(f"{script} not found: pass a project folder or a Python file that defines `composition`")
    try:
        ns = runpy.run_path(script)
    except StoryboardError:
        raise
    except Exception as exc:
        if not quiet:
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
    slow = {f"PRODUCER_{n}_READY_TIMEOUT_MS": "600000" for n in ("PLAYER", "RENDER")}      # a film with many 3D places needs more than its 45 s to open on a small machine
    paths = {f"HYPERFRAMES_{n.upper()}_PATH": exe for n in ("ffmpeg", "ffprobe") if (exe := find(n))}
    return subprocess.call([shutil.which("npx"), "-y", HYPERFRAMES, *args], cwd=cwd, env={**quiet, **slow, **paths, **os.environ})


def projects() -> list[Path]:
    from vectorframes import beats

    return sorted({p.parent for p in Path("projects").glob("*/script.md")} | set(beats.all_projects()))


def resolve_project(arg: str) -> Path:
    """A project folder, or the name of one under projects/."""
    from vectorframes import beats

    for d in (Path(arg), Path("projects") / arg):
        if (d / "script.md").is_file() or beats.is_pulse(d):
            return d
    known = [d.name for d in projects()]
    have = f"projects here: {', '.join(known)}" if known else "there are no projects under ./projects"
    raise FileNotFoundError(f"no project at {arg!r} (a folder with script.md, or with beats.md); {have}. Create one: python -m vectorframes new <name>")


# what somebody who has never seen this needs in order to write the file of `gif` and `draw` without reading the code; a test runs it
SNIPPET = """The file defines `composition`. A complete one:

    from vectorframes import Circle, Group, Rect, keys, wave            # also Ellipse, Path, Text, Gradient, loop, formula, pop_in
    from vectorframes.irasuto import Irasuto                            # people; the other styles: python -m vectorframes styles
    from vectorframes.irasuto_food import ramen
    from vectorframes.svgfile import illustration

    D = 3.2                                                             # seconds; a loop closes when every wave fits in it a whole number of times
    wall = Rect("wall", x=360, y=360, w=720, h=720, fill="#fdf3dd")      # x, y is the middle; w, h, r (corners)
    lamp = Group("lamp", x=110, y=0, rotation=wave(D, 4), children=[Rect("cord", y=60, w=5, h=120, fill="#7a5238"), Circle("light", y=150, r=38, fill="#f6c65b")])
    ana = Irasuto("ana", hair="bob", top="sweater").eat(ramen("bowl")).fit(720, 720)      # .fit places and sizes, last; without it (x, y) is the floor between the feet and 680 px the height at size 1
    composition = illustration(wall, lamp, ana, width=720, height=720, duration=D)

keys((0, 0), (0.5, 100, "out")) is a movement: (second, value, easing). To put a thing on a body: x, y = ana.anchor("mouth"). In a hand: ana.hold(cup("c", 90)).
All that can be drawn: python -m vectorframes read vf-illustration"""


def _lessons(a: argparse.Namespace) -> int:
    from vectorframes import lessons

    text = " ".join(a.text)
    if a.action == "add":
        print(lessons.add(text, stage=a.stage, why=a.why, project=a.project))
        print(f"Saved in {lessons.path()}: commit it, or it is lost with this machine", file=sys.stderr)
    elif a.action == "show":
        found = lessons.search(text)
        print("\n\n".join(f"{x}  ({x.date})\n{x.body}" for x in found) or f"no lesson contains {text!r}")
    else:
        print("\n".join(map(str, lessons.load())) or "no lessons yet")
    return 0


def _draw(a: argparse.Namespace) -> int:
    from vectorframes import preview
    from vectorframes.anchor import cut_heads, people_notes
    from vectorframes.faces import check_people
    from vectorframes.svgfile import moves, save_svg, svg_text

    need("resvg_py", "PIL")
    script = resolve_script(a.script)
    comp = load(str(script))
    out = Path(a.out).with_suffix("") if a.out else script.with_suffix("")
    at, live = comp.duration / 2 if a.at is None else a.at, moves(comp) and not a.still
    if not 0 <= at <= comp.duration:
        raise ValueError(f"--at {at:g} is outside the drawing: it lasts {comp.duration:g} s")
    out.parent.mkdir(parents=True, exist_ok=True)
    svg, png, sheet = out.with_suffix(".svg"), out.with_suffix(".png"), out.with_name(f"{out.name}_study.png")
    save_svg(comp, svg, None if live else at, transparent=a.transparent)
    png.write_bytes(preview.svg_png(svg_text(comp, at, transparent=a.transparent)))
    preview.study(comp, sheet, at=at, of=a.of, frames=6 if live else 0)
    print(f"{svg} ({svg.stat().st_size / 1024:.0f} KB, {'animated, ' + format(comp.duration, 'g') + ' s' if live else 'still'})\n{png}\n{sheet}: open it and judge the drawing before you deliver it")
    for line in (*cut_heads(comp), *people_notes(comp), *check_people(*[sc.elements for sc in comp.scenes])):
        print(f"warning: {line}")
    return 0


CHARACTER = """examples:
    python -m vectorframes character "una doctora mayor, seria, con el pelo corto rosa y gafas" --variants 6
    python -m vectorframes character "una doctora mayor, seria, con el pelo corto rosa y gafas" --take 3 --save Vera
    python -m vectorframes character "Vera con abrigo azul y sin gafas"           # from somebody who exists
    python -m vectorframes character jefe Vera "un niño con gorra roja"            # do they look alike? the whole cast of a video
    python -m vectorframes character "un programador desconocido"                  # nobody knows their face: dull blue, and a question mark
    python -m vectorframes character "hombre flaco de pelo largo rubio y barba corta" --set exaggerate.nose=1.3 --like foto.jpg --save "Su Nombre"      # skill vf-characters, caricature
In a scene: vera = cast("Vera", 540)  (look.py of vector-irasutoya), or saved("Vera", x=540, y=1500, size=1.5) from vectorframes.irasuto_cast in any other style."""


def _character(a: argparse.Namespace) -> int:
    from vectorframes import irasuto_cast as cast
    from vectorframes import irasuto_creator as creator
    from vectorframes import preview
    from vectorframes.irasuto import Irasuto
    from vectorframes.styles import words
    from vectorframes.svgfile import svg_text

    if not a.who:
        kept = ", ".join(json.loads(p.read_text(encoding="utf-8"))["name"] for p in cast.files().values())
        print("Ready, by role: " + ", ".join(f"{k} ({v[0]})" for k, v in cast.ALIASES.items()) + f"\nKept: {', '.join(k.capitalize() for k in cast.SAVED)}{', ' + kept if kept else ''}\nPictures: styles/vector-irasutoya/images/roles.jpg, wardrobe.jpg\n\n{CHARACTER}")
        return 0
    if a.save and (len(a.who) > 1 or a.variants):
        raise ValueError("--save keeps one person: give one description, and --take K for the variant that you chose")
    if a.variants and len(a.who) > 1:
        raise ValueError("--variants is for one description")
    need("resvg_py", "PIL")
    found = [creator.describe(a.who[0], k) for k in range(1, a.variants + 1)] if a.variants else [creator.describe(w, a.take) for w in a.who]
    for one in a.set:
        key, eq, value = one.partition("=")
        if not eq:
            raise ValueError(f"--set {one!r}: write it as key=value, e.g. --set hair=long or --set exaggerate.jaw=1.3")
        try:
            value = json.loads(value)
        except ValueError:
            pass
        name, _, inner = key.partition(".")
        for d in found:
            d.spec[name] = {**d.spec.get(name, {}), inner: value} if inner else tuple(value) if isinstance(value, list) else value
    try:
        for d in found:
            Irasuto("try", **d.spec)
    except TypeError as e:
        raise ValueError(f"--set: {str(e).split(') ')[-1]}; the arguments are in `vectorframes.irasuto.Irasuto`") from None
    names = [f"--take {k}" for k in range(1, a.variants + 1)] if a.variants else list(a.who)
    for d, name in list(zip(found, a.who, strict=False)):
        if d.unknown:
            print(f"warning: not understood in {name!r}: {', '.join(d.unknown)}. Say it in other words, or add the argument by hand (vf-characters)")
    crowd = list(zip(names, (d.spec for d in found), strict=True))
    many = len(crowd) > 1
    out = Path(a.out) if a.out else Path("build/characters") / f"{words(a.save or a.who[0]).replace(' ', '-')[:40].strip('-')}{'_variants' if a.variants else '_lineup' if many else ''}.png"
    if many:
        for line in creator.alike(crowd) if not a.variants else ():
            print(f"warning: {line}")
    else:
        d = found[0]
        print(f"{'from ' + d.base + chr(10) if d.base else ''}person(\"{words(a.save or 'somebody').replace(' ', '_')}\", 540, {d.code})")
        if a.save:
            file = creator.keep(a.save, d.spec, a.who[0])
            print(f"Kept in {file}: cast(\"{a.save}\", 540) in any project. Commit the file, or it is lost with this machine")
    out.parent.mkdir(parents=True, exist_ok=True)
    comp = creator.lineup(crowd) if many else creator.sheet(names[0], found[0].spec)
    out.write_bytes(preview.svg_png(svg_text(comp, 1.5), 1.0 if many else 0.7))
    print(f"{out}: open it. " + ("Who is who, only from the black outlines?" if many else "Is it who was asked for, from every side? Then --save <name>"))
    if a.like and not many:
        seen = creator.beside(preview.svg_png(svg_text(creator.portrait(found[0].spec), 1.5), 1.5), [Path(p) for p in a.like], out.with_name(f"{out.stem}_like.png"))
        print(f"{seen}: open it. Who knows them, would they say the name? Correct the strongest trait first, with --set")
    return 0


def _gif(a: argparse.Namespace) -> int:
    from vectorframes import preview
    from vectorframes.anchor import cut_heads, people_notes

    need("ffmpeg", "resvg_py", "PIL")
    script = resolve_script(a.script)
    comp = load(str(script))
    out = Path(a.out) if a.out else script.with_suffix(".gif")
    out.parent.mkdir(parents=True, exist_ok=True)
    _, jump = preview.render_gif(comp, out, width=a.width, fps=a.fps, colors=a.colors, start=a.start or 0.0, end=a.end, cover=a.cover)
    size = out.stat().st_size / 1e6
    print(f"{out} ({size:.1f} MB, {(a.end or comp.duration) - (a.start or 0):g} s)")
    sheet = preview.contact_sheet(comp, out.with_name(f"{out.stem}_moments.png"), count=8, width=360 if comp.width >= comp.height else 240, columns=4, start=a.start, end=a.end)
    print(f"{sheet}: open it before you deliver the GIF. Is every moment a good picture, with nothing cut, floating or held by nobody? Does it show what was asked?")
    for line in (*cut_heads(comp), *people_notes(comp)):
        print(f"warning: {line}")
    if jump > 2.5:
        print(f"note: it jumps when it begins again (its last step is {jump:.0f} times an ordinary one). End as it begins, or hold the last frame on purpose. People given to `illustration` without .element() close their breath by themselves; wave(period, amp) closes if the picture lasts whole periods")
    if size > 8:
        print("note: heavy for a phone. Try --width 420, --fps 12.5 or --colors 96")
    return 0


def resolve_script(arg: str) -> Path:
    """video.py of a project, or the script itself."""
    p = Path(arg)
    return p if p.suffix == ".py" else resolve_project(arg) / "video.py"


def _render_blockers(proj: Path, comp: Composition, a: argparse.Namespace) -> list[str]:
    from vectorframes.project import timed_audio, voice_files

    out, final = [], voice_files(proj, final=True)
    if voice_files(proj) and not final and a.quality != "draft":
        out.append("the voice is the edge-tts test voice, which is not allowed in a final video: get the recording "
                   f"(`voice {proj}`), or use --quality draft for a test")
    if final and timed_audio(proj) not in ("", *(f.name for f in final)):
        out.append(f"words.json times {timed_audio(proj)}, not {final[0].name}: run `intake {proj}`")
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
    if path.is_file() and (size := path.stat().st_size / 1e6) > 7:
        print(f"{size:.0f} MB. Google Drive's connector refuses more than about 7: `python -m vectorframes export {path}` makes that copy")
    bad = []
    if (video.get("width"), video.get("height")) != (comp.width, comp.height):
        bad.append(f"size is not {comp.width}x{comp.height}")
    if abs(dur - comp.duration) > 0.25:
        bad.append(f"duration should be {comp.duration:.2f} s")
    if comp.audio is not None and "audio" not in streams:
        bad.append("the audio track is missing")
    return bad


def _check(a: argparse.Namespace) -> int:
    """Structural checks on every deliverable that exists. Exit 1 on errors."""
    from vectorframes import gates, story
    from vectorframes.project import animatic
    from vectorframes.storyboard import StoryboardError, parse

    proj = resolve_project(a.project)
    errors = 0
    script_only = gates.deliverable(proj) == "script"
    stages = (("research", "research.md"), ("story", "story.md"), ("script", "script.md"), ("look" if gates.gate(proj, "plan").passed else "art", "art.md"))
    for stage, file in stages[:3] if script_only else stages:
        found = story.check_stage(proj, stage, wpm=a.wpm)
        bad = sum(f.level == "error" for f in found)
        print(f"{file}\n" + ("\n".join(map(str, found)) or "no findings") + "\n")
        if bad:
            errors += bad
            if a.upto_first:
                break
    if script_only:
        print("brief.md asks only for the script: nothing after it is checked")
        return int(errors > 0)
    md = (proj / "storyboard.md").read_text(encoding="utf-8") if (proj / "storyboard.md").is_file() else ""
    if not parse(md):
        print("storyboard.md: no scenes yet")
        return int(errors > 0)
    try:
        board, _ = animatic(proj)
    except StoryboardError as exc:
        print(exc, file=sys.stderr)
        return 1
    found = story.check_storyboard(board, max_seconds=story.max_seconds(proj))
    errors += sum(f.level == "error" for f in found)
    print("storyboard.md" + ("" if (proj / "words.json").is_file() else "  (word times are estimated: the voice is not recorded yet)"))
    print(story.report(board, found))
    print("\nNo findings means complete, not good. What is good is argued in the review: python -m vectorframes critique " + str(proj))
    return int(errors > 0)


def _images(a: argparse.Namespace) -> int:
    """look, boards and animatic: the images that a review opens."""
    from vectorframes import gates
    from vectorframes import project as pj
    from vectorframes.layout import check_layout

    proj = resolve_project(a.project)
    if a.cmd == "animatic":
        _, comp = pj.animatic(proj)
        for p in pj.scene_sheets(comp, proj / "build" / "animatic", per_scene=2):
            print(p)
        if a.video:
            from vectorframes.preview import render_mp4

            print(render_mp4(comp, proj / "build" / "animatic.mp4", scale=0.4))
        return 0
    gates.require_plan(proj)
    if a.cmd == "look":
        path, comp = pj.look_sheet(pj.project_look(proj), proj / "review" / "look.png")
        paths = [path]
    else:
        ns = runpy.run_path(str(proj / "video.py"))
        comp = ns["composition"]
        if comp.placeholders:
            raise RuntimeError(f"not drawn yet: {', '.join(comp.placeholders)}. A visual storyboard needs a picture per scene: draw it with "
                               f"@board.scene(name) in {proj / 'video.py'}, using the pieces of look.py")
        paths = pj.board_sheets(ns["board"], comp, proj / "review")
    for p in paths:
        print(p)
    pj.stamp(proj, a.cmd)
    from vectorframes.faces import check_people

    print("\n".join([*check_layout(comp), *(f"people: {p}" for p in check_people(*[sc.elements for sc in comp.scenes]))]) or "layout: no measured problems")
    print("Now open the image(s) above and look at them before going on.")
    return 0


def _measured(proj: Path, gate: str) -> list[str]:
    """Facts for the reviewer. Raises when the images are not of the current version."""
    from vectorframes import project as pj
    from vectorframes.layout import check_layout

    kind = {"look": "look", "storyboard": "boards", "final": "scenes"}.get(gate)
    if kind is None:
        return []
    if not pj.is_fresh(proj, kind):
        raise RuntimeError(f"the images are not of the current version: python -m vectorframes {'review' if kind == 'scenes' else kind} {proj}")
    if gate == "look":
        comp = pj.look_sheet(pj.project_look(proj), proj / "review" / "look.png")[1]
    else:
        comp = load(str(proj / "video.py"))
    from vectorframes.faces import check_people

    people = [f"people: {p}" for p in check_people(*[sc.elements for sc in comp.scenes])]
    out = [*check_layout(comp), *people] or ["layout: text is inside the safe area, readable in size and contrast, and does not collide"]
    if gate == "final":
        mix = proj / "mix.m4a"
        if not mix.is_file():
            raise RuntimeError(f"there is no mix yet: python -m vectorframes mix {proj}")
        lufs, peak = pj._ebur128(mix)
        design = runpy.run_path(str(proj / "sound_design.py"))["design"]
        names = sorted({c.sound if isinstance(c.sound, str) else "custom" for c in design.cues})
        out.append(f"mix: {lufs} LUFS, true peak {peak} dBTP; {len(design.cues)} sound cue(s) in {comp.duration:.1f} s: {', '.join(names) or 'none'}")
        if design.music:
            out.append(f"music: {design.music.name}, " + ", ".join(f"{p.start:.1f}-{p.end:.1f} s intensity {p.intensity} at {p.bpm:.0f} bpm" for p in design.music.parts(design.duration)))
        else:
            out.append("music: none")
        out.append("nobody has listened to this mix: levels and timing are measured, taste is not")
    return out


def _write_audio(name: str, left: list[float], right: list[float]) -> None:
    from vectorframes import sfx
    from vectorframes.audio import convert

    out = Path(name)
    out.parent.mkdir(parents=True, exist_ok=True)
    wav = out if out.suffix.lower() == ".wav" else out.with_suffix(".tmp.wav")
    sfx.write_wav(wav, left, right)
    if wav != out:
        convert(wav, out)
        wav.unlink()
    print(out)


def _ready(song) -> tuple[list[float], list[float]]:
    """A song of its own at the loudness of a short video."""
    from vectorframes.music import loudness

    x = song.render()[0]
    x = x * 10 ** ((-14 - loudness(x[:, 0].tolist(), x[:, 1].tolist())) / 20)
    x = x * min(1.0, 0.89 / float(abs(x).max()))
    return x[:, 0].tolist(), x[:, 1].tolist()


def _music(a: argparse.Namespace) -> int:
    from vectorframes import music, story

    action, name = a.action, a.name
    if action not in ("list", "set", "check", "preview", "render", "new", "analyze", "audition", "play", "band") and a.action in music.FEELS and not a.name:
        action, name = "band", a.action                     # `music battle`
    elif action not in ("list", "set", "check", "preview", "render", "new", "analyze", "audition", "play", "band"):  # `music tension`, `music my-video`, `music my-video tension`
        action, name, a.mood = ("render", a.action, a.mood) if a.action in music.MOODS else ("set" if a.name else "check", a.action, a.name)
    if action == "list":
        for k, m in music.MOODS.items():
            print(f"{k:12s} {m.bpm:4.0f} bpm  {m.use}")
        print("\nA band, which is chosen in the same way:")
        for k, what in music.FEELS.items():
            print(f"{k:12s} {what}")
        print("\nUse one: python -m vectorframes music set <project> <mood>\nHear one: python -m vectorframes music render <mood> -o sample.mp3\n"
              "Write your own: python -m vectorframes music new <project> --like <mood>   (chords, melody and drums in song.md)\n"
              'Play a keyboard: python -m vectorframes music play "C4:4 E4:4 G4:8 ; C2:16" --instrument grand -o keys.mp3   (notes or chords; `music play` lists the pianos)\n'
              "A big band of the thirties, or the battle of a game: python -m vectorframes music band swing --seed 3 -o tune.mp3   (`music band` lists its feels)")
        return 0
    if action == "play":
        from vectorframes import studio

        if not name:
            for k, what in studio.KEYBOARDS.items():
                print(f"{k:12s} {what}")
            print('\npython -m vectorframes music play "Do4:2 Mi4:2 Sol4+Do5:4 Am:8 ; C2:16" --instrument grand --bpm 90 --pedal -o keys.mp3\n'
                  "C4 or Do4 is a note, Am a chord, + joins notes, :4 is a beat (sixteenths), - a rest, ; the other hand")
            return 0
        from vectorframes import keyboard

        y = keyboard.play(name, a.instrument, bpm=a.bpm or 100.0, pedal=a.pedal, strength=a.strength)
        _write_audio(a.out or f"{a.instrument}.wav", y[:, 0].tolist(), y[:, 1].tolist())
        return 0
    if action == "band":
        from vectorframes import bigband

        if not name:
            for k, what in bigband.FEELS.items():
                print(f"{k:12s} {what}")
            print("\npython -m vectorframes music band swing --seed 3 --key D --bpm 225 -o tune.mp3      an original tune, and tune.py with every chord and note, to edit\n"
                  "python -m vectorframes music band tune.py -o tune.mp3                             the same after your changes (tune.py:other for `other = Band(...)`)\n"
                  'python -m vectorframes music band battle --theme "A4:2 D5:2 E5:2 F5:4 E5:2 C5:4 D5:8 -:8"     a tune of yours; give it to other feels too: a leitmotif')
            return 0
        file, _, which = name.partition(".py:")
        if name.endswith(".py") or which:
            import runpy

            name = f"{file}.py" if which else name
            band = runpy.run_path(name).get(which or "song")
            if not hasattr(band, "code"):
                raise ValueError(f"{name} has no `{which or 'song'} = Band(...)`: write one with `music band swing -o tune.mp3`, which leaves tune.py")
            return _write_audio(a.out or f"{which or Path(name).stem}.wav", *_ready(band)) or 0
        band = bigband.compose(name, key=a.key, bpm=a.bpm, seed=a.seed or 1, bars=a.bars, loop=a.loop, old=a.old, theme=a.theme)
        out = Path(a.out or f"{name}.wav")
        _write_audio(str(out), *_ready(band))
        if out.with_suffix(".py").exists():
            print(f"{out.with_suffix('.py')} exists already and was not touched")
        else:
            out.with_suffix(".py").write_text(band.code(), encoding="utf-8")
            print(f"{out.with_suffix('.py')} (the tune, to edit: {band.clock.bars} bars, {band.clock.duration:.1f} s at {band.clock.bpm:.1f} bpm)")
        return 0
    if action in ("new", "analyze", "audition"):
        return _music_lab(a, action, name)
    if not name:
        raise ValueError(f"music {action} needs a {'mood: see `python -m vectorframes music list`' if action == 'render' else 'project'}")
    if action == "render":
        try:
            parts = [(float(t), int(k)) for t, k in (x.split(":") for x in a.parts.split(","))]
        except ValueError:
            raise ValueError(f"--parts {a.parts!r}: write start:intensity pairs, as in 0:1,8:0,9.5:3") from None
        score = music.Score(_mood(name), parts, bpm=a.bpm, transpose=a.transpose, seed=a.seed or 1)
        _write_audio(a.out or f"{Path(name).stem}.wav", *score.render(a.duration))
        return 0
    proj = resolve_project(name)
    if action == "set":
        if not a.mood:
            raise ValueError(f"say which mood: python -m vectorframes music set {proj} <{'|'.join((*music.MOODS, *music.FEELS))}>, or \"none: why\"")
        story.set_music(proj, a.mood, seed=a.seed, transpose=a.transpose, bpm=a.bpm, volume=a.volume, ending=a.ending, theme=a.theme)
        print(f"{proj / 'storyboard.md'}: ## Music written\n")
    text, score, board = story.music_report(proj)
    print(text)
    if action == "preview" and score:
        from vectorframes.project import find_voice, voice_files

        voice = find_voice(proj) if voice_files(proj) else None
        out = Path(a.out or proj / "build" / "music_preview.mp3")
        out.parent.mkdir(parents=True, exist_ok=True)
        design = board.sound_design(narration=voice)
        design.cues.clear()
        print(design.export(out), "(voice and music)" if voice else "(only music: there is no recording yet)")
    return 0


def _mood(name: str):
    """A mood by name, or the song written in a file."""
    from vectorframes import songfile

    return songfile.load(name) if name.endswith(".md") else name


def _music_lab(a: argparse.Namespace, action: str, name: str | None) -> int:
    from vectorframes import music, sfx, songfile, story

    if not name:
        raise ValueError(f"music {action} needs a project, a mood or a file")
    path = Path(name)
    if action == "new":
        like = a.like or "curious"
        if path.suffix == ".md":
            song, proj = path, None
        else:
            proj = resolve_project(name)
            song = proj / "song.md"
        if song.exists():
            raise ValueError(f"{song} exists already: edit it, or delete it to start again")
        song.parent.mkdir(parents=True, exist_ok=True)
        song.write_text(songfile.template(like), encoding="utf-8")
        if proj and (proj / "storyboard.md").is_file():
            story.set_music(proj, "song")
            print(f"{proj / 'storyboard.md'}: ## Music now says song")
        print(f"{song}: written like {like}. Change its chords and melody, then: python -m vectorframes music analyze {proj or song}")
        return 0
    from vectorframes import musiclab

    try:
        parts = [(float(t), int(k)) for t, k in (x.split(":") for x in a.parts.split(","))]
    except ValueError:
        raise ValueError(f"--parts {a.parts!r}: write start:intensity pairs, as in 0:1,8:0,9.5:3") from None
    if action == "analyze" and path.suffix.lower() in (".wav", ".mp3", ".m4a", ".ogg", ".opus", ".flac", ".mp4"):
        print(musiclab.analyze(path).text())
        if a.out:
            print(musiclab.sheet(path, a.out))
        return 0
    duration, score, proj = a.duration, None, None
    if name in music.MOODS or path.suffix == ".md":
        score = music.Score(_mood(name), parts, bpm=a.bpm, transpose=a.transpose, seed=a.seed or 1)
        out_dir = Path(".")
    else:
        proj = resolve_project(name)
        out_dir = proj / "build"
        _, score, board = story.music_report(proj)
        if score is None:
            raise ValueError(f"{proj} has no music to measure: python -m vectorframes music set {proj} <mood>")
        duration = board.duration
    if action == "analyze":
        report, _ = musiclab.of_score(score, duration, a.out or out_dir / "music.png")
        print(report.text())
        print(a.out or out_dir / "music.png", "(open it: spectrum, the written notes and the level)")
        return 0
    out_dir = Path(a.out) if a.out else out_dir / "audition"
    out_dir.mkdir(parents=True, exist_ok=True)
    for seed in range(1, a.seeds + 1):
        take = score.again(seed)
        report, audio = musiclab.of_score(take, duration)
        file = out_dir / f"{Path(score.name).stem}_seed{seed}.wav"
        sfx.write_wav(file, *audio)
        points = len(report.clashes) + len(report.notes)
        print(f"seed {seed}: variety {report.change:.2f}, crest {report.crest_db:.1f} dB, loses {report.phone_loss_db:.1f} dB on a phone, {points} things to look at -> {file}")
    print("The figures rule out faults; they do not choose the tune. Send the user two or three and let them pick by ear.")
    return 0


def _mix(a: argparse.Namespace) -> int:
    """Voice, music and effects of sound_design.py into mix.m4a, with its measured levels."""
    from vectorframes.project import _ebur128, voice_files

    proj = resolve_project(a.project)
    script = proj / "sound_design.py"
    if not script.is_file():
        raise RuntimeError(f"{script} does not exist: see vf-sound-design")
    try:
        design = runpy.run_path(str(script))["design"]
    except RuntimeError as exc:
        if voice_files(proj) or "no voice-over" not in str(exc):
            raise
        raise RuntimeError(f"no recording in {proj / 'audio'} yet, so there is nothing to mix. Music alone: python -m vectorframes music preview {proj}. "
                           f"The voice: python -m vectorframes voice {proj}") from None
    out = design.export(proj / "mix.m4a")
    lufs, peak = _ebur128(out)
    print(f"{out}: {design.duration:.1f} s, {lufs} LUFS, true peak {peak} dBTP, {len(design.cues)} effect(s), "
          f"music: {design.music.name if design.music else 'none'}")
    from vectorframes import musiclab

    print(musiclab.report(out, proj / "build" / "music.png", score=design.music, duration=design.duration))
    return 0


def _safe(a: argparse.Namespace) -> int:
    """What the apps cover: the frames of a project, an MP4 or a picture with each interface over them."""
    import io
    import tempfile

    from PIL import Image

    from vectorframes import platforms
    from vectorframes.layout import check_layout
    from vectorframes.preview import frame_png
    from vectorframes.tools import require

    need("resvg_py", "PIL")
    src, apps = Path(a.source), tuple(a.app or platforms.APPS)
    movie = src if src.suffix.lower() in (".mp4", ".mov", ".webm", ".mkv") else None
    if not movie and src.is_file() and src.suffix != ".py":
        out = Path(a.out) if a.out else src.with_name(f"{src.stem}_apps.png")
        platforms.sheet([(src.name, Image.open(src).convert("RGB"))], out, apps=apps, width=540)
        print(f"{out}: open it. Red: what that app covers. Green: free in the three")
        return 0
    found: list[str] = []
    if movie:
        need("ffmpeg", "ffprobe")
        if not src.is_file():
            raise FileNotFoundError(f"there is no {src}")
        length = float(subprocess.run([require("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)], check=True, capture_output=True, text=True).stdout)
        out = Path(a.out) if a.out else src.with_name(f"{src.stem}_apps.png")
    else:
        from vectorframes import beats

        script = beats.find(a.source)                                               # a video on the beat has no `composition`
        comp = beats.load(script) if script else load(str(script := resolve_script(a.source)))
        length = comp.clock.duration if hasattr(comp, "clock") else comp.duration
        folder = script.parent / "review"
        folder.mkdir(exist_ok=True)
        out = Path(a.out) if a.out else folder / "apps.png"
        movie = next((m for m in (script.parent / "build" / "video.mp4", script.parent / "build" / f"{script.parent.name}.mp4") if m.is_file()), None)
    times = a.at or [length * (k + 0.5) / a.count for k in range(a.count)]
    if beyond := [t for t in times if not 0 <= t < length]:
        raise ValueError(f"{beyond[0]:g} s is outside the video, which lasts {length:.2f} s")
    if src != movie:
        found = comp.covered() if hasattr(comp, "clock") else [m for m in check_layout(comp, pixels=False) if m.startswith("text-under-ui")]
    pictures = []
    with tempfile.TemporaryDirectory() as tmp:
        for k, t in enumerate(times):
            if src == movie:
                shot = Path(tmp) / f"{k}.png"
                subprocess.run([require("ffmpeg"), "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1", str(shot)], check=True)
                im = Image.open(shot).convert("RGB")
            else:
                im = comp.image(t) if hasattr(comp, "clock") else Image.open(io.BytesIO(frame_png(comp, t, scale=0.5))).convert("RGB")
            pictures.append((f"{t:.1f} s", im))
    platforms.sheet(pictures, out, apps=apps)
    print(f"{out}: open it. Red: what that app covers. Green: free in the three (docs/research/SAFE_AREAS.md)")
    if a.video:
        if not movie:
            raise RuntimeError("--video needs the MP4: render the project first, or give the path of the file")
        for app in apps:
            print(platforms.dress_video(movie, out.with_name(f"{movie.stem}_{app}.mp4"), app), "(to look at, never to publish)")
    if src != movie:
        print("\n".join(found) if found else "no text is under the interface of TikTok, Reels or Shorts")
    return 1 if found else 0


def _critique(a: argparse.Namespace) -> int:
    from vectorframes import gates, skills, story

    proj = resolve_project(a.project)
    if not a.gate:
        for name in gates.names():
            g = gates.gate(proj, name)
            print(f"{name}: {g.state}")
        return 0
    stages = {"script": ("research", "story", "script"), "plan": ("art",), "look": ("look",)}.get(a.gate, ())
    errs = [str(f) for s in stages for f in story.check_stage(proj, s) if f.level == "error"]
    if errs:
        raise RuntimeError("correct the structural errors before reviewing:\n- " + "\n- ".join(errs))
    if a.gate in ("plan", "storyboard", "final"):
        from vectorframes.project import animatic

        found = story.check_storyboard(animatic(proj)[0])
        errs = [str(f) for f in found if f.level == "error"]
        if errs:
            raise RuntimeError("correct the structural errors before reviewing:\n- " + "\n- ".join(errs))
    path = gates.critique(proj, a.gate, measured=_measured(proj, a.gate), over_budget=a.over_budget)
    if a.over_budget:
        skills.record_event(proj, f"review round over budget: {a.gate}")
    print(f"{path}\nAnswer every question in it with evidence, list the defects, correct them and run critique again.\n")
    print(path.read_text(encoding="utf-8"))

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
    except ModuleNotFoundError as exc:
        if os.environ.get("VECTORFRAMES_DEBUG"):
            raise
        print(f"error: this machine lacks the Python package {exc.name}. Prepare it with: python3 -m vectorframes setup", file=sys.stderr)
        return 2
    except (RuntimeError, ValueError, TypeError, FileNotFoundError, FileExistsError, subprocess.CalledProcessError) as exc:
        if os.environ.get("VECTORFRAMES_DEBUG"):
            raise
        text = f"{Path(exc.cmd[0]).name} failed (its message is above)" if isinstance(exc, subprocess.CalledProcessError) else str(exc)
        print(f"error: {text}{_line_of(exc)}", file=sys.stderr)
        return 2


def _line_of(exc: BaseException) -> str:
    """The line of the user's own file (not of the engine, nor of a style) that led to an error: that is the one to correct."""
    from vectorframes.styles import HOME

    ours, found = (Path(__file__).parent, HOME, Path(os.__file__).parent, Path(sys.prefix)), None
    while exc is not None:
        for f, line in traceback.walk_tb(exc.__traceback__):
            name = Path(f.f_code.co_filename)
            if name.is_file() and not any(name.resolve().is_relative_to(o.resolve()) for o in ours) and name.name != "__main__.py":
                found = (name, line, linecache.getline(str(name), line).strip())
        exc = exc.__cause__
    return f"\n  in {found[0]}:{found[1]}: {found[2][:160]}" if found else ""


def _main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="vectorframes")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("build", "preview", "lint", "render"):
        p = sub.add_parser(name)
        p.add_argument("script", help="project (folder or name) or a Python file that defines `composition`")
        p.add_argument("-o", "--out", help="a folder (default: <project>/build, or ./build for a loose script); preview also takes a .png, and render a .mp4")
        if name == "preview":
            p.add_argument("--count", type=int, default=8)
            p.add_argument("--from", dest="t0", type=float, help="start of the range in seconds: consecutive frames show how something moves")
            p.add_argument("--to", dest="t1", type=float)
            p.add_argument("--at", type=float, nargs="+", metavar="S", help="these seconds and no others: --at 0.8 27.5 39")
            p.add_argument("--beats", type=float, nargs="+", metavar="B", help="in a pulse project: these beats, as in --beats 0 8 8.5")
            p.add_argument("--real", action="store_true", help="painted by the browser, as the video: for scenes with a lit 3D place, where it is the picture to judge and also the faster one")
            p.add_argument("--width", type=int, help="width of each frame in px (default 240; with --at, as large as fits)")
        if name == "render":
            p.add_argument("--quality", default="standard")
            p.add_argument("--parts", action="store_true", help="scene by scene: for a heavy film (shutter, filters, many people) that runs out of memory; the next time only what has changed is painted again")
            p.add_argument("--scenes", metavar="ID,ID", help="only these scenes, with their sound: to look at a correction in movement")
            p.add_argument("--skip-story-check", action="store_true", help="render even if checks or reviews are not passed (recorded in production.md)")
            p.add_argument("--allow-placeholders", action="store_true", help="render scenes that have no artwork yet")
            p.add_argument("--verbose", action="store_true", help="show HyperFrames' frame-by-frame progress")
            p.add_argument("--dither", type=int, nargs="?", const=32, metavar="COLOURS", help="finish the MP4 with the dithered pixel look, in this many colours (default 32)")
    di = sub.add_parser("dither", help="the dithered pixel look over an MP4 or an image that already exists")
    di.add_argument("src")
    di.add_argument("-o", "--out", help="default: next to it, with _dither in its name")
    di.add_argument("--colors", type=int, default=32)
    di.add_argument("--pixel", type=int, default=4, help="side of each big pixel, in pixels of the original")
    di.add_argument("--palette", nargs="+", metavar="#RRGGBB", help="your own colours instead of the ones chosen from the picture")
    rf = sub.add_parser("reference", help="open and measure pictures that the user gives (.jfif, .webp, .avif, a folder...): PNGs, one sheet, colours and shadows")
    rf.add_argument("images", nargs="+")
    rf.add_argument("-o", "--out", default="build/reference", help="a folder (default: ./build/reference, never committed)")
    pl = sub.add_parser("place", help="look at a lit 3D place in the five moments of the day: a ready one by its name, or a file with place(light)")
    pl.add_argument("what", nargs="?", help="console-shop, noodle-stall... or my_place.py; nothing: the list")
    pl.add_argument("--moment", nargs="+", action="extend", default=[], help="dawn morning noon afternoon night (or in Spanish); default: the five, in one sheet")
    pl.add_argument("--vector", action="store_true", help="as previews and SVG files paint it, instead of the 3D of the video")
    pl.add_argument("--turn", type=float, default=0.0, help="degrees that the camera turns, to see that nothing is missing at the sides")
    pl.add_argument("--slide", type=float, default=0.0, help="metres that the camera walks to the right")
    pl.add_argument("--at", type=float, default=0.0, help="the second to look at, in a place where something moves by itself (moving-train)")
    pl.add_argument("--weather", "--event", help="rain, storm, tornado, heat, sandstorm, snow, blizzard, fog, petals, autumn, aurora, rainbow or flood over it (or lluvia, nieve, niebla...); a storm has its bolt at --at 1.23, a flood is seen high at --at 3. Also meteor, tsunami, volcano, eclipse or zero-gravity (or meteorito, volcán, gravedad cero...): look at --at 0.8, 1.8 and 3.5")
    pl.add_argument("--destruction", help="explosion, fire, smoke, debris, cracks or earthquake at second 1 (explosión, fuego, humo, escombros, grietas, terremoto); see the skill vf-destruction")
    pl.add_argument("--fault", help="glitch, bluescreen, blackout or pixels over it (or apagon, 'pantalla azul'...); it fails at --at 1.0, so look later")
    pl.add_argument("--celebration", help="confetti, fireworks, coins, bills, money or party in it (or confeti, monedas, billetes...); see it at --at 2")
    pl.add_argument("-o", "--out", help="a folder (default: ./build/place)")
    rh = sub.add_parser("rhythm", help="how tightly picture and sound are tied in any MP4: tempo, distance to the beat, hits seen and heard together, loop")
    rh.add_argument("video")
    rh.add_argument("--sheet", nargs="?", const="", metavar="PNG", help="also an image with one frame for each beat")
    so = sub.add_parser("song", help="the beats, the strongest attacks and the passages of a song (or of a video) that already exists, to cut and to sing on them")
    so.add_argument("audio", nargs="?", help="not needed with --over a film that composes its own (song = Song(...))")
    so.add_argument("--over", metavar="FILM", help="a film of ours: write the song with the sound of everything that strikes in it (-o)")
    so.add_argument("--film", metavar="FILM", help="write a film that already moves on this song, to change scene by scene: cuts on its accents, words that jump on its beats")
    so.add_argument("-o", "--out", default="mix.m4a")
    so.add_argument("--voice", metavar="WAV", help="with --over: a narration, which leads; the song goes under it")
    so.add_argument("--level", type=float, help="of the strikes (default 0.55, and 1 under a voice): 0.85 over a dense song")
    ds = sub.add_parser("dissect", help="take any MP4 apart (a reference or our own), or read a film of ours before it is rendered (a project or a .py: where nothing strikes): how alive it is, its strikes and rests, which are heard, loudness, and its frames in order; --against compares two")
    ds.add_argument("video")
    ds.add_argument("--against", metavar="MP4", help="another video, to compare the figures side by side")
    ds.add_argument("--screen", metavar="X,Y,...", help="the reference is a screen filmed with a phone: its four corners in px of the video, x,y from the top left one, clockwise. The screen is straightened into <video>_screen.mp4, and that is what is measured")
    ds.add_argument("--sheet", metavar="JPG", help="its frames in order, 48 in each image")
    ds.add_argument("--strikes", metavar="JPG", help="a row of six frames for each strike: how it arrives, flattens and settles (the cheapest way to learn the movement of a reference)")
    ds.add_argument("--fps", type=float, default=2.0, help="frames per second of --sheet: 2 the whole story, 6 how things arrive, 30 how they brake")
    ds.add_argument("--from", dest="t0", type=float, default=0.0)
    ds.add_argument("--to", dest="t1", type=float)
    gi = sub.add_parser("gif", help="an animated GIF that repeats, of an illustration file or of a part of a video", epilog=SNIPPET, formatter_class=argparse.RawDescriptionHelpFormatter)
    gi.add_argument("script")
    gi.add_argument("-o", "--out")
    gi.add_argument("--width", type=int, default=540)
    gi.add_argument("--fps", type=float, default=100 / 6)
    gi.add_argument("--colors", type=int, default=160)
    gi.add_argument("--cover", type=float, help="second with which the file begins, when the first frame is empty; the loop is the same")
    gi.add_argument("--from", dest="start", type=float)
    gi.add_argument("--to", dest="end", type=float)
    dr = sub.add_parser("draw", help="an illustration or animation as .svg and .png, and a sheet to judge it (grey, blurred, tiny, silhouettes)", epilog=SNIPPET, formatter_class=argparse.RawDescriptionHelpFormatter)
    dr.add_argument("script", help="a Python file that defines `composition` (see vectorframes.svgfile.illustration), or a project")
    dr.add_argument("-o", "--out", help="default: next to the file, with its name")
    dr.add_argument("--at", type=float, help="second of the still picture (default: the middle)")
    dr.add_argument("--still", action="store_true", help="a still SVG even if it moves")
    dr.add_argument("--transparent", action="store_true", help="without background: stickers, logos, pictures for a page")
    dr.add_argument("--of", nargs="*", default=[], metavar="ID", help="elements whose silhouette you want to see alone")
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
    mu = sub.add_parser("music", help="original music: list | set <project> <mood> | check | preview | render <mood|song.md> | new | analyze | audition | play \"C4 E4 G4\" (a piano or keyboard) | band swing, ragtime, noir (a big band of the thirties), chip or battle (a game)")
    mu.add_argument("action", nargs="?", default="list", help="list, set, check, preview or render; a project alone means check, a mood alone means render")
    mu.add_argument("name", nargs="?", help="project, or mood for render")
    mu.add_argument("mood", nargs="?", help="for set: the mood, or \"none: why\"")
    mu.add_argument("-o", "--out")
    mu.add_argument("--duration", type=float, default=16.0, help="render: seconds")
    mu.add_argument("--parts", default="0:1,4:2,10:3", help="render: start:intensity of each part (0 silence .. 3 full)")
    mu.add_argument("--bpm", type=float, default=0.0)
    mu.add_argument("--transpose", type=int, default=0)
    mu.add_argument("--seed", type=int, default=0, help="another melody for the same mood")
    mu.add_argument("--volume", type=float, help="set: dB, e.g. -3 quieter, 3 louder, 0 normal")
    mu.add_argument("--ending", default="", choices=["", "resolve", "cut"], help="set: a chord that rings, or a dry stop")
    mu.add_argument("--like", default="", help="new: the mood the song starts from")
    mu.add_argument("--seeds", type=int, default=4, help="audition: how many melodies")
    mu.add_argument("--instrument", default="grand", help="play: grand, felt, piano, epiano, synth_keys, organ or clav")
    mu.add_argument("--key", default="", help="band: the tonic, as in D or Bb")
    mu.add_argument("--bars", type=int, default=0, help="band: length in bars")
    mu.add_argument("--loop", action="store_true", help="band: it closes on itself, without a final chord")
    mu.add_argument("--old", type=float, help="band: 0 a clean studio, 1 a worn record")
    mu.add_argument("--theme", default="", help='band, and set with a band: a tune of yours of 2, 4 or 8 bars, "A4:2 D5:2 E5:4 ...", to have the same one in several feels')
    mu.add_argument("--pedal", action="store_true", help="play: the notes ring on")
    mu.add_argument("--strength", type=float, default=0.7, help="play: how hard the keys are struck, 0.1 to 1")
    mx = sub.add_parser("mix", help="voice, music and effects of a project into mix.m4a")
    mx.add_argument("project")
    nw = sub.add_parser("new", help="scaffold a video project (brief, script, storyboard, video.py, sound_design.py)")
    nw.add_argument("name")
    nw.add_argument("--request", default="")
    nw.add_argument("--language", default="es")
    nw.add_argument("--root", default="projects")
    nw.add_argument("--mode", default="", choices=["", "autonomous", "assisted", "supervised"], help="default: autonomous (the user approves nothing)")
    nw.add_argument("--deliver", default="video", choices=["video", "script", "storyboard", "boards"], help="where to stop: storyboard is the written one, boards the drawn one")
    nw.add_argument("--ask", default="", help="gates the user wants to approve, e.g. script,storyboard (implies assisted)")
    nw.add_argument("--style", default="", help="a named style (see `styles`); default: the one that the request names, or a look of its own")
    nw.add_argument("--format", default="", choices=["", "voice", "pulse"], help="pulse: no voice, everything on the beat of the music; default: what the style or the request asks for")
    sy = sub.add_parser("styles", help="named looks that the user can ask for: list them, or print one to draw with it")
    sy.add_argument("name", nargs="?")
    sy.add_argument("--project", help="use it in this project: written in brief.md, its look.py put in place, and recorded")
    ch = sub.add_parser("character", help="create a person of vector-irasutoya from a sentence, see their sheet and keep them for any video", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=CHARACTER)
    ch.add_argument("who", nargs="*", help="a description, in quotes; several: a line-up with their silhouettes. Without any: who exists already")
    ch.add_argument("--save", metavar="NAME", help="keep them in characters/<name>.json: cast(\"NAME\", x) in any project")
    ch.add_argument("--variants", type=int, default=0, metavar="N", help="N different people who fit the same words, in one picture")
    ch.add_argument("--take", type=int, default=1, metavar="K", help="the number K of those variants")
    ch.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help="an argument of Irasuto by hand: --set exaggerate.jaw=1.3 --set fringe=curtain --set 'marks=[\"mole\"]'")
    ch.add_argument("--like", nargs="+", default=[], metavar="PHOTO", help="a caricature of somebody known: also a picture of the character beside these photographs (never committed)")
    ch.add_argument("-o", "--out", help="the picture (default: build/characters/<name>.png)")
    tl = sub.add_parser("tools", help="the pieces that the user can ask for by name (Mano Gigante, Partículas...): list them, or print how to use one")
    tl.add_argument("name", nargs="*")
    tl.add_argument("--project", help="use it in this project: written in brief.md, and recorded")
    mv = sub.add_parser("moves", help="the library of ready movement: entrances, loops, accents, shaders, deformations, 3D camera, strokes and tricks; list them, or print how to use one")
    mv.add_argument("name", nargs="*", help="a piece (headbop, bloom, zipper) or a group (entrances, exits, loops, accents, shaders, deform, strokes, tricks, camera)")
    it = sub.add_parser("intake", help="check a delivered voice-over and write word timings next to script.md")
    it.add_argument("project")
    it.add_argument("--audio", help="audio file, or a .zip/.rar/.7z with one inside (default: the file in <project>/audio/)")
    it.add_argument("--backend", default="auto", choices=["auto", "faster-whisper", "vosk", "align"])
    rv = sub.add_parser("review", help="per-scene PNG sheets (movement and continuity) for the final review")
    rv.add_argument("script", help="project (folder or name) or a Python file that defines `composition`")
    rv.add_argument("-o", "--out")
    ck = sub.add_parser("check", help="structural checks on every written deliverable (exit 1 on errors)")
    ck.add_argument("project")
    ck.add_argument("--upto-first", action="store_true", help="stop at the first deliverable with errors")
    ck.add_argument("--wpm", type=float, default=160)
    an = sub.add_parser("animatic", help="timing and descriptions of storyboard.md, before any drawing exists")
    an.add_argument("project")
    an.add_argument("--video", action="store_true", help="also write a small MP4 (build/, ignored by git)")
    lk = sub.add_parser("look", help="render the styleframes of look.py to review/look.png")
    lk.add_argument("project")
    sa = sub.add_parser("safe", help="what TikTok, Reels and Shorts cover: a project, an MP4 or a picture with their interfaces drawn over it, and which texts are hidden")
    sa.add_argument("source", help="project, video.mp4 or picture")
    sa.add_argument("--app", nargs="+", choices=("tiktok", "reels", "shorts"), help="only these (default: the three)")
    sa.add_argument("--at", type=float, nargs="+", metavar="S", help="these seconds")
    sa.add_argument("--count", type=int, default=5, help="moments, when --at is not given")
    sa.add_argument("--video", action="store_true", help="also a copy of the MP4 inside each app, to watch it")
    sa.add_argument("-o", "--out", help="the PNG")
    bd = sub.add_parser("boards", help="visual storyboard: several moments of every scene next to its narration")
    bd.add_argument("project")
    cr = sub.add_parser("critique", help="open the next review round of a gate: script, plan (written storyboard), look, storyboard or final")
    cr.add_argument("project")
    cr.add_argument("gate", nargs="?")
    cr.add_argument("--over-budget", action="store_true", help="one more round after the review budget is used (recorded)")
    ap_ = sub.add_parser("approve", help="record the user's approval of a gate (assisted and supervised modes only)")
    ap_.add_argument("project")
    ap_.add_argument("gate")
    ap_.add_argument("words", help="what the user wrote")
    vo = sub.add_parser("voice", help="make the voice with the configured local engine, or print the request for the user")
    vo.add_argument("project", help="or, with --test, a .txt with a line `4.7 | what is said` for each phrase: each one falls on its second, for a film cut on a song")
    vo.add_argument("-o", "--out", help="audio of a .txt (default: beside it)")
    vo.add_argument("--test", action="store_true", help="test voice with edge-tts (online), to try timing and drafts; it can never be the final voice")
    vo.add_argument("--voice", help="with --test: for example es-ES-AlvaroNeural (all: `edge-tts --list-voices`); default: by project language")
    vo.add_argument("--rate", default="+0%", help="with --test: speed; write negative values with =, as in --rate=-10%%")
    rd = sub.add_parser("read", help="print a skill or one of its references, and record it for a project")
    rd.add_argument("skill")
    rd.add_argument("reference", nargs="?")
    rd.add_argument("--project")
    hk = sub.add_parser("hooks", help="compare the candidate openings of script.md: what is heard by second 3, when the topic is named")
    hk.add_argument("project")
    hk.add_argument("--wpm", type=float, default=160)
    le = sub.add_parser("lessons", help="what past videos taught (projects/LESSONS.md): list | show <id or words> | add \"<title>\" --stage <stage> --why \"<what happened>\"")
    le.add_argument("action", nargs="?", default="list", choices=["list", "show", "add"])
    le.add_argument("text", nargs="*")
    le.add_argument("--stage", default="any")
    le.add_argument("--why", default="", help="add: what happened and how it was noticed")
    le.add_argument("--project", default="", help="add: where it was seen")
    sk = sub.add_parser("skills", help="list the skills and when to use each; check or regenerate their pointers")
    sk.add_argument("action", nargs="?", default="list", choices=["list", "check", "sync"])
    sub.add_parser("setup", help="prepare this machine: .venv, all Python packages, ffmpeg, ffprobe and edge-tts")
    sub.add_parser("doctor", help="check this machine: what is missing, what it is for and how to install it")
    ss = sub.add_parser("status", help="where a project is in the pipeline and the exact next step (no name: all projects)")
    ss.add_argument("project", nargs="?")
    rp = sub.add_parser("repo", help="the figures of a GitHub repository with their source and date: stars, licence, languages, releases, commits; with --project they go to research.md and to the film")
    rp.add_argument("repo", nargs="*", help="owner/name or its address, several for a list; nothing: bring those of the project up to date")
    rp.add_argument("--project", default="")
    te = sub.add_parser("test", help="the tests of VectorFrames and ruff, on every core and in the right environment (some files: test tests/test_cli.py)")
    te.add_argument("what", nargs="*", help="files or test ids; nothing: all")
    ex = sub.add_parser("export", help="a copy of a video under --max-mb (default 7) for Google Drive or an upload that refuses larger files")
    ex.add_argument("video", help="a project (its build/video.mp4), a folder or an .mp4")
    ex.add_argument("--max-mb", type=float, default=7.0)
    ex.add_argument("-o", "--out", default=None, help="the copy (default: next to the video, with the limit in its name)")
    dl = sub.add_parser("deliver", help="note that the user has the video, so that no later session does it again")
    dl.add_argument("project")
    dl.add_argument("--where", default="", help="where the user can find it: a folder, a link")
    dl.add_argument("--note", default="", help='what to know about that version: "with the test voice"')
    a = ap.parse_args(argv)
    if a.cmd == "dither":
        from vectorframes import dither

        print(dither.convert(a.src, a.out, colors=a.colors, pixel=a.pixel, palette=a.palette))
        return 0
    if a.cmd == "reference":
        from vectorframes import reference

        found, page = reference.convert(a.images, a.out)
        print("\n".join(f"{i}. {m}" for i, m in enumerate(found, 1)))
        print(f"{page}: open it first. Use a reference for its light, colour and texture; do not trace it or commit it.")
        return 0
    if a.cmd == "place":
        from vectorframes import placeview
        from vectorframes.scenery import listed

        if not a.what:
            print(listed())
            return 0
        print("\n".join(map(str, placeview.look(a.what, a.moment, a.out, vector=a.vector, camera=placeview.Camera(x=a.slide, turn=a.turn), at=a.at, weather=a.weather, destruction=a.destruction, fault=a.fault, celebration=a.celebration))))
        return 0
    if a.cmd == "dissect":
        from vectorframes import dissect

        if Path(a.video).suffix == ".py" or not Path(a.video).suffix:
            if a.against or a.sheet or a.strikes:
                raise ValueError("--against, --sheet and --strikes need an MP4: render first (`render <film> --quality draft`)")
            print(dissect.plan(load(str(resolve_script(a.video)))))
            return 0
        if a.screen:
            a.video = str(dissect.straighten(a.video, a.screen))
            print(a.video)
        found = dissect.measure(a.video)
        print(found.report(dissect.measure(a.against) if a.against else None))
        for page in dissect.strikes_sheet(found, a.strikes) if a.strikes else ():
            print(page)
        for page in dissect.sheet(a.video, a.sheet, fps=a.fps, start=a.t0, end=a.t1) if a.sheet else ():
            print(page)
        return 0
    if a.cmd == "song":
        from vectorframes import rhythm

        if a.over:
            import runpy

            from vectorframes.kinetic_sound import over_song

            own = a.audio or runpy.run_path(a.over).get("song")
            if own is None:
                raise ValueError(f"give the song, or compose one in {a.over}: song = Song(clock, style, sections) (vf-promo, vf-composing)")
            print(over_song(load(a.over), own, a.out, level=a.level if a.level is not None else 1.0 if a.voice else 0.55, voice=a.voice))
            return 0
        if not a.audio:
            raise ValueError("which song? python -m vectorframes song <audio>; without it only with --over <film.py> that composes its own")
        found = rhythm.beats(a.audio)
        print(found.report())
        if a.film:
            from vectorframes.lyric import scaffold

            print(f"\n{scaffold(found, a.film)}: it already moves. Change its words and its scenes. Look: python -m vectorframes preview {a.film} --count 32")
        return 0
    if a.cmd == "rhythm":
        from vectorframes import rhythm

        r = rhythm.measure(a.video)
        print(r.report())
        if a.sheet is not None:
            print(rhythm.sheet(a.video, a.sheet or Path(a.video).with_name(f"{Path(a.video).stem}_beats.png"), r))
        return 0
    if name := {"music": getattr(a, "name", None) or getattr(a, "action", None)}.get(a.cmd, getattr(a, "project", None) or getattr(a, "script", None)):
        from vectorframes import beats

        if a.cmd in (*beats.COMMANDS, *beats.NO_VOICE) and (script := beats.find(name)):
            if a.cmd in beats.NO_VOICE:
                raise RuntimeError(beats.refuse(a.cmd, script.parent))
            return beats.run(a, script)
    if a.cmd == "gif":
        return _gif(a)
    if a.cmd == "draw":
        return _draw(a)
    if a.cmd == "setup":
        from vectorframes.tools import setup

        return setup()
    if a.cmd == "doctor":
        from vectorframes.guide import doctor

        checks = doctor()
        print("\n".join(map(str, checks)))
        bad = any(c.required and not c.ok for c in checks)
        print("\nInstall what is missing and run doctor again." if bad else "\nReady. Next: python -m vectorframes status")
        return int(bad)
    if a.cmd == "status":
        from vectorframes.guide import overview, status

        print(str(status(resolve_project(a.project))) if a.project else overview(projects()) or
              "No projects yet.\nNext: python -m vectorframes new <name> --request \"<what the user asked for>\" --language es\n"
              "Read: python -m vectorframes read vf-video-workflow")
        return 0
    if a.cmd == "repo":
        from vectorframes import github

        print(github.run(a.repo, resolve_project(a.project) if a.project else None))
        return 0
    if a.cmd == "test":
        from vectorframes.tools import run_tests

        return run_tests(a.what)
    if a.cmd == "export":
        from vectorframes import export

        return export.run(a.video, a.max_mb, a.out)
    if a.cmd == "deliver":
        from vectorframes import delivery

        d = resolve_project(a.project)
        delivery.deliver(d, a.where, a.note)
        print(f"{d}: {delivery.line(d)}\nCommit {d / 'production.json'}: it is how the next session knows.")
        return 0
    if a.cmd == "check":
        return _check(a)
    if a.cmd == "hooks":
        from vectorframes import hooks

        print(hooks.report(hooks.compare(resolve_project(a.project), wpm=a.wpm)))
        return 0
    if a.cmd == "lessons":
        return _lessons(a)
    if a.cmd in ("look", "boards", "animatic"):
        return _images(a)
    if a.cmd == "safe":
        return _safe(a)
    if a.cmd == "critique":
        return _critique(a)
    if a.cmd == "approve":
        from vectorframes.gates import approve

        approve(resolve_project(a.project), a.gate, a.words)
        return 0
    if a.cmd == "styles":
        from vectorframes import styles

        if a.name:
            print(styles.read(a.name, resolve_project(a.project) if a.project else None))
        else:
            print(styles.listing())
            print("\nRead one before drawing: python -m vectorframes styles <name> [--project <slug>]\nStart a video with it: python -m vectorframes new <slug> --style <name> --request \"...\"")
        return 0
    if a.cmd == "tools":
        from vectorframes import catalog

        if a.name:
            print(catalog.read(" ".join(a.name), resolve_project(a.project) if a.project else None))
        else:
            print(f"{catalog.listing()}\n\nHow to use one: python -m vectorframes tools <name> [--project <slug>]. The look of a whole video: python -m vectorframes styles")
        return 0
    if a.cmd == "character":
        return _character(a)
    if a.cmd == "moves":
        from vectorframes import library

        print(library.about(" ".join(a.name)) if a.name else f"{library.listing()}\n\nWith the arguments: python -m vectorframes moves <group or name>. Seen moving: python -m vectorframes preview examples/motion.py --count 40")
        return 0
    if a.cmd == "read":
        from vectorframes.skills import read

        print(read(a.skill, a.reference, resolve_project(a.project) if a.project else None))
        return 0
    if a.cmd == "skills":
        from vectorframes import skills

        if a.action == "sync":
            print("\n".join(map(str, skills.sync())) or "pointers are up to date")
        elif a.action == "check":
            bad = skills.check()
            print("\n".join(bad) or "registry, references and pointers agree")
            return int(bool(bad))
        else:
            for n, s in skills.registry()["skills"].items():
                print(f"{n} [{s['stage']}]\n  use when: {s['use_when']}\n  delivers: {', '.join(s['deliverables'])}")
        return 0
    if a.cmd == "voice":
        from vectorframes import project as pj
        from vectorframes.skills import record_event

        if a.project.endswith(".txt"):
            from vectorframes.tts import VOICES, guide

            if not a.test:
                raise ValueError("phrases at their seconds are made with the test voice: add --test")
            out = Path(a.out or Path(a.project).with_suffix(".wav"))
            words, late = guide(a.project, out, voice=a.voice or VOICES["es"], rate=a.rate)
            print(f"{out}: {len(words)} words, the last one ends at {words[-1]['end']:.2f} s\n{out.with_suffix('.json')}: each word with its second, for `spoken`")
            print("\n".join(["Late:", *(f"  - {x}" for x in late)]) if late else "Every phrase on its second.")
            return 0
        proj = resolve_project(a.project)
        if a.test:
            from vectorframes.tts import synthesize

            print(synthesize(proj, voice=a.voice, rate=a.rate))
            record_event(proj, "test voice made with edge-tts")
            print(f"Only for tests: `render` accepts it with --quality draft.\nNext: python -m vectorframes intake {proj}", file=sys.stderr)
        elif files := pj.voice_files(proj, final=True):
            print(f"there is already a recording: {files[0]}. Next: python -m vectorframes intake {proj}")
        elif command := pj.tts_command(proj):
            print(pj.synthesize(proj, command))
            record_event(proj, f"voice made with the local engine: {command.split()[0]}")
            print(f"Next: python -m vectorframes intake {proj}")
        else:
            print(pj.voice_request(proj))
        return 0
    if a.cmd == "new":
        from vectorframes import beats, catalog, github, music, recipes, styles
        from vectorframes.project import new_project

        d = new_project(a.root, a.name, request=a.request, language=a.language, mode=a.mode, ask=a.ask, deliver=a.deliver, style=a.style, format=a.format)
        print(d)
        print(f"Characters: {styles.people_of(styles.all_of(d))} (if somebody is seen; anybody new: python -m vectorframes character \"<description>\")")
        if style := ", ".join(styles.all_of(d)):
            print(f"Style: {style} (its pieces are in look.py)")
        if beats.is_pulse(d):
            if recipe := recipes.of(d):
                print(f"Recipe: {recipe.label} (skill {recipe.skill}). video.py is already a whole film about {recipe.story}: tell this story with it")
            print("Format: pulse (no voice, everything on the beat: the plan is beats.md, the skill vf-pulse). If they do want a voice: delete the folder and use --format voice")
        if tools := catalog.of(d):
            print(f"Tools: {', '.join(t.name for t in tools)}")
            if any(t.slug == "anuncio-de-producto" for t in tools) and not beats.is_pulse(d):
                print("An advertisement without a voice does not need these stages either: copy examples/promo.py, a whole one with its song, and change brand, offer and product (vf-promo)")
            if any(t.slug == "letra-viva" for t in tools) and not beats.is_pulse(d):
                print("If a song leads and nobody narrates, these stages are not needed: python -m vectorframes song <audio> --film <film.py> writes the film to begin from (vf-lyrics)")
        if feel := music.asked(a.request):
            print(f"Music: {feel}, a band ({music.FEELS[feel]}). " + (f'In video.py: from vectorframes.bigband import compose; song = compose("{feel}", bars=16, loop=True); ck = song.clock' if beats.is_pulse(d)
                  else f"Once the storyboard is written: python -m vectorframes music set {d} {feel}"))
        if repo := github.named_in(a.request):
            print(f"Repository: its figures, with source and date: python -m vectorframes repo {repo} --project {d}")
        for hint in catalog.hints(d):
            print(f"Maybe: {hint}")
        print(f"Next: python -m vectorframes status {d}", file=sys.stderr)
        return 0
    if a.cmd == "intake":
        from vectorframes.project import find_voice, intake, project_language, unpack_voice, voice_files

        proj = resolve_project(a.project)
        if a.audio:
            audio = Path(a.audio)
            if not audio.is_file():
                raise FileNotFoundError(f"audio file not found: {audio}")
            if audio.suffix.lower() in (".zip", ".rar", ".7z"):
                audio = unpack_voice(audio, proj / "audio")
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
        if (script.parent / "brief.md").is_file() and not a.out:
            from vectorframes.project import stamp

            stamp(script.parent, "scenes")
        if comp.placeholders:
            print(f"warning: these scenes are still placeholders: {', '.join(comp.placeholders)}", file=sys.stderr)
        return 0
    if a.cmd == "mix":
        return _mix(a)
    if a.cmd == "music":
        return _music(a)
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
    if a.cmd == "render" and is_project and not a.skip_story_check and a.quality != "draft":
        from vectorframes import gates

        if main(["check", str(proj)]):
            print("render stopped: fix the errors above (or --skip-story-check)", file=sys.stderr)
            return 1
        waiting = [f"{n}: {g.state}" for n in gates.names() if not (g := gates.gate(proj, n)).passed]
        if waiting:
            print("render stopped, reviews not passed: " + "; ".join(waiting) + f"\nNext: python -m vectorframes status {proj}   (a silent draft: --quality draft)", file=sys.stderr)
            return 1
    comp = load(str(script))
    out = Path(a.out) if a.out else (proj / "build" if is_project else Path("build"))
    film = out if a.cmd == "render" and out.suffix.lower() == ".mp4" else None    # a file and not a folder: the project of the render goes to a folder next to it
    if film:
        out = film.with_name(f"{film.stem}_build")
    if a.cmd == "render" and is_project:
        from vectorframes.guide import mix_is_stale

        if blockers := _render_blockers(proj, comp, a):
            print("render stopped:\n- " + "\n- ".join(blockers), file=sys.stderr)
            return 1
        if not (proj / "mix.m4a").is_file() or mix_is_stale(proj):
            print(f"warning: mix.m4a is missing or out of date; run `python -m vectorframes mix {proj}` for the music and the sound effects", file=sys.stderr)
    if a.cmd == "preview":
        from vectorframes.anchor import people_notes
        from vectorframes.preview import contact_sheet

        for line in people_notes(comp):
            print(f"warning: {line}")
        for sc in comp.scenes:
            sc.check_ids()                                                     # the video would stop there: better to know it in the first look
        picture = out if out.suffix.lower() == ".png" else out / "sheet.png"
        picture.parent.mkdir(parents=True, exist_ok=True)
        print(contact_sheet(comp, picture, count=a.count, start=a.t0, end=a.t1, at=a.at, real=a.real,
                            width=a.width or (min(800, max(240, 1900 // min(8, len(a.at)))) if a.at else 240)))
        return 0
    paint = lambda folder: _npx(["render", "-o", "video.mp4", "--quality", a.quality, *([] if a.verbose else ["--quiet"])], folder)
    some = a.cmd == "render" and a.scenes
    if a.cmd == "render" and (a.parts or some):
        from vectorframes import parts

        parts.render(comp, out, paint, quality=a.quality, scenes=[s.strip() for s in a.scenes.split(",")] if some else ())
        if some:
            print((out / "video.mp4").replace(film) if film else out / "video.mp4")
            return 0
    else:
        html = compile_hyperframes(comp, out)
        print(html)
    if a.cmd == "lint":
        return _npx(["lint"], out)
    if a.cmd == "render":
        rc = 0
        if not a.parts:
            (out / "video.mp4").unlink(missing_ok=True)  # a failed render must not leave the previous video looking new
            rc = paint(out)
        if rc:
            print(f"render failed (exit code {rc}). If it ran out of memory: render --parts. HyperFrames' own check: npx -y {HYPERFRAMES} doctor", file=sys.stderr)
            return rc
        if bad := verify_video(out / "video.mp4", comp):
            print("the MP4 does not match the composition: " + "; ".join(bad), file=sys.stderr)
            return 1
        if a.dither:
            from vectorframes import dither

            print(dither.convert(out / "video.mp4", out / "video_dither.mp4", colors=a.dither))
        if film:
            print((out / "video.mp4").replace(film))
        if is_project:
            from vectorframes import delivery, gates

            delivery.record(proj, f"rendered, quality {a.quality}" + (", checks and reviews skipped" if a.skip_story_check else ""))
            (proj / "production.md").write_text(gates.production_report(proj), encoding="utf-8")
            print(proj / "production.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
