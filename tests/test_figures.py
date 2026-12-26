"""The bodies, heads, features and roles of vector-irasutoya: nobody shares a head or a body, and hands still reach."""

import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from vectorframes import irasuto_props as props
from vectorframes.irasuto import BOTTOMS3, FORE, HAIRS, HAND, SHOULDER, TOPS3, UPPER, Irasuto, _shoulder
from vectorframes.irasuto_cast import ALIASES, ROLES, SAVED, role, saved
from vectorframes.irasuto_figures import AGES, BROWS, EYES, FACES, FIGURES, FOR_KIDS, MARKS, NOSES, SOME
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
