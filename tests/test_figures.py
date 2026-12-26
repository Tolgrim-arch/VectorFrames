"""The bodies, heads, features and roles of vector-irasutoya: nobody shares a head or a body, and hands still reach."""

import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from vectorframes import irasuto_props as props
from vectorframes.anchor import not_looking, spot
from vectorframes.irasuto import BOTTOMS3, FEELINGS3, FORE, GESTURES3, HAIRS, HAND, SHOULDER, TOPS3, UPPER, Irasuto, _shoulder
from vectorframes.irasuto_acting import ACTS, MOODS, STILL, apex
from vectorframes.irasuto_cast import ALIASES, ROLES, SAVED, role, saved
from vectorframes.irasuto_figures import AGES, BROWS, EYES, FACES, FIGURES, FOR_KIDS, MARKS, NOSES, SOME
from vectorframes.irasuto_pets import Pet
from vectorframes.places import Place
from vectorframes.svgfile import illustration, svg_text

ROOT = Path(__file__).parents[1]
GROWN = [f for f in FIGURES if f not in FOR_KIDS]


def ok(*els, seconds=2.0):
    comp = illustration(*els, duration=seconds)
    comp.scenes[0].check_ids()
    for t in (0.0, seconds * 0.6):
        text = svg_text(comp, t)
        ET.fromstring(text)
        assert not re.search(r"\bnan\b", text)


@pytest.mark.parametrize("i", range(max(len(HAIRS), len(GROWN) * 3)))
def test_every_piece_is_drawn_with_the_others(i):
    pick = lambda options, step=1: list(options)[i * step % len(options)]
    p = Irasuto("p", figure=pick(GROWN), face=pick(FACES), eyes=pick(EYES), brows=pick(BROWS), nose=pick(NOSES), marks=(pick(MARKS), pick(MARKS, 2)) if i % 2 else (pick(MARKS),), hair=pick(HAIRS), top=pick(TOPS3), bottom=pick(BOTTOMS3), turn=(i % 3 - 1) * 0.6)
    ok(p.feel("happy").feel("enraged", at=0.8).pose("cheeks", at=0.3).element(2))


@pytest.mark.parametrize("age", list(AGES))
def test_every_age_walks_and_holds(age):
    ok(Irasuto("a", age=age).walk(900).element(2), Irasuto("b", age=age, x=200).hold(props.cup("c", 80), to="mouth").element(2), Irasuto("d", age=age, x=800).sit(at=0.5).element(2))


@pytest.mark.parametrize("name", list(ROLES))
def test_a_role_is_drawn_and_answers_to_its_names(name):
    ok(saved(name).element(2))
    assert {role(a) for a in ALIASES[name]} == {role(name.upper())} == {name}
    assert f"`{name}`" in (ROOT / ".claude/skills/vf-characters/SKILL.md").read_text(encoding="utf-8")


def test_names_work_with_accents_and_a_wrong_one_lists_the_real_ones():
    assert role("Bebé") == "baby" and role("NIÑA") == "girl" and role("mamá") == "mother" and role("Makima") == "makima"
    names = [a for others in ALIASES.values() for a in others]
    assert len(names) == len(set(names)) and not set(names) & {*ROLES, *SAVED} and set(ALIASES) == set(ROLES)
    with pytest.raises(ValueError, match="boss"):
        saved("dragon")


def test_the_boss_is_fat_bald_and_cross():
    boss, plain = saved("jefe"), Irasuto("p", woman=False)
    assert boss.hair == "bald" and boss.mood == "cross" and boss.broad > 1.8 > plain.broad
    assert saved("jefe", id="rival", hair="combover").hair == "combover"


@pytest.mark.parametrize("age", ["baby", "toddler", "child"])
def test_a_minor_has_the_body_of_their_age_and_is_dressed(age):
    for figure in GROWN:
        if figure != "classic":
            with pytest.raises(ValueError):
                Irasuto("k", age=age, figure=figure)
    assert Irasuto("k", age=age, top="none").top != "none"


@pytest.mark.parametrize("figure", GROWN)
@pytest.mark.parametrize("at", [(40, -90), (20, -120), (60, -60)])
def test_a_hand_reaches_its_point_in_every_body(figure, at):
    p = Irasuto("p", figure=figure)
    up, fore, _, k, q, *_ = p.reach(*at)
    a, b = math.radians(up), math.radians(fore)
    x = _shoulder(up) * p.broad + UPPER * k * math.sin(a) + (FORE * q + HAND) * math.sin(b)
    y = SHOULDER[1] + UPPER * k * math.cos(a) + (FORE * q + HAND) * math.cos(b)
    assert math.hypot(x - at[0], y - at[1]) < 16


def test_who_is_not_described_is_not_a_copy():
    crowd = [Irasuto(f"n{i}", vary=True, hair="bob", top="tee") for i in range(24)]
    assert len({(p.face_name, p.figure_name, p.eyes) for p in crowd}) > 12
    assert Irasuto("ana", vary=True).traits == Irasuto("ana", vary=True).traits
    assert Irasuto("ana", vary=True, face="square").face_name == "square"
    for kind in SOME.values():
        assert set(kind.get("face", ())) <= set(FACES) and set(kind.get("figure", ())) <= set(GROWN) and set(kind["eyes"]) <= set(EYES)


def test_without_a_word_an_adult_is_the_classic_one():
    p = Irasuto("ana", hair="bob")
    assert (p.face_name, p.figure_name, p.eyes, p.brows, p.nose, p.marks, p.stoop) == ("classic", "classic", "dot", "thin", "dot", (), 0.0)


def test_an_elder_is_bent_and_smaller_and_a_baby_smaller_still():
    sizes = [Irasuto("p", age=a, x=0, y=0).height for a in ("baby", "toddler", "child", "adult")]
    assert sizes == sorted(sizes) and sizes[0] < 0.65 * sizes[-1]
    old = Irasuto("p", age="elder")
    assert old.stoop > 0.3 and abs(old.turn) > 0.3 and "wrinkles" in old.marks


def test_who_sits_on_the_floor_does_not_walk():
    ok(Irasuto("b", age="baby", on_floor=True).element(2))
    with pytest.raises(ValueError, match="floor"):
        Irasuto("b", age="baby", on_floor=True).walk(900).element(2)


def test_a_cane_stands_on_the_floor():
    for who in ("abuelo", "abuela", "jefe"):
        p = saved(who, x=0, y=0, size=1).hold(props.cane("c"))
        assert p.holds[0]["to"][1] + 158 == pytest.approx(p.leg_px - p.lift[1], abs=10)


def test_a_place_in_3d_keeps_each_one_at_their_size():
    place = Place("noon")
    for who in (Irasuto("man", hair="neat"), Irasuto("kid", age="child", hair="neat"), Irasuto("tiny", age="baby", size=1.5)):
        place.stand(who, 0, 5)
    man, kid, tiny = (f.tall for f in place.figures)
    assert man == 1.6 and 0.6 < kid / man < 0.85 and tiny < kid


def test_a_beard_is_over_the_blush():
    ids = [e.id for e in Irasuto("p", extras=("beard",)).element(1).iter()]
    assert ids.index("p_cheeks") < ids.index("p_beard") < ids.index("p_face")


@pytest.mark.parametrize("name", EYES)
def test_an_eye_at_rest_has_no_white_glint(name):
    """The user: a glint is out of the style, unless the expression is of shining eyes."""
    white = lambda p: [e.id for e in p.element(1).iter() if re.search(r"_face_e\d", e.id) and getattr(e, "fill", None) == "#ffffff"]
    who = lambda: Irasuto("p", eyes=name, eye_color="#2f8f7a", age="child" if name == "tall" else "adult")
    assert not white(who()) and white(who().feel("dazzled"))


def test_shorts_on_thick_legs_are_not_a_skirt():
    assert "strongman_crotch" in [e.id for e in saved("musculoso").element(1).iter()]


# ----------------------------------------------------------------------------- the whole body in the poses, and the sides from which a person is seen
SIDES = ("right", "left", "profile_right", "profile_left", "back")


def _where(e, t, id):
    return spot(e, id, 0, 0)(t)


def test_every_pose_and_every_body_has_its_act():
    assert set(ACTS) == set(GESTURES3)
    assert set(MOODS) <= set(FEELINGS3)
    still = [n for n, a in ACTS.items() if a == STILL]
    assert set(still) <= {"rest", "hold"}, "a pose in which only the arms move"


def test_who_celebrates_jumps_who_is_shy_shrinks_and_who_points_leans():
    head = lambda pose, **k: [_where(Irasuto("p", y=1000, **k).pose(pose, at=1).element(4), 1 + apex(pose), "p_head_in")[n] for n in (0, 1)]
    x, y = head("rest")
    assert head("cheer")[1] < y - 60 and head("banzai")[1] < y - 60
    assert head("shy")[1] > y + 20 and head("sulk")[1] > y + 60
    assert head("point")[0] > x + 40
    assert abs(head("cheer", acting=0)[1] - y) < 8, "acting=0: only the arms"


@pytest.mark.parametrize("name", ROLES)
@pytest.mark.parametrize("side", SIDES)
def test_everybody_can_be_seen_from_every_side(name, side):
    e = saved(name, "p", facing=side).feel("surprised").pose("point", at=0.5).element(3)
    comp = illustration(e, width=1080, height=1920, duration=3)
    comp.scenes[0].check_ids()
    assert "nan" not in svg_text(comp, 1.0).lower()
    ids = [k.id for k in e.iter()]
    face = next(k for k in e.iter() if k.id == "p_face")
    assert bool(face.children) == (side != "back"), "nobody has eyes in the nape"
    if side != "back":
        assert ids.index("p_ear0") < ids.index("p_skull"), "the ear is behind the face"
    if side.startswith("profile"):
        assert "p_face_e1" not in ids and "p_ear2" not in ids


@pytest.mark.parametrize("hair", HAIRS)
@pytest.mark.parametrize("side", ("right", "profile_left", "back"))
def test_every_cut_is_drawn_from_every_side(hair, side):
    svg_text(illustration(Irasuto("p", hair=hair, facing=side, extras=("glasses", "cap", "backpack")).element(2), width=1080, height=1920, duration=2), 1.0)


def test_two_people_look_at_each_other_and_turn_to_us():
    a, b = Irasuto("a", x=200, y=1000), Irasuto("b", x=800, y=1000)
    a.facing(b, profile=True)
    b.facing(a).facing("front", at=1)
    assert a.views == [(0.0, "profile_right")] and b.views == [(0.0, "left"), (1, "front")]
    turning = b.element(3)
    ids = [e.id for e in turning.iter()]
    assert len(ids) == len(set(ids)) and "b_v1_head" in ids
    seen = lambda id, t: next(e.prop("opacity", t) for e in turning.iter() if e.id == id)
    assert [seen("b_side", 0.5), seen("b_v1_side", 0.5), seen("b_side", 1.5), seen("b_v1_side", 1.5)] == [1, 0, 0, 1]
    assert b.anchor("mouth", 0.5)[0] < 790 and abs(b.anchor("mouth", 2.0)[0] - 800) < 12, "a point of the body follows the turn"


def test_what_is_held_is_read_in_a_mirror_and_each_view_has_its_own():
    p = Irasuto("p", facing="left").hold(props.sheet("s", 100)).facing("right", at=1)
    e = p.element(3)
    ids = [k.id for k in e.iter()]
    assert "s" in ids and "s_v1" in ids and len(ids) == len(set(ids))
    flips = [k.scale_x for k in e.iter() if k.id in ("p_side", "p_thing0_m", "p_v1_thing0_m")]
    assert flips == [-1, -1, 1]
    assert (p.id, p._view) == ("p", "front"), "the drawing leaves them as they were"


def test_who_sits_has_the_knees_where_they_look():
    assert Irasuto("p", facing="profile_left").sit().moves[0].side == -1
    with pytest.raises(ValueError, match="view"):
        Irasuto("p").facing("up")


@pytest.mark.parametrize(("said", "view"), [("de espaldas", "back"), ("Perfil", "profile_right"), ("perfil izquierdo", "profile_left"), ("tres cuartos a la izquierda", "left"), ("3/4", "right"), ("side", "profile_right"), ("a la cámara", "front"), ("izquierda", "left"), (1, "right"), (-1, "left"), (0, "front"), (900, "right"), ((10, 40), "left")])
def test_a_side_can_be_said_as_people_say_it(said, view):
    assert Irasuto("p", x=500, facing=said).views == [(0.0, view)] == Irasuto("p", x=500).facing(said).views


def test_wrong_sides_say_what_there_is():
    p = Irasuto("p")
    for wrong in ("up", "", "left right", "facing"):
        with pytest.raises(ValueError, match="profile_left"):
            p.facing(wrong)
    with pytest.raises(ValueError, match="themselves"):
        p.facing(p)
    with pytest.raises(TypeError, match="somebody"):
        p.facing(object())


def test_who_talks_to_somebody_turns_to_them_and_is_looked_at():
    a, b = Irasuto("a", x=200), Irasuto("b", x=800)
    a.talk(1, 2, to=b)
    b.talk(2, 3, to=a)
    assert a._sides() == [(0.0, "right")] and b._sides() == [(0.0, "left")]
    c = Irasuto("c", x=500).facing("front").talk(2, 3, to=b)
    assert c._sides() == [(0.0, "front"), (2, "right")]
    d, e = Irasuto("d", x=200), Irasuto("e", x=800)
    d.facing(e, 1, profile=True, until=3, mutual=True)
    assert d._sides() == [(0.0, "front"), (1, "profile_right"), (3, "front")] and e._sides()[1] == (1, "profile_left")


def test_they_follow_who_walks_past_also_if_the_walk_is_said_later():
    a, b = Irasuto("a", x=500), Irasuto("b", x=200)
    a.facing(b)
    b.walk(900, at=1)
    assert [v for _, v in a._sides()] == ["left", "right"] and 1.5 < a._sides()[1][0] < 4
    dog = Pet("d", x=100).walk(800, at=1)
    assert [v for _, v in Irasuto("c", x=500, facing=dog)._sides()] == ["left", "right"]
    assert Pet("e", x=900, facing=a).turns[-1][1] == -1
    walker = Irasuto("w", x=300).facing("front").walk(900, at=1)
    assert walker._sides() == [(0.0, "front"), (1, "right")], "nobody walks to a side looking at us"


def test_two_who_talk_to_the_camera_are_a_warning():
    def film(**k):
        a, b = Irasuto("a", x=300, y=1500), Irasuto("b", x=780, y=1500)
        a.talk(0.5, 1, **({"to": b} if k else {}))
        b.talk(1, 2)
        return not_looking(illustration(a, b, width=1080, height=1920, duration=3))

    assert len(film()) == 1 and "to=b" in film()[0]
    assert film(to=True) == []
