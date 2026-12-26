"""What makes the people of irasuto alive: impulse, drag, sight, and the movements of the library around them."""

import json
import math

import pytest

from vectorframes import Group, Rect, Text
from vectorframes.anchor import extent, where
from vectorframes.composition import Scene, _bake
from vectorframes.deform import Deform, bend
from vectorframes.irasuto import Irasuto
from vectorframes.irasuto_acting import ACTS, Acting, flipped, vector
from vectorframes.irasuto_life import BACKS, Dangle, Hang, before
from vectorframes.moves import hop, jello, slam


def girl(id="ana", **kw):
    return Irasuto(id, x=400, y=900, **({"hair": "long", "bottom": "skirt", "face": "classic", "figure": "classic"} | kw))


def acting(life):
    return Acting((-20, 20), 166, [], 20, [(0, ACTS["rest"]), (1, ACTS["point"])], life=life)


# -- impulse ----------------------------------------------------------------------
def test_the_body_goes_the_other_way_first_and_the_gesture_is_still_on_the_word():
    alive, stiff = acting(1.0), acting(0.0)
    assert alive.state(0.7).lean == stiff.state(0.7).lean == 0
    assert alive.state(0.98).lean < -1.5 and stiff.state(0.98).lean == 0
    assert alive.state(0.98).drop > 2                                          # the knees bend to push
    for t in (1.45, 2.5):                                                      # it has arrived at the same time
        assert alive.state(t).lean == pytest.approx(stiff.state(t).lean, abs=1.6)


def test_there_is_no_impulse_without_time_for_it():
    assert before(1.0, 0.0) == pytest.approx(0.2)
    assert before(1.0, 0.7) == 0 and before(0.05, 0.0) == 0


def test_the_arm_goes_back_before_it_goes_up():
    arm = lambda life, t: where(girl(life=life).pose("point", at=1).element(3), "ana_arm1_fore", t)
    assert math.dist(arm(0, 0.99), arm(0, 0.8)) < 1 and math.dist(arm(1, 0.99), arm(1, 0.7)) > 4


def test_an_act_to_the_other_side():
    a, b = ACTS["point"], flipped(ACTS["point"])
    assert (b.lean, b.x, b.left, b.right) == (-a.lean, -a.x, a.right, a.left) and flipped(b) == a


# -- drag -------------------------------------------------------------------------
def test_what_hangs_is_late_passes_its_place_and_settles():
    d = Dangle(lambda t: (100 * min(1, max(0, (t - 1) / 0.2)), 0, 0), Hang(0, 200))
    xs = [d.at(i / 60)[0] for i in range(300)]
    assert xs[59] == pytest.approx(0) and min(xs[60:80]) < -15 and max(xs[75:120]) > 8 and abs(xs[-1]) < 0.5
    assert max(map(abs, xs)) < 0.42 * 200


def test_who_stands_still_costs_one_outline_and_who_moves_a_few():
    heavy = lambda p: len(json.dumps(_bake(Scene("s", 8, elements=[p.element(8)]), 30)))
    busy = lambda life: girl(life=life).pose("cheer", at=1).pose("point", at=3)
    assert heavy(girl()) < 1.3 * heavy(girl(life=0))
    assert heavy(busy(1)) < 700_000


@pytest.mark.parametrize("back", [*BACKS, "low_twintails", "braids", "side_braid"])
@pytest.mark.parametrize("facing", ["front", "left", "profile_right", "back"])
def test_every_hair_moves_in_every_view_and_does_not_fly_away(back, facing):
    boxes = [extent(girl(back=back, facing=facing, life=life).pose("cheer", at=0.5).element(2), 1.0) for life in (0, 1)]
    assert all(abs(a - b) < 70 for a, b in zip(*boxes, strict=True))


def test_the_picture_of_a_loop_closes():
    fig = girl().pose("cheer").element(3.0, repeats=True)
    a, b = (extent(fig, t, skip=lambda e: "floor" in e.id) for t in (0, 3.0))
    assert a == pytest.approx(b, abs=2.5)


def test_life_0_is_as_it_was():
    svg = girl(life=0).pose("cheer", at=1).element(3).to_svg(1.2)
    assert "_cut_by" not in svg and "_cut_by" in girl().pose("cheer", at=1).element(3).to_svg(1.2)


# -- sight ------------------------------------------------------------------------
@pytest.mark.parametrize("facing", ["front", "right", "left"])
@pytest.mark.parametrize("side", [-1, 1])
def test_the_eyes_go_to_the_thing_in_any_view(facing, side):
    eye = lambda p, t: where(p.element(3), "ana_face_e0", t)[0]
    p = girl(facing=facing).look_at((400 + side * 400, 500), at=1, until=2)
    q = girl(facing=facing)
    assert side * (eye(p, 1.6) - eye(q, 1.6)) > 3 and eye(p, 0.9) == pytest.approx(eye(q, 0.9), abs=0.5)
    assert eye(p, 2.9) == pytest.approx(eye(q, 2.9), abs=1)


def finger(p, side, t=2.4):
    n = 1 if side > 0 else 0
    fig = p.element(4)
    return where(fig, f"ana_arm{n}_hand", t)


@pytest.mark.parametrize(("x", "y"), [(800, 640), (0, 640), (700, 350), (100, 850)])
def test_the_arm_that_is_nearer_points_at_it(x, y):
    p = girl().point_at((x, y), at=1)
    hand = finger(p, x - 400)
    assert (hand[0] - 400) * (x - 400) > 0
    assert abs(hand[1] - 640) < 60 or (hand[1] - 640) * (y - 640) > 0


def test_who_has_it_behind_turns_first():
    p = girl(facing="left").point_at((800, 600), at=1)
    assert p._sides_at(0.5) == "left" and p._sides_at(1.5).endswith("right")


def test_present_makes_it_enter_with_the_gesture():
    p, card = girl(), Rect("card", x=700, y=560, w=120, h=80, fill="#48c")
    out = p.present(card, at=1.5, until=3, accent="tada", mark="circle", leave="shrink")
    assert isinstance(out, Group) and any(t == pytest.approx(1.22) for t, _ in p.gestures)
    seen = lambda t: (b := extent(out, t)) is not None and b[2] - b[0] > 60
    assert not seen(1.4) and seen(2.2) and not seen(3.8)
    assert isinstance(girl().present(card, at=1, enter=None), Group)


@pytest.mark.parametrize("x", [80, 720])
def test_what_comes_flying_does_not_cross_the_person(x):
    out = girl().present(Rect("card", x=x, y=500, w=60, h=60), at=1, enter="swoosh", until=2, leave="leave")
    xs = [(b[0] + b[2]) / 2 for t in range(100, 260, 4) if (b := extent(out, t / 100)) is not None]
    assert all((v - 400) * (x - 400) > 0 for v in xs)


# -- the movements of the library ----------------------------------------------------
def test_a_person_makes_the_movements_of_the_library_and_the_shadow_stays():
    p = girl().move(hop(at=1))
    q, fig = girl(), p.element(3)
    low = lambda f, id, t: where(f, id, t)[1]
    flying = max(low(q.element(3), "ana_head", t) - low(fig, "ana_head", t) for t in (1.2, 1.3, 1.4, 1.5))
    assert flying > 60
    assert low(fig, "ana_floor", 1.3) == pytest.approx(low(fig, "ana_floor", 0))
    assert girl(id="b").move([slam(at=0.5), hop(at=2)]).element(3).to_svg(1)


@pytest.mark.parametrize(("do", "says"), [
    (lambda p: p.look_at(p), "themselves"), (lambda p: p.look_at((0, 0), at=2, until=1), "after"), (lambda p: p.move(jello(at=1)), "animate"),
    (lambda p: p.move(hop), "call it"), (lambda p: p.present((3, 4)), "point_at"), (lambda p: p.present(Rect("r"), leave="shrink"), "until"), (lambda p: p.present(Rect("r"), enter="popp"), "pop"), (lambda p: p.point_at((1, 2), pose="cheer"), "present")])
def test_what_is_wrong_says_what_to_write(do, says):
    with pytest.raises((ValueError, TypeError), match=says):
        do(girl())


def test_vector_has_every_number():
    assert len(vector(ACTS["point"])) == len(acting(1).rows[1].wind)


# -- a cut that bends (deform) ----------------------------------------------------------
def test_what_a_bent_cut_hides_does_not_count_and_it_can_be_bent_again():
    g = Group("g", clip=Rect("c", w=100, h=100), children=[Rect("r", w=900, h=900, fill="#222")])
    once = Deform("d", [g], bend(20))
    box = extent(once, 0)
    assert box[2] - box[0] < 160
    twice = Deform("e", [once], bend(30))
    assert extent(twice, 0) != pytest.approx(box, abs=1)


def test_a_number_is_a_text():
    assert ">7<" in Text("n", text=7).to_svg(0)
