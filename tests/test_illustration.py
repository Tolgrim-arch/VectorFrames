"""Drawing tools: colour, outlines, SVG in and out, characters, perspective, nature, charts, particles and the `draw` command."""

import xml.etree.ElementTree as ET

import pytest

from vectorframes import Ellipse, Path, Rect, Scene, colour, compile_hyperframes, keys
from vectorframes.character import EXTRAS, FEELINGS, GESTURES, HAIR, HANDS, TOPS, Character, hand
from vectorframes.charts import bars, gauge, git_tree, graph, line, pictogram, share, short
from vectorframes.cli import main
from vectorframes.composition import Composition
from vectorframes.drawing import blob, bounds, curve, leaf, mirror, soft, solid, symmetric, tube
from vectorframes.nature import TREES, bush, cloud, grass, ridge, rock, tree, water
from vectorframes.particles import confetti, drift, dust, rays, ring, sparks
from vectorframes.pathmath import segments, transform
from vectorframes.space import Space, stack
from vectorframes.svgfile import illustration, load_svg, moves, save_svg, svg_text


def ok(*els, t=0.5, seconds=2.0):
    """It draws at several moments, with unique ids, as XML that parses."""
    comp = illustration(*els, duration=seconds)
    comp.scenes[0].check_ids()
    for at in (0.0, t, seconds):
        ET.fromstring(svg_text(comp, at))
    ET.fromstring(svg_text(comp))
    return comp


def test_shadows_are_darker_and_keep_the_material():
    for c in ("#d9573f", "#3f7f86", "#e0a030", "#eeb890"):
        assert colour.lch(colour.shadow(c))[0] < colour.lch(c)[0] < colour.lch(colour.light(c))[0]
    assert colour.haze("#204030", "#f0e0c0", 1).lower() == "#f0e0c0" and colour.haze("#204030", "#f0e0c0", 0).lower() == "#204030"
    p = colour.palette("#d9573f")
    assert len({p[k] for k in ("field", "ink", "main", "second", "accent")}) == 5


def test_changing_colours_reach_the_picture_and_the_html(tmp_path):
    c = colour.colours((0, "#ff0000"), (1, "#0000ff", "linear"))
    r = Rect("r", w=10, h=10, fill=c)
    assert "#ff0000" in r.to_svg(0).lower() and "#0000ff" in r.to_svg(1).lower()
    compile_hyperframes(Composition(100, 100, 30, [Scene("a", 1, elements=[r])]), tmp_path)
    assert '"c":{"fill"' in (tmp_path / "index.html").read_text().replace(" ", "")


def test_outlines_go_through_their_points():
    d = curve([(0, 0), (100, 0), (100, 100), (0, 100)])
    assert d.endswith("Z") and bounds(d)[2] > 100                              # round: it swells beyond the corners
    assert bounds(curve([(0, 0, "corner"), (100, 0, "corner"), (100, 100, "corner")])) == pytest.approx((0, 0, 100, 100))
    x0, _, x1, _ = bounds(symmetric([(0, -90), (70, -20), (40, 60), (0, 80)]))
    assert x0 == pytest.approx(-x1, abs=0.2)
    a, b = bounds(leaf(100, 30, 20)), bounds(mirror(leaf(100, 30, 20)))
    assert (a[0], a[2]) == pytest.approx((-b[2], -b[0]), abs=0.1)
    x0, y0, x1, y1 = bounds(tube([(0, 0), (200, 0)], 40))
    assert (x1 - x0, y1 - y0) == pytest.approx((240, 40), abs=2)
    assert blob(50, seed=3) == blob(50, seed=3) != blob(50, seed=4)
    with pytest.raises(ValueError, match="3 points"):
        curve([(0, 0), (1, 1)])


def test_arcs_and_compact_paths_are_understood():
    assert bounds("M-10 0A10 10 0 0110 0") == pytest.approx((-10, -10, 10, 0), abs=0.05)
    assert bounds(transform("M0 0h10v10z", (2, 0, 0, 2, 5, 5))) == pytest.approx((5, 5, 25, 25))
    assert [k for k, _ in segments("m1 1 2 0 0 2z")] == ["M", "L", "L", "Z"]
    ok(solid("s", soft([(0, 0), (90, 0), (90, 90)]), "#d9573f", lit=0.1, rim=4, inside=[Rect("stripe")]))


LOGO = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><style>.a{fill:#112233}</style><defs><linearGradient id="g"><stop offset="0" stop-color="red"/><stop offset="1" stop-color="blue"/></linearGradient></defs>
<g transform="translate(2 2)"><path class="a" id="left" d="M0 0h8v8H0z"/><circle id="dot" cx="14" cy="4" r="4" fill="url(#g)"/></g></svg>"""


def test_a_real_logo_becomes_elements_you_can_move():
    logo = load_svg("logo", LOGO, w=180, x=540, y=700)
    assert len(logo.parts) == 2 and logo.size[0] == pytest.approx(180)
    logo.recolour(all="#ffffff")
    assert "#112233" not in ok(logo) .frame_svg(0)
    with pytest.raises(ValueError, match="filter|mask"):
        load_svg("bad", LOGO.replace("<g transform", '<filter id="f"/><g filter="url(#f)" transform'))


def test_what_moves_is_written_moving(tmp_path):
    still, live = illustration(Rect("r", x=5)), illustration(Rect("r", x=keys((0, 0), (1, 50))), Path("p", d="M0 0H9", draw=keys((0, 0), (1, 1)), stroke="#000000", stroke_width=2))
    assert not moves(still) and moves(live)
    assert "<animate" not in save_svg(still, tmp_path / "a.svg").read_text()
    text = save_svg(live, tmp_path / "b.svg").read_text()
    assert "<animate" in text and "<script" not in text
    assert "<animate" not in save_svg(live, tmp_path / "c.svg", at=0.5).read_text()


@pytest.mark.parametrize("i", range(len(GESTURES)))
def test_characters_are_drawn_with_everything(i):
    feel = list(FEELINGS)
    c = Character("c", hair=HAIR[i % len(HAIR)], top=TOPS[i % len(TOPS)], extras=(EXTRAS[i % len(EXTRAS)],), turn=(i % 3 - 1) * 0.6)
    c.feel(feel[i % len(feel)]).feel(feel[(i + 4) % len(feel)], at=0.6).pose("rest").pose(list(GESTURES)[i], at=0.5).gaze(1, 0, at=0.4).talk(0.7, 1.4)
    ok(c.element(2.0))


def test_a_character_explains_what_it_does_not_know():
    for call, word in ((lambda: Character("a", hair="mohawk"), "bob"), (lambda: Character("a").feel("meh"), "sceptic"), (lambda: Character("a").pose("dab"), "shrug"), (lambda: hand("h", "claw"), "fist")):
        with pytest.raises(ValueError, match=word):
            call()
    ok(*[hand(f"h{k}", s) for k, s in enumerate(HANDS)])


def test_one_expression_and_one_mouth_at_a_time():
    face = Character("c").feel("happy").feel("angry", at=1.0)._face(3.0)
    mouths = [e for e in face.children if e.id.startswith("c_face_m_")]
    for t in (0.0, 0.9, 1.1, 2.9):
        assert sum(e.prop("opacity", t) for e in mouths) == 1


def test_perspective():
    sp = Space(1080, 1920, horizon=900, eye=1.6)
    assert sp.at(0, 5)[:2] == (540, pytest.approx(900 + 1080 * 1.6 / 5))
    assert sp.point(3, 1.6, 7)[1] == pytest.approx(900)                         # eye level is on the horizon at any distance
    assert sp.at(0, 4)[2] == pytest.approx(2 * sp.at(0, 8)[2])
    assert sp.outline([(-1, 0, -5), (1, 0, -5), (1, 0, -1)]) == "" and max(map(abs, bounds(sp.outline([(-1, 0, -5), (1, 0, -5), (1, 0, 5), (-1, 0, 5)])))) < 40000
    with pytest.raises(ValueError, match="behind the camera"):
        sp.at(0, -1)
    names = lambda g: {c.id for c in g.children}
    assert "b_left" in names(sp.box("b", 3, 4, 1, 1, 1, "#aa8866")) and "b_right" in names(sp.box("b", -3, 4, 1, 1, 1, "#aa8866"))
    ok(sp.room("r", 5, 3, 6, "#ccbbaa", "#886644"), sp.building("h", 4, 9, 6, 9, 6, "#c98f6a", lit=0.4), sp.building("i", -5, 9, 6, 6, 6, "#7fa0a8", roof="gable", shop="#c4553d"),
       *stack((4, Rect("near")), (9, Rect("far"))))
    assert [e.id for e in stack((4, Rect("near")), (9, Rect("far")))] == ["far", "near"]


def test_nature():
    ok(*[tree(k, k, 400, seed=i) for i, k in enumerate(TREES)], bush("b", flowers="#ffffff"), rock("ro", moss="#557744"), grass("g"), cloud("cl"), water("w", 500, 200), *[ridge(k, "#557744", kind=k) for k in ("hills", "mountains", "trees")])
    with pytest.raises(ValueError, match="pine"):
        tree("t", "cactus")


def test_charts_are_true_to_the_numbers():
    b = bars("b", {"a": 200, "b": 50}, at=None)
    w = {e.id: e.w for e in b.children if isinstance(e, Rect)}
    assert w["b_b0"] == pytest.approx(4 * w["b_b1"])
    assert [short(v) for v in (950, 12400, 3_000_000)] == ["950", "12.4k", "3M"]
    ok(b, bars("c", {"x": 3, "y": 9}, flat=False, focus="y"), line("l", [(1, 3), (2, 9), (3, 4)], marks={2: "peak"}), share("s", 0.37, label="use it"), gauge("ga", 0.7), pictogram("p", 3, 10, lambda i, c: Ellipse(i, fill=c)))
    for bad in (lambda: bars("b", {"a": -1}), lambda: bars("b", {"a": 1}, focus="z"), lambda: share("s", 37), lambda: gauge("g", 2), lambda: line("l", [(1, 1)]), lambda: pictogram("p", 11, 10, lambda i, c: Rect(i))):
        with pytest.raises(ValueError):
            bad()


def test_diagrams():
    ok(graph("g", {"App": (100, 100), "API": (500, 100), "DB": (500, 500, Rect("own"))}, [("App", "API"), ("API", "DB", "SQL")]), git_tree("t", [("a", 0), ("b", 1, ["a"], "branch"), ("c", 0), ("m", 0, ["c", "b"], "merge")]))
    with pytest.raises(ValueError, match="not a node"):
        graph("g", {"App": (0, 0)}, [("App", "Db")])


def test_particles_wait_for_their_cause():
    fx = [confetti("c", 0.5), sparks("s", 0.5), dust("d", 0.5), ring("r", 0.5)]
    for g in fx:
        seen = lambda t, g=g: sum(e.prop("opacity", t) > 0 for e in g.children)
        assert seen(0.3) == 0 and seen(0.55) > 0
    ok(*fx, rays("ra"), drift("dr", 1080, 1350), drift("up", 1080, 1350, fall=-60))


def test_draw_command(tmp_path, capsys):
    f = tmp_path / "cat.py"
    f.write_text("from vectorframes import *\nfrom vectorframes.svgfile import illustration\ncomposition = illustration(Group('cat', x=300, y=300, children=[Ellipse('head', x=keys((0, 0), (1, 90)))]), width=600, height=600)\n")
    pytest.importorskip("resvg_py")
    assert main(["draw", str(f), "--of", "head"]) == 0
    assert "animated" in capsys.readouterr().out and {p.name for p in tmp_path.iterdir()} >= {"cat.svg", "cat.png", "cat_study.png"}
    assert main(["draw", str(f), "--of", "dog"]) == 2 and "cat" in capsys.readouterr().err
    assert main(["draw", str(f), "--at", "9"]) == 2


@pytest.mark.parametrize("name", ["iris #e0a030", "wipe-left #e0a030", "wipe-down"])
def test_iris_and_wipe_cover_the_cut(name):
    from vectorframes.storyboard import Beat, Storyboard

    beats = [Beat(1, "one", None, {"transition out": name}), Beat(2, "two", None, {})]
    (beats[0].start, beats[0].end), (beats[1].start, beats[1].end) = (0.0, 2.0), (2.0, 4.0)
    sb = Storyboard.__new__(Storyboard)
    sb.beats = beats
    out, into = (sb._curtains(k, 1080, 1920) for k in (0, 1))
    tint = "#e0a030" if "#" in name else "#14171d"
    assert out and into and all(e.fill == tint for e in out + into)
    for els, t in ((out, 2.0), (into, 0.0)):                                   # at the cut the sheet covers the whole frame
        full = next(e for e in els if isinstance(e, Rect))
        assert full.prop("opacity", t) == 1 and (full.prop("x", t), full.prop("y", t)) == pytest.approx((540, 960), abs=1)
    ok(*out)
