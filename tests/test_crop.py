"""The filters of a frame work only where the frame sees them."""

import io
import re

import pytest

from vectorframes import Composition, Ellipse, Group, Path, Rect, Scene, Shader
from vectorframes.crop import visible
from vectorframes.shaders import glow, neon

pytest.importorskip("resvg_py")
import numpy as np
import resvg_py
from PIL import Image


def draw(svg):
    return np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg)))).convert("RGB")).astype(int)


def areas(svg):
    return [float(w) * float(h) for w, h in re.findall(r'<filter [^>]*width="([\d.]+)" height="([\d.]+)"', svg)]


def frame(*els):
    return Composition(400, 600, 30, [Scene("s", 1, background="#203040", elements=list(els))]).frame_svg(0.0)


def test_a_long_landscape_costs_only_what_is_seen_and_looks_the_same():
    hills = Path("hills", d="M-3000 300Q-1000 100 0 300T3000 300T6000 300V2000H-3000Z", fill="#79b39f", finish="gouache")
    svg = frame(Group("g", x=-300, y=20, rotation=8, scale_x=1.2, scale_y=1.2, children=[hills]))
    cut = visible(svg)
    assert sum(areas(cut)) < sum(areas(svg)) / 5
    assert (np.abs(draw(svg) - draw(cut)).max(axis=2) > 24).mean() < 0.002


def test_a_light_that_enters_from_outside_is_not_lost():
    svg = frame(Shader("s", [Rect("r", x=-60, y=300, w=100, h=3000, fill="#ffffff")], glow("#ff4fd8", 30)))
    cut = visible(svg)
    assert cut != svg and np.abs(draw(svg) - draw(cut)).max() < 12


def test_what_is_used_twice_or_fits_stays_as_it_was():
    near = frame(Ellipse("e", x=200, y=300, rx=80, fill="#ffffff", finish="chalk"), Shader("n", [Ellipse("o", x=100, y=100, rx=20)], neon("#ff0000")))
    assert visible(near) == near
    twice = near.replace("</svg>", '<use href="#e" x="300"/></svg>')
    assert visible(twice) == twice
