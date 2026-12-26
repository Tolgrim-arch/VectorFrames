"""The inside of a body, the snakes and the dive: what they promise to who writes a medical short."""

import math

import pytest

np = pytest.importorskip("numpy")

from vectorframes import beats, recipes
from vectorframes.balloons import STYLES
from vectorframes.callouts import balloon, balloon_size, callout
from vectorframes.composition import Composition, Scene
from vectorframes.elements import Rect
from vectorframes.irasuto_care import card, drip, plaster, splash
from vectorframes.irasuto_snake import COATS, Snake
from vectorframes.project import new_project
from vectorframes.pulse import Beat, Body, Canvas, Clock, Pulse, Song, Vessel, dive, looped, names
from vectorframes.pulse.body import arrive, healed, squash
from vectorframes.pulse.canvas import Coarse
from vectorframes.pulse.film import signs, still, window


def seen(draw, t=0.0):
    c = Coarse(4, mix=0.75)
    draw(Body(c, t))
    return c.px.copy()


def test_what_breaks_on_a_beat_is_whole_before_it_and_after_it_is_repaired():
    state = healed(17, 48)
    assert state(16.9) == 0 and state(17.5) > 0.95 and state(47) > 0.95 and state(48) == pytest.approx(0, abs=1e-6)
    w = Vessel(cut={(1, 0, 0): state}, gap={(1, 0): healed(20, 47)})
    assert w.open(1, 0, 19) == 0 and w.open(1, 0, 30) > 0.95 and w.open(1, 0, 50) == 0 and w.open(-1, 0, 30) == 0
    frames = [seen(lambda b, q=q: b.vessel(w, q)) for q in (10, 30, 60)]
    assert (frames[0] != frames[1]).any() and (frames[0] == frames[2]).all()


@pytest.mark.parametrize("name", ["tissue", "skin", "red", "platelet", "white", "drop", "toxin", "antibody", "germ", "fang", "tube"])
def test_every_piece_is_drawn_and_far_from_the_picture_costs_nothing(name):
    empty = seen(lambda b: None)
    args = {"tissue": (), "skin": (), "red": (0, 0), "fang": (0, -40, 60), "tube": (0, 60)}.get(name, (0, 0))
    assert (seen(lambda b: getattr(b, name)(*args)) != empty).any()
    if name not in ("tissue", "skin"):
        assert (seen(lambda b: getattr(b, name)(3000, *args[1:])) == empty).all()


def test_the_blades_of_a_toxin_are_where_it_is_told_and_an_antibody_finds_its_ball():
    x, y = Vessel().thread(1, 0, 1)
    mx, my = Body.toxin_middle(x, y, 17, -90)
    assert mx == pytest.approx(x) and my > y + 17                                     # it cuts upwards, its ball is under the thread


def test_a_cell_that_has_not_left_yet_or_was_cleaned_is_nowhere():
    b, w = Body(Coarse(4), 0.0), Vessel(gap={(1, 0): 0})
    assert b.spill(w, 1, 0, 0, -0.1) is None and b.spill(w, 1, 0, 0, 2, gone=1) is None
    assert b.spill(w, 1, 0, 0, 2)[1] > w.half + w.thick


def test_arrive_lands_on_the_hit():
    assert arrive(0, (0, 0), (50, 80)) == pytest.approx((50, 80)) and arrive(-9, (0, 0), (50, 80)) == pytest.approx((0, 0))
    assert squash(-1) == 1 and squash(0) > 1


def test_what_touches_an_edge_of_the_picture_has_no_line_on_the_other_one():
    c = Canvas()
    before = c.px.copy()
    c.shape([(-30, 200), (20, 200), (20, 260), (-30, 260)], ("#ff0000", "#ff8800"), outline="#ffffff")
    assert (c.px[:, -40:] == before[:, -40:]).all()


@pytest.mark.parametrize("facing", [1, -1])
def test_a_snake_bites_the_point_and_on_the_second_that_it_is_told(facing):
    s = Snake("s", 540, 1500, 1.4, facing=facing).strike(1.0, to=(540 + 330 * facing, 1420))
    assert math.dist(s.fangs(1.0), (540 + 330 * facing, 1420)) < 2
    assert math.dist(s.fangs(0.5), s.fangs(1.0)) > 100 and s.head(1.0)[3] > 0.95 and s.head(3.0)[3] == 0


def test_a_snake_is_drawn_in_every_coat_and_a_traveller_does_not_strike():
    for k, coat in enumerate(COATS):
        c = Composition(scenes=[Scene("a", 1, elements=[Snake(f"s{k}", coat=coat, way=("coil", "slither")[k % 2]).element(1), Snake("t", 200).element(1)])])
        assert "path" in c.frame_svg(0.5)                                            # and no two pieces have the same id
    with pytest.raises(ValueError, match="does not strike"):
        Snake("s", way="slither").strike(1, to=(0, 0))


def film(back=False):
    v = Pulse(Clock(120, 1), Song(Clock(120, 1), "curious", [(0, "pad")]))

    @v.scene(0, 4, "#ffffff")
    def all_of_it(s):
        return [dive("dv", [Rect("out", x=540, y=960, w=1080, h=1920, fill="#00ff00")], [s.pixels("in", lambda c, t: c.fill("#ff0000"))], s.at(2), dur=0.6, x=300, y=1500, back=back)]

    return v


@pytest.mark.parametrize("back", [False, True])
def test_a_dive_arrives_on_its_beat_and_comes_back(back):
    from vectorframes.pulse.film import frame

    v = film(back)
    first, last = (np.asarray(frame(v, t, 0.1).convert("RGB")).astype(int) for t in (0.2, 1.05))
    red, green = (last, first) if not back else (first, last)
    assert (red[..., 0] > 200).all() and (red[..., 1] < 60).all() and (green[..., 1] > 200).all()


def test_a_window_of_pixels_lives_in_any_scene():
    c = Composition(scenes=[Scene("a", 1, elements=[window("in", lambda c, t: Body(c, t).tissue())])])
    assert "data:image/png" in c.frame_svg(0.5)


@pytest.mark.parametrize("scenes", [True, False])
def test_a_bare_sign_has_letters_and_no_card(scenes):
    v = film() if scenes else Pulse(Clock(120, 1), Song(Clock(120, 1), "curious", [(0, "pad")]))
    if not scenes:
        v.draw(lambda c, t: c.fill("#203040"))
    plain = np.asarray(v.image(0.4)).astype(int)
    v.sign(0, 4, ["EL VENENO", "*LA CORTA*"], bare=True)
    changed = (np.abs(np.asarray(v.image(0.4)).astype(int) - plain).sum(-1) > 30).mean()
    assert 0.005 < changed < 0.12


def test_a_still_background_is_painted_once_for_all_frames(monkeypatch, tmp_path):
    from vectorframes import preview

    monkeypatch.setattr("tempfile.tempdir", str(tmp_path))
    painted, real = [], preview.svg_png
    monkeypatch.setattr(preview, "svg_png", lambda svg, zoom=1.0: painted.append(zoom) or real(svg, zoom))
    page = Rect("page", x=540, y=960, w=1080, h=1920, fill="#123456")
    c = Composition(scenes=[Scene("a", 1, elements=[still("bg", page, zoom=0.5)])])
    assert c.frame_svg(0.1) == c.frame_svg(0.6) and painted == [0.5] and len(list((tmp_path / "vectorframes-stills").iterdir())) == 1


def test_a_closed_wound_leaves_the_skin_whole():
    assert (seen(lambda b: b.skin(wound=0.0)) == seen(lambda b: b.skin(wound=1e-9))).all()
    row = seen(lambda b: b.skin(-60))
    assert not (row[:, :, 2] > row[:, :, 0])[row.shape[0] // 2 - 5 : row.shape[0] // 2, 40:50].any()                  # no dark hole between the cells of the middle


@pytest.mark.parametrize(("request_", "medical"), [
    ("haz un short médico como el de la mordedura, de cómo se cierra un corte en el dedo", True), ("shorts de información médica, como hemorragias", True), ("¿Qué pasa en tu cuerpo cuando te pica una abeja?", True), ("un video como el de la mordedura de serpiente", True),
    ("a medical short about a burn", True), ("un video médico con voz en off sobre la gripe", False), ("un video sobre una polémica médica", False), ("un short de GitHub", False), ("un video narrado: qué pasa en tu cuerpo si no duermes", False)])
def test_a_request_for_a_medical_short_is_recognised(request_, medical):
    assert (getattr(recipes.find(request_), "skill", "") == "vf-medical-short") is medical


def test_a_medical_short_starts_from_a_film_that_works_and_does_not_let_it_through(tmp_path):
    d = new_project(tmp_path, "corte", request="haz un short médico de cómo se cierra un corte")
    brief = (d / "brief.md").read_text(encoding="utf-8")
    assert "- Style: vector-irasutoya, pixelbeat\n- Format: pulse\n- Recipe: vf-medical-short" in brief and not (d / "script.md").exists()
    v = beats.load(d / "video.py")
    assert v.check() == [] and v.clock.duration == 32
    (d / "research.md").write_text("# Research\n## Facts\n" + "".join(f"- Fact {k} | https://www.who.int/{k} | 2026-12-25\n" for k in range(4)) + "## Disputed or unknown\n- x\n## Oddest true thing\nIt is odd.\n", encoding="utf-8")
    plan = (d / "beats.md").read_text(encoding="utf-8")
    assert beats.plan_problems(plan)                                                     # the map of the starter is only shown
    assert "vf-medical-short" in " ".join(beats.status(d).read)
    (d / "beats.md").write_text("## Question\nq\n## Tempo\n- 120\n## Map\n- 0..8: a | b\n- 8..32: a | b\n- 32..64: a | b\n## Loop\nl\n", encoding="utf-8")
    assert any("starter" in p for p in beats.status(d).problems)
    assert new_project(tmp_path, "voz", request="un short médico de un corte", format="voice").joinpath("script.md").is_file()


def test_the_shot_of_a_loop_is_the_same_one_from_both_ends():
    v = Pulse(Clock(120, 4), Song(Clock(120, 4), "engine", [(0, "kick")]))
    seen_at = []
    draw = lambda at, dur: [Rect("r", x=Beat(lambda t: 100 * t), y=at(2), w=10, h=10, fill="#fff")] if not seen_at.append((at(-4), at(2), dur)) else []
    v.scene(0, 8)(lambda s: looped(s, 12, draw))
    v.scene(8, 12)(lambda s: [])
    v.scene(12, 16)(lambda s: looped(s, 12, draw))
    film = v.film
    assert seen_at == [(0, 3, 6)] * 2
    x = lambda t: film.frame_svg(t).split('id="', 1)[1]
    assert "200" in x(0.0) and "200" not in x(1.0) and "196.6" in x(8 - 1 / 30)


@pytest.mark.parametrize("icon", ["tie", "cut", "suck", "wash", "dry", "cover"])
def test_cards_plasters_and_drops_are_drawn(icon):
    for e in (card("c", icon, "ATAR", 0.5, ok=icon == "wash"), plaster("p", at=0.2), splash("s", 0.4), drip("d", [0.5])):
        assert len(e.to_svg(0.6, "")) > 200
    with pytest.raises(ValueError, match="no icon"):
        card("c", "nothing", "X", 0)


def test_a_dive_near_an_edge_never_shows_what_is_beyond_the_scene():
    for x, y, back in ((330, 1800, True), (1050, 60, False)):
        g = dive("d", [Rect("all", x=540, y=960, w=1080, h=1920, fill="#fff")], [], 1.0, x=x, y=y, back=back)
        world = g.children[0]
        for t in (0.2, 0.25, 0.3, 0.4, 0.5, 0.7, 0.9, 1.0):
            k, px, py = (world.prop(n, t) for n in ("scale_x", "x", "y"))
            assert px - x * k <= 1e-6 and py - y * k <= 1e-6 and px + (1080 - x) * k >= 1080 - 1e-6 and py + (1920 - y) * k >= 1920 - 1e-6


# ----------------------------------------------------------------------------- the names of things (pulse/names.py)
def named(*, name=True, **kw):
    v = Pulse(Clock(120, 4), **kw)
    v.on("hit", [0, 4, 8, 12], "pop")

    def inside(c, t):
        b = Body(c, t)
        b.red(-60 + 20 * t, 40, 16)
        b.red(300, 40, 16)
        if v.clock.to_beat(t) > 8:
            b.germ(60, 90, who="g")

    @v.scene(0, 16)
    def only(s):
        return [s.pixels("in", inside)]
    if name:
        v.name(1, 6, "red")
        v.name(9, 14, "germ:g", "SALMONELLA", note="viene en la comida")
    return v


def test_a_name_follows_its_thing_and_its_card_stays_in_the_safe_area():
    v = named()
    red = v.signs[0]
    assert (red.data["text"], red.data["note"]) == names.KNOWN["es"]["red"]
    a, b = (names.where(v, red, "red", t) for t in (1.0, 2.0))
    assert b[2] - a[2] == pytest.approx(20) and names.chosen(v, red, "red") == 0          # the one that is in sight, not the one outside
    x, y = names.place(v, red, 1.0)
    w, h = names.size(v, red.data["text"], red.data["note"])
    assert x - w / 2 >= names.SAFE[0] and x + w / 2 <= names.SAFE[2] and y - h / 2 >= names.SAFE[1] and y + h / 2 <= names.SAFE[3]
    assert not (abs(x - a[2]) < w / 2 and abs(y - a[3]) < h / 2)                          # it does not cover what it names
    assert any("SALMONELLA" in e.to_svg(0.0) for e in signs(v, 5.5)) and not signs(v, 3.5)


def test_the_order_of_the_pieces_does_not_change_with_what_is_in_sight():
    def order(x):
        c = Coarse(4)
        b = Body(c, 0.0, at=(x, 0))
        for k in range(3):
            b.red(100 * k, 0)
        return {m[1]: round(m[2] + x - 180) for m in c.marks}
    assert order(0)[1] == 100 and 0 not in order(250) and order(250)[1] == 100


def test_check_says_what_nobody_has_named():
    assert not [e for e in named().check() if "nobody says" in e or "points at nothing" in e]
    missing = [e for e in named(name=False).check() if "nobody says" in e]
    assert len(missing) == 2 and "GLÓBULO ROJO" in missing[0] and "BACTERIA" in missing[1]
    v = named(name=False, language="en")
    v.known("germ")
    assert len(m := [e for e in v.check() if "nobody says" in e]) == 1 and "RED BLOOD CELL" in m[0]
    v = named()
    v.name(2, 6, "germ:g")
    assert any("points at nothing" in e for e in v.check())
    late = named(name=False)
    late.name(12, 15.5, "red")
    assert any("its name comes at 12" in e for e in late.check())


def test_a_name_needs_what_only_the_author_knows():
    v = named(name=False)
    with pytest.raises(ValueError, match="no usual name"):
        v.name(1, 5, "virus")
    with pytest.raises(ValueError, match="needs its text"):
        v.name(1, 5, (100, 200), "RODILLA")
    v.name(1, 5, (100, 200), "RODILLA", to=(200, 300))
    v.say(1, 5, "¡Ay!", "red")
    assert len(signs(v, 1.5)) == 2


def test_names_are_also_written_in_a_video_that_is_all_pixels():
    v = Pulse(Clock(120, 2))
    v.draw(lambda c, t: Body(c, t).red(0, 40, 16))
    v.name(1, 6, "red")
    v.say(1, 6, "¡Hola!", "red")
    assert {x for x, _ in v.canvas(1.5).texts} >= {"GLÓBULO ROJO", "lleva el oxígeno", "¡Hola!"}


def test_a_balloon_stays_in_the_frame_and_a_callout_leaves():
    assert "ROJO" in callout("a", "ROJO", (100, 100), (500, 500), start=1, end=2).to_svg(1.5)
    assert callout("a", "ROJO", (100, 100), (500, 500), start=1, end=2).prop("opacity", 2.0) == 0
    for style in STYLES:
        b = balloon("b", "Una frase larga", (20, 500), style=style)
        box = next(k for k in b.children if k.id == "b_box")
        assert 20 + box.prop("x", 1) - balloon_size("Una frase larga", style=style)[0] / 2 >= 0
