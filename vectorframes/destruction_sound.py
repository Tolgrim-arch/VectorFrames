"""The sound of destruction, made here: explosions, fire, an earthquake, stones, cracks, a thing that breaks. It needs numpy, like the music. Normally through `Destruction.sound(design, start, dur)`.

    design.track(2.0, lambda: blast(size=1.2))                                  # one alone, in a SoundDesign
    design.track(0.0, lambda: fire_bed(6.0, strength=0.6), gain=0.8)
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from vectorframes.weather_sound import SR, TAIL, Stereo, _drift, _edges, _level, _noise, _np, _size


def _loud(out: Sequence[Any], lufs: float, head: float = 1.0) -> Stereo:
    """At this loudness, measured on its beginning, and never over 0.9."""
    np = _np()
    from vectorframes.music import loudness

    n = int(head * SR)
    g = 10 ** ((lufs - loudness(out[0][:n].tolist(), out[1][:n].tolist(), 0.2)) / 20)
    g = min(g, 0.9 / (max(float(np.max(np.abs(x))) for x in out) + 1e-9))
    return out[0] * g, out[1] * g


def blast(*, size: float = 1.0, dur: float = 3.2, seed: int = 1) -> Stereo:
    """One explosion: the blow, a body that goes down in pitch, air that tears, and the rumble that stays. A big one is lower and longer."""
    np = _np()
    n = _size(dur)
    t = np.arange(n) / SR
    k = size ** 0.4
    fall = 2 * np.pi * np.cumsum(42 / k + 130 / k * np.exp(-t * 13)) / SR
    body = np.tanh(2.6 * np.sin(fall) * np.exp(-t * 3.4 / k)) * np.minimum(1, t * 900)
    out = []
    for side in range(2):
        s = seed * 10 + side
        crack = _noise(n, [(80, -14), (400, -4), (1500, 0), (5000, -4), (12000, -16)], s) * (np.exp(-t * 30) + 0.22 * np.exp(-t * 7))
        roar = _noise(n, [(45, -6), (110, 0), (300, -2), (800, -9), (2500, -22), (8000, -44)], s + 20) * np.minimum(1, t / 0.03) * np.exp(-t * 1.9 / k) * _drift(n, 0.11, 0.55, 1.25, s + 30)
        out.append(np.tanh(1.25 * body + 0.85 * crack + 0.8 * roar))
    return _edges(_loud(out, -10.5 + 2 * min(1.0, size - 0.5)), 0.0008, min(0.8, dur * 0.4))


def fire_bed(dur: float, *, strength: float = 0.7, seed: int = 1) -> Stereo:
    """Fire: a low breath and the crackle of what burns, in bursts."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed)
    out = [_noise(n, [(60, -10), (140, 0), (380, -3), (900, -14), (3000, -26), (9000, -40)], seed * 10 + s) * _drift(n, 0.22, 0.6, 1.2, seed * 10 + 5) for s in range(2)]
    busy = _drift(n, 0.35, 0.0, 1.0, seed + 60)
    for _ in range(int((14 + 26 * strength) * n / SR)):
        at = int(rng.integers(0, max(1, n - 2400)))
        if rng.random() > busy[at]:
            continue
        ms, hz, loud, pan = float(rng.uniform(0.6, 5)), float(rng.uniform(700, 4200)), float(rng.random()) ** 2.2 * 9 + 0.6, float(rng.random())
        u = np.arange(2400) / SR
        x = loud * np.exp(-u * 1000 / ms) * (rng.standard_normal(2400) * 0.7 + np.sin(2 * np.pi * hz * u))
        out[0][at:at + 2400] += x * math.sqrt(1 - pan)
        out[1][at:at + 2400] += x * math.sqrt(pan)
    out = [4 * np.tanh(x / 4) for x in out]
    return _edges(_level((out[0], out[1]), -33 + 9 * strength))


def quake_bed(dur: float, *, power: float = 1.0, seed: int = 1) -> Stereo:
    """The ground that moves: a rumble in waves, bent so that a phone plays it, and everything that rattles on it."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed)
    t = np.arange(n) / SR
    env = np.clip(t / 0.4, 0, 1) * np.clip((n / SR - t) / 1.0, 0, 1)
    shake = 0.62 + 0.38 * np.sin(2 * np.pi * 5.3 * t + 1.7 * np.sin(2 * np.pi * 0.7 * t))
    out = []
    for side in range(2):
        s = seed * 10 + side
        low = np.tanh(1.6 * _noise(n, [(35, -6), (70, 0), (150, -1), (320, -8), (800, -22), (3000, -46)], s) * shake)
        rattle = _noise(n, [(300, -30), (900, -4), (1800, 0), (3600, -6), (9000, -26)], s + 40) * np.maximum(0, np.sin(2 * np.pi * 10.6 * t + side)) ** 6 * _drift(n, 0.18, 0.1, 1.0, s + 50)
        x = low + 0.5 * rattle
        for _ in range(int(7 * power * n / SR)):                                # things that knock
            at, hz = int(rng.integers(0, max(1, n - 6000))), float(rng.uniform(160, 620))
            u = np.arange(6000) / SR
            x[at:at + 6000] += float(rng.uniform(0.3, 1.5)) * np.exp(-u * 60) * np.sin(2 * np.pi * hz * u)
        out.append(x * env)
    return _edges(_level((out[0], out[1]), -23 + 5 * min(1.4, power)), 0.05, 0.5)


def rubble(hits: Sequence[tuple[float, float]], dur: float, *, seed: int = 1) -> Stereo:
    """Stones that land: (second, size from 0 to 1) of each blow. A large one is a thud, a small one clicks."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed)
    out = [np.zeros(n), np.zeros(n)]
    for at, size in hits:
        i, m = int(at * SR), int(0.22 * SR)
        if not 0 <= i < n - 10:
            continue
        m = min(m, n - i)
        u, hz, pan = np.arange(m) / SR, (900 - 700 * size) * float(rng.uniform(0.8, 1.25)), float(rng.uniform(0.2, 0.8))
        x = (0.25 + size) * (np.exp(-u * (90 - 55 * size)) * np.sin(2 * np.pi * hz * u * (1 - 0.6 * u)) + 0.9 * np.exp(-u * 130) * rng.standard_normal(m)) * np.minimum(1, u * 4000)
        out[0][i:i + m] += x * math.sqrt(1 - pan)
        out[1][i:i + m] += x * math.sqrt(pan)
    if not hits:
        return out[0], out[1]
    return _edges(_loud([np.tanh(x) for x in out], -17, dur), 0.001, 0.1)


def split(*, reach: float = 2.0, dur: float = 0.9, seed: int = 1) -> Stereo:
    """Stone that cracks: one dry blow and a run of small ones that follow the crack."""
    np = _np()
    n, rng = _size(dur), np.random.default_rng(seed)
    out = [np.zeros(n), np.zeros(n)]
    times = [0.0, *np.sort(0.42 * rng.random(int(14 + 7 * reach)) ** 1.4)]
    for k, at in enumerate(times):
        i, m = int(at * SR), min(3600, n - int(at * SR))
        u, pan = np.arange(m) / SR, 0.5 if not k else float(rng.random())
        x = (2.2 if not k else float(rng.uniform(0.2, 0.9))) * np.exp(-u * float(rng.uniform(90, 380))) * (rng.standard_normal(m) + 1.2 * np.sin(2 * np.pi * float(rng.uniform(260, 1500)) * u))
        out[0][i:i + m] += x * math.sqrt(1 - pan)
        out[1][i:i + m] += x * math.sqrt(pan)
    return _edges(_loud([np.tanh(x) for x in out], -16, 0.5), 0.0005, 0.2)


def scene_sound(d: Any, design: Any, start: float, dur: float | None, gain: float) -> None:
    """The sound of a `Destruction`; see `Destruction.sound`."""
    from vectorframes.rubble import debris

    dur = design.duration - start if dur is None else dur
    _np()                                                                       # what is missing is said here, not when the video ends
    lands = lambda **kw: [(f, min(1.0, s / 0.2)) for f, s in debris("x", **kw).hits]
    for i, e in enumerate(d.events):
        at, m, s = e.at or 0.0, e.more, d.seed * 7 + i
        if at >= dur:
            continue
        rest = dur - at
        until = min(dur, m["until"] + 0.8) if m.get("until") is not None else dur
        hits: list[tuple[float, float]] = []
        if e.kind == "explosion":
            design.track(start + at, lambda m=m, s=s, rest=rest: blast(size=m["size"], dur=min(3.6, rest + TAIL), seed=s), gain=gain)
            if m["stones"]:
                hits = lands(at=at, n=m["stones"], size=0.13 * m["size"] ** 0.5, power=m["size"] ** 0.5, seed=s)
        elif e.kind in ("fire", "smoke"):
            if e.kind == "fire":
                design.track(start + at, lambda m=m, s=s, long=until - at: fire_bed(long, strength=min(1.0, 0.35 + 0.25 * m["h"]), seed=s), gain=gain)
        elif e.kind == "debris":
            hits = lands(at=at, until=m["until"], fall=True, n=m["n"], size=m["size"], seed=s)
        elif e.kind == "cracks":
            design.track(start + at, lambda m=m, s=s: split(reach=m["reach"], seed=s), gain=gain)
        elif e.kind == "earthquake":
            long = min(rest, m["dur"] + 0.9)
            design.track(start + at, lambda m=m, s=s, long=long: quake_bed(long, power=m["power"], seed=s), gain=gain)
            if m["cracks"] and rest > 0.4:
                design.track(start + at + 0.35, lambda s=s: split(reach=2.6, seed=s), gain=0.8 * gain)
        if hits := [(t - at, z) for t, z in hits if t < dur]:
            design.track(start + at, lambda hits=hits, s=s: rubble(hits, max(t for t, _ in hits) + 0.4, seed=s), gain=0.75 * gain)
    for i, (_, at, _kw) in enumerate(d._breaks):
        if at < dur:
            blown = any(e.kind == "explosion" and -0.15 <= at - e.at <= 0.6 for e in d.events)
            if not blown:
                design.track(start + at, lambda i=i: split(reach=3.0, seed=d.seed + 50 + i), gain=0.9 * gain)
            fall = [(0.75 + 0.09 * k, 0.75 - 0.05 * k) for k in range(9)]
            design.track(start + at, lambda i=i, fall=fall: rubble(fall, 1.9, seed=d.seed + 60 + i), gain=0.8 * gain)
    for i, (_, at, kw) in enumerate(d._burns):
        if at < dur:
            long = min(dur - at, kw["dur"] + 0.5)
            design.track(start + at, lambda i=i, long=long: fire_bed(long, strength=0.75, seed=d.seed + 70 + i), gain=gain)


__all__ = ["blast", "fire_bed", "quake_bed", "rubble", "scene_sound", "split"]
