"""The giant tools: the point is where the line is, what is rubbed out is gone, what is attracted arrives, and the hand never lets the tool slip."""

import math
from itertools import pairwise

import pytest

from vectorframes import (
    BigEraser,
    BigHand,
    BigLens,
    BigMagnet,
    BigPencil,
    Composition,
    Ellipse,
    Group,
    Path,
    Rect,
    Scene,
    Text,
    compile_hyperframes,
    keys,
)
from vectorframes.bighand import ARMS
from vectorframes.bigtools import part, scribble
from vectorframes.handwriting import GLYPHS, strokes, width
from vectorframes.pathmath import bounds, flatten, point_at
from vectorframes.svgfile import svg_text

WORD = lambda: Text("w", text="MITO", x=540, y=900, size=200, fill="#d9553f")
TOOLS = {
    "pencil": lambda **k: BigPencil("t", **k).write("SÍ", 540, 900, at=1).leave(),
    "eraser": lambda **k: BigEraser("t", **k).erase(WORD(), at=1).leave(),
    "magnet": lambda **k: BigMagnet("t", **k).move(540, 700, at=0.2).pull(WORD(), at=1).leave(),
    "lens": lambda **k: BigLens("t", WORD(), **k).look(at=1).leave(),
}


@pytest.mark.parametrize("arm", ARMS)
@pytest.mark.parametrize("name", TOOLS)
def test_in_any_hand_it_comes_and_goes_and_never_slips(name, arm):
    tool = TOOLS[name]()
    hand = BigHand("h", arm=arm).use(tool)
    scene = Scene("s", 5, elements=[hand.element(5)])
    scene.check_ids()
    out = lambda p: p[0] < -100 or p[1] < -100 or p[0] > 1180 or p[1] > 2020
    assert out(tool.where(0)) and out(tool.where(tool.end))
    for k in range(150):
        t = k / 30
        assert math.dist(hand.where(t), tool.where(t)) == pytest.approx(tool.grip * tool.size)
        assert hand._turn(t) == pytest.approx(tool.turn(t) - hand.sign * tool.lean)
    assert all(math.dist(tool.where(k / 30), tool.where((k + 1) / 30)) < 330 for k in range(150))


@pytest.mark.parametrize("name", TOOLS)
def test_alone_it_draws_itself_once(name, tmp_path):
    comp = Composition(scenes=[Scene("s", 5, elements=[TOOLS[name]().element(5)])])
    assert compile_hyperframes(comp, tmp_path).is_file()
    assert "animate" in svg_text(comp)


def test_the_line_ends_under_the_point():
    p = BigPencil("p").draw("M200 500L800 500L800 900M300 1200L700 1300", at=1, dur=1.5)
    for m in p._marks:
        for k in range(1, 40):
            t = m.draw.keys[0].t + (m.draw.keys[1].t - m.draw.keys[0].t) * k / 40
            assert math.dist(point_at(m.d, m.draw.value(t))[:2], p.where(t)) < 1.5


def test_scribbling_covers_the_box():
    for box in ((100, 100, 900, 300), (100, 100, 300, 900), (0, 0, 40, 30)):
        d, rhythm = scribble(box, 100)
        pts = flatten(d)[0]
        for x in range(box[0], box[2] + 1, 20):
            for y in range(box[1], box[3] + 1, 10):
                assert min(math.dist((x, y), p) for p in pts) <= 62
        assert rhythm(0) == 0 and rhythm(1) == pytest.approx(1) and all(rhythm(a / 50) <= rhythm((a + 1) / 50) for a in range(50))


def pixel(comp, t, x, y):
    image = pytest.importorskip("PIL.Image")
    pytest.importorskip("resvg_py")
    import io

    from vectorframes.preview import frame_png

    return image.open(io.BytesIO(frame_png(comp, t))).convert("RGB").getpixel((x, y))


def test_the_eraser_removes_over_any_background_and_only_there():
    e = BigEraser("e").erase(Rect("r", x=540, y=900, w=700, h=240, fill="#d9553f"), at=0.8, dur=1, box=(190, 780, 500, 1020)).leave()
    comp = Composition(scenes=[Scene("s", 4, background="#ffffff", elements=[Rect("half", x=250, y=900, w=200, h=600, fill="#3f6f9a"), e.element(4)])])
    assert pixel(comp, 0.2, 300, 900) == (217, 85, 63) == pixel(comp, 3.9, 800, 900)
    assert pixel(comp, 3.9, 300, 900) == (63, 111, 154) and pixel(comp, 3.9, 400, 900) == (255, 255, 255)


def test_a_mask_shows_and_a_hole_removes_while_they_move():
    dot = lambda: Ellipse("d", x=keys((0, 100), (1, 500, "linear")), y=100, rx=60)
    for k, there, gone in (("mask", (255, 0, 0), (255, 255, 255)), ("hole", (255, 255, 255), (255, 0, 0))):
        comp = Composition(600, 200, 30, [Scene("s", 2, background="#ffffff", elements=[Group("g", children=[Rect("r", x=300, y=100, w=600, h=200, fill="#ff0000")], **{k: dot()})])])
        assert pixel(comp, 1.5, 500, 100) == there and pixel(comp, 1.5, 100, 100) == gone and pixel(comp, 0, 100, 100) == there
    with pytest.raises(ValueError, match="mask and a hole"):
        Group("g", mask=dot(), hole=dot())


def test_attracted_things_arrive_together_without_jumps_and_fall():
    els = [Rect(f"r{i}", x=150 + 190 * i, y=1400, w=120, h=120) for i in range(5)]
    m = BigMagnet("m", x=540, y=600).pull(*els, at=0.5).move(300, 500).drop(fall=400)
    for s in m._things:
        rows = [m._placed(s, k / 60) for k in range(240)]
        assert rows[0][:2] == s.c and all(math.dist(a[:2], b[:2]) < 130 for a, b in pairwise(rows))
        assert math.dist(m._placed(s, m._on[0][1] + 0.6)[:2], m.where(m._on[0][1] + 0.6)) < 420
        assert rows[-1][1] == pytest.approx(rows[int(s.loose[0] * 60)][1] + 400, abs=12) and rows[-1][2] == 0
    away = BigMagnet("n", x=540, y=600).push(Rect("q", x=540, y=900), at=0.5)
    assert away._placed(away._things[0], 1.6)[1] > 2020


def test_the_glass_enlarges_around_its_centre():
    lens = BigLens("l", Rect("r", x=540, y=900, w=40, h=40, fill="#ff0000"), x=500, y=900, zoom=3, paper="#ffffff")
    comp = Composition(scenes=[Scene("s", 1, background="#ffffff", elements=[lens.element(1)])])
    red = lambda x: pixel(comp, 0.5, x, 900)[0] > 200 > pixel(comp, 0.5, x, 900)[1]
    assert red(620) and red(570) and not red(540) and not red(690)                # its centre, 40 px away, is seen at 120


def test_the_hand_takes_it_from_the_table_and_lets_it_go():
    p = BigPencil("p", x=800, y=1500, tilt=60).draw("M300 600H700", at=2.5, dur=0.6)
    h = BigHand("h", arm="right").use(p, at=1.2, until=p.end + 0.3).leave()
    h.element(5)
    assert math.dist(h.where(1.2), p.held_at(1.2)) < 1 and h.where(5)[0] > 1200 and p.where(5) == (700, 600)
    assert all(math.dist(h.where(k / 30), h.where((k + 1) / 30)) < 260 and abs(h._turn(k / 30) - h._turn((k + 1) / 30)) < 12 for k in range(150))


def test_what_was_drawn_can_be_rubbed_out():
    p = BigPencil("p").draw("M300 600H700", at=0.8)
    e = BigEraser("e").erase(p.sheet(), at=2)
    Scene("s", 4, elements=[e.element(4), p.element(4)]).check_ids()


def test_writing():
    for ch in GLYPHS:
        x0, y0, x1, y1 = bounds(GLYPHS[ch])
        assert -8 <= x0 and x1 <= 96 and -20 <= y0 and y1 <= 118
    assert flatten(strokes("¿Qué ñu 100 %?")) and width("II", 100) < width("MM", 100)
    x0, _, x1, _ = bounds(strokes("GRATIS", 540, 900, 200, loose=0))
    assert (x0 + x1) / 2 == pytest.approx(540, abs=8) and x1 - x0 == pytest.approx(width("GRATIS", 200), abs=12)
    x0, _, x1, _ = BigPencil("p").write("UNA FRASE MUY LARGA", 540, 900, 300)._box
    assert x0 > 40 and x1 < 1040
    with pytest.raises(ValueError, match="cannot write"):
        strokes("漢字")


def test_errors_say_what_to_do():
    lone = lambda: BigPencil("p").draw("M0 0H500", at=1)
    for call, says in ((lambda: BigHand("h").use(BigPencil("p")), "orders before"), (lambda: BigPencil("p").underline(), "drawn nothing"), (lambda: BigPencil("p").element(1), "never comes in"),
                       (lambda: BigMagnet("m").pull(Rect("r")), "not come in"), (lambda: BigMagnet("m", x=1, y=1).drop(), "nothing on the poles"), (lambda: BigLens("l"), "something to look at"),
                       (lambda: lone().draw("M900 900H950", at=1.1), "busy until"), (lambda: lone().leave().move(1, 1), "already left"), (lambda: BigPencil("p", x=3), "give x and y"),
                       (lambda: BigHand("h").use(lone()).move(1, 1), "until=seconds"), (lambda: BigHand("h", arm="top").use(BigPencil("p", x=5, y=5, tilt=180)), "break its wrist")):
        with pytest.raises(ValueError, match=says):
            call()
    p = lone()
    BigHand("h").use(p)
    with pytest.raises(ValueError, match="add only h.element"):
        p.element(2)


def test_ids_of_the_enlarged_copy_do_not_clash():
    page = Group("g", children=[Rect("a"), Path("b", d="M0 0H9")], clip=Rect("c"), x=500, y=500)
    Scene("s", 2, elements=[BigLens("l", page, inside=[Rect("only", x=500, y=500)]).look(at=1).element(2)]).check_ids()


def test_the_last_words_of_a_line_go_and_the_others_stay():
    line = Text("w", text="Tu juego es tuyo para siempre", x=540, y=900, size=66, fill="#000000")
    x0, y0, x1, y1 = part(line, "PARA SIEMPRE")
    full, last = (BigEraser("e").erase(line, words="para siempre", at=1, dur=1).leave(at=2.1) for _ in range(2))
    comp = Composition(scenes=[Scene("s", 5, background="#ffffff", elements=[full.element(5)])])
    dark = lambda t, a, b: any(pixel_row(comp, t, a, b, y) for y in range(round(y0), round(y1), 4))
    assert dark(0.1, x0, x1) and not dark(4.9, x0 - 2, x1 + 10) and dark(4.9, x0 - 60, x0 - 18)
    assert line.id == last._done[0].children[0].id
    with pytest.raises(ValueError, match="does not say"):
        part(line, "nunca")


def pixel_row(comp, t, a, b, y):
    from io import BytesIO

    from PIL import Image

    from vectorframes.preview import frame_png
    im = ROWS.setdefault((id(comp), t), None) or Image.open(BytesIO(frame_png(comp, t))).convert("L")
    ROWS[(id(comp), t)] = im
    return min(im.getpixel((x, y)) for x in range(round(a), round(b))) < 128


ROWS = {}


def test_the_example_of_the_skill_runs(tmp_path):
    import re
    from pathlib import Path as File

    from vectorframes.cli import load
    md = (File(__file__).parents[1] / ".claude/skills/vf-giant-props/SKILL.md").read_text(encoding="utf-8")
    f = tmp_path / "example.py"
    f.write_text(re.search(r"## A complete file.*?```python\n(.*?)```", md, re.DOTALL)[1], encoding="utf-8")
    load(str(f)).frame_svg(2)
