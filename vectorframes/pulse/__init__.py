"""Pulse: dithered pixel videos in which every action falls on the music. See `styles/dithering/STYLE.md` and the skill vf-pulse.

    from vectorframes.pulse import Clock, Spin, Song, Pulse, Theme, Paint, Camera, ...

Needs numpy and Pillow (`python -m vectorframes setup` installs both).
"""

try:
    import numpy  # noqa: F401
except ImportError as exc:  # pragma: no cover
    raise RuntimeError("pulse videos need numpy: run `python -m vectorframes setup`") from exc

from vectorframes.pulse import hud, synth
from vectorframes.pulse.canvas import Canvas
from vectorframes.pulse.clock import Clock, Spin, back, out, smooth, step, tempo_for, track
from vectorframes.pulse.hud import Theme
from vectorframes.pulse.solid import (
    Camera,
    Mesh,
    Paint,
    ball,
    box,
    brushed,
    circle,
    coil,
    cylinder,
    gear,
    gear_outline,
    join,
    lathe,
    ring,
    rounded,
    sector,
    slab,
    smooth_path,
    tube,
)
from vectorframes.pulse.song import STYLES, Song
from vectorframes.pulse.video import Pulse

__all__ = ["STYLES", "Camera", "Canvas", "Clock", "Mesh", "Paint", "Pulse", "Song", "Spin", "Theme", "back", "ball", "box", "brushed", "circle", "coil", "cylinder", "gear", "gear_outline",
           "hud", "join", "lathe", "out", "ring", "rounded", "sector", "slab", "smooth", "smooth_path", "step", "synth", "tempo_for", "track", "tube"]
