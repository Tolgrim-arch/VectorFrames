"""Lit places: where a shadow falls, what hides what, the five moments of every ready place, and what reaches the page of the video."""

import json
import re
import runpy
from pathlib import Path

import pytest

from vectorframes import Composition, Rect, Scene
from vectorframes.animation import keys
from vectorframes.cli import main
from vectorframes.colour import rgb
from vectorframes.composition import compile_hyperframes
from vectorframes.irasuto import Irasuto
from vectorframes.places import MOMENTS, Camera, Glow, Place, moment
from vectorframes.placeview import browser, composition, shot
from vectorframes.scenery import GROUPS, SCENERY, listed, scenery

ROOT = Path(__file__).parents[1]


def ground(p):
    return p.add((p.lay(-9, 1, 9, 20), "#ffffff"), casts=False)


def page(comp, out):
    return compile_hyperframes(comp, out).read_text(encoding="utf-8")


def ana(id="ana"):
    return Irasuto(id, finish="soft_chalk")


# ---- light
def test_a_shadow_falls_where_the_sun_sends_it():
    p = Place(sun=(1, -1, 1))
    s = ground(p)
    n = p.facing(s)
    assert n[1] > 0.99 and p.lit(s)
    post = [(0, 0, 5), (0.1, 0, 5), (0.1, 2, 5), (0, 2, 5)]
    tip = max(p.thrown(post, n, (-9, 0, 1)), key=lambda q: q[2])
    assert tip == pytest.approx((2, 0, 7), abs=0.12)                           # two metres high at 45 degrees: two metres to the right and two away
    assert p.thrown([(0, -1, 5), (1, -1, 5), (1, -2, 5)], n, (-9, 0, 1)) == []   # what is under the ground throws nothing on it


def test_a_box_throws_with_the_faces_that_nobody_sees():
    """Seen from below, the top of a shelf is hidden from the viewer and not from the sun: without it a line of light slipped under the shelf."""
    p = Place()
    p.box(-1, 3, 6, 2, 0.1, 1, "#aa7744")
    assert len(p.sheets) == 6 and all(s.casts for s in p.sheets)
    assert any(s.out == (0, 1, 0) for s in p.sheets)


def test_the_approved_light_has_not_moved():
    li = MOMENTS["morning"]
    assert (li.key, li.blue, li.ember, li.peach, li.veil, li.veiled, li.sun) == ("#ffffff", "#aecaf2", "#f0946c", "#ffe3cb", "#6fa6dc", 0.18, (0.62, -0.52, 0.80))


@pytest.mark.parametrize("said, name", [("amanecer", "dawn"), ("Mañana", "morning"), ("mediodía", "noon"), ("tarde", "afternoon"), ("noche", "night"), ("sunset", "afternoon")])
def test_moments_have_names_in_both_languages(said, name):
    assert moment(said).name == name


def test_an_unknown_moment_or_place_says_what_there_is():
    with pytest.raises(ValueError, match="amanecer"):
        moment("eclipse")
    with pytest.raises(ValueError, match="noodle-stall"):
        scenery("castle")


def test_lamps_are_lit_by_the_moment():
    for name, on in (("noon", False), ("night", True)):
        p = Place(name)
        p.lamp(0, 2, 5)
        assert bool(p.lamps) is on and isinstance(p.glow("#444444", "#ffdd99"), Glow) is on
    p = Place("noon")
    p.lamp(0, 2, 5, always=True)
    assert len(p.lamps) == 1


def test_a_shadow_is_blue_and_never_grey():
    for li in MOMENTS.values():
        r, _, b = (int(li.shaded("#f0e0c8")[i:i + 2], 16) for i in (1, 3, 5))
        assert b > r, li.name


def test_a_face_in_the_shade_is_still_skin():
    """With the whole blue of the shadow the cook behind his counter had a grey face."""
    for light in MOMENTS:
        p = scenery("noodle-stall", light)
        x, z, y = p.spots["cook"]
        mul, plus = p.tint(x, z, 1.7, y)
        r, _, b = (c * m + a for c, m, a in zip((1.0, 0.80, 0.66), mul, plus, strict=True))
        assert r - b > (0.12 if light != "night" else 0.05), (light, r, b)


# ---- what reaches the page
def test_the_page_holds_the_place_once_and_waits_for_it(tmp_path):
    p = Place("night")
    ground(p)
    p.box(-1, 0, 6, 2, 1, 1, "#c98a5e")
    p.stand(ana(), 0, 5)
    html = page(Composition(1080, 1920, 30, [Scene("a", 1, elements=[p.element("a", 1, Camera(x=keys((0, 0), (1, 0.3))))]), Scene("b", 1, elements=[p.element("b", 1)])]), tmp_path)
    assert 'class="vf-place"' in html and "buildReady" in html and html.count("VFPlaces=") + html.count("VFPlaces =") == 1
    ids = re.findall(r'\bid="([^"]+)"', html)
    assert len(ids) == len(set(ids))
    assert all((tmp_path / src).is_file() for src in re.findall(r'<script[^>]+src="([^"]+)"', html))      # nothing from the network


def test_a_page_without_places_does_not_carry_the_painter(tmp_path):
    assert "VFPlaces =" not in page(Composition(1080, 1920, 30, [Scene("a", 1, elements=[Rect("r", x=5, y=5, w=9, h=9, fill="#123456")])]), tmp_path)


def test_what_is_nearer_than_a_character_covers_it():
    def layers(z):
        p = Place()
        ground(p)
        p.box(-1, 0, 5, 2, 1, 0.2, "#c98a5e")
        p.stand(ana(), 0, z)
        return sum(getattr(e, "over", None) is not None for e in p.element("p", 1).children)

    assert layers(6.5) == 1 and layers(4) == 0


def test_the_unseen_only_throws():
    p = Place()
    ground(p)
    n = len(json.dumps(p.data()))
    p.bough(0, 3, 2, 2, 1)
    assert not p.sheets[-1].seen and len(json.dumps(p.data())) > n
    names = [e.id for e in p.painted().iter()]
    assert names and "sheet1" not in " ".join(names)


def test_a_spot_is_a_place_to_stand():
    p = scenery("puesto de fideos japoneses", "noche")
    p.stand(ana(), "cook", tall=1.7)
    f = p.figures[0]
    assert (f.x, f.z) == p.spots["cook"][:2] and f.y == p.spots["cook"][2] and f.tall == 1.7
    with pytest.raises(ValueError, match="guest"):
        p.stand(ana(), "roof")
    with pytest.raises(ValueError, match="say where"):
        p.stand(ana(), 1.0)


def test_what_slides_comes_back_without_a_seam():
    from vectorframes.places import moved

    assert moved((-2.0, 0, 0, 6.0), 1.5) == pytest.approx((-3, 0, 0)) and moved((-2.0, 0, 0, 6.0), 3.0) == pytest.approx((0, 0, 0))
    p = Place()
    ground(p)
    with p.at(0, 6, turn=90), p.moving(3, 12):
        p.box(0, 0, 0, 1, 1, 0.2, "#c98a5e")
    s = p.sheets[-1]
    assert not s.casts and s.move[2] == pytest.approx(-3) and s.move[3] == 12
    a, b = p.now(0)[-1].body[0][0], p.now(1)[-1].body[0][0]
    assert b[0][2] - a[0][2] == pytest.approx(-3)
    layer = p.element("p", 4).children[0]
    assert layer._state(0.0) != layer._state(1.0) and "v" in p.data()["sheets"][-1]
    assert ground(q := Place()) and q.element("q", 4).children[0]._state(0.0) == q.element("q2", 4).children[0]._state(1.0)      # a place where nothing moves costs nothing


def test_a_room_that_is_awake_shines_at_night_and_only_then():
    for when, shines in (("morning", False), ("night", True)):
        p = Place(when)
        with p.awake():
            p.box(0, 0, 5, 1, 1, 1, "#c98a5e")
        p.box(2, 0, 5, 1, 1, 1, "#c98a5e")
        assert isinstance(p.sheets[0].body[0][1], Glow) is shines and not isinstance(p.sheets[-1].body[0][1], Glow)
    home, shop = (Place("night", window="left", awake=k).light for k in (0, 0.8))
    assert sum(rgb(shop.blue)) > sum(rgb(home.blue)) + 0.5 and Place("night", window="back").light.sun[2] < 0


def test_a_facade_has_real_holes():
    p = Place()
    p.facade(0, 6, 4, 3, "#f0ddb9", ((-1, 0.5, 1, 2),))
    wall = [q for q, c in p.sheets[0].body]
    assert not any(min(v[0] for v in q) < 0 < max(v[0] for v in q) and min(v[1] for v in q) < 1 < max(v[1] for v in q) for q in wall)


# ---- the ready places
@pytest.mark.parametrize("light", MOMENTS)
@pytest.mark.parametrize("name", SCENERY)
def test_every_ready_place_exists_in_the_five_moments(name, light):
    p = scenery(name, light)
    assert p.light.name == light and p.spots and len(p.lamps) <= 6
    assert bool(p.lamps) or light != "night"
    assert any(not s.seen for s in p.sheets), "a shadow has to enter from out of the picture"
    pure = [c for s in p.sheets for _, c in (*s.body, *s.marks) if not isinstance(c, Glow) and re.fullmatch(r"#(ff0000|00ff00|0000ff|000000)", c)]
    assert not pure
    p.data()


def test_every_ready_place_is_shown_and_listed():
    skill, gallery, said = *((ROOT / f).read_text(encoding="utf-8") for f in (".claude/skills/vf-places/SKILL.md", "docs/PLACES.md")), listed()
    assert sorted(n for g in GROUPS.values() for n in g) == sorted(SCENERY)
    for name in SCENERY:
        assert f"`{name}`" in skill and f"escenarios-3d-{name}.jpg" in gallery and (ROOT / f"docs/images/tools/escenarios-3d-{name}.jpg").is_file()
        assert name in said and all(spot in said for spot in scenery(name).spots)
    names = [n for key, (_, others, _) in SCENERY.items() for n in (key, *others)]
    assert len(names) == len(set(names)), "two places with one name"


# ---- rooms, furniture and signs
def test_what_is_built_somewhere_turns_with_it():
    p = Place()
    with p.at(2, 5, turn=-90):
        with p.at(0, 1, y=0.5):
            p.box(0, 0, 0, 1, 1, 0.2, "#c98a5e")
        assert p.placed((0, 0, 0)) == pytest.approx((2, 0, 5))
    front = next(s for s in p.sheets if s.out[0] > 0.99)                       # turned to the right, its front looks to the right
    assert {round(q[1], 3) for q in front.body[0][0]} == {0.5, 1.5} and all(q[0] == pytest.approx(1) for q in front.body[0][0])
    assert p.placed((1, 2, 3)) == (1, 2, 3)


def test_a_sign_says_true_words_or_what_to_do():
    p = Place()
    marks = p.write("寿司", 0, 1, 5, 0.3, "#fbf0d8")
    xs = [q[0] for f, _ in marks for q in f]
    assert min(xs) == pytest.approx(-max(xs), abs=0.05) and max(xs) < 0.34
    assert max(q[0] for f, _ in p.write("寿司ラーメン", 0, 1, 5, 0.3, "#fbf0d8", wide=0.5) for q in f) < 0.27
    with pytest.raises(ValueError, match="signs.py"):
        p.write("漚", 0, 1, 5, 0.3, "#fbf0d8")


@pytest.mark.parametrize("window, way", [("left", 1), ("right", -1)])
def test_the_sun_enters_a_room_by_its_window_at_every_hour(window, way):
    for light in MOMENTS:
        p = Place(light, window=window)
        hole = [(1.0, 0.9, 2.6, 2.1)]
        p.room(-2, 2, 4.2, 2.7, **{window: hole})
        assert p.sun[0] * way > 0
        back = lambda q, p=p: p.hidden(q)
        from_window = tuple(c + p.sun[i] / abs(p.sun[0]) * 0.4 for i, c in enumerate((-2 * way, 1.5, 1.8)))      # 40 cm inside, on the ray through the middle of the window
        assert not back(from_window) and back((1.5 * way, 2.5, 0.5))
    with pytest.raises(ValueError, match="right"):
        Place(window="up")


def test_the_code_of_the_skill_runs(tmp_path):
    code = re.search(r"```python\n(.+?)```", (ROOT / ".claude/skills/vf-places/SKILL.md").read_text(encoding="utf-8"), re.DOTALL)[1]
    (tmp_path / "s.py").write_text(code, encoding="utf-8")
    assert "vf-place" in page(runpy.run_path(str(tmp_path / "s.py"))["composition"], tmp_path / "out")
    p = runpy.run_path(str(ROOT / "examples" / "place_starter.py"))["place"]("tarde")
    assert p.light.name == "afternoon" and p.spots


def test_the_command_lists_and_explains(capsys, tmp_path):
    assert main(["place"]) == 0 and "noodle-stall" in capsys.readouterr().out
    assert main(["place", "castle"]) == 2 and "noodle-stall" in capsys.readouterr().err
    (tmp_path / "x.py").write_text("a = 1")
    assert main(["place", str(tmp_path / "x.py")]) == 2 and "place(light)" in capsys.readouterr().err


@pytest.mark.skipif(browser() is None, reason="no browser on this machine")
def test_the_browser_paints_sun_and_shadow():
    from io import BytesIO

    image = pytest.importorskip("PIL.Image")
    p = Place(width=270, height=480, horizon=200, eye=1.6, sun=(1, -1, 0.0001))
    ground(p)
    p.box(-0.5, 0, 5, 0.5, 1.5, 0.5, "#c98a5e")
    im = image.open(BytesIO(shot(composition(p)))).convert("RGB")
    at = lambda x, z: im.getpixel(tuple(round(v) for v in p.space.point(x, 0, z)))
    sun, shade = at(-1.0, 5.25), at(0.6, 5.25)
    assert min(sun) > 225 and shade[2] - shade[0] > 40, (sun, shade)


# ---- what changes with time: used by destruction, and open to any effect
def test_a_lamp_with_a_level_lights_the_place_and_the_characters_only_when_it_is_on():
    p = scenery("old-street", "afternoon")
    before = len(p.lamps)
    p.lamp(0.2, 2.4, 6, "#ffb45e", reach=9, always=True, level=keys((0, 0), (1, 0), (1.1, 1)))
    assert p.lamps[0].level is not None and len(p.lamps) == before + 1          # before the others: the page paints six
    assert p._live(0.5)[1] == 0 and p._live(2.0)[1] == 1 and p.data()["live"] == len(p._live(0))
    now = p._tint_now(0.15, 4.9, 1.5, 0.0)
    assert now(0.5)[0] == pytest.approx(p.tint(0.15, 4.9, 1.5)[0]) and now(2.0)[0][0] != pytest.approx(now(0.5)[0][0])
    assert p.painted(0.5, prefix="a").to_svg(0) != p.painted(2.0, prefix="a").to_svg(0)
    assert p.lamps[0].level is not None                                         # painting leaves it as it was


def test_a_sheet_is_born_at_its_second_without_shadow_and_an_earthquake_leans_what_is_high():
    p = Place("noon")
    p.box(-1, 0, 6, 2, 2, 1, "#c98a5e")
    s = p.add(([(0, 0.01, 3), (1, 0.01, 3), (1, 0.01, 4)], "#332233"), born=1.0)
    assert not s.casts and s not in p.now(0.9) and s in p.now(1.0)
    assert p._time(0.5) == 0.5 and p._time(9.0) < 1.1                           # after the last one the picture is still
    p.sway = keys((0, 0), (1, 0.1))
    top = lambda t: max(q[0] for f in p.now(t) for b, _ in f.body for q in b if q[1] == 2)
    assert top(1.0) - top(0.0) == pytest.approx(0.2)


def test_what_is_amid_a_place_stands_between_the_characters():
    p = Place("noon")
    for z in (4.0, 9.0):
        p.stand(Rect(f"who{z:.0f}", w=100, h=660), 0, z)
    p.amid(6.5, [Rect("boom", x=540, y=1400, w=300, h=300)])
    order = [e.id for e in p.element("p", 1).iter()]
    assert order.index("who9") < order.index("boom") < order.index("who4")
