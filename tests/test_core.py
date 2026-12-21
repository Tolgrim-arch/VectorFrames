import re
import runpy
from pathlib import Path

import pytest

from vectorframes import Composition, Ellipse, Group, Rect, Scene, compile_hyperframes, cubic_bezier, keys, loop, pop_in, wiggle
from vectorframes.easing import EASINGS

EXAMPLE = Path(__file__).parent.parent / "examples" / "spot_demo.py"


def test_bezier_endpoints_and_linear():
    e = cubic_bezier(0.25, 0.25, 0.75, 0.75)
    assert e(0) == pytest.approx(0) and e(1) == pytest.approx(1) and e(0.3) == pytest.approx(0.3, abs=1e-4)
    for f in EASINGS.values():
        assert f(0) == pytest.approx(0, abs=1e-6) and f(1) == pytest.approx(1, abs=1e-6)


def test_bezier_rejects_bad_x():
    with pytest.raises(ValueError):
        cubic_bezier(1.5, 0, 0.5, 1)


def test_keys_and_punch_overshoot():
    a = pop_in(0.0, dur=1.0)
    assert a.value(0) == 0 and a.value(1) == pytest.approx(1)
    assert max(a.value(i / 100) for i in range(101)) > 1.0  # overshoot


def test_wiggle_deterministic_and_bounded():
    w1, w2 = wiggle(2, 10, seed=4), wiggle(2, 10, seed=4)
    vals = [w1.value(i / 30) for i in range(300)]
    assert vals == [w2.value(i / 30) for i in range(300)]
    assert max(abs(v) for v in vals) <= 10 and len(set(vals)) > 50


def test_loop_cycle_and_pingpong():
    c = loop((0, 0), (1, 10, "linear"))
    assert c.value(1.5) == pytest.approx(5)
    p = loop((0, 0), (1, 10, "linear"), mode="pingpong")
    assert p.value(1.25) == pytest.approx(7.5)


def test_element_svg_and_ids():
    g = Group("g", x=10, children=[Ellipse("e", rx=5, ry=5, fill="#f00")])
    svg = g.to_svg(0, "s0_")
    assert 'id="s0_g"' in svg and 'id="s0_e"' in svg and "stroke" not in svg
    with pytest.raises(ValueError):
        Rect("bad id")


def test_duplicate_ids_rejected(tmp_path):
    s = Scene("a", 1.0).add(Rect("x", w=1, h=1), Rect("x", w=1, h=1))
    with pytest.raises(ValueError):
        compile_hyperframes(Composition(scenes=[s]), tmp_path)


def test_compile_contract(tmp_path):
    comp = runpy.run_path(str(EXAMPLE))["composition"]
    html = compile_hyperframes(comp, tmp_path).read_text()
    assert 'data-composition-id="main"' in html and f'data-duration="{comp.duration}"' in html
    assert "window.__timelines[C.id] = tl" in html
    assert "data-layer" not in html and "transform-origin" not in html and "`" not in html
    assert "<script src" not in html  # no CDN / external deps
    assert len(re.findall(r'class="vf-scene"', html)) == len(comp.scenes)


def test_bake_matches_python(tmp_path):
    from vectorframes.composition import _bake

    s = Scene("a", 1.0).add(Rect("r", w=10, h=10, x=keys((0, 0), (1, 100, "smooth"))))
    b = _bake(s, 30)["r"]
    assert len(b["v"]) + b["o"] == 31 and b["v"][15 - b["o"]][0] == pytest.approx(s.elements[0].prop("x", 0.5), abs=1e-3)


def test_bake_uses_global_frame_grid():
    """Scenes that start between frames (cuts on word times) must sample the same instants as the preview."""
    from vectorframes.composition import _bake

    s2 = Scene("b", 1.0).add(Rect("r", w=10, h=10, x=keys((0, 0), (1, 300, "linear"))))
    start = 0.517  # not a multiple of 1/30
    b = _bake(s2, 30, start)["r"]
    f0 = round(start * 30)
    for k in (3, 10, 20):
        g = (f0 + k) / 30  # global frame time
        assert b["v"][k - b["o"]][0] == pytest.approx(s2.elements[0].prop("x", g - start), abs=1e-3)
