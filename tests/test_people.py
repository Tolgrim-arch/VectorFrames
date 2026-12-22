"""People: the feet stay on the ground, a pose is complete or refused, and the example compiles."""

import math
from pathlib import Path as File

import pytest

from vectorframes.cli import load
from vectorframes.composition import compile_hyperframes
from vectorframes.elements import Rect
from vectorframes.people import LEG, POSES, SOLE, person, person_above, pose, walk
from vectorframes.preview import contact_sheet


def _find(g, id):
    return next(e for e in g.iter() if e.id == id)


def _v(a, t):
    return a.value(t) if hasattr(a, "value") else a


def _ankle(g, k, t):
    """(x, y) of an ankle, from the angles that are really drawn."""
    hip, thigh = _find(g, "p_hip"), _v(_find(g, f"p_thigh{k}").rotation, t)
    shin = thigh + _v(_find(g, f"p_shin{k}").rotation, t)
    a, b = math.radians(thigh), math.radians(shin)
    return _v(hip.x, t) + LEG * (math.sin(a) + math.sin(b)), _v(hip.y, t) - LEG * (math.cos(a) + math.cos(b))


@pytest.mark.parametrize("name", POSES)
def test_no_foot_goes_through_the_floor(name):
    g = person("p", name)
    assert max(_ankle(g, k, 0)[1] for k in ("", "2")) == pytest.approx(-SOLE, abs=0.01)


def test_the_planted_foot_does_not_slide_while_somebody_stands_up():
    g = person("p", [(0, "sit_floor"), (1, "stand")])
    for i in range(11):
        assert _ankle(g, "", i / 10)[0] == pytest.approx(0, abs=1.5)


def test_walking_keeps_the_lower_foot_on_the_ground():
    g = person("p", walk(0, 1.8), anchor="ground")
    for i in range(37):
        assert max(_ankle(g, k, i / 20)[1] for k in ("", "2")) == pytest.approx(-SOLE, abs=2)


def test_a_pose_is_named_and_complete_or_refused():
    assert pose("sit", head=-40)["head"] == -40
    with pytest.raises(ValueError, match="no pose 'fly'"):
        pose("fly")
    with pytest.raises(ValueError, match="no bone elbow"):
        pose("sit", elbow=3)
    with pytest.raises(ValueError, match="needs torso"):
        pose({"head": 0, "thigh": 180, "shin": 180, "foot": 0, "arm": 180, "fore": 180})
    with pytest.raises(ValueError, match="anchor"):
        person("p", "sit", anchor="chair")


def test_things_can_be_held_and_people_seen_from_above_differ():
    assert _find(person("p", "phone", held=Rect("tel", w=10, h=20)), "tel")
    a, b = (person_above("a", "#223344", "#111111", seed=s) for s in (1, 2))
    assert _find(a, "a_legs").d != _find(b, "a_legs").d


def test_example_compiles_and_chosen_moments_can_be_seen(tmp_path):
    comp = load(str(File(__file__).parent.parent / "examples" / "people.py"))
    assert compile_hyperframes(comp, tmp_path).is_file()
    assert contact_sheet(comp, tmp_path / "s.png", at=[0.5, 2.4]).is_file()
    with pytest.raises(ValueError, match="outside the video"):
        contact_sheet(comp, tmp_path / "s.png", at=[99])
