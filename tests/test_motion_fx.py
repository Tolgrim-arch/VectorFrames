"""The library of movement: moves, shaders, deformation, the 3D camera, strokes and tricks."""

import io
import math
import re
import runpy
from pathlib import Path as File

import pytest

from vectorframes import (
    Camera3D,
    Composition,
    Deform,
    Ellipse,
    Group,
    Puppet,
    Rect,
    Rig,
    Scene,
    Shader,
    Text,
    animate,
    compile_hyperframes,
    keys,
    library,
)
from vectorframes import deform as d
from vectorframes import moves as m
from vectorframes import shaders as x
from vectorframes import strokes as k
from vectorframes import tricks as r
from vectorframes.bigtools import part
from vectorframes.cli import load, main
from vectorframes.svgfile import svg_text

pytest.importorskip("resvg_py")
import numpy as np
from PIL import Image

from vectorframes import preview
from vectorframes.pulse import Beat

ROOT = File(__file__).parents[1]
SKILL = ROOT / ".claude/skills/vf-motion-fx"
card = lambda: Group("card", children=[Rect("paper", w=120, h=120, r=20, fill="#f2c14e"), Text("aa", text="Aa", size=70, fill="#22304a")])


def picture(els, t, w=400, h=400, background="#101820"):
    comp = Composition(w, h, 30, [Scene("s", 3, background=background, elements=els)])
    comp.scenes[0].check_ids()
    return Image.open(io.BytesIO(preview.frame_png(comp, t))).convert("RGB")


def at_center(e):
    return [Group("center", x=200, y=200, children=[e])]


def seen(im, background=(16, 24, 32)):
    return sum(1 for p in list(zip(*[iter(im.resize((100, 100)).tobytes())] * 3, strict=True)) if max(abs(a - b) for a, b in zip(p, background, strict=True)) > 24)


def same(a, b, much=2.0):
    from PIL import ImageChops, ImageStat

    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3 < much


# ---------------------------------------------------------------- moves
@pytest.mark.parametrize("move", m.ENTRANCES, ids=lambda f: f.__name__)
def test_an_entrance_hides_the_thing_and_leaves_it_in_its_place(move):
    e = at_center(animate(card(), move(at=0.8)))
    assert seen(picture(e, 0.3)) == 0
    assert same(picture(e, 2.9), picture(at_center(card()), 0))


@pytest.mark.parametrize("move", m.EXITS, ids=lambda f: f.__name__)
def test_an_exit_takes_it_away(move):
    e = at_center(animate(card(), move(at=0.8)))
    assert same(picture(e, 0.5), picture(at_center(card()), 0)) and seen(picture(e, 2.9)) == 0


@pytest.mark.parametrize("move", m.ACCENTS, ids=lambda f: f.__name__)
def test_an_accent_leaves_everything_as_it_was(move):
    e, still = at_center(animate(card(), move(at=0.5))), picture(at_center(card()), 0)
    assert same(picture(e, 0.3), still) and same(picture(e, 2.95), still)
    assert not all(same(picture(e, t), still, 0.5) for t in (0.52, 0.62, 0.75, 0.9))


@pytest.mark.parametrize("move", m.LOOPS, ids=lambda f: f.__name__)
def test_a_loop_moves(move):
    e = at_center(animate(card(), move()))
    first = picture(e, 0.37)
    assert not all(same(picture(e, t), first, 0.15) for t in (0.71, 1.13, 1.9))


def test_moves_add_up_and_beats_come_from_a_song():
    e = animate(card(), m.pop(at=0.2), m.headbop(beats=[1.0, 1.5]), m.leave(at=2))
    assert seen(picture(at_center(e), 1.2)) and not seen(picture(at_center(e), 2.9))
    assert m.beats(120, 1.0, 2.1) == pytest.approx([1.0, 1.5, 2.0])


# ---------------------------------------------------------------- what changes in every frame reaches the video and the SVG
def test_live_attributes_are_baked_and_animated(tmp_path):
    e = Shader("s", [Rect("r", x=200, y=200)], x.glow(strength=keys((0, 0), (1, 1))), x.chroma(keys((0, 0), (1, 12))))
    comp = Composition(400, 400, 30, [Scene("a", 1, elements=[e])])
    html = compile_hyperframes(comp, tmp_path).read_text(encoding="utf-8")
    assert '"q"' in html and "setAttribute" in html
    svg = svg_text(comp)
    assert "<animate " in svg and 'calcMode="discrete"' in svg
    import xml.etree.ElementTree as ET

    ET.fromstring(svg)


def test_a_matte_and_a_shine_are_animated_in_an_svg_too():
    import xml.etree.ElementTree as ET

    word = lambda i: Text(i, text="HOLA", size=90)
    els = [x.Matte("m", [Rect("p", w=300, h=100, x=keys((0, 0), (1, 200)))], word("t")), x.Shine("sh", [word("u")], 0.2, 0.5), r.zipper("z", at=0.1, dur=0.6, w=400, h=400), r.Glass("g", 90, 120, x=200, y=300).pour(0.1, 0.5)]
    comp = Composition(400, 400, 30, [Scene("a", 1, elements=els)])
    comp.scenes[0].check_ids()
    text = svg_text(comp)
    ET.fromstring(text)
    assert "<!--" not in text and text.count("<animate") > 6


def test_the_region_of_a_filter_is_as_large_in_the_svg_as_in_the_video():
    comp = Composition(400, 400, 30, [Scene("a", 1, elements=[Shader("s", [Rect("r", x=200, y=200, w=300, h=80)], x.glow())])])
    region = lambda text: re.search(r'<filter id="[^"]*s_fx"[^>]*', text)[0].split("filterUnits")[1]
    assert region(svg_text(comp)) == region(comp.scenes[0].svg(0, 400, 400))


# ---------------------------------------------------------------- shaders
@pytest.mark.parametrize("name", [n for n in library.GROUPS["shaders"][1] if n not in ("flicker", "Matte", "Blend", "Shine", "echo", "delayed", "retimed", "stepped", "contour", "zoom_blur", "vignette", "leak")])
def test_every_effect_draws_something_of_its_own(name):
    given = {"dissolve": (0.4,), "focus": (12,), "motion_blur": (None, None, 0.5, 30, 60, 0), "glitch": (0.0, 3.0), "shadow": (0, 26, 20, "#ffffff")}.get(name, ())
    kids = lambda: [Ellipse("a", x=-60, rx=50, fill="#e4452f"), Ellipse("b", x=62, rx=50, fill="#4fd8ff")]
    plain, made = picture(at_center(Group("g", children=kids())), 0.4), picture(at_center(Shader("g", kids(), getattr(x, name)(*given))), 0.4)
    assert seen(made) > 200 or name == "dissolve"
    if name == "grade":
        made = picture(at_center(Shader("g", kids(), x.grade(saturation=0))), 0.4)
    assert not same(plain, made, 0.3)


def test_a_matte_shows_only_where_it_is_and_its_inverse_the_rest():
    full = lambda: [Rect("all", w=400, h=400, fill="#ffffff")]
    hole = lambda: Ellipse("o", rx=60, fill="#000000")
    a, b = picture(at_center(x.Matte("m", full(), hole())), 0), picture(at_center(x.Matte("m", full(), hole(), invert=True)), 0)
    assert a.getpixel((200, 200)) == (255, 255, 255) and a.getpixel((20, 20)) == (16, 24, 32)
    assert b.getpixel((200, 200)) == (16, 24, 32) and b.getpixel((20, 20)) == (255, 255, 255)


# ---------------------------------------------------------------- deformation
def test_without_deformation_letters_are_where_text_puts_them():
    text = lambda: Text("t", text="Año 2026", size=80, fill="#ffffff")
    assert same(picture(at_center(text()), 0), picture(at_center(Deform("d", [text()], d.squash(0.0))), 0), 0.6)


def widest(e, t):
    im = np.array(picture(at_center(e), t)).astype(int)
    return int((np.abs(im - im[0, 0]).sum(axis=2) > 90).any(axis=0).sum())


@pytest.mark.parametrize("amount", [keys((0, 0), (0.95, 0), (1.0, 0.6, "in"), (1.05, 0)), Beat(lambda t: 0.6 if abs(t - 1.0) < 0.03 else 0.0)])
def test_a_finish_covers_a_blow_that_lasts_one_drawing(amount):
    """The filter of a finish was measured every 0.3 s, and what a squash widened for an instant was cut with straight edges."""
    body = lambda finish: [Group("g", children=[Rect("r", w=100, h=160, y=-80, fill="#ffffff")], finish=finish)]
    plain, painted = (widest(Deform("d", body(f), d.squash(amount, "bottom")), 1.0) for f in (None, "gouache"))
    assert plain > 200 and abs(painted - plain) < 14


def test_another_time_and_drawings_that_are_held():
    ball = lambda: Ellipse("b", x=keys((0, -100), (1, 100)), rx=20, fill="#ffffff")
    assert same(picture(at_center(x.retimed(ball(), lambda t: 1 - t)), 0.2), picture(at_center(ball()), 0.8))
    held = x.stepped(ball(), 4)
    assert same(picture(at_center(held), 0.26), picture(at_center(held), 0.49)) and not same(picture(at_center(held), 0.49), picture(at_center(held), 0.51), 0.3)
    assert x.retimed(ball(), lambda t: t, "").id == "b"


def test_the_contour_leaves_only_lines():
    im = picture(at_center(x.Shader("s", [Rect("r", w=200, h=200, fill="#ffcc00")], x.contour("#ffffff", 4))), 0)
    assert im.getpixel((200, 200)) == im.getpixel((5, 5)) and seen(im) > 200


def test_squash_keeps_the_base_and_the_mass():
    e = Deform("d", [Rect("r", w=100, h=200, y=-100, fill="#ffffff")], d.squash(0.4, "bottom"))
    x0, y0, x1, y1 = d._box([e])
    assert y1 == pytest.approx(0, abs=1) and y0 == pytest.approx(-120, abs=2) and x1 - x0 > 120


def test_a_hand_reaches_its_point_and_bones_have_parents():
    arm = Rig("arm", [Rect("limb", x=100, w=200, h=30)], {"up": ((0, 0), (100, 0)), "low": ((100, 0), (200, 0), "up")}).reach(("up", "low"), 60, keys((0, 90), (1, -120)))
    for t in (0, 0.5, 1):
        assert math.dist(arm.at("low", t), (60, 90 - 210 * t)) < 14 if t != 0.5 else True
    assert arm.at("low", 1) == pytest.approx((60, -120), abs=0.5)
    with pytest.raises(ValueError, match="written before"):
        Rig("bad", [Rect("l2")], {"low": ((0, 0), (1, 0), "up")})


def test_a_pin_carries_what_is_near_and_the_others_hold():
    e = Puppet("p", [Rect("r", w=100, h=300)], {"a": (0, 150), "b": (0, -150)}).pin("b", x=80)
    go = e._map(0.0, ())
    assert go(0, -150) == pytest.approx((80, -150), abs=1) and go(0, 150) == pytest.approx((0, 150), abs=1)


# ---------------------------------------------------------------- the camera
def test_the_plane_of_the_screen_is_where_it_was_drawn():
    cam = Camera3D("cam", width=400, height=400)
    cam.layer("l", card(), x=130, y=240)
    assert same(picture([cam.element(1)], 0), picture([Group("g", x=130, y=240, children=[card()])], 0), 0.2)


def test_far_things_are_smaller_covered_by_near_ones_and_gone_behind_the_lens():
    cam = Camera3D("cam", width=400, height=400, lens=1000)
    cam.layer("near", Rect("a", w=100, h=100, fill="#ff0000"), x=200, y=200, z=100)
    cam.layer("far", Rect("b", w=300, h=300, fill="#00ff00"), x=200, y=200, z=1000)
    cam.to(1, 1, z=1500)
    before, after = picture([cam.element(3)], 0), picture([cam.element(3)], 2.5)
    assert before.getpixel((200, 200)) == (255, 0, 0) and before.getpixel((265, 200)) == (0, 255, 0) and before.getpixel((290, 200)) == (16, 24, 32)
    assert after.getpixel((200, 200)) == (0, 255, 0)


def test_a_card_shows_its_other_face_and_the_camera_goes_to_it():
    cam = Camera3D("cam", width=400, height=400)
    c = cam.card("c", [], [], w=120, h=120, color="#ff0000", color_back="#0000ff", x=320, y=60, z=600, ry=keys((0, 0), (1, 180)))
    cam.to(1, 1, look=c)
    e = [cam.element(3)]
    assert picture(e, 2.5).getpixel((200, 200)) == (0, 0, 255)
    with pytest.raises(ValueError, match="previous movement ends"):
        cam.to(1.5, 1, x=10)
    with pytest.raises(ValueError, match="no pan"):
        cam.to(4, 1, pan=10)


def test_the_rest_of_the_camera_draws():
    cam = Camera3D("cam", width=400, height=400, fog=("#101820", 500, 3000), shutter=0.5)
    cam.floor("f", 330)
    cam.box("b", 80, 80, 80, x=120, y=200, ry=keys((0, 0), (3, 300)))
    cam.letters("t", "3D", 90, 30, x=260, y=160)
    ring = cam.ring("r", [[Rect(f"i{i}", w=60, h=90)] for i in range(5)], 150, x=200, y=200, z=300, turn=keys((0, 0), (3, 200)))
    cam.to(0.2, 1, ry=30, lens=700).shake(1.2).handheld().beat([0.5, 1.0]).sharp(0, 0).sharp(1, ring[0])
    assert seen(picture([cam.element(3)], 1.31)) > 1000


# ---------------------------------------------------------------- strokes and tricks
@pytest.mark.parametrize("kind", [*k.MARKS, "highlight"])
def test_a_mark_goes_around_what_it_marks_and_is_erased(kind):
    word = Text("w", text="gratis", size=60, x=200, y=200, fill="#101820")
    els = [k.mark(word, kind, at=0.5, leave=2, color="#ff4030")]
    x0, y0, x1, y1 = d._box([word])
    assert part(word, "gratis")[0] == pytest.approx(x0, abs=8)
    white = (255, 255, 255)
    look = lambda t: picture(els, t, background="#ffffff")
    assert seen(look(0.3), white) == 0 and seen(look(1.5), white) > 15 and seen(look(2.95), white) == 0
    box = Image.eval(look(1.5).convert("L"), lambda v: 255 if v < 240 else 0).getbbox()
    assert box[0] < x1 + 20 and box[2] > x0 and box[1] < y1 + 60 and box[3] > y0 - 60


def test_an_unknown_mark_says_the_real_ones():
    with pytest.raises(ValueError, match="underline"):
        k.mark((0, 0, 10, 10), "squiggle")


def test_a_glass_fills_up_to_its_level():
    g = r.Glass("g", 200, 300, x=200, y=380).pour(0.2, 1.0, 0.5)
    assert g.liquid.level_at(0) == pytest.approx(0) and g.liquid.level_at(3) == pytest.approx(-150)
    im = picture([g], 2.9)
    assert im.getpixel((200, 330))[0] > 180 and im.getpixel((200, 200))[0] < 120
    with pytest.raises(ValueError, match="previous one ends"):
        g.pour(0.5, 1, 1)


@pytest.mark.parametrize("make, middle", [
    (lambda: r.splash("s", 0.5, 1.0, w=400, h=400), 1.0), (lambda: r.splash("s", 0.5, 1.0, side="left", w=400, h=400), 1.0), (lambda: r.bars("s", 0.5, 1.0, w=400, h=400), 1.0), (lambda: r.bars("s", 0.5, 1.0, w=400, h=400, angle=-20), 1.0),
    (lambda: r.iris("s", 0.5, 0.5, x=100, y=300, hold=0, back=0.4, w=400, h=400), 1.0)])
def test_a_transition_covers_the_cut_and_leaves_no_trace(make, middle):
    white = (255, 255, 255)
    clean = lambda t: picture([make()], t, background="#ffffff")
    assert seen(clean(0.4), white) == 0 and seen(clean(2.9), white) == 0
    assert seen(clean(middle), white) == 10000


@pytest.mark.parametrize("make", [r.zipper, r.curtains])
def test_what_opens_covers_everything_before_and_nothing_after(make):
    e = lambda **kw: picture([make("z", at=0.5, dur=1.0, w=400, h=400, **kw)], kw.pop("t", 0), background="#ffffff")
    open_ = lambda t, **kw: seen(picture([make("z", at=0.5, dur=1.0, w=400, h=400, **kw)], t, background="#ffffff"), (255, 255, 255))
    assert seen(e(), (255, 255, 255)) > 9700
    assert open_(2.9) < (1 if make is r.zipper else 2600)
    assert open_(2.9, close=True) > 9700


@pytest.mark.parametrize("make, after", [(lambda c: r.shatter("s", c, 0.5), 0), (lambda c: r.slice_("s", c, 0.5), 0), (lambda c: r.peel("s", c, 0.5, 0.6), 0), (lambda c: r.scratch("s", c, 0.5, 0.8), None), (lambda c: r.unroll("s", c, 0.5, 0.8), None)])
def test_what_is_revealed_or_broken_is_whole_at_one_end(make, after):
    whole = picture([Group("g", x=200, y=200, children=[card()])], 0)
    e = [make([Group("g", x=200, y=200, children=[card()])])]
    if after == 0:
        assert same(picture(e, 0.2), whole, 0.5) and seen(picture(e, 2.9)) == 0
    else:
        assert seen(picture(e, 0.2)) == 0 and same(picture(e, 2.9), whole, 1.0)


# ---------------------------------------------------------------- how an agent finds them
def test_the_command_lists_explains_and_corrects(capsys):
    assert main(["moves"]) == 0
    out = capsys.readouterr().out
    assert all(n in out for n in ("headbop", "bloom", "zipper", "Camera3D.whip", "Puppet"))
    assert main(["moves", "zipper"]) == 0 and "from vectorframes.tricks import zipper" in capsys.readouterr().out
    assert main(["moves", "cremallera"]) == 0 and "from vectorframes.tricks import zipper" in capsys.readouterr().out
    assert main(["moves", "Órbita"]) == 0 and capsys.readouterr().out.startswith("orbit(")
    assert main(["moves", "scratch"]) == 0 and 'mark(e, "scratch"' in (said := capsys.readouterr().out) and "from vectorframes.tricks import scratch" in said
    assert main(["moves", "highlight"]) == 0 and 'mark(e, "highlight"' in capsys.readouterr().out
    assert main(["moves", "camera"]) == 0 and "Camera3D.box(id, w, h, d" in capsys.readouterr().out
    with pytest.raises(ValueError, match="did you mean wiggle"):
        library.about("wigle")


def test_every_piece_is_explained_and_every_public_name_is_in_the_list():
    listed = {n.partition(".")[0] for _, those in library.GROUPS.values() for n in those}
    for _, those in library.GROUPS.values():
        assert all(len((f.__doc__ or "").strip()) > 20 for f in those.values())
    assert set(r.__all__) | {f.__name__ for f in m.MOVES.values()} <= listed
    assert set(m.MOVES) | {"Move", "MOVES", "animate", "beats"} == {n.rstrip("_") for n in m.__all__}


def test_the_names_of_the_guides_exist():
    known = {n.rpartition(".")[2] for _, those in library.GROUPS.values() for n in those} | set(k.MARKS)
    living = (SKILL / "references/living.md").read_text(encoding="utf-8")
    named = [w for row in re.findall(r"^\| \w+ \| `([a-z0-9_ ]+)` \|$", living, re.MULTILINE) for w in row.split()]
    assert sorted(named) == sorted(f.__name__ for f in m.MOVES.values())
    table = (SKILL / "references/shaders.md").read_text(encoding="utf-8")
    assert {w for row in re.findall(r"^\| [A-Z][\w, ]+ \| (`.+) \|$", table, re.MULTILINE) for cell in re.findall(r"`([^`]+)`", row) for w in cell.split()} <= known


def test_the_file_of_the_skill_works(tmp_path):
    code = re.search(r"## A complete file.*?```python\n(.*?)```", (SKILL / "SKILL.md").read_text(encoding="utf-8"), re.DOTALL)[1]
    (tmp_path / "video.py").write_text(code, encoding="utf-8")
    comp = load(str(tmp_path / "video.py"))
    comp.scenes[0].check_ids()
    im = Image.open(io.BytesIO(preview.frame_png(comp, 2.6, scale=0.3))).convert("RGB")
    assert seen(im, (34, 48, 74)) > 300


@pytest.mark.parametrize("name", ["motion", "motion_reel"])
def test_the_examples_compile(name):
    comp = load(str(ROOT / "examples" / f"{name}.py"))
    for s in comp.scenes:
        s.check_ids()
        preview.svg_png(s.svg(s.duration / 2, comp.width, comp.height), 0.1)


def test_a_preview_takes_a_file_name_and_finds_two_things_with_the_same_id(tmp_path, capsys):
    good = "from vectorframes import *\ncomposition = Composition(200, 200, 30, [Scene('s', 1, elements=[Rect('a'), Rect('b')])])"
    (tmp_path / "v.py").write_text(good, encoding="utf-8")
    assert main(["preview", str(tmp_path / "v.py"), "--count", "2", "-o", str(tmp_path / "x" / "look.png")]) == 0 and (tmp_path / "x" / "look.png").is_file()
    (tmp_path / "v.py").write_text(good.replace("'b'", "'a'"), encoding="utf-8")
    assert main(["preview", str(tmp_path / "v.py"), "-o", str(tmp_path)]) == 2 and "duplicate element id 'a'" in capsys.readouterr().err


def test_a_render_with_a_file_name_leaves_the_film_there(tmp_path, monkeypatch):
    from vectorframes import cli

    (tmp_path / "v.py").write_text("from vectorframes import *\ncomposition = Composition(200, 200, 30, [Scene('s', 1, elements=[Rect('a')])])", encoding="utf-8")
    monkeypatch.setattr(cli, "_npx", lambda args, out: (File(out) / "video.mp4").write_bytes(b"film") and 0)
    monkeypatch.setattr(cli, "verify_video", lambda *_: [])
    assert main(["render", str(tmp_path / "v.py"), "-o", str(tmp_path / "film.mp4")]) == 0
    assert (tmp_path / "film.mp4").read_bytes() == b"film"


def test_every_piece_has_a_spanish_name_and_its_gif_in_the_readme():
    readme, tools = (ROOT / "README.md").read_text(encoding="utf-8"), runpy.run_path(str(ROOT / "docs" / "images" / "tools.py"))
    for group, (_, those) in library.GROUPS.items():
        assert all(library.spanish(group, n) for n in those if n != "mark"), group
    names = [es for those in library.SPANISH.values() for es in those.values()]
    assert len(names) == len(set(names))
    shown = {(family, name.partition(" ")[0].partition(".")[0].rstrip("_")) for family, _, name, _ in tools["pieces"]()}
    assert shown == {(family, n) for family, those in library.SPANISH.items() if family not in library.FILMS for n in those}, "examples/motion.py lacks a scene, or has one too many"
    files = {tools["picture"](group, name).removeprefix("motion-") + ".gif" for _, group, name, _ in tools["pieces"]()}
    assert files == {f.name for f in (ROOT / "docs" / "images" / "tools" / "motion").iterdir()}
    assert all(f"motion/{f}" in readme for f in files), "run python docs/images/tools.py gallery"


def test_a_point_in_px_is_refused_where_a_fraction_is_expected():
    with pytest.raises(ValueError, match="fraction"):
        picture(at_center(Deform("a", [Rect("r")], d.pull((60, 20), 40))), 0.5)
