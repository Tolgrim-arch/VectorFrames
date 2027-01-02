"""Video project files: scaffold, voice, audio intake and the images the reviews look at.

A project folder (`projects/<name>/`) holds one production. Each stage writes one deliverable:

    brief.md         what was asked, the mode (autonomous by default) and the review budget
    research.md      facts with their sources
    story.md         the story design: what the viewer discovers and in what order
    script.md        the narration (only `## Narration` is recorded) and what the other channels carry
    audio/           the voice-over (delivered by the user, or made by a local engine they configured)
    words.json       word timings (written by `vectorframes intake`)
    art.md, look.py  art direction, and the same decisions as code: palette, type, assets, styleframes
    storyboard.md    what is seen in every scene; also drives the engine
    video.py         the composition (defines `composition`); its first pass is the visual storyboard
    sound_design.py  the sound plan (defines `design`, a SoundDesign)
    review/          images for the reviews: look.png, boards_*.png, scene_*.png
    reviews/         the rounds of criticism of each gate
    production.json  skills consulted, approvals, events; production.md is its readable report
"""

from __future__ import annotations

import json
import re
import shutil
from dataclasses import asdict, dataclass, field
from pathlib import Path

from vectorframes import catalog, styles
from vectorframes.composition import Audio, Composition

# Templates name the decisions and say where they are taught. They never contain a filled example to imitate.
TEMPLATES: dict[str, str] = {
    "brief.md": """# Brief

- Created: {created}
- Request: {request}
- Style: {style}
- Characters: {people}
- Tools: {tools}
- Language: {language}
- Platform: TikTok / Reels / YouTube Shorts (9:16, 1080x1920, 30 fps)
- Length: up to 60 s
- Source material:
- Audience:
- What we want them to do afterwards:
- Deliver: {deliver}
- Mode: {mode}
- Ask approval at: {ask}
- Review rounds: 3
- Review minutes: 45

<!-- Style: own (designed for this video) or the name of one in styles/.
Characters: who draws the people, if there are any: vector-irasutoya (skill vf-characters) unless the user names another style.
A known person is a caricature that is recognised; a real one without a known face, cast("desconocido").
Tools: the pieces that the user asked for by name (`python -m vectorframes tools` lists them), or none. You may use others; these have to be seen or heard.
Deliver: video, or where to stop because the user asked only for that part: script, storyboard (written), boards (drawn).
Mode: autonomous (nobody approves; the agent reviews and corrects its own work), assisted (the user approves
only the gates listed in "Ask approval at": script, plan (the written storyboard), look, storyboard, final) or supervised (every gate).
Change it only if the user asks. Review rounds and minutes are per gate. -->
""",
    "research.md": """# Research: {name}

<!-- Skill: vf-research -->

## Facts
<!-- One per line: - claim | source (link or file, repeated on every line; for a calculation, its inputs) | date checked -->

## Disputed or unknown

## Oddest true thing
""",
    "story.md": """# Story: {name}

<!-- Skill: vf-storytelling. Decide in this order; the script comes later. -->

- Carried by:
- Protagonist:

## Viewer now

## Viewer after

## Why it is interesting

## Options
<!-- Ways to tell it that differ in opening image, order of discovery or ending. One list item each. -->

## Chosen

## Progression
<!-- One list item per step: what the viewer knows or feels after it that they did not before. -->

## Promise and payoff
""",
    "script.md": """# Script: {name}

<!-- Skill: vf-scriptwriting. Only the text under "Narration" is recorded. -->

## Openings
<!-- Several candidates before choosing: - format: the line as it would be said. Compare them with: python -m vectorframes hooks <project> -->

## Narration

## Voice direction

## Channels
<!-- What the voice does not say because something else carries it: - picture: ... - text: ... - sound: ... - silence: ... -->

## Call to action
""",
    "art.md": """# Art direction: {name}

<!-- Skill: vf-art-direction. look.py says the same in code. -->

## Idea

## Palette
<!-- - #RRGGBB role: what this colour means in this video -->

## Type

## Shapes and light

## Composition

## Motion character

## Motif

## Refused defaults
""",
    "look.py": '''"""Look of {name}: art.md as code. The styleframes and every scene use these pieces, so nothing is designed twice."""

PALETTE = {{}}          # "name": "#rrggbb", the ones in art.md
CAPTIONS = "dynamic"   # the words of the voice as the layout, at the top: nothing to write. Or small captions ("clean", "kinetic"), or None
CAPTION_OPTIONS = {{}}  # dynamic: accent, keywords, family, at={{"scene": {{"y": 1060}}, "other scene": None}} (dynamic_text.py)
TEXT_STYLE = {{}}       # on-screen text from the storyboard: size, weight, family, color, y, x, align, plate, enter

# People, if there are any: vector-irasutoya, in any look. ana = cast("doctora", 540); or person("ana", x=540, y=1500, size=1.5, vary=True, woman=True, ...). Skill vf-characters
# from vectorframes.irasuto import Irasuto as person
# from vectorframes.irasuto_cast import saved as cast

# Reusable pieces: functions that return elements, e.g. def horizon(id, y): ...

STYLEFRAMES = {{}}      # "name": function returning a list of elements (the first one covers the background)
''',
    "storyboard.md": """# Storyboard: {name}

<!-- Skill: vf-storyboarding. The four prose fields are required; the format is in vectorframes/storyboard.py.
Scene heading: ### Scene N - name · "words it starts on" -->

## The film in pictures
<!-- What someone would understand watching this without sound, start to end. -->

## Music
<!-- Skill: vf-music, once the scenes are animated. "- Mood: <mood>", or "none: why this video is better without it". -->

## Scenes
""",
    "video.py": '''"""Composition of {name}. storyboard.md drives timing, camera, transitions and text; look.py holds the pieces."""

from pathlib import Path

from vectorframes import Storyboard
from vectorframes.project import project_audio, project_look, project_words

HERE = Path(__file__).parent
look = project_look(HERE)
words = project_words(HERE)  # words.json after `intake`; estimated from script.md before the voice exists
board = Storyboard.load(HERE / "storyboard.md", words)

# One function per scene, above board.build(): @board.scene("name"), receives s (s.duration, s.T("word")), returns elements.

composition = board.build(captions=look.CAPTIONS, caption_options=look.CAPTION_OPTIONS, text_style=look.TEXT_STYLE)
composition.audio = project_audio(HERE)  # mix.m4a, else the voice alone, else silent
''',
    "sound_design.py": '''"""Sound of {name}. Skill: vf-sound-design. Run: python -m vectorframes mix {name}  (writes mix.m4a)."""

import runpy
from pathlib import Path

from vectorframes.project import find_voice

HERE = Path(__file__).parent
video = runpy.run_path(str(HERE / "video.py"))
board = video["board"]
voice = find_voice(HERE)

# Holds the storyboard's Sound cues and nothing else. Every addition needs a reason that can be written next to it.
# The music comes from the storyboard too (## Music, and Music: in the scenes). Skill: vf-music.
design = board.sound_design(narration=voice)

if __name__ == "__main__":
    print(design.export(HERE / "mix.m4a"))
''',
}


# What a video with the motion graphics of `vf-kinetic`, `vf-elastic` and `vf-lyrics` always needs: nobody should have to remember it.
LIVELY = ("edicion-cinetica", "movimiento-elastico", "letra-viva", "edicion-reportaje")
_WIRES = {
    "video.py": ("composition.audio =", """
# Motion graphics (vf-kinetic). In storyboard.md the transitions are `cut`. Here, in this order: flip(composition.scenes[i], ...), punch_in(composition.scenes[i], ...), and then join.
composition.scenes = join(composition.scenes, "whip:left", "zoom", "whip:up", "flood")  # one for each cut, or fewer that take turns; a scene lasts 0.5 s or more
composition.shutter = 0.8  # the blur of a camera; 0 while you look at positions
composition.audio ="""),
    "sound_design.py": ('if __name__ ==', """score(design, video["composition"])  # the blow of every piece and every `animate`, on its frame

if __name__ =="""),
}


def wire(project: str | Path) -> bool:
    """Give a project that is still as `new` left it the joins, the shutter and the sound of motion graphics."""
    d, done = Path(project), False
    for fn, (old, new) in _WIRES.items():
        f = d / fn
        text = f.read_text(encoding="utf-8") if f.is_file() else ""
        if ("def " in text or "kinetic" in text) or text.count(old) != 1:
            continue
        text = text.replace(old, new.lstrip("\n") if fn != "video.py" else new)
        if fn == "video.py":
            text = text.replace("from vectorframes.project import", "from vectorframes.kinetic import join\nfrom vectorframes.project import")
        elif fn == "sound_design.py":
            text = text.replace("from vectorframes.project import", "from vectorframes.kinetic_sound import score\nfrom vectorframes.project import")
        f.write_text(text, encoding="utf-8")
        done = True
    return done


def new_project(root: str | Path, name: str, *, request: str = "", language: str = "es", ask: str = "", mode: str = "", deliver: str = "video", style: str = "", format: str = "") -> Path:
    """style: a name of styles/; without it, the one that the request names, if it names one. format: "pulse" (no voice, on the beat) or "voice"; without it, what the style or the request asks for."""
    from vectorframes import beats, recipes

    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name):
        raise ValueError(f"project name {name!r}: use lowercase letters, digits, '-' or '_', e.g. 'my-video'")
    both = [styles.pick(x) for x in style.split(",")] if style else styles.all_named_in(request)
    recipe = recipes.find(request, both) if format != "voice" else None               # a whole kind of video: its styles, its format and its starter
    if recipe:
        both = list(recipe.styles)
    both.sort(key=lambda n: styles.names()[n].get("format") == "pulse")
    style = both[0] if both else ""
    mode = mode or ("assisted" if ask else "autonomous")
    d = Path(root) / name
    if d.exists():
        raise FileExistsError(f"{d} already exists: continue it (`vectorframes status {d}`) or choose another name")
    (d / "audio").mkdir(parents=True)
    (d / "review").mkdir()
    from datetime import datetime, timezone

    created = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    for fn, tpl in TEMPLATES.items():
        (d / fn).write_text(tpl.format(name=name, request=request or "-", language=language, created=created, mode=mode, ask=ask, deliver=deliver, style=", ".join(both) or "own", people=styles.people_of(both), tools=", ".join(catalog.named_in(request)) or "none"), encoding="utf-8")
    if style:
        styles.start(d, style)
    pixels = any(styles.names()[n].get("format") == "pulse" for n in both)
    if format == "pulse" or (not format and (pixels or beats.asked_in(request))):
        beats.scaffold(d, name, mixed=len(both) > 1, sharp=not pixels, recipe=recipe)
    elif any(t.slug in LIVELY for t in catalog.of(d)):
        wire(d)
    return d


def narration_text(script_md: str) -> str:
    """Text under '## Narration' (whole file if there is no such section), without markdown/comments."""
    s = re.sub(r"<!--.*?-->", "", script_md, flags=re.DOTALL)
    m = re.search(r"^##\s*Narration\s*$(.*?)(?=^##\s|\Z)", s, flags=re.MULTILINE | re.DOTALL)
    body = m.group(1) if m else s
    body = re.sub(r"^#.*$", "", body, flags=re.MULTILINE)
    return re.sub(r"[*_>`]", "", body).strip()


# ----------------------------------------------------------------------------- project files
_AUDIO = {".wav", ".mp3", ".m4a", ".aac", ".ogg", ".opus", ".flac", ".mp4", ".webm", ".aiff", ".aif", ".wma"}


def voice_files(project: str | Path, *, final: bool = False) -> list[Path]:
    """Recordings in <project>/audio/, ignoring strays. `final` leaves out the edge-tts test voice."""
    from vectorframes.tts import FILE

    return sorted(p for p in (Path(project) / "audio").glob("*") if p.is_file() and p.suffix.lower() in _AUDIO and not p.name.startswith(".")
                  and not (final and p.name == FILE))


def timed_audio(project: str | Path) -> str:
    """Name of the recording that `intake` measured, or ""."""
    f = Path(project) / "intake.json"
    return re.split(r"[/\\]", json.loads(f.read_text(encoding="utf-8"))["audio"])[-1] if f.is_file() else ""


def unpack_voice(archive: str | Path, folder: str | Path) -> Path:
    """The one recording inside a .zip, .rar or .7z: users often send the voice compressed."""
    import subprocess
    import zipfile

    archive, folder = Path(archive), Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    tool = next((t for t in ("bsdtar", "7z", "unrar") if shutil.which(t)), "")
    zipped = zipfile.is_zipfile(archive)
    if zipped:
        with zipfile.ZipFile(archive) as z:
            names = z.namelist()
    elif tool == "bsdtar":
        names = subprocess.run(["bsdtar", "-tf", str(archive)], capture_output=True, text=True, check=True).stdout.splitlines()
    elif tool:
        listing = ["7z", "l", "-ba", "-slt", str(archive)] if tool == "7z" else ["unrar", "lb", str(archive)]
        names = [x.removeprefix("Path = ") for x in subprocess.run(listing, capture_output=True, text=True, check=True).stdout.splitlines()
                 if tool == "unrar" or x.startswith("Path = ")]
    else:
        raise RuntimeError(f"nothing here opens {archive.name}: install bsdtar (Debian or Ubuntu: apt-get install -y libarchive-tools), or ask the user for the WAV or MP3")
    sounds = [n for n in names if Path(n).suffix.lower() in _AUDIO and not Path(n).name.startswith(".")]
    if len(sounds) != 1:
        raise RuntimeError(f"{archive.name} has {len(sounds)} recordings ({', '.join(sounds) or 'none'}): extract the right one and pass it with --audio")
    if zipped:
        with zipfile.ZipFile(archive) as z:
            data = z.read(sounds[0])
    else:
        data = subprocess.run({"bsdtar": ["bsdtar", "-xOf", str(archive), sounds[0]], "7z": ["7z", "e", "-so", str(archive), sounds[0]],
                               "unrar": ["unrar", "p", "-inul", str(archive), sounds[0]]}[tool], capture_output=True, check=True).stdout
    out = folder / Path(sounds[0]).name  # only the file name: a path inside the archive cannot write elsewhere
    if out.exists() and out.read_bytes() != data:
        raise FileExistsError(f"{out} is a different recording: rename one of them")
    out.write_bytes(data)
    return out


def find_voice(project: str | Path) -> Path:
    """The recording to use: the one `intake` measured, or the only one there is."""
    d, files = Path(project), voice_files(project, final=True) or voice_files(project)
    if not files:
        raise RuntimeError(f"no voice-over in {d / 'audio'}: run `vectorframes voice` (it uses the local engine if there is one, or prepares the request) or ask the user for the recording")
    if len(files) == 1:
        return files[0]
    for f in files:
        if f.name == timed_audio(d):
            return f
    raise RuntimeError(f"several recordings in {d / 'audio'} ({', '.join(f.name for f in files)}): "
                       f"choose one with `vectorframes intake {d} --audio <file>`")


def project_words(project: str | Path):
    """Word times from words.json, or estimated from script.md while the voice is not recorded."""
    from vectorframes.align import estimate_words, load_words

    d = Path(project)
    if (d / "words.json").is_file():
        return load_words(d / "words.json")
    return estimate_words(narration_text((d / "script.md").read_text(encoding="utf-8")))


def project_look(project: str | Path):
    """look.py as a namespace: look.PALETTE, look.CAPTIONS, look.any_function."""
    import runpy
    from types import SimpleNamespace

    return SimpleNamespace(**runpy.run_path(str(Path(project) / "look.py")))


def project_audio(project: str | Path) -> Audio | None:
    d = Path(project)
    if (d / "mix.m4a").is_file():
        return Audio(str(d / "mix.m4a"))
    return Audio(str(find_voice(d))) if voice_files(d) else None


def project_language(project: str | Path) -> str:
    """The `- Language:` line of brief.md (written by `new --language`)."""
    f = Path(project) / "brief.md"
    m = re.search(r"^- Language:\s*([a-z]{2,3})\b", f.read_text(encoding="utf-8"), flags=re.MULTILINE) if f.is_file() else None
    return m.group(1) if m else "es"


# ----------------------------------------------------------------------------- audio intake
@dataclass
class IntakeReport:
    audio: str
    duration: float
    sample_rate: int
    channels: int
    loudness_lufs: float | None
    true_peak_db: float | None
    head_silence: float
    tail_silence: float
    method: str
    words: int
    missing: list[str] = field(default_factory=list)   # script words the voice did not say (ASR only)
    extra: list[str] = field(default_factory=list)     # spoken words not in the script (ASR only)
    warnings: list[str] = field(default_factory=list)

    def markdown(self) -> str:
        lines = [f"# Audio intake — {Path(self.audio).name}", "",
                 f"- Duration: {self.duration:.2f} s · {self.sample_rate} Hz · {self.channels} ch",
                 f"- Loudness: {self.loudness_lufs} LUFS · true peak {self.true_peak_db} dBTP",
                 f"- Silence: head {self.head_silence:.2f} s · tail {self.tail_silence:.2f} s",
                 f"- Word timing: {self.method} ({self.words} words)"]
        if self.missing or self.extra:
            lines += [f"- Not said (in script): {', '.join(self.missing) or '-'}", f"- Said but not in script: {', '.join(self.extra) or '-'}"]
        lines += [""] + ([f"- ⚠ {w}" for w in self.warnings] or ["- No problems found."])
        return "\n".join(lines) + "\n"


_NUM = {"0": "cero", "1": "uno", "2": "dos", "3": "tres", "4": "cuatro", "5": "cinco", "6": "seis", "7": "siete",
        "8": "ocho", "9": "nueve", "10": "diez", "100": "ciento", "1000": "mil"}


def _expand(tokens: list[str]) -> list[str]:
    """Digits -> Spanish number words; '2d' -> 'dos d' (spoken forms recognizers write as digits)."""
    out: list[str] = []
    for t in tokens:
        m = re.fullmatch(r"(\d+)([a-z]*)", t)
        if m and m.group(1) in _NUM:
            out.append(_NUM[m.group(1)])
            if m.group(2):
                out.append(m.group(2))
        else:
            out.append(t)
    return out


def _variants(tokens: list[str]) -> set[str]:
    """Tokens plus joins of 2-3 neighbours, so 'pixel ai' matches 'pixelai'."""
    v = set(tokens)
    for n in (2, 3):
        v.update("".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1))
    return v


def _ebur128(path: Path) -> tuple[float | None, float | None]:
    import subprocess

    from vectorframes.audio import _ffmpeg

    out = subprocess.run([_ffmpeg(), "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True, check=False).stderr
    tail = out[out.rfind("Summary"):]
    li = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    tp = re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail)
    return (float(li.group(1)) if li else None, float(tp.group(1)) if tp else None)


def intake(audio: str | Path, script_md: str, out_dir: str | Path, *, backend: str = "auto", language: str = "es") -> IntakeReport:
    """Check a delivered voice-over and produce word timings. Writes words.json, words.srt, intake.md."""
    from vectorframes.align import asr_words, save_words, to_srt, transcribe
    from vectorframes.audio import load_pcm, probe_duration
    from vectorframes.text import normalize
    from vectorframes.tools import require

    audio, out = Path(audio), Path(out_dir)
    script = narration_text(script_md)
    import subprocess

    info = subprocess.run([require("ffprobe"), "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate,channels",
                           "-of", "json", str(audio)], capture_output=True, text=True, check=False).stdout
    st = (json.loads(info or "{}").get("streams") or [{}])[0]
    dur = probe_duration(audio)
    lufs, tp = _ebur128(audio)
    pcm, sr = load_pcm(audio, sample_rate=16000, force=True)
    thr = 0.01 * 32768
    first = next((i for i, v in enumerate(pcm) if abs(v) > thr), 0)
    last = next((i for i in range(len(pcm) - 1, -1, -1) if abs(pcm[i]) > thr), len(pcm) - 1)
    rep_missing: list[str] = []
    rep_extra: list[str] = []
    words, method = transcribe(audio, script, backend=backend, language=language)
    if method.startswith("asr"):
        heard = _expand([normalize(w.text) for w in asr_words(audio, backend=backend, language=language)])
        wanted = _expand([normalize(w.text) for w in words])
        hs, ws = _variants(heard), _variants(wanted)
        rep_missing = sorted({w for w in wanted if w and w not in hs})
        rep_extra = sorted({w for w in heard if w and w not in ws})
    save_words(words, out / "words.json", method=method)
    (out / "words.srt").write_text(to_srt(words, max_words=1), encoding="utf-8")
    rep = IntakeReport(str(audio), dur, int(st.get("sample_rate", 0) or 0), int(st.get("channels", 0) or 0), lufs, tp,
                       first / sr, (len(pcm) - 1 - last) / sr, method, len(words), rep_missing, rep_extra)
    if dur > 60:
        rep.warnings.append(f"{dur:.1f} s is over 60 s: short-form reach drops; consider trimming the script")
    if tp is not None and tp > -0.5:
        rep.warnings.append("true peak above -0.5 dBTP: possible clipping in the recording")
    if lufs is not None and lufs < -30:
        rep.warnings.append("very quiet recording: check the export settings")
    if rep.head_silence > 0.6:
        rep.warnings.append(f"{rep.head_silence:.2f} s of silence before the first word: the hook starts late (trim it)")
    if method == "align":
        rep.warnings.append("timings from offline alignment (no speech recognizer installed): deviations from the script are not detected")
    if rep_missing or rep_extra:
        rep.warnings.append("the recording differs from the script: captions follow the script spelling; review words.json")
    (out / "intake.md").write_text(rep.markdown(), encoding="utf-8")
    (out / "intake.json").write_text(json.dumps(asdict(rep), ensure_ascii=False, indent=1), encoding="utf-8")
    return rep


# ----------------------------------------------------------------------------- voice
def tts_command(project: str | Path) -> str:
    """Local voice engine authorised by the user: VECTORFRAMES_TTS or "tts" in projects/studio.json. Never a default."""
    import os

    f = Path(project).resolve().parent / "studio.json"
    return os.environ.get("VECTORFRAMES_TTS", "") or (json.loads(f.read_text(encoding="utf-8")).get("tts", "") if f.is_file() else "")


def synthesize(project: str | Path, command: str) -> Path:
    """Run the local engine. {text} and {out} in the command are file paths; without {text} the narration goes to stdin."""
    import shlex
    import subprocess

    d = Path(project)
    out, txt = d / "audio" / "voice.wav", d / "build" / "narration.txt"
    text = re.sub(r"\s*\[[^\]]*\]\s*", "\n\n", narration_text((d / "script.md").read_text(encoding="utf-8"))).strip()
    txt.parent.mkdir(exist_ok=True)
    out.parent.mkdir(exist_ok=True)
    txt.write_text(text + "\n", encoding="utf-8")
    args = [a.replace("{text}", str(txt)).replace("{out}", str(out)) for a in shlex.split(command)]
    r = subprocess.run(args, input=text, capture_output=True, text=True, check=False)
    if r.returncode or not out.is_file():
        raise RuntimeError(f"the voice engine failed ({args[0]}): {(r.stderr or r.stdout).strip()[-300:] or 'it did not write ' + str(out)}")
    return out


def voice_request(project: str | Path) -> str:
    """The one message an autonomous production sends the user before delivery: text to record and how to say it."""
    from vectorframes.story import section

    d = Path(project)
    md = (d / "script.md").read_text(encoding="utf-8")
    es = project_language(d) == "es"
    ask = (f"Solo necesito la voz: pega este texto en tu generador, exporta el audio y envíamelo (o déjalo en {d / 'audio'}). Mientras tanto sigo con el resto."
           if es else f"I only need the voice: paste this text into your generator, export the audio and send it (or drop it in {d / 'audio'}). I keep working meanwhile.")
    return f"{ask}\n\n```\n{narration_text(md)}\n```\n\n{'Dirección de voz' if es else 'Voice direction'}:\n\n```\n{section(md, 'Voice direction')}\n```"


# ----------------------------------------------------------------------------- images for the reviews
def _font(size: int, weight: int = 500):
    from PIL import ImageFont

    from vectorframes.captions import _font_path

    path = _font_path("Inter", weight)
    try:
        return ImageFont.truetype(path, size) if path else ImageFont.load_default(size)
    except OSError:
        return ImageFont.load_default(size)


def _frame(comp: Composition, t: float, width: int):
    import io

    from vectorframes.preview import _need, frame_png

    _need("PIL")
    from PIL import Image

    h = round(width * comp.height / comp.width)
    return Image.open(io.BytesIO(frame_png(comp, t, scale=width / comp.width))).convert("RGB").resize((width, h))


def scene_sheets(comp: Composition, out_dir: str | Path, *, per_scene: int = 6, width: int = 250) -> list[Path]:
    """One PNG per scene: frames at evenly spaced moments, for judging movement and continuity."""
    from PIL import Image, ImageDraw

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("scene_*.png"):
        old.unlink()
    h = round(width * comp.height / comp.width)
    paths = []
    for si, (sc, (a, b)) in enumerate(zip(comp.scenes, comp.windows(), strict=True)):
        sheet = Image.new("RGB", (per_scene * (width + 8) + 8, h + 40), "#808080")
        d = ImageDraw.Draw(sheet)
        for k in range(per_scene):
            t = a + (b - a) * (k + 0.5) / per_scene
            sheet.paste(_frame(comp, t, width), (8 + k * (width + 8), 32))
            d.text((10 + k * (width + 8), 6), f"{sc.id} {t:.2f} s" if k == 0 else f"{t:.2f} s", fill="#000000", font=_font(18))
        p = out / f"scene_{si + 1:02d}_{sc.id}.png"
        sheet.save(p)
        paths.append(p)
    return paths


def look_sheet(look, out: str | Path, *, width: int = 420) -> tuple[Path, Composition]:
    """The styleframes large, then small in grey (does the hierarchy survive without colour?) and at thumbnail size."""
    from PIL import Image, ImageDraw

    from vectorframes.composition import Scene

    frames = getattr(look, "STYLEFRAMES", {})
    if not frames:
        raise RuntimeError("look.py has no STYLEFRAMES: draw 2 to 4 representative frames ('name': function returning elements)")
    comp = Composition(scenes=[Scene(re.sub(r"[^a-z0-9]+", "-", n.lower()), 1.0, elements=list(fn())) for n, fn in frames.items()])
    h = round(width * comp.height / comp.width)
    sw, tw = 150, 80
    sheet = Image.new("RGB", (len(frames) * (width + 16) + 16, h + 330), "#808080")
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(frames):
        im, x = _frame(comp, i + 0.5, width), 16 + i * (width + 16)
        sheet.paste(im, (x, 40))
        d.text((x, 10), n, fill="#000000", font=_font(20, 700))
        sheet.paste(im.convert("L").convert("RGB").resize((sw, sw * h // width)), (x, h + 52))
        sheet.paste(im.resize((tw, tw * h // width)), (x + sw + 16, h + 52))
    p = Path(out)
    p.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(p)
    return p, comp


def board_sheets(board, comp: Composition, out_dir: str | Path, *, width: int = 270, per_page: int = 3) -> list[Path]:
    """The visual storyboard: entry, exit and one to three moments between them, next to what is said and what the picture must tell."""
    from PIL import Image, ImageDraw

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("boards_*.png"):
        old.unlink()

    def moments(b) -> list[float]:
        first, last = b.start + min(0.12, (b.end - b.start) * 0.1), b.end - min(0.05, (b.end - b.start) * 0.1)
        n = 3 + (b.end - b.start > 6) + (b.end - b.start > 9)
        return [first + (last - first) * k / (n - 1) for k in range(n)]

    h, text_w, paths = round(width * comp.height / comp.width), 480, []
    for page in range(0, len(board.beats), per_page):
        rows = board.beats[page:page + per_page]
        cols = max(len(moments(b)) for b in rows)
        sheet = Image.new("RGB", (cols * (width + 8) + text_w + 24, len(rows) * (h + 16) + 8), "#f2f2f2")
        d = ImageDraw.Draw(sheet)
        for r, b in enumerate(rows):
            y = 8 + r * (h + 16)
            for k, t in enumerate(moments(b)):
                sheet.paste(_frame(comp, t, width), (8 + k * (width + 8), y))
            x, said = cols * (width + 8) + 20, " ".join(w.text for w in board.words if b.start - 0.1 <= w.start < b.end - 0.1)
            d.text((x, y), f"{b.n}. {b.id}  {b.start:.1f}-{b.end:.1f} s", fill="#000000", font=_font(24, 700))
            yy = y + 40
            for label, text in (("VOICE", said or "(silence)"), ("SAYS", b.get("says")), ("OUT", b.transition)):
                d.text((x, yy), label, fill="#777777", font=_font(15, 700))
                yy, line = yy + 20, ""
                for w in [*text.split(), None]:
                    if w is None or d.textlength(f"{line} {w}", font=_font(18)) > text_w - 20:
                        d.text((x, yy), line, fill="#111111", font=_font(18))
                        yy, line = yy + 24, ""
                    line = f"{line} {w}".strip()
                yy += 10
        p = out / f"boards_{page // per_page + 1}.png"
        sheet.save(p)
        paths.append(p)
    return paths


# What each set of images was rendered from: a review of old images is a review of another video.
RENDERED_FROM = {"beats": ["video.py", "look.py"], "look": ["look.py"], "boards": ["storyboard.md", "video.py", "look.py"], "scenes": ["storyboard.md", "video.py", "look.py", "words.json"]}


def stamp(project: str | Path, kind: str) -> None:
    from vectorframes.gates import digest

    f = Path(project) / "review" / "rendered.json"
    rows = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    f.write_text(json.dumps({**rows, kind: digest(project, RENDERED_FROM[kind])}, indent=1) + "\n", encoding="utf-8")


def is_fresh(project: str | Path, kind: str) -> bool:
    from vectorframes.gates import digest

    f = Path(project) / "review" / "rendered.json"
    return f.is_file() and json.loads(f.read_text(encoding="utf-8")).get(kind) == digest(project, RENDERED_FROM[kind])


def animatic(project: str | Path, *, words=None):
    """Storyboard and composition without artwork (each scene shows its description), to judge order and timing."""
    from vectorframes.storyboard import Storyboard

    d = Path(project)
    if words is None:
        words = project_words(d)
    board = Storyboard.load(d / "storyboard.md", words)
    return board, board.build()
