"""The sound of the digital failures, made here: a signal that breaks, a computer that hangs, the light that goes with its sparks, a world that falls in pixels. It needs numpy, like the weather. Normally through `fault(...).sound(design, start, dur)`.

    design.track(2.0, lambda: burst(0.5))                                      # one piece alone, in a SoundDesign
    design.track(3.2, lambda: zap(seed=4))
"""

from __future__ import annotations

import math
from typing import Any

from vectorframes.weather_sound import SR, Stereo, _edges, _noise, _np


def _peak(x: Stereo, lufs: float, top: float = 0.85) -> Stereo:
    """At this loudness in its loudest 0.3 s, without passing `top`."""
    from vectorframes.music import loudness

    np = _np()
    n, step = len(x[0]), int(0.15 * SR)
    power = [float(np.mean(x[0][i:i + 2 * step] ** 2 + x[1][i:i + 2 * step] ** 2)) for i in range(0, max(1, n - step), step)]
    i = power.index(max(power)) * step
    g = 10 ** ((lufs - loudness(x[0][i:i + 2 * step].tolist(), x[1][i:i + 2 * step].tolist(), 0.3 if n - i >= 0.3 * SR else 0.1)) / 20)
    g = min(g, top / (max(float(np.max(np.abs(s))) for s in x) + 1e-9))
    return x[0] * g, x[1] * g


def _wide(x: Any, pan: float = 0.5) -> Stereo:
    return x * math.sqrt(2 * (1 - pan)), x * math.sqrt(2 * pan)


def _square(phase: Any, soft: float = 5.0) -> Any:
    np = _np()
    return np.tanh(soft * np.sin(2 * np.pi * phase))


def burst(dur: float = 0.55, *, strength: float = 0.8, seed: int = 1, fps: float = 12) -> Stereo:
    """A signal that breaks: every twelfth of a second it is something else, as the picture: a tone with few bits, noise held in steps, a buzz, or nothing."""
    np = _np()
    n, rng = int((dur + 0.03) * SR), np.random.default_rng(seed)
    L, R = np.zeros(n), np.zeros(n)
    long = int(SR / fps)
    for k in range(math.ceil(dur * fps)):
        a, m = k * long, min(long, n - k * long)
        if m < 200:
            break
        t, kind = np.arange(m) / SR, 0 if k == 0 else int(rng.integers(0, 5))
        if kind in (0, 3):                                                     # the last hundredth, again and again
            grain = int(SR * rng.choice((0.0052, 0.0078, 0.0125)))
            x = np.resize(rng.standard_normal(grain) * np.linspace(1, 0.2, grain), m)
        elif kind == 1:
            x = np.round(2.5 * np.sin(2 * np.pi * np.cumsum(np.full(m, float(rng.choice((311, 466, 740, 1244, 1865)))) * (1 - 0.35 * t * fps)) / SR)) / 2.5
        elif kind == 2:
            hold = int(rng.choice((9, 18, 34)))
            x = np.repeat(rng.uniform(-1, 1, m // hold + 1), hold)[:m]
        else:
            x = _square(t * float(rng.choice((58, 87, 117)))) * (np.floor(t * 95) % 2)
        x = x * np.minimum(1, np.minimum(t, t[::-1]) * 900) * (1.0 if k == 0 else rng.uniform(0.45, 1.0))
        p = float(rng.uniform(0.15, 0.85))
        L[a:a + m] += x * math.sqrt(1 - p)
        R[a:a + m] += x * math.sqrt(p)
    f = np.fft.rfftfreq(n, 1 / SR)
    tame = 1 / np.sqrt(1 + (f / 7000) ** 4)                                    # digital, not a knife in the ear
    return _peak((np.fft.irfft(np.fft.rfft(L) * tame, n), np.fft.irfft(np.fft.rfft(R) * tame, n)), -19 + 5 * strength)


def hang(dur: float, *, seed: int = 1) -> Stereo:
    """The sound card of a computer that hangs: the last instant repeated without end, and cut."""
    np = _np()
    n, rng = int(dur * SR), np.random.default_rng(seed)
    grain = int(0.043 * SR)
    t = np.arange(grain) / SR
    chord = sum(a * np.sin(2 * np.pi * hz * t + float(rng.uniform(0, 6))) for hz, a in ((196, 1.0), (294, 0.8), (392, 0.6), (587, 0.4), (1175, 0.18)))
    one = np.tanh(1.6 * chord) * np.minimum(1, (np.arange(grain)[::-1] + 1) / 160) + 0.12 * rng.standard_normal(grain)
    x = np.resize(one, n) * np.interp(np.arange(n) / SR, [0, 0.12, max(0.2, dur)], [1, 0.8, 0.5])
    return _peak(_edges((x, np.roll(x, 90)), 0.002, 0.012), -18)


def verdict(*, seed: int = 1) -> Stereo:
    """Two low notes: the computer gives up."""
    np = _np()
    n = int(1.3 * SR)
    t, x = np.arange(n) / SR, np.zeros(n)
    for a, hz in ((0.0, 233.1), (0.19, 155.6)):
        u = np.clip(t - a, 0, None)
        x += (t >= a) * np.minimum(1, u * 250) * np.exp(-u * 4.2) * (np.sin(2 * np.pi * hz * u) + 0.45 * np.sin(2 * np.pi * 2 * hz * u) + 0.2 * np.sin(2 * np.pi * 3 * hz * u))
    return _peak(_edges((x, x), 0.001, 0.2), -17)


def hum(dur: float, *, out: float = 0.02) -> Stereo:
    """Lamps and transformers: what nobody hears until it stops."""
    np = _np()
    t = np.arange(int(dur * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * hz * t + k) for k, (hz, a) in enumerate(((100, 0.7), (200, 1.0), (300, 0.55), (400, 0.4), (600, 0.25), (1200, 0.06))))
    return _edges(_peak((x, np.roll(x, 200)), -36), min(0.3, dur / 3), out)


def clunk(*, seed: int = 1, size: float = 1.0) -> Stereo:
    """A great switch that opens: iron, and the room that answers."""
    np = _np()
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (74 / size * t + 2.4 * (1 - np.exp(-t * 32)))) * np.exp(-t * 11)
    iron = sum(a * np.sin(2 * np.pi * hz / size * t) * np.exp(-t * d) for hz, a, d in ((412, 0.35, 26), (1033, 0.22, 38), (1777, 0.14, 55)))
    out = [body + iron + 0.5 * _noise(n, [(80, -12), (500, 0), (2500, -8), (9000, -26)], seed * 10 + s) * (np.exp(-t * 90) + 0.05 * np.exp(-t * 7)) for s in range(2)]
    return _peak(_edges((out[0], out[1]), 0.0008, 0.1), -17)


def falls(dur: float = 1.1, *, up: bool = False) -> Stereo:
    """Machines that lose their current and slow down to nothing; up: they come back."""
    np = _np()
    n = int(dur * SR)
    u = np.arange(n) / n
    v = u[::-1] if up else u
    hz = 46 + 380 * np.exp(-3.2 * v)
    p = np.cumsum(hz) / SR
    x = (np.sin(2 * np.pi * p) + 0.4 * np.sin(4 * np.pi * p) + 0.2 * np.sin(6 * np.pi * p)) * (1 - v) ** 0.8
    return _peak(_edges((x, np.roll(x, 140)), 0.02, 0.1), -23)


def zap(*, strength: float = 1.0, seed: int = 1) -> Stereo:
    """A short circuit: electricity that cracks and buzzes, and the sparks that ring as they fall."""
    np = _np()
    n, rng = int(1.5 * SR), np.random.default_rng(seed)
    t = np.arange(n) / SR
    gate = np.zeros(n)
    for k in range(16):                                                        # it jumps again and again, less each time
        a = int((0.0 if k == 0 else rng.random() ** 1.6 * 0.34) * SR)
        m = int(rng.uniform(0.004, 0.022) * SR)
        gate[a:a + m] = np.maximum(gate[a:a + m], (1.5 if k == 0 else rng.uniform(0.3, 1.0)) * math.exp(-a / SR * 3))
    buzz = np.maximum(0, _square(t * 100, 3)) * np.exp(-t * 9)
    out = []
    for s in range(2):
        hiss = _noise(n, [(200, -30), (1200, -8), (3500, 0), (8000, -3), (16000, -16)], seed * 10 + s)
        out.append(hiss * (gate + 0.35 * buzz) + 0.5 * buzz * np.exp(-t * 6) * np.sin(2 * np.pi * 200 * t))
    for _ in range(int(34 * strength)):                                        # each spark is a grain of metal
        a, hz, p, m = int(rng.uniform(0.12, 1.25) * SR), float(rng.uniform(3200, 8200)), float(rng.random()), int(0.05 * SR)
        u = np.arange(m) / SR
        ping = 0.32 * rng.random() ** 1.5 * np.exp(-u * rng.uniform(70, 190)) * np.sin(2 * np.pi * hz * u)
        out[0][a:a + m] += ping * math.sqrt(1 - p)
        out[1][a:a + m] += ping * math.sqrt(p)
    return _peak(_edges((out[0], out[1]), 0.0005, 0.2), -20 + 4 * strength)


def crumble(dur: float, *, up: bool = False, pan: float = 0.8, seed: int = 1) -> Stereo:
    """A world that falls in pixels: hundreds of short notes of an old console, that go down as less remains, over the wind that takes them. up: the film backwards, they climb. pan: the side to which they go."""
    np = _np()
    n, rng = int(dur * SR), np.random.default_rng(seed)
    scale = [0, 3, 5, 7, 10]
    out = [np.zeros(n), np.zeros(n)]
    many = int(46 * dur)
    for k in range(many):
        u = (k + rng.random()) / many
        v = 1 - u if up else u
        if rng.random() > math.sin(math.pi * min(1.0, 0.12 + 0.9 * u)) ** 0.7:
            continue
        note = 12 * int(rng.integers(0, 2)) + scale[int(rng.integers(0, 5))] + round(26 * (1 - v))
        hz, m, a = 220 * 2 ** (note / 12), int(rng.uniform(0.02, 0.06) * SR), int(u * (n - 0.08 * SR))
        t = np.arange(m) / SR
        x = _square(t * hz, 2.2) * np.minimum(1, t * 900) * np.exp(-t * 60) * rng.uniform(0.25, 1.0)
        p = min(0.95, max(0.05, 0.5 + (pan - 0.5) * u + rng.uniform(-0.3, 0.3)))
        out[0][a:a + m] += x * math.sqrt(1 - p)
        out[1][a:a + m] += x * math.sqrt(p)
    t = np.arange(n) / n
    air = np.sin(np.pi * t) ** 1.4
    for s in range(2):
        out[s] = out[s] + 0.16 * air * _noise(n, [(120, -20), (500, -3), (1400, 0), (4000, -10), (12000, -30)], seed * 10 + s)
    return _peak(_edges((out[0], out[1]), 0.02, 0.25), -21)


def fault_sound(f: Any, design: Any, start: float, dur: float | None, gain: float) -> None:
    """The sound of a `Fault`; see `Fault.sound`."""
    dur = design.duration - start if dur is None else dur
    _np()                                                                       # what is missing is said here, not when the video ends
    a, seed = f.at[0], f.seed
    put = lambda t, make, g=1.0: design.track(start + t, make, gain=g * gain) if 0 <= t < dur else None
    if f.kind == "glitch":
        for k, t in enumerate(f.at):
            put(t, lambda k=k: burst(f.dur, strength=f.strength, seed=seed * 7 + k))
    elif f.kind == "bluescreen":
        put(a - 0.95, lambda: hang(0.3, seed=seed), 0.8)
        put(a - 0.3, lambda: hang(0.3 + min(1.1, dur - a, (f.full or 9) - 0.1), seed=seed))
        if f.full is not None:
            put(a + f.full, lambda: verdict(seed=seed))
    elif f.kind == "blackout":
        end = dur if f.back is None else f.back
        if a > 0.6:
            put(0.0, lambda: hum(a))
        put(max(0.0, a - 0.42), lambda: burst(0.09, strength=0.2, seed=seed + 3), 0.6)
        for k in range(f.steps):
            put(a + 0.16 * k, lambda k=k: clunk(seed=seed + k, size=1.0 + 0.16 * k), 0.75 + 0.12 * k)
        put(a, lambda: falls(1.1))
        if f.where != []:
            for k, t in enumerate(f.bursts):
                put(t, lambda k=k: zap(strength=1.0 if k == 0 else 0.7, seed=seed * 5 + k), 1.0 if k == 0 else 0.8)
        if f.back is not None:
            put(end, lambda: clunk(seed=seed + 9, size=0.9))
            put(end, lambda: falls(0.7, up=True), 0.8)
            if dur - end > 0.8:
                put(end + 0.3, lambda: hum(dur - end - 0.3, out=0.2))
    elif f.kind == "pixels":
        long = f.end - a
        side = 0.5 + 0.4 * f.wind[0] * (1 if f.way == "out" else -1)
        put(a, lambda: crumble(max(0.6, min(long, dur - a + 0.4)), up=f.way == "in", pan=side, seed=seed))


__all__ = ["burst", "clunk", "crumble", "falls", "fault_sound", "hang", "hum", "verdict", "zap"]
