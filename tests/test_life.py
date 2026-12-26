"""What makes the people of irasuto alive: impulse, drag, sight, and the movements of the library around them."""

import json
import math

import pytest

from vectorframes import Ellipse, Group, Path, Rect, Text
from vectorframes.anchor import box, extent, where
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


# -- what comes alone ------------------------------------------------------------------
def arms(p, d=8):
    said = p._improvise()
    out = p.timeline()
    p.gestures, p.poses, p.feelings = said
    return out


def test_who_talks_moves_the_hands_and_stops_with_the_voice():
    p = girl().talk(0.5, 6)
    rows = arms(p)
    assert len(rows) >= 4 and rows[-1][1] == (p.rest, p.rest) and 6 <= rows[-1][0] < 6.5
    assert p.gestures == []                                                    # drawing twice gives the same
    assert p.element(8).to_svg(3) == p.element(8).to_svg(3)
    assert len(arms(girl(life=0).talk(0.5, 6))) == 1


def test_what_was_said_wins():
    assert arms(girl().pose("hips").talk(0, 6)) == girl().pose("hips").timeline()
    p = girl().talk(0, 6).pose("cheer", at=2)
    assert arms(p)[-1][0] == 2
    assert not any(3 < t < 7 for t, _ in arms(girl().walk(900, at=3, until=7).talk(0, 8)))


def test_a_feeling_that_arrives_brings_its_gesture():
    rows = arms(girl().feel("neutral").feel("crying", at=2))
    assert [t for t, _ in rows] == [0, 2]
    assert len(arms(girl().feel("crying"))) == 1 and len(arms(girl().feel("happy", at=2))) == 1


def card(id="card", w=380, h=260, **kw):
    return Group(id, children=[Rect(f"{id}_r", w=w, h=h, fill="#fff")], **kw)


@pytest.mark.parametrize("x", [250, 540, 830])
@pytest.mark.parametrize("facing", ["front", "left", "back"])
@pytest.mark.parametrize("size", [0.9, 1.5, 1.9])
def test_a_card_without_a_place_gets_a_good_one(x, facing, size):
    p = Irasuto("ana", x=x, y=1700, size=size, hair="long", facing=facing)
    b = extent(p.present(card(), at=1), 3)
    face = box(p.element(4), "ana_face") or (0, 0, 0, 0)
    assert b[0] >= 0 and b[2] <= 1080 and b[1] >= 185 and b[2] - b[0] > 150
    assert b[2] <= 802 or b[3] <= 872                                          # and the buttons of the apps do not cover it
    assert b[2] <= face[0] + 30 or b[0] >= face[2] - 30 or b[3] <= face[1] + 30 or b[1] >= face[3] - 30


def test_cards_take_turns():
    p = Irasuto("ana", x=540, y=1700, size=1.1)
    a, b, c = (p.present(card(f"c{k}"), at=1 + 2 * k) for k in range(3))
    where = lambda e, t: tuple(round(v, -2) for v in extent(e, t)[:2])
    assert where(a, 4) != where(b, 4) and where(a, 2) == where(c, 6.5)
    assert extent(a, 6) is None and extent(b, 6) is not None
    assert arms(p)[-1][1] == (p.rest, p.rest)                                  # and the arm comes down


def test_a_card_goes_under_the_headline():
    from vectorframes import platforms

    make = lambda: extent(Irasuto("ana", x=540, y=1700, size=1.4).present(card(), at=1), 3)
    free, token = make(), platforms.HEADLINE.set(600)
    try:
        assert make()[1] >= 599 and free[1] < 600
    finally:
        platforms.HEADLINE.reset(token)


def test_what_is_written_without_names():
    r, e, q = Rect("r", 1, 2, 30, 40, 5), Ellipse("e", 1, 2, 30), Path("p", "M0 0H9")
    assert (r.w, r.h, r.r, r.rotation, e.rx, q.d) == (30, 40, 5, 0, 30, "M0 0H9")
    for bad in (lambda: Rect("r", 1, 2, 3, 4, 5, 6), lambda: Rect("r", 1, x=2)):
        with pytest.raises(TypeError, match="order|by its name"):
            bad()


def test_joy_does_not_wait_for_the_arm():
    p = girl()
    p.present(card(), at=1, until=9)
    p.feel("excited", at=3)
    assert any(t == 3 for t, _ in arms(p))


def test_a_hand_that_holds_keeps_it_and_the_eyes_open_to_look():
    from vectorframes.irasuto_props import phone

    p = girl().feel("happy")
    p.hold(phone("ph", 70), at=0)
    busy, was = p._busy(1), list(p.gestures)
    p.present(card(x=700 if 1 in busy else 100, y=400), at=1)
    assert p.gestures == was
    assert "eyes" not in next(f for t, f in reversed(p._rows()) if t <= 1.2) and p._rows()[-1][1]["eyes"] == "arc"


def test_preview_says_what_is_wrong_with_a_card():
    from vectorframes.anchor import people_notes
    from vectorframes.svgfile import illustration

    say = lambda *els: "\n".join(people_notes(illustration(*els, width=1080, height=1920, duration=4)))
    mk = lambda: Irasuto("ana", x=540, y=1700, size=1.5)
    p, mine = mk(), card()
    out = p.present(mine, at=1)
    assert say(p.element(4), out) == "" and "does not enter" in say(p.element(4), mine) and "not in the scene" in say(p.element(4))
    p = mk()
    over = p.present(card(x=540, y=p.sees_from(0)[1]), at=1)
    assert "covers the face" in say(p.element(4), over)
    p = mk()
    out = p.present(card(x=1000, y=500), at=1)
    assert "out of the picture" in say(p.element(4), out)


def test_a_text_takes_its_words_where_everybody_writes_them():
    t = Text("t", "Hola", 5, 6, size=30)
    assert (t.text, t.x, t.y, t.size) == ("Hola", 5, 6, 30)
    with pytest.raises(TypeError, match="number of pixels"):
        Rect("r", "Hola", 0, w=3, h=3)


def test_an_error_names_the_line_of_the_user(tmp_path, capsys):
    from vectorframes.cli import main

    (tmp_path / "v.py").write_text("from vectorframes import Rect\n\nr = Rect('r', 'a', 0, w=3, h=3)\n")
    assert main(["preview", str(tmp_path / "v.py")]) == 2
    assert "v.py:3: r = Rect(" in capsys.readouterr().err
