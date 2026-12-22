"""The style vector-irasutoya: every piece draws, moves and keeps its rules."""

import re
import xml.etree.ElementTree as ET

import pytest

from vectorframes import irasuto_props as props
from vectorframes.faces import alike
from vectorframes.finish import Finish
from vectorframes.irasuto import AGES, BOTTOMS3, EXTRA3, FEELINGS3, FRINGES, GESTURES3, HAIRS, KINDS, TOPS3, Irasuto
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


def test_wrong_names_say_the_right_ones():
    for wrong in ({"hair": "mullet"}, {"kind": "dragon"}, {"extras": ("monocle",)}):
        with pytest.raises(ValueError):
            Irasuto("p", **wrong)
    with pytest.raises(ValueError):
        Irasuto("p").feel("bored to death")


def test_felt_does_not_move_the_edge():
    assert "feDisplacementMap" not in Finish("felt").svg("f", 0)
    assert "feDisplacementMap" in Finish("gouache").svg("f", 0)
