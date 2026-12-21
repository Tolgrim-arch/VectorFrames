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

from vectorframes.composition import Composition

TEMPLATES: dict[str, str] = {
    "brief.md": """# Brief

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

- Story engine:
- Viewer's question:
- Last line:
- Send-to-a-friend moment:

## Hook (0–3 s)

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

## Question ledger

| Question | Opens (word, t) | Closes (word, t) |
|---|---|---|

## Style bible

## Scenes
""",
    "video.py": '''"""Composition for {name}. Built from storyboard.md."""

from pathlib import Path

from vectorframes import Audio, Composition, Scene, Text
from vectorframes.align import load_words
from vectorframes.captions import caption_elements, find_phrase

HERE = Path(__file__).parent
words = load_words(HERE / "words.json")


def T(phrase: str, after: float = 0.0) -> float:
    return find_phrase(words, phrase, after=after)[0]


end = words[-1].end + 0.8
composition = Composition(scenes=[Scene("main", end, background="#101418").add(Text("title", text="{name}", x=540, y=900, size=96, fill="#ffffff"))])
composition.overlay(*caption_elements(words, "bold_pop", until=composition.duration))
mix = HERE / "mix.m4a"
composition.audio = Audio(str(mix if mix.exists() else next((HERE / "audio").glob("*"))))
''',
    "sound_design.py": '''"""SFX plan for {name}. Run: python sound_design.py  (writes mix.m4a)."""

import runpy
from pathlib import Path

from vectorframes.sound import Ambience, SoundDesign

HERE = Path(__file__).parent
video = runpy.run_path(str(HERE / "video.py"))
T, comp = video["T"], video["composition"]
voice = next((HERE / "audio").glob("*"))

design = SoundDesign(comp.duration, narration=voice, words=video["words"], ambience=Ambience(level=0.05))
# design.transition(cut_time)          whoosh peak on a cut
# design.build_up(T("reveal word"))    riser that ends on a reveal
# design.ladder([T("one"), T("two")], "pop")   rising rewards

if __name__ == "__main__":
    print(design.export(HERE / "mix.m4a"))
''',
}


def new_project(root: str | Path, name: str, *, request: str = "", language: str = "es") -> Path:
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name):
        raise ValueError("project name: lowercase letters, digits, '-' or '_'")
    d = Path(root) / name
    if d.exists():
        raise FileExistsError(d)
    (d / "audio").mkdir(parents=True)
    (d / "review").mkdir()
    for fn, tpl in TEMPLATES.items():
        (d / fn).write_text(tpl.format(name=name, request=request or "-", language=language), encoding="utf-8")
    return d


def narration_text(script_md: str) -> str:
    """Text under '## Narration' (whole file if there is no such section), without markdown/comments."""
    s = re.sub(r"<!--.*?-->", "", script_md, flags=re.DOTALL)
    m = re.search(r"^##\s*Narration\s*$(.*?)(?=^##\s|\Z)", s, flags=re.MULTILINE | re.DOTALL)
    body = m.group(1) if m else s
    body = re.sub(r"^#.*$", "", body, flags=re.MULTILINE)
    return re.sub(r"[*_>`]", "", body).strip()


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


def intake(audio: str | Path, script_md: str, out_dir: str | Path, *, backend: str = "auto") -> IntakeReport:
    """Check a delivered voice-over and produce word timings. Writes words.json, words.srt, intake.md."""
    from vectorframes.align import asr_words, save_words, to_srt, transcribe
    from vectorframes.audio import load_pcm, probe_duration
    from vectorframes.text import normalize

    audio, out = Path(audio), Path(out_dir)
    script = narration_text(script_md)
    import subprocess

    info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate,channels",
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
    words, method = transcribe(audio, script, backend=backend)
    if method.startswith("asr"):
        heard = _expand([normalize(w.text) for w in asr_words(audio, backend=backend)])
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
    from PIL import Image, ImageDraw

    from vectorframes.preview import frame_png

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    h = round(width * comp.height / comp.width)
    paths = []
    import io

    for si, (sc, (a, b)) in enumerate(zip(comp.scenes, comp.windows(), strict=True)):
        sheet = Image.new("RGB", (per_scene * (width + 8) + 8, h + 40), "#111111")
        d = ImageDraw.Draw(sheet)
        d.text((10, 8), f"scene {si + 1} · {sc.id} · {a:.2f}–{b:.2f} s", fill="#ffffff")
        for k in range(per_scene):
            t = a + (b - a) * (k + 0.5) / per_scene
            im = Image.open(io.BytesIO(frame_png(comp, t, scale=width / comp.width))).convert("RGB").resize((width, h))
            sheet.paste(im, (8 + k * (width + 8), 32))
        p = out / f"scene_{si + 1:02d}_{sc.id}.png"
        sheet.save(p)
        paths.append(p)
    return paths
