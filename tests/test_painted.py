"""The painted style of person, flat hands and handmade finishes on chosen elements."""

import re
import xml.etree.ElementTree as ET

import pytest

from vectorframes import Composition, Ellipse, Group, Path, Rect, Scene, Text, colour, compile_hyperframes, keys
from vectorframes.character import FEELINGS, GESTURES, HANDS, Character, hand
from vectorframes.drawing import solid
from vectorframes.finish import FINISHES, VARIANTS, Finish
from vectorframes.painted import BOTTOMS, EXTRA2, FRINGES, HAIRS, SHOES, STANCES, TOPS2, Painted
from vectorframes.svgfile import illustration, moves, svg_text


def ok(*els, seconds=2.0):
    comp = illustration(*els, duration=seconds)
    comp.scenes[0].check_ids()
    for text in (svg_text(comp, 0.0), svg_text(comp, 1.2), svg_text(comp)):
        ET.fromstring(text)
    return comp


@pytest.mark.parametrize("i", range(max(len(GESTURES), len(HAIRS) + len(TOPS2))))
def test_every_option_is_drawn(i):
    pick = lambda options: options[i % len(options)]
    p = Painted("p", hair=pick(HAIRS), top=pick(TOPS2), bottom=pick(BOTTOMS), shoes=pick(SHOES), stance=pick(STANCES), extras=(pick(EXTRA2), EXTRA2[(i + 4) % len(EXTRA2)]), turn=(i % 3 - 1) * 0.6)
    ok(p.feel(pick(list(FEELINGS))).feel("happy", at=0.8).pose(pick(list(GESTURES)), at=0.5).gaze(1, 0, at=0.3).talk(1, 1.5).element(2.0))


@pytest.mark.parametrize("fringe", FRINGES)
def test_a_fringe_goes_with_any_hair(fringe):
    for k in range(0, len(HAIRS) - 1, 3):
        hair = HAIRS[(k + FRINGES.index(fringe)) % (len(HAIRS) - 1)]
        p = Painted("p", hair=hair, fringe=fringe, tips="#8f3f4a", turn=(k % 3 - 1) * 0.5)
        ok(p.element(1))
        assert p.traits["hair"] == f"{hair} {fringe}"


def test_a_braid_over_the_shoulder_is_in_front_of_the_chest():
    order = [e.id for e in Painted("p", hair="braid_shoulder").element(1).iter()]
    assert order.index("p_chest") < order.index("p_head_fall") < order.index("p_head")
    order = [e.id for e in Painted("p", hair="braid").element(1).iter()]
    assert order.index("p_head_back") < order.index("p_chest")


def test_hair_that_nobody_chose_does_not_hide_the_eyes():
    assert not {Painted(f"p{n}").fringe for n in range(80)} & {"cover", "cover_left", "cover_right"}
    assert Painted("p", hair="bun").fringe is None


def test_painted_says_its_options():
    for wrong, word in (({"hair": "mohawk"}, "bowl"), ({"fringe": "mullet"}, "curtain"), ({"hair": "none", "fringe": "messy"}, "short"), ({"top": "suit"}, "jacket"), ({"bottom": "kilt"}, "skirt"), ({"stance": "yoga"}, "easy"), ({"finish": "oil"}, "gouache")):
        with pytest.raises(ValueError, match=word):
            Painted("p", **wrong)
    assert "filter" not in svg_text(ok(Painted("p", finish=None).element(2)), 0)


def test_hands_are_flat_silhouettes():
    for h in HANDS:
        parts = [e for e in hand("h", h, "#e9b08a").iter() if not isinstance(e, Group)]
        assert {e.fill for e in parts} == {"#e9b08a"} and not any(e.stroke for e in parts)


def test_a_finish_belongs_to_its_element_only():
    text = svg_text(ok(Rect("clean"), Rect("rough", finish="gouache")), 0)
    assert text.count("<filter ") == 1 and 'filter="url(#rough_finish)"' in text
    with pytest.raises(ValueError, match="cutout"):
        Rect("r", finish="glitter")
    with pytest.raises(ValueError, match="grain"):
        Finish("chalk", sparkle=1)


def test_the_filter_covers_what_is_drawn_and_no_more():
    line = Path("l", d="M0 0H300", fill=None, stroke="#000000", stroke_width=8, finish="chalk")
    x, _, w, h = line._finish_box()
    assert x < -4 and x + w > 304 and h > 8                                    # a line has no area of its own, and must not vanish
    _, _, w, h = Group("g", children=[solid("s", "M0 0H100V100H0Z", "#d9573f")], finish="gouache")._finish_box()
    assert 100 < w < 180                                                       # the hidden part of a clip does not count
    x, _, w, h = Group("g", children=[Ellipse("e", rx=10, x=keys((0, 0), (2, 500)))], finish="gouache")._finish_box()
    assert x + w > 510                                                         # where it will go, too


def test_boiling_is_the_same_everywhere(tmp_path):
    f = Finish("handmade", seed=5)
    assert [f.seed_at(t) for t in (0, 0.3, 0.34, 0.7)] == [5, 5, 6, 7] and f.seed_at(VARIANTS / 3) == 5
    r = Rect("r", finish=f, fill=colour.colours((0, "#ff0000"), (1, "#0000ff")))
    comp = illustration(r, duration=2)
    assert moves(comp) and not moves(illustration(Rect("r", finish="gouache")))
    text = svg_text(comp)
    ET.fromstring(text)
    assert re.search(r'<animate attributeName="seed" values="5;6;7', text) and "</animate" not in text.split("seed")[0]
    compile_hyperframes(Composition(100, 100, 30, [Scene("a", 2, elements=[r])]), tmp_path)
    html = (tmp_path / "index.html").read_text().replace(" ", "")
    assert '"s":7' in html and '"h":1' in html


@pytest.mark.parametrize("kind", FINISHES)
def test_finishes_work_on_every_kind_of_element(kind):
    ok(Rect("a", finish=kind), Ellipse("b", finish=kind, blur=3), Text("c", text="hola", finish=kind), Path("d", d="M0 0H9V9Z", to="M0 0H9V20Z", morph=keys((0, 0), (1, 1)), finish=kind), Group("e", children=[Rect("f")], finish=kind))


def test_the_preview_moves_edges_as_much_as_a_browser():
    """resvg squares the scale of a displacement; a flat shape pushed 10 px must move 10 px."""
    pytest.importorskip("resvg_py")
    image = pytest.importorskip("PIL.Image")
    import io

    from vectorframes.preview import svg_png

    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="400" height="100"><filter id="f" filterUnits="userSpaceOnUse" x="0" y="0" width="400" height="100" color-interpolation-filters="sRGB"><feFlood flood-color="rgb(255,128,128)" result="n"/>'
           '<feDisplacementMap in="SourceGraphic" in2="n" scale="20" xChannelSelector="R" yChannelSelector="G"/></filter><g filter="url(#f)"><rect x="100" width="200" height="100"/></g></svg>')
    im = image.open(io.BytesIO(svg_png(svg))).convert("RGBA")
    assert 288 <= max(x for x in range(400) if im.getpixel((x, 50))[3] > 128) <= 291


def test_the_first_style_accepts_a_finish():
    assert "feDisplacementMap" in illustration(Character("a", finish="handmade").element(2), duration=2).frame_svg(1)


def test_a_finish_of_whole_pixels_is_not_sheared():
    """resvg pushed each row a pixel further when the region of the filter was as wide as whole pixels: legs in diagonal stripes in the previews."""
    import io

    from PIL import Image

    from vectorframes.preview import svg_png

    for x in (50.04, 50.29, 50.32, 50.79):
        f = Finish("gouache").svg("f", 0, (-11, -21, 124, 364))
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="380"><defs>{f}</defs><g transform="translate({x} 30)"><g filter="url(#f)"><rect x="10" y="10" width="81" height="300" fill="#800"/></g></g></svg>'
        inside = Image.open(io.BytesIO(svg_png(svg))).convert("RGBA").split()[3].crop((75, 60, 125, 320))
        assert inside.getextrema()[0] > 200, x
