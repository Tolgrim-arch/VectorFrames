"""The weather: its light at every hour, bolts that hurt nobody, water only where the sky is open, things that a tornado takes, and its sound."""

import math

import pytest

from vectorframes import Composition, Group, Rect, Scene
from vectorframes.animation import keys
from vectorframes.cli import main
from vectorframes.colour import rgb
from vectorframes.composition import compile_hyperframes
from vectorframes.places import MOMENTS, Camera
from vectorframes.placeview import browser
from vectorframes.scenery import scenery
from vectorframes.sound import SoundDesign
from vectorframes.weather import KINDS, NATURE, Flash, glass_rain, kind_of, lightning, open_floor, rain, splashes, weather
from vectorframes.weather_dry import Tornado, mirage, sun, tumbleweed


def page(elements, out, dur=2.0):
    """The page of the video; it refuses two elements with one id."""
    return compile_hyperframes(Composition(scenes=[Scene("s", dur, elements=elements)]), out).read_text(encoding="utf-8")


bright = lambda c: sum(rgb(c)) / 3
FIRST = [k for k in KINDS if k not in NATURE]                                   # the others are in test_weather_nature.py


@pytest.mark.parametrize("when", MOMENTS)
@pytest.mark.parametrize("kind", FIRST)
def test_every_weather_changes_the_light_of_every_hour(kind, when):
    clear, li = MOMENTS[when], weather(kind, when).light
    assert li.name == when and li.sky != clear.sky                              # a place still knows that it is night
    if kind in ("rain", "storm", "tornado"):
        assert li.stars == 0 and li.cover > 0 and li.lamps >= clear.lamps
        warm = lambda c: rgb(c)[0] - rgb(c)[2]
        assert when == "night" or bright(li.key) < bright(clear.key) + 0.01 and (warm(li.key) < warm(clear.key) or bright(li.key) < 0.9 * bright(clear.key))


def test_a_weather_answers_to_its_names_in_both_languages():
    said = {"lluvia": "rain", "Tormenta eléctrica": "storm", "día caluroso": "heat", "tormenta de arena": "sandstorm", "torbellino": "tornado", "dust-storm": "sandstorm"}
    assert {k: kind_of(k) for k in said} == said
    names = [n for k, (others, _) in KINDS.items() for n in (k, *others)]
    assert len(names) == len(set(names))
    with pytest.raises(ValueError, match="lluvia"):
        weather("lava")


# ---- bolts
def test_bolts_never_blink_fast_enough_to_hurt():
    with pytest.raises(ValueError, match="epilepsy"):
        weather("storm", strikes=(1.0, 1.6))
    f = Flash((1.0, 2.0, 3.0))
    v = [f.value(k / 60) for k in range(240)]
    blows = [k / 60 for k in range(1, 240) if v[k] - v[k - 1] > 0.3]
    assert all(sum(a <= b < a + 1 for b in blows) <= 3 for a in blows)          # the limit of WCAG 2.3.1 is three in any second
    assert max(v) == 1.0 and f.value(0.98) == 0 and f.value(3.9) == 0


def test_a_bolt_is_seen_only_at_its_second_and_starts_and_ends_where_it_is_told():
    b = lightning("b", 1.0, top=(300, 0), hit=(700, 900))
    seen = lambda t: [c.opacity.value(t) for c in b.children]
    assert not any(seen(0.97)) and all(o > 0.8 for o in seen(1.01)) and not any(seen(1.9))
    assert all(o > 0.8 for o in [c.opacity.value(0.01) for c in lightning("c", 0.0).children])


# ---- rain
def test_rain_covers_the_picture_begins_and_stops():
    g = rain("r", strength=0.6, wind=0.3, at=1.0, until=3.0)
    layer = g.children[0].children[-1]
    assert layer.opacity.value(0.9) == 0 and layer.opacity.value(2.9) == pytest.approx(1) and layer.opacity.value(4.5) == 0
    with pytest.raises(ValueError, match="strength"):
        rain("r", strength=0)
    assert len(g.to_svg(1.0, "")) < 260_000


def test_rain_lands_on_open_floor_and_never_under_a_roof():
    w = weather("rain", "noon")
    stall = scenery("noodle-stall", w.light)
    floor = open_floor(stall, 60)
    assert len(floor) == 60
    assert all(math.hypot(x, z) < 20 for x, z in floor)
    w.over(stall, 2)
    assert 3 <= len(w.water) <= 5
    from vectorframes.weather import _between
    assert not any(_between(stall, (x, 0.05, z), (x, 14, z), 0.004) for x, z in floor)


# ---- a whole scene
@pytest.mark.parametrize("kind", FIRST)
def test_a_flat_scene_gets_a_sky_behind_and_the_weather_in_front(kind, tmp_path):
    hero = Rect("hero", x=540, y=1400, w=200, h=400, fill="#d9553f")
    out = weather(kind, "noon", strikes=(1.0,) if kind in ("storm", "tornado") else None).around(2.0, hero, floor=1500)
    assert 0 < out.index(hero) < len(out) - 1
    assert 'id="s-hero"' in page(out, tmp_path) or "hero" in page(out, tmp_path)


@pytest.mark.parametrize("kind, name", [("storm", "tokyo-street"), ("tornado", "desert-road"), ("heat", "desert"), ("sandstorm", "desert"), ("rain", "moving-train")])
def test_a_lit_place_gets_its_weather_in_both_painters(kind, name, tmp_path):
    w = weather(kind, "afternoon")
    out = w.over(scenery(name, w.light), 2.0, Camera(turn=keys((0, 0), (1, 5, "smooth"))))
    assert "vf-place" in page(out, tmp_path)
    svg = out[0].to_svg(0.5, "")
    assert w.indoors is (name == "moving-train")
    if kind == "tornado":
        assert "place_b_tor" in svg
    if name == "moving-train":                                                  # outside its windows, not over the passengers
        assert "place_f_rain" in svg and not any("rain" in e.id for e in out[1:])


def test_a_place_with_the_light_of_a_clear_day_is_refused():
    with pytest.raises(ValueError, match="light of the weather"):
        weather("storm", "noon").over(scenery("desert", "noon"), 2)


# ---- the tornado
def test_a_tornado_takes_a_thing_from_where_it_was_and_it_does_not_come_back():
    word = Rect("word", x=250, y=700, w=300, h=100)
    tor = Tornado("t", x=600, y=1500).take(word, at=1.0, dur=2.0)
    g = tor.element(4)
    far, near = (next(e for e in g.children if e.id == i) for i in ("t_t0b", "t_t0f"))
    assert (near.x.value(0.2), near.y.value(0.2), near.opacity.value(0.2), far.opacity.value(0.2)) == (250, 700, 1, 0)
    sides = {(near.opacity.value(t) > 0, far.opacity.value(t) > 0) for t in (1.0 + k * 0.05 for k in range(34))}
    assert sides == {(True, False), (False, True)}, "it goes before and behind the funnel, never both at once"
    assert near.opacity.value(3.01) == far.opacity.value(3.01) == 0 and near.y.value(2.9) < 500
    jump = max(math.dist((near.x.value(t), near.y.value(t)), (near.x.value(t + 1 / 60), near.y.value(t + 1 / 60))) for t in (0.95 + k / 60 for k in range(122)))
    assert jump < 160                                                           # it flies, it does not teleport
    ids = [e.id for e in g.iter()]
    assert len(ids) == len(set(ids))


def test_only_a_tornado_takes_and_only_what_stands_still():
    with pytest.raises(ValueError, match="only a tornado"):
        weather("rain").take(Rect("r", x=0, y=0, w=1, h=1), at=1)
    with pytest.raises(ValueError, match="Group"):
        Tornado("t").take(Rect("r", x=keys((0, 0), (1, 5)), y=0, w=1, h=1), at=1)
    w = weather("tornado").take(Group("g", x=300, y=600, children=[Rect("r", w=90, h=90)]), at=0.5)
    assert any("g_far" in {e.id for e in top.iter()} for top in w.around(3.0))


def test_the_pieces_draw_alone(tmp_path):
    assert len(page([glass_rain("g"), splashes("s"), splashes("u", line=((200, 500), (700, 480))), sun("d"), mirage("m"), tumbleweed("w", at=0.3)], tmp_path)) > 10_000


# ---- sound
def test_each_weather_sounds_and_its_thunder_follows_the_bolt():
    np = pytest.importorskip("numpy")
    sd = SoundDesign(3.0)
    weather("storm", "noon", strikes=(1.0,)).sound(sd, 0.0, 3.0)
    assert [round(c.t, 2) for c in sd.tracks] == [0.0, 0.0, 1.16]
    x = np.array(sd.render()[0])
    level = lambda a, b: float(np.sqrt(np.mean(x[int(a * 48000):int(b * 48000)] ** 2)))
    assert level(1.17, 1.4) > 3 * level(0.5, 1.1) > 0
    for kind in ("rain", "tornado", "heat", "sandstorm"):
        sd = SoundDesign(1.0)
        weather(kind, "night").sound(sd)
        L, R = sd.tracks[0].sound()
        assert 0.01 < float(np.max(np.abs(L))) < 1 and not np.array_equal(L, R)


def test_a_track_starts_before_the_video_or_ends_after_it_without_harm():
    sd = SoundDesign(0.01)
    sd.track(-0.005, ([0.1] * 480, [0.1] * 480))
    sd.track(0.005, lambda: ([0.2] * 480, [0.2] * 480), gain=0.5)
    L, _ = sd.render()
    assert len(L) == 480 and L[100] == pytest.approx(0.1) and L[300] == pytest.approx(0.1) and L[479] == pytest.approx(0.1)


@pytest.mark.skipif(browser() is None, reason="no browser")
def test_the_command_place_shows_a_weather(tmp_path, capsys):
    assert main(["place", "desert", "--weather", "lluvia", "--moment", "noon", "-o", str(tmp_path)]) == 0
    assert (tmp_path / "desert-rain-noon.png").stat().st_size > 100_000
