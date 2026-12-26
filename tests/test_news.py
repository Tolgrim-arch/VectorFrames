"""A short about news: its request is recognised, its starter works without passing for the video, and what it claims is marked and sourced."""

import dataclasses

import pytest

from vectorframes import beats, recipes
from vectorframes.elements import Rect, Text
from vectorframes.news_pieces import SURE, balance, calendar, front_page, goal, stamp, verdict
from vectorframes.project import new_project
from vectorframes.pulse import Clock, Song
from vectorframes.pulse.song import STYLES


def written(e):
    return ([e.text] if isinstance(e, Text) else []) + [x for c in getattr(e, "children", []) for x in written(c)]


@pytest.mark.parametrize(("request_", "skill"), [
    ("Haz un short sobre la polémica de Ubisoft con The Crew", "vf-news-short"), ("noticias de videojuegos de esta semana", "vf-news-short"), ("un short sobre las tendencias en videojuegos de 2026", "vf-news-short"),
    ("un video sobre los despidos en el estudio de Halo", "vf-news-short"), ("a short about the Nintendo lawsuit against a studio", "vf-news-short"), ("la controversia de un repositorio de GitHub", "vf-news-short"),
    ("un video narrado sobre la polémica de Ubisoft", ""), ("un short sobre cómo se hace un videojuego", ""), ("un short sobre el cierre de un volcán", ""), ("un short del repositorio ana/cosa", "vf-repo-short"), ("un short médico sobre la gripe", "vf-medical-short")])
def test_a_request_about_news_calls_its_recipe(request_, skill):
    assert getattr(recipes.find(request_), "skill", "") == skill


def test_every_recipe_has_its_skill_and_its_starter():
    from vectorframes import skills

    for r in recipes.RECIPES:
        assert r.skill in skills.registry()["skills"] and {"beats.md", "video.py"} <= {f.name for f in r.files()}
        assert "\n# STARTER:" in (recipes.HOME / r.folder / "video.py").read_text(encoding="utf-8")


def test_the_starter_is_a_film_that_works_and_does_not_pass_for_the_video(tmp_path):
    d = new_project(tmp_path, "caso", request="un short sobre la polémica de Ubisoft")
    assert "- Recipe: vf-news-short" in (d / "brief.md").read_text(encoding="utf-8")
    v = beats.load(d / "video.py")
    assert v.check() == [] and v.clock.duration == 32
    (d / "research.md").write_text("# Research\n## Facts\n" + "".join(f"- Fact {k} | https://example.org/{k} | 2026-12-25\n" for k in range(4)) + "## Disputed or unknown\n- x\n## Oddest true thing\nIt is odd.\n", encoding="utf-8")
    (d / "beats.md").write_text("## Question\nq\n## Tempo\n- 120\n## Map\n- 0..8: a | b\n- 8..32: a | b\n- 32..64: a | b\n## Loop\nl\n", encoding="utf-8")
    assert any("The Crew" in p for p in beats.status(d).problems)


def test_a_figure_on_a_sign_needs_its_source():
    assert beats.unsourced(["1294188", "25", "0,6"], "- 1,294,188 people | x | 2026-12-25\n- 0.6 mm") == []
    assert "40 is on a sign" in beats.unsourced(["40"], "- 400 | x | 2026-12-25")[0]


def test_how_sure_a_thing_is_has_a_closed_list():
    assert all(written(stamp("s", k, 0.0)) == [word] for k, (word, _) in SURE.items())
    with pytest.raises(ValueError, match="confirmed"):
        stamp("s", "surely", 0.0)
    assert written(verdict("v", "¿Hay ley?", "no", 1.0)) == ["¿Hay ley?", "NO"]


def test_a_front_page_shows_its_date_and_its_source():
    assert written(front_page("f", ["Uno", "Dos"], 1.0, date="31 MAR 2024", source="Fuente: X", picture=Rect("r", w=10, h=10))) == ["NOTICIAS", "31 MAR 2024", "Uno", "Dos", "Fuente: X"]


def test_a_calendar_shows_one_date_at_a_time():
    c = calendar("c", [("2024-03-31", 0.0), ("2026-01", 2.0)])
    faces = {g.id: g for g in c.children if g.id in ("c_0", "c_1")}
    assert set(written(faces["c_0"])) == {"2024", "31", "MAR"} and set(written(faces["c_1"])) == {"2026", "ENE"}
    assert [faces[f"c_{k}"].opacity.value(t) for t in (1.0, 3.0) for k in (0, 1)] == [1, 0, 0, 1]


def test_the_scales_lean_to_the_side_that_speaks_and_end_level():
    b = balance("b", Rect("l", w=10, h=10), Rect("r", w=10, h=10), [(1.0, -1), (3.0, 1), (5.0, 0)])
    arm = next(c for c in b.children if c.id == "b_a").rotation.value
    assert arm(0.5) == 0 and arm(2.9) < -10 and arm(4.9) > 10 and abs(arm(8.0)) < 0.01
    left = next(c for c in b.children if c.id == "b_l").y.value
    assert left(2.9) > left(0.5)                                                         # leaning to the left lowers the left pan


def test_a_goal_ends_in_the_true_figure():
    assert "1 294 188" in written(goal("g", 1294188, 1000000, 0.0, 2.0, label="1 millón"))


@pytest.mark.parametrize("folder", [r.folder for r in recipes.RECIPES])
def test_the_music_of_a_starter_sounds_from_beginning_to_end(folder, tmp_path):
    r = next(r for r in recipes.RECIPES if r.folder == folder)
    d = new_project(tmp_path, "caso", request={"medical": "un short médico", "repo": "un short del repo ana/cosa", "news": "una polémica"}[r.folder])
    left, right = beats.load(d / "video.py").song.render()
    assert len(left) == len(right) and abs(left).max() > 0.01


def test_a_voice_that_does_not_exist_is_said_at_once():
    clock = Clock(120, 4)
    with pytest.raises(ValueError, match="no voice bass_saw: use pad"):
        Song(clock, dataclasses.replace(STYLES["tension"], voices=("pad", "bass_saw", "pluck", "epiano", "bell")), [(0, "all")])
