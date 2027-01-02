"""The sound of movement, made here from the movement itself: as long as it, as wide as the screen, from the side where it happens. It needs numpy, like the music.

    score(design, composition)                         # every Hit of the kinetic pieces, on its frame
    design.track(1.2, whoosh(0.5, toward=-1), gain=0.6)  # one alone

What a reference of this kind does (measured: docs/research/KINETIC.md): the voice is in the centre and alone there; whooshes are wide and low, clicks are short and dry, and nothing sounds without something that moves.
"""

from __future__ import annotations

import math
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

from vectorframes.celebration_sound import _sides, _to
from vectorframes.composition import Composition
from vectorframes.kinetic import Hit, hits
from vectorframes.sound import SoundDesign, Track
from vectorframes.tools import require
from vectorframes.weather_sound import SR, Stereo, _edges, _noise, _np


def _air(dur: float, peak: float, lo: float, hi: float, toward: float, seed: int, body: float) -> Stereo:
    """Air that something displaces: its tone rises to the instant `peak` (0-1 of dur), where it is fastest, and falls. Each ear hears its own."""
    np = _np()
    n = int(dur * SR)
    u = np.arange(n) / n
    speed = np.where(u < peak, (u / peak) ** 2.2, ((1 - u) / (1 - peak)) ** 1.9)
    out = []
    for side in range(2):
        x = np.zeros(n)
        for j in range(7):                                                     # seven bands that take turns: a filter that opens and closes
            hz = lo * (hi / lo) ** (j / 6)
            x += _noise(n, [(hz / 3, -46), (hz / 1.5, -8), (hz, 0), (hz * 1.5, -8), (hz * 3, -46)], seed * 100 + j * 2 + side) * np.exp(-((speed * 6 - j) / 1.25) ** 2) * (1 - 0.07 * j)
        low = _noise(n, [(40, -14), (90, 0), (190, -6), (420, -40)], seed * 100 + 50 + side) * speed ** 1.4
        place = 0.5 + 0.5 * np.clip((u - peak) * 4, -1, 1) * toward * (1 if side else -1)      # it passes from one ear to the other
        out.append((x * speed + body * low) * (0.35 + 0.65 * place if toward else 0.75))
    return _edges((out[0], out[1]), 0.01, 0.03)


def whoosh(dur: float = 0.6, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """Something as large as the screen passes. Its strongest instant is at 42 %."""
    return _to(_air(max(0.35, dur), 0.42, 160, 5200, toward, seed, 0.9), 0.5)


def rush(dur: float = 0.6, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """The camera goes in: it grows, and cuts itself short."""
    return _to(_air(max(0.4, dur), 0.66, 120, 7500, toward, seed, 1.1), 0.52)


def _struck(n: int, f0: float, f1: float, fall: float, ring: float) -> Any:
    np = _np()
    t = np.arange(n) / SR
    hz = f1 + (f0 - f1) * np.exp(-t * fall)
    x = np.sin(2 * np.pi * np.cumsum(hz) / SR) * np.exp(-t * ring)
    return np.tanh(2.4 * x) / math.tanh(2.4)                                   # with harmonics: a phone has no lows


def _mono(x: Any, width: float, seed: int, fade: float = 0.03) -> Stereo:
    """The same in both ears, and a little air that is not."""
    np = _np()
    n = len(x)
    out = [x + width * _noise(n, [(300, -30), (1800, 0), (6000, -3), (14000, -18)], seed * 10 + s) * np.exp(-np.arange(n) / SR * 38) for s in range(2)]
    return _edges((out[0], out[1]), 0.0006, fade)


def thump(dur: float = 0.0, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """Something with weight touches the ground."""
    return _to(_mono(_struck(int(0.3 * SR), 210 + 14 * (seed % 4), 62, 42, 15), 0.16, seed), 0.55)


def slam(dur: float = 0.0, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """The blow of the most important word: depth, a crack and the room that answers."""
    np = _np()
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    low, out = _struck(n, 240, 44, 26, 4.6), []
    for s in range(2):
        crack = _noise(n, [(200, -14), (1200, 0), (5000, -3), (13000, -14)], seed * 10 + s) * np.exp(-t * 55)
        room = _noise(n, [(90, -6), (350, 0), (1600, -10), (6000, -30)], seed * 10 + 5 + s) * np.exp(-t * 5.5) * np.minimum(1, t * 60)
        out.append(low + 0.5 * crack + 0.13 * room)
    return _edges(_to((out[0], out[1]), 0.62), 0.0006, 0.3)


def tick(dur: float = 0.0, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """A small piece clicks into its place."""
    np = _np()
    n = int(0.045 * SR)
    t, f = np.arange(n) / SR, 1900 * 2 ** ((seed * 5 % 7 - 3) / 24)
    return _to(_mono(0.55 * np.sin(2 * np.pi * f * t) * np.exp(-t * 190) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 330), 0.35, seed, 0.01), 0.3)


def clack(dur: float = 0.0, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """Many tiles that turn together: a hand of dominoes."""
    np = _np()
    n = int(0.34 * SR)
    out, rng = [np.zeros(n), np.zeros(n)], np.random.default_rng(seed)
    for k in range(16):
        a, b = tick(seed=seed * 20 + k)
        i, g, (l, r) = int((0.17 * (k / 16) ** 0.8 + rng.uniform(0, 0.01)) * SR), rng.uniform(0.45, 1), _sides(rng.uniform(-1, 1))
        out[0][i:i + len(a)] += a * g * l
        out[1][i:i + len(b)] += b * g * r
    wood = _struck(n, 420, 190, 50, 30) * 0.22
    return _to((out[0] + wood, out[1] + wood), 0.42)


def pop(dur: float = 0.0, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """Something round fills with air. Each one a step above the last, in a scale that always agrees."""
    np = _np()
    n = int(0.13 * SR)
    t, f = np.arange(n) / SR, 330 * 2 ** ((0, 2, 4, 7, 9, 12, 14, 16)[seed % 8] / 12)
    hz = f * (1 + 0.9 * (1 - np.exp(-t * 45)))
    return _to(_mono(np.sin(2 * np.pi * np.cumsum(hz) / SR) * np.exp(-t * 30) * np.minimum(1, t * 900), 0.05, seed), 0.36)


def roll(dur: float = 1.0, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """The wheel of a counter: as many clicks as digits pass, each time further apart."""
    np = _np()
    n = int((dur + 0.1) * SR)
    out, k = [np.zeros(n), np.zeros(n)], 0
    total = max(8, int(dur * 24))
    for k in range(total):
        at = dur * (k / total) ** 1.9
        a, b = tick(seed=seed * 50 + k)
        i, g = int(at * SR), 0.45 + 0.55 * k / total
        m = min(len(a), n - i)
        out[0][i:i + m] += a[:m] * g
        out[1][i:i + m] += b[:m] * g
    return _to((out[0], out[1]), 0.34)


def glass(dur: float = 0.0, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """A point of light: a discovery, something that is right."""
    np = _np()
    n = int(0.9 * SR)
    t, out = np.arange(n) / SR, []
    for s in range(2):
        out.append(sum(np.sin(2 * np.pi * f * (1 + 0.0012 * s) * t + s) * np.exp(-t * d) * g for f, d, g in ((1318.5, 6, 1), (1976, 8, 0.6), (2637, 11, 0.45), (5274, 20, 0.16))))
    return _edges(_to((out[0], out[1]), 0.24), 0.002, 0.2)


def boing(dur: float = 0.0, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """Something of rubber springs up: a tone that climbs and trembles."""
    np = _np()
    n = int(0.42 * SR)
    t, f = np.arange(n) / SR, 150 * 2 ** ((0, 4, 7, 2, 9, 5)[seed % 6] / 12)
    hz = f * (1 + 1.1 * (1 - np.exp(-t * 7))) * (1 + 0.16 * np.exp(-t * 6) * np.sin(2 * np.pi * 21 * t))
    phase = 2 * np.pi * np.cumsum(hz) / SR
    return _to(_mono((np.sin(phase) + 0.35 * np.sin(2 * phase) + 0.18 * np.sin(3 * phase)) * np.exp(-t * 9) * np.minimum(1, t * 400), 0.04, seed), 0.34)


def key(dur: float = 0.0, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """One key of a keyboard: the finger, and the bottom a moment later."""
    np = _np()
    n, rng = int(0.07 * SR), np.random.default_rng(seed)
    t = np.arange(n) / SR
    down = lambda at, f, g: np.where(t >= at, np.exp(-np.maximum(0, t - at) * 330) * (0.6 * rng.standard_normal(n) + np.sin(2 * np.pi * f * t)) * g, 0)
    return _to(_mono(down(0.0, 2300 + 160 * (seed % 5), 0.5) + down(0.016, 520 + 40 * (seed % 7), 1.0), 0.3, seed, 0.01), 0.3)


def data(dur: float = 0.5, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """Small squares that find their place: many very short tones, denser at the start, each one in its side."""
    np = _np()
    dur = dur or 0.5
    n, rng = int((dur + 0.1) * SR), np.random.default_rng(seed)
    out = [np.zeros(n), np.zeros(n)]
    for _ in range(int(20 + 70 * dur)):
        m = int(rng.uniform(0.006, 0.02) * SR)
        i, t = int(dur * rng.random() ** 1.5 * SR), np.arange(m) / SR
        f, (l, r) = 620 * 2 ** (rng.choice((0, 3, 5, 7, 10, 12, 15, 19, 22)) / 12), _sides(rng.uniform(-1, 1))
        grain = np.sign(np.sin(2 * np.pi * f * t)) * np.sin(np.pi * np.arange(m) / m) * rng.uniform(0.3, 1)
        out[0][i:i + m] += grain * l
        out[1][i:i + m] += grain * r
    soft = lambda x: np.convolve(x, np.ones(7) / 7, "same")                    # squares without their sharpest edge
    return _edges(_to((soft(out[0]), soft(out[1])), 0.24), 0.001, 0.05)


def riser(dur: float = 1.0, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """Something is about to happen: air and a tone that climb, and stop dead at `Hit.at`. Once or twice in a film, before its largest blow."""
    np = _np()
    dur = dur or 1.0
    n = int(dur * SR)
    t = np.arange(n) / SR / dur
    tone = np.sin(2 * np.pi * np.cumsum(110 * 2 ** (2.6 * t ** 1.6)) / SR) * (0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(4 + 22 * t ** 2) / SR))
    l, r = _air(dur, 0.98, 500, 6500, toward, seed, 0.0)
    m = min(n, len(l))
    swell = t[:m] ** 2.2
    return _edges(_to(((l[:m] / max(1e-9, abs(l).max()) + 0.5 * tone[:m]) * swell, (r[:m] / max(1e-9, abs(r).max()) + 0.5 * tone[:m]) * swell), 0.36), 0.01, 0.006)


def shutter(dur: float = 0.0, *, toward: float = 0.0, seed: int = 1) -> Stereo:
    """A camera, or a card thrown on the table: two dry blades, 45 ms apart."""
    np = _np()
    n, rng = int(0.16 * SR), np.random.default_rng(seed)
    t, out = np.arange(n) / SR, []
    for s in range(2):
        x = np.zeros(n)
        for at, d, g in ((0.0, 210, 1.0), (0.045 + 0.003 * s, 130, 0.7)):
            x += np.where(t >= at, np.exp(-np.maximum(0, t - at) * d) * (rng.standard_normal(n) * 0.7 + np.sin(2 * np.pi * 1150 * t) * 0.5) * g, 0)
        out.append(np.convolve(x, np.ones(3) / 3, "same"))
    return _edges(_to((out[0], out[1]), 0.34), 0.0006, 0.03)


def recorded(path: str | Path, *, peak: float = 0.5) -> Stereo:
    """An audio file (WAV, MP3...) as a sound for `score(files=)` or `SoundDesign.track`, without the silence before it."""
    np = _np()
    raw = subprocess.run([require("ffmpeg"), "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype="<f4").astype(float)
    left, right = x[::2], x[1::2]
    loud = np.maximum(abs(left), abs(right))
    if not loud.any():
        raise ValueError(f"{path} is silent")
    i = int(np.argmax(loud > 0.05 * loud.max()))
    return _edges(_to((left[i:], right[i:]), peak), 0.002, 0.04)


# what sounds, and which instant of it (share of its length) falls on `Hit.at`; seconds before which it does not sound again
KINDS: dict[str, tuple[Callable[..., Stereo], float, float]] = {
    "whoosh": (whoosh, 0.42, 0.2), "rush": (rush, 0.66, 0.2), "thump": (thump, 0.0, 0.07), "slam": (slam, 0.0, 0.3), "tick": (tick, 0.0, 0.035),
    "clack": (clack, 0.1, 0.2), "pop": (pop, 0.0, 0.05), "roll": (roll, 0.0, 0.1), "glass": (glass, 0.0, 0.15), "boing": (boing, 0.0, 0.12),
    "key": (key, 0.0, 0.035), "data": (data, 0.0, 0.2), "riser": (riser, 1.0, 0.8), "shutter": (shutter, 0.0, 0.06),
}
LEVEL = 0.5                                                                    # under a voice at -16 LUFS: they are heard, and no word is lost


def score(design: SoundDesign, what: Composition | list[Hit], *, level: float = 1.0, files: dict[str, str | Path] | None = None, kept: list[tuple[float, str]] | None = None) -> list[Track]:
    """Put in the mix the sound of everything that happens. No two are the same, and what would pile up is heard once. level: of all of them together.

    files: audio of your own by name, {"giggle": "giggle.mp3"}: a `Hit(2.0, "giggle")` plays it, and a name of KINDS is replaced by yours. kept: a list that receives the second and the kind of each one."""
    own = {k: recorded(v) for k, v in (files or {}).items()}
    last: dict[str, float] = {}
    out = []
    for i, h in enumerate(hits(what) if isinstance(what, Composition) else sorted(what, key=lambda h: h.at)):
        if h.kind not in KINDS and h.kind not in own:
            raise ValueError(f"{h.kind!r} has no sound: use one of {', '.join([*KINDS, *own])}, or give its file in files=")
        make, at, gap = KINDS.get(h.kind, (None, 0.0, 0.1))
        if h.at - last.get(h.kind, -9) < gap:
            continue
        last[h.kind] = h.at
        if kept is not None:
            kept.append((h.at, h.kind))
        sound = own[h.kind] if h.kind in own else make(h.dur, toward=h.toward, seed=i + 1) if h.dur else make(toward=h.toward, seed=i + 1)
        l, r = _sides(SoundDesign.pan_from_x(h.x))
        out.append(design.track(h.at - at * len(sound[0]) / SR, (sound[0] * l, sound[1] * r), gain=LEVEL * level * h.gain, duck=False))
    return out


# How much of itself a strike needs over the music, between 220 and 4200 Hz (what a phone plays), to be heard: the idea and its two bands of time come from AudioDirection, of the same author
CLEAR = {"slam": 1.26, "thump": 1.0, "glass": 0.8, "boing": 0.8, "pop": 0.6, "clack": 0.7, "roll": 0.35, "tick": 0.3, "key": 0.35, "data": 0.35, "riser": 0.35, "shutter": 0.55, "whoosh": 0.35, "rush": 0.35}
UNDER = -24.0                                                                  # dB of a song under a voice, which `SoundDesign` leaves at about -16 LUFS
MOST, DIP = 2.6, 0.5                                                           # no strike is raised more than this; what is still covered makes the song give way there, down to this share


def _band(x: Any) -> float:
    """Strength of a fragment, in the band of a phone."""
    np = _np()
    f, y = np.fft.rfftfreq(len(x), 1 / SR), np.fft.rfft(x * np.hanning(len(x)))
    return float(np.sqrt(np.sum(np.abs(y[(f > 220) & (f < 4200)]) ** 2))) / len(x)


def lift(song: Any, tracks: list[Track], found: list[tuple[float, str]]) -> tuple[int, list[tuple[float, str]]]:
    """Raise the strikes that the song would cover, each one only as much as it needs; if that is not enough, the song gives way for a tenth of a second (`song` is changed). Returns how many were raised, and the large ones that are still covered."""
    np = _np()
    raised, buried = 0, []
    mono = song.mean(axis=1)
    for tr, (at, kind) in zip(tracks, found, strict=True):
        a, b = max(0, round((at - 0.01) * SR)), min(len(mono), round((at + 0.065) * SR))
        own, i = (tr.sound[0] + tr.sound[1]) / 2, a - round(tr.t * SR)
        mine = own[max(0, i):max(0, i + b - a)]
        if b - a < 500 or len(mine) < 500:
            continue
        need = CLEAR.get(kind, 0.6) * _band(mono[a:b]) / max(1e-9, _band(mine) * tr.gain)
        if need > 1:
            tr.gain *= min(need, MOST)
            raised += 1
        if need > MOST and kind in ("slam", "thump", "glass", "clack", "boing", "pop"):                                       # air and ticks may melt into the music
            less = max(DIP, MOST / need)
            i, j = max(0, a - 480), min(len(song), b + 2400)
            curve = np.interp(np.arange(i, j), [i, a, b, j], [1, less, less, 1])
            song[i:j] *= curve[:, None]
            if need * less > MOST * 1.3:
                buried.append((round(at, 2), kind))
    return raised, buried


def over_song(comp: Composition, song: str | Path | Any, out: str | Path, *, level: float = 0.55, duck: float = 2.5, voice: str | Path | None = None) -> str:
    """A song from its first second, with the sound of everything that strikes over it. song: a file, or a `pulse.Song` composed here. level: of the effects. duck: dB that the song gives way at each large blow, so that it is felt and not only heard.
    The strikes that the song would cover are raised (`lift`). A song of somebody else needs a licence for the video to be published. voice: a narration, which then leads: the song goes about 9 dB under it, and the strikes as in any narrated film (level=1). Returns what was measured."""
    from vectorframes.sound import SoundDesign

    np = _np()
    if hasattr(song, "render"):
        x = np.asarray(song.render()[0], dtype=float)
    else:
        raw = subprocess.run([require("ffmpeg"), "-v", "error", "-i", str(song), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, dtype="<f4").astype(float).reshape(-1, 2)
    x = x[:round(comp.duration * SR)]
    found = hits(comp)
    gain, t = np.ones(len(x)), np.arange(len(x)) / SR
    for h in found:
        if h.kind in ("slam", "thump", "glass"):
            v = t - h.at
            gain = np.minimum(gain, 1 - (1 - 10 ** (-duck / 20)) * np.where(v < 0, np.clip(1 + v / 0.01, 0, 1), np.exp(-v / 0.09)))
    kept: list[tuple[float, str]] = []
    if voice is not None:
        x = x * gain[:, None] * 10 ** (UNDER / 20) / max(1e-6, float(np.sqrt(np.mean(x ** 2))))
        design = SoundDesign(comp.duration, narration=voice)
        tracks = score(design, found, level=level, kept=kept)
        design.track(0.0, (x[:, 0], x[:, 1]), duck=False)
        return f"{design.export(out)}: the voice, the song under it and {len(tracks)} sounds"
    x = x * gain[:, None] * 0.7 / max(1e-6, float(np.abs(x).max()))
    design = SoundDesign(comp.duration)
    tracks = score(design, found, level=level, kept=kept)
    raised, buried = lift(x, tracks, kept)
    design.track(0.0, (x[:, 0], x[:, 1]), duck=False)
    still = f"; still covered, take instruments away there: {', '.join(f'{k} {a}' for a, k in buried)}" if buried else "; none is covered"
    return f"{design.export(out)}: the song and {len(tracks)} sounds, {raised} raised to be heard{still}"


__all__ = ["KINDS", "boing", "clack", "data", "glass", "key", "lift", "over_song", "pop", "recorded", "riser", "roll", "rush", "score", "shutter", "slam", "thump", "tick", "whoosh"]
