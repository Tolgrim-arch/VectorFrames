"""Lit places: where a shadow falls, what hides what, the five moments of every ready place, and what reaches the page of the video."""

import json
import re
import runpy
from pathlib import Path

import pytest

from vectorframes import Composition, Rect, Scene
from vectorframes.animation import keys
from vectorframes.cli import main
from vectorframes.composition import compile_hyperframes
from vectorframes.irasuto import Irasuto
from vectorframes.places import MOMENTS, Camera, Glow, Place, moment
from vectorframes.placeview import browser, composition, shot
from vectorframes.scenery import SCENERY, scenery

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
    assert not re.search(r"<script[^>]+src=", html)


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


def test_every_ready_place_is_shown_and_named_in_the_skill():
    skill, readme = ((ROOT / f).read_text(encoding="utf-8") for f in (".claude/skills/vf-places/SKILL.md", "README.md"))
    for name in SCENERY:
        assert f"`{name}`" in skill and f"docs/images/tools/escenarios-3d-{name}.jpg" in readme and (ROOT / f"docs/images/tools/escenarios-3d-{name}.jpg").is_file()
        for spot in scenery(name).spots:
            assert f"`{spot}`" in skill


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
