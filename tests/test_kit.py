"""Timelines, split text, solids, devices, pixel art, textures and morphing."""

import re
from pathlib import Path as File

import pytest

from vectorframes import Composition, Ellipse, Path, Rect, Scene, compile_hyperframes, keys
from vectorframes.cli import load
from vectorframes.easing import EASINGS, spring, steps
from vectorframes.elements import Group
from vectorframes.motion import SplitText, Timeline, counter, drag, follow, on_twos, rise, snapped, spread, typed, wrap
from vectorframes.pixelscape import KINDS, pixelscape
from vectorframes.technical import Iso, dimension, screen_size, shade, terminal
from vectorframes.textures import grain, halftone, hatch, misprint

SQUARE, WIDE = "M0 0L10 0L10 10L0 10Z", "M0 0L40 0L40 10L0 10Z"


def svg(*elements):
    return Composition(scenes=[Scene("s", 1, elements=list(elements))]).frame_svg(0.5)


# ---------------------------------------------------------------- eases
@pytest.mark.parametrize("name", ["sine_in_out", "expo_in", "expo_out", "expo_in_out", "circ_out", "spring"])
def test_new_eases_start_at_0_and_end_at_1(name):
    assert EASINGS[name](0.0) == pytest.approx(0, abs=1e-3)
    assert EASINGS[name](1.0) == pytest.approx(1, abs=1e-3)


def test_spring_overshoots_only_when_it_bounces():
    peak = lambda b: max(spring(b)(k / 100) for k in range(101))
    assert peak(0) <= 1.0 < peak(0.3)
    assert spring(0.3)(0.99) == pytest.approx(1, abs=0.02)  # settled: no jump at the end of the key
    with pytest.raises(ValueError, match="bounce"):
        spring(1)


def test_steps():
    assert [steps(4)(u) for u in (0, 0.2, 0.3, 0.99, 1)] == [0, 0, 0.25, 0.75, 1]


# ---------------------------------------------------------------- timeline
def test_timeline_positions():
    a, b, c = Rect("a"), Rect("b"), Rect("c")
    tl = Timeline(1.0, ease="linear").to(a, 0.5, x=100)
    tl.to(b, 0.2, at="<0.1", x=10).to(c, 0.2, at=">0.3", scale=2).label("read", 4).to(a, 0.5, at="read-=0.5", x=0)
    assert (a.x.value(1.25), a.x.value(2), a.x.value(3.75), a.x.value(9)) == (50, 100, 50, 0)
    assert (b.x.value(1.1), b.x.value(1.3)) == (0, pytest.approx(10))
    assert (c.scale_x.value(1.6), c.scale_y.value(1.8)) == (1, pytest.approx(2))
    assert tl.end == 4


def test_timeline_explains_its_errors():
    a = Rect("a")
    tl = Timeline().to(a, 1, x=5)
    for call, says in ((lambda: tl.to(a, 1, at=0.5, x=9), "previous one ends"), (lambda: tl.to(a, 1, wat=9), "no property"), (lambda: tl.to(a, 1, at="nope", x=1), "label"),
                       (lambda: tl.to(a, 1, at="-=3", y=1), "before the scene"), (lambda: tl.to(Rect("b", x=keys((0, 1))), 1, x=1), "already animated")):
        with pytest.raises(ValueError, match=says):
            call()


def test_spread_leaves_from_its_origin():
    assert spread(5, 1, 0.4) == [1, 1.1, 1.2, 1.3, 1.4]
    assert spread(5, 0, 1, origin="center") == [1, 0.5, 0, 0.5, 1]
    assert spread(4, 0, 1, origin=0)[0] == 0
    assert sorted(spread(4, 0, 3, origin="random")) == [0, 1, 2, 3]
    assert spread(1, 2, 1) == [2]
    with pytest.raises(ValueError, match="origin"):
        spread(3, 0, 1, origin="left")


def test_derived_movements():
    lead = keys((0, 0), (1, 100, "linear"))
    assert follow(lead, 0.1).value(0.5) == pytest.approx(40)
    assert drag(lead, 0.1).value(0.5) == pytest.approx(10)
    assert drag(lead, 0.1).value(3) == 0
    assert on_twos(lead, 10).value(0.19) == pytest.approx(10)
    assert snapped(lead, 8).value(0.5) == 48


# ---------------------------------------------------------------- text
def test_split_text_keeps_the_words_in_place():
    t = SplitText("t", text="uno dos\ntres", size=100, fill="#000000")
    assert [p.text for p in t.parts] == ["uno", "dos", "tres"]
    assert t.parts[0].x < t.parts[1].x
    assert "".join(p.text for p in SplitText("u", text="uno dos", by="char").parts) == "unodos"
    whole = SplitText("w", text="uno dos", by="line", size=100).parts[0]
    assert whole.text == "uno dos"
    middle = SplitText("m", text="uno dos", align="middle", size=100)
    assert middle.parts[0].x < 0 < middle.parts[1].x


def test_rise_and_typed_end_in_place():
    t = rise(SplitText("t", text="uno dos", mask=True), 0.5, leave=2)
    assert all(p.y.value(0) > 0 and p.y.value(1.8) == 0 and p.y.value(4) < 0 for p in t.parts)
    w = typed(SplitText("w", text="hola", by="char"), 1)
    assert [p.opacity.value(0.5) for p in w.parts] == [0] * 4
    assert [p.opacity.value(3) for p in w.parts] == [1] * 4


def test_counter_shows_one_figure_at_a_time_and_ends_exactly():
    c = counter("c", 0, 1234, 1, 0.5)
    at = lambda t: [e.text for e in c.children if e.prop("opacity", t) > 0.5]
    assert at(0) == ["0"]
    assert at(5) == ["1 234"]
    assert all(len(at(k / 30)) == 1 for k in range(60))


def test_wrap():
    assert wrap("uno dos tres", 1e9, 50) == ["uno dos tres"]
    assert wrap("uno dos tres", 1, 50) == ["uno", "dos", "tres"]


# ---------------------------------------------------------------- morph
def test_morph_ends_are_exact_and_the_middle_is_between():
    p = Path("p", d=SQUARE, to=WIDE, morph=keys((0, 0), (1, 1, "linear")))
    assert (p.d_at(0), p.d_at(1)) == (SQUARE, WIDE)
    xs = [float(v) for v in re.findall(r"(-?[\d.]+) -?[\d.]+", p.d_at(0.5))]
    assert max(xs) == pytest.approx(25, abs=0.5)
    with pytest.raises(ValueError, match="at once"):
        Path("q", d=SQUARE, to=WIDE, draw=0.5)


def test_morph_reaches_the_runtime(tmp_path):
    els = [Path("p", d=SQUARE, to=WIDE, morph=keys((0, 0), (0.5, 1))), Path("line", d="M0 0L10 0", fill=None, stroke="#000000", draw=keys((0, 0), (0.5, 1)))]
    html = compile_hyperframes(Composition(scenes=[Scene("s", 1, elements=els)]), tmp_path).read_text(encoding="utf-8")
    assert '"m":' in html
    assert "outline(b.m" in html


# ---------------------------------------------------------------- objects
def test_iso_projection_and_faces():
    iso = Iso(500, 500, scale=2)
    assert iso.at(0, 0) == (500, 500)
    assert iso.at(10, 0)[0] > 500 > iso.at(0, 10)[0]
    assert iso.lift(10) == pytest.approx(iso.at(0, 0, 10)[1] - 500)
    assert len(iso.box("b", 0, 0, 0, 10, 10, 10, "#808080").children) == 3  # two sides and the top
    clockwise = iso.prism("c", [(0, 0), (0, 10), (10, 10), (10, 0)], 0, 10, "#808080")
    assert len(clockwise.children) == 3
    with pytest.raises(ValueError, match="face"):
        iso.on("x", SQUARE, face="top")


def test_shade():
    assert shade("#808080", 1) == "#ffffff"
    assert shade("#808080", -1)[:5] == "#0000"


def test_terminal_refuses_what_a_phone_cannot_show():
    assert isinstance(terminal("t", ["$ ls", ("ok", "done")], times=[0, 1]), Group)
    with pytest.raises(ValueError, match="unreadable"):
        terminal("t", ["x" * 90])
    with pytest.raises(ValueError, match="times"):
        terminal("t", ["a", "b"], times=[0])


def test_dimension_needs_two_points():
    with pytest.raises(ValueError, match="same"):
        dimension("d", (1, 1), (1, 1), "0")
    assert screen_size(600)[0] < 600


# ---------------------------------------------------------------- pixel art and textures
@pytest.mark.parametrize("kind", KINDS)
def test_pixelscapes_are_repeatable_and_stay_on_the_grid(kind):
    draw = lambda: svg(pixelscape("p", kind, seed=5))
    assert draw() == draw()
    assert all(float(v) % 8 == 0 for d in re.findall(r' d="([^"]+)"', draw()) for v in re.findall(r"-?\d+(?:\.\d+)?", d))


def test_pixelscape_parallax_moves_whole_pixels():
    g = pixelscape("p", "city", pan=keys((0, 0), (1, 40, "linear")))
    near, far = g.children[-1].x, g.children[1].x
    assert near.value(1) < far.value(1) < 0
    assert all(near.value(k / 30) % 8 == 0 for k in range(31))


def test_pixelscape_errors_say_what_to_use():
    for kw, says in (({"kind": "beach"}, "mountains"), ({"palette": "x"}, "dusk"), ({"px": 7}, "divide")):
        with pytest.raises(ValueError, match=says):
            pixelscape("p", **kw)


def test_textures_are_deterministic():
    make = lambda: svg(halftone("h", 200, 100), hatch("l", 100, 100, wobble=2), grain("g", 100, 100, n=20),
                       misprint("m", lambda i, c: Ellipse(i, rx=9, fill=c), ("#aa0000", "#0000aa")))
    assert make() == make()


def test_kit_example_compiles(tmp_path):
    out = compile_hyperframes(load(str(File(__file__).parent.parent / "examples" / "kit.py")), tmp_path)
    assert out.stat().st_size < 4_000_000
