"""A character who eats, where the parts of a body are, and what an agent with little effort writes for a GIF."""

import math
import runpy
import subprocess
import sys

import pytest

import vectorframes as vf
from vectorframes import Circle, Ellipse, Group, Rect, formula, keys, wave
from vectorframes.anchor import box, cut_heads, extent, where
from vectorframes.cli import SNIPPET, main
from vectorframes.easing import resolve
from vectorframes.irasuto import ANCHORS, SHOTS, Irasuto
from vectorframes.irasuto_birds import Bird
from vectorframes.irasuto_food import burger, onigiri, ramen, rice, soup
from vectorframes.irasuto_pets import Pet
from vectorframes.irasuto_props import cup, sheet
from vectorframes.svgfile import illustration, svg_text
from vectorframes.tools import need

DISHES = {"ramen": ramen, "rice": rice, "soup": soup, "onigiri": onigiri, "burger": burger, "cup": lambda i: cup(i, 80)}


def shown(who, seconds=3.2, size=720):
    comp = illustration(who, width=size, height=size, duration=seconds)
    comp.scenes[0].check_ids()
    return comp


# ---------------------------------------------------------------------------------------------- eating
@pytest.mark.parametrize("hand", ["right", "left"])
@pytest.mark.parametrize("dish", DISHES)
def test_the_hand_goes_to_the_mouth_and_the_loop_closes(dish, hand):
    ana = Irasuto("ana").eat(DISHES[dish]("food"), hand=hand).fit(720, 720)
    comp = shown(ana)
    n = "right" if hand == "right" else "left"
    mouth, up, low = ana.anchor("mouth", 1.3), ana.anchor(f"hand_{n}", 1.3), ana.anchor(f"hand_{n}", 0.0)
    near = math.dist(up, mouth)
    assert near < 190 * ana.size < 720 and up[1] < low[1]                             # a chopstick away, and it came from below
    assert not cut_heads(comp)
    assert ana.anchor(f"hand_{n}", 0.0) == pytest.approx(ana.anchor(f"hand_{n}", 3.2), abs=0.01)
    assert svg_text(comp, 0.4) != svg_text(comp, 1.3)


@pytest.mark.parametrize("who", [{"kind": "cat"}, {"kind": "bear"}, {"age": "child"}, {"age": "elder", "extras": ("moustache",)}, {"build": 1.3}, {"top": "dress"}])
def test_everybody_can_eat(who):
    ana = Irasuto("ana", **who).eat(ramen("bowl")).fit(720, 720)
    shown(ana)
    assert math.dist(ana.anchor("mouth", 1.3), ana.anchor("hand_right", 1.3)) < 200 * ana.size


@pytest.mark.parametrize("hand", ["right", "left"])
@pytest.mark.parametrize("who", [{}, {"kind": "cat"}, {"age": "child"}, {"build": 1.3}])
@pytest.mark.parametrize("dish", DISHES)
def test_the_elbow_is_never_in_the_dish(dish, who, hand):
    """The user, on a girl who eats ramen: her elbow was inside the bowl. Over a dish it is lifted and out; low only when nothing is in between."""
    ana = Irasuto("ana", x=0, y=0, **who).eat(DISHES[dish]("food"), hand=hand)
    figure, n = ana.element(3.2), 1 if hand == "right" else 0
    bowl = box(figure, "ana_meal_back", 0)
    for t in (0.0, 0.5, 0.8, 1.3, 2.4, 2.8):
        shoulder, elbow = where(figure, f"ana_arm{n}", t), where(figure, f"ana_arm{n}_fore", t)
        out = math.degrees(math.atan2(abs(elbow[0]) - abs(shoulder[0]), elbow[1] - shoulder[1]))
        if bowl:
            rim = -6 + ana.meals[0].dish["rim"]
            assert elbow[1] + 20 < rim, "over the rim"
            assert abs(elbow[0]) > bowl[2] - 20 and out > 45
        else:
            assert out < 35, "it hangs beside the body"
    assert ana.holds[0]["flip"] is (hand == "left")                               # the bite and the handle of a cup are on the right side of each hand


def test_two_eat_at_one_table():
    ana = Irasuto("ana").eat(ramen("b1")).fit(720, 720, x=190)
    leo = Irasuto("leo", hair="short").eat(rice("b2"), beside=ana).fit(720, 720, x=530)
    assert (leo.y, leo.size) == (ana.y, ana.size)
    comp = illustration(ana, leo, width=720, height=720, duration=3.2)
    comp.scenes[0].check_ids()
    bowl, patch = box(ana.element(3.2), "b1", 0) or box(ana.element(3.2), "ana_meal_back", 0), box(leo.element(3.2), "leo_meal_top", 0)
    assert bowl[2] < patch[0] < leo.x - 100 * leo.size                             # the table of the second does not cover the bowl of the first
    with pytest.raises(ValueError, match="has no meal"):
        Irasuto("eva").eat(rice("b3"), beside=Irasuto("noa"))


def test_what_cannot_be_eaten_says_so():
    with pytest.raises(ValueError, match="walk"):
        Irasuto("a").walk(300).eat(ramen("b"))
    with pytest.raises(ValueError, match="feeling"):
        Irasuto("a").eat(ramen("b"), mood="yummy")
    with pytest.raises(ValueError, match="both hands"):
        Irasuto("a").eat(sheet("s", 200))
    with pytest.raises(ValueError, match="still eating"):
        Irasuto("a").eat(ramen("b")).eat(rice("c"), at=3)
    with pytest.raises(ValueError, match=r"1\.6"):
        Irasuto("a").eat(ramen("b"), every=0.5)


# ---------------------------------------------------------------------------------------------- where things are
def test_anchors_follow_the_body():
    ana = Irasuto("ana", x=360, y=700)
    places = {n: ana.anchor(n, 0) for n in ANCHORS}
    order = ["top", "eyes", "mouth", "chin", "chest", "waist", "feet"]
    assert [places[n][1] for n in order] == sorted(places[n][1] for n in order)
    assert places["feet"] == (360, 700) and places["hand_left"][0] < 360 < places["hand_right"][0]
    assert ana.anchor("right_hand", 0) == places["hand_right"]
    walker = Irasuto("leo", x=100, y=700).walk(600)
    x, _ = walker.anchor("mouth")
    assert x.value(3) > x.value(0) + 100
    with pytest.raises(ValueError, match="use mouth"):
        ana.anchor("nostril")


def test_where_reads_the_groups():
    g = Group("a", x=10, y=20, rotation=90, children=[Group("b", x=5, scale_x=2, children=[Rect("c", x=1, w=2, h=2)])])
    assert where(g, "b") == pytest.approx((10, 25)) and where(g, "c") == pytest.approx((10, 27))


@pytest.mark.parametrize("shot", SHOTS)
@pytest.mark.parametrize("size", [(720, 720), (1080, 1920), (1280, 720)])
def test_fit_never_cuts_a_head(shot, size):
    for look in ({}, {"hair": "bun"}, {"kind": "rabbit"}):
        ana = Irasuto("ana", **look).fit(*size, shot)
        assert cut_heads(illustration(ana, width=size[0], height=size[1], duration=1)) == []
        assert ana.anchor("top", 0)[1] < size[1] * 0.5


def test_fit_of_animals():
    for make in (lambda: Pet("p", "tabby").sit(), lambda: Pet("p", "bay"), lambda: Bird("p", "sparrow")):
        p = make().fit(600, 900)
        x0, y0, x1, y1 = extent(p.element(1), 0)
        assert x0 > 30 and y0 > 60 and x1 < 570 and y1 < 890
        assert (x1 - x0) > 450 or (y1 - y0) > 650
    with pytest.raises(ValueError, match="before it walks"):
        Pet("p", "tabby").walk(300).fit(600, 600)
    with pytest.raises(ValueError, match=r"vectorframes\.anchor"):
        Pet("p", "tabby").anchor("mouth")


def test_a_cut_head_is_told():
    made = lambda **k: cut_heads(illustration(Irasuto("ana", **k).element(2), width=720, height=720, duration=2))
    assert "beyond the top" in made(x=360, y=500, size=1.2)[0] and ".fit(720, 720)" in made(x=360, y=500, size=1.2)[0]
    assert made(x=360, y=300) and not made(x=360, y=700)
    enters = Irasuto("leo", x=-300, y=700).walk(360)
    assert cut_heads(illustration(enters, width=720, height=720, duration=4)) == []


# ---------------------------------------------------------------------------------------------- what is written at the first try
def test_the_file_in_the_help_runs(tmp_path):
    code = "\n".join(line[4:] for line in SNIPPET.split("\n") if line.startswith("    "))
    (tmp_path / "one.py").write_text(code, encoding="utf-8")
    comp = runpy.run_path(str(tmp_path / "one.py"))["composition"]
    assert comp.duration == 3.2 and not cut_heads(comp) and "<svg" in svg_text(comp, 1.0)
    out = subprocess.run([sys.executable, "-m", "vectorframes", "gif", "--help"], check=False, capture_output=True, text=True, encoding="utf-8").stdout
    assert "composition = illustration(" in out


def test_names_of_other_libraries():
    assert Circle is Ellipse
    assert (Rect("a", cx=3, cy=4, width=5, height=6, rx=2).x, Rect("a", width=5, height=6).w, Rect("a", w=1, h=1, rx=2).r) == (3, 5, 2)
    with pytest.raises(TypeError, match="it takes id"):
        Rect("a", w=1, h=1, wobble=2)
    for name, ours in (("ease_out", "out"), ("easeInOut", "in_out"), ("back.out", "back_out")):
        assert resolve(name)(0.3) == resolve(ours)(0.3)
    with pytest.raises(ValueError, match="did you mean"):
        resolve("elastc")
    w = wave(2, 10, base=5)
    assert (w.value(0), w.value(0.5), w.value(1.5)) == pytest.approx((5, 15, -5)) and w.value(2) == pytest.approx(w.value(0))
    assert formula(lambda t: t * 2).value(3) == 6 and vf.wave is wave


def test_a_person_is_drawn_without_being_asked():
    ana = Irasuto("ana")
    assert "ana_head" in svg_text(illustration(ana, duration=1), 0)
    with pytest.raises(TypeError, match="element"):
        Group("g", children=[ana])
    with pytest.raises(TypeError):
        Rect("r", w=ana, h=2, x=keys((0, 0))) and Group("g", children=["text"])


def test_all_that_is_missing_in_one_line(monkeypatch):
    monkeypatch.setattr("vectorframes.tools.lacks", lambda *w: list(w))
    with pytest.raises(Exception, match=r"ffmpeg.*resvg_py.*setup"):
        need("ffmpeg", "resvg_py")


def test_gif_leaves_a_sheet_of_moments(tmp_path, capsys):
    pytest.importorskip("resvg_py")
    file = tmp_path / "dot.py"
    file.write_text("from vectorframes import Circle, wave\nfrom vectorframes.svgfile import illustration\ncomposition = illustration(Circle('c', cx=50, cy=wave(1, 20, base=50), r=9), width=100, height=100, duration=1)\n")
    main(["gif", str(file), "--width", "100"])
    assert (tmp_path / "dot.gif").exists() and (tmp_path / "dot_moments.png").exists()
    assert "open it before you deliver" in capsys.readouterr().out
