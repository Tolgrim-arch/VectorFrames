"""Composed music and the polish of the effects: what can be measured. Nobody can assert here that it sounds good."""

import math
import re
import shutil
from pathlib import Path

import pytest

from vectorframes import musiclab, sfx, songfile
from vectorframes.cli import main
from vectorframes.music import MOODS, SR, Note, Score, loudness
from vectorframes.project import TEMPLATES, animatic
from vectorframes.sfx import write_wav
from vectorframes.sound import EFFECT_LUFS, MUSIC_GAIN, SoundDesign, _tonal, polish
from vectorframes.story import music_report, music_undecided
from vectorframes.storyboard import StoryboardError, parse_music

CASES = Path(__file__).resolve().parent.parent / "evaluations" / "cases"

CURVE = [(0, 1), (3.1, 2), (7.3, 0), (8.45, 3)]


def level(x, a, b):
    part = x[int(a * SR):int(b * SR)]
    return math.sqrt(sum(v * v for v in part) / len(part))


@pytest.mark.parametrize("mood", MOODS)
def test_every_mood_stays_in_key_and_inside_its_parts(mood):
    s = Score(mood, CURVE, transpose=2)
    key = {(MOODS[mood].root + 2 + k) % 12 for k in MOODS[mood].scale}
    notes = s.notes(16)
    tuned = [x for x in notes if x.midi]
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
    gain = lambda a, b: 20 * math.log10(level(ducked, a, b) / level(free, a, b) / MUSIC_GAIN)
    assert gain(0.5, 1.9) == pytest.approx(0, abs=0.2) and gain(3, 4.5) == pytest.approx(-9, abs=0.5) and gain(7, 7.9) > -1.5


# ---------------------------------------------------------------- from the storyboard, without writing code
@pytest.fixture
def proj(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    d = Path(shutil.copytree(CASES / "sky-good", "projects/sky"))
    md = d / "storyboard.md"                                              # this case uses silences, which have to be asked for
    md.write_text(md.read_text(encoding="utf-8").replace("- Seed: 2\n", "- Seed: 2\n- Silence: yes\n"), encoding="utf-8")
    return d


def test_the_storyboard_writes_the_music(proj):
    board = animatic(proj)[0]
    score = board.score()
    assert score.name == "wonder" and score.seed == 2 and score.cues[0] == (0.0, 0) and score.cues[-1][1] == 0
    starts = [b.start for b in board.beats]
    assert [t for t, _ in score.cues[1:4]] == pytest.approx([starts[1], starts[3], starts[4]], abs=0.001)
    assert board.sound_design().music.cues == score.cues and board.sound_design(music=None).music is None


def test_music_set_and_check_need_nothing_else(proj, capsys):
    md = proj / "storyboard.md"
    before = md.read_text(encoding="utf-8")
    assert main(["music", "set", "sky", "tension", "--seed", "4"]) == 0
    text = md.read_text(encoding="utf-8")
    assert text.count("## Music") == 1 and "- Mood: tension\n- Seed: 4\n" in text and text.split("## Scenes")[1] == before.split("## Scenes")[1]
    assert "silence" in capsys.readouterr().out
    md.write_text(before.replace("## Music\n- Mood: wonder\n- Seed: 2\n- Silence: yes\n\n", ""), encoding="utf-8")
    assert main(["music", "sky"]) == 0 and "does not decide the music" in capsys.readouterr().out
    assert main(["music", "sky", "drive"]) == 0 and "drive, seed 1" in capsys.readouterr().out  # the short form
    assert parse_music(md.read_text(encoding="utf-8")) == {"mood": "drive"}
    assert main(["music", "set", "sky", "none: a bare voice suits a farewell"]) == 0 and "no music" in capsys.readouterr().out
    assert animatic(proj)[0].score() is None and music_undecided(proj) == ""


@pytest.mark.parametrize("argv,hint", [
    (["music", "set", "sky", "epic"], "use one of tension"), (["music", "set", "sky"], "say which mood"), (["music", "check"], "needs a project"),
    (["music", "render"], "music list"), (["music", "check", "nope"], "projects here: sky")])
def test_music_mistakes_say_what_to_do(proj, capsys, argv, hint):
    assert main(argv) == 2 and hint in capsys.readouterr().err


def test_wrong_music_in_the_storyboard_is_a_storyboard_error(proj):
    md = proj / "storyboard.md"
    text = md.read_text(encoding="utf-8")
    for bad, hint in ((text.replace("- Music: 3", "- Music: loud"), "not an intensity"), (text.replace("wonder", "epic"), "unknown mood"),
                      (text.replace("Seed: 2", "Seed: two"), "not a number"), (text.replace('0 on "te falta"', '0 on "aire"'), None)):
        md.write_text(bad, encoding="utf-8")
        if hint:
            with pytest.raises(StoryboardError, match=hint):
                animatic(proj)
        else:
            assert animatic(proj)[0].score().cues[-1][1] == 0
    md.write_text(re.sub(r"- Music: .*\n", "", text), encoding="utf-8")
    assert [k for _, k in animatic(proj)[0].score().cues] == [1, 2] and "default curve" in music_report(proj)[0]


def test_volume_and_ending_survive_another_mood(proj, capsys):
    md = proj / "storyboard.md"
    assert main(["music", "set", "sky", "tension", "--volume", "-3", "--ending", "cut"]) == 0
    assert parse_music(md.read_text(encoding="utf-8")) == {"mood": "tension", "volume": "-3", "ending": "cut", "silence": "yes"}
    assert main(["music", "set", "sky", "drive"]) == 0
    board = animatic(proj)[0]
    assert board.score().ending == "cut" and board.score().name == "drive" and board.sound_design().music_db == -3
    assert main(["music", "set", "sky", "drive", "--volume", "0", "--ending", "resolve"]) == 0
    assert parse_music(md.read_text(encoding="utf-8")) == {"mood": "drive", "ending": "resolve", "silence": "yes"}


def test_check_questions_a_music_that_never_settles(proj, capsys):
    assert main(["music", "check", "sky"]) == 0 and "does each one mark" not in capsys.readouterr().out
    md = proj / "storyboard.md"
    text, n = re.sub(r"^- Music: .*\n", "", md.read_text(encoding="utf-8"), flags=re.MULTILINE), iter("12" * 30)
    text = re.sub(r"^- Happens: .*$", lambda m: f"{m.group()}\n- Music: {next(n)}", text, flags=re.MULTILINE)
    md.write_text(re.sub(r"- Music: \d(?!.*- Music:)", '- Music: 1; 3 on "te falta"', text, flags=re.DOTALL), encoding="utf-8")
    assert main(["music", "check", "sky"]) == 0 and "does each one mark" in capsys.readouterr().out


def test_mix_command_with_and_without_a_recording(proj, capsys):
    shutil.rmtree(proj / "audio", ignore_errors=True)
    (proj / "sound_design.py").write_text(TEMPLATES["sound_design.py"].replace("{name}", "sky"), encoding="utf-8")
    assert main(["mix", "sky"]) == 2
    err = capsys.readouterr().err
    assert "music preview" in err and "Traceback" not in err and not (proj / "mix.m4a").exists()
    (proj / "audio").mkdir()
    tone = [0.2 * math.sin(i / 20) for i in range(48000)]
    write_wav(proj / "audio" / "voice.wav", tone, tone)
    assert main(["mix", "sky"]) == 0
    out = capsys.readouterr().out
    assert (proj / "mix.m4a").is_file() and "LUFS" in out and "music: wonder" in out


# ---------------------------------------------------------------- composition, written songs and the meter
def test_a_part_that_grows_is_announced_and_never_out_of_a_silence():
    notes = Score("drive", [(0, 1), (8, 3), (16, 0), (18, 3)]).notes(28)
    rise = [n for n in notes if n.inst == "riser"]
    assert len(rise) == 1 and rise[0].t + rise[0].dur == pytest.approx(8)
    assert [n.t for n in notes if n.inst == "crash"] == [8]


@pytest.mark.parametrize("mood", MOODS)
def test_the_melody_has_its_own_voice(mood):
    assert MOODS[mood].melody != MOODS[mood].pulse


@pytest.mark.parametrize("mood", MOODS)
def test_the_template_of_every_mood_is_a_song_that_plays(mood):
    s = Score(songfile.parse(songfile.template(mood)), [(0, 3)], name="song")
    assert {n.inst for n in s.notes(12)} >= {MOODS[mood].melody, "bass", *(["kick"] if "kick" in MOODS[mood].drums else [])} - ({"bass"} if MOODS[mood].pulse == "bass_pluck" else set())


def test_a_written_song_plays_what_is_written():
    mood = songfile.parse("Mood: drive\nKey: C major\nBpm: 120\nChords: C G/B | Am7 F\nMelody: C5:4 -:4 E5:8 |\n  G5:16\nKick: 9...9...9...9...\n")
    notes = Score(mood, [(0, 3)], ending="cut").notes(8)
    tune = [(n.t, n.midi) for n in notes if n.inst == mood.melody]
    assert tune[:3] == [(0, 72), (1.0, 76), (2.0, 79)]
    bass = {round(n.t, 3): n.midi % 12 for n in notes if n.inst == "bass"}
    assert bass[min(bass)] == 0 and bass[min(t for t in bass if t >= 2)] == 11


@pytest.mark.parametrize("text,hint", [
    ("Chords: Am H", "start with a note"), ("Chords: Amx", "after the note"), ("Melody: C5:4", "a bar has 16"), ("Melody: C5", "needs its length"),
    ("Melody: C9:16", "too low or too high"), ("Kick: 9...", "16 characters"), ("Tempo: 90", "no field"), ("Key: H minor", "start with a note"),
    ("Melody instrument: oboe", "is not one of"), ("Bpm: fast", "not a number"), ("Mood: epic", "is not one of")])
def test_mistakes_in_a_song_say_what_to_write(text, hint):
    with pytest.raises(ValueError, match=hint):
        songfile.parse(text)


def test_a_project_writes_its_own_song(proj, capsys):
    assert main(["music", "new", "sky", "--like", "tension"]) == 0
    assert animatic(proj)[0].score().name == "song"
    (proj / "song.md").write_text("Mood: tension\nChords: Dm Gm\n", encoding="utf-8")
    assert animatic(proj)[0].score().mood.custom[1][1] == (7, 10, 2)
    assert main(["music", "new", "sky"]) == 2 and "exists already" in capsys.readouterr().err


def test_the_meter_sees_what_is_wrong(tmp_path):
    n = 4 * SR
    low = [0.9 * math.sin(math.tau * 55 * i / SR) for i in range(n)]
    said = "\n".join(musiclab.analyze((low, [-v for v in low])).notes)
    assert "phone" in said and "cancel" in said and "muffled" in said
    assert musiclab.clashes([Note(0, "pad", 64, 2, 1), Note(0.5, "bell", 65, 1, 1)]) and not musiclab.clashes([Note(0, "pad", 64, 2, 1), Note(0.5, "bell", 67, 1, 1)])
    r, _ = musiclab.of_score(Score("curious", [(0, 3)]), 8, tmp_path / "m.png")
    assert (tmp_path / "m.png").is_file() and r.lufs == pytest.approx(-20, abs=0.5) and not r.clashes and r.phone_loss_db < 4.5


def test_the_music_only_stops_when_the_video_asks_for_it(proj):
    md = proj / "storyboard.md"
    assert min(k for _, k in animatic(proj)[0].score().cues) == 0
    md.write_text(md.read_text(encoding="utf-8").replace("- Silence: yes\n", ""), encoding="utf-8")
    assert min(k for _, k in animatic(proj)[0].score().cues) == 1


def test_a_hole_in_the_sound_is_found_and_the_moods_have_none():
    stopped = Score("drive", [(0, 2), (4, 0), (6, 2)]).render(10)
    (a, b), = musiclab.analyze(stopped).gaps
    assert 3.8 < a < 4.6 and b == pytest.approx(6, abs=0.15) and any("must not stop" in n for n in musiclab.analyze(stopped).notes)
    for mood in MOODS:
        assert not musiclab.analyze(Score(mood, [(0, 1), (5, 3)]).render(10)).gaps, mood
