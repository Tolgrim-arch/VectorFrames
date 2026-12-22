"""Original procedural music for videos: composed from a seed, in code, with no samples, network or licences.

A `Score` is a list of parts, `(start, intensity)`, on the video's timeline:

    Score("tension", parts=[(0, 1), (12.4, 2), (19.8, 0), (21.0, 3)])

Intensity: 0 silence, 1 harmony and bass, 2 adds the pulse, 3 adds melody and full rhythm. Every part starts exactly at
its time: the tempo of each one is adjusted by a few percent so that it holds a whole number of beats.

Harmony follows the mood's progressions with voice leading; the melody repeats and varies one motif, with chord notes on
the strong beats. Instruments are additive (decaying partials or band-limited tables), so nothing aliases.
Nothing here can judge whether the result is beautiful: somebody has to listen to it.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field
from functools import lru_cache

from vectorframes import sfx

SR = 48000
TWO_PI = 2 * math.pi
MINOR, DORIAN, MAJOR, LYDIAN = (0, 2, 3, 5, 7, 8, 10), (0, 2, 3, 5, 7, 9, 10), (0, 2, 4, 5, 7, 9, 11), (0, 2, 4, 6, 7, 9, 11)


@dataclass(frozen=True)
class Mood:
    use: str
    bpm: float
    root: int                                  # midi note of the tonic, in the bass register
    scale: tuple[int, ...]
    progressions: tuple[tuple[int, ...], ...]  # scale degrees, one chord per bar
    chords: str                                # instrument that holds the harmony
    bass: str                                  # 16 steps; digits are velocity, '.' is a rest
    pulse: str                                 # instrument of the arpeggio or ostinato
    pulse_steps: str
    melody: str
    drums: dict[str, str] = field(default_factory=dict)   # intensity 3
    light: dict[str, str] = field(default_factory=dict)   # intensity 2


MOODS: dict[str, Mood] = {
    "tension": Mood("something is wrong and it is about to be known: controversies, breaches, countdowns", 100, 45, MINOR,
                    ((0, 0, 5, 4), (0, 3, 5, 4)), "strings", "8..5..5.8..5..5.", "bass_pluck", "7.5.7.5.7.5.7.56", "epiano",
                    {"kick": "9.......9.......", "tick": "5.3.5.3.5.3.5.35", "clap": "............6...", "hat": "..4...4...4...4."},
                    {"tick": "5...3...5...3..."}),
    "curious": Mood("how does this work: explanations, small discoveries, light irony", 104, 48, DORIAN,
                    ((0, 3, 0, 4), (0, 6, 3, 4)), "epiano", "8.....6...6.....", "marimba", "8..6..7...6.5...", "marimba",
                    {"kick": "8.....5.8.......", "snap": "....7.......7...", "shaker": "5.3.6.3.5.3.6.3."},
                    {"snap": "....5.......5...", "shaker": "4...4...4...4..."}),
    "wonder": Mood("something immense or beautiful: science, space, history, reveals", 84, 41, LYDIAN,
                   ((0, 1, 5, 4), (0, 4, 5, 1)), "pad", "8...............", "bell", "7...5...6...5...", "bell",
                   {"kick": "8.........5.....", "shaker": "3.2.4.2.3.2.4.2.", "clap": "........4......."}, {"shaker": "..2...2...2...2."}),
    "drive": Mood("energy that pushes forward: technology, tools, launches, lists", 118, 45, MINOR,
                  ((0, 5, 2, 6), (0, 3, 5, 6)), "strings", "..7...7...7...7.", "pluck", "8.6.7.6.8.6.7.67", "pluck",
                  {"kick": "9...9...9...9...", "clap": "....8.......8...", "hat": "..6...6...6...6.", "shaker": "4333433343334333"},
                  {"kick": "7.......7.......", "hat": "..4...4...4...4."}),
    "arcade": Mood("games, nostalgia, humour about games", 128, 48, MAJOR,
                   ((0, 4, 5, 3), (0, 5, 3, 4)), "chip_soft", "8.8.6.8.8.8.6.8.", "chip", "7.5.6.5.7.5.6.5.", "chip",
                   {"kick": "8...8...8...8...", "snare": "....7.......7..5", "hat": "5.4.5.4.5.4.5.4."}, {"hat": "4...4...4...4..."}),
    "melancholy": Mood("loss, farewells, things that no longer exist", 72, 45, MINOR,
                       ((0, 5, 2, 6), (0, 3, 5, 4)), "pad", "7...............", "epiano", "7...4...6...4...", "epiano",
                       {"kick": "6...............", "shaker": "2...3...2...3..."}, {}),
    "playful": Mood("jokes, absurd stories, everyday things", 112, 48, MAJOR,
                    ((0, 5, 1, 4), (0, 3, 0, 4)), "epiano", "8...6...7...6...", "marimba", "..7...7...7...76", "whistle",
                    {"kick": "8.......7.......", "snap": "....8.......8...", "shaker": "4.3.5.3.4.3.5.3."}, {"snap": "....5.......5..."}),
}

# ----------------------------------------------------------------------------- instruments: mono notes, cached
# struck: (partial ratio, level, seconds to fall 60 dB at A3); sustained: harmonic levels, attack, release, detune in cents
_STRUCK = {
    "epiano": ((1, 1, 3.2), (2, 0.35, 2.0), (3, 0.12, 1.2), (4, 0.07, 0.7), (14, 0.05, 0.12)),
    "marimba": ((1, 1, 0.9), (3.93, 0.32, 0.28), (9.2, 0.12, 0.09)),
    "bell": ((1, 0.8, 4.0), (2, 0.4, 3.0), (2.99, 0.28, 1.9), (4.2, 0.14, 1.1), (5.43, 0.08, 0.7)),
    "pluck": tuple((k, 1 / k, 1.5 / k ** 0.8) for k in range(1, 11)),
    "bass_pluck": tuple((k, (1, 0.8, 0.6, 0.42, 0.3, 0.2, 0.14)[k - 1], 1.0 / k ** 0.6) for k in range(1, 8)),
    "bass": tuple((k, (1, 0.75, 0.5, 0.3, 0.18, 0.1)[k - 1], 3.2 / k ** 0.5) for k in range(1, 7)),
}
_HELD = {
    "pad": (tuple(1 / k ** 1.7 for k in range(1, 9)), 0.45, 0.7, 7),
    "strings": (tuple(1 / k ** 1.25 for k in range(1, 13)), 0.12, 0.35, 6),
    "chip": (tuple(math.sin(math.pi * k * 0.25) / k for k in range(1, 22)), 0.004, 0.05, 0),
    "chip_soft": (tuple((k % 2) / k ** 1.6 for k in range(1, 12)), 0.01, 0.12, 4),
    "whistle": ((1, 0.12, 0.05), 0.05, 0.1, 3),
}
_LEVEL = {"epiano": 0.66, "marimba": 1.0, "bell": 0.6, "pluck": 1.0, "bass_pluck": 0.8, "bass": 0.62, "pad": 0.42, "strings": 0.36, "chip": 0.95,
          "chip_soft": 0.4, "whistle": 0.6}
INSTRUMENTS = tuple(_LEVEL)
_TABLE = 2048


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


@lru_cache(maxsize=64)
def _table(name: str, top: int) -> tuple[float, ...]:
    levels = _HELD[name][0][:top]
    rows = [sum(a * math.sin(TWO_PI * k * i / _TABLE) for k, a in enumerate(levels, 1)) for i in range(_TABLE)]
    peak = max(map(abs, rows))
    return tuple(v / peak for v in rows)


@lru_cache(maxsize=1024)
def _note(name: str, midi: int, cs: int, side: int = 0) -> list[float]:
    """One note of `cs` hundredths of a second (plus its release). `side`: -1 or 1, the detuned halves of a wide sound."""
    f, dur = hz(midi), cs / 100
    if name in _STRUCK:
        n = int(min(dur + 0.12, 5.0) * SR)
        out = [0.0] * n
        for ratio, level, fall in _STRUCK[name]:
            w = TWO_PI * f * ratio / SR
            if w > math.pi * 0.7:
                continue
            fall *= (220 / f) ** 0.35                                   # low notes ring longer
            r = 10 ** (-3 / (fall * SR))
            c1, c2 = 2 * r * math.cos(w), r * r
            y1, y2 = 0.0, -level * math.sin(w) / r
            for i in range(min(n, int(fall * 1.1 * SR))):
                y = c1 * y1 - c2 * y2
                out[i] += y
                y2, y1 = y1, y
        a, rel = int(0.003 * SR), int(0.1 * SR)
        k = _LEVEL[name] / sum(x[1] for x in _STRUCK[name]) * 1.6
    else:
        _, att, release, cents = _HELD[name]
        n = int((dur + release) * SR)
        top = max(1, int(SR * 0.4 / f))
        tab, ph, step = _table(name, min(top, len(_HELD[name][0]))), (midi * 137 + side * 611) % _TABLE, f * 2 ** (side * cents / 1200) * _TABLE / SR
        out = [0.0] * n
        for i in range(n):
            out[i] = tab[int(ph)]
            ph += step
            if ph >= _TABLE:
                ph -= _TABLE
        a, rel, k = int(min(att, dur * 0.6) * SR), int(release * SR), _LEVEL[name] * 0.5
    for i in range(min(a, n)):
        out[i] *= 0.5 - 0.5 * math.cos(math.pi * i / a)
    for i in range(min(rel, n)):
        out[n - 1 - i] *= 0.5 - 0.5 * math.cos(math.pi * i / rel)
    return [v * k for v in out]


@lru_cache(maxsize=128)
def _drum(name: str, take: int) -> list[float]:
    def noisy(sec: float, kind: str, hz_: float, q: float, fall: float, attack: float = 0.001) -> list[float]:
        n, bq = int(sec * SR), sfx.Biquad()
        bq.configure(kind, hz_, q, SR)
        k = 6.9 / fall
        return [bq.process(v) * math.exp(-k * i / SR) * min(1.0, i / (attack * SR)) for i, v in enumerate(sfx.noise("white", n, 90 + take * 31 + len(name)))]

    if name == "kick":
        out, ph = [], 0.0
        for i in range(int(0.32 * SR)):
            t = i / SR
            ph += TWO_PI * (47 + 130 * math.exp(-t * 34)) / SR
            # driven, so that the harmonics tell a phone speaker that there is a kick
            out.append(math.tanh(2.6 * math.sin(ph) * math.exp(-t * 11)) * 0.85 + 0.25 * math.sin(TWO_PI * 1900 * t) * math.exp(-t * 420))
        return [v * min(1.0, i / 40, (len(out) - i) / 900) for i, v in enumerate(out)]
    if name == "hat":
        return [v * 1.25 for v in noisy(0.07, "highpass", 7500, 0.8, 0.055)]
    if name == "shaker":
        return [v * 2.4 for v in noisy(0.09, "bandpass", 5600, 0.9, 0.09, 0.018)]
    if name == "snap":
        return [v * 4.2 for v in noisy(0.16, "bandpass", 1900, 2.2, 0.08)]
    if name == "tick":
        return [0.95 * (math.sin(TWO_PI * 1650 * i / SR) + 0.6 * math.sin(TWO_PI * 2480 * i / SR)) * math.exp(-i / SR * 170) * min(1, i / 30) for i in range(int(0.05 * SR))]
    if name == "clap":
        body = noisy(0.22, "bandpass", 1500, 1.1, 0.17)
        return [2.8 * sum(body[i - d] * g for d, g in ((0, 0.5), (480, 0.6), (1010, 1.0)) if i >= d) for i in range(len(body))]
    if name == "snare":
        body = noisy(0.18, "highpass", 1600, 0.7, 0.14)
        return [0.95 * v + 0.7 * math.sin(TWO_PI * 196 * i / SR) * math.exp(-i / SR * 26) * min(1, i / 60) for i, v in enumerate(body)]
    raise KeyError(name)


# ----------------------------------------------------------------------------- composition
@dataclass(frozen=True)
class Note:
    t: float
    inst: str          # an instrument, or a drum
    midi: int          # 0 for drums
    dur: float
    vel: float
    pan: float = 0.0


@dataclass(frozen=True)
class Part:
    start: float
    end: float
    intensity: int
    beats: int
    bpm: float


class Score:
    """Music for one video. `parts`: (start in seconds, intensity 0-3). `transpose`: semitones. `bpm`: 0 for the mood's own."""

    def __init__(self, mood: str, parts: list[tuple[float, int]] | None = None, *, bpm: float = 0, transpose: int = 0, seed: int = 1,
                 ending: str = "resolve") -> None:
        if mood not in MOODS:
            raise ValueError(f"unknown mood {mood!r}: use one of {', '.join(MOODS)}")
        if ending not in ("resolve", "cut"):
            raise ValueError("ending is 'resolve' (a last chord that rings) or 'cut'")
        self.mood, self.name, self.seed, self.transpose, self.ending = MOODS[mood], mood, seed, transpose, ending
        self.bpm = bpm or self.mood.bpm
        self.cues = sorted(parts or [(0.0, 2)])
        if any(not 0 <= k <= 3 for _, k in self.cues):
            raise ValueError("intensity goes from 0 (silence) to 3 (full)")

    def parts(self, duration: float) -> list[Part]:
        """Every part with a whole number of beats, at the tempo closest to the one asked."""
        rows = [(t, k) for t, k in self.cues if t < duration]
        ends = [t for t, _ in rows[1:]] + [duration]

        def off(bpm: float) -> float:
            return sum(abs(math.log(max(1, round((e - t) * bpm / 60)) / ((e - t) * bpm / 60))) for (t, k), e in zip(rows, ends, strict=True) if k and e > t)

        base = min((self.bpm * (1 + s / 200) for s in range(-16, 17)), key=lambda b: off(b) + abs(b / self.bpm - 1) * 0.3)
        out = []
        for (t, k), e in zip(rows, ends, strict=True):
            if e > t:
                n = max(1, round((e - t) * base / 60))
                out.append(Part(t, e, k, n, n * 60 / (e - t)))
        return out

    # -- harmony
    def _degree(self, d: int, octave: int = 0) -> int:
        s = self.mood.scale
        return self.mood.root + self.transpose + s[d % 7] + 12 * (d // 7 + octave)

    def _voicing(self, chord: int, before: list[int]) -> list[int]:
        """The notes of the chord that move least from the previous one, around the middle of the keyboard."""
        pcs = [self._degree(chord + k) % 12 for k in (0, 2, 4)]
        best = None
        for base in range(54, 67):
            v = sorted(base + (pc - base) % 12 for pc in pcs)
            cost = (sum(abs(a - b) for a, b in zip(v, before, strict=True)) if before else abs(v[1] - 61)) + abs(v[1] - 61) * 0.3
            if best is None or cost < best[0]:
                best = (cost, v)
        return best[1]

    def _motif(self, rng) -> list[tuple[int, int, int]]:
        """(step, length in steps, scale steps from the chord note): one bar and a half of idea, with a rest to breathe."""
        rhythm = ((0, 3), (3, 3), (6, 4)), ((0, 4), (4, 2), (6, 6)), ((2, 2), (4, 2), (6, 6)), ((0, 2), (2, 2), (4, 6)), ((0, 6), (6, 2), (8, 4))
        contour = (0, 1, 2), (4, 2, 1), (0, 2, 4), (2, 1, 0), (4, 3, 4), (0, 4, 2)
        r, c = rhythm[int(rng() * len(rhythm))], contour[int(rng() * len(contour))]
        return [(s, ln, d) for (s, ln), d in zip(r, c, strict=True)]

    def notes(self, duration: float) -> list[Note]:
        m, rng, out = self.mood, sfx.mulberry32(self.seed * 7919 + 17), []
        human = lambda v: v * (0.9 + 0.2 * rng())
        motif, answer, before, bar_no = self._motif(rng), self._motif(rng), [], 0
        rows = self.parts(duration)
        for p_no, p in enumerate(rows):
            if not p.intensity:
                continue
            step, last = (p.end - p.start) / p.beats / 4, p_no == len(rows) - 1
            stop = p.beats * 4                                            # in sixteenths
            coda = stop - (4 if stop < 24 else 8) if last and self.ending == "resolve" else stop
            for s0 in range(0, coda, 16):
                prog = m.progressions[(bar_no // 4) % len(m.progressions)]
                chord, in_phrase = prog[bar_no % 4], bar_no % 4
                bar_no += 1
                steps, t0 = min(16, coda - s0), p.start + s0 * step
                before = self._voicing(chord, before)
                length = steps * step
                for k, midi in enumerate(before):
                    if m.chords in _HELD:
                        out += [Note(t0, m.chords, midi, length, 0.5, side * 0.7) for side in (-1, 1)]
                    else:
                        out.append(Note(t0 + k * 0.012, m.chords, midi, length, human(0.5), (-0.35, 0, 0.35)[k]))
                root = self._degree(chord)
                root -= 12 if root > 52 else 0
                pattern = m.bass if p.intensity > 1 else "8" + "." * 15
                hits = [i for i in range(steps) if pattern[i] != "."]
                for a, b in itertools.zip_longest(hits, hits[1:], fillvalue=steps):
                    out.append(Note(t0 + a * step, "bass_pluck" if m.pulse == "bass_pluck" and p.intensity > 1 else "bass", root,
                                    (b - a) * step * 0.95, human(int(pattern[a]) / 9)))
                if p.intensity > 1:
                    arp = [*before, before[0] + 12]
                    order = (0, 2, 1, 3, 2, 1) if (self.seed + in_phrase) % 2 else (0, 1, 2, 3, 2, 1)
                    fixed = m.pulse == "bass_pluck"                         # an ostinato insists on one note
                    for j, i in enumerate(i for i in range(steps) if m.pulse_steps[i] != "."):
                        midi = root + 12 if fixed else arp[order[j % 6]] + (12 if m.pulse in ("bell", "pluck", "chip") else 0)
                        out.append(Note(t0 + i * step, m.pulse, midi, step * (6 if m.pulse in ("bell", "epiano") else 2),
                                        human(int(m.pulse_steps[i]) / 9 * 0.55), 0.45 * (-1) ** j))
                if p.intensity > 2:
                    idea = answer if in_phrase == 3 else motif
                    shift = (0, 0, 2, 0)[in_phrase]
                    for i, ln, d in idea:
                        if i >= steps:
                            continue
                        deg = chord + d + shift
                        if i % 8 == 0 or ln >= 4:                          # strong or long: a note of the chord
                            deg = min((chord + x for x in (0, 2, 4, 7, 9)), key=lambda x: abs(x - deg))
                        midi = self._degree(deg, 2)
                        while midi > 84:
                            midi -= 12
                        out.append(Note(t0 + i * step, m.melody, midi, min(ln, steps - i) * step * 0.95, human(0.72), 0.08))
                drums = m.drums if p.intensity > 2 else m.light if p.intensity == 2 else {}
                for d, pat in drums.items():
                    fill = p.intensity > 2 and steps == 16 and s0 + 16 >= coda and not last
                    pan = {"hat": 0.25, "shaker": -0.3, "tick": 0.3, "snap": -0.1}.get(d, 0.0)
                    out += [Note(t0 + i * step + (rng() - 0.5) * 0.006 * (d != "kick" and i > 0), d, 0, 0.0, human(int(pat[i]) / 9), pan)
                            for i in range(steps) if pat[i] != "." and not (fill and i >= 12 and d == "kick")]
                    if fill and d in ("snap", "clap", "snare", "tick"):
                        out += [Note(t0 + i * step, d, 0, 0.0, 0.35 + 0.1 * (i - 12), pan) for i in range(12, 16)]
            if coda < stop:                                                # home: the tonic rings until the end
                t0, length = p.start + coda * step, (stop - coda) * step
                before = self._voicing(0, before)
                for k, midi in enumerate(before):
                    out.append(Note(t0 + 0.02 * k, m.chords, midi, length, 0.6, (-0.4, 0, 0.4)[k]))
                out += [Note(t0, "bass", self._degree(0), length, 0.85), Note(t0 + 0.06, m.melody, before[0] + 12, length, 0.55)]
                if p.intensity > 1 and "kick" in m.drums:
                    out.append(Note(t0, "kick", 0, 0.0, 0.8))
        return sorted(out, key=lambda x: x.t)

    # -- sound
    def render(self, duration: float) -> tuple[list[float], list[float]]:
        """Stereo at 48 kHz, about -20 LUFS where it plays."""
        n = math.ceil(duration * SR)
        L, R, send, kicks = [0.0] * n, [0.0] * n, [0.0] * n, []
        rows = self.parts(duration)
        gates = [(p.end, i + 1 < len(rows) and rows[i + 1].intensity == 0) for i, p in enumerate(rows)]
        drums = {d for m in (self.mood.drums, self.mood.light) for d in m}
        layers: tuple[list, list] = ([], [])
        for x in self.notes(duration):
            layers[x.inst in drums].append(x)
            if x.inst == "kick":
                kicks.append(x)
        takes = itertools.count()
        for is_drum in (0, 1):
            if is_drum:
                self._duck_to(kicks, L, R, n)
            for x in layers[is_drum]:
                wide = x.inst in _HELD and abs(x.pan) == 0.7
                buf = _drum(x.inst, next(takes) % 4) if is_drum else _note(x.inst, x.midi, max(5, round(x.dur * 100)), int(math.copysign(1, x.pan)) if wide else 0)
                a = (x.pan + 1) * math.pi / 4
                gl, gr = math.cos(a) * 1.414 * x.vel * 0.3, math.sin(a) * 1.414 * x.vel * 0.3
                wet = {"kick": 0.0, "bass": 0.02, "bass_pluck": 0.05, "bell": 0.5, "epiano": 0.3, "pad": 0.3}.get(x.inst, 0.2) * x.vel * 0.3
                s = max(0, round(x.t * SR))
                hard = next((e for e, h in gates if h and x.t < e), None)      # before a silence, everything stops with it
                m = min(len(buf), n - s, *([max(0, int((hard + 0.04 - x.t) * SR))] if hard is not None else []))
                fade = 1900 if hard is not None and m < len(buf) else 0
                for i in range(m):
                    v = buf[i]
                    if fade and m - i < fade:
                        v *= (m - i) / fade
                    L[s + i] += v * gl
                    R[s + i] += v * gr
                    if wet:
                        send[s + i] += v * wet
        self._reverb(send, L, R, n, [(p.start, p.end) for p in rows if not p.intensity])
        end = int(0.25 * SR)
        for i in range(min(end, n)):
            L[n - 1 - i] *= i / end
            R[n - 1 - i] *= i / end
        g = 10 ** ((-20 - loudness(L, R)) / 20)
        for buf in (L, R):
            for i in range(n):
                buf[i] = math.tanh(buf[i] * g * 1.1) / 1.1
        return L, R

    @staticmethod
    def _duck_to(kicks: list[Note], L: list[float], R: list[float], n: int) -> None:
        """The rest leans back while the kick sounds, so both are heard without raising anything."""
        hold = int(0.16 * SR)
        for x in kicks:
            s, depth = round(x.t * SR), 0.38 * x.vel
            for i in range(min(hold, n - s)):
                g = 1 - depth * (1 - i / hold) ** 2 * min(1.0, i / 200)
                L[s + i] *= g
                R[s + i] *= g

    @staticmethod
    def _reverb(send: list[float], L: list[float], R: list[float], n: int, silent: list[tuple[float, float]]) -> None:
        """Four damped combs and two all-passes per side, at half rate: a medium room."""
        half = [(send[i] + send[min(i + 1, n - 1)]) * 0.5 for i in range(0, n, 2)]
        if not any(half):
            return
        for out, spread in ((L, 0), (R, 13)):
            wet = [0.0] * len(half)
            for size in (809, 887, 971, 1033):
                buf, k, low = [0.0] * (size + spread), 0, 0.0
                for i, x in enumerate(half):
                    y = buf[k]
                    low += 0.65 * (y - low)
                    buf[k] = x + low * 0.8
                    k = k + 1 if k + 1 < size + spread else 0
                    wet[i] += y * 0.25
            for size in (241, 83):
                buf, k = [0.0] * (size + spread), 0
                for i, x in enumerate(wet):
                    y = buf[k]
                    buf[k] = x + y * 0.5
                    wet[i] = y - x * 0.5
                    k = k + 1 if k + 1 < size + spread else 0
            for a, b in silent:                                           # a chosen silence is dry, after a short tail
                for i in range(int((a + 0.25) * SR / 2), min(len(wet), int(b * SR / 2))):
                    wet[i] = 0.0
                for i in range(int(a * SR / 2), min(len(wet), int((a + 0.25) * SR / 2))):
                    wet[i] *= 1 - (i / (SR / 2) - a) / 0.25
            for i in range(n):
                j = i >> 1
                out[i] += wet[j] if not i & 1 or j + 1 >= len(wet) else (wet[j] + wet[j + 1]) * 0.5


def _weighted(x: list[float]) -> list[float]:
    """ITU-R BS.1770 K-weighting at 48 kHz, squared."""
    out, a1, a2, b1, b2 = [0.0] * len(x), 0.0, 0.0, 0.0, 0.0
    for i, v in enumerate(x):
        y = 1.53512485958697 * v + a1
        a1 = -2.69169618940638 * v + 1.69065929318241 * y + a2
        a2 = 1.19839281085285 * v - 0.73248077421585 * y
        z = y + b1
        b1 = -2 * y + 1.99004745483398 * z + b2
        b2 = y - 0.99007225036621 * z
        out[i] = z * z
    return out


def loudness(L: list[float], R: list[float], window: float = 0.4) -> float:
    """Gated loudness (LUFS). With a shorter window it is the loudest moment instead: how strong one effect is."""
    power = [a + b for a, b in zip(_weighted(L), _weighted(R), strict=True)]
    size = max(1, int(window * SR))
    if window < 0.4:
        power += [0.0] * max(0, size - len(power))
        total = list(itertools.accumulate(power, initial=0.0))
        top = max(total[i + size] - total[i] for i in range(0, len(total) - size, 48)) if len(total) > size + 1 else total[-1]
        return -0.691 + 10 * math.log10(top / size + 1e-12)
    blocks = [sum(power[i:i + size]) / size for i in range(0, max(1, len(power) - size + 1), size // 4)]
    loud = [b for b in blocks if b > 10 ** ((-70 + 0.691) / 10)]
    if not loud:
        return -70.0
    gate = sum(loud) / len(loud) * 0.1
    loud = [b for b in loud if b > gate]
    return -0.691 + 10 * math.log10(sum(loud) / len(loud))


__all__ = ["INSTRUMENTS", "MOODS", "Mood", "Note", "Part", "Score", "loudness"]
