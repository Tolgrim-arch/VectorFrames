"""How painted people move over the floor, and GIFs."""

import math

import pytest
from PIL import Image

from vectorframes import Rect, keys
from vectorframes.painted import BOTTOMS, SHOES, TOPS2, Painted
from vectorframes.preview import render_gif
from vectorframes.svgfile import illustration, svg_text


def gait(p):
    p.element(4)
    return p._gait


def ankle(g, n, t):
    """Where the joints really put the foot, from the middle of the floor under the person."""
    s, hip = g.state(t), (g.hip if n else -g.hip)
    a, b, _ = g.leg(n, hip, t)
    a, b = math.radians(a), math.radians(a + b)
    return s.x + hip - math.sin(a) * g.thigh - math.sin(b) * g.shin, g.long - s.drop - math.cos(a) * g.thigh - math.cos(b) * g.shin


@pytest.mark.parametrize("run", [False, True])
@pytest.mark.parametrize("body", ["man_slim", "woman_big"])
def test_a_planted_foot_does_not_slide(body, run):
    p = Painted("p", x=100, size=1.2, body=body).walk(1300, at=0.2, run=run)
    g, end = gait(p), p.moves[0].until
    planted = 0
    for k in range(20, int(end * 50) - 20):
        a, b = k / 50, k / 50 + 0.02
        for n in (0, 1):
            (xa, ya), (xb, _) = ankle(g, n, a), ankle(g, n, b)
            if g.state(a).feet[n][1] < 0.1 and g.state(b).feet[n][1] < 0.1:
                planted += 1
                assert abs(xb - xa + (g.travel(b) - g.travel(a)) / 1.2) < 2.2 and abs(ya) < 6, (body, a)
    assert planted > 10
    assert g.travel(end + 1) == pytest.approx(1200)


def test_a_walk_on_the_spot_closes_its_loop():
    p = Painted("p", x=540).walk(until=3.0, speed=300)
    g = gait(p)
    assert p.element(3).x == 540
    for n in (0, 1):
        assert g.leg(n, 10, 0.0) == pytest.approx(g.leg(n, 10, 2.99999), abs=0.1)


def test_seated_people_have_their_feet_on_the_floor():
    p = Painted("p", size=1.2, body="woman_curvy").sit(at=1, height=260).stand(at=3)
    g = gait(p)
    assert g.state(2).drop > 60 and abs(g.state(0.5).drop) < 5 and abs(g.state(3.6).drop) < 5
    for t in (0.5, 1.2, 2, 3.2, 3.8):
        assert all(abs(ankle(g, n, t)[1]) < 3 for n in (0, 1)), t


def test_a_jump_leaves_the_floor_and_comes_back():
    g = gait(Painted("p").jump(at=0.5, height=130, times=2))
    assert min(g.state(k / 50).drop for k in range(150)) < -120
    assert g.state(0.4) == g.state(3.5) and g.state(0.66).drop > 30


def test_moves_combine_with_every_garment():
    for n in range(8):
        pick = lambda o, n=n: o[n % len(o)]
        p = Painted("p", top=pick(TOPS2), bottom=pick(BOTTOMS), shoes=pick(SHOES), body=("woman_curvy", "man_big")[n % 2])
        p.dance(until=1).jump(1.3) if n % 2 else p.walk(700).sit(at=3)
        comp = illustration(p.pose("wave", at=0.5).element(3), duration=3)
        comp.scenes[0].check_ids()
        assert "nan" not in svg_text(comp, 1.5) + svg_text(comp, 0.1)


def test_impossible_moves_are_explained():
    for call, word in ((lambda: Painted("p").walk(), "until"), (lambda: Painted("p").stand(1), "sit"), (lambda: Painted("p", x=100).walk(100), "already"), (lambda: Painted("p").walk(900, until=2).jump(1).element(3), "before walk ends")):
        with pytest.raises(ValueError, match=word):
            call()


def test_a_gif_repeats_and_says_if_it_jumps(tmp_path):
    box = lambda *k: illustration(Rect("r", x=keys(*k), y=100, w=60, h=60, fill="#c04f45"), width=300, height=200, duration=1.0)
    out, jump = render_gif(box((0, 50), (0.5, 250, "linear"), (1, 50, "linear")), tmp_path / "a.gif", width=150, fps=10)
    im = Image.open(out)
    assert im.size == (150, 100) and im.n_frames == 10 and im.info["loop"] == 0 and jump < 1.5
    assert render_gif(box((0, 50), (1, 250, "linear")), tmp_path / "b.gif", width=150, fps=10)[1] > 1.5
    with pytest.raises(ValueError, match="nothing between"):
        render_gif(box((0, 50), (1, 60)), tmp_path / "c.gif", start=2)
    twice, _ = render_gif(box((0, 50), (0.25, 250, "linear"), (0.5, 50, "linear"), (0.75, 250, "linear"), (1, 50, "linear")), tmp_path / "e.gif", width=150, fps=20)
    assert Image.open(twice).n_frames == 10                                    # what repeats itself is written once
    covered, _ = render_gif(box((0, 50), (1, 250, "linear")), tmp_path / "d.gif", width=150, fps=10, cover=0.5)
    with Image.open(covered) as d, Image.open(tmp_path / "b.gif") as b:
        assert d.n_frames == b.n_frames
        b.seek(5)
        assert d.convert("RGB").tobytes() == b.convert("RGB").tobytes()
