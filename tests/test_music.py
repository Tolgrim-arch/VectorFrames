"""Composed music and the polish of the effects: what can be measured. Nobody can assert here that it sounds good."""

import math

import pytest

from vectorframes import sfx
from vectorframes.cli import main
from vectorframes.music import MOODS, SR, Score, loudness
from vectorframes.sound import EFFECT_LUFS, SoundDesign, _tonal, polish

CURVE = [(0, 1), (3.1, 2), (7.3, 0), (8.45, 3)]


def level(x, a, b):
    part = x[int(a * SR):int(b * SR)]
    return math.sqrt(sum(v * v for v in part) / len(part))


@pytest.mark.parametrize("mood", MOODS)
def test_every_mood_stays_in_key_and_inside_its_parts(mood):
    s = Score(mood, CURVE, transpose=2)
    key = {(MOODS[mood].root + 2 + k) % 12 for k in MOODS[mood].scale}
    drums = {*MOODS[mood].drums, *MOODS[mood].light}
    notes = s.notes(16)
    tuned = [x for x in notes if x.inst not in drums]
    assert {x.midi % 12 for x in tuned} <= key and all(24 < x.midi < 100 for x in tuned)
    assert not [x for x in notes if 7.3 <= x.t < 8.4]
    assert {round(x.t, 6) for x in notes} >= {0, 3.1, 8.45}  # the changes land exactly where they were asked
    assert MOODS[mood].melody in {x.inst for x in notes if x.t >= 8.45}


def test_tempo_bends_little_to_land_on_the_changes():
    for p in Score("drive", [(0, 1), (4.7, 2), (11.3, 3), (19.9, 2)]).parts(31):
        assert p.beats == round((p.end - p.start) * p.bpm / 60) and abs(p.bpm / 118 - 1) < 0.12


def test_silence_is_silence_and_intensity_rises():
    L, R = Score("tension", CURVE).render(16)
    assert len(L) == 16 * SR and max(map(abs, L + R)) < 1
    assert level(L, 7.7, 8.4) < 1e-4 and level(L, 9, 14) > level(L, 0.5, 3) > 0.005
    assert loudness(L, R) == pytest.approx(-20, abs=1)
    assert (L, R) == Score("tension", CURVE).render(16)
    assert Score("tension", CURVE, seed=2).notes(16) != Score("tension", CURVE).notes(16)


def test_wrong_requests_are_explained(capsys):
    with pytest.raises(ValueError, match="use one of"):
        Score("epic")
    with pytest.raises(ValueError, match="intensity"):
        Score("drive", [(0, 9)])
    assert main(["music", "render", "drive", "--parts", "zero"]) == 2
    assert "start:intensity" in capsys.readouterr().err


@pytest.mark.parametrize("name", ["dash", "retro-damage", "thud", "whoosh"])
def test_effects_have_one_loudness_and_are_heard_on_a_phone(name):
    doc = sfx.preset(name)
    raw = sfx.render(doc)
    done = polish(*raw, tonal=_tonal(doc))
    assert loudness(*done, 0.1) == pytest.approx(EFFECT_LUFS, abs=0.7) and max(map(abs, done[0])) <= 0.95

    def phone(pair):
        hp = [sfx.Biquad(), sfx.Biquad()]
        for f in hp:
            f.configure("highpass", 300, 0.7, SR)
        x = [hp[1].process(hp[0].process(v)) for v in pair[0]]
        return loudness(x, x, 0.1) - loudness(pair[0], pair[0], 0.1)

    assert phone(done) > -10 and phone(done) >= phone(raw) - 0.5


def test_music_steps_back_for_the_voice(tmp_path):
    voice = [0.3 * math.sin(i * 0.05) if 2 * SR < i < 5 * SR else 0.0 for i in range(8 * SR)]
    sfx.write_wav(tmp_path / "v.wav", voice, voice)
    sd = SoundDesign(8, narration=tmp_path / "v.wav", music=Score("wonder", [(0, 2)], ending="cut"))
    env = sd._voice(8 * SR)[2]
    free, ducked = sd.music.render(8)[0], sd._music(8 * SR, env)[0]
    gain = lambda a, b: 20 * math.log10(level(ducked, a, b) / level(free, a, b))
    assert gain(0.5, 1.9) == pytest.approx(0, abs=0.2) and gain(3, 4.5) == pytest.approx(-9, abs=0.5) and gain(7, 7.9) > -1.5
