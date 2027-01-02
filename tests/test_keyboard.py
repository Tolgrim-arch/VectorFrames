"""Pianos, organs and electronic keyboards: what is written is what sounds."""

import numpy as np
import pytest

from vectorframes import keyboard, music, songfile, studio
from vectorframes.cli import main


def peak_hz(x, low=60, high=5000):
    f = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    hz = np.fft.rfftfreq(len(x), 1 / studio.SR)
    f[(hz < low) | (hz > high)] = 0
    return hz[f.argmax()]


@pytest.mark.parametrize("name", list(studio.KEYBOARDS))
def test_every_keyboard_is_in_tune_and_stops_when_the_key_is_released(name):
    x = studio.voice(name, 69, 100)
    assert np.isfinite(x).all() and np.abs(x).max() > 0.1
    near = peak_hz(x[:48000], 400, 480)
    assert abs(1200 * np.log2(near / 440)) < 8
    assert len(x) < 1.6 * studio.SR and abs(x[-1]) < 1e-3
    assert name in music.INSTRUMENTS


def test_a_harder_blow_is_brighter_and_an_organ_does_not_fade():
    share = lambda x: np.square(studio.synth.band(x, 2500, 12000)).sum() / np.square(x).sum()
    for name in ("grand", "synth_keys"):
        assert share(studio.voice(name, 57, 100, 10)) > 1.15 * share(studio.voice(name, 57, 100, 3))
    level = lambda x, a: float(np.sqrt(np.square(x[int(a * studio.SR) : int((a + 0.3) * studio.SR)]).mean()))
    organ, grand = studio.voice("organ", 60, 300), studio.voice("grand", 60, 300)
    assert level(organ, 2.5) > 0.8 * level(organ, 0.2) and level(grand, 2.5) < 0.6 * level(grand, 0.2)


def test_what_is_written():
    assert [(k.at, k.length, k.midi) for k in keyboard.read("C4:2 - Fa#3+Sib4:8")] == [(0, 2, 60), (6, 8, 54), (6, 8, 70)]
    assert [k.midi for k in keyboard.read("Do4 | Sol4")] == [60, 67]
    assert {k.midi % 12 for k in keyboard.read("Am")} == {9, 0, 4} == {k.midi % 12 for k in keyboard.read("Lam")}
    assert [(k.at, k.hand) for k in keyboard.read("C4 E4 ; C2:8")] == [(0, 0), (4, 0), (0, 1)]


@pytest.mark.parametrize(("text", "hint"), [("H4", "neither a note"), ("C4:x", "sixteenths"), ("C9", "A0 to C8"), ("- -", "nothing to play")])
def test_mistakes_say_what_to_write(text, hint):
    with pytest.raises(ValueError, match=hint):
        keyboard.read(text)


def test_a_keyboard_plays_in_stereo_at_its_loudness():
    y = keyboard.play("A4:8", "felt", bpm=120)
    assert y.shape[1] == 2 and abs(music.loudness(y[:, 0].tolist(), y[:, 1].tolist()) + 16) < 1
    assert len(keyboard.play("A4:8", bpm=120, pedal=True)) > len(y)
    with pytest.raises(ValueError, match="use grand"):
        keyboard.play("A4", "kazoo")


def test_from_the_command_line_and_in_a_song(tmp_path, capsys):
    assert main(["music", "play"]) == 0 and "organ" in capsys.readouterr().out
    assert main(["music", "play", "C4:2 E4:2", "--instrument", "clav", "-o", str(tmp_path / "a" / "k.wav")]) == 0
    assert (tmp_path / "a" / "k.wav").stat().st_size > 50000
    assert songfile.parse("Mood: curious\nMelody instrument: grand\nHarmony instrument: organ").chords == "organ"
