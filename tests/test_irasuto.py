"""The style vector-irasutoya: every piece draws, moves and keeps its rules."""

import math
import re
import xml.etree.ElementTree as ET

import pytest

from vectorframes import irasuto_props as props
from vectorframes import irasuto_views
from vectorframes.elements import Group
from vectorframes.faces import alike
from vectorframes.finish import Finish
from vectorframes.irasuto import (
    AGES,
    BACKS,
    BOTTOMS3,
    DOMES,
    EFFECTS3,
    EXTRA3,
    FEELINGS3,
    FRINGES,
    GESTURES3,
    GRIPS,
    HAIRS,
    HANDS3,
    KINDS,
    LOCKS,
    PAIRS,
    PLACES,
    TOPS3,
    Irasuto,
)
from vectorframes.irasuto_birds import Bird
from vectorframes.irasuto_cast import ROLES, SAVED, saved
from vectorframes.irasuto_figures import bent_path
from vectorframes.irasuto_pets import Pet
from vectorframes.painted import Painted
from vectorframes.pathmath import bounds, flatten
from vectorframes.svgfile import illustration, svg_text

THINGS = ("cane", "bottle", "swaddle", "laptop", "monitor", "phone", "server", "gamepad", "console", "sheet", "folder", "parcel", "coin", "bill", "magnifier", "bulb", "trophy", "lock", "clock", "bug", "fire", "desk", "chair", "bench", "plant", "tree", "building", "cloud", "sun", "flower", "mic", "pen", "book", "bag", "flag")


def ok(*els, seconds=2.0):
    comp = illustration(*els, duration=seconds)
    comp.scenes[0].check_ids()
    frames = [svg_text(comp, t) for t in (0.0, seconds * 0.6)]
    for text in frames:
        ET.fromstring(text)
        assert not re.search(r"\bnan\b", text)
    return frames


@pytest.mark.parametrize("i", range(max(len(FEELINGS3), len(GESTURES3), len(HAIRS))))
def test_every_option_is_drawn(i):
    pick = lambda options: list(options)[i % len(options)]
    p = Irasuto("p", hair=pick(HAIRS), fringe=pick(FRINGES), top=pick(TOPS3), bottom=pick(BOTTOMS3), age=pick(AGES), extras=(pick(EXTRA3),), turn=(i % 3 - 1) * 0.6)
    ok(p.feel(pick(FEELINGS3)).feel("happy", at=0.8).pose(pick(GESTURES3), at=0.5).gaze(1, 0, at=0.3).talk(1, 1.5).element(2))


@pytest.mark.parametrize("kind", list(KINDS))
@pytest.mark.parametrize("bottom", ["trousers", "skirt"])
def test_everybody_moves(kind, bottom):
    p = Irasuto("p", x=200, kind=kind, bottom=bottom if kind == "person" else None)
    start, later = ok(p.walk(500, at=0, until=2).sit(at=2.2).stand(at=3).jump(at=4).dance(at=5.5, until=6.5).element(7), seconds=7)
    assert start != later


def test_two_people_said_alike_are_alike_and_others_are_not():
    ana = Irasuto("ana", hair="bob", top="sweater", top_color="#e8808a", skin="#ffd2ab")
    twin = Irasuto("eva", hair="bob", top="sweater", top_color="#e8808a", skin="#ffd2ab", hair_color=ana.hair_color, bottom=ana.bottom)
    leo = Irasuto("leo", hair="short", top="suit", extras=("glasses",), skin="#dc9a5f")
    assert alike(ana.traits, twin.traits)
    assert not alike(ana.traits, leo.traits)
    assert not alike(ana.traits, Painted("rosa").traits)


@pytest.mark.parametrize("name", THINGS)
def test_things_draw(name):
    ok(getattr(props, name)("a", x=300, y=600), getattr(props, name)("b", 90, x=700, y=600))


@pytest.mark.parametrize("kind", ["speech", "thought", "shout"])
def test_bubbles_titles_and_signs_draw(kind):
    ok(props.bubble("b", 500, 220, "¿Un bug?", kind=kind, tail=(-200, 180), x=540, y=400), props.title("t", "Dos\nlíneas", x=540, y=200), props.sparkles("s", x=540, y=800), props.petals("p"))


def test_no_hand_is_larger_than_the_fist_and_the_open_hand():
    def size(shape):
        boxes = [e._local_box() for e in Irasuto("p")._hand("h", shape, 1, False)]
        return boxes[0][2] - boxes[0][0], max(b[2] for b in boxes) - min(b[0] for b in boxes), max(b[3] for b in boxes) - min(b[1] for b in boxes)

    fist = size("fist")[0]
    for shape in HANDS3:
        palm, wide, long = size(shape)
        assert palm <= 1.08 * fist and wide <= 90 and long <= 96, (shape, palm, wide, long)


def test_an_expression_can_have_several_signs_and_the_wrong_one_is_named():
    ok(Irasuto("p", nose="triangle").feel("happy", fx=("notes", "gleam")).feel("tired", at=1, bags=2, shade=1, hatch=1, stray=1).element(2))
    with pytest.raises(ValueError, match="fx"):
        Irasuto("p").feel("happy", fx=("notes", "confetti"))
    with pytest.raises(ValueError, match="nose"):
        Irasuto("p", nose="roman")


def test_a_hand_on_the_nape_goes_behind_the_head_and_comes_back():
    p = Irasuto("p").pose("scratch_head", at=1).pose("rest", at=2)
    up = next(e for e in p.element(3).iter() if e.id == "p_upper")
    names = [e.id for e in up.children]
    behind, front = (next(e for e in up.children if e.id == n) for n in ("p_nape1", "p_arm1"))
    assert names.index("p_nape1") < names.index("p_head") < names.index("p_arm1")
    assert [(behind.prop("opacity", t), front.prop("opacity", t)) for t in (0.5, 1.5, 2.5)] == [(0, 1), (1, 0), (0, 1)]


@pytest.mark.parametrize("name", ["dejected", "queasy", "smug", "stern", "awestruck", "exhausted", "flushed", "sombre", "sinister", "enraged", "panicked", "shivering", "greedy", "hungry"])
def test_new_faces_work_in_animals_too(name):
    ok(*[Irasuto(k, kind=k).feel("happy").feel(name, at=1).element(2) for k in KINDS], Pet("pet").feel(name).element(2), Bird("bird").feel(name).element(2))


def test_wrong_names_say_the_right_ones():
    for wrong in ({"hair": "mop"}, {"back": "mop"}, {"locks": "curly"}, {"dome": "square"}, {"kind": "dragon"}, {"extras": ("monocle",)}):
        with pytest.raises(ValueError):
            Irasuto("p", **wrong)
    with pytest.raises(ValueError):
        Irasuto("p").feel("bored to death")


def test_felt_does_not_move_the_edge():
    assert "feDisplacementMap" not in Finish("felt").svg("f", 0)
    assert "feDisplacementMap" in Finish("gouache").svg("f", 0)


def _finishes(p):
    return [e.finish for e in p.element(2).iter() if e.finish]


def test_the_chalk_measures_the_same_on_the_screen_at_any_size():
    small, large = (_finishes(Irasuto("p", size=s))[0] for s in (0.75, 3.0))
    for n in ("edge", "scale", "speck"):
        assert small.v[n] * 0.75 == pytest.approx(large.v[n] * 3.0)
    sparrow = Bird("s", "sparrow", size=5)
    assert _finishes(sparrow)[0].v["scale"] * sparrow.k == pytest.approx(large.v["scale"] * 3.0)
    mine = _finishes(Irasuto("p", size=3, finish=Finish("chalk", edge=2)))[0]
    assert (mine.kind, mine.v["edge"]) == ("chalk", 2)                         # a finish of your own is not touched


def test_each_person_has_a_grain_of_their_own():
    seeds = lambda id: {f.seed for f in _finishes(Irasuto(id))}
    assert seeds("ana") == seeds("ana") and seeds("ana").isdisjoint(seeds("leo"))


def test_signs_are_of_chalk_and_limbs_have_no_patches():
    figure = Irasuto("p").feel("in_love").element(2)
    signs = [e for e in figure.iter() if e.id.startswith("p_fx_") and not isinstance(e, Group)]
    assert signs and all(e.finish.kind == "soft_chalk" for e in signs)
    assert all(e.finish.v["wash"] == 0 for e in figure.iter() if e.finish and "shin" in e.id)


@pytest.mark.parametrize("animal", [lambda: Pet("p", "shiba", x=0).walk(until=2, run=True), lambda: Bird("p", "pigeon", x=0).walk(until=2), lambda: Bird("p", "crow", x=0, air=True).fly(until=2)])
def test_the_chalk_rides_on_a_body_that_moves(animal):
    """The filter moves with the body, and what it holds is drawn where it was."""
    trunk = next(e for e in animal().element(2).iter() if e.id == "p_trunk")
    places = []
    for t in (0.5, 0.63, 0.8):
        x, y, a = (trunk.prop(n, t) for n in ("x", "y", "rotation"))
        still, undo = trunk.children[0], trunk.children[0].children[0]
        assert still.prop("rotation", t) == pytest.approx(-a)
        assert (undo.prop("x", t), undo.prop("y", t)) == pytest.approx((-x, -y))
        places.append((round(x, 2), round(y, 2), round(a, 2)))
    assert len(set(places)) == 3


@pytest.mark.parametrize("shape", HANDS3)
def test_hands_have_no_lines_inside(shape):
    assert all(e.fill and not e.stroke for e in Irasuto("p")._hand("h", shape, 1, False))


def test_sidelocks_fall_over_the_shoulders_and_move_with_the_head():
    p = Irasuto("p", hair="sidelocks", hair_color="#c71e25", top="shirt", extras=("tie",)).feel("sly").pose("cheeks")
    upper = next(e for e in p.element(2).iter() if e.id == "p_upper")
    names = [e.id for e in upper.children]
    assert names[-1] == "p_low" and names.index("p_head") < names.index("p_arm0")
    head, low = (next(e for e in upper.children if e.id == n) for n in ("p_head", "p_low"))
    assert all(head.prop("rotation", t) == low.prop("rotation", t) for t in (0, 0.7, 1.6))
    drawn = [e.id for e in p.element(2).iter()]
    assert drawn.index("p_ear0") < drawn.index("p_ear2") < drawn.index("p_skull") < drawn.index("p_hairt") < drawn.index("p_hairf") < drawn.index("p_lock0")
    show = lambda pose: [e.prop("opacity", 1) for e in Irasuto("p", hair="sidelocks").pose(pose).element(2).iter() if e.id in ("p_lock0_low", "p_lock2_low")]
    assert show("rest") == show("think") == [1, 1] and show("cheer") == show("cheeks") == [0, 0] and show("phone") == [1, 0]
    assert p.vivid and not Irasuto("q", hair_color="#6d4a2c").vivid


def test_a_new_cut_does_not_change_who_was_drawn_before():
    assert {Irasuto(f"n{k}").hair for k in range(300)} <= {"short", "neat", "spiky", "boyish", "bob", "long", "hime", "ponytail", "twintails", "bun", "wolf", "curly", "quiff", "buzz", "bald"}


def _ids(p):
    return [e.id for e in p.element(2).iter()]


@pytest.mark.parametrize("i", range(len(BACKS)))
def test_fringe_back_dome_and_locks_combine(i):
    pick = lambda options: options[i % len(options)]
    p = Irasuto("p", hair="bob", fringe=pick(FRINGES), back=BACKS[i], dome=pick(DOMES), locks=pick(LOCKS))
    ok(p.pose("phone").element(2))
    assert (p.fringe, p.back, p.dome, p.locks) == (pick(FRINGES), BACKS[i], pick(DOMES), pick(LOCKS))


@pytest.mark.parametrize("hair", HAIRS)
@pytest.mark.parametrize("turn", [0, 0.7])
def test_the_ears_are_behind_the_head_and_the_blush_under_the_hair(hair, turn):
    """The user: over the head they are circles that cover the red of the cheeks."""
    ids = _ids(Irasuto("p", hair=hair, turn=turn).feel("scared"))
    ears = [ids.index(e) for e in ("p_ear0", "p_ear2") if e in ids]             # from three quarters the far one is not seen
    assert len(ears) == (1 if turn else 2) and max(ears) < ids.index("p_skull") < ids.index("p_cheeks") < ids.index("p_face")
    if "p_hairf" in ids:
        assert ids.index("p_cheeks") < ids.index("p_hairf") < ids.index("p_face")


@pytest.mark.parametrize("grip", GRIPS)
def test_a_hand_holds_a_thing_between_its_palm_and_its_fingers(grip):
    both = grip in PAIRS
    p = Irasuto("p").hold(props.cup("c", 60), grip, at=0.5, until=1.5, hand="both" if both else "left")
    figure = p.element(2)
    ok(figure)
    ids = [e.id for e in figure.iter()]
    assert "c" in ids and "p_arm0" in ids

    def seen(t, e=figure, id="c"):
        """The opacity of the thing, with that of everything it is in."""
        if e.id == id:
            return e.prop("opacity", t)
        return next((e.prop("opacity", t) * v for k in getattr(e, "children", ()) if (v := seen(t, k, id)) is not None), None)

    assert (seen(0.2), seen(1.0), seen(1.9)) == (0, 1, 0)
    with pytest.raises(ValueError, match="both"):
        Irasuto("p").hold(props.cup("c", 60), grip, hand="right" if both else "both")


def test_two_hands_can_hold_two_things_and_a_wrong_grip_is_named():
    p = Irasuto("p").hold(props.phone("a", 56), "card").hold(props.cup("b", 60), "wrap", hand="left")
    assert {"a", "b"} <= set(_ids(p))
    with pytest.raises(ValueError, match="wrap"):
        Irasuto("p").hold(props.cup("c", 60), "glue")


def test_a_white_sleeve_has_its_contour_behind_the_body_and_no_rings():
    """The grey rim used to be drawn piece by piece, and a circle was seen on every bent elbow."""
    coat = next(e for e in Irasuto("p", top="coat", top_color="#ffffff").pose("think").element(2).iter() if e.id == "p_upper")
    names = [e.id for e in coat.children]
    rims = [n for n in names if "w" in n.split("_")[-1] and "arm" in n]
    assert len(rims) == 2 and max(names.index(n) for n in rims) < names.index("p_chest")
    assert not [e.id for e in Irasuto("q", top="tee", top_color="#6fa8d6", skin="#dc9a5f").element(2).iter() if e.id in {n.replace("p_", "q_") for n in rims}]


def test_flames_burn_behind_the_head():
    ids = _ids(Irasuto("p", hair="long").feel("enraged"))
    assert ids.index("p_fx_flames") < ids.index("p_head") < ids.index("p_fx_anger")


@pytest.mark.parametrize("name", SAVED)
def test_a_saved_character_is_always_the_same(name):
    a, b = saved(name.title(), x=300), saved(name, "again", x=800, size=2, turn=0.5)
    assert a.traits == b.traits and (a.id, b.id) == (name, "again")
    ok(a.feel("sly").pose("think").element(2))
    with pytest.raises(ValueError, match=name):
        saved("nobody")


HOLDABLE = {"cup": 90, "phone": 58, "coin": 54, "trophy": 80, "magnifier": 100, "flag": 140, "mic": 46, "bag": 120, "pen": 118, "bill": 90, "parcel": 150, "book": 140, "sheet": 110, "gamepad": 130, "folder": 130}


@pytest.mark.parametrize("name", HOLDABLE)
def test_a_thing_knows_how_it_is_taken(name):
    """An agent writes hold(cup("c")) and it is right: no grip, point or place to guess."""
    p = Irasuto("p").hold(getattr(props, name)("thing", HOLDABLE[name]))
    assert "thing" in _ids(p) and p.holds[0]["grip"] == getattr(props, name)("x", 50).held["grip"]
    for arm in p.timeline()[-1][1]:                                              # the elbow is never in front of the chest
        assert arm[0] >= 8


@pytest.mark.parametrize("grip", GRIPS)
def test_a_hand_that_holds_is_as_small_as_a_fist(grip):
    p = Irasuto("p")
    for s in (-1, 1):
        for back_front in p._fingers("h", grip, s):
            for e in back_front:
                x0, y0, x1, y1 = e._local_box()
                assert x1 - x0 < 74 and y1 - y0 < (84 if grip == "card" else 62)


def test_the_thumb_is_on_the_inner_side_of_a_palm_that_looks_at_us():
    """It was on the outer side: the hand of the other arm."""
    for s in (-1, 1):
        thumb = next(e for e in Irasuto("p")._fingers("h", "card", s)[1] if e.id == "h_f0")
        x0, _, x1, _ = thumb._local_box()
        assert (x0 + x1) / 2 * -s > 0


@pytest.mark.parametrize("grip", GRIPS)
def test_what_holds_is_the_ball_of_the_sign_of_peace_and_a_short_finger(grip):
    """The user: hands with their four fingers drawn fell out of the style. As many as the gesture needs, and no thicker than those of that sign."""
    def measures(shapes):
        boxes = [e._local_box() for e in shapes]
        return sorted(((b[2] - b[0], b[3] - b[1]) for b in boxes), key=lambda b: b[0] * b[1])

    p = Irasuto("p")
    ball = measures(p._hand("h", "peace", 1, False))[-1]
    behind, front = p._fingers("h", grip, 1)
    *fingers, palm = measures([*behind, *(e for e in front if e.id.startswith("h_f"))])
    assert 0.85 * ball[0] < palm[0] <= ball[0] and 0.85 * ball[1] < palm[1] <= ball[1]
    assert sum(max(f) > 20 for f in fingers) <= (2 if grip == "tray" else 1) and all(min(f) < 36 and max(f) < 50 for f in fingers)


@pytest.mark.parametrize("place", PLACES)
@pytest.mark.parametrize("grip", [g for g in GRIPS if g not in PAIRS])
def test_the_elbow_is_never_over_the_shoulder(grip, place):
    """A phone at the chest was held with the elbow up in the air."""
    assert Irasuto("p").hold(props.phone("a", 58), grip, to=place).holds[0]["arm"][0] <= 70


@pytest.mark.parametrize("build", [0.8, 1.0, 1.5])
def test_both_hands_reach_a_thing_whatever_the_body_measures(build):
    """The hands of a wide body stayed at the sides of a gamepad, in the air."""
    p = Irasuto("p", build=build).hold(props.gamepad("g", 130))
    up, fore, _, long, far = p.holds[0]["arm"]
    hand = 50 * build + 72 * long * math.sin(math.radians(up)) + (60 * far + 28) * math.sin(math.radians(fore))
    x0, _, x1, _ = p.holds[0]["box"]
    assert abs(hand - 0.47 * (x1 - x0)) < 3


def test_a_box_is_between_the_arms_and_the_fingers():
    ids = _ids(Irasuto("p").hold(props.parcel("box", 150)))
    assert ids.index("p_arm1") < ids.index("box") < ids.index("p_armf1")


def test_what_the_other_hand_takes_is_mirrored():
    right, left = Irasuto("p").hold(props.cup("c", 90)), Irasuto("p").hold(props.cup("c", 90), hand="left")
    assert right.timeline()[-1][1][1] == left.timeline()[-1][1][0]
    flip = lambda p: next(e for e in p.element(1).iter() if e.id == "p_thing0_m").scale_x
    assert (flip(right), flip(left)) == (1, -1)
    assert not Irasuto("p").hold(props.phone("c", 58), hand="left").holds[0]["flip"]       # what is on a screen has to be read


def test_a_hand_goes_down_for_a_thing_and_opens_when_it_has_left():
    p = Irasuto("p").hold(props.phone("tel", 58), at=1, until=3)
    fore = [g[1][1] for _, g in p.timeline()][1:]
    assert abs(fore[0]) < 20 < abs(fore[1]) and p.timeline()[-1][1][1][2] == "relaxed"
    with pytest.raises(ValueError, match="mouth"):
        Irasuto("p").hold(props.cup("c", 60), to="nose")


def test_held_and_the_pose_hold_are_the_same_as_hold():
    p = Irasuto("p", held=props.sheet("s", 110)).pose("hold").pose("wave", at=2)
    assert p.holds[0]["grip"] == "sheet" and p.holds[0]["until"] == 2 and "s" in _ids(p)


def test_only_anger_burns():
    assert [n for n, f in FEELINGS3.items() if "flames" in f.get("fx", ())] == ["enraged"] and "murk" not in EFFECTS3


def test_one_thing_after_another_and_each_hand_on_its_own():
    """To let go of the first took the arms down in the middle of the second."""
    p = Irasuto("p").hold(props.cup("a", 90), until=1).hold(props.book("b", 140, open=True), at=1, until=2).pose("guts", at=2)
    arms = lambda t: [g for k, g in p.timeline() if k <= t][-1]
    assert [a[2] for a in arms(1.9)] == ["sheet", "sheet"] and arms(3) == GESTURES3["guts"]
    ok(p.element(3))
    q = Irasuto("q").hold(props.cup("c", 90), hand="left").hold(props.phone("d", 58), at=1, until=2)
    assert all(g[0][2] == "handle" for _, g in q.timeline())                  # the left one does not let go


@pytest.mark.parametrize("top", TOPS3)
@pytest.mark.parametrize("figure", ("classic", "heavy", "bony", "kid"))
def test_no_sleeve_nor_cuff_covers_the_hand(top, figure):
    """The user: the sleeve was always over the hands, which seemed cut by it. The clothes end where the hand begins."""
    if top in ("tee", "polo", "dress", "scrubs", "tank", "none"):                        # the forearm is bare
        return
    p = Irasuto("p", top=top, figure=figure)
    p.element(1)
    for pose in ("rest", "guts", "cover_mouth"):
        fore = next(e for e in p._arm3(1, [(0.0, tuple((*a, 1.0, 1.0)[:5] for a in GESTURES3[pose]))]).iter() if e.id.endswith("_fore"))
        palm = next(e for e in fore.children if e.id.endswith("_hand"))
        clothes = [e for e in fore.children if e.id.endswith(("_cuff", "_f"))]
        ends = [e.prop("y", 0) + bounds(e.d)[3] * e.prop("scale_y", 0) for e in clothes]
        assert clothes and max(ends) <= palm.prop("y", 0) - 2                  # the hand is drawn from its wrist, at 0, downwards
        wrist = next(e for e in fore.children if e.id.endswith("_w"))
        assert wrist.prop("y", 0) + bounds(wrist.d)[1] < max(ends) - 2 and wrist.prop("y", 0) + bounds(wrist.d)[3] > palm.prop("y", 0)      # and there is no hole between both
        assert bounds(wrist.d)[2] < bounds(clothes[-1].d)[2]


@pytest.mark.parametrize("name", [n for n in ROLES if n != "baby"])
def test_the_far_hand_in_three_quarters_is_never_cut_by_the_clothes(name):
    p = saved(name, "p")
    p._view, p.turn = "quarter", 0.7
    up, fore = p._clear(p.rest)[:2]
    a, b = math.radians(up), math.radians(fore)
    x, y = irasuto_views.born(p, 1) + 72 * math.sin(a) + 80 * math.sin(b), -166 + 72 * math.cos(a) + 80 * math.cos(b)
    dx, dy = p.lift
    d = p._trunk()[0]
    edge = [px - dx for sub in flatten(bent_path(d, p._leans) if dy else d) for px, py in sub if px > 0 and y - 22 < py - dy < y + 24]
    assert not edge or x - 25 >= max(edge) or x + 25 <= min(edge)


def test_the_nose_points_to_where_the_face_looks():
    """It was the wrong way round: the point went back and the wing ahead."""
    def nose(facing):
        g = Irasuto("p", nose="long", facing=facing).element(1)
        return next(e for e in g.iter() if e.id.endswith("_nose")).children[0].d

    points = [q for sub in flatten(nose("right")) for q in sub]
    tip = max(points, key=lambda q: q[0])
    assert tip[0] > points[0][0] + 6 > points[-1][0] and tip[1] > points[0][1] + 10
    assert nose("left") == nose("right")                                      # the same drawing, in a mirror
    x0, _, x1, _ = bounds(nose("front"))
    assert abs(x0 + x1) < 0.1                                                  # from the front, not crooked


def test_the_nose_is_under_the_glasses():
    ids = [e.id for e in Irasuto("p", nose="long", extras=("glasses",)).element(1).iter()]
    at = lambda end: next(n for n, e in enumerate(ids) if e.endswith(end))
    assert at("_nose") < at("_gl0")
