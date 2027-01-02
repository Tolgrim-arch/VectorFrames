"""A band that plays original music: swing, ragtime and noir, as in the cartoons of the thirties, and the battles of role-playing games. Needs numpy. Skill: vf-composing.

`compose("swing", key="D", seed=3)` writes a whole tune. `Band(clock, chords, parts, tunes=...)` plays what you write:

    band = Band(Clock(225, 16), "Dm6 | Dm6 | Gm6 | Dm6 | Em7b5 | A7 | Dm6 | A7",
                [(0, "toms bass"), (4, "drums bass piano A:trumpets answer:saxes"), (12, "drums bass piano solo:clarinet hits:brass")],
                tunes={"A": "D5:2 F5:2 A5:4 -:4 G#5:2 A5:2 | F5:6 D5:2 -:8"}, feel="swing")

It has `render()` and `hz()` as a `pulse.Song`, so a film can use it as its `song`. Everything is written in straight eighths and the band swings it.
"""

from __future__ import annotations

import dataclasses
import math
import re
from functools import lru_cache

import numpy as np

from vectorframes import studio
from vectorframes.keyboard import read
from vectorframes.music import FEELS, Note, Part, Score, loudness
from vectorframes.pulse import synth
from vectorframes.pulse.clock import Clock
from vectorframes.songfile import NAMES, chord, pitch

# players of each section from the top voice down, with the pan of each
SECTIONS = {
    "trumpets": (("trumpet", 0.25), ("trumpet", 0.35), ("trumpet", 0.45)),
    "trombones": (("trombone", 0.05), ("trombone", 0.12), ("trombone", 0.2)),
    "saxes": (("sax", -0.45), ("sax", -0.35), ("sax", -0.25), ("sax", -0.55)),
    "brass": (("trumpet", 0.25), ("trumpet", 0.4), ("trumpet", 0.5), ("trombone", 0.05), ("trombone", 0.15)),
}
SECTIONS["strings"] = (("strings", -0.5), ("strings", 0.45), ("strings", 0.0))
SECTIONS["chips"] = (("chip_lead", 0.0), ("chip", -0.4), ("chip", 0.4))
GAMES = ("chip", "battle")                       # plain chords and straight time; the others are jazz
SECTIONS["tutti"] = (*SECTIONS["brass"], *SECTIONS["saxes"])
RANGE = {"trumpet": (55, 84), "plunger": (57, 79), "trombone": (43, 69), "sax": (46, 79), "clarinet": (55, 91), "xylophone": (67, 100), "ragtime": (52, 96),
         "piano": (52, 96), "epiano": (52, 90), "grand": (48, 96),
         "chip_lead": (52, 96), "chip": (52, 96), "strings": (48, 91), "guitar": (45, 88), "synth_keys": (52, 96), "bell": (60, 96)}
LOUD = {"trumpet": 0.62, "plunger": 0.95, "trombone": 0.6, "sax": 0.55, "clarinet": 0.95, "xylophone": 1.1, "ragtime": 0.85, "piano": 0.8, "epiano": 0.8, "grand": 0.9,
        "chip_lead": 0.75, "chip": 0.5, "strings": 0.75, "guitar": 0.75, "synth_keys": 0.75, "bell": 0.8}
RHYTHM = ("drums", "brushes", "toms", "bass", "piano", "guitar", "arp", "half")
_ROLE = re.compile(r"^(.+?)([+-]\d{1,2})?$")             # A, A+2, A-12
ROLES = ("answer", "hits", "pad", "solo")
RIFFS = {                                         # (beat in two bars, beats): a riff is a riff because it comes back
    "swing": (((0, 0.5), (1.5, 0.5), (4, 0.5), (5.5, 1)), ((1.5, 0.5), (2.5, 0.5), (5.5, 0.5), (6.5, 0.5)), ((0.5, 0.5), (2, 0.5), (3.5, 0.5), (7, 0.5), (7.5, 0.5)), ((3.5, 2), (7.5, 0.5))),
    "ragtime": (((0, 0.5), (1.5, 0.5), (3, 0.5), (4, 0.5), (6, 0.5)), ((2, 0.5), (2.5, 0.5), (3, 0.5), (6, 1)), ((3, 0.5), (3.5, 0.5), (7, 0.5))),
    "chip": (((0, 0.5), (0.75, 0.25), (1.5, 0.5), (4, 0.5), (4.75, 0.25), (5.5, 0.5)), ((3, 0.25), (3.5, 0.5), (7, 0.25), (7.5, 0.5))),
    "battle": (((0, 0.75), (0.75, 0.75), (1.5, 0.5), (4, 0.75), (4.75, 0.75), (5.5, 0.5)), ((0, 1.5), (1.5, 1.5), (3, 1), (4, 1.5), (5.5, 1.5), (7, 1))),      # 3 + 3 + 2, and 6 + 6 + 4: it squeezes
    "noir": (((1.5, 0.5), (5.5, 0.5)), ((3.5, 1.5),), ((0, 3), (4, 3))),
}


@dataclasses.dataclass(frozen=True)
class Blow:
    """One note of the written music: beats (straight), and how it is played."""
    beat: float
    length: float
    midi: int
    vel: float = 0.75
    how: str = ""


def _chords(text: str) -> list[list[tuple[int, tuple[int, ...]]]]:
    bars = [b.split() for b in text.split("|") if b.strip()] if "|" in text else [[c] for c in text.split()]
    if not bars:
        raise ValueError('a band needs chords, one bar between bars: "Dm6 | Gm6 | Em7b5 A7 | Dm6"')
    if bad := [" ".join(b) for b in bars if len(b) not in (1, 2, 4)]:
        raise ValueError(f"a bar has 1, 2 or 4 chords: {bad[0]!r}")
    return [[chord(c) for c in b] for b in bars]


def _voicing(midi: int, pcs: tuple[int, ...], players: int, jazz: bool = True) -> list[int]:
    """The section under its melody, in close position. A melody note outside the chord moves the whole section with it, as arrangers do."""
    pcs = pcs if len(pcs) > 3 or not jazz else (*pcs, (pcs[0] + 9) % 12)
    top = min((midi + d for d in (0, -1, 1, -2, 2)), key=lambda m: (m % 12 not in pcs, abs(m - midi)))
    down = [m for m in range(top - 1, top - 30, -1) if m % 12 in pcs]
    if len(down) > 1 and top - down[0] == 1:                                # a semitone under the tune blurs it
        down = down[1:]
    return [n + midi - top for n in (top, *down)][:players]


def _octave(notes: list[Blow], inst: str) -> list[Blow]:
    """The whole tune in the octave that the player reaches, so that its shape stays; only what is still outside moves alone."""
    low, high = RANGE.get(inst, (36, 96))
    out = lambda k: sum(not low <= n.midi + k <= high for n in notes)
    k = min((0, -12, 12, -24, 24), key=lambda k: (out(k), abs(k)))
    return [dataclasses.replace(n, midi=_fit(n.midi + k, inst)) for n in notes]


def _fit(midi: int, inst: str) -> int:
    low, high = RANGE.get(inst, (36, 96))
    while midi > high:
        midi -= 12
    while midi < low:
        midi += 12
    return midi


@lru_cache(maxsize=4096)
def _wind(name: str, midi: int, ms: int, vel10: int, side: int, how: str) -> np.ndarray:
    f = studio.VOICES[name][0]
    args = (440 * 2 ** ((midi - 69) / 12), ms / 1000, vel10 / 10, side)
    x = f(*args, how) if name in ("trumpet", "plunger", "trombone", "sax", "clarinet", "tuba") else f(*args)
    k = min(len(x), 190)
    x[-k:] *= np.linspace(1, 0, k)
    return x


class Band:
    """chords: a bar between bars, 1, 2 or 4 in each; they repeat. parts: [(bar, "who plays"), ...]; a third item gives that part chords of its own.

    Who plays: drums, brushes, toms, half (drums at half speed), bass, piano, guitar (power chords), arp (quick broken chords), and what the winds do as `role:who`.
      `A:trumpets` plays the tune A of `tunes` (notes as in `music play`) from the start of its part, again and again; a section harmonizes it.
      `A+2:guitar` plays it two semitones higher, `A-12:` an octave lower. The same tune by two players is heard as one, thicker.
      `answer:` speaks in the rests of the tune. `hits:` strikes the chords. `pad:` holds them. `solo:` improvises (another `seed`, another solo).
      who: trumpets, trombones, saxes, brass, tutti; or one: trumpet, plunger (wa-wa), trombone, sax, clarinet, xylophone, ragtime, piano;
      and of the games: strings and chips (sections), chip_lead, guitar, grand, synth_keys, bell.
    breaks: bars where everybody stops after the first beat and only the tunes and the solo go on. loop: False ends with a chord that rings.
    old: 0 a clean studio of today, 0.3 a good microphone of then, 1 a worn record with its crackle.
    """

    def __init__(self, clock: Clock, chords: str, parts: list[tuple], *, tunes: dict[str, str] | None = None, feel: str = "swing", breaks: tuple[int, ...] | list[int] = (),
                 seed: int = 1, loop: bool = True, old: float = 0.3, volume: float = 1.0) -> None:
        if feel not in FEELS:
            raise ValueError(f"no feel {feel!r}: use {', '.join(FEELS)}")
        if clock.per_bar != 4:
            raise ValueError("the band plays in bars of 4 beats")
        self.clock, self.feel, self.breaks, self.seed, self.loop, self.old, self.volume, self.name = clock, feel, set(breaks), seed, loop, old, volume, f"{feel} band"
        self.written = (chords, parts, dict(tunes or {}))
        main = _chords(chords)
        self.tunes = {k: self._tune(k, v) for k, v in (tunes or {}).items()}
        self.parts: list[tuple[int, int, list[str], list]] = []
        rows = sorted(parts, key=lambda p: p[0])
        if not rows or rows[0][0] != 0:
            raise ValueError("the first part of a band starts in bar 0")
        for i, (bar, who, *own) in enumerate(rows):
            end = rows[i + 1][0] if i + 1 < len(rows) else clock.bars
            harmony = _chords(own[0]) if own else None
            names = who.split()
            for n in names:
                role, colon, player = n.partition(":")
                if not colon and n not in RHYTHM:
                    raise ValueError(f"nobody called {n!r}: use {', '.join(RHYTHM)}, or role:who, as in A:trumpets, hits:brass or solo:clarinet")
                if colon and role not in ROLES and _ROLE.match(role)[1] not in self.tunes:
                    raise ValueError(f"no role or tune {role!r}: use {', '.join((*ROLES, *self.tunes))}")
                if colon and player not in SECTIONS and player not in RANGE:
                    raise ValueError(f"no player {player!r}: use {', '.join((*SECTIONS, *RANGE))}")
            bars = [(harmony[(b - bar) % len(harmony)] if harmony else main[b % len(main)]) for b in range(bar, min(end, clock.bars))]
            self.parts.append((bar, min(end, clock.bars), names, bars))
        beat = clock.beat                                                      # measured in jazz drummers: the short note stays near a tenth of a second, so fast music is straighter
        self.long = 0.5 if feel in ("ragtime", *GAMES) else min(0.72, max(0.52, 1 - max(0.1, beat * 0.3) / beat))

    @staticmethod
    def _tune(name: str, text: str) -> tuple[list[Blow], float]:
        if name in (*ROLES, *RHYTHM):
            raise ValueError(f"a tune cannot be called {name!r}: it is a role of the band")
        keys = read(text)
        total = sum(float(x.partition(":")[2] or 4) for x in text.split(";")[0].replace("|", " ").split()) / 4
        if total % 4:
            raise ValueError(f"tune {name} lasts {total:g} beats: make it whole bars of 4 (16 sixteenths each)")
        return [Blow(k.at / 4, k.length / 4, k.midi, 0.78) for k in keys], total

    def code(self) -> str:
        """This tune as Python, to change a chord, a player or a note by hand."""
        chords, parts, tunes = self.written
        rows = "".join(f"              {p!r},\n" for p in parts)
        notes = "".join(f"              {k!r}: {v!r},\n" for k, v in tunes.items())
        return (f'"""A tune of the band. Hear it: python -m vectorframes music band THIS_FILE.py -o tune.mp3"""\n'
                "from vectorframes.bigband import Band\nfrom vectorframes.pulse.clock import Clock\n\n"
                f"song = Band(Clock({self.clock.bpm!r}, {self.clock.bars}), {chords!r},\n             [\n{rows}             ],\n             tunes={{\n{notes}             }},\n"
                f"             feel={self.feel!r}, breaks={tuple(sorted(self.breaks))!r}, seed={self.seed}, loop={self.loop}, old={self.old})\n")

    # -- harmony
    def at(self, beat: float) -> tuple[int, tuple[int, ...]]:
        """(bass, pitch classes) of the chord that sounds."""
        beat %= self.clock.beats
        bar = int(beat // 4)
        _, row = next((e, bars[bar - b]) for b, e, _, bars in self.parts if b <= bar < e)
        return row[min(len(row) - 1, int((beat % 4) * len(row) / 4))]

    def hz(self, beat: float, step: int = 0, octave: int = 2) -> float:
        """A note of the chord of this beat, for the sounds of the picture: step 0, 2, 4, 7 as in `Song.hz`."""
        bass, pcs = self.at(beat)
        up, k = divmod(step, 7)
        pc = pcs[min(len(pcs) - 1, round(k / 2))]
        return 440 * 2 ** ((24 + bass % 12 + (pc - bass) % 12 + 12 * (octave + up) - 69) / 12)

    def sec(self, beat: float) -> float:
        """The second of a written beat, once the band has swung it."""
        whole, u = divmod(beat + 1e-9, 1)
        u = u * 2 * self.long if u < 0.5 else self.long + (u - 0.5) * 2 * (1 - self.long)
        return self.clock.at(whole + u)

    # -- who writes what
    def _solo(self, a: int, b: int, inst: str, rng) -> list[Blow]:
        """Eighths that aim at a note of the chord on each beat and slide into it, in phrases that breathe."""
        low, high = (RANGE[inst][0] + 7, RANGE[inst][1] - 2)
        out, beat, now, way = [], a * 4.0, (low + high) // 2, 1
        while beat < b * 4 - 1:
            size = int(rng.choice((5, 7, 9, 11, 13)))                           # notes of this phrase
            alone = bool({int(beat // 4), int((beat + 1) // 4)} & self.breaks)     # in a break everything hangs from the solo: it does not breathe
            beat += 0 if alone else float(rng.choice((0, 0.5, 0.5, 1)))
            for i in range(size):
                if beat >= b * 4 - 0.5:
                    break
                _, pcs = self.at(beat)
                strong, last = beat % 1 < 0.01, i == size - 1
                if now > high - 4 or now < low + 3 or rng.random() < 0.16:
                    way = -1 if now > (low + high) / 2 else 1
                near = [m for m in range(now - 9, now + 10) if m % 12 in pcs and m != now and low <= m <= high]
                ahead = [m for m in near if (m - now) * way > 0] or near
                target = min(ahead, key=lambda m: abs(m - now) + rng.uniform(0, 2.5))
                if not strong and not last and abs(target - now) > 2 and rng.random() < 0.6:        # a step that leads to the next beat
                    target = now + way * int(rng.choice((1, 2)))
                n = 1.5 if last else 0.5
                if strong and not last and rng.random() < 0.1:
                    n = 1.0
                how = "fall" if last and rng.random() < 0.35 else "shake" if last and inst in ("trumpet", "plunger") else "scoop" if i == 0 or (strong and rng.random() < 0.12) else ""
                if inst in ("trumpet", "plunger", "sax") and last and rng.random() < 0.3:
                    how = "growl"
                out.append(Blow(beat, n, target, 0.85 if strong else 0.68, how))
                now, beat = target, beat + n
            alone = bool({int(beat // 4), int((beat + 1) // 4)} & self.breaks)
            beat = math.ceil(beat * 2) / 2 + (0 if alone else float(rng.choice((0.5, 1, 1.5))))
        return out

    def _walk(self, a: int, b: int, rng) -> list[Blow]:
        out, now = [], 38
        for beat in range(a * 4, b * 4):
            bass, pcs = self.at(beat)
            new = beat == a * 4 or beat % 4 == 0 or self.at(beat - 1)[0] != bass
            after = self.at(beat + 1)[0]
            goal = min((after % 12 + 12 * k for k in range(2, 6) if 28 <= after % 12 + 12 * k <= 52), key=lambda m: abs(m - now))
            if new:
                near = [m for m in range(28, 51) if m % 12 == bass % 12]
                note = min(near, key=lambda m: abs(m - now))
            elif beat % 4 == 3 or after != bass:                              # the last beat leads into the next chord from a semitone or a fifth
                note = goal + int(rng.choice((-1, 1, -1, 7 if goal < 44 else -5)))
            else:
                near = [m for m in range(max(28, now - 7), min(52, now + 8)) if m % 12 in pcs and m != now]
                note = int(rng.choice(near)) if near else now
            now = note
            out.append(Blow(beat, 0.92, now, 0.85 if beat % 2 else 0.75))
        return out

    # -- sound
    def render(self) -> tuple[np.ndarray, np.ndarray]:
        """(the music, a flat curve: here nobody ducks for the kick)."""
        ck, rng = self.clock, np.random.default_rng(self.seed * 101 + 7)
        tail = 0.0 if self.loop else 1.6
        drums, low, keys, reeds, brass = (synth.Track(ck.duration + tail) for _ in range(5))

        def drum(name, beat, vel, take=0):
            _, level, _, pan = studio.DRUMS[name]
            drums.put(studio.drum(name, take), max(0.0, self.sec(beat) + rng.uniform(-0.003, 0.004)), level * vel, pan)

        def play(inst, b: Blow, pan, gain, side=0, track=None):
            start = self.sec(b.beat)
            length = self.sec(b.beat + b.length) - start
            length *= 0.62 if b.length <= 0.5 and b.beat % 1 < 0.01 and self.feel == "ragtime" else 0.93 if b.length > 0.5 else 0.88
            late = rng.uniform(0, 0.012) if side else rng.uniform(0, 0.005)
            x = _wind(inst, b.midi, max(40, round(length * 1000 / 10) * 10), max(1, min(10, round(b.vel * 10))), side, b.how)
            (track or (reeds if inst in ("sax", "clarinet") else brass if inst in ("trumpet", "trombone", "plunger") else keys)).put(
                x, start + late, studio.VOICES[inst][1] * gain * (0.4 + 0.6 * b.vel), pan)

        def sing(who, notes, gain=1.0):
            if who not in SECTIONS:
                pan = {"clarinet": -0.15, "sax": -0.2, "trombone": 0.15, "xylophone": 0.3}.get(who, 0.12)
                for n in _octave(notes, who):
                    play(who, n, pan, LOUD[who] * 1.5 * gain)
                return
            groups = [SECTIONS["brass"], SECTIONS["saxes"]] if who == "tutti" else [SECTIONS[who]]
            for group in groups:
                for n in _octave(notes, group[0][0]):
                    voices = _voicing(n.midi, self.at(n.beat)[1], len(group), self.feel not in GAMES)
                    for i, ((inst, pan), midi) in enumerate(zip(group, voices, strict=False)):
                        play(inst, dataclasses.replace(n, midi=max(40, midi), vel=n.vel * (1 if i == 0 else 0.86)), pan, LOUD[inst] * gain * 1.9 / len(group) ** 0.62, side=(0, 1, -1, 2, -2)[i % 5])

        for p, (a, b, names, _) in enumerate(self.parts):
            last = p == len(self.parts) - 1
            stop = b - (1 if last and not self.loop else 0)
            tunes = self._written(a, stop, names)
            open_ = lambda beat, tunes=tunes: not any(n.beat - 0.3 <= beat < n.beat + n.length - 0.05 for ns in tunes.values() for n in ns)
            rest = lambda beat: int(beat // 4) in self.breaks and beat % 4 >= 1
            for name in names:
                role, colon, who = name.partition(":")
                if not colon:
                    self._rhythm(name, a, stop, rng, drum, lambda inst, n, pan, gain, side=0: play(inst, n, pan, gain, side, low if inst in ("upright", "tuba", "slap", "chip_soft") else keys), rest, fill=not last or self.loop)
                elif role not in ROLES:
                    sing(who, tunes[name], 1.1)
                elif role == "solo":
                    sing(who, self._solo(a, stop, {"trumpets": "trumpet", "saxes": "sax", "trombones": "trombone", "brass": "trumpet", "tutti": "trumpet"}.get(who, who), rng), 1.15)
                else:
                    sing(who, [n for n in self._backing(role, a, stop, who, rng, open_) if not rest(n.beat)], {"answer": 1.15, "hits": 0.9, "pad": 0.5}[role])
            if "drums" in names and a and a * 4 not in self.breaks:
                drum("crash", a * 4, 0.8)
        if not self.loop:                                                    # the button: everybody, short, and then long
            end = (ck.bars - 1) * 4
            top = min((m for m in range(74, 86) if m % 12 == self.at(end)[0] % 12), default=79)
            for beat, n, how in ((end, 0.5, ""), (end + 1, 2.6, "fp")):
                for who in {"chip": ("chips",), "battle": ("strings", "chips")}.get(self.feel, ("tutti",)):
                    sing(who, [Blow(beat, n, top, 1.0, how)], 1.0)
                root = 28 + (self.at(end)[0] - 28) % 12
                play({"ragtime": "tuba", "chip": "chip_soft", "battle": "slap"}.get(self.feel, "upright"), Blow(beat, n, root, 1.0), 0, 1.6, track=low)
                if self.feel in GAMES:
                    play("crunch" if self.feel == "battle" else "chip", Blow(beat, n, root + 12, 1.0), 0, 1.2)
                drum("kick", beat, 1.3)
                drum("snare", beat, 1.0)
            drum("crash", end + 1, 1.5)
        x = self._desk(drums, low, keys, reeds, brass, rng)
        return x * self.volume, np.ones(len(x))

    def _written(self, a: int, b: int, names: list[str]) -> dict[str, list[Blow]]:
        out = {}
        for name in names:
            role, colon, _ = name.partition(":")
            if colon and role not in ROLES:
                tune, move = _ROLE.match(role).groups()
                notes, size = self.tunes[tune]
                notes = [dataclasses.replace(n, midi=n.midi + int(move or 0)) for n in notes]
                rows = [dataclasses.replace(n, beat=a * 4 + k * size + n.beat) for k in range(math.ceil((b - a) * 4 / size)) for n in notes if a * 4 + k * size + n.beat < b * 4]
                for i, n in enumerate(rows):                                   # a hand-written line is played by a person: accents, and what ends a phrase
                    after = rows[i + 1].beat - n.beat - n.length if i + 1 < len(rows) else 4
                    before = n.beat - rows[i - 1].beat - rows[i - 1].length if i else 4
                    how = "" if n.length < 1 else "shake" if n.length >= 2.5 and self.feel == "swing" else "scoop" if before >= 1 else "fall" if after >= 1 and self.feel != "ragtime" and n.length <= 2 else ""
                    rows[i] = dataclasses.replace(n, vel=min(1, 0.72 + 0.14 * (n.beat % 1 > 0.01 and n.length >= 1) + 0.1 * (n.length >= 1) + 0.06 * (n.beat % 2 < 0.01)), how=how)
                out[name] = rows
        return out

    def _backing(self, role: str, a: int, b: int, who: str, rng, open_) -> list[Blow]:
        centre = {"saxes": 67, "trombones": 62, "trumpets": 72, "brass": 72, "tutti": 74}.get(who, 72)
        near = lambda beat, c: min((m for m in range(c - 7, c + 8) if m % 12 in self.at(beat)[1]), key=lambda m: abs(m - c))
        out = []
        if role == "pad":
            step = 4
            for beat in range(a * 4, b * 4, step):
                row = [beat] + [beat + 2] * (self.at(beat)[0] != self.at(beat + 2)[0])
                for i, at in enumerate(row):
                    centre = near(at, centre)
                    out.append(Blow(at, 4 / len(row) - 0.1, centre, 0.5, "swell" if i == 0 else ""))
            return out
        riff = RIFFS[self.feel][int(rng.integers(len(RIFFS[self.feel])))]
        for start in range(a * 4, b * 4, 8):
            for i, (at, n) in enumerate(riff):
                if start + at < b * 4 and (role != "answer" or open_(start + at)):
                    out.append(Blow(start + at, n, near(start + at, centre + (3 if i % 2 else 0)), 0.88, "fall" if n >= 1 and self.feel != "ragtime" else ""))
            if role == "answer":                                               # and a run of its own where there is a hole of a beat
                for at in np.arange(0, 7.5, 1.0):
                    beat = start + at
                    if beat + 1 < b * 4 and open_(beat) and open_(beat + 0.5) and not any(abs(n.beat - beat) < 1 for n in out) and rng.random() < 0.7:
                        m = near(beat, centre + 2)
                        out += [Blow(beat, 0.5, m, 0.8), Blow(beat + 0.5, 0.5, near(beat, m + 4), 0.75)]
        return sorted(out, key=lambda n: n.beat)

    def _rhythm(self, name: str, a: int, b: int, rng, drum, play, rest, fill: bool) -> None:
        if name in ("guitar", "arp", "half") or self.feel in GAMES and name != "toms":
            return self._game(name, a, b, rng, drum, play, rest, fill)
        rag, noir = self.feel == "ragtime", self.feel == "noir"
        if name == "bass":
            if rag:
                for beat in range(a * 4, b * 4, 2):
                    if not rest(beat):
                        bass, pcs = self.at(beat)
                        fifth = next((p for p in pcs if (p - bass) % 12 in (6, 7, 8)), bass % 12)
                        root = 29 + (bass - 29) % 12
                        play("tuba", Blow(beat, 0.9, root if beat % 4 == 0 or self.at(beat - 2)[0] != bass else 29 + (fifth - 29) % 12, 0.85), 0.0, 0.72)
            else:
                for n in self._walk(a, b, rng):
                    if not rest(n.beat):
                        play("upright", n, -0.05, 1.7)
        elif name == "piano":
            for bar in range(a, b):
                beats = [1, 3] if rag else [[0, 1.5], [1.5, 3], [0.5, 2.5], [1.5]][int(rng.integers(4))]
                for at in beats:
                    beat = bar * 4 + at
                    if rest(beat):
                        continue
                    _, pcs = self.at(beat)
                    for i, m in enumerate(sorted(58 + (p - 58) % 12 for p in pcs)):
                        play("ragtime" if not noir else "piano", Blow(beat, 0.5, m, 0.62), -0.3 + 0.12 * i, 0.62)
                if rag and bar % 4 == 3 and not rest(bar * 4 + 2):             # the right hand fills in the last bar of each phrase
                    _, pcs = self.at(bar * 4 + 2)
                    row = sorted(72 + (p - 72) % 12 for p in pcs)
                    for i in range(4):
                        play("ragtime", Blow(bar * 4 + 2 + i * 0.5, 0.5, row[i % len(row)] + 12 * (i // len(row)), 0.75), 0.15, 0.8)
        elif name == "toms":                                                   # the jungle drums of 1936
            for bar in range(a, b):
                for i, c in enumerate("LllHLlHl" if bar % 2 == 0 else "LlHlLHHl"):
                    if not rest(bar * 4 + i / 2):
                        drum("tom" if c in "Ll" else "high_tom", bar * 4 + i / 2, 0.8 if c.isupper() else 0.4, take=i % 3)
                for i in (1, 3):
                    drum("foot_hat", bar * 4 + i, 0.8)
        else:
            soft = name == "brushes" or noir
            for bar in range(a, b):
                turn = fill and bar == b - 1 and not soft
                for s in range(8):
                    beat, on = bar * 4 + s / 2, s % 2 == 0
                    if rest(beat):                                            # a break is not a silence: the foot keeps the time
                        if on:
                            drum("foot_hat", beat, 1.1)
                        continue
                    if turn and s >= 4:                                       # two beats that announce the next part
                        drum(("snare", "snare", "high_tom", "tom")[s - 4], beat, 1.0 + 0.1 * (s - 4), take=s % 3)
                        if s % 2 == 0:
                            drum("kick", beat, 0.9)
                        continue
                    if rag:
                        if s in (0, 4):
                            drum("kick", beat, 1.0)
                        if s in (2, 6):
                            drum("snare", beat, 0.95, take=bar % 3)
                        elif s in (3, 7) and rng.random() < 0.45:
                            drum("snare", beat, 0.35, take=1)
                        drum("block" if s % 3 else "low_block", beat, 0.5 if s in (0, 3, 6) else 0.16)
                        if s == 4 and bar % 4 == 3:
                            drum("cowbell", beat, 0.7)
                        continue
                    if on:
                        drum("kick", beat, 0.55 if s % 4 == 0 else 0.38)      # felt more than heard
                    if s in (0, 2, 3, 4, 6, 7):
                        drum("brush" if soft else "ride", beat, (1.1 if s in (2, 6) else 0.8) if on else 0.55, take=s % 4)
                    if s in (2, 6):
                        drum("foot_hat", beat, 0.9)
                        if not soft:
                            drum("snare", beat, 0.42, take=2)
                    elif not soft and rng.random() < 0.16:                    # the left hand talks
                        drum("snare", beat, float(rng.choice((0.3, 0.45, 0.9))), take=s % 3)

    def _game(self, name: str, a: int, b: int, rng, drum, play, rest, fill: bool) -> None:
        """The rhythm of a battle: sixteenths that do not let go."""
        chip = self.feel == "chip"
        root = lambda beat, low: low + (self.at(beat)[0] - low) % 12
        for bar in range(a, b):
            at = bar * 4
            if name == "bass":
                inst, gain = ("chip_soft", 1.5) if chip else ("slap", 1.25)
                row = ((0, 0.5, 0), (0.5, 0.5, 12), (1, 0.5, 0), (1.5, 0.5, 12), (2, 0.5, 7), (2.5, 0.5, 12), (3, 0.5, 0), (3.5, 0.5, 12)) if chip else (
                    (0, 0.5, 0), (0.5, 0.25, 0), (0.75, 0.25, 0), (1, 0.5, 0), (1.5, 0.25, 12), (1.75, 0.25, 0), (2, 0.5, 0), (2.5, 0.25, 0), (2.75, 0.25, 0), (3, 0.5, 0), (3.5, 0.5, 12))
                for s, n, up in row:
                    if not rest(at + s):
                        up = next(((p - self.at(at + s)[0]) % 12 for p in self.at(at + s)[1] if (p - self.at(at + s)[0]) % 12 in (6, 7, 8)), 0) if up == 7 else up
                        play(inst, Blow(at + s, n, root(at + s, 36 if chip else 31) + up, 0.9 if s % 1 == 0 else 0.7), 0.0, gain)
            elif name == "guitar":                                            # muted eighths with the 3 + 3 + 2 on top; one on each side
                for s in range(8):
                    if not rest(at + s / 2):
                        loud = s in (0, 3, 6)
                        for side, pan in ((-1, -0.6), (1, 0.6)):
                            play("crunch", Blow(at + s / 2, 0.5, root(at + s / 2, 40), 0.95 if loud else 0.55), pan, 0.95 if loud else 0.85, side)
            elif name == "piano":
                for s in (0, 1.5, 3):
                    if not rest(at + s):
                        for i, m in enumerate(sorted(60 + (p - 60) % 12 for p in self.at(at + s)[1])):
                            play("chip" if chip else "grand", Blow(at + s, 1 if s < 3 else 0.5, m, 0.7), -0.3 + 0.2 * i, 0.3 if chip else 0.75)
            elif name == "arp":
                for s in range(16):
                    beat = at + s / 4
                    if not rest(beat):
                        tones = sorted(64 + (p - 64) % 12 for p in self.at(beat)[1][:3])
                        tones = [*tones, tones[0] + 12]
                        play("chip" if chip or self.feel == "battle" else "piano", Blow(beat, 0.25, tones[(0, 1, 2, 3, 2, 1, 2, 3)[s % 8]] , 0.75 if s % 4 == 0 else 0.5), 0.45 * math.sin(s * 0.8), 0.26)
            else:
                kick, snare, hat = ("chip_kick", "chip_snare", "chip_hat") if chip else ("kick", "snare", "hat")
                turn = fill and bar == b - 1
                for s in range(16):
                    beat = at + s / 4
                    if rest(beat):
                        if s % 4 == 0:
                            drum(hat, beat, 1.2)
                        continue
                    if turn and s >= 8:                                       # a roll that grows into the next part
                        drum(snare if s % 4 < 2 or chip else ("high_tom" if s < 12 else "tom"), beat, 0.7 + 0.06 * (s - 8), take=s % 3)
                        if s % 4 == 0:
                            drum(kick, beat, 1.2)
                        continue
                    if name == "half":
                        if s in (0, 6):
                            drum(kick, beat, 1.3)
                        if s == 8:
                            drum(snare, beat, 1.4)
                        if s % 2 == 0:
                            drum(hat, beat, 0.9 if s % 4 == 0 else 0.55, take=s % 3)
                        continue
                    if s in ((0, 6, 8) if chip else (0, 3, 6, 8, 11) if bar % 2 else (0, 2, 6, 8, 10)):
                        drum(kick, beat, (1.25 if s % 8 == 0 else 0.95) * (1 if chip else 0.75))
                    if s in (4, 12):
                        drum(snare, beat, 1.3, take=bar % 3)
                    elif s == 15 and bar % 2:
                        drum(snare, beat, 0.5, take=1)
                    if s % 2 == 0:
                        drum("open_hat" if s == 14 and not chip else hat, beat, 1.0 if s % 4 == 0 else 0.7, take=s % 3)

    def _desk(self, drums, low, keys, reeds, brass, rng) -> np.ndarray:
        for track, amount in ((drums, 0.14), (keys, 0.16), (reeds, 0.24), (brass, 0.28)):
            track.room(amount, 0.95)
        x = drums.a * ({"chip": 1.0, "battle": 1.45}.get(self.feel, 1.7)) + low.a + keys.a + reeds.a + brass.a
        if (old := max(0.0, min(1.0, self.old))) > 0:
            mid, side = x.mean(1), (x[:, 0] - x[:, 1]) / 2
            x = np.stack([mid + side * (1 - 0.85 * old), mid - side * (1 - 0.85 * old)], 1)
            x = np.stack([synth.band(x[:, c], 35 + 150 * old**2, 16000 - 11200 * old**0.7, 0.45) for c in (0, 1)], 1)
        x = x / max(1e-6, float(np.sqrt((x**2).mean()))) * 0.25
        x = np.tanh(x * (1 + 0.7 * old)) / (1 + 0.45 * old)                     # the tape
        if old > 0.5:
            n, t = len(x), np.arange(len(x)) / synth.SR
            dust = np.zeros(n)
            at = rng.integers(0, n, int(len(x) / synth.SR * 22 * (old - 0.4)))
            dust[at] = rng.uniform(-1, 1, len(at)) ** 3
            hiss = synth.band(rng.uniform(-1, 1, n), 1200, 7000) * (1 + 0.5 * np.sin(math.tau * 1.3 * t))
            x = x + (synth.band(dust, 700, 7000) * 1.3 + hiss * 0.012)[:, None] * (old - 0.3)
        return x * 1.45


# ----------------------------------------------------------------------------- tunes that the tool writes
FORMS = {                                      # A and bridge, as steps over the tonic: (semitones, kind)
    "swing": (("i6 | i6 | i6 | i6 | iv6 | iv6 | i6 | V7", "i6 | bVI7 | i6 | bVI7 | iim7b5 | V7 | i6 | V7"), ("iv6 | iv6 | i6 | i6 | II7 | II7 | V7 | V7",)),
    "ragtime": (("I | VI7 | II7 | V7 | I | VI7 | II7 V7 | I", "I | #idim7 | iim7 | V7 | I I7 | IV #ivdim7 | I V7 | I"), ("III7 | III7 | VI7 | VI7 | II7 | II7 | V7 | V7",)),
    "chip": (("i | i | bVII | bVII | bVI | bVI | V | V", "i | bIII | iv | V | i | bIII | iv V | i"), ("iv | iv | i | i | bVI | bVI | V | V",)),
    "battle": (("i | i | bIII | bVII | bVI | bVII | iv | V", "i | bVI | bVII | v | bVI | bVII | V | V"), ("bVI | bVII | bIII | v | bVI | iv | V | V",)),
    "noir": (("i6 | bVI7 | V7 | i6 | iv6 | i6 | bVI7 V7 | i6",), ("iv6 | bVII7 | i6 | i6 | bVI7 | bVI7 | V7 | V7",)),
}
_ROMAN = re.compile(r"^([#b]?)(VII|III|VI|IV|II|V|I|vii|iii|vi|iv|ii|v|i)(.*)$")
_DEGREE = {"i": 0, "ii": 2, "iii": 4, "iv": 5, "v": 7, "vi": 9, "vii": 11}
CELLS = {                                      # the rhythm of two bars: (beat, beats)
    "swing": (((0, 0.5), (0.5, 0.5), (1, 0.5), (1.5, 1), (3, 0.5), (3.5, 2)), ((0.5, 0.5), (1, 0.5), (1.5, 0.5), (2, 1), (3.5, 1.5)), ((0, 1), (1.5, 0.5), (2, 0.5), (2.5, 1.5), (4.5, 0.5), (5, 1))),
    "ragtime": (((0, 0.5), (0.5, 1), (1.5, 0.5), (2, 0.5), (2.5, 1), (3.5, 1), (4.5, 0.5), (5, 0.5), (5.5, 0.5), (6, 1)), ((0, 0.5), (0.5, 0.5), (1, 0.5), (1.5, 1), (2.5, 0.5), (3, 0.5), (3.5, 1), (5, 0.5), (5.5, 0.5), (6, 1.5))),
    "chip": (((0, 0.5), (0.5, 0.5), (1, 0.25), (1.25, 0.25), (1.5, 0.5), (2.5, 0.5), (3, 1), (4.5, 0.5), (5, 0.5), (5.5, 1.5)), ((0, 0.75), (0.75, 0.75), (1.5, 0.5), (2, 0.5), (3, 0.5), (3.5, 0.5), (4, 0.75), (4.75, 0.75), (5.5, 1))),
    "battle": (((0, 0.5), (0.5, 0.5), (1, 1), (2, 0.5), (2.5, 1), (3.5, 2.5)), ((0, 0.75), (0.75, 0.75), (1.5, 0.5), (2, 1.5), (3.5, 0.5), (4, 1), (5, 2)), ((0, 1.5), (1.5, 0.5), (2, 1), (3, 0.5), (3.5, 0.5), (4, 1.5), (5.5, 1.5))),
    "noir": (((0, 1.5), (1.5, 0.5), (2, 2), (4.5, 0.5), (5, 2)), ((0.5, 0.5), (1, 0.5), (1.5, 2), (4, 1), (5, 0.5), (5.5, 1.5))),
}


def _named(text: str, tonic: int) -> str:
    def one(c: str) -> str:
        m = _ROMAN.match(c)
        step = _DEGREE[m[2].lower()] + {"#": 1, "b": -1, "": 0}[m[1]]
        kind = m[3] if m[3].startswith(("m", "dim")) else ("m" if m[2].islower() else "") + m[3]
        return NAMES[(tonic + step) % 12] + kind
    return " | ".join(" ".join(one(c) for c in bar.split()) for bar in text.split("|"))


def _key(tune: list[Blow]) -> tuple[int, bool]:
    """(tonic, minor) of a tune: the scale that holds it, its longest, first and last notes, and a minor third that sounds more than the major one."""
    weight = np.zeros(12)
    for n in tune:
        weight[n.midi % 12] += n.length
    best, longest = [], max(tune, key=lambda n: (n.length, n.beat))
    for tonic in range(12):
        for minor, scale in ((True, (0, 2, 3, 5, 7, 8, 10)), (False, (0, 2, 4, 5, 7, 9, 11))):
            at = [weight[(tonic + s) % 12] for s in scale]
            best.append((sum(at) + 0.5 * at[0] + 0.3 * at[4] + 0.2 * at[2] + (longest.midi % 12 == tonic) + 0.5 * (tune[-1].midi % 12 == tonic) + 0.25 * (tune[0].midi % 12 == tonic) + 0.01 * minor, tonic, minor))
    _, tonic, minor = max(best)
    return tonic, minor


def harmonize(tune: str, feel: str = "battle") -> tuple[str, int, bool]:
    """(chords, tonic, minor) for a tune of yours, a chord per bar, in the colours of a feel: the one that holds most of each bar."""
    notes, beats = Band._tune("A", tune)
    tonic, minor = _key(notes)
    jazz = feel not in GAMES
    table = ({"i": "6", "iv": "6", "V": "7", "bVI": "7", "bVII": "7" if jazz else "", "bIII": "", "iim7b5": None} if minor else {"I": "", "IV": "", "V": "7", "vi": "", "ii": "m7", "II7": None, "VI7": None})
    options = []
    for name, more in table.items():
        if more is None and not jazz:
            continue
        text = _named(name + (more if jazz and more else ""), tonic)
        options.append((text, chord(text)[1], name))
    out, before, bars = [], "", int(beats // 4)
    for bar in range(bars):
        inside = [n for n in notes if bar * 4 <= n.beat < bar * 4 + 4]
        def score(option, bar=bar, inside=inside, before=before):
            text, pcs, name = option
            fit = sum((n.length + (n.beat % 2 == 0)) * (1 if n.midi % 12 in pcs[:3] else 0.4 if n.midi % 12 in pcs else -0.6) for n in inside)
            return fit + (1.5 if name in ("i", "I") and bar == 0 else 0) + (1.2 if name == "V" and bar == bars - 1 else 0) - (0.8 if text == before else 0)
        before = max(options, key=score)[0]
        out.append(before)
    return " | ".join(out), tonic, minor


def _write(feel: str, chords: str, rng, centre: int = 74) -> str:
    """Eight bars: an idea, the idea over the next chords, the idea again, and an end. It is a tune because it repeats."""
    rows, cell = _chords(chords), CELLS[feel][int(rng.integers(len(CELLS[feel])))]
    last = CELLS[feel][int(rng.integers(len(CELLS[feel])))][:3]
    shape = np.cumsum(rng.choice((-2, -1, 1, 1, 2, 3, -3), len(cell)))
    shape = np.clip(shape - shape[0], -5, 6)
    out: list[tuple[float, float, int]] = []
    for k in range(4):
        part = [*last, (4, 3)] if k == 3 else cell
        for i, (at, n) in enumerate(part):
            row = rows[(k * 2 + int(at // 4)) % len(rows)]
            bass, pcs = row[min(len(row) - 1, int(at % 4 * len(row) / 4))]
            tones = [m for m in range(centre - 14, centre + 15) if m % 12 in pcs]
            if k == 3 and i == len(part) - 1:
                tones = [m for m in tones if m % 12 == bass % 12]
            want = centre + 1.9 * shape[i % len(shape)] + (2 if k == 2 else 0)
            midi = min(tones, key=lambda m: abs(m - want))
            if n <= 0.5 and at % 1 > 0.01 and i + 1 < len(part) and k < 3 and i % 2:     # a small step from below into the next note
                midi += int(rng.choice((-1, 0)))
            out.append((k * 8 + at, n, midi))
    text, now = [], 0.0
    for at, n, midi in out:
        if at > now + 1e-6:
            text.append(f"-:{round((at - now) * 4)}")
        text.append(f"{NAMES[midi % 12]}{midi // 12 - 1}:{round(n * 4)}")
        now = at + n
    return " ".join([*text, f"-:{round((32 - now) * 4)}"] if now < 32 else text)


BPM = {"swing": 225, "ragtime": 200, "noir": 100, "chip": 150, "battle": 180}


def _ideas(feel: str, key: str, seed: int, theme: str) -> tuple[str, str, dict[str, str]]:
    """(chords of the theme, chords of the bridge, the two tunes)."""
    rng = np.random.default_rng(seed * 977 + len(feel))
    tonic = pitch(key or {"swing": "D", "ragtime": "C", "noir": "C", "chip": "A", "battle": "D"}[feel], "key")[0]
    a = _named(FORMS[feel][0][int(rng.integers(len(FORMS[feel][0])))], tonic)
    b = _named(FORMS[feel][1][0], tonic)
    if theme:
        size = Band._tune("A", theme)[1] / 4
        if size not in (2, 4, 8):
            raise ValueError(f"the theme has {size:g} bars: write 2, 4 or 8")
        a, own, minor = harmonize(theme, feel)
        if key:
            move = (tonic - own + 6) % 12 - 6
            theme = " ".join(_moved(x, move) for x in theme.replace("|", " ").split())
            a = harmonize(theme, feel)[0]
        tonic = tonic if key else own
        b = _named(FORMS[feel][1][0] if minor == (feel != "ragtime") else ("bVI | bVII | v | i | bVI | iv | V | V" if minor else "IV | V | iii | vi | IV | ii | V | V"), tonic)
    tunes = {"A": theme or _write(feel, a, rng), "B": _write(feel, b, rng, 70)}
    return a, b, tunes


def compose(feel: str = "swing", *, key: str = "", bpm: float = 0.0, seed: int = 1, bars: int = 0, loop: bool = False, old: float | None = None, theme: str = "", volume: float = 1.0) -> Band:
    """A whole original tune: introduction, theme, bridge, solo, and the theme with everybody. bars: 12 or more; 45 has room for everything.
    theme: a tune of yours, as in `tunes`, of 2, 4 or 8 bars. Give the same one to several feels and a story has its leitmotif: the meeting, the fight and the farewell of one character."""
    if feel not in FEELS:
        raise ValueError(f"no feel {feel!r}: use {', '.join(FEELS)}")
    bpm, bars = bpm or BPM[feel], bars or {"swing": 45, "ragtime": 45, "noir": 29, "chip": 29, "battle": 45}[feel]
    if bars < 12:
        raise ValueError("a tune of the band needs 12 bars or more")
    frames = max(1, round(bars * 4 * 60 / bpm * 30))
    clock = Clock(60 * 30 * bars * 4 / frames, bars)                           # the nearest tempo that ends on a frame
    a, b, tunes = _ideas(feel, key, seed, theme)
    if feel in GAMES:
        return _fight(feel, clock, a, b, tunes, seed, loop, old or 0.0, volume)
    old = 0.3 if old is None else old
    first, second, solo, beat, back = {
        "swing": ("trumpets", "saxes", "clarinet", "drums bass piano", "hits:trombones"),
        "ragtime": ("clarinet", "xylophone", "ragtime", "drums bass piano", "hits:trombones"),
        "noir": ("plunger", "sax", "plunger", "brushes bass piano", "pad:saxes")}[feel]
    intro = {"swing": "toms bass hits:saxes", "ragtime": "drums bass hits:brass", "noir": "bass pad:saxes"}[feel]
    answer = {"swing": "answer:saxes", "ragtime": "answer:trumpets", "noir": "answer:trombones"}[feel]
    plan = [(4, intro, a), (8, f"{beat} A:{first} {answer}", a), (8, f"{beat} B:{second} {back}", b), (8, f"{beat} solo:{solo} {back}", a), (8, f"{beat} solo:{'trumpet' if feel != 'noir' else 'clarinet'} answer:saxes", a)]
    finale = (8, f"{beat} A:tutti" if feel != "noir" else f"{beat} A:{first} answer:brass pad:saxes", a)
    left, parts, bar = bars - 8 - (0 if loop else 1), [], 0
    for size, who, harmony in plan:
        if left - bar < size:
            break
        parts.append((bar, who, harmony))
        bar += size
    if left > bar:                                                          # what is left over announces the last theme
        parts.append((bar, intro, a))
        bar = left
    parts.append((bar, finale[1], finale[2]))
    return Band(clock, a, parts, tunes=tunes, feel=feel, breaks=(bar - 1,) if feel != "noir" and "solo" in parts[-2][1] else (), seed=seed, loop=loop, old=old, volume=volume)


def _moved(token: str, by: int) -> str:
    """"D5+F5:4" some semitones away."""
    names, colon, length = token.partition(":")
    if names == "-" or not by:
        return token
    return "+".join(f"{NAMES[(k.midi + by) % 12]}{(k.midi + by) // 12 - 1}" for k in read(names)) + colon + length


def _up(chords: str, by: int) -> str:
    return " | ".join(" ".join(NAMES[(pitch(c, "chord")[0] + by) % 12] + pitch(c, "chord")[1] for c in bar.split()) for bar in chords.split("|"))


def _fight(feel: str, clock: Clock, a: str, b: str, tunes: dict[str, str], seed: int, loop: bool, old: float, volume: float) -> Band:
    """Riff, theme, theme thicker, bridge at half speed, and the theme two semitones higher."""
    if feel == "chip":
        plan = [(4, "drums bass arp", a), (8, "drums bass piano A:chip_lead", a), (8, "half bass arp B:bell pad:strings", b)]
        last = ("drums bass arp A:chip_lead A-12:synth_keys hits:chips", a)
    else:
        plan = [(4, "drums bass guitar hits:strings", a), (8, "drums bass guitar A:chip_lead", a), (8, "drums bass guitar arp A:strings A:chip_lead", a), (8, "half bass arp B:grand B:strings", b)]
        up = "" if loop else "+2"                                              # a loop has to come back to where it began
        last = (f"drums bass guitar arp A{up}:guitar A{up}:strings A{up}:chip_lead", a if loop else _up(a, 2))
    left, parts, bar = clock.bars - 8 - (0 if loop else 1), [], 0
    for size, who, harmony in plan:
        if left - bar < size:
            break
        parts.append((bar, who, harmony))
        bar += size
    if left > bar:
        parts.append((bar, *plan[0][1:]))
    parts.append((left, *last))
    return Band(clock, a, parts, tunes=tunes, feel=feel, seed=seed, loop=loop, old=old, volume=volume)


LEVELS = {                                     # what plays at each intensity of a storyboard: harmony, pulse, the tune, its bridge
    "swing": ("bass piano pad:saxes", "drums bass piano hits:trombones", "drums bass piano A:trumpets answer:saxes", "drums bass piano B:saxes hits:trombones"),
    "ragtime": ("bass piano", "drums bass piano hits:trombones", "drums bass piano A:clarinet answer:trumpets", "drums bass piano B:xylophone hits:trombones"),
    "noir": ("bass pad:saxes", "brushes bass piano pad:saxes", "brushes bass piano pad:saxes A:plunger", "brushes bass piano B:sax answer:trombones"),
    "chip": ("bass arp", "drums bass arp", "drums bass piano A:chip_lead", "half bass arp B:bell pad:strings"),
    "battle": ("bass arp pad:strings", "drums bass guitar arp", "drums bass guitar arp A:strings A:chip_lead", "drums bass guitar B:guitar hits:strings"),
}


class BandScore(Score):
    """The band under a voice: a `music.Score` whose mood is a feel. The storyboard says when it grows, in seconds, and the band changes on the nearest bar."""

    def __init__(self, feel: str, parts: list[tuple[float, int]] | None = None, *, bpm: float = 0, transpose: int = 0, seed: int = 1, ending: str = "resolve", theme: str = "") -> None:
        super().__init__("curious", parts, bpm=bpm or BPM[feel], transpose=transpose, seed=seed, ending=ending, name=feel)
        self.feel, self.theme = feel, theme
        self.ideas = _ideas(feel, "", seed, theme)

    def again(self, seed: int) -> BandScore:
        return BandScore(self.feel, self.cues, bpm=self.bpm, transpose=self.transpose, seed=seed, ending=self.ending, theme=self.theme)

    def _plan(self, duration: float) -> tuple[int, list[tuple[int, int, int]]]:
        """(bars, [(from, to, intensity)]): the tempo, at most 8 % away, in which the changes of the story fall nearest to a bar."""
        cues = [(t, k) for t, k in self.cues if t < duration]
        exact = duration * self.bpm / 240
        options = range(max(1, math.floor(exact * 0.92)), math.ceil(exact * 1.08) + 1)
        miss = lambda n: sum(abs(t * n / duration - round(t * n / duration)) * duration / n for t, _ in cues) + abs(n / exact - 1) * 2
        bars = min(options, key=miss)
        rows: list[list[int]] = []
        for t, k in cues:
            at = min(round(t * bars / duration), bars - 1)
            if rows and rows[-1][0] == at:
                rows[-1][1] = k
            else:
                rows.append([at, k])
        if rows[0][0]:
            rows[0][0] = 0
        return bars, [(a, rows[i + 1][0] if i + 1 < len(rows) else bars, k) for i, (a, k) in enumerate(rows)]

    def parts(self, duration: float) -> list[Part]:
        bars, rows = self._plan(duration)
        return [Part(a * duration / bars, b * duration / bars, k, (b - a) * 4, 240 * bars / duration) for a, b, k in rows]

    def band(self, duration: float) -> Band:
        bars, rows = self._plan(duration)
        a, b, tunes = self.ideas
        levels, parts, sung = LEVELS[self.feel], [], 0
        for start, end, k in rows:
            for bar in range(start, end, 8) if k == 3 else (start,):                # the tune and its bridge take turns
                who = levels[3 if k == 3 and sung % 2 else max(0, k - 1)]
                harmony = b if k == 3 and sung % 2 else a
                sung += k == 3
                parts.append((bar, who, _up(harmony, self.transpose) if self.transpose else harmony))
        if self.transpose:
            tunes = {n: " ".join(_moved(x, self.transpose) for x in t.replace("|", " ").split()) for n, t in tunes.items()}
        frames = max(1, round(duration * 30))
        return Band(Clock(60 * 30 * bars * 4 / frames, bars), parts[0][2], parts, tunes=tunes, feel=self.feel, seed=self.seed, loop=self.ending == "cut" or bars < 3, old=0.0 if self.feel in GAMES else 0.3)

    def notes(self, duration: float) -> list[Note]:
        band = self.band(duration)
        return sorted((Note(band.sec(n.beat), name.partition(":")[2], n.midi, n.length * band.clock.beat, n.vel, 0.0)
                       for a, b, names, _ in band.parts for name, ns in band._written(a, b, names).items() for n in ns), key=lambda n: n.t)

    def render(self, duration: float) -> tuple[list[float], list[float]]:
        """Stereo at 48 kHz, about -20 LUFS, as long as the video."""
        x, size = self.band(duration).render()[0], math.ceil(duration * synth.SR)
        x = np.pad(x[:size], ((0, max(0, size - len(x))), (0, 0)))
        for a, b, k in self._plan(duration)[1]:
            if not k:                                                        # only when the storyboard asks for its silences
                bars = self._plan(duration)[0]
                x[int(a * size / bars):int(b * size / bars)] = 0
        fade = min(2400, size)
        x[-fade:] *= np.linspace(1, 0, fade)[:, None]
        if np.abs(x).max() > 1e-6:
            x = np.clip(x * 10 ** ((studio.TARGET_LUFS - loudness(x[:, 0].tolist(), x[:, 1].tolist())) / 20), -0.98, 0.98)
        return x[:, 0].tolist(), x[:, 1].tolist()


__all__ = ["FEELS", "Band", "BandScore", "Blow", "compose", "harmonize"]
