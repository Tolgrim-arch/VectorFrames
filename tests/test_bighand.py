"""The giant hand: it closes where it is told, carries things without jumps, and explains its errors. And outlines that bend."""

import json
import math
import re
from itertools import pairwise

import pytest

from vectorframes import BigHand, Composition, Group, Outline, Path, Rect, Scene, Text, compile_hyperframes, keys
from vectorframes.bighand import ARMS, POSES, _tip, extent
from vectorframes.svgfile import svg_text

STEP = 1 / 30


def carried(hand, t, k=0):
    return hand._placed(hand._held[k], t)


def digits(hand, t):
    return {n: hand.angles(n, t) for n in ("index", "middle", "ring", "pinky", "thumb")}


@pytest.mark.parametrize("arm", ARMS)
def test_it_comes_from_outside_and_closes_on_time(arm):
    card = Rect("card", x=540, y=900, w=400, h=300)
    h = BigHand("h", arm=arm).grab(card, at=1)
    g = h.element(2)
    x, y = h.where(0)
    assert x < -150 or y < -150 or x > 1230 or y > 2070
    x, y = h.where(1)
    assert 340 <= x <= 740 and 750 <= y <= 1050
    assert digits(h, 0.6)["index"] != digits(h, 1.1)["index"] == POSES["pinch"]["index"]
    Scene("s", 2, elements=[g]).check_ids()


def test_the_pads_meet_when_it_pinches():
    gap = lambda pose: math.dist(*(_tip(n, POSES[pose][n]) for n in ("index", "thumb")))
    assert gap("pinch") < 40 and gap("reach") > 120


@pytest.mark.parametrize("arrival", ["grab", "bring"])
def test_what_it_carries_never_jumps_and_ends_straight(arrival):
    card = Rect("card", x=300, y=900, w=400, h=300)
    h = BigHand("h", arm="top")
    getattr(h, arrival)(card, at=1.0).move(700, 700, at=1.2).release(at=2.0, fall="back").leave()
    h.element(3)
    rows = [carried(h, k * STEP) for k in range(90)]
    limit = 220                                                               # px per frame: fast, not a cut
    assert all(math.dist(a[:2], b[:2]) < limit and abs(a[2] - b[2]) < 12 for a, b in pairwise(rows))
    assert rows[-1][0] == pytest.approx(700) and rows[-1][1] == pytest.approx(h._held[0].point[1]) and rows[-1][2] == 0
    if arrival == "grab":
        assert rows[0] == rows[29]


def test_it_draws_the_thing_between_index_and_thumb_and_under_a_fingertip():
    order = lambda how: [g.id for g in BigHand("h").grab(Rect("r", x=500, y=800), at=1, how=how).element(2).children]
    assert order("pinch") == ["h_back", "h_it0", "h_front"]
    assert order("drag") == ["h_it0", "h_back", "h_front"]


def test_hanging_puts_the_weight_under_the_fingers():
    h = BigHand("h", arm="top").grab(Rect("r", x=500, y=800, w=600, h=200), at=1, by=(780, 720), hang=True).move(780, 700, at=2, dur=3)
    h.element(5)
    _, _, turn = carried(h, 4.8)
    a, dx, dy = math.radians(turn), 500 - 780, 800 - 720
    assert abs(dx * math.cos(a) - dy * math.sin(a)) < 30


def test_flick_throw_and_leave_take_it_out_of_the_frame():
    out = lambda p: p[0] < -100 or p[1] < -100 or p[0] > 1180 or p[1] > 2020
    word = lambda: Text("w", text="NO", x=540, y=900, size=200)
    for h in (BigHand("a", arm="bottom right").flick(word(), at=1), BigHand("b").grab(word(), at=0.8).throw(at=1), BigHand("c", arm="right").grab(word(), at=0.8).leave(at=1)):
        h.element(3)
        assert not out(carried(h, 0.95)) and out(carried(h, 2.0))


def test_tap_touches_at_its_second():
    h = BigHand("h", arm="bottom").tap(500, 900, at=1)
    assert h.where(1) == (500, 900) and h.where(0.8)[1] > 940 and h.where(1.4)[1] > 940


def test_colours_and_a_pose_of_your_own():
    h = BigHand("h", skin="#112233", sleeve=None).pose({"like": "point", "thumb": (20, 0, 0)}).move(500, 900, at=0)
    svg = Composition(scenes=[Scene("s", 1, elements=[h.element(1)])]).frame_svg(0.9)
    assert "#112233" in svg and "h_slv" not in svg and h.angles("thumb", 1) == (20, 0, 0)


def test_errors_say_what_to_do():
    r = lambda: Rect("r", x=500, y=800)
    held = lambda: BigHand("h").grab(r(), at=1)
    for call, says in ((lambda: BigHand("h", arm="up"), "choose from"), (lambda: BigHand("h").pose("claw"), "unknown pose"), (lambda: BigHand("h").pose({"index": (0, 0, 0), "nose": 1}), "nose"),
                       (lambda: held().grab(Rect("q"), at=2), "release it before"), (lambda: BigHand("h").move(1, 1, at=0).release(), "`grab` comes first"),
                       (lambda: held().move(1, 1, at=0.5), "busy until"), (lambda: BigHand("h").grab(Rect("z", opacity=0), at=1), "shows nothing"),
                       (lambda: held().release().bring(Rect("q", x=500, y=500), at=3), "`leave` first"), (lambda: BigHand("h").element(1), "never comes in")):
        with pytest.raises(ValueError, match=says):
            call()


def test_extent_ignores_what_is_hidden():
    g = Group("g", x=100, children=[Rect("a", w=100, h=50), Rect("b", x=900, opacity=keys((0, 0), (1, 1)))])
    assert extent(g, 0) == (50, -25, 150, 25)
    assert extent(g, 1)[2] == 1050


# ---------------------------------------------------------------- outlines that bend
def bend(t):
    return f"M0 0L{100 + 50 * min(1, t):.1f} 0L0 80Z"


def test_an_outline_reaches_the_runtime_and_the_animated_svg(tmp_path):
    comp = Composition(scenes=[Scene("s", 2, elements=[Path("p", d=Outline(bend))])])
    html = compile_hyperframes(comp, tmp_path).read_text(encoding="utf-8")
    data = json.loads(re.search(r"window\.__VF = (.*?);</script>", html)[1])["scenes"][0]["bake"]["p"]
    assert len(data["d"]) == len(set(data["d"])) == 31                        # the still second is stored once
    assert data["d"][data["v"][-1][6]] == bend(2) == comp.scenes[0].elements[0].d_at(1.5)
    assert 'attributeName="d"' in svg_text(comp)


def test_an_outline_does_not_mix_with_morph_or_draw():
    for kw in ({"to": "M0 0L1 1"}, {"draw": 0.5}):
        with pytest.raises(ValueError, match="Outline"):
            Path("p", d=Outline(bend), **kw)
