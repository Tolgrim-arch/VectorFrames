"""The style vector-irasutoya: every piece draws, moves and keeps its rules."""

import re
import xml.etree.ElementTree as ET

import pytest

from vectorframes import irasuto_props as props
from vectorframes.elements import Group
from vectorframes.faces import alike
from vectorframes.finish import Finish
from vectorframes.irasuto import AGES, BOTTOMS3, EXTRA3, FEELINGS3, FRINGES, GESTURES3, HAIRS, HANDS3, KINDS, TOPS3, Irasuto
from vectorframes.irasuto_birds import Bird
from vectorframes.irasuto_cast import SAVED, saved
from vectorframes.irasuto_pets import Pet
from vectorframes.painted import Painted
from vectorframes.svgfile import illustration, svg_text

THINGS = ("laptop", "monitor", "phone", "server", "gamepad", "console", "sheet", "folder", "parcel", "coin", "bill", "magnifier", "bulb", "trophy", "lock", "clock", "bug", "fire", "desk", "chair", "bench", "plant", "tree", "building", "cloud", "sun", "flower")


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


def test_people_share_the_face_and_differ_in_the_rest():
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


@pytest.mark.parametrize("name", ["dejected", "queasy", "smug", "stern", "awestruck", "exhausted"])
def test_new_faces_work_in_animals_too(name):
    ok(*[Irasuto(k, kind=k).feel("happy").feel(name, at=1).element(2) for k in KINDS], Pet("pet").feel(name).element(2), Bird("bird").feel(name).element(2))


def test_wrong_names_say_the_right_ones():
    for wrong in ({"hair": "mullet"}, {"kind": "dragon"}, {"extras": ("monocle",)}):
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
    assert drawn.index("p_hairt") < drawn.index("p_ear0") < drawn.index("p_ear2") < drawn.index("p_hairf") < drawn.index("p_lock0")
    show = lambda pose: [e.prop("opacity", 1) for e in Irasuto("p", hair="sidelocks").pose(pose).element(2).iter() if e.id in ("p_lock0_low", "p_lock2_low")]
    assert show("rest") == show("think") == [1, 1] and show("cheer") == show("cheeks") == [0, 0] and show("phone") == [1, 0]
    assert p.vivid and not Irasuto("q", hair_color="#6d4a2c").vivid


def test_a_new_cut_does_not_change_who_was_drawn_before():
    assert "sidelocks" not in {Irasuto(f"n{k}").hair for k in range(300)}


@pytest.mark.parametrize("name", SAVED)
def test_a_saved_character_is_always_the_same(name):
    a, b = saved(name.title(), x=300), saved(name, "again", x=800, size=2, turn=0.5)
    assert a.traits == b.traits and (a.id, b.id) == (name, "again")
    ok(a.feel("sly").pose("think").element(2))
    with pytest.raises(ValueError, match=name):
        saved("nobody")
