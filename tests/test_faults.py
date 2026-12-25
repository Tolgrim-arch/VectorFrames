"""The digital failures: they never blink fast enough to hurt, the world is whole before them, and each one works over a place and over a flat scene, with its sound."""

import math

import pytest

from vectorframes import Composition, Group, Rect, Scene, Text
from vectorframes.cli import main
from vectorframes.composition import compile_hyperframes
from vectorframes.faults import KINDS, Glitch, apart, chequered, fault, kind_of, redrawn, sad_face, screened, wired
from vectorframes.faults_power import _Spark, arc, dark_light, sparks
from vectorframes.irasuto import Irasuto
from vectorframes.placeview import browser
from vectorframes.scenery import scenery
from vectorframes.shaders import retimed
from vectorframes.sound import SoundDesign
from vectorframes.weather import weather


def page(elements, out, dur=4.0):
    """The page of the video; it refuses two elements with one id."""
    return compile_hyperframes(Composition(scenes=[Scene("s", dur, elements=elements)]), out)


def flat():
    return [Rect("sky", x=540, y=960, w=1080, h=1920, fill="#8fc9e6"), Rect("house", x=540, y=1200, w=400, h=500, fill="#f0d9b8"), Group("title", x=540, y=400, children=[Text("tt", text="Hola", x=0, y=0, size=90)])]


def seen(elements, t, id):
    """The opacity of an element at t."""
    return next(e.prop("opacity", t) for x in elements for e in x.iter() if e.id == id)


def test_a_failure_answers_to_its_names_in_both_languages():
    said = {"pantalla azul": "bluescreen", "Apagón": "blackout", "píxeles": "pixels", "fallo gráfico": "glitch", "blue-screen": "bluescreen"}
    assert {k: kind_of(k) for k in said} == said
    names = [n for k, (others, _) in KINDS.items() for n in (k, *others)]
    assert len(names) == len(set(names))
    with pytest.raises(ValueError, match="apagon"):
        fault("earthquake")


# ---- nobody is hurt
def test_failures_never_blink_fast_enough_to_hurt():
    with pytest.raises(ValueError, match="epilepsy"):
        fault("glitch", at=(1.0, 1.5))
    with pytest.raises(ValueError, match="epilepsy"):
        fault("blackout", at=1.0, bursts=(1.0, 1.3))
    assert apart((3, 1)) == (1.0, 3.0)
    f, dark = fault("glitch", at=(1.0, 2.0, 3.0)), fault("blackout", at=1.0, back=3.0)
    for state in (lambda t: f.level(t) > 0, lambda t: f.level(t) > 1, dark.lit):
        v = [state(k / 30) for k in range(150)]
        on = [k / 30 for k in range(1, 150) if v[k] and not v[k - 1]]
        assert all(sum(a <= b < a + 1 for b in on) <= 3 for a in on)            # the limit of WCAG 2.3.1 is three in any second


def test_the_world_is_whole_before_it_fails_and_stays_broken_only_if_told():
    f = Glitch(at=(1.0, 2.5))
    assert [f.level(t) for t in (0, 0.99, 1.02, 1.8, 2.52, 3.9)] == [0, 0, 1, 1, 2, 2]
    assert f.force(0.99) == f.force(1.8) == 0 < f.force(1.05)
    assert Glitch(at=1.0, stays=False).level(1.8) == 0
    b = fault("bluescreen", at=1.4)
    assert b.clock(0.2) == 0.2 and b.clock(1.6) == b.clock(3.0)                 # frozen
    assert all(b.clock(k / 30) >= b.clock((k - 1) / 30) - 0.5 for k in range(1, 120))
    d = fault("blackout", at=1.0, back=3.0)
    assert d.stage(0.2) == 0 and d.stage(2.0) == 3 and d.stage(3.5) == 0
    assert [d.stage(1.0 + 0.16 * k + 0.01) for k in range(3)] == [1, 2, 3]       # far lamps first


def test_what_cannot_be_is_said():
    for wrong, why in ((lambda: fault("pixels", way="up"), "way"), (lambda: fault("pixels", cell=5), "cell"), (lambda: fault("glitch", dur=3), "burst"), (lambda: fault("blackout", at=1, back=1.5), "back"),
                       (lambda: fault("glitch", at=()), "at="), (lambda: fault("glitch", at=5).around(4, *flat()), "scene"), (lambda: fault("glitch").around(4), "around"), (lambda: fault("blackout", sparks=(1, 2)).over(scenery("noodle-stall", "night"), 4), "metres")):
        with pytest.raises(ValueError, match=why):
            wrong()


# ---- the four over a place and over a flat scene
@pytest.mark.parametrize("kind", KINDS)
def test_each_failure_is_one_scene_over_a_place(kind, tmp_path):
    ana = Irasuto("ana", finish="soft_chalk")
    place = scenery("noodle-stall", "night").stand(ana, "guest", tall=1.5)
    index = page(fault(kind, at=1.0).over(place, 4.0, things=[Text("title", text="Hola", x=540, y=300, size=90)]), tmp_path)
    assert index.stat().st_size < 6e6


@pytest.mark.parametrize("kind", KINDS)
def test_each_failure_is_one_scene_around_flat_things(kind, tmp_path):
    page(fault(kind, at=1.0).around(4.0, *flat()), tmp_path)


def test_a_bolt_takes_the_light_away(tmp_path):
    storm = weather("storm", "night", strikes=(1.0,))
    page(fault("blackout", at=1.05).over(scenery("tokyo-street", storm.light), 4.0, weather=storm), tmp_path)


def test_only_one_world_is_painted_at_a_time():
    out = fault("glitch", at=1.0).over(scenery("noodle-stall", "noon"), 4.0)
    for t in (0.5, 1.02, 3.0):
        assert sorted(seen(out, t, i) for i in ("place_now", "place_in_b1")) == [0, 1]
    assert seen(out, 0.5, "place_now") == 1 and seen(out, 3.0, "place_in_b1") == 1


def test_a_place_can_be_frozen():
    p = scenery("moving-train", "noon").element("p", 4.0)
    still = retimed(p, lambda t: min(t, 1.0), "_x")
    assert still.to_svg(1.0) == still.to_svg(3.0) and p.to_svg(1.0) != p.to_svg(3.0)


# ---- the pieces
def test_sparks_bounce_and_never_go_under_the_floor():
    import random

    g = _Spark(random.Random(4), 0.0, 1.0)
    y = [g.where(k / 200, 2.0)[1] for k in range(300)]
    assert min(y) >= 0 and y[0] == 2.0
    low = next(k for k in range(1, 299) if y[k] <= y[k - 1] and y[k] < y[k + 1])
    assert y[low] < 0.1 and max(y[low:]) < 2.0                                   # it falls, and jumps less than it fell


def test_sparks_and_electricity_are_seen_only_at_their_second(tmp_path):
    for e in (sparks("s", 1.0, x=500, y=600), arc("a", 1.0, (200, 300), (800, 500))):
        lines = lambda t, e=e: [x.to_svg(t) for x in e.children]
        assert lines(0.5) != lines(1.1) and all(math.isfinite(len(x)) for x in lines(1.1))
    page([sparks("s", 1.0), arc("a", (1.0, 2.0), (200, 300), lambda t: (800, 500 + 9 * t)), sad_face("f"), redrawn("r", [Rect("rr", w=9, h=9)], 1.0)], tmp_path)


def test_a_blackout_leaves_no_lamp():
    for name in ("night", "noon"):
        p = scenery("noodle-stall", name)
        assert dark_light(p).lamps == 0
    assert dark_light(scenery("noodle-stall", "night")).stars > scenery("noodle-stall", "night").light.stars


def test_broken_sheets_keep_their_outline():
    p = scenery("noodle-stall", "noon")
    s = max(p.sheets, key=lambda s: len(s.marks))
    assert chequered(s).body[0][0] == s.body[0][0] and wired(s).body != s.body


@pytest.mark.parametrize("when", ["night", "noon"])
def test_signs_turn_into_blue_screens_by_day_too(when):
    p = scenery("shibuya", when)
    assert sum(screened(p, s, "#0b5fd8") is not None for s in p.sheets) >= 8


# ---- the sound
@pytest.mark.parametrize("kind", KINDS)
def test_each_failure_sounds_at_its_second(kind, tmp_path):
    np = pytest.importorskip("numpy")
    import wave

    d = SoundDesign(4.0)
    fault(kind, at=1.5).sound(d, 0.0, 4.0)
    d.export(tmp_path / "a.wav")
    with wave.open(str(tmp_path / "a.wav")) as w:
        rate, x = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()) / 32768
    loud = lambda a, b: float(np.sqrt((x[int(a * rate):int(b * rate)] ** 2).mean()))
    assert loud(1.5, 2.2) > 3 * loud(0.0, 0.4) and np.abs(x).max() <= 1.0


# ---- seen
def test_the_command_paints_a_place_that_fails(tmp_path):
    if browser() is None:
        pytest.skip("no browser")
    from PIL import Image

    assert main(["place", "noodle-stall", "--fault", "pantalla azul", "--moment", "noon", "--at", "3.4", "-o", str(tmp_path)]) == 0
    r, _, b = Image.open(next(tmp_path.glob("*bluescreen*.png"))).convert("RGB").resize((1, 1)).getpixel((0, 0))
    assert b > 150 and b > r + 60


def test_preview_real_is_the_picture_of_the_video(tmp_path):
    if browser() is None:
        pytest.skip("no browser")
    from vectorframes.preview import contact_sheet

    comp = Composition(scenes=[Scene("s", 1.0, background="#ff0000", elements=[])])
    from PIL import Image

    im = Image.open(contact_sheet(comp, tmp_path / "a.png", at=[0.2, 0.7], real=True)).convert("RGB")
    assert im.getpixel((60, 200))[0] > 240 and im.getpixel((360, 200))[0] > 240


def test_heavy_scripts_leave_the_page(tmp_path):
    """HyperFrames refuses a page of more than 16 MB; ten lit places have more."""
    index = page([scenery("noodle-stall", "noon").element("p", 1.0)], tmp_path, 1.0)
    files = list((tmp_path / "js").glob("*.js"))
    assert files and all(f'src="js/{f.name}"' in index.read_text() for f in files) and index.stat().st_size < 200_000
    page([Rect("r", w=9, h=9)], tmp_path, 1.0)
    assert not (tmp_path / "js").exists()
