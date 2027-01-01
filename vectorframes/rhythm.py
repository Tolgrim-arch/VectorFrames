"""How tightly are the picture and the sound of a video tied? Measured from any MP4: a reference to learn from, or our own render.

    python -m vectorframes rhythm video.mp4 [--sheet beats.png]

It finds the tempo, whether the length is a whole number of beats (a loop), how far each sound is from the grid of sixteenths, and how many of the
sudden changes of the picture have a sound in the same frame, next to what chance would give. It does not say whether the music is good. Needs numpy.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

SR, HOP, WIN = 22050, 110, 1024                            # a reading each 5 ms


@dataclass
class Rhythm:
    path: str
    duration: float
    fps: float
    bpm: float
    beats: float                                           # how many fit in the video
    offset: float                                          # seconds from the start to the first beat
    sounds: int
    error_ms: float                                        # median distance of a sound to the nearest sixteenth
    on_grid: float                                         # share of the sounds within 25 ms of it
    changes: int                                           # sudden changes of the picture
    together: float                                        # share of them with a sound within a frame and a half
    chance: float                                          # the share that sounds placed at random would give
    seam: float                                            # difference between the last and the first frame, in ordinary steps
    hit: float                                             # the same for what changes on its beats

    @property
    def closes(self) -> bool:
        """What hits on every beat may hit on beat 0 too."""
        return self.seam < max(4, 1.5 * self.hit)

    @property
    def loops(self) -> bool:
        return abs(self.beats - round(self.beats)) < 0.04 and self.closes

    def report(self) -> str:
        whole = abs(self.beats - round(self.beats)) < 0.04
        lines = [f"{self.path}: {self.duration:.2f} s, {self.fps:g} fps",
                 f"tempo      {self.bpm:.2f} bpm, {self.beats:.2f} beats" + (f" ({round(self.beats) / 4:g} bars of 4: the music can loop)" if whole else " (not a whole number: the music cannot loop)"),
                 f"on the grid {self.on_grid:.0%} of {self.sounds} sounds within 25 ms of a sixteenth; median {self.error_ms:.1f} ms",
                 f"together   {self.together:.0%} of the {self.changes} strongest changes of the picture have a sound in the same frame (chance would give {self.chance:.0%})",
                 f"picture    {'closes on itself' if self.closes else 'jumps when it begins again'}: the last step is {self.seam:.1f} times an ordinary one (on its beats, {self.hit:.1f})"]
        if self.changes and self.together < min(0.95, self.chance + 0.12):
            lines.append("note: picture and sound are hardly tied, or the picture moves without pause and has no hits to measure: look at --sheet")
        return "\n".join(lines)


def _pcm(path: Path):
    import numpy as np

    from vectorframes.tools import require

    raw = subprocess.run([require("ffmpeg"), "-v", "error", "-i", str(path), "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=False).stdout
    if not raw:
        raise RuntimeError(f"{path} has no sound that can be read")
    return np.frombuffer(raw, np.float32)


def _frames(path: Path):
    """Small frames (90x160) of the video and its frame rate."""
    import numpy as np

    from vectorframes.tools import require

    said = subprocess.run([require("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True).stdout
    a, _, b = said.strip().split(",")[0].partition("/")
    raw = subprocess.run([require("ffmpeg"), "-v", "error", "-i", str(path), "-map", "0:v:0", "-vf", "scale=90:160:flags=area", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype(np.float32), float(a) / float(b or 1)


def _attacks(x):
    """Strength of what begins to sound, each 5 ms, and the seconds of each attack."""
    import numpy as np

    p = np.pad(x, (WIN // 2, WIN))
    n = len(x) // HOP
    window, out, last = np.hanning(WIN), np.zeros(n), None
    for i in range(0, n, 512):
        k = np.arange(i, min(n, i + 512))
        s = np.log1p(200 * np.abs(np.fft.rfft(p[k[:, None] * HOP + np.arange(WIN)] * window, axis=1)))
        q = np.concatenate([last if last is not None else s[:1], s])
        out[k] = np.maximum(0, np.diff(q, axis=0)).mean(1)
        last = s[-1:]
    smooth = np.convolve(out, [0.25, 0.5, 0.25], "same")
    floor = np.median(smooth) * 2 + 0.01
    at = [i for i in range(4, n - 4) if smooth[i] == smooth[i - 4:i + 5].max() and smooth[i] > floor]
    return out, np.array(at, float) * HOP / SR


def _tempo(o, duration: float) -> float:
    import numpy as np

    t = np.arange(len(o)) * HOP / SR
    o = o - o.mean()

    def score(bpm):
        f = bpm / 60
        return sum(abs((o * np.exp(-2j * np.pi * f * h * t)).sum()) for h in (1, 2, 4))

    grid = np.arange(72, 180, min(0.5, 12 / duration))
    best = grid[int(np.argmax([score(b) for b in grid]))]
    fine = np.arange(best - 0.8, best + 0.8, 0.02)
    best = float(fine[int(np.argmax([score(b) for b in fine]))])
    whole = round(best * duration / 60) * 60 / duration      # a loop is likelier than a tempo a hair away from it
    return whole if abs(whole - best) < 0.12 else best


def measure(path: str | Path) -> Rhythm:
    import numpy as np

    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"{path} not found")
    x, (v, fps) = _pcm(path), _frames(path)
    duration = len(v) / fps
    o, at = _attacks(x)
    bpm = _tempo(o, duration)
    six = 15 / bpm
    best = (1e9, 0.0, np.zeros(1))
    for off in np.arange(0, six, 0.001):
        e = np.abs(((at - off) / six + 0.5) % 1 - 0.5) * six
        if len(e) and (m := np.minimum(e, 0.03).mean()) < best[0]:                 # a few stray sounds must not move the grid of all the others
            best = (m, off, e)
    off = best[1] - six if best[1] > six / 2 else best[1]
    d = np.abs(np.diff(v, axis=0)).mean((1, 2))
    jump = np.maximum(0, np.diff(d, prepend=d[0]))
    hits = (np.nonzero(jump > max(np.percentile(jump, 93), 0.4))[0] + 1) / fps
    near = [np.abs(at - h).min() < 1.5 / fps for h in hits] if len(at) else []
    cover = np.zeros(int(duration * 1000))
    for a in at:
        cover[max(0, int((a - 1.5 / fps) * 1000)):int((a + 1.5 / fps) * 1000)] = 1
    usual = max(np.median(d), 0.3)
    steps = [round((off + k * 60 / bpm) * fps) for k in range(1, int(bpm * duration / 60))]
    hit = float(np.median([d[max(0, k - 1):k + 1].max() for k in steps if k < len(d)] or [0]) / usual)
    seam = float(np.abs(v[0] - v[-1]).mean() / usual)
    return Rhythm(str(path), duration, fps, bpm, bpm * duration / 60, float(off), len(at), float(np.median(best[2]) * 1000), float((best[2] < 0.025).mean()), len(hits),
                  float(np.mean(near)) if near else 0.0, float(cover.mean()), seam, hit)


def sheet(path: str | Path, out: str | Path, r: Rhythm, *, per_beat: int = 1, columns: int = 8, width: int = 230) -> Path:
    """One frame just after each beat, in rows of two bars: the way to read what a reference does on its music."""
    from PIL import Image, ImageDraw

    from vectorframes.tools import require

    n = int(r.beats * per_beat)
    h = 0
    frames = []
    for i in range(n):
        t = max(0, r.offset) + (i / per_beat + 0.2 / per_beat) * 60 / r.bpm
        raw = subprocess.run([require("ffmpeg"), "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-map", "0:v:0", "-frames:v", "1", "-vf", f"scale={width}:-2", "-f", "image2pipe", "-c:v", "png", "-"],
                             capture_output=True, check=True).stdout
        if raw:
            import io

            im = Image.open(io.BytesIO(raw)).convert("RGB")
            h = im.height
            frames.append((i / per_beat, im))
    pages, out = [], Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    per = columns * 4
    for k in range(0, len(frames), per):
        part = frames[k:k + per]
        im = Image.new("RGB", (columns * (width + 4), -(-len(part) // columns) * (h + 18)), "#808080")
        d = ImageDraw.Draw(im)
        for j, (b, f) in enumerate(part):
            x, y = j % columns * (width + 4), j // columns * (h + 18)
            im.paste(f, (x, y + 16))
            d.text((x + 3, y + 2), f"bar {int(b // 4) + 1} beat {b % 4 + 1:g}", fill="#000000")
        pages.append(out if len(frames) <= per else out.with_stem(f"{out.stem}_{k // per + 1}"))
        im.save(pages[-1])
    return pages[0] if len(pages) == 1 else out.with_stem(f"{out.stem}_1")


@dataclass
class Beats:
    """What a song gives to who cuts on it."""

    path: str
    duration: float
    bpm: float
    beats: list[float]
    accents: list[tuple[float, float, str]]                # second, strength from 0 to 1, "low" (a drum, a bass), "high" (a snare, a voice, a consonant) or "both"
    levels: list[tuple[float, float]]                      # second in which a passage begins, and its loudness in dB under the loudest

    def report(self) -> str:
        line = lambda name, xs: f"{name:<10} " + " ".join(xs)
        return "\n".join([f"{self.path}: {self.duration:.2f} s, {self.bpm:.2f} bpm (a beat every {60 / self.bpm:.3f} s)", line("beats", [f"{t:.2f}" for t in self.beats]),
                          line("accents", [f"{t:.2f}{'_' if k == 'low' else '^' if k == 'high' else '#'}{s * 9:.0f}" for t, s, k in self.accents]) + "   (second, _ low ^ high # both, strength 1-9)",
                          line("passages", [f"{t:.1f}s {v:+.0f}dB" for t, v in self.levels]), "cut on a # of 6 or more; a syllable on a ^; a jump of the word (beats=) on a _. These are figures: nobody has heard it."])


def beats(path: str | Path) -> Beats:
    """Tempo, beats, strongest attacks and passages of any song or video."""
    import numpy as np

    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"{path} not found")
    x = _pcm(path)
    duration = len(x) / SR
    o, _ = _attacks(x)
    bpm = _tempo(o, duration)
    gap, t = 60 / bpm, np.arange(len(o)) * HOP / SR
    off = max(np.arange(0, gap, 0.004), key=lambda a: np.interp(np.arange(a, duration, gap), t, np.convolve(o, np.ones(5) / 5, "same")).sum())
    freq = np.fft.rfftfreq(WIN, 1 / SR)
    spec = np.abs(np.fft.rfft(np.pad(x, (WIN // 2, WIN))[np.arange(0, len(o), 2)[:, None] * HOP + np.arange(WIN)] * np.hanning(WIN), axis=1))
    rises = {}
    for name, band in (("low", freq < 150), ("high", freq > 1500)):
        r = np.maximum(0, np.diff(np.log1p(50 * spec[:, band]), axis=0, prepend=0)).mean(1)
        wide = np.ones(51) / 51                                                # half a second: an accent stands out from what is around it
        r = r - np.convolve(r, wide, "same")
        rises[name] = r / (r.std() + 1e-9)
    both, step, near = np.maximum(rises["low"], rises["high"]), 2 * HOP / SR, 12
    most = np.percentile(both, 99.8)
    found = []
    for i in range(len(both)):
        a, b = max(0, i - near), i + near + 1
        if both[i] == both[a:b].max() and both[i] > 2:
            low, high = rises["low"][max(0, i - 3):i + 4].max(), rises["high"][max(0, i - 3):i + 4].max()
            found.append((round(float(i * step), 2), float(min(1.0, both[i] / most)), "both" if min(low, high) > 0.6 * max(low, high) else "low" if low > high else "high"))
    n = max(1, int(SR * gap * 4))
    loud = [10 * np.log10(float((x[i:i + n] ** 2).mean()) + 1e-9) for i in range(0, len(x), n)]
    levels: list[tuple[float, float]] = []
    for i, v in enumerate(v - max(loud) for v in loud):
        if not levels or abs(v - levels[-1][1]) > 2.5:
            levels.append((round(i * n / SR, 2), float(v)))
    return Beats(str(path), duration, bpm, [round(float(b), 2) for b in np.arange(off, duration, gap)], found, levels)


__all__ = ["Beats", "Rhythm", "beats", "measure", "sheet"]
