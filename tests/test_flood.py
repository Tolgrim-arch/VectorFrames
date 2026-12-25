"""Water in a lit place: it covers what is under it in both painters, rises, wets the characters, and carries things."""

import pytest

from vectorframes import Composition, Rect, Scene
from vectorframes.animation import keys
from vectorframes.composition import compile_hyperframes
from vectorframes.placeview import browser, shot
from vectorframes.scenery import scenery


def street(level, **kw):
    return scenery("quiet-street", "noon").flood(level, **kw)


def test_only_what_comes_out_of_the_water_is_painted():
    from vectorframes.place_water import surface
    from vectorframes.places import _Eye

    p = street(0.6)
    out = surface(p, _Eye(p.space, (0, 0, 0, 0, 1)), p.sheets, 0.0)
    assert min(y for s in out for face, _ in s.body for _, y, _ in face) == pytest.approx(0.6)
    assert p.water.color in p.painted().to_svg(0, "") or p.light.lit(p.water.color) in p.painted().to_svg(0, "")
    assert surface(street(0), _Eye(p.space, (0, 0, 0, 0, 1)), p.sheets, 0.0) is p.sheets
    with pytest.raises(ValueError, match="eye of the camera"):
        street(1.6).painted()


def test_the_state_of_a_page_says_the_level_and_the_time_last(tmp_path):
    p = street(keys((0, 0), (2, 0.8, "linear"))).stand(Rect("man", y=-330, w=200, h=660, fill="#d9553f"), 0, 4)
    layer = p.element("p", 2.0).children[0]
    assert layer._state(1.0).split()[-2:] == ["0.4", "1"]
    whole = lambda index: index.read_text(encoding="utf-8") + "".join(f.read_text(encoding="utf-8") for f in index.parent.glob("js/*.js"))      # a heavy place is a file next to the page
    page = whole(compile_hyperframes(Composition(scenes=[Scene("s", 2.0, elements=[p.element("p", 2.0)])]), tmp_path))
    assert '"water":{' in page and page.count('class="vf-place"') == 2         # one over the character: the water before it
    assert '"water":{' not in whole(compile_hyperframes(Composition(scenes=[Scene("s", 1.0, elements=[scenery("quiet-street", "noon").element("p", 1.0)])]), tmp_path))


def test_a_thing_lies_on_the_floor_until_the_water_lifts_it():
    p = street(keys((0, 0), (4, 0.8, "linear")), swell=0.0).afloat(Rect("crate", y=-50, w=100, h=100, fill="#c98a5e"), 0.5, 4, 0.4, height=100)
    f = p.figures[-1]
    assert f.y.value(0) == f.y.value(0.4) == 0 and f.y.value(4) == pytest.approx(0.7)
    assert f.who.rotation.value(0.4) == 0 and any(abs(f.who.rotation.value(3 + k / 10)) > 1 for k in range(9))


@pytest.mark.skipif(browser() is None, reason="no browser")
def test_the_page_paints_the_water():
    import io

    Image = pytest.importorskip("PIL.Image")
    see = lambda p: Image.open(io.BytesIO(shot(Composition(scenes=[Scene("s", 1.0, background="#000000", elements=[p.element("p", 1.0)])]), 0.5))).convert("RGB")
    dry, wet = see(scenery("quiet-street", "noon")), see(street(0.5))
    assert dry.crop((0, 0, 1080, 600)).tobytes() == wet.crop((0, 0, 1080, 600)).tobytes()          # the sky is the same
    red, _, blue = wet.crop((300, 1500, 800, 1800)).resize((1, 1)).getpixel((0, 0))
    assert blue > red + 20
