"""Celebration and money: papers and coins that land where there is something, that never cover a face, fireworks that do not blink, words written with sparks, and their sound."""

import math

import pytest

from vectorframes import Composition, Group, Rect, Scene, celebration_sound
from vectorframes.animation import keys
from vectorframes.celebration import KINDS, Ground, Stage, _poly, celebration, kind_of
from vectorframes.composition import _bake, _runs, compile_hyperframes
from vectorframes.fireworks import Light_, Shell, Show
from vectorframes.irasuto import Irasuto
from vectorframes.money import Bills, Coins, signed
from vectorframes.places import Camera
from vectorframes.scenery import scenery
from vectorframes.sound import SoundDesign
from vectorframes.weather import weather


def page(elements, out, dur=1.0):
    """The page of the video; it refuses two elements with one id."""
    return compile_hyperframes(Composition(scenes=[Scene("s", dur, elements=elements)]), out).read_text(encoding="utf-8")


def someone():
    return Irasuto("ana", finish="soft_chalk").feel("happy")


def test_a_celebration_answers_to_its_names_in_both_languages():
    said = {"Fuegos artificiales": "fireworks", "confeti": "confetti", "monedas": "coins", "billetes": "bills", "dinero": "money", "fiesta": "party", "banknotes": "bills"}
    assert {k: kind_of(k) for k in said} == said
    names = [n for k, (others, _) in KINDS.items() for n in (k, *others)]
    assert len(names) == len(set(names))
    with pytest.raises(ValueError, match="monedas"):
        celebration("rain")
    with pytest.raises(ValueError, match="strength"):
        celebration("coins", strength=0)


@pytest.mark.parametrize("kind", KINDS)
def test_every_kind_goes_over_a_place_and_over_a_flat_scene(kind, tmp_path):
    c = celebration(kind, "night", seed=2)
    stall = scenery("noodle-stall", c.light).stand(someone(), "guest", tall=1.5)
    assert "vf-place" in page(c.over(stall, 1.0, Camera(turn=keys((0, 0), (1, 3)))), tmp_path)
    hero = Rect("hero", x=540, y=1400, w=200, h=400)
    out = celebration(kind, "noon").around(1.0, hero, floor=1600)
    assert 0 < out.index(hero) < len(out) - 1
    assert "hero" in page(out, tmp_path)


# ---- landing
def test_things_land_on_tables_and_on_the_floor_and_stay():
    p = scenery("cafe")
    stage = Stage(p, 5.0)
    assert max(Ground(p).base.values()) > 1 and Ground(None).at(0, 5) == 0
    for crowd in (Coins(stage), Bills(stage)):
        landed = [q for q in crowd.pieces if q.land < 1e8]
        assert len(landed) > 20
        for q in landed:
            x, y, z = q.path[-1]
            assert stage.ground.at(x, z) - 0.03 <= y <= stage.ground.at(x, z) + 1.0


def test_coins_make_a_heap_and_ring_when_they_land():
    c = Coins(Stage(scenery("park"), 6.0), strength=1.0, heaps=1.0)
    assert max(c.high.values()) > 0.15
    assert c.rings and all(0 <= t < 6 and 0 < near <= 1 for t, _, near in c.rings)


def test_nothing_falls_before_a_face():
    c = celebration("money", "noon", strength=1.0)
    p = scenery("park", c.light).stand(someone(), "path", tall=1.5)
    c.over(p, 3.0)
    for crowd in c.crowds:
        st = crowd.stage
        (x0, y0, x1, y1), = st.clear
        assert x1 - x0 > 80 and y1 - y0 > 80
        for q in crowd.pieces:
            for w in q.path[::5]:
                at = st.home.see(w)
                assert not (at and st.home.depth(w[0], w[2]) < st.split and x0 < at[0] < x1 and y0 < at[1] < y1)


def test_in_a_room_nothing_comes_through_the_ceiling():
    c = celebration("money", "noon")
    c.over(scenery("gamer-room", c.light), 2.0)
    assert c.indoors and all(crowd.stage.top < 5 and all(q.path[0][1] < crowd.stage.top for q in crowd.pieces) for crowd in c.crowds)


def test_a_zoom_does_not_paint_every_piece_again():
    c = celebration("bills", "noon", until=0.0)
    out = c.over(scenery("park", c.light), 2.0, Camera(zoom=keys((0, 1), (2, 1.2))))
    zoomed = [e for e in out[0].iter() if "_z" in e.id and not e.id.endswith("_in") and "scale_x" in e.animated_props()]
    assert zoomed and all(e.y == c.crowds[0].stage.place.space.horizon for e in zoomed)


# ---- your things
def test_a_price_bursts_and_a_title_is_revealed(tmp_path):
    price = Group("price", x=540, y=500, children=[Rect("r", w=400, h=200)])
    c = celebration("coins", at=9.0).burst(price, at=0.5)
    out = c.around(2.0, floor=1500)
    shown = out[-1]
    assert (shown.x, shown.y) == (540, 500) and shown.opacity.value(0.4) == 1 and shown.opacity.value(0.6) == 0
    thrown = c.crowds[0].pieces
    assert len(thrown) > 30 and all(q.born >= 0.5 for q in thrown)
    x, y, *_ = c.crowds[0].stage.home.see(thrown[0].p)
    assert 300 < x < 780 and 350 < y < 650
    r = celebration("confetti", at=0.5, shots=()).reveal(Group("t", x=1, y=2, children=[Rect("q", w=9, h=9)]), at=0.5).around(1.0)[-1]
    assert r.opacity.value(0.4) == 0 and r.opacity.value(0.55) == 1 and r.scale_x.value(1.0) == 1
    with pytest.raises(ValueError, match="Group"):
        celebration("coins").burst(Rect("m", x=keys((0, 0), (1, 5)), w=1, h=1), at=1)
    with pytest.raises(ValueError, match="write"):
        celebration("fireworks").reveal(price, at=1)
    with pytest.raises(ValueError, match="only fireworks"):
        celebration("coins").write("1M", at=1)


def test_the_money_has_the_sign_that_is_asked_for():
    assert all(signed(s) for s in ("$", "€", "¥", "£", "star"))
    with pytest.raises(ValueError, match="star"):
        signed("&")


# ---- fireworks
def test_the_light_of_fireworks_never_blinks():
    shells = [Shell(0.2 * i, 540, 400, 300, "peony", "#ff6b5e", "#ffffff") for i in range(20)]
    f = Light_(shells)
    v = [f.value(k / 60) for k in range(300)]
    blows = [k / 60 for k in range(1, 300) if v[k] - v[k - 1] > 0.05 and v[k - 1] <= v[k - 2]]
    assert blows and all(sum(a <= b < a + 1 for b in blows) <= 3 for a in blows)          # WCAG 2.3.1
    assert max(v) <= 1


def test_a_word_is_written_with_sparks_inside_the_picture_and_the_sky_is_free_for_it():
    show = Show(6.0, words=[("10M", {"at": 3.0})])
    word = next(s for s in show.shells if s.form == "word")
    assert all(s.at + s.life <= 3.2 or s.at >= 3.0 for s in show.shells)
    from vectorframes.fireworks import _Burst
    stars = _Burst(show, word).stars
    assert len(stars) > 40 and max(abs(x) for x, *_ in stars) < 540
    with pytest.raises(ValueError, match="hold"):
        Show(3.0, words=[("A", {"at": 1.0, "wide": 3})])


def test_fireworks_light_the_place_and_go_out():
    c = celebration("fireworks", "night", shots=(1.0,))
    p = scenery("park", c.light)
    before = len(p.lamps)
    c.over(p, 3.0)
    new = [k for k in p.lamps if k.level is not None]
    assert len(p.lamps) == before + 1 == before + len(new)
    assert new[0].level.value(0.9) == 0 and new[0].level.value(1.1) > 0.8 and new[0].level.value(2.95) == 0


def test_it_goes_under_a_weather(tmp_path):
    w = weather("rain", "night")
    c = celebration("coins", w.light)
    p = scenery("park", w.light)
    assert c.into(p, 1.0) == []
    text = page(w.over(p, 1.0), tmp_path)
    assert "place_f_rain" in text and "place_c_p0" in text


# ---- its size in the page
def test_what_lies_still_is_written_once():
    assert _runs([0, 1, 2]) == 0 and _runs([0, 0, 1, 1, 0]) == [0, 0, 2, 1, 4, 0] and _runs([0]) == 0
    c = celebration("coins", until=-1.0)
    q = _bake(Scene("s", 4.0, elements=c.around(4.0)), 30)
    assert len(str(q)) < 400_000


def test_a_long_script_goes_to_its_own_file(tmp_path, monkeypatch):
    """HyperFrames refuses a page of more than 16 MB: the movement of a video and the pictures of its places do not count."""
    from vectorframes import composition

    r = lambda: [Rect("r", x=keys((0, 0), (1, 100, "linear")), y=0, w=5, h=5)]
    assert "window.__VF = {" in page(r(), tmp_path) and not (tmp_path / "data").exists()
    monkeypatch.setattr(composition, "APART", 10)
    text = page(r(), tmp_path)
    assert "window.__VF = {" not in text and '<script src="data/0.js"></script>' in text
    assert (tmp_path / "data" / "0.js").read_text(encoding="utf-8").startswith("window.__VF = {")
    monkeypatch.undo()
    assert "window.__VF = {" in page(r(), tmp_path) and not list((tmp_path / "data").iterdir())


def test_a_shape_in_whole_pixels_is_shorter():
    p = [(0.24, 0.31), (10.26, 0.4), (5.5, -8.74)]
    assert _poly(p) == "M0.2 0.3l10.1 0.1-4.8-9.1Z" and len(_poly(p, True)) < len(_poly(p))


# ---- sound
def test_each_celebration_sounds_on_its_moment():
    np = pytest.importorskip("numpy")
    c = celebration("fireworks", "night", shots=(1.0,))
    with pytest.raises(ValueError, match="after over"):
        c.sound(SoundDesign(2.0))
    c.around(2.0)
    sd = SoundDesign(2.0)
    c.sound(sd, 0.0, 2.0)
    assert [round(k.t, 2) for k in sd.tracks] == [0.15, 1.07]
    x = np.array(sd.render()[0])
    level = lambda a, b: float(np.sqrt(np.mean(x[int(a * 48000):int(b * 48000)] ** 2)))
    assert level(1.07, 1.3) > 4 * level(0.2, 1.0) > 0
    for sound in (celebration_sound.pop(), celebration_sound.papers(1.0), celebration_sound.notes(1.0), celebration_sound.register(), celebration_sound.coins(1.0, [(0.2, -0.5, 1.0)] * 300)):
        top = max(float(np.max(np.abs(s))) for s in sound)
        assert 0.002 < top < 1 and math.isfinite(top)


def test_a_word_of_sparks_is_read_whole_between_the_buildings():
    from vectorframes.fireworks import OpenSky

    party = celebration("fireworks", "night", shots=()).write("10M", at=1.0)
    street = scenery("tokyo-street", party.light)
    room = OpenSky(street)
    party.over(street, 3.0)
    s = next(s for s in party.show.shells if s.form == "word")
    from vectorframes.handwriting import width

    x0, x1 = room(s.y - 0.5 * s.size, s.y + 0.5 * s.size)
    half = width("10M", 1.0) * s.size / 2
    assert x0 <= s.x - half and s.x + half <= x1 and s.size > 90
    with pytest.raises(ValueError, match="no open sky"):
        celebration("fireworks", "night").write("FELICIDADES", at=1.0).over(scenery("tokyo-street", party.light), 3.0)


def test_nothing_falls_before_the_face_of_a_flat_scene():
    from vectorframes.celebration import _heads

    ana = Irasuto("ana", x=540, y=1560, size=1.0).element(3.0)
    x0, y0, x1, y1 = _heads([ana], 3.0)[0]
    assert x0 < 540 < x1 and 850 < y0 < y1 < 1250
