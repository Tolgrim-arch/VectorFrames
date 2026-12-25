"""More nature for the weather: snow, blizzard, fog, petals, autumn, aurora, rainbow and flood: each one in a place and in a flat scene, what it takes, and its sound."""

import pytest

from vectorframes import Composition, Group, Rect, Scene
from vectorframes.animation import keys
from vectorframes.composition import compile_hyperframes
from vectorframes.places import MOMENTS
from vectorframes.scenery import scenery
from vectorframes.sound import SoundDesign
from vectorframes.weather import NATURE, kind_of, weather
from vectorframes.weather_flood import FLOATS, dropped
from vectorframes.weather_leaves import whirl
from vectorframes.weather_snow import frost, snow_cap


def page(elements, out, dur=2.0):
    """The page of the video; it refuses two elements with one id."""
    return compile_hyperframes(Composition(scenes=[Scene("s", dur, elements=elements)]), out).read_text(encoding="utf-8")


def hour(kind):
    return "night" if kind == "aurora" else "afternoon"


def word(id="word", **kw):
    return Group(id, x=540, y=500, children=[Rect(f"{id}_r", w=300, h=100, fill="#d9553f")], **kw)


ids = lambda els: [e.id for top in els for e in top.iter()]


def test_they_answer_to_their_names_in_spanish():
    said = {"nieve": "snow", "ventisca": "blizzard", "niebla": "fog", "pétalos de cerezo": "petals", "otoño": "autumn", "aurora boreal": "aurora", "arcoíris": "rainbow", "inundación": "flood"}
    assert {k: kind_of(k) for k in said} == said and set(said.values()) == set(NATURE)


@pytest.mark.parametrize("kind", NATURE)
def test_the_light_knows_its_hour_and_refuses_what_cannot_be_seen(kind):
    for when in MOMENTS:
        if kind == "aurora" and when == "morning":                               # the hour that is not told: an aurora takes the night
            assert weather(kind, when).light.name == "night"
        elif kind == "aurora" and when != "night" or kind == "rainbow" and when == "night":
            with pytest.raises(ValueError, match="only seen at night|needs the sun"):
                weather(kind, when)
        else:
            assert weather(kind, when).light.name == when
    assert weather("aurora").light.name == "night"


def test_an_argument_of_another_weather_is_refused_with_the_right_ones():
    with pytest.raises(TypeError, match="level"):
        weather("flood", cover=1)
    with pytest.raises(TypeError, match="gusts"):
        weather("rain", gusts=(1,))


@pytest.mark.parametrize("kind", NATURE)
def test_a_flat_scene_and_a_place_get_each_one(kind, tmp_path):
    hero = Rect("hero", x=540, y=1400, w=200, h=400, fill="#d9553f")
    w = weather(kind, hour(kind))
    out = w.around(2.0, hero, floor=1500)
    assert 0 < out.index(hero) < len(out) - 1
    assert "hero" in page(out, tmp_path / "flat")
    out = w.over(scenery("quiet-street", w.light), 2.0)
    assert "vf-place" in page(out, tmp_path / "lit")


@pytest.mark.parametrize("kind", ["blizzard", "flood"])
def test_the_vector_painter_draws_them_too(kind):
    w = weather(kind, "noon")
    svg = w.over(scenery("desert-road", w.light), 2.0)[0].to_svg(0.5, "")
    assert len(svg) > 20_000 and "nan" not in svg.lower()


def test_a_place_with_the_light_of_a_clear_day_is_refused_but_petals_take_any():
    with pytest.raises(ValueError, match="light of the weather"):
        weather("snow", "noon").over(scenery("park", "noon"), 2)
    assert weather("petals", "noon").over(scenery("park", "noon"), 2)


# ---- what they do to the place
def test_snow_settles_outside_and_never_in_a_room():
    w = weather("snow", "noon")
    count = lambda p: len(p.sheets)
    bare, white = scenery("park", w.light), scenery("park", w.light)
    w.over(white, 2)
    assert count(white) > count(bare)
    room, same = scenery("studio-office", w.light), scenery("studio-office", w.light)
    w.over(room, 2)
    assert count(room) == count(same) and w.indoors


def test_a_flood_rises_to_the_metres_that_it_is_told_also_in_a_room():
    w = weather("flood", "noon", level=keys((0, 0.1), (2, 0.8)))
    place = scenery("server-room", w.light)
    w.over(place, 2)
    assert place.water.at(0) == pytest.approx(0.1) and place.water.at(2) == pytest.approx(0.8)


# ---- what they take
@pytest.mark.parametrize("kind", ["snow", "blizzard", "petals", "autumn", "fog", "flood"])
def test_each_one_takes_a_word_that_was_still(kind, tmp_path):
    w = weather(kind, "noon").take(word(), at=0.6)
    out = w.around(3.0, floor=1500)
    assert any(i.startswith("word") for i in ids(out)) and len(ids(out)) == len(set(ids(out)))
    assert page(out, tmp_path, 3.0)
    (went, lands), = w.moments()
    assert went == 0.6 < lands < 3
    with pytest.raises(ValueError, match="Group"):
        weather(kind, "noon").take(Rect("r", x=keys((0, 0), (1, 5)), y=0, w=1, h=1), at=1).around(2.0)


@pytest.mark.parametrize("kind", ["aurora", "rainbow"])
def test_light_takes_nothing(kind):
    with pytest.raises(ValueError, match="only light"):
        weather(kind, hour(kind)).take(word(), at=1)


def test_what_falls_into_the_water_touches_it_at_its_second_and_floats():
    d = dropped(word(), 1.0, lambda t: 1500.0)
    assert 1.2 < d.hit < 2.2


def test_the_pieces_draw_alone(tmp_path):
    assert len(page([snow_cap("c", 400, 60), frost("f"), whirl("wh", at=0.2), *(FLOATS[k](f"fl_{k}") for k in FLOATS)], tmp_path)) > 10_000


# ---- sound
@pytest.mark.parametrize("kind", NATURE)
def test_each_one_sounds_the_same_each_time_and_in_stereo(kind):
    np = pytest.importorskip("numpy")
    made = []
    for _ in range(2):
        sd = SoundDesign(1.0)
        weather(kind, hour(kind)).sound(sd)
        made.append(np.array(sd.render()))
    a, b = made
    assert np.array_equal(a, b) and np.isfinite(a).all()
    assert 0.002 < float(np.abs(a).max()) < 1 and not np.array_equal(a[0], a[1])


def test_a_page_that_weighs_too_much_keeps_its_data_in_files(tmp_path, monkeypatch):
    from vectorframes import composition

    w = weather("fog", "noon")
    comp = Composition(scenes=[Scene("s", 1.0, elements=w.over(scenery("park", w.light), 1.0))])
    whole = compile_hyperframes(comp, tmp_path).read_text(encoding="utf-8")
    assert not (tmp_path / "data").exists() and "<script src" not in whole
    monkeypatch.setattr(composition, "MOST", 1000)
    light = compile_hyperframes(comp, tmp_path).read_text(encoding="utf-8")
    kept = sorted((tmp_path / "data").glob("vf_*.js"))
    assert kept and all(f'src="data/{f.name}"' in light and f.read_text(encoding="utf-8") in whole for f in kept) and len(light) < 0.6 * len(whole)
