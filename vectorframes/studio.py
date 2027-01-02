"""The instruments and the mixing desk of `music.Score`: notes in, stereo out. Needs numpy. Deterministic.

Every instrument is synthesized (no samples, no licences). The desk places each one in the stereo field, sends it to a shared
room and echo, lets the kick push the rest back, keeps chosen silences dry and empty, and sets the loudness.
"""

from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from vectorframes.pulse import synth

SR = synth.SR
TARGET_LUFS = -20.0


def _t(sec: float) -> np.ndarray:
    return np.arange(max(8, int(sec * SR))) / SR


def _adsr(n: int, attack: float, decay: float, sustain: float, release: float) -> np.ndarray:
    """An envelope over a note that already includes its release at the end."""
    t = np.arange(n) / SR
    held = max(0.0, n / SR - release)
    e = sustain + (1 - sustain) * np.exp(-4.6 * np.maximum(t - attack, 0) / max(decay, 1e-3))
    e = np.where(t < attack, t / max(attack, 1e-4), e)
    return e * np.clip((n / SR - t) / max(min(release, n / SR - 1e-4), 1e-4), 0, 1) if held >= 0 else e


def _saws(hz: float, t: np.ndarray, cents: tuple[float, ...], phase: float, top: float) -> np.ndarray:
    return sum(synth.wave("saw", hz * 2 ** (c / 1200) * t + (phase + i * 0.37) % 1, top / hz) for i, c in enumerate(cents)) / len(cents)


# ----------------------------------------------------------------------------- pitched instruments: (hz, seconds, velocity, side) -> mono
def _pad(hz, sec, vel, side):
    t = _t(sec + 0.6)
    x = _saws(hz, t, (-9 + 2 * side, 3 * side, 8 + side), 0.21 * (side + 2), 5000)
    dark, bright = synth.band(x, 110, 1400, 0.5), synth.band(x, 110, 4200, 0.6)
    open_ = 0.25 + 0.3 * vel + 0.2 * np.sin(math.tau * (0.11 * t) + side)
    return (dark * (1 - open_) + bright * open_) * _adsr(len(t), min(0.5, sec * 0.3), 1.0, 0.85, 0.6)


def _strings(hz, sec, vel, side):
    t = _t(sec + 0.3)
    vib = 0.0035 * np.sin(math.tau * (5.1 + 0.3 * side) * t) * np.clip((t - 0.2) * 3, 0, 1)
    ph = np.cumsum(1 + vib) / SR
    x = _saws(hz, ph, (-7, 4 * side, 7), 0.13 * (side + 2), 6500)
    return synth.band(x, 160, 2000 + 2600 * vel, 0.6) * _adsr(len(t), min(0.14, sec * 0.3), 0.6, 0.8, 0.3)


def _epiano(hz, sec, vel, side):
    t = _t(min(sec + 0.25, 4.0))
    index = (0.6 + 1.6 * vel) * np.exp(-t * 3.5) + 0.25
    x = np.sin(math.tau * hz * t + index * np.sin(math.tau * hz * t))
    x += 0.16 * vel * np.sin(math.tau * hz * 14 * t) * np.exp(-t * 40) * (hz * 14 < 18000)
    x += 0.25 * np.sin(math.tau * hz * 1.002 * t + 0.4 * np.sin(math.tau * hz * t))
    x *= 1 + 0.07 * np.sin(math.tau * 4.6 * t + side)
    return x * _adsr(len(t), 0.004, 2.2 * (220 / hz) ** 0.3, 0.08, 0.2)


def _marimba(hz, sec, vel, side):
    t = _t(0.9)
    x = np.sin(math.tau * hz * t) * np.exp(-t * 6 * (hz / 220) ** 0.3)
    for ratio, level, fall in ((3.93, 0.32, 24), (9.2, 0.1, 60)):
        if hz * ratio < 17000:
            x += level * (0.5 + vel) * np.sin(math.tau * hz * ratio * t) * np.exp(-t * fall)
    k = int(0.02 * SR)
    x[:k] += 0.2 * vel * synth.band(np.random.default_rng(3).uniform(-1, 1, k), 600, 3500) * np.linspace(1, 0, k)
    return x * _adsr(len(t), 0.002, 9, 1, 0.2)


def _bell(hz, sec, vel, side):
    t = _t(2.2)
    x = np.sin(math.tau * hz * t + (0.7 + vel) * np.exp(-t * 4) * np.sin(math.tau * hz * 3.5 * t)) * np.exp(-t * 2.0)
    for ratio, level, fall in ((2.0, 0.25, 3.0), (2.99, 0.18, 4.5), (5.43, 0.07, 9)):
        if hz * ratio < 17000:
            x += level * np.sin(math.tau * hz * ratio * t + side) * np.exp(-t * fall)
    return x * _adsr(len(t), 0.002, 9, 1, 0.4)


def _pluck(hz, sec, vel, side):
    t = _t(min(sec + 0.15, 1.2) + 0.1)
    x = np.zeros_like(t)
    for h in range(1, min(16, int(9000 / hz)) + 1):
        x += np.sin(math.pi * h * 0.18) / h * np.sin(math.tau * h * hz * (1 + 0.0004 * h) * t) * np.exp(-t * (3.0 + h * h * (0.5 - 0.3 * vel)))
    k = int(0.008 * SR)
    x[:k] += 0.25 * vel * synth.band(np.random.default_rng(5).uniform(-1, 1, k), 1500, 6000) * np.linspace(1, 0, k)
    return x * _adsr(len(t), 0.0015, 9, 1, 0.1)


def _bass(hz, sec, vel, side):
    t = _t(sec + 0.05)
    body = synth.wave("saw", hz * t, 2600 / hz)
    lo, hi = synth.band(body, 0, 320, 0.5), synth.band(body, 0, 900 + 900 * vel, 0.5)
    m = np.exp(-t * 7)
    x = 0.55 * np.sin(math.tau * hz * t) + 0.75 * (hi * m + lo * (1 - m))
    return np.tanh(1.6 * x) * _adsr(len(t), 0.004, 0.8, 0.7, 0.06)


def _bass_pluck(hz, sec, vel, side):
    t = _t(min(sec, 0.6) + 0.08)
    body = synth.wave("saw", hz * t, 3500 / hz) + 0.5 * synth.wave("square", hz * 0.999 * t, 2500 / hz)
    m = np.exp(-t * 16)
    x = 0.45 * np.sin(math.tau * hz * t) + 0.65 * (synth.band(body, 0, 2400, 0.5) * m + synth.band(body, 0, 260, 0.5) * (1 - m))
    return np.tanh(1.7 * x) * _adsr(len(t), 0.002, 0.45, 0.25, 0.07)


def _chip(hz, sec, vel, side):
    t = _t(sec + 0.04)
    return synth.wave("pulse", hz * t + 0.0015 * np.sin(math.tau * 6 * t) * np.clip(t * 5 - 0.6, 0, 1) * hz / 6, 9000 / hz) * _adsr(len(t), 0.002, 0.25, 0.55, 0.04)


def _chip_soft(hz, sec, vel, side):
    t = _t(sec + 0.1)
    return synth.wave("triangle", hz * t + 0.07 * side, 8000 / hz) * _adsr(len(t), 0.01, 0.5, 0.7, 0.1)


def _whistle(hz, sec, vel, side):
    t = _t(sec + 0.1)
    vib = 0.008 * np.sin(math.tau * 5.4 * t) * np.clip((t - 0.15) * 4, 0, 1)
    scoop = 1 - 0.03 * np.exp(-t * 30)
    ph = np.cumsum(hz * scoop * (1 + vib)) / SR
    breath = synth.band(np.random.default_rng(9).uniform(-1, 1, len(t)), hz * 0.9, hz * 1.15, 0.1)
    return (np.sin(math.tau * ph) + 0.08 * np.sin(math.tau * 2 * ph) + 0.35 * breath) * _adsr(len(t), 0.04, 0.6, 0.85, 0.1)


def _piano(hz, sec, vel, side):
    """A bright upright, as in house and city pop."""
    t = _t(min(sec + 0.35, 3.0))
    x = np.zeros_like(t)
    for h in range(1, min(14, int(9500 / hz)) + 1):
        f = hz * h * math.sqrt(1 + 0.0004 * h * h)
        x += (0.9 ** h / h**0.7) * (0.55 + 0.45 * vel if h > 3 else 1) * np.sin(math.tau * f * t + h * 0.7) * np.exp(-t * (1.6 + 0.75 * h)) * (1 + 0.25 * np.sin(math.tau * 0.7 * h * t))
    k = int(0.012 * SR)
    x[:k] += 0.35 * vel * synth.band(np.random.default_rng(7).uniform(-1, 1, k), 900, 4500) * np.linspace(1, 0, k)
    return x * _adsr(len(t), 0.0015, 9, 1, 0.12)


def _brass(hz, sec, vel, side):
    """A small section that opens with the attack: stabs of funk."""
    t = _t(sec + 0.12)
    x = _saws(hz * 1.0, t - 0.0006 * np.exp(-t * 40), (-6, 5 * side, 6), 0.17 * (side + 2), 7000)
    dark, bright = synth.band(x, 120, 900, 0.5), synth.band(x, 120, 2600 + 2600 * vel, 0.6)
    open_ = np.clip(t / 0.035, 0, 1) * np.exp(-t * 3.2) * 0.75 + 0.2
    return np.tanh(1.4 * (dark * (1 - open_) + bright * open_)) * _adsr(len(t), 0.012, 0.5, 0.7, 0.1)


def _steel(hz, sec, vel, side):
    """A steel drum: sun and sea."""
    t = _t(1.1)
    x = np.sin(math.tau * hz * t + 0.5 * np.exp(-t * 30)) * np.exp(-t * 3.6)
    for ratio, level, fall, late in ((2.0, 0.62, 4.2, 0.012), (3.01, 0.34, 6.5, 0.006), (4.02, 0.2, 9, 0.0), (5.4, 0.08, 16, 0.0)):
        if hz * ratio < 16000:
            x += level * np.sin(math.tau * hz * ratio * t) * np.exp(-t * fall) * np.clip(t / max(late, 1e-4), 0, 1) * (1 + 0.12 * np.sin(math.tau * 6.5 * t + side))
    k = int(0.01 * SR)
    x[:k] += 0.22 * vel * synth.band(np.random.default_rng(11).uniform(-1, 1, k), 1200, 5000) * np.linspace(1, 0, k)
    return x * _adsr(len(t), 0.002, 9, 1, 0.25)


def _super(hz, sec, vel, side):
    """Seven saws side by side: the wide lead of a chorus."""
    t = _t(sec + 0.16)
    x = _saws(hz, t, (-19, -11, -4, 0, 5, 12, 18), 0.11 * (side + 3), 9000)
    return synth.band(x, 180, 3800 + 4200 * vel, 0.6) * _adsr(len(t), 0.006, 0.7, 0.75, 0.14)


# keyboards: what a hand plays. `vectorframes/keyboard.py` plays written notes on them
def _strings_of(hz, t, vel, *, tilt, damp, stiff, knock, hammer):
    """Struck strings: partials a little sharp, three strings almost in tune (so the note falls fast and then sings), and the knock of the hammer."""
    low = math.log2(hz / 261.63)                                         # octaves from the middle C: high notes are poorer and die sooner
    count = max(1, min(28, int(11000 / hz)))
    bright = tilt * (0.72 + 0.28 * vel) ** (1 + 0.5 * max(0, low))
    x = np.zeros_like(t)
    for h in range(1, count + 1):
        f = hz * h * math.sqrt(1 + stiff * 2 ** (1.1 * low) * h * h)
        if f > 15000:
            break
        level = bright ** (h - 1) / h**0.55 * (0.25 + abs(math.sin(math.pi * h * hammer)))
        fall = damp * 2 ** (0.75 * low) * (1 + 0.32 * (h - 1))
        for cents, share in ((0, 0.5), (0.9, 0.3), (-1.3, 0.2)):
            x += level * share * np.sin(math.tau * f * 2 ** (cents / 1200) * t + h * 1.3) * (0.62 * np.exp(-t * fall * 3.2) + 0.38 * np.exp(-t * fall * 0.62))
    k = min(len(t), int(0.06 * SR))
    wood = synth.band(np.random.default_rng(13).uniform(-1, 1, k), 120, 1100 + 1900 * vel, 0.5) * np.exp(-t[:k] * 75)
    x[:k] += knock * (0.35 + vel) * wood
    return x


def _grand(hz, sec, vel, side):
    """A concert grand: deep, it rings as long as the key is held."""
    t = _t(min(sec + 0.32, 9.0))
    return _strings_of(hz, t, vel, tilt=0.88, damp=0.95, stiff=0.00035, knock=0.5, hammer=0.123) * _adsr(len(t), 0.0015, 9, 1, 0.3)


def _felt(hz, sec, vel, side):
    """An upright with felt over the strings: near, soft, with the wood of the keys."""
    t = _t(min(sec + 0.45, 7.0))
    return _strings_of(hz, t, vel * 0.6, tilt=0.52, damp=1.3, stiff=0.0005, knock=0.9, hammer=0.16) * _adsr(len(t), 0.007, 9, 1, 0.42)


def _synth_keys(hz, sec, vel, side):
    """The electronic keyboard of the eighties: a glassy attack over two warm saws."""
    t = _t(min(sec + 0.35, 6.0))
    glass = np.sin(math.tau * hz * t + (0.5 + 1.5 * vel) * np.exp(-t * 7) * np.sin(math.tau * hz * 2 * t))
    if hz * 7 < 16000:
        glass += 0.3 * vel * np.sin(math.tau * hz * 7 * t) * np.exp(-t * 16)
    warm = _saws(hz, t, (-7, 2 * side, 7), 0.19 * (side + 2), 6000)
    warm = synth.band(warm, 120, 900 + 500 * vel, 0.5) + 0.5 * synth.band(warm, 120, 4200, 0.5) * np.exp(-t * 5)
    return (0.75 * glass * np.exp(-t * 1.3) + 0.6 * warm) * _adsr(len(t), 0.003, 1.6, 0.5, 0.3)


def _organ(hz, sec, vel, side):
    """An electric organ through its turning speaker: it never fades while the key is down."""
    t = _t(sec + 0.09)
    turn = math.tau * 6.3 * t + 1.6 * side
    x = np.zeros_like(t)
    for ratio, level in ((0.5, 0.55), (1, 1.0), (1.5, 0.45), (2, 0.6), (3, 0.32), (4, 0.22), (6, 0.08), (8, 0.12)):        # the drawbars
        if hz * ratio < 14000:
            x += level * np.sin(math.tau * hz * ratio * t + 0.0009 * hz * ratio * np.sin(turn))
    k = min(len(t), int(0.012 * SR))
    x[:k] += 0.5 * synth.band(np.random.default_rng(15).uniform(-1, 1, k), 800, 5000) * np.linspace(1, 0, k)                # the click of the contact
    return np.tanh((0.35 + 0.35 * vel) * x) * (1 + 0.13 * np.cos(turn)) * _adsr(len(t), 0.004, 9, 1, 0.07)


def _clav(hz, sec, vel, side):
    """A clavinet: the nasal, dry keyboard of funk."""
    t = _t(min(sec + 0.05, 3.0))
    x = synth.wave("pulse", hz * t, 9000 / hz)
    m = np.exp(-t * (9 - 4 * vel))
    x = synth.band(x, 250, 5200, 0.4) * m + synth.band(x, 200, 1300, 0.4) * (1 - m) * 0.8
    return np.tanh(1.5 * x) * _adsr(len(t), 0.001, 1.1, 0.12, 0.04)


# the winds and strings of a dance band of the thirties. `vectorframes/bigband.py` writes and plays for them
def _blown(hz, sec, vel, side, how, *, formants, tilt, odd=1.0, attack=0.03, release=0.07, vibrato=0.006, breath=0.03, top=9500):
    """Air: the louder the note, the brighter; that is what the ear takes for brass. how: words of `HOW`."""
    t = _t(sec + release)
    n = len(t)
    e = _adsr(n, attack * (1.25 - 0.5 * vel), 0.22, 0.72 if sec > 0.25 else 0.9, release)
    if "swell" in how:
        e = e * (0.35 + 0.65 * np.clip(t / max(sec, 0.1), 0, 1) ** 1.5)
    if "fp" in how:                                                      # strikes, hides and grows
        e = e * (0.3 + 0.7 * np.maximum(np.exp(-t * 14), np.clip(t / max(sec, 0.1), 0, 1) ** 2))
    cents = -45 * np.exp(-t * 55) + 4 * side
    if "scoop" in how:
        cents = cents - 170 * np.exp(-t * 20)
    if "fall" in how:                                                    # the lips let go at the end
        late = np.clip((t - sec * 0.55) / max(sec * 0.45 + release, 0.05), 0, 1)
        cents, e = cents - 900 * late**1.7, e * (1 - 0.6 * late)
    if "shake" in how:
        cents = cents + 110 * np.sin(math.tau * 6.6 * t) * np.clip((t - 0.12) * 5, 0, 1)
    depth = vibrato * np.clip((t - 0.22) * 4, 0, 1)
    phase = np.cumsum(hz * 2 ** (cents / 1200) * (1 + depth * np.sin(math.tau * (5.3 + 0.35 * side) * t + 1.7 * side))) / SR + 0.31 * (side + 2)
    x = np.zeros(n)
    push = np.clip(e * (0.5 + 0.6 * vel), 1e-4, 1)
    for h in range(1, max(2, min(26, int(top / hz))) + 1):
        f = h * hz
        if f > 15000:
            break
        colour = 0.12 + sum(g * math.exp(-((math.log2(f / c) / w) ** 2)) for c, w, g in formants)
        x += colour * (odd if h % 2 == 0 else 1.0) * push ** (1 + tilt * (h - 1)) * np.sin(math.tau * h * phase + 0.5 * h)
    x += breath * synth.band(np.random.default_rng(19 + side).uniform(-1, 1, n), 900, 6000) * (0.25 * e + np.exp(-t * 45))
    if "growl" in how:
        rasp = synth.band(np.random.default_rng(23 + side).uniform(-1, 1, n), 15, 60, 0.4)
        x = np.tanh(1.7 * x * (1 + 0.5 * np.sin(math.tau * 27 * t) + 1.3 * rasp))
    return x


def _trumpet(hz, sec, vel, side, how=""):
    return _blown(hz, sec, vel, side, how, formants=((1250, 1.1, 1.0), (2700, 0.7, 0.45), (600, 0.8, 0.4)), tilt=0.17, attack=0.022, vibrato=0.007)


def _plunger(hz, sec, vel, side, how=""):
    """A trumpet that talks: the rubber cup opens and closes over the bell (wa-wa)."""
    x = _blown(hz, sec, vel, side, how, formants=((1100, 1.2, 1.0), (2300, 0.8, 0.5)), tilt=0.12, attack=0.022, vibrato=0.008)
    t = np.arange(len(x)) / SR
    if sec < 0.3:
        open_ = np.clip(1 - t / max(sec, 0.05), 0, 1) ** 0.8              # short: "wat"
    else:
        open_ = 0.5 - 0.5 * np.cos(math.tau * np.clip(t / 0.34, 0, 1)) if sec < 0.6 else 0.5 - 0.5 * np.cos(math.tau * 2.6 * t)
    shut, wide = synth.band(x, 420, 950, 0.35), synth.band(x, 300, 5000, 0.5)
    return 1.5 * shut * (1 - open_) + 1.15 * wide * open_


def _trombone(hz, sec, vel, side, how=""):
    return _blown(hz, sec, vel, side, how, formants=((520, 1.1, 1.0), (1300, 0.9, 0.55), (2400, 0.6, 0.15)), tilt=0.2, attack=0.03, vibrato=0.005, top=7000)


def _sax(hz, sec, vel, side, how=""):
    """Alto above, tenor and baritone below: reed, a hollow throat and a wide vibrato, as they played it then."""
    return _blown(hz, sec, vel, side, how, formants=((700, 1.0, 1.0), (1500, 0.5, 0.5), (3200, 0.9, 0.3)), tilt=0.1, attack=0.02, vibrato=0.011, breath=0.06, odd=0.85)


def _clarinet(hz, sec, vel, side, how=""):
    return _blown(hz, sec, vel, side, how, formants=((800, 1.5, 1.0), (2200, 0.9, 0.25)), tilt=0.14, odd=0.16 if hz < 500 else 0.4, attack=0.018, vibrato=0.005, breath=0.035)


def _tuba(hz, sec, vel, side, how=""):
    return _blown(hz, sec, vel, side, how, formants=((230, 1.2, 1.0), (620, 0.9, 0.6)), tilt=0.22, attack=0.03, vibrato=0.0, top=2400)


def _upright(hz, sec, vel, side):
    """A double bass plucked with the finger: wood first, then the string. Its middle is what a phone plays."""
    t = _t(min(sec + 0.12, 1.6))
    x = np.zeros_like(t)
    for h in range(1, 19):
        x += math.sin(math.pi * h * 0.21) / h**0.62 * np.sin(math.tau * h * hz * (1 + 0.012 * np.exp(-t * 28)) * (1 + 0.00012 * h * h) * t) * np.exp(-t * (1.7 + 0.95 * h * (1.25 - 0.5 * vel)))
    k = min(len(t), int(0.05 * SR))
    x[:k] += 0.8 * vel * synth.band(np.random.default_rng(29).uniform(-1, 1, k), 180, 1500, 0.5) * np.exp(-t[:k] * 90)
    return np.tanh(1.2 * x) * _adsr(len(t), 0.003, 9, 1, 0.09)


def _ragtime(hz, sec, vel, side):
    """The piano of the saloon: tacks on the hammers and strings out of tune."""
    t = _t(min(sec + 0.14, 2.5))
    one = _strings_of(hz * 2 ** (-8 / 1200), t, vel, tilt=0.93, damp=1.5, stiff=0.0005, knock=0.5, hammer=0.11)
    two = _strings_of(hz * 2 ** (9 / 1200), t, vel, tilt=0.93, damp=1.6, stiff=0.0005, knock=0.3, hammer=0.17)
    return (one + 0.8 * two) * _adsr(len(t), 0.001, 9, 1, 0.1)


def _xylophone(hz, sec, vel, side):
    """Bones and skeletons."""
    t = _t(0.45)
    x = np.sin(math.tau * hz * t) * np.exp(-t * 15)
    for ratio, level, fall in ((3.0, 0.55, 26), (6.1, 0.22, 55), (9.8, 0.1, 90)):
        if hz * ratio < 16000:
            x += level * (0.4 + vel) * np.sin(math.tau * hz * ratio * t) * np.exp(-t * fall)
    k = int(0.006 * SR)
    x[:k] += 0.4 * vel * synth.band(np.random.default_rng(31).uniform(-1, 1, k), 1500, 9000) * np.linspace(1, 0, k)
    return x


# the battles of role-playing games: a console and a garage band
def _chip_lead(hz, sec, vel, side):
    """The voice of an 8-bit hero: a square that thins out after the attack, with a vibrato that comes late."""
    t = _t(sec + 0.05)
    depth = 0.007 * np.clip((t - 0.16) * 6, 0, 1)
    phase = np.cumsum(hz * (1 + depth * np.sin(math.tau * 6 * t))) / SR
    thin = np.clip(t / 0.05, 0, 1)
    return (synth.wave("square", phase, 9000 / hz) * (1 - 0.6 * thin) + synth.wave("pulse", phase, 9000 / hz) * 0.6 * thin) * _adsr(len(t), 0.002, 0.3, 0.7, 0.05)


def _amp(x, drive):
    """A valve that clips and the paper of the loudspeaker, which plays neither rumble nor fizz."""
    x = np.tanh(drive * synth.band(x, 90, 0, 0.5) + 0.12)
    return synth.band(x - x.mean(), 95, 5400, 0.35)


def _guitar_strings(hz, t, ratios, cents):
    return sum(synth.wave("saw", hz * r * 2 ** (c / 1200) * t + 0.37 * i, 5200 / (hz * r)) * g for i, (r, g, c) in enumerate(zip(ratios, (1, 0.9, 0.55), cents, strict=False)))


def _crunch(hz, sec, vel, side):
    """A power chord (root, fifth, octave) on a distorted guitar; a short one is muted with the palm."""
    t = _t(sec + 0.05)
    mute = sec < 0.16 and vel < 0.8
    x = _guitar_strings(hz, t, (1, 1.498, 2), (3 * side, -2 * side, 4))
    x = (synth.band(x, 0, 750, 0.5) if mute else x) * np.exp(-t * (16 if mute else 0.9))
    k = min(len(t), int(0.012 * SR))
    x[:k] += 0.6 * synth.band(np.random.default_rng(37 + side).uniform(-1, 1, k), 700, 4000) * np.linspace(1, 0, k)
    return _amp(x, 2.2 + 2.5 * vel) * _adsr(len(t), 0.002, 9, 1, 0.04)


def _guitar(hz, sec, vel, side):
    """One string with distortion, which sings and trembles: the solo."""
    t = _t(sec + 0.08)
    bend = 2 ** (-0.9 / 12 * np.exp(-t * 32)) if sec > 0.3 else 1
    phase = np.cumsum(hz * bend * (1 + 0.009 * np.sin(math.tau * 5.6 * t) * np.clip((t - 0.2) * 5, 0, 1))) / SR
    return _amp(synth.wave("saw", phase, 6000 / hz) * np.exp(-t * 0.5), 4 + 3 * vel) * _adsr(len(t), 0.004, 9, 1, 0.07)


def _slap(hz, sec, vel, side):
    """An electric bass struck with the thumb."""
    t = _t(min(sec, 1.2) + 0.05)
    x = synth.wave("saw", hz * t, 4200 / hz)
    m = np.exp(-t * (20 - 8 * vel))
    x = 0.22 * np.sin(math.tau * hz * t) + 1.1 * synth.band(x, 60, 1100, 0.5) * np.exp(-t * 2.5) + 0.9 * synth.band(x, 900, 4500, 0.5) * m
    return np.tanh(1.5 * x) * _adsr(len(t), 0.001, 9, 1, 0.04)


HOW = ("scoop", "fall", "shake", "growl", "swell", "fp")                    # words for the last argument of a wind


# name -> (voice, level, room send, echo send, width of the two sides in a held chord)
VOICES = {
    "pad": (_pad, 0.30, 0.35, 0.0, True), "strings": (_strings, 0.28, 0.28, 0.0, True), "epiano": (_epiano, 0.42, 0.2, 0.06, False),
    "marimba": (_marimba, 0.68, 0.18, 0.1, False), "bell": (_bell, 0.30, 0.4, 0.16, False), "pluck": (_pluck, 0.72, 0.18, 0.18, False),
    "bass": (_bass, 0.23, 0.0, 0.0, False), "bass_pluck": (_bass_pluck, 0.30, 0.02, 0.0, False), "chip": (_chip, 0.30, 0.08, 0.14, False),
    "chip_soft": (_chip_soft, 0.28, 0.1, 0.0, True), "whistle": (_whistle, 0.26, 0.3, 0.2, False),
    "piano": (_piano, 0.34, 0.16, 0.06, False), "brass": (_brass, 0.34, 0.14, 0.04, False), "steel": (_steel, 0.40, 0.24, 0.16, False), "super": (_super, 0.34, 0.2, 0.14, True),
    "grand": (_grand, 0.40, 0.2, 0.0, False), "felt": (_felt, 0.52, 0.24, 0.0, False), "synth_keys": (_synth_keys, 0.42, 0.22, 0.1, False),
    "organ": (_organ, 0.34, 0.14, 0.0, True), "clav": (_clav, 0.44, 0.06, 0.05, False),
    "trumpet": (_trumpet, 0.20, 0.2, 0.0, False), "plunger": (_plunger, 0.20, 0.2, 0.0, False), "trombone": (_trombone, 0.20, 0.2, 0.0, False), "sax": (_sax, 0.20, 0.2, 0.0, False),
    "clarinet": (_clarinet, 0.20, 0.22, 0.0, False), "tuba": (_tuba, 0.20, 0.08, 0.0, False), "upright": (_upright, 0.34, 0.04, 0.0, False),
    "chip_lead": (_chip_lead, 0.22, 0.12, 0.14, False), "crunch": (_crunch, 0.22, 0.08, 0.0, False), "guitar": (_guitar, 0.22, 0.18, 0.12, False), "slap": (_slap, 0.28, 0.02, 0.0, False),
    "ragtime": (_ragtime, 0.30, 0.14, 0.0, False), "xylophone": (_xylophone, 0.34, 0.2, 0.0, False),
}
KEYBOARDS = {
    "grand": "concert grand piano", "felt": "soft piano, near and intimate", "piano": "bright upright, of house and pop", "epiano": "electric piano, warm",
    "synth_keys": "electronic keyboard of the eighties", "organ": "electric organ with a turning speaker", "clav": "clavinet, dry and funky",
}


@lru_cache(maxsize=1024)
def voice(name: str, midi: int, cs: int, vel10: int = 7, side: int = 0) -> np.ndarray:
    """One note: `cs` hundredths of a second, velocity in tenths."""
    f = 440.0 * 2 ** ((midi - 69) / 12)
    x = VOICES[name][0](f, cs / 100, vel10 / 10, side)
    k = min(len(x), int(0.004 * SR))
    x[-k:] *= np.linspace(1, 0, k)
    return x


# ----------------------------------------------------------------------------- drums and transitions
def _snap(rng):
    t = _t(0.16)
    return synth.band(rng.uniform(-1, 1, len(t)), 1300, 3200, 0.3) * np.exp(-t * 34) * np.clip(t / 0.0015, 0, 1) * 2.6


def _tick(rng):
    t = _t(0.05)
    return 0.8 * (np.sin(math.tau * 1650 * t) + 0.6 * np.sin(math.tau * 2480 * t)) * np.exp(-t * 170) * np.clip(t * 1600, 0, 1)


def _crash(rng):
    t = _t(1.6)
    x = synth.band(rng.uniform(-1, 1, len(t)), 3500, 13000) * np.exp(-t * 3.2)
    return (x + 0.5 * synth.kick(0, 0, rng)[np.clip(np.arange(len(t)), 0, int(0.34 * SR) - 1)] * (t < 0.34)) * np.clip(t * 800, 0, 1)


def _metal(rng, sec, fall, low, ping):
    """A cymbal: many tones that agree on nothing, and the tip of the stick."""
    t = _t(sec)
    x = sum(np.sin(math.tau * f * t + rng.uniform(0, 6.28)) for f in rng.uniform(low, 11500, 26)) / 9
    x = x * np.exp(-t * fall) + 0.7 * synth.band(rng.uniform(-1, 1, len(t)), low * 1.6, 14000) * np.exp(-t * fall * 1.3)
    x += ping * sum(np.sin(math.tau * f * t) for f in (3170, 4730, 5960)) / 3 * np.exp(-t * 45)
    return x * np.clip(t * 3000, 0, 1) * np.clip((sec - t) * 40, 0, 1)


def _tom(rng, hz=95.0):
    t = _t(0.5)
    x = np.sin(math.tau * np.cumsum(hz * (1 + 0.55 * np.exp(-t * 26))) / SR) * np.exp(-t * 7.5) + 0.45 * np.sin(math.tau * hz * 2.3 * t) * np.exp(-t * 15)
    return np.tanh(1.5 * (x + 0.5 * synth.band(rng.uniform(-1, 1, len(t)), 250, 2600) * np.exp(-t * 55)))


def _brush(rng):
    t = _t(0.2)
    return synth.band(rng.uniform(-1, 1, len(t)), 1400, 8000, 0.5) * np.clip(t / 0.012, 0, 1) * np.exp(-t * 20) * 1.4


def _block(rng, hz=820.0):
    t = _t(0.12)
    return (np.sin(math.tau * hz * t) + 0.5 * np.sin(math.tau * hz * 1.52 * t)) * np.exp(-t * 48) * np.clip(t * 2500, 0, 1)


def _cowbell(rng):
    t = _t(0.35)
    return synth.band(synth.wave("square", 562 * t, 14) + synth.wave("square", 845 * t, 10), 500, 6000) * np.exp(-t * 15) * np.clip(t * 2500, 0, 1)


def _console(rng, sec, fall, hold):
    """The noise channel of a console: one random level held for a few samples, which is why it is rough and not airy."""
    t = _t(sec)
    return np.repeat(rng.choice((-1.0, 1.0), len(t) // hold + 1), hold)[: len(t)] * np.exp(-t * fall) * np.clip((sec - t) * 200, 0, 1)


def _chip_kick(rng):
    t = _t(0.16)
    return np.clip(1.6 * np.sin(math.tau * np.cumsum(55 + 330 * np.exp(-t * 45)) / SR), -1, 1) * np.exp(-t * 14)


# name -> (maker(rng), level, room, pan)
DRUMS = {
    "kick": (lambda r: synth.kick(0, 0, r), 0.46, 0.0, 0.0), "snare": (lambda r: synth.snare(0, 0, r), 0.36, 0.16, 0.03),
    "clap": (lambda r: synth.clap(0, 0, r), 0.34, 0.22, -0.05), "snap": (_snap, 0.38, 0.24, -0.12), "hat": (lambda r: synth.hat(0, 0, r), 0.34, 0.03, 0.28),
    "open_hat": (lambda r: synth.open_hat(0, 0, r), 0.27, 0.08, 0.28), "shaker": (lambda r: synth.shaker(0, 0, r), 0.34, 0.06, -0.3),
    "tick": (_tick, 0.30, 0.1, 0.3), "crash": (_crash, 0.20, 0.25, 0.0),
    "ride": (lambda r: _metal(r, 0.9, 5.5, 2600, 0.9), 0.16, 0.08, 0.32), "foot_hat": (lambda r: _metal(r, 0.07, 42, 3000, 0.0), 0.34, 0.05, -0.3), "brush": (_brush, 0.34, 0.1, 0.05),
    "tom": (lambda r: _tom(r, 92), 0.40, 0.16, -0.25), "high_tom": (lambda r: _tom(r, 150), 0.36, 0.16, 0.15), "block": (_block, 0.34, 0.14, 0.3), "low_block": (lambda r: _block(r, 610), 0.34, 0.14, 0.2),
    "cowbell": (_cowbell, 0.26, 0.1, -0.25), "chip_kick": (_chip_kick, 0.40, 0.0, 0.0), "chip_snare": (lambda r: _console(r, 0.16, 24, 9), 0.17, 0.05, 0.0),
    "chip_hat": (lambda r: _console(r, 0.04, 90, 3), 0.12, 0.0, 0.2),
}


@lru_cache(maxsize=64)
def drum(name: str, take: int) -> np.ndarray:
    return DRUMS[name][0](np.random.default_rng(90 + take * 31 + sum(map(ord, name))))


@lru_cache(maxsize=32)
def riser(cs: int) -> np.ndarray:
    """Air that climbs and ends on the next part."""
    t = _t(cs / 100)
    u = t / t[-1]
    n = np.random.default_rng(17).uniform(-1, 1, len(t))
    x = synth.band(n, 500, 2500) * (1 - u) + synth.band(n, 2500, 9000) * u
    e = u**2.4
    k = int(0.008 * SR)
    e[-k:] *= np.linspace(1, 0, k)
    return x * e


# ----------------------------------------------------------------------------- the desk
def _convolve(x: np.ndarray, ir: np.ndarray) -> np.ndarray:
    size = 1 << math.ceil(math.log2(len(x) + len(ir)))
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]


def _room(send: np.ndarray, seconds: float, seed: int) -> np.ndarray:
    r = np.random.default_rng(seed)
    t = _t(seconds)
    out = np.zeros_like(send)
    for c in (0, 1):
        ir = r.standard_normal(len(t)) * np.exp(-6.9 * t / seconds)
        ir[: int((0.012 + 0.004 * c) * SR)] = 0
        ir = synth.band(ir, 250, 6000)
        out[:, c] = _convolve(send[:, c], ir / math.sqrt((ir**2).sum()))
    return out


def _echo(send: np.ndarray, seconds: float) -> np.ndarray:
    out, k = np.zeros_like(send), round(seconds * SR)
    for j, g in enumerate((0.55, 0.3, 0.16), 1):
        if k * j < len(send):
            tail = send[: len(send) - k * j]
            out[k * j:] += (tail[:, ::-1] if j % 2 else tail) * g
    return np.stack([synth.band(out[:, c], 300, 4000) for c in (0, 1)], 1)


class Desk:
    def __init__(self, seconds: float) -> None:
        self.n = math.ceil(seconds * SR)
        self.music, self.drums, self.wet, self.delay = (np.zeros((self.n, 2)) for _ in range(4))
        self.pump = np.ones(self.n)

    def put(self, x: np.ndarray, t: float, gain: float, pan: float, *, drums: bool = False, room: float = 0.0, echo: float = 0.0, until: float | None = None) -> None:
        """until: the second when everything has to be quiet (a chosen silence follows)."""
        start = max(0, round(t * SR))
        m = min(len(x), self.n - start, *([max(0, int((until + 0.04) * SR) - start)] if until is not None else []))
        if m <= 0:
            return
        y = x[:m]
        if m < len(x) and until is not None:
            y = y.copy()
            k = min(m, 1900)
            y[-k:] *= np.linspace(1, 0, k)
        a = (max(-1.0, min(1.0, pan)) + 1) * math.pi / 4
        stereo = y[:, None] * (np.array([math.cos(a), math.sin(a)]) * math.sqrt(2) * gain)
        (self.drums if drums else self.music)[start:start + m] += stereo
        if room:
            self.wet[start:start + m] += stereo * room
        if echo:
            self.delay[start:start + m] += stereo * echo

    def duck(self, t: float, depth: float) -> None:
        """The rest leans back while the kick sounds, so both are heard without raising anything."""
        start = max(0, round(t * SR))
        i = np.arange(min(int(0.24 * SR), self.n - start))
        curve = 1 - depth * np.exp(-i / SR / 0.075) * np.clip(i / 150, 0, 1)
        self.pump[start:start + len(i)] = np.minimum(self.pump[start:start + len(i)], curve)

    def mix(self, *, beat: float, silent: list[tuple[float, float]], loudness, target: float = TARGET_LUFS) -> np.ndarray:
        space = _room(self.wet, 1.5, 5) * 0.8 + _echo(self.delay, beat * 0.75)
        x = self.drums + (self.music + space) * self.pump[:, None]
        for a, b in silent:                                              # a chosen silence is dry, after a short tail
            i0, i1 = int(a * SR), min(self.n, int(b * SR))
            k = min(int(0.25 * SR), max(0, i1 - i0))
            x[i0:i0 + k] *= np.linspace(1, 0, k)[:, None] ** 2
            x[i0 + k:i1] = 0
        for c in (0, 1):                                                 # no rumble a phone cannot play, and a little space for consonants
            f = np.fft.rfftfreq(self.n, 1 / SR)
            g = 1 - 1 / (1 + (f / 32) ** 6)
            g *= 1 - 0.2 * np.exp(-(np.log2(np.maximum(f, 1) / 2600) ** 2) / 0.5)
            g *= 1 + 0.9 * f**2 / (f**2 + 4200**2)                       # air
            x[:, c] = np.fft.irfft(np.fft.rfft(x[:, c]) * g, self.n)
        for a, b in silent:
            x[int((a + 0.25) * SR):int(b * SR)] = 0
        end = min(int(0.25 * SR), self.n)
        x[-end:] *= np.linspace(1, 0, end)[:, None]
        if not np.abs(x).max() > 1e-6:
            return x
        g = 10 ** ((target - loudness(x[:, 0].tolist(), x[:, 1].tolist())) / 20)
        x = np.tanh(x * g * 1.1) / 1.1
        x *= 10 ** ((target - loudness(x[:, 0].tolist(), x[:, 1].tolist())) / 20)       # what the soft clipper took away
        return np.clip(x, -0.98, 0.98)
