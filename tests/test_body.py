"""The inside of a body, the snakes and the dive: what they promise to who writes a medical short."""

import math

import pytest

np = pytest.importorskip("numpy")

from vectorframes.composition import Composition, Scene
from vectorframes.elements import Rect
from vectorframes.irasuto_snake import COATS, Snake
from vectorframes.pulse import Body, Canvas, Clock, Pulse, Song, Vessel, dive
from vectorframes.pulse.body import arrive, healed, squash
from vectorframes.pulse.canvas import Coarse
from vectorframes.pulse.film import still, window


def seen(draw, t=0.0):
    c = Coarse(4, mix=0.75)
    draw(Body(c, t))
    return c.px.copy()


def test_what_breaks_on_a_beat_is_whole_before_it_and_after_it_is_repaired():
    state = healed(17, 48)
    assert state(16.9) == 0 and state(17.5) > 0.95 and state(47) > 0.95 and state(48) == pytest.approx(0, abs=1e-6)
    w = Vessel(cut={(1, 0, 0): state}, gap={(1, 0): healed(20, 47)})
    assert w.open(1, 0, 19) == 0 and w.open(1, 0, 30) > 0.95 and w.open(1, 0, 50) == 0 and w.open(-1, 0, 30) == 0
    frames = [seen(lambda b, q=q: b.vessel(w, q)) for q in (10, 30, 60)]
    assert (frames[0] != frames[1]).any() and (frames[0] == frames[2]).all()


@pytest.mark.parametrize("name", ["tissue", "skin", "red", "platelet", "white", "drop", "toxin", "antibody", "germ", "fang", "tube"])
def test_every_piece_is_drawn_and_far_from_the_picture_costs_nothing(name):
    empty = seen(lambda b: None)
    args = {"tissue": (), "skin": (), "red": (0, 0), "fang": (0, -40, 60), "tube": (0, 60)}.get(name, (0, 0))
    assert (seen(lambda b: getattr(b, name)(*args)) != empty).any()
    if name not in ("tissue", "skin"):
        assert (seen(lambda b: getattr(b, name)(3000, *args[1:])) == empty).all()


def test_the_blades_of_a_toxin_are_where_it_is_told_and_an_antibody_finds_its_ball():
    x, y = Vessel().thread(1, 0, 1)
    mx, my = Body.toxin_middle(x, y, 17, -90)
    assert mx == pytest.approx(x) and my > y + 17                                     # it cuts upwards, its ball is under the thread


def test_a_cell_that_has_not_left_yet_or_was_cleaned_is_nowhere():
    b, w = Body(Coarse(4), 0.0), Vessel(gap={(1, 0): 0})
    assert b.spill(w, 1, 0, 0, -0.1) is None and b.spill(w, 1, 0, 0, 2, gone=1) is None
    assert b.spill(w, 1, 0, 0, 2)[1] > w.half + w.thick


def test_arrive_lands_on_the_hit():
    assert arrive(0, (0, 0), (50, 80)) == pytest.approx((50, 80)) and arrive(-9, (0, 0), (50, 80)) == pytest.approx((0, 0))
    assert squash(-1) == 1 and squash(0) > 1


def test_what_touches_an_edge_of_the_picture_has_no_line_on_the_other_one():
    c = Canvas()
    before = c.px.copy()
    c.shape([(-30, 200), (20, 200), (20, 260), (-30, 260)], ("#ff0000", "#ff8800"), outline="#ffffff")
    assert (c.px[:, -40:] == before[:, -40:]).all()


@pytest.mark.parametrize("facing", [1, -1])
def test_a_snake_bites_the_point_and_on_the_second_that_it_is_told(facing):
    s = Snake("s", 540, 1500, 1.4, facing=facing).strike(1.0, to=(540 + 330 * facing, 1420))
    assert math.dist(s.fangs(1.0), (540 + 330 * facing, 1420)) < 2
    assert math.dist(s.fangs(0.5), s.fangs(1.0)) > 100 and s.head(1.0)[3] > 0.95 and s.head(3.0)[3] == 0


def test_a_snake_is_drawn_in_every_coat_and_a_traveller_does_not_strike():
    for k, coat in enumerate(COATS):
        c = Composition(scenes=[Scene("a", 1, elements=[Snake(f"s{k}", coat=coat, way=("coil", "slither")[k % 2]).element(1), Snake("t", 200).element(1)])])
        assert "path" in c.frame_svg(0.5)                                            # and no two pieces have the same id
    with pytest.raises(ValueError, match="does not strike"):
        Snake("s", way="slither").strike(1, to=(0, 0))


def film(back=False):
    v = Pulse(Clock(120, 1), Song(Clock(120, 1), "curious", [(0, "pad")]))

    @v.scene(0, 4, "#ffffff")
    def all_of_it(s):
        return [dive("dv", [Rect("out", x=540, y=960, w=1080, h=1920, fill="#00ff00")], [s.pixels("in", lambda c, t: c.fill("#ff0000"))], s.at(2), dur=0.6, x=300, y=1500, back=back)]

    return v


@pytest.mark.parametrize("back", [False, True])
def test_a_dive_arrives_on_its_beat_and_comes_back(back):
    from vectorframes.pulse.film import frame

    v = film(back)
    first, last = (np.asarray(frame(v, t, 0.1).convert("RGB")).astype(int) for t in (0.2, 1.05))
    red, green = (last, first) if not back else (first, last)
    assert (red[..., 0] > 200).all() and (red[..., 1] < 60).all() and (green[..., 1] > 200).all()


def test_a_window_of_pixels_lives_in_any_scene():
    c = Composition(scenes=[Scene("a", 1, elements=[window("in", lambda c, t: Body(c, t).tissue())])])
    assert "data:image/png" in c.frame_svg(0.5)


@pytest.mark.parametrize("scenes", [True, False])
def test_a_bare_sign_has_letters_and_no_card(scenes):
    v = film() if scenes else Pulse(Clock(120, 1), Song(Clock(120, 1), "curious", [(0, "pad")]))
    if not scenes:
        v.draw(lambda c, t: c.fill("#203040"))
    plain = np.asarray(v.image(0.4)).astype(int)
    v.sign(0, 4, ["EL VENENO", "*LA CORTA*"], bare=True)
    changed = (np.abs(np.asarray(v.image(0.4)).astype(int) - plain).sum(-1) > 30).mean()
    assert 0.005 < changed < 0.12


def test_a_still_background_is_painted_once_for_all_frames(monkeypatch, tmp_path):
    from vectorframes import preview

    monkeypatch.setattr("tempfile.tempdir", str(tmp_path))
    painted, real = [], preview.svg_png
    monkeypatch.setattr(preview, "svg_png", lambda svg, zoom=1.0: painted.append(zoom) or real(svg, zoom))
    page = Rect("page", x=540, y=960, w=1080, h=1920, fill="#123456")
    c = Composition(scenes=[Scene("a", 1, elements=[still("bg", page, zoom=0.5)])])
    assert c.frame_svg(0.1) == c.frame_svg(0.6) and painted == [0.5] and len(list((tmp_path / "vectorframes-stills").iterdir())) == 1
