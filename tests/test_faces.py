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
    for t in (0.0, 1.6):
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


def _of(p, end, seconds=3):
    return next(e for e in p.element(seconds).iter() if e.id.endswith(end))


def test_the_eyelid_has_no_line_and_the_eye_keeps_its_contour():
    for eyes, end in (("round", "line"), ("cat", "line"), ("almond", "line"), ("ringed", "ring")):
        p = Painted("p", face=Face(eyes=eyes, liner=2)).feel("neutral").feel("tired", at=1)
        assert [_of(p, f"_e0_{end}").prop("opacity", t) for t in (0.2, 1.6)] == [1, 1], eyes
        assert [type(e) for e in _of(p, "_e0_lid").children] == [Rect], eyes


def test_only_women_have_painted_lips():
    for m in (m for m, v in MOUTH_STYLES.items() if v["lips"]):
        man = Painted("p", body="man", face=Face(mouth=m, lips="#c01a4e"))
        assert not MOUTH_STYLES[man.face.mouth]["lips"]
        assert "#c01a4e" not in ok(man.feel("laugh").element(2))
        for n in range(6):
            assert Painted(f"p{n}", face={"mouth": m}).body_name.startswith("woman")          # nobody said the body: the lips do


def test_lashes_are_drawn_before_the_eye():
    for eyes in EYES:
        order = [e.id for e in _of(Painted("p", face=Face(eyes=eyes, lashes="both")), "_e1_eye").iter()]
        body = next(n for n, i in enumerate(order) if i.endswith(("_ball", "_dot")))
        assert all(n < body for n, i in enumerate(order) if "_e1_k" in i or "_e1_j" in i), eyes


def test_open_lips_end_thin():
    from vectorframes.faces import mouth

    for kind in ("laugh", "snarl", "a", "wail"):
        up, opening = (next(e for e in mouth("m", kind, 20, "#000000", "#000000", 5, 1.0).iter() if e.id == i) for i in ("m_up", "m_op"))
        a, b = bounds(up.d), bounds(opening.clip.d)
        assert b[1] - a[1] > 2 * (a[2] - b[2]), kind          # fuller in the middle than at the corner


@pytest.mark.parametrize("style", [Character, Painted])
def test_the_skin_changes_colour_and_comes_back(style):
    p = style("p", skin="#f0c0a0").feel("neutral").feel("furious", at=1).feel("neutral", at=2)
    ear = _of(p, "_ear0").fill
    assert ear.at(0.5) == ear.at(2.9) != ear.at(1.6)
    fx = _of(p, "_fx_steam")
    assert [fx.prop("opacity", t) for t in (0.5, 1.5, 2.5)] == [0, 1, 0]


def test_every_feeling_is_drawn_and_has_one_eye_at_a_time():
    for name in FEELINGS:
        p = Painted("p").feel("neutral").feel(name, at=1)
        ok(p.element(2))
        eye = _of(p, "_face_e1")
        assert sum(e.prop("opacity", 1.5) for e in eye.children) == 1, name


def _width(p, end, y0, y1):
    """Widest reach of a piece to the right between two heights."""
    from vectorframes.drawing import bounds as box

    return box(_of(p, end).d), [(a, b) for a, b in _points(_of(p, end).d) if y0 <= b <= y1]


def _points(d):
    import re

    n = [float(v) for v in re.findall(r"-?[\d.]+", d)]
    return list(zip(n[::2], n[1::2], strict=False))


def test_a_woman_is_told_by_her_outline():
    """Bust, waist and hips are in the silhouette of the clothes, not lines drawn on them; a big woman is much wider at the hips than at the waist."""
    for name in (n for n in BODIES if n.startswith("woman")):
        b = BODIES[name]
        assert b.curve > 0 and b.hip > 1.6 * b.waist and b.chest > 1.2 * b.waist
        torso = _width(Painted("p", body=name, top="dress"), "_torso_f", 0, 0)[0]
        assert torso[2] - torso[0] > 1.9 * b.hip
        reach = lambda lo, hi, name=name: max(x for x, _ in _width(Painted("p", body=name, top="dress"), "_torso_f", lo, hi)[1])
        assert reach(-112, -100) > reach(-66, -58) < reach(40, 60)
    assert BODIES["woman_big"].hip > 1.4 * BODIES["man_big"].hip


def test_a_short_sleeve_covers_the_arm_and_little_more():
    for name, b in BODIES.items():
        p = Painted("p", body=name, top="tee")
        (x0, _, x1, y1), (a0, a, a1, _) = bounds(_of(p, "_arm0_u_f").d), bounds(_of(p, "_arm0_sk").d)
        assert x0 + 1.5 < a0 and a1 < x1 - 1.5 and x1 - x0 < 28 * b.arm + 20 and y1 < 50, name
        assert 0 < a < y1, name          # no skin beside the shoulder of the sleeve


def test_the_bust_is_round():
    for name in (n for n in BODIES if n.startswith("woman")):
        side = Painted("p", body=name)._profile()
        top = max(side(y) for y in range(-140, -70))
        assert sum(side(y) > top - 0.35 * (top - side(-60)) for y in range(-140, -70)) > 35, name          # a wide curve, not a peak
