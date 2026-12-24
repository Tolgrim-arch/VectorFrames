"""The filters computed with numpy give the picture that resvg gives, and sooner."""

import io
import re
import time

import pytest

from vectorframes import Composition, Ellipse, Group, Path, Rect, Scene, Shader, Text, shaders

pytest.importorskip("resvg_py")
import numpy as np
import resvg_py
from PIL import Image

from vectorframes import fastfilter
from vectorframes.fastfilter import flatten
from vectorframes.preview import displaced


def draw(svg, zoom=1.0):
    svg = displaced(svg)                                                       # as in preview.svg_png
    return np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, zoom=zoom)))).convert("RGB")).astype(int)


def frame(*els, t=0.0):
    return Composition(400, 600, 30, [Scene("s", 2, background="#203040", elements=list(els))]).frame_svg(t)


def far(svg, zoom=1.0):
    """Part of the picture that a person could tell apart, and the mean difference."""
    flat = flatten(svg, zoom)
    assert "filter=" not in flat
    d = np.abs(draw(svg, zoom) - draw(flat, zoom)).max(axis=2)
    return (d > 40).mean(), d.mean()


def thing(**kw):
    return [Ellipse("sun", x=-40, y=-60, rx=90, fill="#ffb03a", **kw), Path("p", d="M-120 40L100 -30L60 150Z", fill="#d94f5c", stroke="#ffffff", stroke_width=8, **kw)]


@pytest.mark.parametrize("kind", ["gouache", "felt", "cutout", "chalk", "soft_chalk", "crayon", "handmade"])
def test_finishes_are_the_same_in_any_place(kind):
    still = frame(Group("g", x=200, y=300, children=thing(), finish=kind))
    assert far(still)[0] < 0.004 and far(still)[1] < 1
    turned = frame(Group("o", x=190.3, y=310.7, rotation=20, opacity=0.8, children=[Group("g", children=thing(), finish=kind)]))
    assert far(turned)[0] < 0.01 and far(turned)[1] < 1.5


@pytest.mark.parametrize("effect", [shaders.bloom(), shaders.glow(), shaders.neon(), shaders.chroma(9), shaders.glitch(0, 1), shaders.water(), shaders.motion_blur(dx=40), shaders.focus(6), shaders.scanlines(),
                                    shaders.film(), shaders.goo(), shaders.dissolve(0.4), shaders.outline(), shaders.shadow()], ids=lambda e: e.make.__qualname__.split(".")[0])
def test_shaders_are_the_same(effect):
    a, b = far(frame(Shader("s", thing(), effect, x=200, y=300), t=0.3))
    assert a < 0.02 and b < 2.5


def test_a_shift_of_less_than_a_pixel_leaves_no_fringe():
    line = [Ellipse("o", rx=90, fill="none", stroke="#ffffff", stroke_width=9)]
    svg = frame(Shader("s", line, shaders.neon("#ff5fb0"), shaders.chroma(0.7), x=200, y=300))
    assert np.abs(draw(svg) - draw(flatten(svg))).max(axis=2).max() < 40


def test_line_art_has_no_border_around_it():
    svg = frame(Shader("s", thing(), shaders.contour("#ffffff", 6), shaders.neon("#ff5fb0"), x=200, y=300))
    assert far(svg)[0] < 0.004


def test_one_filter_inside_another_with_clips_and_a_small_picture():
    svg = frame(Shader("s", [Group("g", rotation=-12, children=thing(), finish="chalk"), Text("w", text="LUZ", size=90, y=120, fill="#ffffff")], shaders.glow("#6af0ff"), x=200, y=300))
    assert far(svg)[0] < 0.01
    assert far(svg, 0.5)[1] < 2.5


def test_a_window_that_does_not_start_at_zero_keeps_every_pixel_in_its_place():
    body = Group("g", children=thing(), finish="felt").to_svg(0.0, "")
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="-201 -207 400 400"><rect x="-201" y="-207" width="400" height="400" fill="#203040"/>{body}</svg>'
    assert far(svg)[0] < 0.004 and far(svg, 0.13)[0] < 0.004                    # small, it was one pixel out of place
    odd = svg.replace('width="400" height="400" viewBox', 'width="800" height="400" viewBox')
    assert flatten(odd) == odd


def test_what_it_does_not_know_is_left_to_resvg():
    svg = frame(Shader("s", thing(), shaders.relief(), x=200, y=300), Group("g", x=200, y=500, children=thing(), finish="felt"))
    flat = flatten(svg)
    assert flat.count("filter=") == 1 and "s_fx" in re.search(r'filter="([^"]*)"', flat)[1]
    soft = frame(Ellipse("e", x=200, y=300, rx=80, blur=9))
    assert flatten(soft) == soft
    twice = frame(Group("g", x=200, y=300, children=thing(), finish="felt")).replace("</svg>", '<use href="#g" x="100"/></svg>')
    assert flatten(twice) == twice


def test_what_does_not_move_is_computed_once(monkeypatch):
    calls = []
    real = fastfilter._apply
    monkeypatch.setattr(fastfilter, "_apply", lambda *a: calls.append(1) or real(*a))
    hill = lambda: Rect("hill", x=200, y=500, w=390, h=177, fill="#79b39f", finish="chalk")
    for k in range(4):
        flatten(frame(hill(), Ellipse("ball", x=60 + 40 * k, y=200, rx=33, fill="#ff0000")))
    assert len(calls) == 1


def test_a_drawing_that_fills_the_frame_with_texture_is_much_faster():
    svg = Composition(1080, 1920, 30, [Scene("s", 1, elements=[Rect("r", x=540, y=960, w=1000, h=1800, fill="#79b39f", finish="chalk")])]).frame_svg(0.0)
    began = time.perf_counter()
    flat = flatten(svg)
    middle = time.perf_counter()
    draw(svg)
    assert flat != svg and middle - began < (time.perf_counter() - middle) * 0.7


def test_a_displacement_moves_half_its_scale_with_any_resvg():
    """0.5 moved the square of it and 0.6 does not: a correction made for one version distorted every preview of the other."""
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="20"><filter id="f" x="0" y="0" width="100" height="20" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB"><feFlood flood-color="#ff8080" result="m"/>'
           '<feDisplacementMap in="SourceGraphic" in2="m" scale="16" xChannelSelector="R" yChannelSelector="G"/></filter><rect width="100" height="20" fill="#000"/><g filter="url(#f)"><rect x="50" width="50" height="20" fill="#fff"/></g></svg>')
    assert abs(int(np.argmax(draw(svg)[10, :, 0] > 127)) - 42) <= 1
