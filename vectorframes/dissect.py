"""Take a video apart without watching it: how alive its picture is, when it strikes, what its sound does then, and its frames in order. For a reference, for our own render, or for both.

    python -m vectorframes dissect reference.mp4 --sheet frames.jpg --fps 6
    python -m vectorframes dissect mine.mp4 --against reference.mp4
    python -m vectorframes dissect film.py                                     # before rendering: where nothing strikes

Cuts are only half of the story: where the camera whips or things fly in, no frame is a cut, and yet the picture strikes. So it measures strikes (bursts of change) and rests.
The voice is in the centre of the stereo, and what the two ears hear differently (`side`) is music and effects: that is how the effects of a narrated video can be timed. Needs ffmpeg and numpy.
It does not say whether the video is good, and it has not heard it.
"""

from __future__ import annotations

import io
import itertools
import math
import re
import subprocess
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

FPS = 30                                                                       # every video is measured at the same rate, or a 60 fps one would seem calmer
SR, HOP = 22050, 220


@dataclass
class Dissection:
    path: str
    duration: float
    alive: float = 0.0                                     # share of the frames that differ from the one before
    fast: float = 0.0                                      # share of them in which much changes
    rest: float = 0.0                                      # longest time without any change
    rest_at: float = 0.0
    strikes: list[float] = field(default_factory=list)     # seconds of the bursts of change
    cuts: list[float] = field(default_factory=list)        # those that take one single frame
    lufs: float | None = None
    spread: float | None = None                            # loudness range, LU
    peak: float | None = None                              # true peak, dBTP
    side: float | None = None                              # dB of what the two ears hear differently, against the centre
    heard: float | None = None                             # share of the strikes with an effect that swells there
    chance: float | None = None                            # the share that would have it by chance

    @property
    def every(self) -> float:
        return self.duration / max(1, len(self.strikes))

    def rows(self) -> list[tuple[str, str]]:
        pc = lambda v: "-" if v is None else f"{v:.0%}"
        db = lambda v, u: "-" if v is None else f"{v:.1f} {u}"
        return [("length", f"{self.duration:.1f} s"), ("frames that move", pc(self.alive)), ("frames with a lot of movement", pc(self.fast)), ("longest rest", f"{self.rest:.2f} s (at {self.rest_at:.1f})"),
                ("a strike every", f"{self.every:.2f} s ({len(self.strikes)})"), ("of them, clean cuts", str(len(self.cuts))), ("strikes that are heard", f"{pc(self.heard)} (by chance {pc(self.chance)})"),
                ("loudness", db(self.lufs, "LUFS")), ("loudness range", db(self.spread, "LU")), ("true peak", db(self.peak, "dBTP")), ("width of the sound", db(self.side, "dB"))]

    def report(self, other: Dissection | None = None) -> str:
        if other is None:
            lines = [self.path, *(f"  {k:<30} {v}" for k, v in self.rows())]
        else:
            lines = [f"  {'':<30} {Path(self.path).name[:24]:<26} {Path(other.path).name[:24]}", *(f"  {k:<30} {a:<26} {b}" for (k, a), (_, b) in zip(self.rows(), other.rows(), strict=True))]
        return "\n".join([*lines, "  strikes at " + " ".join(f"{t:.1f}" for t in self.strikes)])


def _ff(*args: str, name: str = "ffmpeg") -> subprocess.CompletedProcess:
    from vectorframes.tools import require

    return subprocess.run([require(name), *args], capture_output=True, check=False)


def _length(path: Path) -> float:
    return float(_ff("-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path), name="ffprobe").stdout.decode().strip() or 0)


def _picture(d: Dissection) -> None:
    import numpy as np

    raw = _ff("-v", "error", "-i", d.path, "-map", "0:v:0", "-vf", f"fps={FPS},scale=72:128:flags=area,format=gray", "-f", "rawvideo", "-").stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, 128, 72).astype(np.float32)
    if len(v) < 3:
        raise RuntimeError(f"{d.path} has no frames that can be read")
    c = np.abs(np.diff(v, axis=0)).mean((1, 2))
    d.alive, d.fast = float((c > 0.3).mean()), float((c > 5).mean())
    run = best = 0
    for i, still in enumerate(c < 0.3):
        run = run + 1 if still else 0
        if run > best:
            best, d.rest_at = run, (i + 1 - run) / FPS
    d.rest = best / FPS
    near = round(0.3 * FPS)
    for i in np.nonzero(c > 9)[0]:
        if c[i] == c[max(0, i - near):i + near + 1].max() and (not d.strikes or (i + 1) / FPS - d.strikes[-1] > 0.25):
            d.strikes.append(round(float(i + 1) / FPS, 2))
            if max(c[i - 1] if i else 0, c[i + 1] if i + 1 < len(c) else 0) < c[i] * 0.3:
                d.cuts.append(d.strikes[-1])


def _sound(d: Dissection) -> None:
    import numpy as np

    raw = _ff("-v", "error", "-i", d.path, "-map", "0:a:0", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-").stdout
    if not raw:
        return
    said = _ff("-hide_banner", "-nostats", "-i", d.path, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-").stderr.decode(errors="replace")
    summary = said[said.rfind("Summary:"):]                                    # before it there is one line for every moment
    got = lambda pat: float(m.group(1)) if (m := re.search(pat, summary)) else None
    d.lufs, d.spread, d.peak = got(r"I:\s+(-?[\d.]+) LUFS"), got(r"LRA:\s+([\d.]+) LU"), got(r"Peak:\s+(-?[\d.]+) dBFS")
    x = np.frombuffer(raw, np.float32).reshape(-1, 2)
    mid, side = x.mean(1), (x[:, 0] - x[:, 1]) / 2
    d.side = float(10 * np.log10((np.mean(side ** 2) + 1e-12) / (np.mean(mid ** 2) + 1e-12)))
    if d.side < -45 or not d.strikes:                                          # mono: nothing to separate
        return
    n = len(side) // HOP
    level = 10 * np.log10((side[:n * HOP].reshape(n, HOP) ** 2).mean(1) + 1e-9)
    level = np.convolve(level, np.ones(5) / 5, "same")
    wide = round(0.75 * SR / HOP)
    floor = np.array([np.percentile(level[max(0, i - wide):i + wide], 30) for i in range(n)])
    loud = np.convolve(level > floor + 6, np.ones(7), "same") > 0              # it swells within 30 ms
    at = [min(n - 1, int(t * SR / HOP)) for t in d.strikes]
    d.heard, d.chance = float(loud[at].mean()), float(loud.mean())


def straighten(path: str | Path, corners: str, *, tall: int = 540) -> Path:
    """The picture of a screen that somebody filmed, seen from the front: without this, the room that does not move counts as rest and the film inside seems slow.
    corners: eight numbers, "x,y" of the top left corner and then clockwise, in px of the video. The phone must not move much."""
    path = Path(path)
    try:
        p = [float(v) for v in corners.replace(" ", ",").split(",") if v]
    except ValueError:
        p = []
    if len(p) != 8:
        raise ValueError("--screen needs eight numbers: x,y of the four corners of the screen, from the top left one and clockwise (look at a frame first: --sheet)")
    if not path.is_file():
        raise FileNotFoundError(f"no video at {path}")
    wide, high = (math.dist(p[0:2], p[2:4]) + math.dist(p[6:8], p[4:6])) / 2, (math.dist(p[0:2], p[6:8]) + math.dist(p[2:4], p[4:6])) / 2
    shape = min((16 / 9, 9 / 16, 4 / 3, 1.0, 21 / 9), key=lambda r: abs(math.log(r * high / max(1, wide))))     # seen from the side a screen is narrower: the nearest usual one
    out = path.with_name(f"{path.stem}_screen.mp4")
    lens = f"perspective=x0={p[0]}:y0={p[1]}:x1={p[2]}:y1={p[3]}:x2={p[6]}:y2={p[7]}:x3={p[4]}:y3={p[5]}:sense=source,scale={round(tall * shape / 2) * 2}:{tall},setsar=1"
    r = _ff("-v", "error", "-y", "-i", str(path), "-map", "0:v:0", "-map", "0:a:0?", "-vf", lens, "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-c:a", "aac", str(out))
    if r.returncode:
        raise RuntimeError(f"ffmpeg could not straighten the screen: {r.stderr.decode(errors='replace').strip()[-300:]}")
    return out


def measure(path: str | Path) -> Dissection:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"no video at {path}")
    d = Dissection(str(path), _length(path))
    _picture(d)
    _sound(d)
    return d


HOLE, STILL = 1.5, 0.3                                                         # seconds without a strike, and without any change, that are too many for this kind of film


def plan(comp: Any) -> str:
    """The rhythm of a film of ours before it is rendered, in seconds and not in minutes: what strikes in each scene, where nothing does, and where the picture stops.
    It knows what the pieces say (`kinetic.hits`) and the cuts; a movement written with keyframes alone strikes without its knowing."""
    from vectorframes.kinetic import hits, strikes

    found, every, lines, todo, total = hits(comp), strikes(comp), [], [], 0
    for k, (sc, (a, b)) in enumerate(zip(comp.scenes, comp.windows(), strict=True)):
        marks = [a] if k else []
        for at in every:
            if a <= at < b and (not marks or at - marks[-1] > 0.25):
                marks.append(at)
        total += len(marks)
        edges = [a, *marks, b]
        for p, q in itertools.pairwise(edges):
            if q - p > HOLE:
                todo.append(f"{sc.id}: nothing strikes from {p - a:.2f} to {q - a:.2f} s of the scene ({p:.1f}-{q:.1f} of the film): something that enters, punch_in or flip, on a word")
        n, still, since = int((b - a) * 10), 0.0, 0.0
        was, run = None, 0.0
        for i in range(n):
            t = i / 10
            now = hash("".join(e.to_svg(t, "") for e in sc.elements))
            run = run + 0.1 if now == was else 0.0
            if run > still:
                still, since = run, t - run
            was = now
        if still > STILL:
            todo.append(f"{sc.id}: the picture is the same from {since:.1f} to {since + still:.1f} s of the scene: a `backdrop`, or `breathe()` on what stays")
        kinds = Counter(h.kind for h in found if a <= h.at < b)
        lines.append(f"  {sc.id:<14} {a:6.2f}-{b:<6.2f} {len(marks):>2} strikes   {', '.join(f'{v} {n}' for n, v in kinds.most_common()) or 'nothing is heard'}")
    if (slams := sum(h.kind == "slam" for h in found)) > max(3, comp.duration / 5):
        todo.append(f"{slams} slams: when everything is the largest blow, nothing is. Keep it for the words that turn the story")
    return "\n".join([f"{comp.duration:.1f} s, {len(comp.scenes)} scenes, a strike every {comp.duration / max(1, total):.2f} s (0.7 to 1.2 in a film that never rests)", *lines,
                      *(["To look at:", *(f"  - {x}" for x in todo)] if todo else ["No holes."]), "This counts what strikes. It does not say that it is well drawn: preview --count 32, and open it."])


def strikes_sheet(d: Dissection, out: str | Path, *, rows: int = 12, width: int = 170) -> list[Path]:
    """What each strike is made of: a row for each one, with the frame before it, the first four after it and the one in which it rests. The cheapest way to read how a reference arrives, flattens and settles."""
    from PIL import Image, ImageDraw

    after = (-2, 0, 1, 2, 4, 7)                                                # in frames of a thirtieth
    raw = _ff("-v", "error", "-i", d.path, "-map", "0:v:0", "-vf", f"fps={FPS},scale={width}:-2,format=rgb24", "-f", "rawvideo", "-").stdout
    asked = _ff("-v", "error", "-i", d.path, "-map", "0:v:0", "-vf", f"scale={width}:-2", "-frames:v", "1", "-f", "image2pipe", "-c:v", "bmp", "-").stdout
    w, h = Image.open(io.BytesIO(asked)).size
    size, n = w * h * 3, len(raw) // (w * h * 3)
    if not d.strikes:
        raise RuntimeError(f"{d.path} has no strikes: look at it with --sheet")
    out, pages, two = Path(out), [], 2                                         # two strikes side by side
    out.parent.mkdir(parents=True, exist_ok=True)
    for k in range(0, len(d.strikes), rows * two):
        part = d.strikes[k:k + rows * two]
        im = Image.new("RGB", (two * (len(after) * (w + 2) + 14), -(-len(part) // two) * (h + 16)), "#202020")
        pen = ImageDraw.Draw(im)
        for j, t in enumerate(part):
            x0, y = j % two * (len(after) * (w + 2) + 14), j // two * (h + 16)
            for c, q in enumerate(after):
                i = max(0, min(n - 1, round(t * FPS) + q))
                im.paste(Image.frombytes("RGB", (w, h), raw[i * size:(i + 1) * size]), (x0 + c * (w + 2), y + 14))
                pen.text((x0 + c * (w + 2) + 2, y + 1), f"{t:.2f} s" if q == 0 else f"{q:+d}", fill="#ffe14a" if q == 0 else "white")
        pages.append(out if len(d.strikes) <= rows * two else out.with_name(f"{out.stem}_{k // (rows * two) + 1}{out.suffix}"))
        im.save(pages[-1])
    return pages


def sheet(path: str | Path, out: str | Path, *, fps: float = 2.0, start: float = 0.0, end: float | None = None, columns: int = 12, width: int = 150) -> list[Path]:
    """The frames in order, 48 in each image, with their second. At 6 per second one can read how a thing arrives; at 30, how it brakes."""
    from PIL import Image, ImageDraw

    out, end = Path(out), min(end or 1e9, _length(Path(path)))
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = _ff("-v", "error", "-ss", f"{start:.3f}", "-t", f"{max(0.01, end - start):.3f}", "-i", str(path), "-map", "0:v:0", "-vf", f"fps={fps}:round=up,scale={width}:-2", "-f", "image2pipe", "-c:v", "bmp", "-").stdout
    frames, at = [], 0
    while at + 6 <= len(raw):
        size = int.from_bytes(raw[at + 2:at + 6], "little")
        frames.append(Image.open(io.BytesIO(raw[at:at + size])).convert("RGB"))
        at += size
    if not frames:
        raise RuntimeError(f"no frames could be read from {path} between {start:g} and {end:g} s")
    pages, per, h = [], columns * 4, frames[0].height
    for k in range(0, len(frames), per):
        part = frames[k:k + per]
        im = Image.new("RGB", (columns * (width + 4), -(-len(part) // columns) * (h + 16)), "#202020")
        d = ImageDraw.Draw(im)
        for j, f in enumerate(part):
            x, y = j % columns * (width + 4), j // columns * (h + 16)
            im.paste(f, (x, y + 14))
            d.text((x + 2, y + 1), f"{start + (k + j) / fps:.2f}", fill="white")
        pages.append(out if len(frames) <= per else out.with_name(f"{out.stem}_{k // per + 1}{out.suffix}"))
        im.save(pages[-1])
    return pages
