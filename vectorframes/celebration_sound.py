"""The sound of a celebration, made here: the pop of a cannon, papers in the air, a rocket that rises, its boom and its crackle, every coin that lands, the rustle of banknotes, a cash register. It needs numpy, like the music.
Normally through `Celebration.sound(design, start, dur)`; alone:

    design.track(1.2, boom(seed=2), gain=0.8)
    design.track(3.0, register())
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from vectorframes.weather_sound import SR, Stereo, _drift, _edges, _level, _noise, _np, through_wall

BOOM_LATE = 0.07                                                                # seconds from the flash to its boom: together for the viewer, and not a mistake


def _to(x: Stereo, peak: float) -> Stereo:
    np = _np()
    g = peak / (max(float(np.max(np.abs(x[0]))), float(np.max(np.abs(x[1])))) + 1e-9)
    return x[0] * g, x[1] * g


def _sides(pan: float) -> tuple[float, float]:
    a = (max(-1.0, min(1.0, pan)) * 0.7 + 1) * math.pi / 4
    return math.cos(a) * 1.2, math.sin(a) * 1.2


def pop(*, seed: int = 1) -> Stereo:
    """A cannon of confetti: a cork, a puff of air and the papers that open."""
    np = _np()
    n = int(1.3 * SR)
    t, out = np.arange(n) / SR, []
    cork = np.sin(2 * np.pi * (190 * t + 260 * (1 - np.exp(-t * 60)) / 60)) * np.exp(-t * 34)
    for side in range(2):
        puff = _noise(n, [(120, -8), (500, 0), (2200, -5), (9000, -20)], seed * 10 + side) * np.exp(-t * 26)
        wings = _noise(n, [(900, -30), (3000, -4), (6000, 0), (12000, -10)], seed * 10 + 5 + side) * np.exp(-t * 4.2) * np.minimum(1, t * 16) * _drift(n, 0.03, 0.2, 1.2, seed + side)
        out.append(1.0 * cork + 0.42 * puff + 0.075 * wings)
    return _edges(_to((out[0], out[1]), 0.5), 0.0008, 0.3)


def papers(dur: float, *, strength: float = 0.6, seed: int = 1) -> Stereo:
    """Papers that fall: hardly a whisper."""
    n, out = int(dur * SR), []
    for side in range(2):
        out.append(_noise(n, [(700, -40), (2600, -8), (5200, 0), (9000, -5), (16000, -24)], seed * 10 + side) * _drift(n, 0.06, 0.25, 1.2, seed * 10 + side) * _drift(n, 0.9, 0.5, 1.1, seed + 3))
    return _edges(_level((out[0], out[1]), -44 + 6 * strength), 0.5, 0.5)


def whistle(dur: float = 0.8, *, seed: int = 1) -> Stereo:
    """A rocket that goes up: air, and a thin note that rises and shakes."""
    np = _np()
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    hz = (900 + 150 * (seed % 5)) * (1 + 1.15 * u ** 0.8) + 26 * np.sin(2 * np.pi * 23 * t)
    note = np.sin(2 * np.pi * np.cumsum(hz) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(hz) / SR)
    env = np.minimum(1, t * 9) * (1 - u) ** 0.7 * (0.5 + 0.5 * u)
    out = [(0.5 * note + 0.35 * _noise(n, [(500, -20), (2000, -3), (4500, 0), (11000, -16)], seed * 10 + s)) * env for s in range(2)]
    return _edges(_to((out[0], out[1]), 0.085), 0.02, 0.04)


def boom(*, form: str = "peony", near: float = 0.7, seed: int = 1) -> Stereo:
    """A firework that opens: a blow in the chest that a phone also hears, its echo between the houses and, for some, the crackle of the sparks."""
    np = _np()
    n = int(2.6 * SR)
    t, rng, out = np.arange(n) / SR, np.random.default_rng(seed), []
    drop = np.sin(2 * np.pi * (52 * t + 70 * (1 - np.exp(-t * 22)) / 22)) * np.exp(-t * 7.5)
    for side in range(2):
        crack = _noise(n, [(90, -4), (240, 0), (700, -4), (2600, -12), (9000, -26)], seed * 10 + side) * np.exp(-t * 19)
        hall = _noise(n, [(60, -6), (150, 0), (420, -7), (1500, -20), (6000, -44)], seed * 10 + 4 + side) * np.minimum(1, t * 14) * np.exp(-t * 2.5)
        out.append(np.tanh(1.5 * drop + 0.85 * crack + 0.17 * hall))
    if form in ("crackle", "willow", "chrysanthemum", "word"):
        many, begin, long = (230, 0.55, 1.1) if form == "crackle" else (70, 0.35, 1.5)
        for _ in range(many):
            i = int((begin + long * float(rng.random()) ** 1.3) * SR)
            k = min(420, n - i)
            tick = rng.standard_normal(k) * np.exp(-np.arange(k) / rng.uniform(16, 60)) * rng.uniform(0.05, 0.30 if form == "crackle" else 0.13)
            left, right = _sides(float(rng.uniform(-1, 1)))
            out[0][i:i + k] += tick * left
            out[1][i:i + k] += tick * right
    return _edges(_to((out[0], out[1]), 0.36 + 0.3 * near), 0.001, 0.5)


def coin(*, pitch: float = 1.0, seed: int = 1) -> Stereo:
    """One coin on stone: the partials of a small disc, that are not in tune with each other."""
    np = _np()
    n = int(0.55 * SR)
    t, rng, x = np.arange(n) / SR, np.random.default_rng(seed), 0.0
    for hz, op, dies in ((2350, 0.5, 13), (3920, 1.0, 10), (5480, 0.7, 14), (7300, 0.45, 20), (9900, 0.22, 30)):
        x = x + op * np.sin(2 * np.pi * hz * pitch * float(rng.uniform(0.985, 1.015)) * t + float(rng.uniform(0, 6))) * np.exp(-t * dies)
    x = x * np.minimum(1, t * 2500) + 0.5 * rng.standard_normal(n) * np.exp(-t * 900)
    return _edges(_to((x, x), 0.5), 0.0004, 0.12)


def coins(dur: float, rings: Sequence[tuple[float, float, float]], *, most: float = 24, seed: int = 1) -> Stereo:
    """Coins that land at (second, side from -1 to 1, how near from 0 to 1). When too many land together only the nearest are heard: `most` in each second."""
    np = _np()
    n = int((dur + 0.6) * SR)
    kept, room = [], max(1, round(most / 4))
    for k in range(math.ceil(dur * 4)):
        now = sorted((r for r in rings if k / 4 <= r[0] < (k + 1) / 4), key=lambda r: -r[2])
        kept += now[:room]
    rng, voices = np.random.default_rng(seed), [coin(pitch=0.86 + 0.05 * k, seed=seed + k)[0] for k in range(9)]
    out = [np.zeros(n), np.zeros(n)]
    for t, pan, near in kept:
        i, one = int(t * SR), voices[int(rng.integers(0, len(voices)))]
        k = min(len(one), n - i)
        for ch, side in zip(out, _sides(pan), strict=True):
            ch[i:i + k] += one[:k] * side * (0.10 + 0.34 * near)
    top = max(float(np.max(np.abs(x))) for x in out)
    return (out[0] * 0.55 / top, out[1] * 0.55 / top) if top > 0.55 else (out[0], out[1])


def notes(dur: float, *, strength: float = 0.6, seed: int = 1) -> Stereo:
    """Banknotes in the air: paper that flaps, one here and one there."""
    np = _np()
    n, rng = int(dur * SR), np.random.default_rng(seed)
    out = [np.zeros(n), np.zeros(n)]
    for _ in range(max(1, round(dur * 16 * strength))):
        i, k = int(rng.uniform(0, max(0.01, dur - 0.3)) * SR), int(rng.uniform(0.10, 0.26) * SR)
        t = np.arange(k) / SR
        flap = _noise(k, [(300, -20), (1100, 0), (3200, -2), (8000, -14)], int(rng.integers(1, 9999))) * np.sin(np.pi * t * SR / k) ** 2 * (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(17, 34) * t))
        for ch, side in zip(out, _sides(float(rng.uniform(-1, 1))), strict=True):
            ch[i:i + k] += flap[:max(0, n - i)] * side * rng.uniform(0.2, 1)
    return _edges(_level((out[0], out[1]), -36 + 6 * strength), 0.2, 0.3)


def register(*, seed: int = 1) -> Stereo:
    """A cash register: the drawer, and the bell."""
    np = _np()
    n = int(1.5 * SR)
    t = np.arange(n) / SR
    x = 0.0
    for at, hz in ((0.0, 420), (0.075, 610)):                                    # ka
        u = np.clip(t - at, 0, None)
        x = x + (t >= at) * (0.6 * _noise(n, [(300, -6), (1500, 0), (5000, -6), (12000, -22)], seed + int(hz)) * np.exp(-u * 70) + 0.4 * np.sin(2 * np.pi * hz * u) * np.exp(-u * 45))
    u = np.clip(t - 0.17, 0, None)                                               # ching
    for hz, op, dies in ((2093, 1.0, 4.2), (2637, 0.8, 4.6), (4186, 0.5, 6), (5588, 0.35, 8), (7040, 0.2, 11)):
        x = x + (t >= 0.17) * 0.42 * op * np.sin(2 * np.pi * hz * u) * np.exp(-u * dies) * np.minimum(1, u * 1500)
    return _edges(_to((x, x), 0.42), 0.001, 0.4)


def place_sound(c: Any, design: Any, start: float, dur: float | None, gain: float) -> None:
    """The sound of a `Celebration`; see `Celebration.sound`."""
    from vectorframes.celebration import Paper
    from vectorframes.fireworks import RISE
    from vectorframes.money import Bills, Coins

    if not c.crowds and c.show is None:
        raise ValueError("call sound() after over() or around(): only then it is known when each coin lands and each rocket opens")
    dur = design.duration - start if dur is None else dur
    _np()
    k, seed = min(1.0, c.strength), c.seed
    wall = through_wall if c.indoors else (lambda x: x)
    for i, crowd in enumerate(c.crowds):
        if isinstance(crowd, Paper):
            for t in crowd.pops:
                design.track(start + t, lambda t=t: pop(seed=seed + round(t * 10)), gain=gain)
            design.track(start, lambda: papers(dur, strength=k, seed=seed), gain=gain)
        elif isinstance(crowd, Coins):
            design.track(start, lambda crowd=crowd: coins(dur, [r for r in crowd.rings if r[0] < dur], seed=seed), gain=0.8 * gain)
        elif isinstance(crowd, Bills):
            design.track(start, lambda i=i: notes(dur, strength=k, seed=seed + i), gain=gain)
    for _, _, at, _ in c._things:
        if at < dur:
            design.track(start + at - 0.02, (lambda at=at: pop(seed=seed + 40 + round(at))) if c.kind in ("confetti", "party") else (lambda: register(seed=seed)), gain=gain)
    for s in c.show.shells if c.show else ():
        if s.at < dur:
            if s.at >= 0.3:
                rise = min(RISE, s.at)
                design.track(start + s.at - rise, lambda s=s, rise=rise: wall(whistle(rise * 0.95, seed=s.seed)), gain=gain)
            design.track(start + s.at + BOOM_LATE, lambda s=s: wall(boom(form=s.form, near=min(1.0, s.r / 500), seed=s.seed)), gain=gain)


__all__ = ["boom", "coin", "coins", "notes", "papers", "place_sound", "pop", "register", "whistle"]
