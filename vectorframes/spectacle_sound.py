"""The sound of the great events, made here: a stone that comes and falls, a mountain that bursts, a wave, a sky that goes dark, things that float and fall. It needs numpy, like the music. Normally through `spectacle(...).sound(design, start, dur)`.

    design.track(2.0, lambda: boom(size=1.0))                                  # one piece alone, in a SoundDesign: its blow is at its beginning
    design.track(0.5, lambda: incoming(1.5))                                   # something that comes: the blow is at its end, 1.5 s later
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

from vectorframes.weather_sound import SR, TAIL, Stereo, _drift, _edges, _level, _noise, _np, _size, through_wall, thunder


def _curve(n: int, fn: Callable[[float], float], start: float = 0.0) -> Any:
    """A level written as a function of the seconds of the scene, for each sample."""
    np = _np()
    ts = np.arange(0, n / SR + 0.02, 0.01)
    return np.interp(np.arange(n) / SR, ts, [max(0.0, float(fn(start + float(t)))) for t in ts])


def _tone(hz: Any) -> Any:
    """A sine whose pitch may change: hz for each sample."""
    np = _np()
    return np.sin(2 * np.pi * np.cumsum(hz) / SR)


def _peak(x: Stereo, top: float = 0.89) -> Stereo:
    np = _np()
    g = min(1.0, top / max(1e-9, float(np.max(np.abs(x[0]))), float(np.max(np.abs(x[1])))))
    return x[0] * g, x[1] * g


def boom(*, size: float = 1.0, dur: float = 4.0, seed: int = 1) -> Stereo:
    """A great blow: a crack, a deep note that falls, air that moves, and the rumble that stays. size: 0.4 a door, 1 a mountain."""
    np = _np()
    n = _size(dur)
    t = np.arange(n) / SR
    deep = np.tanh(2.4 * _tone(34 + 78 * np.exp(-t * 5.5)) * np.exp(-t * (2.3 / size)))      # bent, so that a phone plays its harmonics
    out = []
    for side in range(2):
        s = seed * 10 + side
        crack = _noise(n, [(80, -10), (400, 0), (2200, -3), (7000, -10), (14000, -24)], s) * np.exp(-t * 17)
        air = _noise(n, [(50, -4), (120, 0), (420, -5), (1300, -14), (5000, -34)], s + 20) * np.exp(-t * 2.6 / size) * (1 - np.exp(-t * 60))
        tail = _noise(n, [(40, -5), (90, 0), (220, -4), (600, -18), (2500, -44)], s + 40) * np.exp(-t * 0.9 / size) * _drift(n, 0.35, 0.45, 1.2, s + 60) * np.clip(t / 0.25, 0, 1)
        out.append(np.tanh(0.75 * crack + 0.95 * deep + 0.62 * air + 0.40 * tail))
    return _edges(_peak(_level((out[0], out[1]), -15)), 0.002, min(1.2, dur * 0.4))


def incoming(dur: float, *, seed: int = 1, tone: float = 1.0) -> Stereo:
    """Something that falls from the sky, until the blow at its end: a roar that grows, fire that tears the air, and a note that comes down. tone: how much of the note."""
    np = _np()
    n = _size(dur)
    t = np.arange(n) / SR
    u = t / (n / SR)
    grow = u ** 2.2
    note = _tone(980 * np.exp(-1.25 * u ** 1.4) * (1 + 0.012 * np.sin(2 * np.pi * 7 * t)))
    out = []
    for side in range(2):
        s = seed * 10 + side
        low = _noise(n, [(60, -6), (140, 0), (400, -3), (1100, -14), (5000, -40)], s) * grow
        high = _noise(n, [(300, -30), (900, -8), (2100, 0), (5000, -5), (11000, -20)], s + 10) * u ** 3.4
        torn = 1 + 0.45 * _drift(n, 0.035, -1.0, 1.0, s + 30)                    # the flame flaps
        pan = 0.75 + 0.25 * (u if side else 1 - u)
        out.append(np.tanh(1.1 * low * torn + 0.75 * high * torn + 0.16 * tone * note * grow) * pan)
    return _edges(_peak(_level((out[0], out[1]), -18)), 0.05, 0.02)


def rumble(dur: float, force: Callable[[float], float], *, seed: int = 1, lufs: float = -23) -> Stereo:
    """The ground: as strong as force(t) says at each second, 1 at the most."""
    np = _np()
    n = _size(dur)
    env = _curve(n, force)
    out = []
    for side in range(2):
        s = seed * 10 + side
        x = _noise(n, [(38, -6), (75, 0), (150, -1), (320, -8), (900, -24), (4000, -50)], s) * _drift(n, 0.13, 0.55, 1.25, s + 5)
        rattle = _noise(n, [(300, -30), (900, -6), (1900, 0), (3600, -8), (9000, -30)], s + 9) * np.maximum(0, _drift(n, 0.045, -1.0, 1.0, s + 7)) ** 2
        out.append(np.tanh(1.5 * x * env ** 0.8) + 0.10 * rattle * env ** 1.4)
    top = max(0.05, float(np.max(env)))
    return _edges(_peak(_level((out[0], out[1]), lufs + 8 * math.log10(min(1.0, top)))), 0.2, 0.4)


def lava(dur: float, *, seed: int = 1) -> Stereo:
    """Fire that is thrown up without rest: it blows, spits and crackles."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed + 90)
    out = []
    for side in range(2):
        s = seed * 10 + side
        x = _noise(n, [(70, -8), (180, 0), (500, -4), (1600, -12), (6000, -26)], s) * _drift(n, 0.22, 0.45, 1.25, seed + 2)
        for _ in range(int(16 * n / SR)):
            i, long = int(rng.integers(0, max(1, n - 3000))), int(rng.integers(200, 2600))
            x[i:i + long] += rng.uniform(0.6, 2.6) * _noise(max(long, 64), [(300, -14), (1400, 0), (4500, -6), (9000, -20)], int(rng.integers(1 << 30)))[:long] * np.exp(-np.arange(long) / long * 5)
        out.append(x)
    return _edges(_level((out[0], out[1]), -28), 0.15, 0.4)


def surge(dur: float, height: Callable[[float], float], *, seed: int = 1) -> Stereo:
    """A mass of water: height(t) from 0, far, to 1, over us. It is deep from far, and near it also hisses."""
    np = _np()
    n = _size(dur)
    env = _curve(n, height)
    out = []
    for side in range(2):
        s = seed * 10 + side
        low = _noise(n, [(45, -7), (100, 0), (260, -2), (700, -10), (2500, -30)], s) * _drift(n, 0.5, 0.75, 1.15, s + 5)
        mid = _noise(n, [(150, -20), (500, 0), (1300, -3), (3000, -10), (9000, -26)], s + 10) * _drift(n, 0.28, 0.6, 1.25, s + 6)
        hiss = _noise(n, [(1500, -24), (4000, 0), (9000, -4), (15000, -18)], s + 20) * _drift(n, 0.16, 0.5, 1.25, s + 7)
        out.append(np.tanh(1.0 * low * env ** 0.9 + 0.75 * mid * env ** 1.7 + 0.30 * hiss * env ** 2.4))
    return _edges(_peak(_level((out[0], out[1]), -15)), 0.3, 0.35)


def under_water(dur: float, *, seed: int = 1) -> Stereo:
    """What is heard with the head under the water: almost nothing, deep, and bubbles."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed + 50)
    out = [_noise(n, [(40, -4), (90, 0), (200, -6), (420, -20), (1200, -50)], seed * 10 + side) * _drift(n, 0.8, 0.6, 1.1, seed + side) for side in range(2)]
    for _ in range(int(7 * n / SR) + 3):
        long = int(rng.uniform(0.04, 0.11) * SR)
        i, hz, pan, t = int(rng.integers(0, max(1, n - long))), float(rng.uniform(260, 800)), float(rng.uniform(0.2, 0.8)), np.arange(long) / SR
        x = np.sin(2 * np.pi * (hz * t + hz * 5.5 * t * t)) * np.exp(-t * 38) * np.minimum(1, t * 500) * float(rng.uniform(0.5, 1.6))
        out[0][i:i + long] += x * math.sqrt(1 - pan)
        out[1][i:i + long] += x * math.sqrt(pan)
    return _edges(_level((out[0], out[1]), -29), 0.25, 0.4)


def _choir(n: int, notes: tuple[float, ...], seed: int) -> list[Any]:
    """Notes that shine without a beginning: each one is three sines that are almost the same."""
    np = _np()
    t, rng = np.arange(n) / SR, np.random.default_rng(seed)
    out = [np.zeros(n), np.zeros(n)]
    for k, hz in enumerate(notes):
        for side in range(2):
            for d in (-0.0035, 0.0, 0.0042):
                out[side] += np.sin(2 * np.pi * hz * (1 + d * (1 if side else -1)) * t + rng.uniform(0, 6.28)) / (1 + 0.55 * k) * (1 + 0.3 * np.sin(2 * np.pi * (0.13 + 0.05 * k) * t + side))
    return out


def darkness(dur: float, cover: Callable[[float], float], *, seed: int = 1) -> Stereo:
    """A light that goes: a low chord and air that swell as much as cover(t) says, from 0 to 1."""
    np = _np()
    n = _size(dur)
    env = _curve(n, cover)
    a = _choir(n, (110.0, 164.81, 220.0, 329.63, 493.88), seed)
    out = [np.tanh(0.5 * a[s]) * (0.10 + 0.90 * env ** 1.3) + 0.22 * _noise(n, [(120, -20), (400, -4), (900, 0), (2400, -14), (8000, -40)], seed * 10 + s) * env * _drift(n, 1.1, 0.5, 1.1, seed + s) for s in range(2)]
    return _edges(_level((out[0], out[1]), -24), 0.5, 0.6)


def toll(*, hz: float = 55.0, dur: float = 4.0, seed: int = 1) -> Stereo:
    """The moment in which all is covered: one deep stroke, with a light that rings over it."""
    np = _np()
    n = _size(dur)
    t = np.arange(n) / SR
    low = np.tanh(1.9 * _tone(hz * (1 + 0.5 * np.exp(-t * 22))) * np.exp(-t * 1.5))
    out = []
    for side in range(2):
        ring = sum(np.sin(2 * np.pi * hz * m * (1 + 0.0012 * side) * t + m) * np.exp(-t * k) * v for m, k, v in ((8.0, 1.1, 0.16), (11.98, 1.5, 0.11), (16.02, 1.9, 0.08), (24.1, 2.8, 0.05)))
        out.append(low + ring * np.minimum(1, t * 90))
    return _edges(_peak(_level((out[0], out[1]), -19)), 0.003, 1.0)


def floating(dur: float, up: Callable[[float], float], *, seed: int = 1) -> Stereo:
    """Weight that is lost: a note that climbs with up(t), from 0 to 1, and stays trembling in the air."""
    np = _np()
    n = _size(dur)
    env = _curve(n, up)
    t = np.arange(n) / SR
    out = []
    for side in range(2):
        climb = _tone(92 * 2 ** (1.0 * env + 0.012 * np.sin(2 * np.pi * (0.7 + 0.1 * side) * t))) + 0.5 * _tone(92 * 1.5 * 2 ** (1.0 * env + 0.010 * np.sin(2 * np.pi * 0.9 * t + side))) + 0.28 * _tone(92 * 4 * 2 ** (1.0 * env + 0.008 * np.sin(2 * np.pi * 1.3 * t + 2 * side)))
        air = _noise(n, [(300, -30), (1200, -5), (2600, 0), (6000, -10), (12000, -28)], seed * 10 + side)
        out.append(np.tanh(0.9 * climb) * env ** 0.6 * (0.85 + 0.15 * np.sin(2 * np.pi * 3.1 * t + side)) + 0.12 * air * env)
    return _edges(_level((out[0], out[1]), -24), 0.05, 0.3)


def thud(*, hard: float = 0.7, seed: int = 1) -> Stereo:
    """Something of wood or metal that falls on the floor. hard: 0 a book, 1 a cupboard."""
    np = _np()
    n = int(0.7 * SR)
    t, rng = np.arange(n) / SR, np.random.default_rng(seed)
    hz = float(rng.uniform(70, 130)) * (1.5 - 0.6 * hard)
    body = np.tanh(1.8 * _tone(hz * (1 + 0.8 * np.exp(-t * 45))) * np.exp(-t * (17 - 7 * hard)))
    board = sum(np.sin(2 * np.pi * float(rng.uniform(260, 1500)) * t) * np.exp(-t * float(rng.uniform(28, 60))) for _ in range(5)) * 0.16
    out = [body + board + 0.5 * _noise(n, [(150, -8), (500, 0), (2200, -6), (8000, -22)], seed * 10 + s) * np.exp(-t * 48) for s in range(2)]
    pan = float(rng.uniform(0.3, 0.7))
    return _edges(_peak((out[0] * math.sqrt(1 - pan) * (0.35 + 0.4 * hard), out[1] * math.sqrt(pan) * (0.35 + 0.4 * hard))), 0.001, 0.15)


def event_sound(e: Any, design: Any, start: float, dur: float, gain: float, indoors: bool) -> None:
    """The sound of a `Spectacle`; see `Spectacle.sound`. What comes is heard before, and the blow falls on its frame."""
    _np()                                                                       # what is missing is said here, not when the video ends
    wall, at, seed = through_wall if indoors else (lambda x: x), e.at, e.seed
    hit = at < dur
    left = lambda s, most: max(0.6, min(most, dur - s + TAIL))                   # a blow may go on into the next scene
    if e.kind == "eclipse":
        design.track(start, lambda: wall(darkness(dur, e.covered, seed=seed)), gain=gain)
        if hit:
            design.track(start + at, lambda: wall(toll(dur=left(at, 4.5), hz=49.0 if e.red else 55.0, seed=seed)), gain=gain)
    elif e.kind == "zero-gravity":
        end = min(dur, e.until if e.until is not None else dur)
        if hit and end - at > 0.5:
            smooth = lambda t: 1 - math.exp(-1.1 * max(0.0, t))
            design.track(start + at, lambda: floating(end - at + 0.25, lambda t: smooth(t) if t < end - at - 0.15 or e.until is None else smooth(t) * max(0.0, (end - at + 0.25 - t) / 0.4), seed=seed), gain=gain)
        last = -1.0
        for i, (s, hard) in enumerate(e.landings(dur)):
            if s - last > 0.05:                                                # two at once are one
                design.track(start + s, lambda i=i, hard=hard: thud(hard=hard, seed=seed * 50 + i), gain=gain)
                last = s
    elif e.kind == "meteor":
        far = 0.0 if e.near or e.word is not None else 0.12                    # it is seen before it is heard
        first = max(0.0, at + far - max(0.7, e.into))
        design.track(start + first, lambda: wall(incoming(at + far - first, seed=seed)), gain=gain)
        if hit:
            big = 0.7 if e.word is not None else min(1.4, 0.85 + 0.25 * e.size)
            design.track(start + at + far, lambda: wall(boom(size=big, dur=left(at, 5.0), seed=seed)), gain=gain)
    elif e.kind == "volcano":
        design.track(start, lambda: wall(rumble(dur, e.force, seed=seed)), gain=gain)
        if hit and not e.sleeps:
            design.track(start + at + 0.06, lambda: wall(boom(size=1.2, dur=left(at, 5.0), seed=seed)), gain=gain)
            if e.lava and dur - at > 0.8:
                design.track(start + at + 0.3, lambda: wall(lava(dur - at - 0.3, seed=seed)), gain=gain)
            for i, s in enumerate(e.strikes(dur)):
                design.track(start + s + 0.2, lambda i=i, s=s: wall(thunder(near=0.45, dur=left(s, 3.2), seed=seed * 5 + i)), gain=0.55 * gain)
    elif e.kind == "tsunami":
        full = e.covered
        end = dur if full is None else min(dur, full + 0.35)
        design.track(start, lambda: wall(surge(end, e.roar, seed=seed)), gain=gain)
        if e.breaks and at + 0.5 * e.run < dur:
            design.track(start + at + 0.5 * e.run, lambda: wall(boom(size=0.9, dur=left(at, 3.5), seed=seed + 3)), gain=0.6 * gain)
        if full is not None and dur - full > 0.4:
            design.track(start + full, lambda: under_water(dur - full, seed=seed), gain=gain)


__all__ = ["boom", "darkness", "event_sound", "floating", "incoming", "lava", "rumble", "surge", "thud", "toll", "under_water"]
