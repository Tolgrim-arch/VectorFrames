"""Pulse: dithered pixel videos in which every action falls on the music. See `styles/pixelbeat/STYLE.md` and the skill vf-pulse.

    from vectorframes.pulse import Clock, Spin, Song, Pulse, Theme, Paint, Camera, ...

Needs numpy and Pillow (`python -m vectorframes setup` installs both).
"""

try:
    import numpy  # noqa: F401
except ImportError as exc:  # pragma: no cover
    raise RuntimeError("pulse videos need numpy: run `python -m vectorframes setup`") from exc

from vectorframes.pulse import body, hud, machines, synth, xray
from vectorframes.pulse.body import Body, Vessel
from vectorframes.pulse.canvas import Canvas
from vectorframes.pulse.clock import Clock, Spin, back, out, smooth, step, tempo_for, track
from vectorframes.pulse.film import Beat, dive, jolt, looped, push, still
from vectorframes.pulse.hud import Theme
from vectorframes.pulse.solid import (
    Belt,
    Camera,
    Cut,
    Mesh,
    Paint,
    ball,
    box,
    brushed,
    circle,
    coil,
    copies,
    cylinder,
    gear,
    gear_outline,
    ground,
    join,
    lathe,
    ribbon,
    ring,
    rounded,
    sector,
    slab,
    smooth_path,
    tube,
)
from vectorframes.pulse.song import STYLES, Song
from vectorframes.pulse.video import Pulse

__all__ = ["STYLES", "Beat", "Belt", "Body", "Camera", "Canvas", "Clock", "Cut", "Mesh", "Paint", "Pulse", "Song", "Spin", "Theme", "Vessel", "back", "ball", "body", "box", "brushed", "circle", "coil", "copies", "cylinder", "dive", "gear", "gear_outline", "ground", "hud", "join", "jolt", "lathe", "looped", "machines", "out", "push", "ribbon", "ring", "rounded", "sector", "slab", "smooth", "smooth_path", "step", "still", "synth", "tempo_for", "track", "tube", "xray"]
