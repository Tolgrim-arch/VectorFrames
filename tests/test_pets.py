"""Animals on four legs: every breed and movement draws, planted feet do not slide and mistakes are explained."""

import math
import re
import xml.etree.ElementTree as ET

import pytest

from vectorframes import irasuto_props as props
from vectorframes.irasuto_pets import ACTS, BODIES, BREEDS, EXTRA4, HOOFED, NOT_FOR, POSTURES, Pet
from vectorframes.svgfile import illustration, svg_text


def ok(*els, seconds=2.0):
    comp = illustration(*els, duration=seconds)
    comp.scenes[0].check_ids()
    frames = [svg_text(comp, seconds * k / 3) for k in range(4)]
    for text in frames:
        ET.fromstring(text)
        assert not re.search(r"\bnan\b", text)
    return frames


@pytest.mark.parametrize("n,breed", list(enumerate(BREEDS)))
def test_every_breed_posture_and_act_draws(n, breed):
    postures, acts = ([x for x in names if x not in NOT_FOR.get(BREEDS[breed]["kind"], ())] for names in (POSTURES, ACTS))
    p = Pet("p", breed, side=(-1) ** n, young=n % 3 == 0, extras=(EXTRA4[n % len(EXTRA4)],), carry=props.ball("b", 50) if n % 4 == 0 else None)
    getattr(p.feel(("happy", "scared", "angry", "asleep")[n % 4]).feel("curious", at=1), postures[n % len(postures)])()
    ok(getattr(p, acts[n % len(acts)])(0.2).element(2))


@pytest.mark.parametrize("breed", ["shiba", "dachshund", "tabby", "bunny", "red_fox", "holstein", "pig", "bay"])
@pytest.mark.parametrize("gait,speed", [("walk", None), ("trot", 380), ("run", 800), ("hop", None), ("stalk", 110)])
def test_a_planted_foot_does_not_slide(breed, gait, speed):
    p = Pet("p", breed, x=0)
    p.walk(1500, at=0, speed=speed, gait=gait).element(4)
    end = p.trips[0]["until"]
    slips, planted = [], 0
    for foot in ("bf", "bn", "ff", "fn"):
        for k in range(int(30 * (end - 0.8))):
            a, b = ((p.state(0.4 + t / 30), p.travel(0.4 + t / 30)) for t in (k, k + 0.5))
            down = [abs(s[f"{foot}py"] + p.b.paw * 0.52) < 0.05 and abs(s[f"{foot}pr"]) < 0.01 for s, _ in (a, b)]
            if all(down):
                planted += 1
                slips.append(abs(a[0][f"{foot}px"] + a[1] - b[0][f"{foot}px"] - b[1]))
    assert planted > 10 and max(slips) < 1.5


@pytest.mark.parametrize("breed", list(BREEDS))
def test_the_paws_are_on_the_floor_in_every_posture(breed):
    kind = BREEDS[breed]["kind"]
    for name in POSTURES:
        if name in NOT_FOR.get(kind, ()) or (kind, name) == ("horse", "beg"):  # a horse that rears has its hoofs in the air
            continue
        p = Pet("p", breed)
        getattr(p, name)()
        p.element(1)
        s = p.state(0.5)
        assert all(s[f"{f}{j}y"] < 1 for f in ("bf", "bn", "ff", "fn") for j in range(4)), name
        assert max(s["bnpy"], s["fnpy"]) <= 0 and s["bnpy"] > -p.b.paw


def test_it_goes_where_it_is_told_and_turns_round():
    p = Pet("p", "tabby", x=100, size=1.5)
    p.walk(700, at=0, until=2).jump(2.2, 900, up=200).look_back(4).walk(300, at=4.5, until=6)
    p.element(7)
    assert math.isclose(100 + p.travel(2.1), 700, abs_tol=0.5) and math.isclose(100 + p.travel(4), 900, abs_tol=0.5) and math.isclose(100 + p.travel(6.5), 300, abs_tol=0.5)
    assert math.isclose(p.height(4), 200, abs_tol=0.5)
    assert p.facing(1) == 1 and p.facing(5) == -1


def test_a_walk_leaves_the_posture_and_a_crouch_becomes_a_stalk():
    p = Pet("p", "shiba", x=0).bow().walk(600, at=1)
    assert p._posture(1.5) == "stand"
    q = Pet("q", "tabby", x=0).crouch().walk(300, at=1)
    assert q.trips[0]["gait"] == "stalk" and q._posture(1.5) == "crouch"
    assert Pet("r", "bunny", x=0).walk(500).trips[0]["gait"] == "hop"


def test_the_big_ones_do_only_what_they_do():
    assert set(NOT_FOR) == set(HOOFED)
    ok(Pet("p", "bay").rear().element(1), Pet("q", "jersey", x=900).graze().element(1), seconds=1)


def test_mistakes_are_explained():
    with pytest.raises(ValueError, match="breed"):
        Pet("p", "unicorn")
    with pytest.raises(ValueError, match="wings"):
        Pet("p", "shiba", wings=2)
    with pytest.raises(ValueError, match="a cow does not sit"):
        Pet("p", "holstein").sit()
    with pytest.raises(ValueError, match="already there"):
        Pet("p", x=500).walk(500)
    with pytest.raises(ValueError, match="before the movement"):
        Pet("p", x=0).walk(500, at=0, until=3).jump(1)


def test_a_species_is_a_breed_too_and_its_colours_can_change():
    assert {Pet("p", kind).kind for kind in BODIES} == set(BODIES)
    assert "#123456" in ok(Pet("p", "cat", coat="#123456").element(1), seconds=1)[0]


@pytest.mark.parametrize("name", ["ball", "yarn", "bone", "carrot", "bowl", "cup"])
def test_their_things_draw(name):
    ok(getattr(props, name)("a", x=300, y=600))


def test_a_belly_shares_the_edge_of_the_body():
    """It was a white panel in the middle of the flank, with a strip of the coat under it."""
    p = Pet("p", "shiba")
    parts = {e.id: e for e in p.element(1).iter()}
    bottom = lambda e: e.prop("y", 0.5) + e.ry if e.ry is not None else e.prop("y", 0.5) + e.rx
    for j in range(5):                                                         # the belly begins at the second point of the spine
        assert bottom(parts[f"p_belly{j}"]) == pytest.approx(bottom(parts[f"p_body{j + 1}"]), abs=2.5)


@pytest.mark.parametrize("breed", ["bay", "holstein"])
def test_a_hoofed_leg_folds_its_knee_ahead_and_stands_straight(breed):
    p = Pet("p", breed, x=0).walk(1500, run=True)
    p.element(3)
    assert max(p.state(k / 30)["fn1x"] - (p.state(k / 30)["fn0x"] + p.state(k / 30)["fn2x"]) / 2 for k in range(5, 40)) > 20
    still = Pet("q", breed)
    still.element(1)
    s = still.state(0.5)
    way = sum(math.dist((s[f"fn{a}x"], s[f"fn{a}y"]), (s[f"fn{a + 1}x"], s[f"fn{a + 1}y"])) for a in (0, 1))
    assert math.dist((s["fn0x"], s["fn0y"]), (s["fn2x"], s["fn2y"])) > 0.98 * way


def test_it_scratches_behind_the_ear_and_only_that_leg_passes_over_the_head():
    p = Pet("p", "retriever").sit().scratch(0.2, 1.8)
    ids = [e.id for e in p.element(2).iter()]
    assert "p_bn_part_up" in ids and "p_fn_part_up" not in ids
    s = p.state(1.0)
    assert s["bnpx"] < s["headx"] - 40 and abs(s["bnpy"] - s["heady"]) < 60


def test_the_marks_of_the_coat_take_the_colour_of_the_feeling():
    fills = lambda p: {e.id: e.fill for e in p.element(1).iter() if e.id.startswith("p_mk") and not getattr(e, "children", None)}
    calm, red = fills(Pet("p", "husky")), fills(Pet("p", "husky").feel("enraged"))
    assert calm and calm.keys() == red.keys() and all(calm[k] != red[k] for k in calm)
