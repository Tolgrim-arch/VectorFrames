"""The band of the thirties: who plays, in tune, swung, and never silent."""

import runpy
from pathlib import Path

import numpy as np
import pytest

from vectorframes import studio
from vectorframes.bigband import FEELS, RANGE, Band, _chords, _voicing, compose
from vectorframes.cli import main
from vectorframes.pulse import synth
from vectorframes.pulse.clock import Clock

CHORDS = "Dm6 | Gm6 | Em7b5 A7 | Dm6"
TUNE = {"A": "D5:2 F5:2 A5:4 -:8"}


def band(parts, **more):
    return Band(Clock(200, 4), CHORDS, parts, **{"tunes": TUNE, "old": 0.0, **more})


@pytest.mark.parametrize("name", ["trumpet", "plunger", "trombone", "sax", "clarinet", "tuba", "upright", "ragtime", "xylophone"])
def test_every_instrument_is_in_tune(name):
    midi = 45 if name in ("tuba", "upright") else 81 if name == "xylophone" else 57
    hz = 440 * 2 ** ((midi - 69) / 12)
    x = studio.VOICES[name][0](hz, 1.0, 0.7, 0)
    x = np.pad(x, (0, max(0, 96000 - len(x))))[2400:]
    f, at = np.abs(np.fft.rfft(x)), np.fft.rfftfreq(len(x), 1 / studio.SR)
    near = (at > hz * 0.94) & (at < hz * 1.06)
    assert np.isfinite(x).all() and abs(1200 * np.log2(at[near][f[near].argmax()] / hz)) < 20


def test_a_louder_trumpet_is_brighter_and_a_fall_falls():
    share = lambda x: np.square(synth.band(x, 2500, 12000)).sum() / np.square(x).sum()
    horn = studio.VOICES["trumpet"][0]
    assert share(horn(440, 0.6, 1.0, 0)) > 1.3 * share(horn(440, 0.6, 0.3, 0))
    end = lambda how: horn(440, 0.6, 0.8, 0, how)[27000:31000]
    peak = lambda x: np.fft.rfftfreq(len(x), 1 / studio.SR)[np.abs(np.fft.rfft(x))[20:40].argmax() + 20]
    assert peak(end("fall")) < 0.95 * peak(end(""))


def test_a_section_harmonizes_under_its_tune():
    assert _voicing(77, (2, 5, 9, 11), 4) == [77, 74, 71, 69]
    moved = _voicing(76, (2, 5, 9, 11), 3)                                     # a passing note takes the section with it
    assert moved[0] == 76 and [moved[0] - m for m in moved] == [77 - m for m in _voicing(77, (2, 5, 9, 11), 3)]
    assert len(_chords(CHORDS)) == 4 and len(_chords(CHORDS)[2]) == 2


def test_it_swings_less_when_it_is_fast_and_a_rag_does_not():
    at = lambda bpm, feel="swing": Band(Clock(bpm, 4), CHORDS, [(0, "bass")], feel=feel).long
    assert at(100) > at(200) > at(240) > at(300) > 0.5 == at(200, "ragtime")


def test_the_walking_bass_says_the_chord_on_the_first_beat():
    b = band([(0, "bass")])
    walk = b._walk(0, 4, np.random.default_rng(1))
    assert len(walk) == 16 and all(28 <= n.midi <= 60 for n in walk)
    assert all(walk[k * 4].midi % 12 == b.at(k * 4)[0] % 12 for k in range(4))


def test_a_solo_stays_in_range_and_lands_on_the_chord():
    b = band([(0, "bass")])
    for inst in ("clarinet", "plunger", "ragtime"):
        solo = b._solo(0, 4, inst, np.random.default_rng(3))
        assert solo and all(RANGE[inst][0] <= n.midi <= RANGE[inst][1] for n in solo)
        strong = [n for n in solo if n.beat % 1 == 0]
        assert sum(n.midi % 12 in b.at(n.beat)[1] for n in strong) >= 0.9 * len(strong)


def test_it_plays_and_closes_or_ends():
    b = band([(0, "drums bass piano A:trumpets answer:saxes"), (2, "toms bass solo:clarinet hits:brass")], breaks=(3,))
    x, push = b.render()
    assert len(x) == len(push) == round(b.clock.duration * synth.SR) and np.array_equal(x, b.render()[0])
    level = [float(np.sqrt(np.square(x[i : i + 12000]).mean())) for i in range(0, len(x) - 12000, 12000)]
    assert min(level) > 0.02 and np.abs(x).max() < 2
    assert len(band([(0, "bass")], loop=False).render()[0]) > len(x)
    assert abs(1200 * np.log2(b.hz(0, 0, 2) / 146.83)) < 2


@pytest.mark.parametrize(("parts", "more", "hint"), [
    ([(0, "drums kazoo")], {}, "nobody called"), ([(0, "Z:trumpets")], {}, "no role or tune"), ([(0, "A:kazoo")], {}, "no player"), ([(1, "bass")], {}, "starts in bar 0"),
    ([(0, "bass")], {"feel": "techno"}, "no feel"), ([(0, "bass")], {"tunes": {"A": "C4:3"}}, "whole bars")])
def test_mistakes_say_what_to_write(parts, more, hint):
    with pytest.raises(ValueError, match=hint):
        band(parts, **more)


@pytest.mark.parametrize("feel", FEELS)
def test_it_composes_and_what_it_writes_is_the_same_tune(feel, tmp_path):
    a, again, other = compose(feel, seed=4), compose(feel, seed=4), compose(feel, seed=5)
    assert a.written[2] == again.written[2] != other.written[2] and a.clock.duration > 40
    (tmp_path / "t.py").write_text(a.code(), encoding="utf-8")
    b = runpy.run_path(str(tmp_path / "t.py"))["song"]
    assert b.parts == a.parts and b.tunes == a.tunes and b.clock == a.clock and b.breaks == a.breaks
    assert compose(feel, bars=12, loop=True).clock.bars == 12


def test_from_the_command_line(tmp_path, capsys):
    assert main(["music", "band"]) == 0 and "noir" in capsys.readouterr().out
    out = tmp_path / "t.wav"
    assert main(["music", "band", "swing", "--bars", "12", "--key", "Bb", "-o", str(out)]) == 0 and out.stat().st_size > 1e6
    assert main(["music", "band", str(tmp_path / "t.py"), "-o", str(tmp_path / "u.wav")]) == 0
    assert (tmp_path / "u.wav").read_bytes() == out.read_bytes()
    runpy.run_path(str(Path(__file__).parents[1] / "examples" / "bigband.py"))
