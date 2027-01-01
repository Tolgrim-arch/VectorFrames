"""elastic: journeys with weight, limbs of rubber, a shape that becomes others, letters with a body."""

import json
import math
import re
from itertools import pairwise
from pathlib import Path as File

import pytest

from vectorframes import Composition, Ellipse, Rect, Scene, Text
from vectorframes.animation import keys
from vectorframes.composition import compile_hyperframes
from vectorframes.elastic import (
    FEELS,
    SHAPES,
    TEXTS,
    Feel,
    Pose,
    Shifter,
    Stop,
    bouncy_text,
    carried,
    eyes,
    glove,
    hose,
    perform,
    springy,
    tail,
    toon,
)
from vectorframes.kinetic import Hit, heard, hits, join

ROOT = File(__file__).parents[1]


def val(v, t):
    return v.value(t) if hasattr(v, "value") else v


@pytest.mark.parametrize("feel", FEELS)
def test_a_journey_gathers_arrives_passes_and_rests(feel):
    x, _ = carried(perform(Rect("r", w=100, h=100), Stop(0, 200, 900), Stop(1.0, 800, 900), feel=feel))
    path = [x.value(i / 120) for i in range(600)]
    assert min(path) < 199.5                                                    # anticipation
    assert abs(x.value(1.0) - 800) < 8                                          # the blow, on its second
    assert max(path) > 802                                                      # overshoot
    assert abs(path[-1] - 800) < 3                                              # and it rests
    steps = {round(b - a, 2) for a, b in pairwise(path[95:120])}
    assert len(steps) > 8                                                       # never linear


def test_a_stop_without_time_to_travel_is_refused():
    with pytest.raises(ValueError, match="no time"):
        perform(Rect("r", w=9, h=9), Stop(0, 0, 0), Stop(1, 500, 0), Stop(1.02, 0, 0))


def test_names_that_do_not_exist_are_refused():
    with pytest.raises(ValueError):
        perform(Rect("r", w=9, h=9), Stop(0, 0, 0), feel="sad")
    with pytest.raises(ValueError, match="star"):
        Shifter("s", Pose(0, "dragon"))
    with pytest.raises(ValueError, match="one closed outline"):
        Shifter("s", Pose(0, "M0 0H9V9ZM20 20H29V29Z"))
    with pytest.raises(ValueError, match="jump"):
        bouncy_text("t", "HOLA", 1, by="fade")


def test_springy_follows_late_passes_and_settles():
    s = springy(keys((1, 0), (1.01, 100)), 3, 0.3)
    assert abs(s.value(0.9)) < 1e-6 and s.value(1.03) < 50
    assert max(s.value(1 + i / 60) for i in range(60)) > 110
    assert abs(s.value(5) - 100) < 1


@pytest.mark.parametrize("make", [
    lambda: hose("k", (100, 100), (keys((0, 300), (1, 700)), 400), end=glove("h", wiggle=1)), lambda: tail("k", (keys((0, 300), (1, 700)), 400), tip=Ellipse("z", rx=9)),
    lambda: glove("k", wiggle=1), lambda: eyes("k", look=(keys((0, 0), (1, 1)), 0), blinks=[0.3]), lambda: Shifter("k", Pose(0, "circle"), Pose(0.5, "star", color="#00ff00")),
    lambda: toon("k", Stop(0, 540, 1200), Stop(0.6, 300, 1200, arc=200), squirm=[(0.7, 1.5)]), lambda: perform(Text("k", text="LOGO", size=90), Stop(0, 0, 0), Stop(0.5, 500, 500)),
    *(lambda by=by: bouncy_text("k", "HOLA", 0.4, by=by, leave=1.4) for by in TEXTS)])
def test_every_piece_draws_and_is_never_still(make, tmp_path):
    e = make()
    shots = [e.to_svg(t, "") for t in (0.33, 0.4, 0.45)]
    assert len(set(shots)) == 3 and not re.search(r"\bnan\b", "".join(shots))
    assert compile_hyperframes(Composition(scenes=[Scene("a", 2, elements=[e])]), tmp_path).exists()


def test_a_shape_ends_as_the_next_one():
    for name in SHAPES:
        s = Shifter("s", Pose(0, "circle", 540, 800, 300), Pose(1, name, 300, 500, 400), feel=Feel(over=0))
        for (x, y), (u, v) in zip(s._points(6.0), s._rings[1], strict=True):
            assert math.hypot(x - u, y - v) < 1.5, name


def test_the_face_never_leaves_the_body():
    g = toon("t", Stop(0, 200, 1200), Stop(0.5, 900, 1200, arc=500, dur=0.3), size=400)
    face = next(e for e in g.iter() if e.id == "t_face")
    for i in range(90):
        assert math.hypot(val(face.x, i / 60) - g.body[0].value(i / 60), val(face.y, i / 60) - g.body[1].value(i / 60)) < 400 * 0.75


def test_the_letters_of_hop_have_time_and_stay_at_their_place():
    g = bouncy_text("t", "ESTERNOCLEIDO", 0.5, by="hop", total=0.2)
    assert len(hits(Composition(scenes=[Scene("a", 4, elements=[g])]))) >= 3


@pytest.mark.parametrize("kind", ["goo:up", "goo:down", "goo:left", "goo:right", "goo"])
def test_the_liquid_join_keeps_the_lengths_and_leaves_nothing(kind):
    from vectorframes.preview import frame_png

    pair = lambda: [Scene("a", 1, background="#112233", elements=[Rect("r", x=540, y=900, w=200, h=200)]), Scene("b", 2, background="#445566", elements=[Rect("r", x=540, y=900, w=200, h=200)])]
    plain, wet = Composition(scenes=pair()), Composition(scenes=join(pair(), kind))
    assert [s.duration for s in wet.scenes] == [1, 2] and hits(wet)
    assert frame_png(plain, 1.8) == frame_png(wet, 1.8) and frame_png(plain, 1.15) != frame_png(wet, 1.15)


def test_a_recording_is_played_by_its_name(tmp_path):
    np = pytest.importorskip("numpy")
    import wave

    from vectorframes.kinetic_sound import recorded, score
    from vectorframes.sound import SoundDesign

    f = tmp_path / "x.wav"
    with wave.open(str(f), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(48000)
        w.writeframes(np.concatenate([np.zeros(24000), 8000 * np.sin(np.arange(24000) / 9)]).astype("<i2").tobytes())
    left, _ = recorded(f)
    assert abs(len(left) - 24000) < 200 and abs(max(abs(left)) - 0.5) < 0.02      # without its silence, at a known level
    r = heard(Rect("r", w=9, h=9), Hit(0.5, "mine"), Hit(1, "boing"))
    comp = Composition(scenes=[Scene("a", 2, elements=[r])])
    with pytest.raises(ValueError, match="files="):
        score(SoundDesign(2), comp)
    assert len(score(SoundDesign(2), comp, files={"mine": f})) == 2


def test_the_example_loads_and_its_words_are_in_order():
    from vectorframes.cli import load

    comp = load(str(ROOT / "examples" / "elastic.py"))
    words = json.loads((ROOT / "examples" / "elastic_words.json").read_text(encoding="utf-8"))
    assert all(a[2] <= b[1] + 0.01 for a, b in pairwise(words)) and words[-1][2] < comp.duration
