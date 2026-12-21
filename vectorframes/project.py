"""Video project workflow helpers: scaffold, audio intake check and per-scene review sheets.

A project folder (`projects/<name>/`) follows the production pipeline:

    brief.md         what was asked (topic, language, platform, length)
    script.md        narration script; the text under `## Narration` is what gets recorded
    audio/           the voice-over delivered by the user (any format)
    words.json       word timings (written by `vectorframes intake`)
    storyboard.md    scene-by-scene plan (approved before building)
    video.py         the composition (defines `composition`)
    sound_design.py  the SFX plan (defines `design`, a SoundDesign)
    review/          scene sheets shown to the user before the final render
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

from vectorframes.composition import Audio, Composition

TEMPLATES: dict[str, str] = {
    "brief.md": """# Brief

- Created: {created}
- Request: {request}
- Language: {language}
- Platform: TikTok / Reels / YouTube Shorts (9:16, 1080x1920, 30 fps)
- Target length: under 60 s
- Source material:
- Audience:
- Who it happens to / what is in the way:
- Goal (follow / comment / share / visit):
""",
    "script.md": """# Script — {name}

<!-- Write with the vf-scriptwriting skill. Only the text under "## Narration" is recorded. -->

- Story engine: <!-- transformation | mystery | quest | duel | myth-bust | ticking clock | confession -->
- Who:
- Wants:
- Obstacle:
- Viewer's question:
- Last line:
- Send-to-a-friend moment:

## Hook (0–3 s)
<!-- three options, different types, recommended first. Types: problem, curiosity, contrarian, stakes, character
- (problem) ...
- (curiosity) ...
- (contrarian) ...
-->

## Narration

## Causal chain

## On-screen text ideas

## Call to action
""",
    "storyboard.md": """# Storyboard — {name}

<!-- Write with the vf-storyboarding skill after the audio is delivered and checked. -->

## Visual story

- Logline:
- Visual thread:
- First and last frame:
- Signature shot:
- What pictures say that the voice doesn't:

## Style bible

## Scenes

<!-- One block per scene; video.py runs them. Field reference: vectorframes/storyboard.py
### Scene 1 — hook · "first words"
- Joint: -
- Energy: 3
- Change: before → after
- Question: what the viewer is waiting to know
- Shot: close
- Camera: push-in
- Acting: sad; startle on "word"
- Text: "ON SCREEN" on "word"
- Transition out: cut
- Sound: thud on "word" (peak)
-->
""",
    "video.py": '''"""Composition for {name}. storyboard.md drives timing, camera, transitions, acting, text and sound."""

from pathlib import Path

from vectorframes import Storyboard
from vectorframes.project import project_audio, project_words

HERE = Path(__file__).parent
words = project_words(HERE)  # words.json after `intake`; estimated from script.md before the voice exists
board = Storyboard.load(HERE / "storyboard.md", words)

# Draw each scene, above board.build(). Scenes without a function show a placeholder, and `render` refuses them.
#
# @board.scene("hook")
# def hook(s):
#     hero = s.perform(Actor("hero", color="#39ff88"))      # does this scene's Acting cues
#     return [Rect("ground", x=540, y=2100, w=3240, h=1900), hero.element(s.duration)]

composition = board.build(captions="bold_pop")
composition.audio = project_audio(HERE)  # mix.m4a, else the voice alone, else silent
''',
    "sound_design.py": '''"""SFX plan for {name}. Run: python sound_design.py  (writes mix.m4a)."""

import runpy
from pathlib import Path

from vectorframes.project import find_voice
from vectorframes.sound import Ambience

HERE = Path(__file__).parent
video = runpy.run_path(str(HERE / "video.py"))
board = video["board"]
voice = find_voice(HERE)

# Transitions and the storyboard's Sound cues are already placed; add only what is missing.
design = board.sound_design(narration=voice, ambience=Ambience(level=0.05))
# design.build_up(t)                   riser that ends on a reveal
# design.ladder([t1, t2, t3], "pop")   rising rewards

if __name__ == "__main__":
    print(design.export(HERE / "mix.m4a"))
''',
}


def new_project(root: str | Path, name: str, *, request: str = "", language: str = "es") -> Path:
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name):
        raise ValueError(f"project name {name!r}: use lowercase letters, digits, '-' or '_', e.g. 'my-video'")
    d = Path(root) / name
    if d.exists():
        raise FileExistsError(f"{d} already exists: continue it (`vectorframes status {d}`) or choose another name")
    (d / "audio").mkdir(parents=True)
    (d / "review").mkdir()
    from datetime import datetime, timezone

    created = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    for fn, tpl in TEMPLATES.items():
        (d / fn).write_text(tpl.format(name=name, request=request or "-", language=language, created=created), encoding="utf-8")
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


def voice_files(project: str | Path) -> list[Path]:
    """Recordings in <project>/audio/, ignoring .DS_Store, .gitkeep, notes and other strays."""
    return sorted(p for p in (Path(project) / "audio").glob("*") if p.is_file() and p.suffix.lower() in _AUDIO and not p.name.startswith("."))


def find_voice(project: str | Path) -> Path:
    """The recording to use: the one `intake` measured, or the only one there is."""
    d, files = Path(project), voice_files(project)
    if not files:
        raise RuntimeError(f"no voice-over in {d / 'audio'}: ask the user for the recording and save it there (synthesize it with `vectorframes voice` only if they ask)")
    if len(files) == 1:
        return files[0]
    if (d / "intake.json").is_file():
        used = re.split(r"[/\\]", json.loads((d / "intake.json").read_text(encoding="utf-8"))["audio"])[-1]
        for f in files:
            if f.name == used:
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


# ----------------------------------------------------------------------------- review sheets
def scene_sheets(comp: Composition, out_dir: str | Path, *, per_scene: int = 4, width: int = 216) -> list[Path]:
    """One PNG per scene (frames at evenly spaced moments), plus an index sheet, for user approval."""
    from vectorframes.preview import _need, frame_png

    _need("PIL")
    from PIL import Image, ImageDraw

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    h = round(width * comp.height / comp.width)
    paths = []
    import io

    for si, (sc, (a, b)) in enumerate(zip(comp.scenes, comp.windows(), strict=True)):
        sheet = Image.new("RGB", (per_scene * (width + 8) + 8, h + 40), "#111111")
        d = ImageDraw.Draw(sheet)
        d.text((10, 8), f"scene {si + 1} · {sc.id} · {a:.2f}-{b:.2f} s", fill="#ffffff")
        for k in range(per_scene):
            t = a + (b - a) * (k + 0.5) / per_scene
            im = Image.open(io.BytesIO(frame_png(comp, t, scale=width / comp.width))).convert("RGB").resize((width, h))
            sheet.paste(im, (8 + k * (width + 8), 32))
        p = out / f"scene_{si + 1:02d}_{sc.id}.png"
        sheet.save(p)
        paths.append(p)
    return paths


def animatic(project: str | Path, *, words=None):
    """Composition of placeholders from storyboard.md. Word times are estimated until the voice is recorded."""
    from vectorframes.storyboard import Storyboard

    d = Path(project)
    if words is None:
        words = project_words(d)
    board = Storyboard.load(d / "storyboard.md", words)
    return board, board.build()
