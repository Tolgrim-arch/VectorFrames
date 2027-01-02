"""A song written by hand, in a text file: the chords, the patterns and, if wanted, every note of the melody.

It starts from a mood: whatever the file does not say comes from it. `load` explains each mistake with what to write instead.
`template` writes the file of a mood, so that nobody starts from an empty page.

    Mood: tension
    Key: A minor
    Bpm: 96
    Chords: Am F Dm E7 | Am F G E          one chord per bar; | only helps to read
    Melody: E5:4 -:2 G5:2 A5:8 | ...       NOTE:sixteenths, - is a rest, every bar adds up to 16
    Kick: 9.......9.......                 16 sixteenths of a bar, the digit is the strength
"""

from __future__ import annotations

import dataclasses
import re
from pathlib import Path

from vectorframes.music import DORIAN, INSTRUMENTS, LYDIAN, MAJOR, MINOR, MOODS, Mood

SCALES = {"minor": MINOR, "dorian": DORIAN, "major": MAJOR, "lydian": LYDIAN, "phrygian": (0, 1, 3, 5, 7, 8, 10), "mixolydian": (0, 2, 4, 5, 7, 9, 10),
          "harmonic minor": (0, 2, 3, 5, 7, 8, 11)}
NOTES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
NAMES = ("C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")
CHORDS = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10), "add9": (0, 4, 7, 2), "madd9": (0, 3, 7, 2),
          "maj9": (0, 4, 7, 11, 2), "m9": (0, 3, 7, 10, 2), "9": (0, 4, 7, 10, 2), "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9), "sus2": (0, 2, 7),
          "sus4": (0, 5, 7), "dim": (0, 3, 6), "dim7": (0, 3, 6, 9), "7b9": (0, 4, 7, 10, 1),  "aug": (0, 4, 8), "m7b5": (0, 3, 6, 10), "5": (0, 7)}
DRUMS = ("kick", "snare", "clap", "snap", "hat", "open_hat", "shaker", "tick")
_PITCH = re.compile(r"^([A-G])([#b]?)")


def pitch(name: str, what: str) -> tuple[int, str]:
    """(pitch class, what follows the name) of "F#m7"."""
    if not (m := _PITCH.match(name)):
        raise ValueError(f"{what} {name!r}: start with a note from A to G, as in C, F#m or Bbmaj7")
    return (NOTES[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]]) % 12, name[m.end():]


def chord(name: str) -> tuple[int, tuple[int, ...]]:
    """"G/B" -> (midi of the bass, pitch classes)."""
    head, _, slash = name.partition("/")
    root, kind = pitch(head, "chord")
    if kind not in CHORDS:
        raise ValueError(f"chord {name!r}: after the note write one of {', '.join(k or '(nothing, major)' for k in CHORDS)}")
    bass = pitch(slash, "bass of the chord")[0] if slash else root
    return 36 + bass + (12 if bass < 4 else 0), tuple((root + i) % 12 for i in CHORDS[kind])


def _bar(text: str, number: int) -> tuple[tuple[int, int, int], ...]:
    out, at = [], 0
    for token in text.split():
        name, _, length = token.partition(":")
        if not length.isdigit() or int(length) < 1:
            raise ValueError(f"melody bar {number}: {token!r} needs its length in sixteenths, as in E5:4 or -:2")
        if name != "-":
            if not (m := re.fullmatch(r"([A-G][#b]?)(\d)", name)):
                raise ValueError(f"melody bar {number}: {name!r} is not a note with its octave (A4, F#5) or a rest (-)")
            midi = 12 * (int(m[2]) + 1) + pitch(m[1], "note")[0]
            if not 48 <= midi <= 96:
                raise ValueError(f"melody bar {number}: {name} is too low or too high; a phone plays a melody well from C4 to C6")
            out.append((at, int(length), midi))
        at += int(length)
    if at != 16:
        raise ValueError(f"melody bar {number} adds up to {at} sixteenths: a bar has 16")
    return tuple(out)


def _steps(value: str, what: str) -> str:
    value = value.replace(" ", "")
    if len(value) != 16 or set(value) - set("123456789."):
        raise ValueError(f"{what}: write 16 characters, one per sixteenth: a digit from 1 to 9 is the strength, . is nothing (got {len(value)})")
    return value


def parse(text: str) -> Mood:
    fields: dict[str, str] = {}
    last = ""
    for raw in text.splitlines():
        line = raw.split("#  ")[0].rstrip()
        if not line.strip() or line.startswith("#"):
            continue
        if line[0] in " \t|" and last:                       # a long value goes on in the next line
            fields[last] += " " + line.strip()
            continue
        key, colon, value = line.partition(":")
        if not colon:
            raise ValueError(f"song: {line!r} is not `Field: value`")
        last = key.strip().lower().replace(" ", "_")
        fields[last] = value.strip()
    known = {"mood", "key", "bpm", "swing", "chords", "melody", "bass", "arp", "harmony_instrument", "arp_instrument", "melody_instrument", *DRUMS}
    if bad := set(fields) - known:
        raise ValueError(f"song: no field {', '.join(sorted(bad))}. Fields: {', '.join(sorted(known))}")
    name = fields.get("mood", "curious").lower()
    if name not in MOODS:
        raise ValueError(f"song: Mood {name!r} is not one of {', '.join(MOODS)}")
    base, change = MOODS[name], {}
    if "key" in fields:
        tonic, rest = pitch(fields["key"], "Key")
        mode = rest.strip().lower() or "major"
        mode = {"m": "minor"}.get(mode, mode)
        if mode not in SCALES:
            raise ValueError(f"song: Key mode {mode!r} is not one of {', '.join(SCALES)}")
        change |= {"root": 40 + (tonic - 40) % 12, "scale": SCALES[mode]}
    for f, attr, low, high in (("bpm", "bpm", 50, 180), ("swing", "swing", 0.0, 0.4)):
        if f in fields:
            try:
                change[attr] = float(fields[f])
            except ValueError:
                raise ValueError(f"song: {f.capitalize()} {fields[f]!r} is not a number") from None
            if not low <= change[attr] <= high:
                raise ValueError(f"song: {f.capitalize()} goes from {low} to {high}")
    for f, attr in (("harmony_instrument", "chords"), ("arp_instrument", "pulse"), ("melody_instrument", "melody")):
        if f in fields:
            if fields[f] not in INSTRUMENTS:
                raise ValueError(f"song: {f.replace('_', ' ')} {fields[f]!r} is not one of {', '.join(INSTRUMENTS)}")
            change[attr] = fields[f]
    if "bass" in fields:
        change["bass"] = _steps(fields["bass"], "Bass")
    if "arp" in fields:
        change["pulse_steps"] = _steps(fields["arp"], "Arp")
    if "chords" in fields:
        rows = [chord(c) for c in fields["chords"].replace("|", " ").split()]
        if not rows:
            raise ValueError("song: Chords is empty; one chord per bar, as in Am F C G")
        change["custom"] = tuple(rows)
    if "melody" in fields:
        change["line"] = tuple(_bar(b, i) for i, b in enumerate((b for b in fields["melody"].split("|") if b.strip()), 1))
        if not change["line"]:
            raise ValueError("song: Melody is empty; remove the line to let the tool write one")
    if drums := {d: _steps(fields[d], d.capitalize()) for d in DRUMS if d in fields}:
        full = {**base.drums, **drums}
        change["drums"] = full
        change["light"] = {d: p for d, p in full.items() if d in ("hat", "shaker", "snap", "tick")} or base.light
    return dataclasses.replace(base, **change)


def load(path: str | Path) -> Mood:
    path = Path(path)
    if not path.is_file():
        raise ValueError(f"no song at {path}: write it with `python -m vectorframes music new <project>`")
    return parse(path.read_text(encoding="utf-8"))


def template(mood: str = "curious") -> str:
    """The mood written out as a song, with its first chords and a first melody to change."""
    if mood not in MOODS:
        raise ValueError(f"unknown mood {mood!r}: use one of {', '.join(MOODS)}")
    m = MOODS[mood]
    mode = next(k for k, v in SCALES.items() if v == m.scale)

    def name(degree: int) -> str:
        pcs = [(m.root + m.scale[(degree + k) % 7]) % 12 for k in (0, 2, 4)]
        third, fifth = (pcs[1] - pcs[0]) % 12, (pcs[2] - pcs[0]) % 12
        kind = "dim" if fifth == 6 else "m" if third == 3 else ""
        return NAMES[pcs[0]] + kind

    def note(degree: int) -> str:
        midi = m.root + m.scale[degree % 7] + 12 * (degree // 7 + 2)
        while midi > 84:
            midi -= 12
        return f"{NAMES[midi % 12]}{midi // 12 - 1}"

    chords = " | ".join(" ".join(name(d) for d in p) for p in m.progressions)
    d = m.progressions[0]
    melody = " | ".join([f"{note(d[0])}:4 -:2 {note(d[0] + 2)}:2 {note(d[0] + 4)}:8", f"-:2 {note(d[1] + 4)}:2 {note(d[1] + 2)}:4 {note(d[1])}:8",
                         f"{note(d[2] + 2)}:4 {note(d[2] + 4)}:4 {note(d[2] + 6)}:6 -:2", f"{note(d[3] + 4)}:4 {note(d[3] + 2)}:4 {note(d[3])}:8"])
    drums = "\n".join(f"{k.capitalize()}: {v}" for k, v in m.drums.items())
    return f"""# Song of this video. Change anything; a line you delete comes from the mood. Then: python -m vectorframes music analyze <project>
Mood: {mood}
Key: {NAMES[m.root % 12]} {mode}
Bpm: {m.bpm:g}
Swing: {m.swing:g}
Harmony instrument: {m.chords}
Arp instrument: {m.pulse}
Melody instrument: {m.melody}
# instruments: {', '.join(INSTRUMENTS)}
# one chord per bar (Am, F, G7, Cmaj7, Dm9, Esus4, G/B ...)
Chords: {chords}
# 16 sixteenths of a bar: digit = strength, . = nothing
Bass: {m.bass}
Arp: {m.pulse_steps}
# heard at intensity 3 (hat, shaker, snap and tick also at 2): {', '.join(DRUMS)}
{drums}
# NOTE:sixteenths, - is a rest, | ends a bar, each bar adds 16. It plays at intensity 3 and repeats. Delete the line and the tool writes one.
Melody: {melody}
"""


__all__ = ["CHORDS", "DRUMS", "SCALES", "chord", "load", "parse", "template"]
