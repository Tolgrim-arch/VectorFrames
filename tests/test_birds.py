"""Birds: every breed and movement draws, feet on the floor, flights that arrive, and mistakes that are explained."""

import math
import re
import xml.etree.ElementTree as ET

import pytest

from vectorframes import irasuto_props as props
from vectorframes.irasuto_birds import BIRDS, DEEDS, EXTRA2, FRAMES, WATER, Bird, _affine
from vectorframes.svgfile import illustration, svg_text


def ok(*els, seconds=2.0):
    comp = illustration(*els, duration=seconds)
    comp.scenes[0].check_ids()
    frames = [svg_text(comp, seconds * k / 3) for k in range(4)]
    for text in frames:
        ET.fromstring(text)
        assert not re.search(r"\bnan\b", text)
    return frames


@pytest.mark.parametrize("n,breed", list(enumerate(BIRDS)))
def test_every_breed_and_deed_draws(n, breed):
    b = Bird("b", breed, side=(-1) ** n, extras=(EXTRA2[n % len(EXTRA2)],), carry=props.envelope("e", 60) if n % 3 == 0 else None)
    b.feel(("happy", "surprised", "angry", "asleep")[n % 4]).feel("scared", at=1).talk(0.3, 0.8)
    ok(getattr(b, DEEDS[n % len(DEEDS)])(0.2).element(2), Bird("c", breed, x=300, air=n % 2 == 0).fly(900, 700, until=2).element(2))


@pytest.mark.parametrize("breed", list(BIRDS))
def test_it_stands_on_the_floor_and_walks_without_sliding(breed):
    b = Bird("b", breed, x=0)
    b.walk(900, at=0.5).element(8)
    w = b.f.leg[2] * 0.9
    assert all(abs(b.state(0.1)[f"{f}2y"] + w) < 5 for f in ("fn", "ff"))
    slips = []
    for k in range(int(30 * (b.trips[0]["until"] - 0.9))):
        one, two = (0.7 + t / 30 for t in (k, k + 0.5))
        p, q = b.state(one), b.state(two)
        for f in ("fn", "ff"):
            if all(abs(s[f"{f}y"]) < 0.01 and abs(s[f"{f}a"]) < 0.01 for s in (p, q)):
                slips.append(abs(p[f"{f}x"] + b.place(one)[0] / b.k - q[f"{f}x"] - b.place(two)[0] / b.k))
    assert len(slips) > 10 and max(slips) < 1.5


def test_a_flight_leaves_the_floor_and_lands_where_it_is_told():
    b = Bird("b", "pigeon", x=100, y=1500, size=2).walk(300, until=1).fly(900, 700, at=1.5, until=3).look_back(3.5).fly(200, 1500, at=4, until=6)
    b.element(7)
    assert b.place(3.2) == pytest.approx((800, -800)) and b.place(6.5) == pytest.approx((100, 0))
    assert b.state(1.2)["open"] == 0 and b.state(2.2)["open"] == 1 and b.state(3.4)["open"] == 0
    assert b.facing(2) == 1 and b.facing(5) == -1


def test_the_wings_open_and_close_and_their_pieces_stay_joined():
    b = Bird("b", "eagle", air=True).fly(until=2)
    b.element(2)
    heights = [b.state(t / 30)["wn1y"] - b.state(t / 30)["wn0y"] for t in range(60)]
    assert max(heights) > 60 and min(heights) < -20
    for u, v in (((1, 0.2), (-0.3, -0.9)), ((0.9, -0.4), (0.1, 0.8))):
        a, sx, sy, c = _affine(*u, *v)
        turn = lambda x, y, d: (x * math.cos(math.radians(d)) - y * math.sin(math.radians(d)), x * math.sin(math.radians(d)) + y * math.cos(math.radians(d)))
        for point, want in (((1, 0), u), ((0, 1), v)):
            x, y = turn(*point, c)
            assert turn(x * sx, y * sy, a) == pytest.approx(want, abs=1e-6)


@pytest.mark.parametrize("breed", [n for n, r in BIRDS.items() if r["kind"] in WATER])
def test_the_birds_of_the_water_swim_cut_by_its_surface(breed):
    b = Bird("b", breed, x=0, y=900).swim(400, until=2).dabble(2.2).fly(900, 300, at=3.2, land=False)
    frames = ok(b.element(4), seconds=4)
    assert "clip-path" in frames[0] and b.state(1)["wet"] == 1 and b.state(3.9)["wet"] < 0.1


def test_mistakes_are_explained():
    with pytest.raises(ValueError, match="breed"):
        Bird("b", "phoenix")
    with pytest.raises(ValueError, match="does not swim"):
        Bird("b", "hen").swim()
    with pytest.raises(ValueError, match="scales"):
        Bird("b", scales=3)
    with pytest.raises(ValueError, match="in the air"):
        Bird("b", x=0).fly(500, 300, until=1, land=False).walk(900, at=2)
    with pytest.raises(ValueError, match="before the movement"):
        Bird("b", x=0).walk(500, until=3).fly(900, 300, at=1)


def test_a_species_is_a_breed_too_and_its_colours_can_change():
    assert {Bird("b", kind).kind for kind in FRAMES} == set(FRAMES)
    assert "#123456" in ok(Bird("b", "crow", coat="#123456").element(1), seconds=1)[0]


@pytest.mark.parametrize("name", ["barn", "branch", "egg", "envelope", "fence", "hay"])
def test_their_things_draw(name):
    ok(getattr(props, name)("a", x=300, y=600))


@pytest.mark.parametrize("name", ["field", "pond"])
def test_their_places_draw(name):
    ok(getattr(props, name)("a"))
