"""The line of time: dates, time that goes by, orders, and what each form draws."""

import re
from pathlib import Path as File

import pytest

from vectorframes import Chronology, Composition, Event, Rect, Scene, catalog, compile_hyperframes
from vectorframes.chronology import FORMS, elapsed, odometer, read_date, year_of
from vectorframes.chronology_forms import _Route
from vectorframes.cli import load
from vectorframes.elements import Text
from vectorframes.layout import check_layout

THREE = [("1989", "Game Boy"), ("2004", "DS"), ("2017", "Switch")]


def line(form="road", dates=THREE, **kw):
    return Chronology("t", [Event(*d) for d in dates], form=form, **kw)


def texts(el, t):
    """What is read at a moment."""
    out = []

    def walk(e, op):
        op *= e.prop("opacity", t)
        if op > 0.5:
            out.append(e.text) if isinstance(e, Text) else [walk(c, op) for c in getattr(e, "children", [])]

    walk(el, 1.0)
    return out


@pytest.mark.parametrize("written, year, month, day, minute", [(1997, 1997, 1, 1, 0), ("1997-10", 1997, 10, 1, 0), ("1969-07-20 20:17", 1969, 7, 20, 1217), ("44 a. C.", -43, 1, 1, 0), ("44 BC", -43, 1, 1, 0), (-44, -43, 1, 1, 0)])
def test_dates_are_read(written, year, month, day, minute):
    d = read_date(written)
    assert (d.year, d.month, d.day, d.minute) == (year, month, day, minute)


@pytest.mark.parametrize("wrong", ["2023-02-29", "1997-13", "25:00", "ayer", "", 0])
def test_a_date_that_does_not_exist_is_refused(wrong):
    with pytest.raises(ValueError, match="date"):
        read_date(wrong)


@pytest.mark.parametrize("a, b, said", [
    ("1994", "2006", "12 años"), ("2004", "2004", ""), ("2020-03", "2020-11", "8 meses"), ("2020-01", "2021-12", "1 año y 11 meses"), ("1969-07-16 13:32", "1969-07-20 20:17", "4 días"),
    ("04:09", "05:27", "1 h 18 min"), ("44 a. C.", "476", "519 años"), ("1997-10", "2001", "4 años"), ("2020-01-31", "2020-03-01", "30 días")])
def test_the_time_between_two_dates(a, b, said):
    assert elapsed(a, b) == said


def test_the_year_of_a_day():
    assert [year_of(read_date(d).value) for d in ("1999-12-31", "2000", "44 BC", "1 BC")] == [1999, 2000, -43, 0]


@pytest.mark.parametrize("form", FORMS)
def test_each_date_is_there_when_it_arrives(form):
    tl = line(form).play(at=[0.5, 1.7, 2.9])
    el = tl.element(4)
    for t, (_, title) in zip((0.9, 2.1, 3.3), THREE, strict=True):
        assert any(title in s for s in texts(el, t)), (form, title)
    assert not any("Switch" in s for s in texts(el, 0.9))                       # it is not told before its time


@pytest.mark.parametrize("form", FORMS)
def test_it_builds_and_fits(form, tmp_path):
    el = line(form, area=None).play(0.4, 0.9).whole(3.2).element(4)
    comp = Composition(scenes=[Scene("s", 4, background="#f5efe2").add(el)])
    compile_hyperframes(comp, tmp_path)
    assert [m for m in check_layout(comp, per_scene=3, pixels=False) if not (form == "depth" and "small" in m)] == []


def test_it_rewinds():
    tl = line().play(0.4, 1).go("1989", at=3.6)
    el = tl.element(5)
    assert tl.place(2.6) == 2 and tl.place(4) == 0
    assert "Game Boy" in texts(el, 4.4) and tl.lit(2, 4.4) == 1                 # what was told is not forgotten


def test_the_last_whole_tells_all_and_an_earlier_one_keeps_the_secret():
    assert "Switch" in texts(line().whole(1).element(2), 1.9)
    early = line().whole(1).play(2, 1)
    assert "Switch" not in texts(early.element(5), 1.5)


def test_the_tape_and_the_lanes_measure_time():
    tl = line("tape").play(0.4, 1)
    x = [tl.point(k, 0.4)[0] for k in range(3)]
    assert (x[1] - x[0]) / (x[2] - x[1]) == pytest.approx(15 / 13, abs=0.01)
    lanes = Chronology("l", [Event("2004", "PSP", until="2014"), Event("2011", "Vita", until="2019")], form="lanes").go("2010", at=1).whole(2)
    assert lanes.figure(1) == 2010 and lanes.figure(2) == 2019


def test_the_figure_rolls_to_the_year():
    shown = lambda v, digit: odometer("o", v).children[0].children[digit].children[0].prop("y", 0) / -(300 * 1.1)
    assert [round(shown(2017, i), 3) for i in range(4)] == [2, 0, 1, 7]
    assert shown(1999.5, 0) == pytest.approx(1.5) and shown(1998.5, 0) == 1     # a wheel waits for the one on its right
    assert [round(shown(-43, i)) for i in (2, 3)] == [4, 4]


def test_a_point_is_where_the_mark_is():
    tl = line("path").play(0.4, 1)
    x, y = tl.point("Switch", 0)
    route = _Route(tl._drawn.d)
    assert min(abs(x - px) + abs(y - py) for px, py, *_ in (route.point(s) for s in range(0, int(route.long), 2))) < 3


def test_a_rumour_says_so():
    tl = Chronology("t", [Event("2020", "Anuncio"), Event("2027", "Sale", sure=False)]).play(0.5)
    assert "por confirmar" in texts(tl.element(4), 3)


def test_the_art_is_fitted_and_belongs_to_the_line():
    tl = Chronology("t", [Event("2020", "A", art=Rect("big", w=4000, h=9000)), Event("2021", "B")]).play(0.5).whole(3)
    x0, _, x1, _ = tl.area
    from vectorframes.bighand import extent
    box = extent(tl.element(4), 1.5)
    assert box[0] >= x0 - 60 and box[2] <= x1 + 60


@pytest.mark.parametrize("make, says", [
    (lambda: line("spiral"), "road"), (lambda: line(dates=[("2004", "a"), ("1989", "b")]), "in order"), (lambda: line().go("Wii", 1), "Game Boy"), (lambda: line().play([1, 1.05]), "0.1 s"),
    (lambda: line().element(3), "play"), (lambda: line().play(0.5).element(1), "lasts"), (lambda: line("path", [(str(1990 + i), "x") for i in range(12)]), "another form"),
    (lambda: line(dates=[("1989", "Un título larguísimo que no puede caber de ninguna manera en una sola fila cerrada"), ("1990", "b")]).play(0.5).element(4), "short")])
def test_errors_say_what_to_do(make, says):
    with pytest.raises(ValueError, match=says):
        make()


def test_the_user_asks_for_it_by_its_name():
    assert catalog.named_in("Haz una línea de tiempo de Zelda") == ["Línea de Tiempo"]
    assert catalog.named_in("un video sobre la cronología de Zelda") == []
    assert line("cinta").form == "tape"


def test_a_line_that_begins_on_its_first_date_does_not_need_time_to_get_there():
    line = Chronology("tl", [Event("1989", "Uno"), Event("2004", "Dos")], form="tape")
    line.play(at=[0, 0.75], dur=0.45)
    assert [at for at, _ in line.arrivals()] == [0, 0.75]


SKILL = (File(__file__).parents[1] / ".claude/skills/vf-timelines/SKILL.md").read_text(encoding="utf-8")


def test_the_examples_of_the_skill_run(tmp_path):
    whole, recipes = re.findall(r"```python\n(.*?)```", SKILL, re.DOTALL)
    f = tmp_path / "example.py"
    f.write_text(whole, encoding="utf-8")
    comp = load(str(f))
    comp.frame_svg(5.5)
    made = []

    def keep(*a, **kw):
        made.append(Chronology(*a, **kw))
        return made[-1]
    exec(recipes, {"Chronology": keep, "Event": Event, "BLUE": "#3f6f9a", "RED": "#d9553f", "events": [Event(*d) for d in THREE], "car": Rect("car", w=80, h=40, fill="#000000")})          # noqa: S102 - our own documentation
    assert {c.form for c in made} == set(FORMS)
    for c in made:
        Composition(scenes=[Scene("s", 8, elements=[c.element(8)])]).frame_svg(5)


@pytest.mark.parametrize("form", ["Camino", "Cinta", "Sendero", "Horizonte", "Épocas"])
def test_each_form_has_a_name_that_the_user_can_say(form):
    name = f"Línea de Tiempo en {form}"
    assert catalog.pick(name).name == "Línea de Tiempo"
    assert catalog.named_in(f"utiliza la {name} para una animación de la espera") == ["Línea de Tiempo"]
    description = SKILL.split("---")[1]
    assert f"en {form}" in description and name in SKILL
    readme = (File(__file__).parents[1] / "README.md").read_text(encoding="utf-8")
    assert f"| {name} |" in readme
