"""Original procedural music for videos: composed from a seed, in code, with no samples, network or licences.

A `Score` is a list of parts, `(start, intensity)`, on the video's timeline:

    Score("tension", parts=[(0, 1), (12.4, 2), (19.8, 0), (21.0, 3)])

Intensity: 0 silence, 1 harmony and bass, 2 adds the pulse, 3 adds melody and full rhythm. Every part starts exactly at
its time: the tempo of each one is adjusted by a few percent so that it holds a whole number of beats.

Harmony follows the mood's progressions with voice leading, in sevenths and ninths where the mood has colour. The melody is a
phrase of four bars (idea, answer, idea higher, landing). A part that grows is announced: a riser, a drum fill and, on arrival, a crash.
A mood can be one of `MOODS` or a song written in a text file (`songfile.py`). `studio.py` turns the notes into sound and needs numpy.
Nothing here can judge whether the result is beautiful: somebody has to listen to it.
"""

from __future__ import annotations

import itertools
import math
import re
from dataclasses import dataclass, field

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
    color: tuple[int, ...] = (0, 2, 4)                    # what a chord is made of, in scale steps over its root
    swing: float = 0.0                                     # share of a sixteenth that the even ones wait
    custom: tuple[tuple[int, tuple[int, ...]], ...] = ()   # a written song: (bass midi, pitch classes) of each bar
    line: tuple[tuple[tuple[int, int, int], ...], ...] = ()  # a written melody: bars of (step, sixteenths, midi)


MOODS: dict[str, Mood] = {
    "tension": Mood("something is wrong and it is about to be known: controversies, breaches, countdowns", 100, 45, MINOR,
                    ((0, 0, 5, 4), (0, 3, 5, 4)), "strings", "8..5..5.8..5..5.", "bass_pluck", "7.5.7.5.7.5.7.56", "epiano",
                    {"kick": "9.......9.......", "tick": "5.3.5.3.5.3.5.35", "clap": "............6...", "hat": "..4...4...4...4."},
                    {"tick": "5...3...5...3..."}),
    "curious": Mood("how does this work: explanations, small discoveries, light irony", 104, 48, DORIAN,
                    ((0, 3, 0, 4), (0, 6, 3, 4)), "epiano", "8.....6...6.....", "marimba", "8..6..7...6.5...", "bell",
                    {"kick": "8.....5.8.......", "snap": "....7.......7...", "shaker": "5.3.6.3.5.3.6.3."},
                    {"snap": "....5.......5...", "shaker": "4...4...4...4..."}, color=(0, 2, 4, 6), swing=0.14),
    "wonder": Mood("something immense or beautiful: science, space, history, reveals", 84, 41, LYDIAN,
                   ((0, 1, 5, 4), (0, 4, 5, 1)), "pad", "8...............", "bell", "7...5...6...5...", "epiano",
                   {"kick": "8.........5.....", "shaker": "3.2.4.2.3.2.4.2.", "clap": "........4......."}, {"shaker": "..2...2...2...2."}, color=(0, 2, 4, 8)),
    "drive": Mood("energy that pushes forward: technology, tools, launches, lists", 118, 45, MINOR,
                  ((0, 5, 2, 6), (0, 3, 5, 6)), "strings", "..7...7...7...7.", "pluck", "8.6.7.6.8.6.7.67", "bell",
                  {"kick": "9...9...9...9...", "clap": "....8.......8...", "hat": "..6...6...6...6.", "shaker": "4333433343334333"},
                  {"kick": "7.......7.......", "hat": "..4...4...4...4."}),
    "arcade": Mood("games, nostalgia, humour about games", 128, 48, MAJOR,
                   ((0, 4, 5, 3), (0, 5, 3, 4)), "chip_soft", "8.8.6.8.8.8.6.8.", "chip_soft", "7.5.6.5.7.5.6.5.", "chip",
                   {"kick": "8...8...8...8...", "snare": "....7.......7..5", "hat": "5.4.5.4.5.4.5.4."}, {"hat": "4...4...4...4..."}),
    "melancholy": Mood("loss, farewells, things that no longer exist", 72, 45, MINOR,
                       ((0, 5, 2, 6), (0, 3, 5, 4)), "pad", "7...............", "epiano", "7...4...6...4...", "bell",
                       {"kick": "6...............", "shaker": "2...3...2...3..."}, {}, color=(0, 2, 4, 6)),
    "playful": Mood("jokes, absurd stories, everyday things", 112, 48, MAJOR,
                    ((0, 5, 1, 4), (0, 3, 0, 4)), "epiano", "8...6...7...6...", "marimba", "..7...7...7...76", "whistle",
                    {"kick": "8.......7.......", "snap": "....8.......8...", "shaker": "4.3.5.3.4.3.5.3."}, {"snap": "....5.......5..."}, swing=0.18),
}

# a band instead of a mood: `bigband.py`. They can be written wherever a mood can
FEELS = {
    "swing": "a fight, a chase, a show: walking bass, ride cymbal, sections that answer each other (170 to 260 bpm)",
    "ragtime": "running, a fair, mischief: tuba and piano take turns, straight eighths, woodblocks (170 to 230 bpm)",
    "chip": "a first meeting, a comic enemy: a console of 8 bits, bouncing bass and quick arpeggios (130 to 180 bpm)",
    "battle": "a boss, the last fight: distorted guitars, strings, piano and an 8-bit hero over rock drums (150 to 220 bpm)",
    "noir": "night, a villain, a casino: the same swing, slow, with brushes and a trumpet that talks (80 to 130 bpm)",
}
_ASKED = (("ragtime", r"ragtime"), ("chip", r"8.?bits?|chip.?tune|consola"), ("noir", r"noir|casino|detective"), ("swing", r"cuphead|big.?band|swing|jazz"),
          ("battle", r"undertale|batallas?|combates?|peleas?|jefes?|boss|battle|fight"))


def asked(request: str) -> str:
    """The feel that a request names for its music ("con música de combate"), or "". Only beside the word music: a video about a boss fight is not a request for one."""
    found = re.search(r"(?:m[uú]sica|music|soundtrack|banda sonora|canci[oó]n|song)\b(.{0,60})", request, flags=re.IGNORECASE | re.DOTALL)
    return next((feel for feel, words in _ASKED if re.search(rf"\b(?:{words})\b", found[1], flags=re.IGNORECASE)), "") if found else ""


INSTRUMENTS = ("pad", "strings", "epiano", "marimba", "bell", "pluck", "bass", "bass_pluck", "chip", "chip_soft", "whistle",
               "piano", "grand", "felt", "synth_keys", "organ", "clav")
_HELD = ("pad", "strings", "chip_soft", "organ")          # in a chord they play twice, one on each side
_PAN = {"arp": 0.45, "melody": 0.08}


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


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
    """Music for one video. `mood`: a name of MOODS or a Mood (a written song). `parts`: (start in seconds, intensity 0-3).
    `transpose`: semitones. `bpm`: 0 for the mood's own."""

    def __init__(self, mood: str | Mood, parts: list[tuple[float, int]] | None = None, *, bpm: float = 0, transpose: int = 0, seed: int = 1,
                 ending: str = "resolve", name: str = "") -> None:
        if isinstance(mood, str) and mood not in MOODS:
            raise ValueError(f"unknown mood {mood!r}: use one of {', '.join(MOODS)}, or a song written in a file (`music new`)")
        if ending not in ("resolve", "cut"):
            raise ValueError("ending is 'resolve' (a last chord that rings) or 'cut'")
        self.mood = MOODS[mood] if isinstance(mood, str) else mood
        self.name = name or (mood if isinstance(mood, str) else "song")
        self.seed, self.transpose, self.ending = seed, transpose, ending
        self.bpm = bpm or self.mood.bpm
        self.cues = sorted(parts or [(0.0, 2)])
        if any(not 0 <= k <= 3 for _, k in self.cues):
            raise ValueError("intensity goes from 0 (silence) to 3 (full)")

    def again(self, seed: int) -> Score:
        """The same song with another melody."""
        return Score(self.mood, self.cues, bpm=self.bpm, transpose=self.transpose, seed=seed, ending=self.ending, name=self.name)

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

    def _chord(self, bar: int) -> tuple[int, int, tuple[int, ...]]:
        """(scale step of its root, bass note, pitch classes) of the chord of this bar."""
        m = self.mood
        if m.custom:
            bass, pcs = m.custom[bar % len(m.custom)]
            step = min(range(7), key=lambda d: min((self._degree(d) - bass - self.transpose) % 12, (bass + self.transpose - self._degree(d)) % 12))
            return step, bass + self.transpose, tuple((p + self.transpose) % 12 for p in pcs)
        d = m.progressions[(bar // 4) % len(m.progressions)][bar % 4]
        root = self._degree(d)
        return d, root - (12 if root > 52 else 0), tuple(self._degree(d + k) % 12 for k in m.color)

    @staticmethod
    def _voicing(pcs: tuple[int, ...], before: list[int]) -> list[int]:
        """The notes of the chord that move least from the previous one, around the middle of the keyboard."""
        upper = pcs[1:] if len(pcs) > 3 else pcs                         # with four or more, the bass already has the root
        best = None
        for base in range(53, 67):
            v = sorted(base + (pc - base) % 12 for pc in upper)
            move = sum(abs(a - b) for a, b in zip(v, before, strict=False)) if before else 0
            cost = move + abs(sum(v) / len(v) - 62) * 0.8
            if best is None or cost < best[0]:
                best = (cost, v)
        return best[1]

    def _motif(self, rng) -> list[tuple[int, int, int]]:
        """(step, length in steps, scale steps from the chord note): one bar of idea, with room to breathe."""
        rhythm = ((0, 3), (3, 3), (6, 4)), ((0, 4), (4, 2), (6, 6)), ((2, 2), (4, 2), (6, 6)), ((0, 2), (2, 2), (4, 6)), ((0, 6), (6, 2), (8, 4)), \
                 ((0, 3), (3, 1), (4, 4), (10, 4)), ((2, 2), (6, 2), (8, 2), (10, 4)), ((0, 4), (7, 3), (10, 2), (12, 4))
        contour = (0, 1, 2, 4), (4, 2, 1, 0), (0, 2, 4, 2), (2, 1, 0, 2), (4, 3, 4, 6), (0, 4, 2, 1), (2, 4, 5, 4)
        r, c = rhythm[int(rng() * len(rhythm))], contour[int(rng() * len(contour))]
        return [(s, ln, c[i]) for i, (s, ln) in enumerate(r)]

    def _melody(self, bar: int, motif: list, answer: list, step_of: int, pcs: tuple[int, ...]) -> list[tuple[int, int, int]]:
        """(step, length, midi) of one bar: idea, answer, idea higher, and a landing on a note of the chord."""
        if self.mood.line:
            return [(i, ln, midi + self.transpose) for i, ln, midi in self.mood.line[bar % len(self.mood.line)]]
        k = bar % 4
        idea = answer if k == 1 else [(0, 4, 4), (4, 4, 2), (8, 8, 0)] if k == 3 else motif
        lift = 2 if k == 2 else 0
        out, sweet = [], tuple(p for p in pcs if (p - 1) % 12 not in pcs) or pcs    # not the root a semitone over a major seventh
        for i, ln, d in idea:
            midi = self._degree(step_of + d + lift, 2)
            strong = i % 8 == 0 or ln >= 4
            # a strong or long note belongs to the chord; a short one may pass, but never a semitone away from it
            if strong or any((midi - p) % 12 in (1, 11) for p in pcs):
                midi = min((midi + x for x in range(-4, 5) if (midi + x) % 12 in sweet), key=lambda v: abs(v - midi), default=midi)
            while midi > 84:
                midi -= 12
            out.append((i, ln, midi))
        return out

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
            late = lambda i, step=step: step * m.swing if i % 2 else 0.0
            before_it = rows[p_no - 1] if p_no else None
            if before_it and 0 < before_it.intensity < p.intensity:        # the arrival: air that climbs towards it, and a hit
                length = min(16 * step, (before_it.end - before_it.start) * 0.6)
                out.append(Note(p.start - length, "riser", 0, length, 0.3 + 0.2 * p.intensity))
                if p.intensity == 3:
                    out.append(Note(p.start, "crash", 0, 0.0, 0.8))
            nxt = rows[p_no + 1] if p_no + 1 < len(rows) else None
            for s0 in range(0, coda, 16):
                degree, root, pcs = self._chord(bar_no)
                in_phrase, phrase = bar_no % 4, bar_no // 4
                bar_no += 1
                steps, t0 = min(16, coda - s0), p.start + s0 * step
                before = self._voicing(pcs, before)
                length = steps * step
                for k, midi in enumerate(before):
                    if m.chords in _HELD:
                        level = 0.35 if m.chords == "chip_soft" else 0.55     # a square chord at full strength buries the arpeggio
                        out += [Note(t0, m.chords, midi, length, level, side * 0.75) for side in (-1, 1)]
                    else:                                                  # rolled, and played again in the middle of the bar when there is pulse
                        pan = (-0.35, -0.1, 0.15, 0.35)[k % 4]
                        out.append(Note(t0 + k * 0.014, m.chords, midi, length, human(0.55), pan))
                        if p.intensity > 1 and steps > 10:
                            out.append(Note(t0 + 10 * step + k * 0.009, m.chords, midi, 6 * step, human(0.3), pan))
                pattern = m.bass if p.intensity > 1 else "8" + "." * 15
                hits = [i for i in range(steps) if pattern[i] != "."]
                bass = "bass_pluck" if m.pulse == "bass_pluck" and p.intensity > 1 else "bass"
                lead_in = p.intensity > 1 and steps == 16 and s0 + 16 < coda and 15 not in hits and self._chord(bar_no)[1] != root and not m.custom
                for a, b in itertools.zip_longest(hits, hits[1:], fillvalue=15 if lead_in else steps):
                    octave = 12 if p.intensity > 2 and a == hits[-1] and a % 8 == 6 else 0
                    out.append(Note(t0 + a * step + late(a), bass, root + octave, max(1, b - a) * step * 0.92, human(int(pattern[a]) / 9)))
                if lead_in:                                                # a step of the scale that walks into the next chord
                    goal = self._chord(bar_no)[0]
                    note = self._degree(goal - 1)
                    out.append(Note(t0 + 15 * step, bass, note - (12 if note > 52 else 0), step * 0.9, 0.6))
                if p.intensity > 1:
                    tones = sorted(before)
                    arp = [*tones, *(t + 12 for t in tones)]
                    order = ((0, 2, 1, 3, 2, 1), (0, 1, 2, 3, 4, 3), (0, 2, 4, 2, 3, 1))[(self.seed + phrase) % 3]
                    fixed = m.pulse == "bass_pluck"                         # an ostinato insists on one note
                    lift = 12 if m.pulse in ("bell", "pluck", "chip", "chip_soft") else 0
                    for j, i in enumerate(i for i in range(steps) if m.pulse_steps[i] != "."):
                        midi = root + 12 if fixed else arp[order[j % 6] % len(arp)] + lift
                        out.append(Note(t0 + i * step + late(i), m.pulse, midi, step * (6 if m.pulse in ("bell", "epiano") else 2),
                                        human(int(m.pulse_steps[i]) / 9 * (0.5 if p.intensity > 2 else 0.6)), _PAN["arp"] * (-1) ** j))
                if p.intensity > 2:
                    for i, ln, midi in self._melody(bar_no - 1, motif, answer, degree, pcs):
                        if i < steps:
                            out.append(Note(t0 + i * step + late(i), m.melody, midi, min(ln, steps - i) * step * 0.95, human(0.75), _PAN["melody"]))
                drums = m.drums if p.intensity > 2 else m.light if p.intensity == 2 else {}
                fill = s0 + 16 >= coda and steps == 16 and nxt is not None and nxt.intensity > p.intensity
                turn = p.intensity > 2 and in_phrase == 3 and steps == 16
                for d, pat in drums.items():
                    out += [Note(t0 + i * step + late(i) + (rng() - 0.5) * 0.006 * (d != "kick" and i > 0), d, 0, 0.0, human(int(pat[i]) / 9))
                            for i in range(steps) if pat[i] != "." and not ((fill or turn) and i >= 12 and d == "kick")]
                if fill or turn:                                           # the end of a phrase, or of a part that grows
                    d = next((d for d in ("snare", "clap", "snap", "tick") if d in (m.drums or m.light)), "")
                    if d and p.intensity > 1:
                        out += [Note(t0 + i * step, d, 0, 0.0, 0.3 + 0.13 * (i - 12)) for i in ((12, 13, 14, 15) if fill else (13, 15))]
                if turn and "hat" in drums:
                    out.append(Note(t0 + 14 * step, "open_hat", 0, 0.0, 0.7))
            if coda < stop:                                                # home: the tonic rings until the end
                t0, length = p.start + coda * step, (stop - coda) * step
                _, root, pcs = self._chord(0)
                before = self._voicing(pcs, before)
                for k, midi in enumerate(before):
                    out.append(Note(t0 + 0.02 * k, m.chords, midi, length, 0.6, (-0.4, -0.1, 0.2, 0.4)[k % 4]))
                out += [Note(t0, "bass", root, length, 0.85), Note(t0 + 0.06, m.melody, min((n + 12 for n in before if n % 12 == pcs[0]), default=before[-1] + 12), length, 0.55)]
                if p.intensity > 1 and "kick" in m.drums:
                    out.append(Note(t0, "kick", 0, 0.0, 0.8))
        return sorted((x for x in out if x.t >= 0), key=lambda x: x.t)

    # -- sound
    def render(self, duration: float) -> tuple[list[float], list[float]]:
        """Stereo at 48 kHz, about -20 LUFS where it plays."""
        try:
            from vectorframes import studio
        except ImportError:
            raise RuntimeError('the music needs numpy: python3 -m vectorframes setup, or pip install ".[preview]"') from None
        desk = studio.Desk(duration)
        rows = self.parts(duration)
        gates = [(p.end, i + 1 < len(rows) and rows[i + 1].intensity == 0) for i, p in enumerate(rows)]
        takes = itertools.count()
        for x in self.notes(duration):
            until = next((e for e, h in gates if h and x.t < e), None)     # before a silence, everything stops with it
            cs = max(5, round(x.dur * 100))
            if x.inst == "riser":
                desk.put(studio.riser(cs), x.t, 0.16 * x.vel, 0.0, room=0.25, until=until)
            elif x.inst in studio.DRUMS:
                _, level, room, pan = studio.DRUMS[x.inst]
                desk.put(studio.drum(x.inst, next(takes) % 4), x.t, level * x.vel, pan, drums=True, room=room, until=until)
                if x.inst == "kick":
                    desk.duck(x.t, 0.4 * x.vel)
            else:
                _, level, room, echo, wide = studio.VOICES[x.inst]
                side = int(math.copysign(1, x.pan)) if wide and abs(x.pan) >= 0.7 else 0
                desk.put(studio.voice(x.inst, x.midi, cs, round(x.vel * 10), side), x.t, level * x.vel, x.pan, room=room, echo=echo, until=until)
        y = desk.mix(beat=60 / self.bpm, silent=[(p.start, p.end) for p in rows if not p.intensity], loudness=loudness)
        return y[:, 0].tolist(), y[:, 1].tolist()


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


__all__ = ["FEELS", "INSTRUMENTS", "MOODS", "Mood", "Note", "Part", "Score", "asked", "loudness"]
