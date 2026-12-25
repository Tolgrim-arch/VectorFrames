"""The great events: their light, the second of their blow, what comes off its place in both painters, what falls back where it was, and their sound."""

import math

import pytest

from vectorframes import Composition, Group, Rect, Scene
from vectorframes.animation import keys
from vectorframes.cli import main
from vectorframes.composition import compile_hyperframes
from vectorframes.places import MOMENTS, Camera
from vectorframes.placeview import browser
from vectorframes.scenery import scenery
from vectorframes.sound import SoundDesign
from vectorframes.spectacle import KINDS, dissolve, kind_of, relit, spectacle
from vectorframes.zerogravity import Float


def page(elements, out, dur=2.0):
    """The page of the video; it refuses two elements with one id."""
    return compile_hyperframes(Composition(scenes=[Scene("s", dur, elements=elements)]), out).read_text(encoding="utf-8")


def ids(elements):
    return [e.id for top in elements for e in top.iter()]


def test_an_event_answers_to_its_names_in_both_languages():
    said = {"meteorito": "meteor", "Volcán": "volcano", "maremoto": "tsunami", "gravedad cero": "zero-gravity", "luna roja": "eclipse", "zero_gravity": "zero-gravity"}
    assert {k: kind_of(k) for k in said} == said
    names = [n for k, (others, _, _) in KINDS.items() for n in (k.replace("-", " "), *others)]
    assert len(names) == len(set(names))
    assert spectacle("luna roja").red and not spectacle("eclipse").red
    with pytest.raises(ValueError, match="meteorito"):
        spectacle("godzilla")


@pytest.mark.parametrize("when", MOMENTS)
@pytest.mark.parametrize("kind", KINDS)
def test_the_light_changes_with_the_event_and_never_blinks(kind, when):
    e = spectacle(kind, when)
    assert e.light.name == when
    v = [e.change(k / 60) for k in range(300)]
    assert all(0 <= x <= 1.0001 for x in v)
    if e.later is not None:
        assert e.later.sky != e.light.sky and e.change(0.0) < 0.35 and max(v) > 0.85
        turns = [k for k in range(2, 300) if (v[k] - v[k - 1]) * (v[k - 1] - v[k - 2]) < 0 and abs(max(v[max(0, k - 30):k]) - min(v[max(0, k - 30):k])) > 0.3]
        assert len(turns) <= 2


# ---- a whole scene
@pytest.mark.parametrize("kind, name, how", [("meteor", "quiet-street", {}), ("meteor", "desert", {"where": "sand"}), ("volcano", "coast", {}), ("volcano", "classroom", {"sleeps": True}), ("eclipse", "desert", {"last": 1.0}),
                                             ("tsunami", "tokyo-street", {}), ("tsunami", "quiet-street", {"swallow": False}), ("tsunami", "classroom", {}), ("zero-gravity", "gamer-room", {})])
def test_a_lit_place_gets_the_event_in_both_painters(kind, name, how, tmp_path):
    e = spectacle(kind, "afternoon", at=0.8, **how)
    out = e.over(scenery(name, e.light), 2.0, Camera(turn=keys((0, 0), (1, 3, "smooth"))))
    assert "vf-place" in page(out, tmp_path)                                   # and no id is there twice, although the place is drawn under two lights
    assert e.indoors is (name in ("classroom", "gamer-room"))
    assert all(len(top.to_svg(1.0, "")) > 0 for top in out)


@pytest.mark.parametrize("kind", KINDS)
def test_a_flat_scene_goes_between_the_sky_and_what_passes_in_front(kind, tmp_path):
    e = spectacle(kind, "noon", at=0.6)
    out = e.around(2.0, Rect("hero", x=540, y=1400, w=200, h=400, fill="#d9553f"), floor=1500)
    assert "hero" in "".join(ids(out)) and "hero" not in "".join(ids(out[:1]))
    page(out, tmp_path)


def test_a_place_with_another_light_is_refused():
    with pytest.raises(ValueError, match="light"):
        spectacle("volcano", "noon").over(scenery("desert", "night"), 2)


def test_the_same_place_under_another_light_keeps_what_was_added():
    p = scenery("quiet-street", "noon")
    p.amid(6, [Rect("sign", w=50, h=50)])
    p.let(3, lambda t: (0, t, 0, 0, 0, 0))
    q = relit(p, MOMENTS["night"])
    assert q.light.name == "night" and set(q.loose) == {3} and len(q.sheets) >= len(p.sheets) - 40
    assert len(q.things) == len(p.things) and "sign_b" in ids(q.things[-1][1])
    a, b = dissolve(p.element("a", 2), q.element("b", 2), lambda t: t / 2, 2)
    assert (a.opacity.value(0), b.opacity.value(0), a.opacity.value(2), b.opacity.value(2)) == (1, 0, 0, 1)


# ---- each one
def test_the_eclipse_is_dark_at_its_second_and_the_sun_comes_back():
    e = spectacle("eclipse", "noon", at=2.0, last=1.5)
    assert e.covered(0.0) < 0.05 and e.covered(2.0) > 0.95 and e.change(2.6) > 0.95 and e.change(5.5) < 0.05
    with pytest.raises(ValueError, match="epilepsy"):
        spectacle("eclipse", last=0.4)


def test_what_floats_comes_back_to_its_place():
    f = Float(0.5, 2.0, 0.9, turn=(20, 30, 10), side=(0.2, 0.1))
    assert f.now(0.4) == (0, 0, 0, 0, 0, 0) and f.now(1.9)[0] > 0.3
    assert 2.0 < f.lands < 3.0
    y, _, _, a, _, c = f.now(f.lands + 1.5)
    assert abs(y) < 0.01 and max(abs(math.remainder(v, 360)) for v in (a, c)) < 1
    e = spectacle("zero-gravity", "night", at=0.4, until=1.8)
    room = scenery("gamer-room", e.light)
    e.over(room, 4.0)
    assert len(room.loose) >= 8 and len(e.landings(4.0)) >= 8 and all(1.8 < t < 4 for t, _ in e.landings(4.0))
    assert all(k.now(1.7)[1] >= -0.001 for k in room.loose.values())           # nothing goes through the floor


def test_a_loose_thing_moves_and_the_others_do_not():
    p = scenery("classroom", "morning")
    i = next(k for k, (name, _) in enumerate(p.pieces) if name != "box")
    a, b = p.pieces[i][1]
    p.let(i, lambda t: (0, t, 0, 0, 90 * t, 0))
    before, after = p.now(0.0), p.now(1.0)
    assert before[a].body[0][0][0][1] + 0.99 < after[a].body[0][0][0][1]
    assert all(before[k] is after[k] for k in range(len(before)) if not a <= k < b)


def test_a_meteor_breaks_a_word_only_if_it_stands_still():
    e = spectacle("meteor", at=0.8).smash(Rect("word", x=500, y=700, w=300, h=100))
    out = e.around(2.0)
    assert any("break" in i for i in ids(out))
    ball = next(x for top in out for x in top.iter() if x.id.endswith("_fly"))
    assert math.dist((ball.x.value(0.799), ball.y.value(0.799)), (500, 700)) < 20       # it falls on the word, not on the corner of the picture
    with pytest.raises(ValueError, match="Group"):
        spectacle("meteor").smash(Rect("w", x=keys((0, 0), (1, 5)), y=0, w=1, h=1))
    with pytest.raises(ValueError, match="sand"):
        spectacle("meteor", where="moon").over(scenery("desert", "morning"), 2)


def test_the_wave_covers_the_picture_or_leaves_its_water():
    e = spectacle("tsunami", at=1.0)
    street = scenery("quiet-street", e.light)
    out = e.over(street, 4.0)
    deep = next(x for top in out for x in top.iter() if x.id.endswith("_in"))
    assert 1.0 < e.covered < 3.0 and deep.opacity.value(e.covered + 0.3) == 1 and deep.opacity.value(1.0) == 0 and street.water is None
    e = spectacle("tsunami", at=1.0, swallow=False, depth=0.5)
    street = scenery("quiet-street", e.light)
    e.over(street, 4.0)
    assert e.covered is None and street.water.at(1.0) == 0 and street.water.at(3.9) == pytest.approx(0.5, abs=0.1)
    with pytest.raises(ValueError, match="depth"):
        spectacle("tsunami", swallow=False, depth=3).over(scenery("quiet-street", "morning"), 2)
    assert spectacle("tsunami", breaks=False).covered is None


# ---- sound
@pytest.mark.parametrize("kind", ["meteor", "volcano", "tsunami", "eclipse"])
def test_the_blow_is_heard_at_its_second(kind):
    np = pytest.importorskip("numpy")
    sd = SoundDesign(3.0)
    e = spectacle(kind, "noon", at=1.2)
    e.sound(sd, 0.0, 3.0)
    x = np.array(sd.render()[0])
    level = lambda a, b: float(np.sqrt(np.mean(x[int(a * 48000):int(b * 48000)] ** 2)))
    hit = 1.2 + (0.5 * e.run if kind == "tsunami" else 0.13)
    assert level(hit, hit + 0.3) > 1.5 * level(0.3, 0.8) > 0 and float(np.max(np.abs(x))) < 1.5


def test_what_falls_after_floating_sounds():
    pytest.importorskip("numpy")
    e = spectacle("zero-gravity", "night", at=0.4, until=1.8)
    e.over(scenery("gamer-room", e.light), 4.0)
    sd = SoundDesign(4.0)
    e.sound(sd, 0.0, 4.0)
    assert len(sd.tracks) >= 5 and sd.tracks[0].t == 0.4 and all(1.8 < c.t for c in sd.tracks[1:])


def test_the_pieces_draw_alone(tmp_path):
    from vectorframes.meteor import fireball
    from vectorframes.tsunami import wall
    from vectorframes.volcano import ashfall
    e = spectacle("zero-gravity", at=0.2)
    page([fireball("f", 60, 45, x=500, y=500), ashfall("a"), *wall("w", 1080, 1500, lambda t: 400 * t), e.letters("Hola", y=400), e.lift(Group("g", x=200, y=900, children=[Rect("r", w=90, h=90)]))], tmp_path)


@pytest.mark.skipif(browser() is None, reason="no browser")
def test_the_command_place_shows_an_event(tmp_path, capsys):
    assert main(["place", "desert", "--event", "meteorito", "--moment", "noon", "--at", "0.5", "-o", str(tmp_path)]) == 0
    assert (tmp_path / "desert-meteor-noon.png").stat().st_size > 100_000
    assert main(["place", "desert", "--event", "godzilla", "-o", str(tmp_path)]) != 0
