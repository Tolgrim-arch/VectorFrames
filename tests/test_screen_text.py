"""On-screen text: long quotes stay readable, quotes inside a text survive, a scene can place its own."""

import pytest

from vectorframes import Rect, Storyboard
from vectorframes.align import Word
from vectorframes.elements import Text
from vectorframes.storyboard import StoryboardError, parse

WORDS = [Word("uno", 0.0, 0.4), Word("dos", 0.5, 1.0)]


def _texts(label: str, **style):
    md = f'### Scene 1 - a\n- Picture: x\n- Text: "{label}" on "uno" (top)\n'
    board = Storyboard(parse(md), WORDS)

    @board.scene("a")
    def a(s):
        s.text_style.update(style)
        return [Rect("bg", w=10, h=10)]

    comp = board.build(captions=None, text_style={"size": 80})
    return [e for top in comp.scenes[0].elements for e in top.iter() if isinstance(e, Text)]


def test_a_long_text_is_set_in_lines_instead_of_shrinking():
    rows = _texts("una cita larga que no cabe de ninguna manera en una sola línea de la pantalla")
    assert len(rows) > 1
    assert {r.size for r in rows} == {80}
    assert [r.y for r in rows] == sorted({r.y for r in rows})


def test_quotes_inside_a_text_are_part_of_it():
    assert " ".join(r.text for r in _texts("«…buscan mundos…» Andrew Wilson, 2025")) == "«…buscan mundos…» Andrew Wilson, 2025"
    assert " ".join(r.text for r in _texts("EA: ve «mayores oportunidades»")) == "EA: ve «mayores oportunidades»"


def test_a_scene_sets_its_own_text_and_a_second_level():
    rows = _texts("Cita Ana, 2025", note="Ana", note_size=40)
    assert [(r.text, r.size) for r in rows] == [("Cita", 80), ("Ana, 2025", 40)]
    with pytest.raises(StoryboardError, match="is not in its text"):
        _texts("Cita", note="Ana")


def test_the_y_of_a_scene_wins_over_the_place_in_the_storyboard():
    def y(place, **style):
        board = Storyboard(parse(f'### Scene 1 - a\n- Picture: x\n- Text: "hola" on "uno" ({place})\n'), WORDS)

        @board.scene("a")
        def a(s):
            s.text_style.update(style)
            return [Rect("bg", w=10, h=10)]

        return next(e.y for e in board.build(captions=None, text_style={"y": 300}).scenes[0].elements if e.id == "vf_text0")

    assert (y("top"), y("center"), y("bottom")) == (300, 700, 1000)
    assert [y(p, y=1450) for p in ("top", "center", "bottom")] == [1450] * 3
