"""kinetic: living backgrounds, big type, joins, the open shutter, and the sound that comes from the picture."""

import json
from itertools import pairwise
from pathlib import Path as File

import pytest

from vectorframes import Composition, Rect, Scene, kinetic
from vectorframes.align import Word
from vectorframes.animation import keys
from vectorframes.captions import caption_elements
from vectorframes.composition import compile_hyperframes
from vectorframes.kinetic import Hit, backdrop, balloon, flip, heard, hits, join, letters, mosaic, odometer, punch_in, type_wall

ROOT = File(__file__).parents[1]


def box(id, **kw):
    return Rect(id, w=200, h=200, fill="#ff0000", **kw)


def pair():
    return [Scene("a", 2, background="#112233", elements=[box("one", x=540, y=900)]), Scene("b", 3, background="#445566", elements=[box("one", x=540, y=900)])]


@pytest.mark.parametrize("make", [
    lambda: backdrop("k", "burst"), lambda: backdrop("k", "dots"), lambda: backdrop("k", "grid"), lambda: backdrop("k", "waves"), lambda: backdrop("k", "stripes"),
    lambda: type_wall("k", "HOLA", 0.1), lambda: odometer("k", "4.523", 0.1, dur=0.8), lambda: balloon("k", "POP", 0.1), lambda: mosaic("k", [0.1, 0.9]),
    *(lambda by=by: letters("k", "HOLA", 0.1, by=by, leave=1.6) for by in ("arc", "drop", "spin", "stretch", "rush"))])
def test_every_piece_draws_and_changes(make):
    e = make()
    assert len({e.to_svg(t, "") for t in (0.15, 0.25, 0.4)}) == 3


def test_names_that_do_not_exist_are_refused():
    with pytest.raises(ValueError):
        backdrop("k", "snow")
    with pytest.raises(ValueError):
        letters("k", "HOLA", 0, by="teleport")
    with pytest.raises(ValueError, match="whip"):
        join(pair(), "dissolve")


@pytest.mark.parametrize("kind", ["whip:left", "whip:right", "whip:up", "whip:down", "push", "zoom", "zoom:300,400", "flood", "flood:300,400", "wipe", "cut"])
def test_a_join_keeps_the_lengths_and_is_heard(kind, tmp_path):
    comp = Composition(scenes=join(pair(), kind), shutter=0.8)
    assert [s.duration for s in comp.scenes] == [2, 3]
    assert compile_hyperframes(comp, tmp_path).exists()                         # no id twice
    assert [h.at for h in hits(comp) if 1.9 < h.at < 2.4] if kind != "cut" else not hits(comp)


def test_a_join_leaves_the_scene_as_it_was_far_from_the_cut():
    from vectorframes.preview import frame_png

    plain, joined = (Composition(scenes=s) for s in (pair(), join(pair(), "whip:left")))
    for t in (0.5, 4.0):
        assert frame_png(plain, t) == frame_png(joined, t)
    assert frame_png(plain, 1.95) != frame_png(joined, 1.95)


def test_a_join_needs_room():
    with pytest.raises(ValueError, match="lasts less"):
        join([Scene("a", 0.3), Scene("b", 2)], "zoom")


def test_a_piece_is_heard_when_it_strikes_in_the_seconds_of_the_video():
    a, b = pair()
    heard(b.elements[0], Hit(0.5, "thump", 200))
    (h,) = hits(Composition(scenes=[a, b]))
    assert (h.at, h.kind, h.x) == (2.5, "thump", 200)


def test_blows_to_a_scene():
    a, _ = pair()
    flip(a, (1.0, "#00ff00"))
    punch_in(a, (0.5, 1.5, 540, 900), (1.4, 1))
    assert len(hits(Composition(scenes=[a]))) == 3
    with pytest.raises(ValueError, match="edge"):
        punch_in(a, (0.5, 0.8))
    with pytest.raises(ValueError, match="before the last"):
        punch_in(a, (0.5, 1.3), (0.6, 1))


def test_the_shutter_opens_only_for_what_moves():
    a = Scene("a", 2, elements=[box("m", y=900, x=keys((0, 100), (1, 100), (1.3, 1000, "linear")))])
    sharp, open_ = Composition(scenes=[a]), Composition(scenes=[a], shutter=0.8)
    assert sharp.exposures(1.15) == [1.15] and open_.exposures(0.5) == [0.5]
    seen = open_.exposures(1.15)
    assert len(seen) > 3 and seen == sorted(seen) and seen[-1] - seen[0] == pytest.approx(0.8 / 30, abs=1e-6)


def test_the_words_to_come_are_seen_dimmed():
    words = [Word("hola", 0.0, 0.4), Word("mundo", 0.5, 0.9)]
    early = "".join(e.to_svg(0.1, "") for e in caption_elements(words, "kinetic"))
    assert "mundo" in early


def test_the_sound_comes_from_the_picture():
    pytest.importorskip("numpy")
    from vectorframes.kinetic_sound import KINDS, score
    from vectorframes.sound import SoundDesign

    for make, *_ in KINDS.values():
        left, right = make(0.4)
        assert len(left) == len(right) > 100 and 0.01 < max(abs(left).max(), abs(right).max()) <= 1.01
    comp = Composition(scenes=join(pair(), "whip:left"))
    design = SoundDesign(comp.duration)
    assert len(score(design, comp)) == len(hits(comp)) == 1
    with pytest.raises(ValueError, match="no sound"):
        score(design, [Hit(0.1, "moo")])


def test_it_works_on_a_film_made_from_a_storyboard(tmp_path):
    from vectorframes.storyboard import Storyboard

    words = [Word(w, 0.5 * i, 0.5 * i + 0.4) for i, w in enumerate(["uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho"])]
    (tmp_path / "storyboard.md").write_text('### Scene 1 — one · "uno"\n- Transition: cut\n\n### Scene 2 — two · "cinco"\n- Transition: cut\n', encoding="utf-8")
    board = Storyboard.load(tmp_path / "storyboard.md", words)
    board.scene("one")(lambda s: [box("x")])
    board.scene("two")(lambda s: [box("x")])
    comp = board.build()
    before = comp.duration
    comp.scenes, comp.shutter = join(comp.scenes, "zoom"), 0.8
    assert comp.duration == before and hits(comp)
    assert compile_hyperframes(comp, tmp_path / "out").exists()


def test_the_example_compiles_and_never_rests():
    from vectorframes.cli import load

    comp = load(str(ROOT / "examples" / "kinetic.py"))
    at = [0.0, *(h.at for h in hits(comp)), comp.duration]
    assert max(b - a for a, b in pairwise(at)) < 1.5              # something is heard at least that often
    assert json.loads((ROOT / "examples" / "kinetic_words.json").read_text(encoding="utf-8"))
    assert kinetic.JOINS
