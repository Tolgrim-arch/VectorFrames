"""The sound of energy, made here: a door that opens and hums, an aura, bells of light, a whip of air. It needs numpy, like the music. Normally through `Magic.sound(design, start, dur)`.

    design.track(1.0, lambda: chimes(1.2))                                     # one piece alone, in a SoundDesign
    design.track(3.45, lambda: whip(0.55))                                     # under `passage("speed", ...)`; under "sparkle", chimes(1.1)
"""

from __future__ import annotations

import math
from typing import Any

from vectorframes.weather_sound import SR, Stereo, _drift, _edges, _level, _noise, _np

FIFTHS = (0, 7, 12, 19, 24)
BELLS = (0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24)                                 # a major pentatonic: any order of them is in tune


def _hz(semitones: float, root: float = 110.0) -> float:
    return root * 2 ** (semitones / 12)


def _peak(x: Stereo, lufs: float) -> Stereo:
    """At this loudness in its strongest tenth of a second, without going over 0.9."""
    np = _np()
    from vectorframes.music import loudness

    g = 10 ** ((lufs - loudness(x[0].tolist(), x[1].tolist(), 0.1)) / 20)
    g = min(g, 0.9 / max(float(np.max(np.abs(s))) for s in x))
    return x[0] * g, x[1] * g


def _swept(n: int, low: Any, high: Any, seed: int) -> Any:
    """Air whose colour moves: noise that goes from one band to the next as `low` and `high` (0 to 1 over the time) say."""
    np = _np()
    out = np.zeros(n)
    centres = [250, 500, 1000, 2000, 4000, 8000]
    for k, c in enumerate(centres):
        u = k / (len(centres) - 1)
        level = np.exp(-((u - (low + (high - low) * np.arange(n) / n)) / 0.16) ** 2)
        out += _noise(n, [(c * 0.4, -40), (c * 0.75, -4), (c, 0), (c * 1.35, -4), (c * 2.4, -40)], seed + k) * level
    return out


def door_open(seed: int = 1) -> Stereo:
    """A spark, air that is torn, and a chord that opens: 1.4 s, with the door open at 0.45."""
    np = _np()
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    out = []
    for side in range(2):
        rise = np.minimum(1, t / 0.42) ** 2 * np.where(t < 0.42, 1, np.exp(-(t - 0.42) * 5))
        x = 0.9 * _swept(n, 0.1, 0.9, seed * 10 + 7 * side) * rise
        for k, s in enumerate(FIFTHS):
            f = _hz(s, 110) * (1 + 0.0015 * (side - 0.5) * (k + 1))
            glide = f * (1 - 0.30 * np.exp(-t * 7))
            x += 0.42 / (k + 1) ** 0.6 * np.sin(2 * np.pi * np.cumsum(glide) / SR + 1.3 * np.sin(2 * np.pi * f / 2 * t) * np.exp(-t * 3)) * np.minimum(1, t / 0.35) ** 1.5 * np.exp(-np.maximum(0, t - 0.45) * 3.2)
        x += 0.8 * np.sin(2 * np.pi * (1900 * t + 2600 * t * t)) * np.exp(-t * 26)
        out.append(x)
    return _edges(_peak((out[0], out[1]), -15), 0.002, 0.35)


def door_close(seed: int = 1) -> Stereo:
    """The same backwards and shorter: it is sucked in, and a small knock."""
    np = _np()
    a, b = door_open(seed + 3)
    n = int(0.62 * SR)
    t = np.arange(n) / SR
    out = []
    for x in (a, b):
        y = x[:int(0.9 * SR)][::-1][-n:] * np.minimum(1, t / 0.1)
        y = y * np.where(t < 0.42, 1, np.exp(-(t - 0.42) * 22)) + 0.35 * np.where(t >= 0.42, np.sin(2 * np.pi * (150 * np.maximum(0, t - 0.42) - 90 * np.maximum(0, t - 0.42) ** 2)) * np.exp(-np.maximum(0, t - 0.42) * 20), 0)
        out.append(y)
    return _edges(_peak((out[0], out[1]), -17), 0.01, 0.08)


def door_bed(dur: float, *, dark: bool = False, seed: int = 1) -> Stereo:
    """An open door: a low chord that beats against itself, and air that turns from one ear to the other."""
    np = _np()
    n = max(int(dur * SR), SR // 2)
    t = np.arange(n) / SR
    out = []
    for side in range(2):
        x = np.zeros(n)
        for k, s in enumerate((0, 7, 12, 15 if dark else 16, 24)):
            f = _hz(s, 98 if dark else 110)
            x += 1 / (k + 1) ** 0.8 * np.sin(2 * np.pi * f * (1 + 0.003 * (side - 0.5)) * t + k) * (0.7 + 0.3 * np.sin(2 * np.pi * (0.7 + 0.31 * k) * t + 2 * k + side))
        turn = 0.5 + 0.5 * np.sin(2 * np.pi * 0.8 * t + math.pi * side)
        x += 0.55 * _noise(n, [(200, -30), (700, -4), (1500, 0), (3500, -10), (9000, -34)], seed * 10 + side) * (0.35 + 0.65 * turn)
        out.append(x)
    return _edges(_level((out[0], out[1]), -31), 0.4, 0.4)


def aura_bed(dur: float, kind: str = "power", *, seed: int = 1) -> Stereo:
    """An aura that burns: "power", a rumble that flutters and small sparks; "calm", a still chord that breathes; "dark", the first one lower and slower."""
    np = _np()
    n, rng = max(int(dur * SR), SR // 2), np.random.default_rng(seed)
    t = np.arange(n) / SR
    out = []
    for side in range(2):
        if kind == "calm":
            x = sum(1 / (k + 1) ** 0.7 * np.sin(2 * np.pi * _hz(s, 220) * (1 + 0.002 * (side - 0.5)) * t + k) * (0.62 + 0.38 * np.sin(2 * np.pi * 0.42 * t + 1.1 * k)) for k, s in enumerate((0, 7, 12, 16, 24)))
            x = x + 0.10 * _noise(n, [(1500, -30), (5000, 0), (9000, -6), (16000, -26)], seed * 10 + side)
        else:
            low = kind == "dark"
            flap = 1 + 0.45 * np.sin(2 * np.pi * (7 if low else 13) * t + side) * _drift(n, 0.21, 0.5, 1.0, seed + 3)
            x = _noise(n, [(60, -10), (140, 0), (380, -2 if not low else -6), (900, -10), (2600, -22), (8000, -44)], seed * 10 + side) * flap * _drift(n, 0.33, 0.75, 1.2, seed + 6)
            tone = 82 if low else 165
            x += 0.5 * np.tanh(2.2 * np.sin(2 * np.pi * tone * (1 + 0.002 * side) * t + 1.5 * np.sin(2 * np.pi * tone / 2 * t))) * (0.7 + 0.3 * np.sin(2 * np.pi * 5.3 * t))
            for _ in range(int(7 * n / SR)):                                      # sparks
                at, long = int(rng.integers(0, max(1, n - 2600))), int(rng.integers(500, 2500))
                x[at:at + long] += 1.5 * float(rng.random()) * rng.standard_normal(long) * np.exp(-np.arange(long) / (0.18 * long)) * (np.sin(2 * np.pi * 60 * np.arange(long) / SR) > 0)
        out.append(x)
    return _edges(_level((out[0], out[1]), -34 if kind == "calm" else -28), 0.12, 0.4)


def ignite(kind: str = "power", *, seed: int = 1) -> Stereo:
    """The blow with which an aura begins. For "calm", a bell."""
    np = _np()
    if kind == "calm":
        return chimes(1.0, seed=seed, up=True)
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    base = 52 if kind == "dark" else 70
    out = []
    for side in range(2):
        x = 1.5 * np.sin(2 * np.pi * (base * t + (110 / 14) * (1 - np.exp(-t * 14)))) * np.exp(-t * 4.2)
        x = np.tanh(1.8 * x) + 0.75 * _swept(n, 0.75, 0.15, seed * 10 + 7 * side) * np.exp(-t * 5.5) * np.minimum(1, t / 0.004)
        out.append(x)
    return _edges(_peak((out[0], out[1]), -13), 0.001, 0.3)


def chimes(dur: float = 1.2, *, seed: int = 1, up: bool = True, n: int | None = None) -> Stereo:
    """Bells of light that climb (up) or fall, all of them in tune: glitter, something that appears, a passage of lights."""
    np = _np()
    size, rng = int((dur + 1.0) * SR), np.random.default_rng(seed)
    t = np.arange(size) / SR
    out = [np.zeros(size), np.zeros(size)]
    many = n or max(5, round(11 * dur))
    for i in range(many):
        u = i / max(1, many - 1)
        at = dur * u * (0.92 + 0.08 * rng.random())
        step = BELLS[min(len(BELLS) - 1, int((u if up else 1 - u) * (len(BELLS) - 1) + rng.uniform(-1, 1.4) * 0.8 + 0.5)) if u else 0]
        f, pan = _hz(step, 1046.5), 0.5 + 0.35 * math.sin(2.4 * i)
        v = np.maximum(0, t - at)
        x = np.where(t >= at, (np.sin(2 * np.pi * f * v) + 0.35 * np.sin(2 * np.pi * f * 2.76 * v) * np.exp(-v * 9) + 0.18 * np.sin(2 * np.pi * f * 5.4 * v) * np.exp(-v * 22)) * np.exp(-v * 5.5) * np.minimum(1, v / 0.002), 0) * (0.5 + 0.5 * float(rng.random()))
        for side in range(2):
            out[side] += x * math.sqrt(1 - pan if side == 0 else pan)
    return _edges(_peak((out[0], out[1]), -20), 0.001, 0.4)


def whip(dur: float = 0.55, *, way: float = 1.0, seed: int = 1) -> Stereo:
    """Air that passes by from one side to the other, loudest in the middle of `dur`; way: 1 from the right to the left, as the picture goes."""
    np = _np()
    n = int((dur + 0.25) * SR)
    t = np.arange(n) / SR
    u = np.clip(t / dur, 0, 1.4)
    env = np.exp(-((u - 0.5) / 0.24) ** 2)
    out = []
    for side in range(2):
        toward = 1 - u if way > 0 else u                                       # 0 left, 1 right
        near = np.clip(toward if side else 1 - toward, 0, 1)
        out.append((_swept(n, 0.35, 0.65, seed * 10 + 7 * side) + 0.6 * _noise(n, [(80, -12), (200, 0), (500, -8), (2000, -34)], seed + 3)) * env * (0.35 + 0.65 * near))
    return _edges(_peak((out[0], out[1]), -15), 0.02, 0.1)


def wind_of_lines(dur: float, *, seed: int = 1) -> Stereo:
    """The rush under speed lines that last."""
    _np()
    n = max(int(dur * SR), SR // 2)
    out = [_noise(n, [(150, -14), (500, -3), (1200, 0), (3000, -6), (9000, -22)], seed * 10 + s) * _drift(n, 0.13, 0.7, 1.1, seed + 2 + s) for s in range(2)]
    return _edges(_level((out[0], out[1]), -29), 0.1, 0.25)


def scene_sound(m: Any, design: Any, start: float, dur: float | None, gain: float) -> None:
    """The sound of a `Magic`; see `Magic.sound`."""
    from vectorframes.magic import JUMP

    _np()                                                                       # what is missing is said here, not when the video ends
    dur = design.duration - start if dur is None else dur
    put = lambda t, make, g=1.0: design.track(start + t, make, gain=g * gain) if 0 <= t < dur else None
    for k, p in enumerate(m.portals):
        s, a, b = m.seed * 7 + k, 0.0 if p.at is None else p.at, dur if p.until is None else min(dur, p.until)
        if p.at is not None:
            put(p.at, lambda s=s: door_open(s))
        if b - a > 0.6:
            put(a + (0.3 if p.at is not None else 0), lambda a=a, b=b, s=s, p=p: door_bed(b - a - (0.3 if p.at is not None else 0), dark=p.tone == _dark(), seed=s))
        if p.until is not None:
            put(p.until, lambda s=s: door_close(s))
        for who, _, at, _, comes in p.walkers:
            put(at, lambda s=s, at=at: whip(0.4, seed=s + int(10 * at)), 0.55)
            put(at + (JUMP if comes else JUMP * 0.85), lambda s=s: chimes(0.35, seed=s, n=4, up=True), 0.7)
        for _, at, long, comes in p.flights:
            put(at, lambda long=long, comes=comes, s=s: chimes(long, seed=s, up=comes), 0.8)
        if p.to is not None:
            end = dur if p.end is None else p.end
            long = 0.62 * p.dur
            put(end - p.dur + 0.42 * p.dur, lambda long=long, s=s: whip(long, seed=s))
    for k, a in enumerate(m.auras):
        at, end = 0.0 if a["at"] is None else a["at"], dur if a["until"] is None else min(dur, a["until"] + 0.4)
        if a["at"] is not None:
            put(at, lambda a=a, k=k: ignite(a["kind"], seed=m.seed + k))
        put(at, lambda a=a, at=at, end=end, k=k: aura_bed(end - at, a["kind"], seed=m.seed + k), min(1.2, a["strength"]))
    for k, q in enumerate(m.rushes):
        at, end = 0.0 if q["at"] is None else q["at"], dur if q["until"] is None else min(dur, q["until"] + 0.2)
        put(at, lambda at=at, end=end, k=k: wind_of_lines(end - at, seed=m.seed + k))


def _dark() -> Any:
    from vectorframes.energy import tone

    return tone("dark")


__all__ = ["aura_bed", "chimes", "door_bed", "door_close", "door_open", "ignite", "scene_sound", "whip", "wind_of_lines"]
