"""Faces and bodies by pieces, and the warning against two people with the same face."""

from dataclasses import fields

import pytest

from vectorframes import Group, Rect
from vectorframes.character import FEELINGS, Character
from vectorframes.drawing import bounds
from vectorframes.faces import BODIES, BROWS, EYES, IRISES, LASHES, MOUTH_STYLES, MOUTHS, NOSES, SKULLS, Body, Face, check_people
from vectorframes.painted import BOTTOMS, TOPS2, Painted
from vectorframes.svgfile import illustration, svg_text

PIECES = {"eyes": EYES, "iris_style": IRISES, "lashes": LASHES, "brows": BROWS, "nose": NOSES, "mouth": MOUTH_STYLES, "skull": SKULLS}


def ok(*els):
    comp = illustration(*els, duration=2)
    comp.scenes[0].check_ids()
    for t in (0.0, 0.9, 1.6):
        assert "nan" not in svg_text(comp, t)
    return svg_text(comp, 0.0)


@pytest.mark.parametrize("style", [Character, Painted])
@pytest.mark.parametrize("i", range(max(map(len, PIECES.values()))))
def test_every_piece_is_drawn_and_acts(style, i):
    face = Face(**{k: list(v)[i % len(v)] for k, v in PIECES.items()}, liner=i % 3, lid="#8a5a86" if i % 2 else "none")
    p = style("p", face=face, body=list(BODIES)[i % len(BODIES)], turn=(i % 3 - 1) * 0.6)
    ok(p.feel(list(FEELINGS)[i]).feel("laugh", at=0.8).feel("sad", at=1.4).gaze(1, 0.5, at=0.4).talk(0.2, 0.6).element(2))


@pytest.mark.parametrize("m", [m for m, v in MOUTH_STYLES.items() if v["lips"]])
def test_lips_are_painted_in_every_expression(m):
    for kind in MOUTHS:
        assert "#c01a4e" in ok(Painted("p", face=Face(mouth=m, lips="#c01a4e")).feel("neutral", mouth=kind).element(2)), kind


@pytest.mark.parametrize("name", ["iris", "iris_ring", "pupil", "white", "lash_color", "lid", "brow_color", "nose_color", "lips"])
def test_each_colour_reaches_the_drawing(name):
    assert name in {f.name for f in fields(Face)}
    assert "#12ab9f" in ok(Painted("p", face={"eyes": "cat", "iris_style": "ring", "lashes": "both", "nose": "button", "mouth": "full", name: "#12ab9f"}).element(2))


def test_the_bodies_differ_in_their_outline_under_every_garment():
    def width(body, top):
        torso = next(e for e in Painted("p", body=body, top=top).element(1).iter() if e.id == "p_torso_f")
        b = bounds(torso.d)
        return b[2] - b[0]

    for top in TOPS2:
        assert width("man_slim", top) < width("man_average", top) < width("man_big", top)
        assert width("woman_slim", top) < width("woman_curvy", top) < width("woman_big", top)
    for top in TOPS2:
        for bottom in BOTTOMS:
            ok(*[Painted(n.replace("_", ""), body=n, top=top, bottom=bottom).element(2) for n in BODIES])


def test_what_is_not_said_comes_from_the_id():
    a, b = Painted("ana", body="woman"), Painted("ana", body="woman")
    assert a.traits == b.traits and a.body_name.startswith("woman_")
    assert len({tuple(Painted(n, body="man").traits.values()) for n in ("leo", "ivan", "teo", "hugo", "omar", "gil")}) == 6
    fixed = Painted("ana", body="woman", face=Face(nose="wide")).traits                        # one piece does not move the others
    assert {k for k in fixed if fixed[k] != a.traits[k]} <= {"nose"}
    assert Painted("x", extras=("beard",)).body_name.startswith("man_") and Character("x", top="dress").body_name.startswith("woman_")
    assert Painted("x", body=Body(60, 50, 40, 40)).body_name == "own"


def test_wrong_pieces_are_explained():
    for call, word in ((lambda: Face(eyes="laser"), "almond"), (lambda: Painted("p", body="giant"), "man_big"), (lambda: Painted("p", face={"nose": "red"}), "button")):
        with pytest.raises(ValueError, match=word):
            call()


def test_people_who_look_alike_are_reported():
    same = Face(eyes="cat", brows="thin", nose="line", mouth="full", skull="round")
    twins = [Painted(n, body="woman_slim", face=same, hair="bob").element(1) for n in ("a", "b")]
    assert "'a' and 'b'" in check_people([Group("g", children=twins)])[0]
    other = Painted("b", body="man_big", face=Face(eyes="dot", brows="bushy", nose="wide", mouth="line", skull="wide"), hair="none").element(1)
    assert check_people([twins[0], other, Rect("r")]) == []
    assert "not the same person" in check_people([twins[1]], [other])[0]
