"""The sound of `weather_nature`: snow that hushes everything, a blizzard, dry leaves, the shimmer of an aurora, birds after the rain, water that rises and what falls into it. It needs numpy. Normally through `Weather.sound(design, start, dur)`.

    design.track(1.0, leaves_bed(4.0, dry=1.0, gusts=(1.5,)), gain=0.8)        # one piece alone, in a SoundDesign
    design.track(2.2, splash())
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from vectorframes.animation import Anim
from vectorframes.weather_sound import SR, Stereo, _drift, _edges, _level, _noise, _np, _size, rain_bed, through_wall, wind_bed


def _bump(n: int, at: float, rise: float, fall: float) -> Any:
    """A swell that begins at `at`, is whole `rise` seconds later and dies in `fall`."""
    np = _np()
    u = np.arange(n) / SR - at
    return np.where(u < 0, 0.0, np.where(u < rise, np.sin(np.pi / 2 * np.clip(u / rise, 0, 1)) ** 2, np.exp(-np.clip(u - rise, 0, None) / fall)))


def snow_bed(dur: float, *, strength: float = 0.6, seed: int = 1) -> Stereo:
    """A snowfall: nearly nothing. Air without treble, and the tick of some flakes very near."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed)
    out = []
    for side in range(2):
        x = _noise(n, [(60, -12), (160, 0), (420, -3), (1100, -14), (3500, -30), (12000, -46)], seed * 10 + side) * _drift(n, 1.7, 0.6, 1.1, seed + 4)
        for _ in range(int((5 + 12 * strength) * n / SR)):
            at, hz = int(rng.integers(0, max(1, n - 1300))), float(rng.uniform(4200, 8200))
            t = np.arange(1200) / SR
            x[at:at + 1200] += float(rng.random()) ** 2 * 0.5 * np.exp(-t * 420) * np.sin(2 * np.pi * hz * t) * np.minimum(1, t * 5000)
        out.append(x)
    return _edges(_level((out[0], out[1]), -41 + 5 * strength), 0.4, 0.5)


def leaves_bed(dur: float, *, strength: float = 0.6, dry: float = 1.0, gusts: Sequence[float] = (), seed: int = 1) -> Stereo:
    """A breeze through the trees. dry: 1 leaves of autumn that scrape and crackle, 0 petals, only air. gusts: seconds at which it blows hard."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed)
    blow = _drift(n, 1.1, 0.35, 0.85, seed + 3)
    for g in gusts:
        blow = blow + 1.5 * _bump(n, g - 0.25, 0.45, 0.6)
    out = []
    for side in range(2):
        s = seed * 10 + side
        x = 0.7 * _noise(n, [(70, -16), (200, -3), (420, 0), (900, -9), (2500, -26), (9000, -44)], s) * blow
        x += (0.35 + 0.3 * dry) * _noise(n, [(700, -40), (2200, -9), (4600, 0), (8000, -4), (15000, -20)], s + 30) * blow ** 1.7 * _drift(n, 0.16, 0.45, 1.2, s + 6)
        if dry:
            chance = np.interp(rng.random(int(26 * strength * n / SR) + 4), np.cumsum(blow[::480]) / np.sum(blow[::480]), np.arange(len(blow[::480])) * 480)     # they crackle when it blows
            for at in chance.astype(int):
                long = int(rng.uniform(0.006, 0.035) * SR)
                if at + long < n:
                    grain = rng.standard_normal(long) * (rng.random(long) > 0.72) * np.exp(-np.arange(long) / long * 3.5)
                    x[at:at + long] += dry * float(rng.uniform(0.3, 1.5)) * np.diff(grain, prepend=0.0)
        out.append(x)
    return _edges(_level((out[0], out[1]), -37 + 8 * strength))


def shimmer_bed(dur: float, *, strength: float = 1.0, seed: int = 1) -> Stereo:
    """The night of an aurora: still, cold air, and glass that sings far away, in fifths, so that it goes with nearly any music."""
    np = _np()
    n = _size(dur)
    t = np.arange(n) / SR
    out = []
    for side in range(2):
        x = 0.5 * _noise(n, [(60, -10), (150, 0), (380, -8), (1200, -26), (6000, -50)], seed * 10 + side) * _drift(n, 1.9, 0.5, 1.0, seed + 2)
        for k, hz in enumerate((587.33, 880.0, 1174.66, 1760.0, 2637.02)):
            slow = _drift(n, 1.4 + 0.3 * k, 0.0, 1.0, seed * 7 + k + 20 * side) ** 2
            x += (0.34, 0.3, 0.2, 0.13, 0.07)[k] * slow * np.sin(2 * np.pi * hz * (1 + 0.0009 * (side - 0.5)) * t + 0.6 * np.sin(2 * np.pi * (3.1 + 0.4 * k) * t + side))
        out.append(x)
    return _edges(_level((out[0], out[1]), -40 + 6 * strength), 0.8, 0.8)


def birds_bed(dur: float, *, drops: float = 1.0, seed: int = 1) -> Stereo:
    """After the rain: some birds, and drops that still fall from the roofs."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed)
    out = [0.12 * _noise(n, [(80, -14), (250, 0), (700, -10), (3000, -32)], seed * 10 + side) for side in range(2)]

    def put(x: Any, at: float, pan: float, k: float) -> None:
        i = int(at * SR)
        if 0 <= i < n:
            for side in range(2):
                piece = x[:n - i] * k * math.sqrt(1 - pan if side == 0 else pan)
                out[side][i:i + len(piece)] += piece

    s = 0.35
    while s < dur - 0.3:                                                       # a bird says a few quick notes, always its own, and waits
        base, notes, pan = float(rng.uniform(2700, 4300)), int(rng.integers(2, 6)), float(rng.uniform(0.15, 0.85))
        for j in range(notes):
            long = float(rng.uniform(0.05, 0.11))
            t = np.arange(int(long * SR)) / SR
            glide = base * (1 + 0.16 * math.sin(2.1 * j + base)) * (1 + float(rng.uniform(-0.22, 0.28)) * t / long)
            put(np.sin(2 * np.pi * np.cumsum(glide) / SR) * np.sin(np.pi * t / long) ** 1.4, s + j * 0.125, pan, 0.55)
        s += notes * 0.125 + float(rng.uniform(0.45, 1.3))
    for _ in range(int(3.2 * drops * dur)):
        hz, t = float(rng.uniform(900, 2100)), np.arange(int(0.07 * SR)) / SR
        put(np.sin(2 * np.pi * (hz * t + hz * 5 * t * t)) * np.exp(-t * 62) * np.minimum(1, t * 2500), float(rng.uniform(0, dur)), float(rng.random()), float(rng.uniform(0.15, 0.6)))
    return _edges(_level((out[0], out[1]), -34))


def water_bed(dur: float, *, rush: float = 0.6, seed: int = 1) -> Stereo:
    """Water that runs and laps between walls. rush: 0 it stands still and laps, 1 it comes in with force."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed)
    out = []
    lap = _drift(n, 0.55, 0.35, 1.1, seed + 3)
    for side in range(2):
        s = seed * 10 + side
        x = _noise(n, [(50, -14), (130, -2), (300, 0), (700, -5), (1600, -11), (4000, -20), (12000, -38)], s) * (0.45 + 0.55 * lap) * (0.5 + 0.8 * rush)
        x += 0.5 * _noise(n, [(300, -36), (900, -5), (1700, 0), (3400, -7), (9000, -26)], s + 30) * lap ** 2 * _drift(n, 0.19, 0.3, 1.2, s + 7)
        for _ in range(int((9 + 22 * rush) * n / SR)):                          # bubbles: each one rises in tone as it closes
            at, hz, long = int(rng.integers(0, max(1, n - 5000))), float(rng.uniform(260, 1150)), float(rng.uniform(0.02, 0.075))
            t = np.arange(int(long * SR)) / SR
            x[at:at + len(t)] += float(rng.random()) ** 2 * 2.6 * np.sin(2 * np.pi * (hz * t + hz * 4.5 * t * t)) * np.sin(np.pi * t / long) ** 0.7 * np.exp(-t / long * 2)
        out.append(x)
    return _edges(_level((out[0], out[1]), -33 + 7 * rush))


def splash(*, size: float = 1.0, dur: float = 1.5, seed: int = 1) -> Stereo:
    """Something falls into the water: the slap, the hole that closes, and the drops that come back. size: 0.4 a stone, 1 a sign, 2 a car."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed)
    t = np.arange(n) / SR
    low = 150 / size ** 0.5
    out = []
    for side in range(2):
        s = seed * 10 + side
        x = 1.0 * _noise(n, [(90, -8), (260, 0), (900, -3), (2600, -8), (9000, -20)], s) * np.minimum(1, t * 900) * np.exp(-t * 17)
        x += 0.75 * _noise(n, [(300, -30), (1100, -4), (2600, 0), (6000, -5), (14000, -22)], s + 20) * _bump(n, 0.05, 0.12, 0.26 * size ** 0.4)
        x += 1.3 * np.sin(2 * np.pi * (low * t + 95 * np.clip(t - 0.09, 0, 0.3) ** 2 * 6)) * _bump(n, 0.07, 0.05, 0.1 * size ** 0.4)
        for _ in range(26):
            at, hz, m = float(rng.uniform(0.28, 0.95)), float(rng.uniform(700, 2600)), int(0.03 * SR)
            i, q = int(at * SR), np.arange(m) / SR
            if i + m < n:
                x[i:i + m] += float(rng.random()) ** 2 * 0.8 * math.exp(-2.2 * at) * np.sin(2 * np.pi * (hz * q + hz * 7 * q * q)) * np.exp(-q * 110)
        out.append(x)
    top = max(float(np.max(np.abs(x))) for x in out)
    return _edges((out[0] / top * 0.5, out[1] / top * 0.5), 0.001, 0.3)


def whoosh(*, dur: float = 1.3, seed: int = 1) -> Stereo:
    """The gust that takes something away, from one side to the other."""
    np = _np()
    n = _size(dur)
    t = np.arange(n) / SR
    env = _bump(n, 0.0, dur * 0.42, dur * 0.17)
    x = (_noise(n, [(120, -12), (330, 0), (800, -4), (2200, -16), (8000, -36)], seed) + 0.6 * np.clip(t / dur * 2, 0, 1) * _noise(n, [(500, -30), (1500, -3), (3000, 0), (7000, -12)], seed + 1)) * env
    pan = np.clip(0.15 + 0.7 * t / dur, 0, 1)
    top = float(np.max(np.abs(x)))
    return _edges((x / top * 0.36 * np.sqrt(1 - pan) * 1.2, x / top * 0.36 * np.sqrt(pan) * 1.2), 0.02, 0.2)


def nature_sound(w: Any, design: Any, start: float, dur: float | None, gain: float, indoors: bool | None = None) -> None:
    """The sound of a `Nature`; see `Weather.sound`."""
    dur = design.duration - start if dur is None else dur
    k, seed, kind = w.strength, w.seed, w.kind
    closed = w.indoors if indoors is None else indoors
    wall = through_wall if closed else (lambda x: x)
    _np()                                                                       # what is missing is said here, not when the video ends
    add = lambda at, make, g=1.0: design.track(start + at, make, gain=g * gain)
    gusts = [g for g in w._gusts() if g < dur] if kind in ("petals", "autumn") else []
    if kind == "snow":
        add(0, lambda: wall(snow_bed(dur, strength=min(1.0, k), seed=seed)))
    elif kind == "blizzard":
        add(0, lambda: wall(wind_bed(dur, strength=min(1.0, 0.75 * k), sand=0.45, seed=seed + 1)))
    elif kind == "fog":
        add(0, lambda: wall(wind_bed(dur, strength=0.12, seed=seed + 2)), 0.6)
    elif kind in ("petals", "autumn"):
        add(0, lambda: wall(leaves_bed(dur, strength=min(1.0, k), dry=1.0 if kind == "autumn" else 0.0, gusts=gusts, seed=seed)))
    elif kind == "aurora":
        add(0, lambda: wall(shimmer_bed(dur, strength=min(1.0, k), seed=seed)))
    elif kind == "rainbow":
        add(0, lambda: wall(birds_bed(dur, seed=seed)))
    else:
        level = w.level(dur)
        rises = isinstance(level, Anim) and level.value(dur) > level.value(0) + 0.1
        add(0, lambda: water_bed(dur, rush=0.75 if rises else 0.25, seed=seed))
        if k > 0.02:
            add(0, lambda: wall(rain_bed(dur, strength=min(1.0, k), seed=seed)), 0.8)
    for i, (at, land) in enumerate(w.moments()):
        if at < dur:
            add(land if kind == "flood" else at - 0.1, lambda i=i: splash(seed=seed + i) if kind == "flood" else whoosh(seed=seed + i), 1.0 if kind != "fog" else 0.5)


__all__ = ["birds_bed", "leaves_bed", "nature_sound", "shimmer_bed", "snow_bed", "splash", "water_bed", "whoosh"]
