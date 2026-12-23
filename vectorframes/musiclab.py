"""Ears for whoever cannot hear: the figures of a piece of music and a picture of it. Needs numpy (and Pillow for the picture).

It finds what is objectively wrong or worth a second look (level, balance on a phone, mono, repetition, notes a semitone apart).
It cannot say that something is beautiful, and it does not try.
"""

from __future__ import annotations

import itertools
import math
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from vectorframes.music import Note, Score, loudness

SR = 48000
BANDS = ((20, 60), (60, 150), (150, 400), (400, 1000), (1000, 3000), (3000, 7000), (7000, 16000))
COLOURS = {"pad": "#5b6ee1", "strings": "#76428a", "epiano": "#37946e", "marimba": "#d9a066", "bell": "#fbf236", "pluck": "#99e550", "bass": "#d95763",
           "bass_pluck": "#ac3232", "chip": "#5fcde4", "chip_soft": "#639bff", "whistle": "#ffffff"}


@dataclass
class Report:
    seconds: float
    lufs: float
    peak_db: float
    crest_db: float                        # peak over average: low means flattened
    bands_db: list[float]                  # each band against the whole
    phone_loss_db: float                   # what a speaker that starts at 200 Hz takes away
    mono_loss_db: float
    silent_seconds: float
    change: float                          # 0: every two-second block sounds like the others; 1: none does
    gaps: list[tuple[float, float]] = field(default_factory=list)   # stretches where it goes silent
    clashes: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def text(self) -> str:
        bands = "  ".join(f"{a if a < 1000 else f'{a // 1000}k'}-{b if b < 1000 else f'{b // 1000}k'} {v:.0f}" for (a, b), v in zip(BANDS, self.bands_db, strict=True))
        rows = [f"length {self.seconds:.1f} s, {self.lufs:.1f} LUFS, peak {self.peak_db:.1f} dB, crest {self.crest_db:.1f} dB",
                f"bands (dB against the whole): {bands}",
                f"on a phone speaker it loses {self.phone_loss_db:.1f} dB; in mono {self.mono_loss_db:.1f} dB; silent {self.silent_seconds:.1f} s; variety {self.change:.2f}"]
        rows += [f"- {n}" for n in (*self.clashes, *self.notes)] or ["- nothing measurable to point out"]
        return "\n".join(rows)


def read(path: str | Path):
    """(n, 2) floats of any audio file."""
    import numpy as np

    from vectorframes.sound import _ffmpeg

    if not Path(path).is_file():
        raise ValueError(f"no audio at {path}")
    raw = subprocess.run([_ffmpeg(), "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<f4").reshape(-1, 2).astype(float)


def clashes(notes: list[Note], limit: int = 6) -> list[str]:
    """Long notes of different instruments that sound at once a semitone apart: the roughest sound there is."""
    tuned = sorted((n for n in notes if n.midi and n.inst not in ("marimba", "pluck")), key=lambda n: n.t)
    found = []
    for i, a in enumerate(tuned):
        for b in itertools.takewhile(lambda b, a=a: b.t < a.t + a.dur - 0.2, tuned[i + 1:]):
            gap = abs(a.midi - b.midi)
            if a.inst != b.inst and gap == 1 and min(a.t + a.dur, b.t + b.dur) - b.t > 0.25:
                found.append(f"at {b.t:.1f} s {a.inst} and {b.inst} hold notes a semitone apart ({a.midi}, {b.midi}): change the melody note or the chord")
    found = list(dict.fromkeys(found))                           # the two sides of a pad are one note
    return found[:limit] + ([f"and {len(found) - limit} more clashes"] if len(found) > limit else [])


def gaps(x, shortest: float = 0.25) -> list[tuple[float, float]]:
    """(from, to) of every stretch 30 dB under the usual level: a hole that a listener hears. The last fade does not count."""
    import numpy as np

    block = SR // 20
    level = np.sqrt(np.array([(x[i:i + block] ** 2).mean() for i in range(0, len(x) - block + 1, block)]))
    quiet = level < max(np.median(level) * 10 ** (-30 / 20), 10 ** (-55 / 20))
    out, start = [], None
    for i, q in enumerate([*quiet, False]):
        if q and start is None:
            start = i
        elif not q and start is not None:
            a, b = start * block / SR, i * block / SR
            if b - a >= shortest - 1e-9 and a < len(x) / SR - 0.5:
                out.append((round(a, 2), round(b, 2)))
            start = None
    return out


def analyze(audio, notes: list[Note] | None = None) -> Report:
    """`audio`: a path, a (L, R) pair of lists or an (n, 2) array."""
    import numpy as np

    if isinstance(audio, str | Path):
        x = read(audio)
    else:
        x = np.asarray(audio, float)
        x = x.T if x.shape[0] == 2 and x.ndim == 2 else x
    if len(x) < SR:
        raise ValueError("less than a second of audio: nothing to measure")
    mid = x.mean(1)
    power = np.abs(np.fft.rfft(mid)) ** 2
    f = np.fft.rfftfreq(len(mid), 1 / SR)
    total = power.sum() + 1e-12
    bands = [10 * math.log10(power[(f >= a) & (f < b)].sum() / total + 1e-9) for a, b in BANDS]
    phone = -10 * math.log10((power / (1 + (200 / np.maximum(f, 1)) ** 4)).sum() / total + 1e-9)
    stereo = (x**2).mean()
    mono = 10 * math.log10(stereo / ((mid**2).mean() + 1e-12) + 1e-12)
    peak = float(np.abs(x).max())
    block = SR // 10
    level = np.sqrt(np.array([(x[i:i + block] ** 2).mean() for i in range(0, len(x) - block + 1, block)]))
    silent = float((level < 10 ** (-55 / 20)).sum()) * 0.1
    heard = x[np.abs(x).max(1) > 10 ** (-55 / 20)]
    rms = math.sqrt((heard**2).mean()) if len(heard) else 1e-9
    # variety: how different the colour of each two-second block is from its most similar neighbour
    size, shapes = SR * 2, []
    edges = np.geomspace(60, 12000, 33)
    for i in range(0, len(mid) - size + 1, size):
        p = np.abs(np.fft.rfft(mid[i:i + size])) ** 2
        g = np.fft.rfftfreq(size, 1 / SR)
        v = np.sqrt(np.array([p[(g >= a) & (g < b)].sum() for a, b in itertools.pairwise(edges)]))
        if v.sum() > 1e-3:
            shapes.append(v / np.linalg.norm(v))
    change = float(np.mean([1 - max(float(a @ b) for j, b in enumerate(shapes) if j != i) for i, a in enumerate(shapes)]) * 4) if len(shapes) > 2 else 0.0
    r = Report(len(x) / SR, loudness(x[:, 0].tolist(), x[:, 1].tolist()), 20 * math.log10(peak + 1e-9), 20 * math.log10(peak / rms + 1e-9), bands, phone, mono,
               silent, min(change, 1.0), gaps(x), clashes(notes) if notes else [])
    r.notes += [f"silence from {a:.2f} to {b:.2f} s: the sound must not stop" for a, b in r.gaps]
    if r.peak_db > -0.2:
        r.notes.append("it reaches full scale: lower it, the upload will distort it")
    if r.crest_db < 8:
        r.notes.append("the peaks are flattened: the hits will not feel like hits")
    if r.phone_loss_db > 4.5:
        r.notes.append("much of it is under 200 Hz, where a phone plays nothing: less bass, or a brighter bass instrument")
    if max(r.bands_db[4:]) < -24:
        r.notes.append("almost nothing above 1 kHz: it will sound muffled; add hats, an arpeggio or a brighter instrument")
    if r.bands_db[5] > -6:
        r.notes.append("very bright around 3 to 7 kHz: it tires, and it covers consonants")
    if r.mono_loss_db > 3:
        r.notes.append("the two sides cancel each other: on a phone (mono) part of it disappears")
    if r.seconds > 20 and r.change < 0.04:
        r.notes.append("it sounds the same from start to end: change intensity where the story changes")
    return r


def sheet(audio, out: str | Path, *, notes: list[Note] | None = None, parts=None, bpm: float = 0) -> Path:
    """One picture to look at the music: spectrum over time, the written notes, and the level."""
    import numpy as np
    from PIL import Image, ImageDraw

    x = read(audio) if isinstance(audio, str | Path) else np.asarray(audio, float)
    x = x.T if x.shape[0] == 2 else x
    mid, seconds = x.mean(1), len(x) / SR
    w, hs, hr, hl = 1400, 320, 300, 90
    im = Image.new("RGB", (w, hs + hr + hl), "#10101a")
    d = ImageDraw.Draw(im)
    size = 4096
    window = np.hanning(size)
    padded = np.pad(mid, (size // 2, size))
    rows = np.geomspace(40, 16000, hs)[::-1]
    index = np.clip((rows * size / SR).astype(int), 1, size // 2)
    cols = np.stack([np.abs(np.fft.rfft(padded[int(i * len(mid) / w):][:size] * window))[index] for i in range(w)], 1)
    db = np.clip((20 * np.log10(cols / (cols.max() + 1e-9) + 1e-9) + 70) / 70, 0, 1)
    rgb = np.stack([np.clip(db * 2.2 - 0.4, 0, 1), np.clip(db * 1.8 - 0.8, 0, 1), np.clip(np.sin(db * math.pi) * 0.8 + db * 0.2, 0, 1)], 2)
    im.paste(Image.fromarray((rgb * 255).astype(np.uint8)), (0, 0))
    X = lambda t: t / seconds * w
    tuned = [n for n in notes or [] if n.midi]
    if tuned:
        low, high = min(n.midi for n in tuned) - 1, max(n.midi for n in tuned) + 1
        for n in tuned:
            y = hs + hr - (n.midi - low) / (high - low) * (hr - 8) - 4
            d.rectangle([X(n.t), y - 2, max(X(n.t) + 1, X(n.t + n.dur) - 1), y + 1], fill=COLOURS.get(n.inst, "#cccccc"))
        for i, name in enumerate(sorted({n.inst for n in tuned})):
            d.text((6 + i * 90, hs + 4), name, fill=COLOURS.get(name, "#cccccc"))
    for n in notes or []:
        if not n.midi:
            y = hs + hr - 6 - ("kick", "snare", "clap", "snap", "hat", "open_hat", "shaker", "tick", "crash", "riser").index(n.inst) * 4
            d.rectangle([X(n.t), y, X(n.t) + 1, y + 2], fill="#888888")
    block = max(1, len(x) // w)
    level = np.array([np.abs(x[i * block:(i + 1) * block]).max() if i * block < len(x) else 0 for i in range(w)])
    for i, v in enumerate(level):
        d.line([i, hs + hr + hl / 2 - v * hl / 2, i, hs + hr + hl / 2 + v * hl / 2], fill="#8ff0c0")
    for p in parts or []:
        d.line([X(p.start), 0, X(p.start), im.height], fill="#ffffff")
        d.text((X(p.start) + 3, hs - 14), f"{p.start:.1f}s  {p.intensity}", fill="#ffffff")
    for hz_ in (100, 1000, 10000):
        y = int(np.argmin(np.abs(rows - hz_)))
        d.text((w - 46, y - 6), f"{hz_} Hz", fill="#ffffff")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


def report(audio: str | Path, out: str | Path, *, score: Score | None = None, duration: float = 0.0) -> str:
    """What is printed after every mix: the figures of the finished sound, the holes in the music, and the picture to open."""
    mixed = analyze(audio)
    lines = [mixed.text()]
    if score:
        stem, _ = of_score(score, duration or mixed.seconds)
        lines += [f"music alone: {n}" for n in (*stem.clashes, *stem.notes) if "phone" not in n]
    sheet(audio, out, notes=score.notes(duration or mixed.seconds) if score else None, parts=score.parts(duration or mixed.seconds) if score else None)
    lines.append(f"{out}: OPEN IT before going on. No black columns (silences), and the changes of the music where the story turns.")
    return "\n".join(lines)


def of_score(score: Score, duration: float, out: str | Path | None = None) -> tuple[Report, tuple]:
    """Render a score, measure it and (with `out`) draw it."""
    audio = score.render(duration)
    notes = score.notes(duration)
    report = analyze(audio, notes)
    if out:
        sheet(audio, out, notes=notes, parts=score.parts(duration))
    return report, audio


__all__ = ["BANDS", "Report", "analyze", "clashes", "gaps", "of_score", "read", "report", "sheet"]
