"""Energy and magic: doors that open, bring, take and lead to the next scene; auras in the depth of a place; lines that leave free what matters; passages without a cut; and their sound."""

import io
import math
import re

import pytest
from PIL import Image

from vectorframes import Composition, Group, Rect, Scene, composition, energy
from vectorframes.animation import keys
from vectorframes.composition import compile_hyperframes
from vectorframes.irasuto import Irasuto
from vectorframes.magic import JUMP, PASSAGES, magic, passage
from vectorframes.places import Camera
from vectorframes.placeview import browser, shots
from vectorframes.scenery import scenery
from vectorframes.shaders import retimed
from vectorframes.sound import SoundDesign
from vectorframes.weather import weather


def page(elements, out, dur=3.0):
    """The page of the video; it refuses two elements with one id."""
    return compile_hyperframes(Composition(scenes=[Scene("s", dur, elements=elements)]), out).read_text(encoding="utf-8")


ana = lambda: Irasuto("ana", hair="ponytail", top="hoodie")
ids = lambda elements: [e.id for top in elements for e in top.iter()]


def named(elements, id):
    return next(e for top in elements for e in top.iter() if e.id == id)


# ---- names
def test_energies_auras_and_lines_answer_in_both_languages():
    assert energy.tone("Dorado") == energy.tone("gold") and energy.tone("púrpura") == energy.TONES["violet"][0]
    assert energy.tone("#38c0ff").body.lower() == "#38c0ff"
    assert [energy.aura_kind(k) for k in ("poder", "calma", "oscura")] == ["power", "calm", "dark"]
    assert [energy.line_kind(k) for k in ("foco", "hipervelocidad", "correr", "caída")] == ["focus", "warp", "run", "fall"]
    for table, at in ((energy.TONES, 1), (energy.AURAS, 0), (energy.LINES, 0)):
        names = [n for k, row in table.items() for n in (k, *row[at])]
        assert len(names) == len(set(names))


@pytest.mark.parametrize("wrong", [lambda: magic("plaid"), lambda: magic().aura("sad"), lambda: magic().lines("wavy"), lambda: magic().motes("explode"), lambda: passage("fade", [], [], 3)])
def test_a_wrong_name_says_which_ones_there_are(wrong):
    with pytest.raises(ValueError, match="use|there are"):
        wrong()


# ---- doors
def test_a_door_opens_and_closes_at_its_seconds():
    wide, tall = energy.opening(1.0, 3.0)
    assert wide.value(0.9) == tall.value(0.9) == 0
    assert wide.value(1.2) < tall.value(1.2), "first a slit"
    assert wide.value(2.5) == pytest.approx(1, abs=0.02) and wide.value(3.0 + energy.CLOSING) == pytest.approx(0, abs=0.01)
    assert energy.opening(None, None)[0].value(0) == pytest.approx(1)


def test_who_comes_out_lands_on_its_spot_and_stays():
    place, hero = scenery("forest", "night"), ana()
    magic().portal((0.75, 6.6), at=0.5).bring(hero, (-0.45, 4.4), at=1.5).over(place, 3.0)
    f = place.figures[-1]
    where = lambda t: (f.x.value(t), f.z.value(t), f.y.value(t))
    assert where(1.5)[:2] == pytest.approx((0.75, 6.54)) and where(1.5 + JUMP) == pytest.approx((-0.45, 4.4, 0)) == where(2.9)
    assert where(1.5 + JUMP / 2)[2] > 0.5                                       # through the air
    seen = f.who.element(3.0).opacity
    assert seen.value(1.4) == 0 and seen.value(2.5) == 1


def test_a_door_that_cannot_do_it_says_why():
    with pytest.raises(ValueError, match="closed"):
        magic().portal((0, 6), at=1.0).bring(ana(), (0, 4), at=1.1)
    with pytest.raises(ValueError, match="farther"):
        magic().portal((0, 4), at=0.2).bring(ana(), (0, 5), at=1.0).over(scenery("forest", "night"), 3)
    with pytest.raises(ValueError, match="metres"):
        magic().portal((540, 1500)).magic.over(scenery("forest", "night"), 3)
    with pytest.raises(ValueError, match="until"):
        magic().portal((0, 6), until=2, to=[])
    with pytest.raises(TypeError, match="Group"):
        magic().portal((0, 6)).take(Rect("r", x=keys((0, 0), (1, 5)), y=0, w=1, h=1), at=1)


def test_a_door_drinks_a_word_and_gives_another():
    card = lambda id: Rect(id, x=300, y=400, w=300, h=120)
    out = magic().portal((540, 1500), at=0.2).take(card("old"), at=1.0).portals[0].give(card("new"), at=1.6).around(3.0)
    old, new = named(out, "portal0_fly0"), named(out, "portal0_fly1")
    assert (old.x.value(0.5), old.y.value(0.5), old.opacity.value(0.5), new.opacity.value(1.5)) == pytest.approx((300, 400, 1, 0))
    assert old.opacity.value(2.01) == 0 and (new.x.value(2.5), new.y.value(2.5), new.scale_x.value(2.5)) == pytest.approx((300, 400, 1))


@pytest.mark.parametrize("lit", [True, False])
def test_a_door_to_the_next_scene_ends_exactly_as_it_begins(lit, tmp_path):
    """At the cut, a point of the next scene is where it will be, and at its second 0."""
    clock = Rect("clock", x=keys((0, 200), (1, 700)), y=300, w=80, h=80)
    m = magic("blue").lines("warp", at=1.2)
    m.portal((0.5, 6.0) if lit else (640, 1500), at=0.2, to=[clock])
    out = m.over(scenery("desert", "noon"), 3.0) if lit else m.around(3.0, Rect("bg", x=540, y=960, w=1080, h=1920))

    def where(t):
        """The matrix down to the thing: x, y, scale."""
        def walk(e, x, y, k):
            v = lambda a, d: d if a is None else a.value(t) if hasattr(a, "value") else a
            x, y = x + k * v(e.x, 0), y + k * v(e.y, 0)
            if e.id.startswith("clock"):
                return x, y, k
            k *= v(e.scale_x, 1)
            kids = [*getattr(e, "children", [])]
            for layer in getattr(e, "layers", []) or []:
                kids += getattr(layer, "things", [])
            return next((r for c in kids if (r := walk(c, x, y, k))), None)
        return next((r for e in out if (r := walk(e, 0.0, 0.0, 1.0))), None)

    if not lit:
        assert where(3.0) == pytest.approx((200, 300, 1), abs=1.5)
    whole = named(out, "magic_all")
    door = m.portals[0].mouth
    assert door(2).value(3.0) > 540 * math.sqrt(2) * 0.98 and door(3).value(3.0) > 960 * math.sqrt(2) * 0.98, "its corners are out of the picture"
    assert whole.scale_x.value(1.0) == pytest.approx(1, abs=0.02)
    lines = next(e for e in out if e.id == "lines0")
    assert lines not in whole.children, "lines do not grow with the picture"
    assert "clock_next" in page(out, tmp_path)


# ---- in a place, and over a drawing
def test_everything_works_in_a_lit_place_in_both_painters(tmp_path):
    hero, m = ana(), magic("gold")
    place = scenery("quiet-street", "afternoon").stand(hero, 0.0, 4.6, 1.6)
    lamps = len(place.lamps)
    m.aura("power", at=0.3, on=hero).motes("swirl", on=hero, n=20).motes("rise", n=20).lines("focus", at=0.3, on=hero)
    out = m.over(place, 2.0, Camera(zoom=keys((0, 1), (2, 1.1))))
    assert len(place.lamps) == lamps + 1, "the aura lights the place"
    assert len(set(ids(out))) == len(ids(out)) and "vf-place" in page(out, tmp_path, 2.0)
    assert "aura0" in out[0].to_svg(1.0, "")


def test_it_goes_with_a_weather():
    storm = weather("storm", "night", strikes=(1.0,))
    out = magic("violet").portal((0.5, 6), at=0.2).magic.over(scenery("tokyo-street", storm.light), 2.0, weather=storm)
    assert len(out) > 1 and "portal0" in out[0].to_svg(1.0, "")


def test_in_a_flat_scene_the_aura_goes_around_the_thing_and_the_background_stays_behind(tmp_path):
    sky, hero = Rect("sky", x=540, y=960, w=1080, h=1920), Rect("hero", x=540, y=1400, w=200, h=400)
    for kind in energy.AURAS:
        out = magic().aura(kind, on=hero).motes("fall").lines("run", on=hero).around(2.0, sky, hero)
        assert out[0] is sky and 1 < out.index(hero) < len(out) - 1
        page(out, tmp_path, 2.0)
    with pytest.raises(ValueError, match="on="):
        magic().aura("power").around(2.0, sky)


@pytest.mark.parametrize("kind", energy.LINES)
def test_lines_leave_free_what_matters_and_end(kind):
    g = energy.speed_lines("l", kind, x=540, y=960, clear=300, at=0.5, until=1.0)
    d = lambda t: g.children[0].d.fn(t)
    assert d(0.4) == d(1.5) == energy.NONE != d(0.8)
    if kind in ("focus", "warp"):
        points = [tuple(map(float, p.split())) for p in d(0.8).replace("M", " |").replace("L", " |").replace("Z", "").split("|") if p.strip()]
        assert min(math.dist(p, (540, 960)) for p in points) > 260


def test_things_are_made_of_light_and_become_light(tmp_path):
    logo = lambda id: Group(id, x=540, y=800, children=[Rect(f"{id}_r", w=300, h=200)])
    page([energy.conjure(logo("a"), 1.0), energy.banish(logo("b"), 1.0), energy.comet("c", "M100 1500Q500 200 900 900"), energy.burst("d", 0.5, x=300, y=300)], tmp_path)
    svg = lambda e, t: e.to_svg(t, "")
    assert svg(energy.conjure(logo("a"), 1.0), 0.05) != svg(energy.conjure(logo("a"), 1.0), 1.5)


# ---- from one scene to the next
@pytest.mark.parametrize("kind", PASSAGES)
def test_a_passage_begins_as_this_scene_and_ends_as_the_next(kind, tmp_path):
    now, then = [Rect("sky", x=540, y=960, w=1080, h=1920)], [Rect("sky", x=540, y=960, w=1080, h=1920), Rect("clock", x=keys((0, 200), (1, 700)), y=300, w=80, h=80)]
    out = passage(kind, now, then, 3.0)
    new = named(out, "pass_then")
    assert new.opacity.value(1.0) == 0 and new.opacity.value(2.99) == 1
    assert named(out, "clock_next").x.value(3.0) == pytest.approx(200)
    if kind == "speed":
        assert new.x.value(3.0) == pytest.approx(0) and named(out, "pass_now").x.value(3.0) == pytest.approx(-1080)
    page(out, tmp_path)
    with pytest.raises(ValueError, match="shorter"):
        passage(kind, now, then, 0.5)


def test_a_place_can_be_seen_in_another_time():
    """Inside a door a place is seen before its own scene begins: its camera waits with it."""
    p = scenery("desert", "noon").element("p", 2.0, Camera(x=keys((0, 0), (2, 0.6, "linear"))))
    later = retimed(p, lambda t: t - 1.0, "_n")
    drawn = lambda e, t: re.findall(r' d="[^"]+"', e.to_svg(t, ""))
    assert drawn(later, 1.0) == drawn(p, 0.0) != drawn(p, 1.0)


# ---- what the tool needed
def test_a_page_too_large_for_hyperframes_puts_its_data_beside_it(tmp_path, monkeypatch):
    comp = Composition(scenes=[Scene(f"s{i}", 2, elements=[energy.motes(f"m{i}", n=60)]) for i in range(2)])
    whole = compile_hyperframes(comp, tmp_path)
    assert not (tmp_path / "data").exists()
    big = whole.stat().st_size
    monkeypatch.setattr(composition, "PAGE_LIMIT", 100_000)
    html = compile_hyperframes(comp, tmp_path).read_text(encoding="utf-8")
    parts = sorted((tmp_path / "data").iterdir())
    assert len(parts) == 2 and len(html) < big / 3 and all(f'src="data/{p.name}"' in html and p.read_text().startswith("window.__VF.scenes.push(") for p in parts)
    monkeypatch.undo()
    compile_hyperframes(comp, tmp_path)
    assert not (tmp_path / "data").exists()


@pytest.mark.skipif(browser() is None, reason="no browser")
def test_a_frame_is_seen_as_in_the_video_also_from_a_large_page(monkeypatch):
    monkeypatch.setattr(composition, "PAGE_LIMIT", 100_000)
    comp = Composition(scenes=[Scene("a", 1, elements=[Rect("r", x=540, y=960, w=1080, h=1920, fill="#ff0000")]), Scene("b", 1, elements=magic("blue").portal((0, 6), at=None).magic.over(scenery("desert", "noon"), 1.0))])
    red, desert = (Image.open(io.BytesIO(b)).convert("RGB") for b in shots(comp, [0.5, 1.5]))
    assert red.getpixel((red.width // 2, red.height // 2)) == (255, 0, 0)
    assert len(desert.resize((60, 100)).getcolors(6000)) > 500


# ---- sound
def test_what_happens_is_heard_at_its_second():
    np = pytest.importorskip("numpy")
    sd, hero = SoundDesign(4.0), ana()
    m = magic("violet").portal((0.5, 6), at=0.5, until=3.0).bring(hero, (0, 4), at=1.4).aura("power", at=2.4, on=hero).lines("focus", at=2.4, until=3.0)
    m.sound(sd, 0.0, 4.0)
    assert len(sd.tracks) >= 5 and min(c.t for c in sd.tracks) >= 0.3
    x = np.array(sd.render()[0])
    level = lambda a, b: float(np.sqrt(np.mean(x[int(a * 48000):int(b * 48000)] ** 2)))
    assert level(0, 0.3) < 0.1 * level(0.6, 1.2) and np.max(np.abs(x)) < 1.0
