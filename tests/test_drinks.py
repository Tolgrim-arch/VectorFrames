"""A commercial without words: the drink, sizes that move, things that float, and the song and the sounds that they need."""

import dataclasses
import io

import numpy as np
import pytest
from PIL import Image

from vectorframes import Ellipse, Group, Rect, beats, keys, preview, styles, tricks
from vectorframes import irasuto_drinks as drink
from vectorframes.cli import main
from vectorframes.deform import Deform, squash
from vectorframes.pulse import Clock, Song, synth
from vectorframes.pulse.song import STYLES
from vectorframes.studio import VOICES
from vectorframes.svgfile import illustration, moves, svg_text


def picture(els, t=0.0, w=400, h=400):
    return Image.open(io.BytesIO(preview.frame_png(illustration(*els, width=w, height=h, duration=3, background="#ffffff"), t))).convert("RGB")


# ----------------------------------------------------------------------------- sizes
def test_the_size_of_a_shape_may_move():
    e = Ellipse("e", x=200, y=200, rx=keys((0, 0), (1, 100, "linear")), fill="#000000")
    dark = lambda t: int((np.asarray(picture([e], t))[..., 0] < 128).sum())
    assert dark(0) == 0 and dark(0.5) == pytest.approx(np.pi * 50**2, rel=0.03) and dark(1) == pytest.approx(np.pi * 100**2, rel=0.03)
    assert e._local_box() == (-100, -100, 100, 100)
    r = Rect("r", w=keys((0, 20), (1, 60, "linear")), h=40, anchor="bottom")
    assert 'x="-20" y="-40" width="40" height="40"' in r._shape(0.5)
    assert '<rect x="-1.5" y="-50" width="3" height="100" rx="0"' in Rect("s", w=3)._shape()              # one that stands still is written as always


def test_a_size_that_moves_is_animated_in_the_svg_and_bends():
    c = illustration(Ellipse("e", rx=keys((0, 10), (1, 60)), x=200, y=200), width=400, height=400, duration=1)
    assert moves(c) and 'attributeName="rx"' in svg_text(c, None)
    bent = Deform("d", [Ellipse("e", rx=keys((0, 10), (1, 60)), fill="#000000")], squash(0.0, "bottom"), box=(-60, -60, 60, 60))
    a, b = (int((np.asarray(picture([Group("g", x=200, y=200, children=[bent])], t))[..., 0] < 128).sum()) for t in (0, 1))
    assert b > 20 * a > 0


def test_a_clip_still_has_to_stand_still():
    with pytest.raises(ValueError, match="still"):
        Group("g", clip=Ellipse("c", rx=keys((0, 1), (1, 5))))


# ----------------------------------------------------------------------------- the drink
def brand(**k):
    return drink.can("can", 180, "#00c000", **{"x": 200, "y": 370, "name": "Zas", "drops": False, **k})


def test_a_can_stands_on_its_point_and_carries_the_brand():
    box = brand()._outer_box()
    assert box[3] == pytest.approx(370, abs=20) and box[3] - box[1] == pytest.approx(180 * drink.TALL, rel=0.1)
    assert [e for e in brand().iter() if e.id.endswith("_name")] and not [e for e in brand(name="").iter() if e.id.endswith("_name")]


def test_half_a_turn_of_a_can_is_the_same_can_and_the_back_has_no_seam():
    a, half = (np.asarray(picture([brand(turn=t)]), int) for t in (0.0001, 180.0))
    assert np.abs(a - half).max() <= 40
    back = np.asarray(picture([brand(turn=90.0, name="")]), int)[330:352, 185:215]                          # where the two labels meet there is only cola
    assert np.abs(back - back[:, :1]).max() < 30


def test_what_is_printed_behind_does_not_show_at_the_edges():
    im = np.asarray(picture([brand(label=[Rect("mark", x=0, y=-90, w=60, h=40, fill="#ff0000")])]), int)
    red = np.argwhere((im[..., 0] > 200) & (im[..., 1] < 60))
    assert len(red) and red[:, 1].min() > 130 and red[:, 1].max() < 270


def test_a_can_opens():
    hole = lambda tab: next(e for e in brand(tab=tab).iter() if e.id.endswith("_hole")).prop("opacity", 0)
    assert hole(0) == 0 and hole(1) == 1


def test_the_parts_of_a_machine_are_where_it_says():
    m = drink.vending("m", 200, can=lambda i, w: drink.can(i, w, name="", drops=False), lit=1, x=200, y=395)
    x, y = drink.vending_at(200, "button", 200, 395)
    assert picture([m]).getpixel((round(x), round(y))) == (255, 226, 122)
    with pytest.raises(ValueError, match="poster"):
        drink.vending_at(200, "door")


def test_a_bubble_bursts_and_nothing_stays():
    b = drink.burst("b", 1.0, 90, "#000000", x=200, y=200)
    dark = [int((np.asarray(picture([b], t))[..., 0] < 128).sum()) for t in (0.9, 1.05, 1.5)]
    assert dark[0] == 0 < dark[1] and dark[2] == 0


def test_what_falls_in_a_glass_floats_on_the_surface():
    g = tricks.Glass("g", 200, 300, "#804020", x=200, y=380).pour(0, 0.5, 0.6).drop(drink.ice("i", 40, "#0000ff"), 1.0, x=20)
    floe = next(e for e in g.iter() if e.id == "g_drop1")
    assert floe.prop("opacity", 0.5) == 0 and floe.prop("y", 0.75) < -300                                  # it comes from above the rim
    assert floe.prop("y", 1.15) > g.liquid.surface(20, 1.15)[0] + 10 and floe.prop("y", 4) == pytest.approx(g.liquid.surface(20, 4)[0], abs=1)
    assert isinstance(picture([g], 2.5), Image.Image) and "Q" in g.liquid.body().at(1.2)                  # its waves have no corners


# ----------------------------------------------------------------------------- the song
def test_a_song_takes_stabs_an_answer_a_roll_a_filter_and_parts_of_its_own():
    ck = Clock(120, 8)
    st = dataclasses.replace(STYLES["arcade"], stab="x..x..x.x..x..x.", lead=((0, 7, 1), (12, 9, 2)), phrase=4, tune="key", answer=((2, 14, 0.5),))
    parts = lambda *names: Song(ck, st, [(0, " ".join(names))], fills=False).render()[0]
    base = parts("kick")
    for name in ("stab", "answer", "lead"):
        assert np.abs(parts("kick", name) - base).max() > 0.01, name
    built = Song(ck, st, [(0, "kick")], fills=False, builds=[(12, 4)]).render()[0] - base
    loud = [float(np.sqrt((built[round(ck.at(b) * synth.SR) : round(ck.at(b + 2) * synth.SR)] ** 2).mean())) for b in (8, 12, 14)]
    assert loud[0] < 1e-3 and loud[2] > loud[1] > 0.005
    x = Song(ck, st, [(0, "all")], sweep=[(0, 300), (15.9, 300), (16, 18000)]).render()[0].mean(1)
    high = lambda a, b: float((np.abs(np.fft.rfft(x[round(ck.at(a) * synth.SR) : round(ck.at(b) * synth.SR)]))[round((b - a) * ck.beat * 3000) :] ** 2).mean())
    assert high(20, 28) > 30 * high(4, 12)
    half = Song(ck, st, [(0, "kick"), (4, "kick", {"kick": "x..............."})])
    assert half.at(3).kick == st.kick and half.at(16).kick == "x..............."
    with pytest.raises(ValueError, match="no field"):
        Song(ck, st, [(0, "kick", {"drums": "x"})])


@pytest.mark.parametrize("name", ["crack", "fizz", "gulp", "ice", "pour"])
def test_the_sounds_of_a_drink(name):
    x = synth.EVENTS[name](440.0, 1.0, np.random.default_rng(1))
    assert np.isfinite(x).all() and 0.05 < np.abs(x).max() <= 4 and abs(float(np.mean(x))) < 0.05


@pytest.mark.parametrize("name", ["piano", "brass", "steel", "super"])
def test_the_new_instruments_are_in_the_table(name):
    assert name in VOICES


# ----------------------------------------------------------------------------- the format, said in the words of the user
def test_everything_on_the_music_is_a_format_of_any_style(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    yes = ("Sin texto, estilo Irasutoya, con todo sincronizado con una musica buenisima", "un corto sin voz sobre gatos", "al ritmo de la música", "all synced to the music", "no voice, please", "every cut on the beat")
    no = ("la voz va sincronizada con los labios", "un video sobre la historia de la música", "a video about the music industry")
    assert all(map(beats.asked_in, yes)) and not any(map(beats.asked_in, no))
    assert main(["new", "lata", "--request", yes[0] + ", usa el estilo vector-irasutoya"]) == 0
    assert "Format: pulse" in capsys.readouterr().out
    d = tmp_path / "projects" / "lata"
    assert beats.is_pulse(d) and "pixel" not in (d / "video.py").read_text(encoding="utf-8").lower() and "@v.scene" in (d / "video.py").read_text(encoding="utf-8")
    beats.load(d / "video.py")
    assert main(["new", "voz", "--format", "voice", "--request", yes[0]]) == 0 and (tmp_path / "projects" / "voz" / "script.md").is_file()
    assert main(["new", "pul", "--format", "pulse"]) == 0 and beats.is_pulse(tmp_path / "projects" / "pul")


def test_a_machine_without_packages_is_told_what_to_do(monkeypatch, capsys):
    from vectorframes import cli

    monkeypatch.delenv("VECTORFRAMES_DEBUG", raising=False)
    monkeypatch.setattr(cli, "_main", lambda argv: (_ for _ in ()).throw(ModuleNotFoundError("No module named 'numpy'", name="numpy")))
    assert main(["status"]) == 2
    said = capsys.readouterr().err
    assert "numpy" in said and "vectorframes setup" in said and "Traceback" not in said


def test_the_commercial_has_no_measured_problem_and_closes_its_loop():
    v = beats.load(styles.HOME.parent / "projects" / "fizzpop" / "video.py")
    assert v.check() == [] and v.clock.duration < 30
    first, last = (np.asarray(v.image(t, 1), int) for t in (0.0, v.clock.duration - 1 / 30))
    assert np.abs(first - last).mean() < 6
