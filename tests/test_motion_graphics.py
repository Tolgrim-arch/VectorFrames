"""The motion graphics of vf-kinetic, vf-elastic and vf-lyrics, as an agent that knows nothing meets them: recognised, wired, heard and checked before rendering."""

import pytest

from vectorframes import Composition, Rect, Scene, animate, catalog, library
from vectorframes.cli import load, main
from vectorframes.dissect import plan
from vectorframes.kinetic import Hit, backdrop, handheld, heard, hits, join
from vectorframes.moves import breathe, drop, pop
from vectorframes.project import new_project
from vectorframes.rhythm import Beats


def box(id="b"):
    return Rect(id, w=200, h=200, fill="#ff0000")


@pytest.mark.parametrize("request_, tools", [
    ("quiero un short súper dinámico, dopamínico, con motion graphics sobre Steam", ["Edición Cinética"]),
    ("un video con animaciones fluidas, expresivas, elásticas y dinámicas", ["Edición Cinética", "Movimiento Elástico"]),
    ("un anime edit con esta canción", ["Letra Viva"]),
    ("Utiliza la Deformación Elástica para que la caja salte", ["Deformación Elástica"]),
    ("Un video sobre economía dinámica", []),
    ("Haz un video sobre por qué los juegos son adictivos", []),
])
def test_a_person_does_not_say_the_name(request_, tools):
    assert catalog.named_in(request_) == tools


def test_a_dynamic_project_is_wired_and_a_calm_one_is_not(tmp_path):
    lively, calm = (new_project(tmp_path, n, request=r) for n, r in (("a", "un short dinámico sobre Tetris"), ("b", "un short sobre Tetris")))
    assert "join(composition.scenes" in (lively / "video.py").read_text() and "score(design" in (lively / "sound_design.py").read_text()
    assert 'CAPTIONS = "dynamic"' in (lively / "look.py").read_text()
    assert "kinetic" not in (calm / "video.py").read_text()
    for f in ("video.py", "sound_design.py"):
        compile((lively / f).read_text(), f, "exec")
    catalog.read("edicion cinetica", calm)                                      # named later, before the film is written
    assert (calm / "video.py").read_text().count("join(composition.scenes") == 1


def test_a_film_already_written_is_not_touched(tmp_path):
    p = new_project(tmp_path, "a", request="un short")
    mine = (p / "video.py").read_text() + "\ndef scene():\n    pass\n"
    (p / "video.py").write_text(mine)
    catalog.read("edicion cinetica", p)
    assert (p / "video.py").read_text() == mine


def test_a_movement_is_heard_when_it_strikes():
    one = lambda e: [(round(h.at, 2), h.kind) for h in hits(Composition(scenes=[Scene("s", 2, elements=[e])]))]
    assert one(animate(box(), drop(at=0.5, dur=0.4), breathe())) == [(0.9, "thump")]
    assert one(animate(box(), pop(0.3), sound=False)) == []
    assert one(heard(animate(box(), pop(at=0.3)), Hit(0.3, "slam"))) == [(0.3, "slam")]
    scenes = [Scene(n, 2, elements=[animate(box(), pop(at=0.5))]) for n in "ab"]
    assert [h.kind for h in hits(Composition(scenes=join(scenes, "whip:left")))].count("pop") == 2      # the copies that a join makes are silent


def test_the_plan_names_the_holes_before_rendering():
    good = handheld(Scene("good", 2, elements=[backdrop("k"), animate(box(), pop(at=0.1))]), kicks=[1, 1.5])
    said = plan(Composition(scenes=[good, Scene("dead", 3, elements=[box()])]))
    assert "dead: nothing strikes" in said and "dead: the picture is the same" in said and "good:" not in said


def test_a_song_gives_a_film_that_moves(tmp_path, capsys):
    from vectorframes.lyric import scaffold

    song = Beats("song.mp3", 9.01, 120, [i / 2 for i in range(18)], [(t, 0.9, "both") for t in (1.5, 3.9, 6.2)], [])
    f = tmp_path / "film.py"
    scaffold(song, str(f))
    comp = load(str(f))
    assert [round(s.duration, 1) for s in comp.scenes] == [1.5, 2.4, 2.3, 2.8] and comp.duration == pytest.approx(9, abs=0.04)
    assert main(["dissect", str(f)]) == 0 and "No holes" in capsys.readouterr().out
    with pytest.raises(FileExistsError):
        scaffold(song, str(f))


def test_the_list_of_movement_has_them():
    assert all(n in library.listing() for n in ("type_wall", "toon", "punch_in", "doodles"))
    assert "amount" in library.about("punch") and "toon(" in library.about("personaje de goma")
