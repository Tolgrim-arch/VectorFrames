"""What TikTok, Reels and Shorts cover: nothing that has to be read may be there, and the tool puts its own texts where it is free."""

import runpy
from pathlib import Path

import pytest

from vectorframes import Composition, Scene, Text
from vectorframes import platforms as p
from vectorframes.align import Word
from vectorframes.captions import PRESETS, caption_elements
from vectorframes.layout import check_layout, text_boxes

ROOT = Path(__file__).parent.parent
SAID = [Word(w, 0.4 * i, 0.4 * i + 0.38) for i, w in enumerate(["Los", "subtítulos", "extraordinariamente", "largos", "de", "PixelRestore", "tampoco", "pueden", "quedar", "debajo", "de", "los", "comentarios"])]


def test_the_free_part_is_free_in_the_three():
    x0, y0, x1, y1 = p.SAFE
    for app in p.APPS:
        z = p.ZONES[app]
        assert x0 >= z.left and x1 <= z.right and y0 >= z.top and y1 <= z.bottom, app
        assert not z.rail or (p.RAIL[0] <= z.rail[0] and p.RAIL[1] <= z.rail[1])


@pytest.mark.parametrize(("box", "what"), [((200, 400, 900, 500), None), ((200, 1500, 700, 1600), "description"), ((200, 100, 700, 200), "tabs"), ((600, 1000, 900, 1080), "buttons"),
                                           ((600, 700, 900, 780), None), ((20, 700, 400, 780), "edge"), ((200, 1000, 700, 1080), None)])
def test_what_covers_a_box(box, what):
    assert p.hidden(box) == what
    assert p.hidden(tuple(q / 3 for q in box), 360, 640) == what


@pytest.mark.parametrize("style", [*PRESETS, "vecinos", "vector-irasutoya"])
def test_captions_go_where_they_are_seen(style):
    options = runpy.run_path(str(ROOT / "styles" / style / "look.py"))["CAPTION_OPTIONS"] if style not in PRESETS else {}
    els = caption_elements(SAID, style if style in PRESETS else "clean", until=6, **options)
    seen = 0
    for k in range(60):
        for b in text_boxes(els, k / 10):
            if abs({q.id: q.px for q in text_boxes(els, k / 10 + 0.04)}.get(b.id, 0) - b.px) > 0.5:       # a word that lands is larger for an instant
                continue
            seen += 1
            assert p.hidden((b.x0, b.y0, b.x1, b.y1), slack=12) is None, (style, b)
            assert b.px > 40, (style, b)
    assert seen > 40


def test_a_caption_over_the_buttons_is_centred_and_one_beside_them_is_not():
    x = lambda **o: caption_elements(SAID, "clean", **o)[0].x
    assert x(y=700) == 540 and x() == 450 and x(x=400) == 400


def test_each_scene_answers_for_its_own_texts():
    """Two scenes with a text of the same id: the good one used to hide the bad one."""
    text = lambda y: Text("title", text="hola", x=500, y=y, size=80, fill="#ffffff")
    comp = Composition(scenes=[Scene("good", 2, elements=[text(600)]), Scene("bad", 1, elements=[text(1500)]), Scene("fine", 2, elements=[text(500)])])
    found = check_layout(comp, pixels=False)
    assert len(found) == 1 and "scene bad" in found[0] and "description" in found[0]


def test_a_square_video_has_no_interface_on_top():
    comp = Composition(width=1080, height=1080, scenes=[Scene("s", 1, elements=[Text("t", text="hola", x=540, y=1000, size=80, fill="#ffffff")])])
    assert check_layout(comp, pixels=False) == []


def test_the_signs_of_a_video_on_the_beat():
    pytest.importorskip("numpy")
    from vectorframes.pulse import Pulse
    from vectorframes.pulse.clock import Clock

    v = Pulse(Clock(120, 4), None)
    v.sign(0, 8, ["¿CÓMO CORTA?"])
    v.draw(lambda c, t: None)
    assert v.covered() == []
    v.sign(8, 12, ["MUY ABAJO"], y=520)
    v.sign(12, 16, ["MUY ARRIBA"], y=30)
    found = v.covered()
    assert len(found) == 2 and "MUY ABAJO" in found[0] and "MUY ARRIBA" in found[1]


def test_safe_shows_a_picture_inside_each_app(tmp_path, capsys):
    pytest.importorskip("resvg_py")
    image = pytest.importorskip("PIL.Image")
    from vectorframes.cli import main

    image.new("RGB", (540, 960), "#336699").save(tmp_path / "a.png")
    assert main(["safe", str(tmp_path / "a.png")]) == 0
    assert image.open(tmp_path / "a_apps.png").height > 2800 and "a_apps.png" in capsys.readouterr().out
    image.new("RGB", (960, 540)).save(tmp_path / "b.png")
    assert main(["safe", str(tmp_path / "b.png")]) == 2 and "9:16" in capsys.readouterr().err
