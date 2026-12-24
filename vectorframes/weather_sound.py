"""The sound of the weather, made here: rain, thunder, wind, the roar of a tornado, cicadas. It needs numpy, like the music. Normally through `Weather.sound(design, start, dur)`.

    design.track(2.0, rain_bed(6.0, strength=0.6), gain=0.8)                    # one piece alone, in a SoundDesign
    design.track(3.2, thunder(seed=4))
"""

from __future__ import annotations

import math
from typing import Any

SR = 48000
Stereo = tuple[Any, Any]
THUNDER_LATE = 0.16                                                             # seconds from the bolt to its thunder: the storm is over our heads, and the viewer must join them
TAIL = 1.6                                                                      # thunder may go on this long into the next scene


def _np() -> Any:
    try:
        import numpy as np
    except ImportError:
        raise RuntimeError('the sound of the weather needs numpy: python3 -m vectorframes setup, or pip install ".[preview]"') from None
    return np


def _noise(n: int, bands: list[tuple[float, float]], seed: int) -> Any:
    """Noise with the spectrum given by points (Hz, dB), at an RMS of 1."""
    np = _np()
    f = np.fft.rfftfreq(n, 1 / SR)
    rng = np.random.default_rng(seed)
    db = np.interp(np.log2(np.maximum(f, 1.0)), [math.log2(h) for h, _ in bands], [d for _, d in bands])
    x = np.fft.irfft((rng.standard_normal(len(f)) + 1j * rng.standard_normal(len(f))) * 10 ** (db / 20) * (f > 18), n)
    return x / (np.sqrt(np.mean(x * x)) + 1e-12)


def _drift(n: int, every: float, low: float, high: float, seed: int) -> Any:
    """A level that wanders between low and high, with a new goal every so many seconds."""
    np = _np()
    k = max(2, math.ceil(n / SR / every) + 2)
    goals = np.random.default_rng(seed).uniform(low, high, k)
    u = np.arange(n) / SR / every
    i = u.astype(int)
    s = (1 - np.cos(np.pi * (u - i))) / 2
    return goals[i] * (1 - s) + goals[i + 1] * s


def _level(x: Stereo, lufs: float) -> Stereo:
    """At this loudness, measured on up to 4 s of its middle."""
    from vectorframes.music import loudness

    n = len(x[0])
    a = max(0, n // 2 - 2 * SR)
    g = 10 ** ((lufs - loudness(x[0][a:a + 4 * SR].tolist(), x[1][a:a + 4 * SR].tolist())) / 20)
    return x[0] * g, x[1] * g


def _edges(x: Stereo, into: float = 0.25, out: float = 0.35) -> Stereo:
    np = _np()
    n = len(x[0])
    t = np.arange(n) / SR
    g = np.sin(np.pi / 2 * np.clip(t / into, 0, 1)) * np.sin(np.pi / 2 * np.clip((n / SR - t) / out, 0, 1))
    return x[0] * g, x[1] * g


def _size(dur: float) -> int:
    if dur <= 0:
        raise ValueError("a sound needs some seconds")
    return max(int(dur * SR), SR // 2)


def rain_bed(dur: float, *, strength: float = 0.6, seed: int = 1) -> Stereo:
    """Rain all around, without beginning or end: its breath and hundreds of single drops, some of them near."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed)
    low = -20 + 14 * min(1.2, strength)                                         # a downpour has body, a drizzle only has treble
    hiss = [(60, -30), (180, low), (500, low + 5), (1200, 0), (3200, -4), (7000, -10), (12000, -19), (20000, -38)]
    out = []
    for side in range(2):
        x = _noise(n, hiss, seed * 10 + side) * _drift(n, 1.3, 0.82, 1.12, seed * 10 + 5)
        for _ in range(int((40 + 90 * strength) * n / SR)):                      # each drop rings for some thousandths of a second
            at, hz, ms = int(rng.integers(0, max(1, n - 1300))), float(rng.uniform(1300, 6200)), float(rng.uniform(2, 7))
            t = np.arange(1200) / SR
            x[at:at + 1200] += float(rng.random()) ** 3 * 4.5 * np.exp(-t * 1000 / ms) * np.sin(2 * np.pi * (hz * t + hz * 6 * t * t)) * np.minimum(1, t * 6000)
        out.append(x)
    return _edges(_level((out[0], out[1]), -31 + 7 * strength))


def wind_bed(dur: float, *, strength: float = 0.6, sand: float = 0.0, roar: float = 0.0, seed: int = 1) -> Stereo:
    """Wind that comes in gusts and whistles a little. sand: grains that hiss in it. roar: the deep train of a tornado."""
    np = _np()
    n = _size(dur)
    gust = _drift(n, 0.9, 0.45, 1.25, seed + 3)
    out = []
    for side in range(2):
        s = seed * 10 + side
        x = _noise(n, [(60, -14), (180, -2), (330, 0), (600, -9), (1500, -26), (6000, -50)], s) * gust
        x += 0.5 * _noise(n, [(200, -40), (500, -8), (760, 0), (1100, -8), (2400, -36)], s + 40) * gust ** 3 * _drift(n, 0.7, 0.3, 1.0, s + 8)
        if sand:
            x += 0.55 * sand * _noise(n, [(900, -40), (3000, -8), (6000, 0), (11000, -5), (18000, -22)], s + 70) * gust ** 1.6 * _drift(n, 0.23, 0.6, 1.2, s + 9)
        if roar:
            t = np.arange(n) / SR
            beat = 1 + 0.22 * np.sin(2 * np.pi * 2.3 * t) + 0.16 * np.sin(2 * np.pi * 7.1 * t + side)
            y = _noise(n, [(40, -8), (90, 0), (170, 0), (320, -3), (700, -12), (1800, -26), (6000, -46)], s + 90) * beat
            x += 1.5 * roar * np.tanh(1.2 * y)                                  # bent, so that a phone plays its harmonics
        out.append(x)
    return _edges(_level((out[0], out[1]), -30 + 7 * strength + 3 * roar))


def heat_bed(dur: float, *, strength: float = 0.7, night: bool = False, seed: int = 1) -> Stereo:
    """The sound of heat: cicadas that swell and stop, over still air. night: crickets."""
    np = _np()
    n = _size(dur)
    t = np.arange(n) / SR
    out = [0.05 * _noise(n, [(100, -20), (400, 0), (1500, -14), (6000, -40)], seed * 10 + side) for side in range(2)]
    for k, (hz, rate, pan, op) in enumerate(((4150, 3.1, 0.25, 1.0), (4620, 2.7, 0.75, 0.8), (4380, 2.2, 0.5, 0.5)) if night else ((4700, 118, 0.3, 1.0), (5600, 143, 0.75, 0.7), (6500, 97, 0.5, 0.4))):
        if night:                                                               # three short chirps, and a rest
            u = (t * rate / 2 + 0.31 * k) % 1.0
            on = np.where(u < 0.42, np.sin(np.pi * ((u / 0.14) % 1.0)) ** 2, 0.0)
            x = np.sin(2 * np.pi * hz * t + 0.4 * np.sin(2 * np.pi * 31 * t)) * on
        else:                                                                   # a membrane that clicks a hundred times per second
            click = np.maximum(0, np.sin(2 * np.pi * rate * t + 0.6 * np.sin(2 * np.pi * 5 * t + k))) ** 3
            x = _noise(n, [(hz * 0.6, -48), (hz * 0.9, -8), (hz, 0), (hz * 1.12, -8), (hz * 1.6, -44)], seed * 10 + 20 + k) * click * _drift(n, 1.1, 0.35, 1.2, seed + 30 + k)
        for side in range(2):
            out[side] = out[side] + op * x * math.sqrt(1 - pan if side == 0 else pan)
    return _edges(_level((out[0], out[1]), -38 + 6 * strength), 0.4, 0.4)


def thunder(*, near: float = 0.8, dur: float = 4.2, seed: int = 1) -> Stereo:
    """One thunder. near: 1 over our heads, a crack that tears and then the rumble; 0 far away, only the rumble."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed)
    t = np.arange(n) / SR
    crack = np.zeros(n)
    many = int(20 + 60 * near)
    when = np.sort(np.concatenate(([0.0], 0.75 * rng.random(many) ** 1.7)))      # the sound of each piece of the bolt arrives at its own time
    for s in when:
        i, long = int(s * SR), int((rng.uniform(0.0003, 0.0013) if rng.random() < 0.65 * near else rng.uniform(0.0018, 0.006)) * SR)
        crack[i:i + long] += np.linspace(1, -1, long) * rng.uniform(0.3, 1.0) * math.exp(-3.4 * s) * (1.8 if s == 0 else 1)
    env, tops = np.zeros(n), [(0.05, 1.0), *((float(a), float(rng.uniform(0.35, 0.85)) * math.exp(-0.55 * float(a))) for a in np.sort(rng.uniform(0.35, dur * 0.6, 5)))]
    for a, v in tops:                                                           # it rolls: each hill gives it back
        u = np.clip(t - a, 0, None)
        env += v * np.minimum(1, u / 0.05) * np.exp(-u * 2.1)
    env *= np.clip((dur - t) / (dur * 0.4), 0, 1) ** 1.5
    out = []
    for side in range(2):
        room = _noise(n, [(60, -6), (160, 0), (420, -3), (1500, -12 + 8 * near), (6000, -30 + 16 * near)], seed * 10 + side) * (np.exp(-t * 26) + 0.16 * np.exp(-t * 4.5))
        room[0] += 6.0
        size = 2 * n
        torn = np.fft.irfft(np.fft.rfft(crack, size) * np.fft.rfft(room, size), size)[:n]
        torn /= np.max(np.abs(torn)) + 1e-9
        roll = _noise(n, [(40, -10), (85, 0), (190, -1), (420, -8), (900, -19), (3000, -40)], seed * 10 + 5 + side) * env
        out.append(np.tanh(7.0 * near ** 1.5 * torn + 0.42 * roll))
    from vectorframes.music import loudness

    head = SR * 2
    g = 10 ** ((-14 + 3 * near - loudness(out[0][:head].tolist(), out[1][:head].tolist(), 0.3)) / 20)
    g = min(g, 0.9 / max(float(np.max(np.abs(x))) for x in out))
    return _edges((out[0] * g, out[1] * g), 0.001, 0.3)


def through_wall(x: Stereo, db: float = -2.0) -> Stereo:
    """The same from inside a room: without treble, and lower."""
    np = _np()
    n = len(x[0])
    f = np.fft.rfftfreq(n, 1 / SR)
    soft = 10 ** (db / 20) / np.sqrt(1 + (f / 1400) ** 2.4)
    return np.fft.irfft(np.fft.rfft(x[0]) * soft, n), np.fft.irfft(np.fft.rfft(x[1]) * soft, n)


def place_sound(w: Any, design: Any, start: float, dur: float | None, gain: float, indoors: bool | None = None) -> None:
    """The sound of a `Weather`; see `Weather.sound`."""
    dur = design.duration - start if dur is None else dur
    k, seed, breeze = min(1.0, w.strength), w.seed, min(1.0, abs(w.wind))
    closed = w.indoors if indoors is None else indoors
    wall = through_wall if closed else (lambda x: x)
    _np()                                                                       # what is missing is said here, not when the video ends
    if w.wet:
        design.track(start, lambda: wall(rain_bed(dur, strength=k, seed=seed)), gain=gain)
    if w.kind == "storm":
        design.track(start, lambda: wall(wind_bed(dur, strength=0.3 + breeze * 0.6, seed=seed + 1)), gain=0.7 * gain)
    elif w.kind == "tornado":
        design.track(start, lambda: wall(wind_bed(dur, strength=k, roar=1.0, sand=0.4, seed=seed + 1)), gain=gain)
    elif w.kind == "sandstorm":
        design.track(start, lambda: wall(wind_bed(dur, strength=k, sand=1.0, seed=seed + 1)), gain=gain)
    elif w.kind == "heat":
        design.track(start, lambda: wall(heat_bed(dur, strength=k, night=w.light.name == "night", seed=seed)), gain=gain)
    for i, s in enumerate(w.flash.strikes):
        if s < dur:
            long = min(4.6, dur - s - THUNDER_LATE + TAIL)
            design.track(start + s + THUNDER_LATE, lambda i=i, long=long: wall(thunder(near=0.9 if w.kind == "storm" else 0.6, dur=long, seed=seed * 5 + i)), gain=gain)


__all__ = ["heat_bed", "place_sound", "rain_bed", "through_wall", "thunder", "wind_bed"]
