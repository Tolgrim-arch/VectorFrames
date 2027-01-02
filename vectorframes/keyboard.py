"""A keyboard that plays what is written: notes, chords and two hands, on any piano, organ or electronic keyboard of `studio.KEYBOARDS`. Needs numpy.

    play("Do4:4 Mi4:4 Sol4+Do5:8 ; C2+C3:16", "grand", bpm=90)      -> (samples, 2)

A note is its name (C D E F G A B or Do Re Mi Fa Sol La Si, with # or b) and its octave; C4 is the middle one. `:4` is its length in
sixteenths (4 is a beat; without it, 4). `+` joins notes that sound together, a name without octave is a whole chord (`Am`, `Fmaj7`, `C/E`),
`-` is a rest, `|` only helps to read, and `;` starts another hand from the beginning.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np

from vectorframes import studio
from vectorframes.music import loudness
from vectorframes.songfile import chord, pitch

LATIN = {"do": "C", "re": "D", "mi": "E", "fa": "F", "sol": "G", "la": "A", "si": "B"}
_LATIN = re.compile(r"^(do|re|mi|fa|sol|la|si)(?=$|[#b\d/m])", re.IGNORECASE)
_NOTE = re.compile(r"^([A-Ga-g])([#b]?)(-?\d)$")
LOWEST, HIGHEST = 21, 108                      # the 88 keys


@dataclass(frozen=True)
class Key:
    at: float                                  # sixteenths from the start
    length: float
    midi: int
    hand: int


def _keys(name: str) -> list[int]:
    """The keys of "C4", "Sol#3" or "Am"."""
    plain = _LATIN.sub(lambda m: LATIN[m[1].lower()], name)
    if m := _NOTE.match(plain):
        midi = 12 * (int(m[3]) + 1) + pitch(m[1].upper() + m[2], "note")[0]
        if not LOWEST <= midi <= HIGHEST:
            raise ValueError(f"note {name!r} is not on a piano: it goes from A0 to C8")
        return [midi]
    try:
        bass, tones = chord(plain)
    except ValueError as e:
        raise ValueError(f"{name!r} is neither a note with its octave (C4, Fa#3, Sib4) nor a chord (Am, Fmaj7): {e}") from None
    return sorted({bass, *(55 + (p - 55) % 12 for p in tones)})      # the bass below and the chord around the middle of the keyboard


def read(text: str) -> list[Key]:
    out: list[Key] = []
    for hand, line in enumerate(text.split(";")):
        at = 0.0
        for token in line.replace("|", " ").split():
            names, colon, length = token.partition(":")
            try:
                n = float(length) if colon else 4.0
            except ValueError:
                n = 0.0
            if not 0 < n <= 256:
                raise ValueError(f"{token!r}: after the colon goes the length in sixteenths, as in C4:4 (a beat) or C4:2 (half)")
            if names != "-":
                out += [Key(at, n, m, hand) for name in names.split("+") for m in _keys(name)]
            at += n
    if not out:
        raise ValueError('nothing to play: write notes, as in "C4:4 E4:4 G4:8" or "Do4 Mi4 Sol4"')
    return out


def play(text: str, instrument: str = "grand", *, bpm: float = 100.0, pedal: bool = False, strength: float = 0.7, seed: int = 1, loud: float = -16.0) -> np.ndarray:
    """What is written, in stereo at 48 kHz: low keys on the left, strong beats a little stronger, chords not quite at once, as a hand does.

    pedal: each note rings on, as with the right pedal of a piano. strength: 0.1 (a caress) to 1 (a blow), which also changes the colour. loud: LUFS.
    """
    if instrument not in studio.KEYBOARDS:
        raise ValueError(f"no keyboard {instrument!r}: use {', '.join(studio.KEYBOARDS)}")
    if not 20 <= bpm <= 300 or not 0.1 <= strength <= 1:
        raise ValueError("bpm goes from 20 to 300 and strength from 0.1 to 1")
    notes, six = read(text), 15 / bpm
    ring = 1.6 if pedal else 0.0
    end = max(k.at + k.length for k in notes) * six
    if end > 600:
        raise ValueError(f"that is {end:.0f} s: play up to 600")
    desk, rng = studio.Desk(end + ring + 1.2), np.random.default_rng(seed)
    _, level, room, echo, wide = studio.VOICES[instrument]
    for k in notes:
        vel = strength * (1.08 if k.at % 4 == 0 else 0.92) * rng.uniform(0.94, 1.06)
        pan = float(np.clip((k.midi - 62) / 60, -0.5, 0.5))
        late = 0.0 if instrument == "organ" else rng.uniform(0, 0.009)
        cs = max(5, round((k.length * six * 0.96 + ring) * 100))
        for side in (-1, 1) if wide else (0,):
            x = studio.voice(instrument, k.midi, cs, round(min(1.0, vel) * 10), side)
            desk.put(x, k.at * six + late, level * (0.45 + 0.55 * vel) * (0.7 if wide else 1), side * 0.75 if wide else pan, room=room, echo=echo)
    return desk.mix(beat=60 / bpm, silent=[], loudness=loudness, target=loud)


__all__ = ["Key", "play", "read"]
