"""Songs on the clock of the picture: a groove that starts, grows, stops and loops with it. Needs numpy.

`Song(clock, style, root=...)` plays `sections`: from which bar, which instruments. A part that adds instruments is announced by a fill in the beat before.
`song.hz(beat, step)` gives a note of the chord that sounds in that beat, so that the events of the picture belong to the music.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from vectorframes.pulse import synth
from vectorframes.pulse.clock import Clock

MODES = {"minor": (0, 2, 3, 5, 7, 8, 10), "dorian": (0, 2, 3, 5, 7, 9, 10), "major": (0, 2, 4, 5, 7, 9, 11), "phrygian": (0, 1, 3, 5, 7, 8, 10)}
LAYERS = ("kick", "snare", "hat", "shaker", "bass", "arp", "pad", "lead", "bell")


@dataclass(frozen=True)
class Style:
    use: str
    mode: str
    chords: tuple[int, ...]              # degree of each bar
    kick: str                            # sixteenths of a bar: x hit, o soft
    snare: str
    hat: str                             # O open
    bass: str                            # number = degree over the chord, - holds, . silence
    arp: tuple[int, ...]                 # degrees over the chord, in sixteenths; -9 = silence
    arp_shape: str
    lead: tuple[tuple[float, int, float], ...]   # beat in a phrase of two bars, degree, beats
    clap: bool = False
    swing: float = 0.0                   # share of a sixteenth that the even ones wait


STYLES = {
    "engine": Style("machines, how it works inside: dry and hypnotic, with a bass that walks", "minor", (0, 0, 5, 6), "x...x...x...x...", "....x.......x..o", "..x...x...x...Ox",
                    "0..0..7.0..0.375", (0, 2, 4, 7, 4, 2, 4, 9, 0, 2, 4, 7, 9, 7, 4, 2), "pulse", ((0, 7, 0.5), (0.75, 9, 0.5), (1.5, 7, 0.5), (2.5, 4, 1), (4, 5, 0.5), (4.75, 7, 0.5), (5.5, 9, 0.5), (6.5, 11, 1)), True),
    "arcade": Style("videogames, repositories, a list of wins: bright and quick", "major", (0, 4, 5, 3), "x..x..x.x..x..x.", "....x.......x...", "x.x.x.x.x.x.x.xx",
                    "0.0.7.0.0.0.7.4.", (0, 4, 7, 4, 2, 4, 7, 9, 0, 4, 7, 4, 9, 7, 4, 2), "square", ((0, 9, 0.5), (0.5, 8, 0.5), (1, 9, 0.75), (2, 11, 0.5), (2.5, 9, 1), (4, 7, 0.5), (4.5, 8, 0.5), (5, 9, 0.75), (6, 7, 1.5))),
    "curious": Style("the body, nature, a small mystery: round, light, with air", "dorian", (0, 3, 0, 6), "x.....x...x.....", "....o.......o...", "..x...x...x...x.",
                     "0.....0...4.....", (0, -9, 4, -9, 7, -9, 4, 2, -9, 4, -9, 9, -9, 7, 4, -9), "triangle", ((0.5, 7, 0.5), (1.5, 9, 0.5), (2, 7, 1), (4.5, 4, 0.5), (5.5, 5, 0.5), (6, 4, 1.5)), False, 0.12),
    "tension": Style("a dispute, a risk, a countdown: low, few notes, it pushes", "phrygian", (0, 0, 1, 0), "x.......x.x.....", "........x.......", "x.xxx.xxx.xxx.xx",
                     "0.0.0.0.0.0.1.0.", (0, 7, -9, 0, 7, -9, 0, 8, 0, 7, -9, 0, 7, -9, 1, 0), "saw", ((0, 7, 1.5), (2, 8, 1), (4, 7, 1.5), (6, 5, 1.5))),
}


class Song:
    """sections: [(bar, "kick bass hat")]: from that bar on, those instruments ("" = silence, "all" = every one).

    root: frequency of the tonic. Give the one of the machine (its hits per second, any octave) and the music is in tune with what it moves.
    stops: beats of total silence before a hit: [(beat, beats)].
    """

    def __init__(self, clock: Clock, style: str | Style, sections: list[tuple[float, str]], *, root: float = 110.0, seed: int = 1, stops: list[tuple[float, float]] | None = None,
                 fills: bool = True, volume: float = 1.0) -> None:
        if isinstance(style, str) and style not in STYLES:
            raise ValueError(f"no style of song {style!r}: use {', '.join(STYLES)}")
        self.clock, self.seed, self.stops, self.fills, self.volume = clock, seed, stops or [], fills, volume
        self.style = STYLES[style] if isinstance(style, str) else style      # a Style of its own: dataclasses.replace(STYLES["engine"], chords=..., lead=...)
        self.name = style if isinstance(style, str) else "custom"
        while root >= 98:
            root /= 2
        while root < 49:
            root *= 2
        self.root = root                                                     # the octave of the bass
        self.sections = []
        for bar, names in sorted(sections):
            on = set(LAYERS) if names.strip() == "all" else set(names.split())
            if bad := on - set(LAYERS):
                raise ValueError(f"no instrument {', '.join(sorted(bad))}: use {', '.join(LAYERS)}")
            self.sections.append((bar, on))

    def layers(self, beat: float) -> set[str]:
        on: set[str] = set()
        for bar, names in self.sections:
            if beat >= bar * self.clock.per_bar - 1e-6:
                on = names
        return on

    def silent(self, beat: float) -> bool:
        return any(a - 1e-6 <= beat < a + n - 1e-6 for a, n in self.stops)

    def hz(self, beat: float, step: int, octave: int = 2) -> float:
        """A note over the chord of this beat: step 0, 2, 4, 7... are its own notes. octave 2 is where a phone is loudest."""
        chord = self.style.chords[int(beat // self.clock.per_bar) % len(self.style.chords)]
        d, m = chord + step, MODES[self.style.mode]
        return self.root * 2 ** (octave + d // 7 + m[d % 7] / 12)

    def render(self) -> tuple[np.ndarray, np.ndarray]:
        """The music (n, 2) and the curve with which its kick pushes everything else."""
        ck, st, sr = self.clock, self.style, synth.SR
        rng = np.random.default_rng(self.seed)
        drums, low, keys, wide = (synth.Track(ck.duration) for _ in range(4))
        push = np.ones(drums.n)
        six = ck.beat / 4
        cache: dict = {}

        def play(tr, name, f, hz, sec, t, gain, pan=0.0, **kw):
            key = (name, round(hz, 2), round(sec, 3), *kw.values())
            if key not in cache:
                cache[key] = f(hz, sec, np.random.default_rng(len(cache) + 11), **kw)
            tr.put(cache[key], t, gain, pan)

        starts = {b * ck.per_bar for b, _ in self.sections}
        for s in range(ck.beats * 4):
            beat, k = s / 4, s % (4 * ck.per_bar) % 16
            if self.silent(beat):
                continue
            t, on = ck.at(beat) + (six * st.swing if s % 2 else 0), self.layers(beat)
            fill = self.fills and any(0 < b - beat <= 1 and not self.silent(b - 0.25) and len(self.layers(b)) > len(on) for b in starts)
            if "kick" in on and st.kick[k] in "xo" and not fill:
                play(drums, "kick", synth.kick, 0, 0, t, 0.95 if st.kick[k] == "x" else 0.6)
                i = np.arange(int(0.2 * sr)) + round(t * sr)
                push[i % drums.n] = np.minimum(push[i % drums.n], 1 - 0.6 * np.exp(-np.arange(len(i)) / sr / 0.07))
            if "snare" in on and st.snare[k] in "xo" and not fill:
                hit = st.snare[k] == "x"
                play(drums, "clap" if st.clap else "snare", synth.clap if st.clap else synth.snare, 0, 0, t, 0.72 if hit else 0.32, 0.05)
            if fill:
                play(drums, "snare", synth.snare, 0, 0, t, 0.25 + 0.1 * (s % 4), 0.1)
            if "hat" in on and st.hat[k] != ".":
                play(drums, st.hat[k], synth.open_hat if st.hat[k] == "O" else synth.hat, 0, 0, t, (0.42 if s % 4 == 2 else 0.26) * rng.uniform(0.85, 1.1), 0.25)
            if "shaker" in on:
                play(drums, "shaker", synth.shaker, 0, 0, t, (0.22 if s % 2 else 0.36) * rng.uniform(0.85, 1.1), -0.3)
            ch = st.bass[k]
            if "bass" in on and ch not in ".-":
                n = 1
                while k + n < 16 and st.bass[k + n] == "-":
                    n += 1
                play(low, "bass", synth.bass, self.hz(beat, int(ch), 0), six * n * 0.9, t, 0.62)
            if "arp" in on and (d := st.arp[k]) > -9:
                play(keys, "arp", synth.pluck, self.hz(beat, d, 2), six, t, 0.27 * (1.15 if s % 4 == 0 else 0.85), 0.35 * math.sin(s * 0.7), shape=st.arp_shape)
            if "pad" in on and k == 0:
                for d, pan in ((0, -0.4), (2, 0.4), (4, 0.0)):
                    play(wide, "pad", synth.pad, self.hz(beat, d, 1), ck.beat * ck.per_bar * 0.98, t, 0.13, pan)
            if "bell" in on and k in (0, 6, 12):
                play(keys, "bell", synth.bell, self.hz(beat, {0: 7, 6: 9, 12: 4}[k], 2), 0.5, t, 0.16, -0.25)
        if any("lead" in on for _, on in self.sections):
            for p in range(math.ceil(ck.beats / 8)):
                for b, d, n in st.lead:
                    beat = p * 8 + b
                    if beat < ck.beats and "lead" in self.layers(beat) and not self.silent(beat):
                        play(keys, "lead", synth.lead, self.hz(beat, d, 2), ck.beat * n * 0.9, ck.at(beat), 0.22, 0.1)
        keys.echo(ck.beat * 0.75, 0.32)
        keys.room(0.16)
        wide.room(0.3, 1.4)
        x = drums.a + (low.a + keys.a + wide.a) * push[:, None]
        for a, n in self.stops:                                              # silence is silence: tails too
            i0, i1 = round(ck.at(a) * sr), round(ck.at(a + n) * sr)
            g = np.concatenate([np.linspace(1, 0, min(1200, i1 - i0)), np.zeros(max(0, i1 - i0 - 1200))])
            x[i0:i1] *= g[: i1 - i0, None] * 0.96 + 0.04 * g[: i1 - i0, None]
        return x * self.volume, push


__all__ = ["LAYERS", "MODES", "STYLES", "Song", "Style"]
