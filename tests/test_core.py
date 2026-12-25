import re
import runpy
from pathlib import Path

import pytest

from vectorframes import (
    Composition,
    Ellipse,
    Gradient,
    Group,
    Rect,
    Scene,
    Text,
    along,
    compile_hyperframes,
    cubic_bezier,
    keys,
    loop,
    pop_in,
    wiggle,
)
from vectorframes import Path as Path_
from vectorframes.easing import EASINGS
from vectorframes.pathmath import longest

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


def test_gradient_clip_blur_and_drawn_strokes_are_scoped_per_scene(tmp_path):
    beam = Path_("beam", d="M0 0H300", fill=None, stroke=Gradient(("#fff000", "#000fff")), stroke_width=8, draw=keys((0, 0), (1, 1, "linear")))
    hole = Group("hole", clip=Ellipse("mask", x=10, rx=40), children=[Rect("inside", w=99, h=99, blur=6)])
    comp = Composition(scenes=[Scene(n, 1.0, elements=[beam, hole]) for n in ("a", "b")])
    html = compile_hyperframes(comp, tmp_path).read_text(encoding="utf-8")
    for p in ("s0_", "s1_"):
        assert f'id="{p}beam_stroke"' in html and f"url(#{p}beam_stroke)" in html and f'<clipPath id="{p}hole_clip"><ellipse transform="translate(10 0)' in html
        assert f'filter="url(#{p}inside_blur)"' in html
    assert '"l":300.0' in html and html.count(',0.5]') >= 2  # seventh baked value: half drawn at half time
    assert 'stroke-dashoffset="150"' in beam.to_svg(0.5) and 'stroke-dashoffset="350"' in beam.to_svg(0)
    with pytest.raises(ValueError, match="still"):
        Group("g", clip=Rect("r", x=keys((0, 0), (1, 9))))


def test_along_follows_the_path():
    x, y, rot = along("M0 0H100V100", (0, 0), (1, 1, "linear"))
    assert (x.value(0.25), y.value(0.25), rot.value(0.25)) == pytest.approx((50, 0, 0))
    assert (x.value(0.75), y.value(0.75), rot.value(0.75)) == pytest.approx((100, 50, 90))
    assert longest("M0 0C0 0 100 0 100 0") == pytest.approx(100) and longest("M0 0l3 4zM10 10h1") == pytest.approx(10)
    assert longest("M-10 0A10 10 0 0 1 10 0") == pytest.approx(31.4, abs=0.1)


def test_layout_reports_what_a_phone_would_not_show():
    pytest.importorskip("resvg_py")
    pytest.importorskip("PIL")
    from vectorframes.layout import check_layout

    comp = Composition(scenes=[Scene("s", 1.0, background="#202020", elements=[
        Text("wide", text="A very long title that does not fit", x=540, y=900, size=120),
        Text("ui", text="low", x=540, y=1800, size=60, fill="#ffffff"),
        Text("tiny", text="tiny", x=540, y=400, size=20, fill="#ffffff"),
        Text("over", text="tiny too", x=540, y=405, size=60, fill="#2a2a2a"),
        Text("deco1", text="texture", x=540, y=600, size=12)])])
    found = "\n".join(check_layout(comp, per_scene=1))
    for code in ("text-cut", "text-under-ui", "text-small", "text-overlap", "contrast"):
        assert code in found, code
    assert "'texture'" not in found


def test_misplaced_captions_are_one_problem_and_the_styles_place_them_well():
    pytest.importorskip("resvg_py")
    pytest.importorskip("PIL")
    from vectorframes.align import Word
    from vectorframes.captions import caption_elements
    from vectorframes.layout import check_layout

    words = [Word(w, 0.3 * i, 0.3 * i + 0.28) for i, w in enumerate(["uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho"])]

    def problems(y):
        return check_layout(Composition(scenes=[Scene("s", 2.4)], overlays=caption_elements(words, "clean", y=y, until=2.4)), pixels=False)

    assert len(problems(1800)) == 1 and "CAPTION_OPTIONS" in problems(1800)[0]
    for look in (Path(__file__).parent.parent / "styles").glob("*/look.py"):
        options = runpy.run_path(str(look))
        if "MATERIALS" not in options:                                            # a style without a voice has no captions
            assert problems(options["CAPTION_OPTIONS"].get("y", 1150)) == [], look


def test_layout_accepts_text_that_waits_outside_the_frame():
    """It used to crash cropping an area outside the image. Only text that never enters is a mistake."""
    pytest.importorskip("resvg_py")
    pytest.importorskip("PIL")
    from vectorframes.layout import check_layout

    comp = Composition(scenes=[Scene("s", 1.0, background="#202020", elements=[
        Text("enters", text="enters", x=540, y=keys((0.4, -900), (0.41, 900)), size=80, fill="#ffffff"),
        Text("never", text="never", x=540, y=-900, size=80, fill="#ffffff")])])
    found = "\n".join(check_layout(comp))
    assert "'never' is outside the frame" in found and "enters" not in found


def test_layout_ignores_the_contrast_of_hidden_or_flickering_text():
    pytest.importorskip("resvg_py")
    pytest.importorskip("PIL")
    from vectorframes.layout import check_layout

    dark = {"fill": "#303030", "x": 540, "size": 90}
    comp = Composition(scenes=[Scene("s", 1.0, background="#202020", elements=[
        Text("pale", text="pale", y=400, **dark),
        Text("hidden", text="hidden", y=900, **dark), Rect("shutter", x=540, y=900, w=900, h=300, fill="#101010"),
        Rect("lamp", x=540, y=1150, w=900, h=200, fill="#ffffff", opacity=keys((0, 1), (0.8, 1), (0.81, 0))),
        Text("lit", text="lit", y=1150, **dark)])])
    found = "\n".join(check_layout(comp))
    assert "'pale'" in found and "'hidden'" not in found and "'lit'" not in found


def test_layout_ignores_a_flip_when_measuring_text_size():
    pytest.importorskip("resvg_py")
    pytest.importorskip("PIL")
    from vectorframes.layout import check_layout

    sign = Text("sign", text="sign", x=540, y=500, size=90, fill="#ffffff", scale_y=keys((0, 1), (0.45, 1), (0.5, 0.05), (0.55, 1)))
    comp = Composition(scenes=[Scene("s", 1.0, background="#202020", elements=[sign])])
    assert check_layout(comp) == []
