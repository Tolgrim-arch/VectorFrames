import json
from pathlib import Path

import pytest

from vectorframes import sfx
from vectorframes.sound import SoundDesign

REF = json.loads((Path(__file__).parent / "sfx_reference.json").read_text())


@pytest.mark.parametrize("name", sorted(REF))
def test_port_matches_original_engine(name):
    """Every 97th sample of the original TypeScript engine's render (float32), both channels."""
    L, R = sfx.render(sfx.preset(name))
    for ref, mine in zip(REF[name], (L[::97], R[::97]), strict=True):
        assert len(ref) == len(mine)
        assert max(abs(a - b) for a, b in zip(ref, mine)) < 2e-5


def test_presets_and_tweaks_are_deterministic():
    assert len(sfx.presets()) == 49
    a = sfx.render(sfx.preset("pop", seed=3, pitch=2))[0]
    assert a == sfx.render(sfx.preset("pop", seed=3, pitch=2))[0]
    assert a != sfx.render(sfx.preset("pop"))[0]
    long = sfx.render(sfx.preset("pop", length=2.0))[0]
    assert len(long) > len(sfx.render(sfx.preset("pop"))[0])


def test_limiter_ceiling():
    L, R = sfx.render(sfx.preset("explosion"))
    assert max(map(abs, L + R)) <= 0.99


def test_sound_design_alignment_and_ladder():
    sd = SoundDesign(1.5)
    sd.add(0.5, "whoosh", align="peak")
    sd.ladder([0.2, 0.4, 0.6], "pop")
    assert [c.tweaks["pitch"] for c in sd.cues[1:]] == [0, 2, 4]
    L, R = sd.render()
    assert len(L) == 72000 and max(map(abs, L)) <= 0.97
    peak = max(range(len(L)), key=lambda i: abs(L[i]) + abs(R[i]))
    assert peak > 0


def test_round_robin_variation():
    sd = SoundDesign(1.0)
    a, b = sd.add(0.1, "tick"), sd.add(0.3, "tick")
    assert a.tweaks == {} and b.tweaks["seed"] != 0
