"""Machines that move as the real ones, and ways to see inside: what is drawn is measured, not looked at."""

import importlib.util
import itertools
import math
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
from PIL import Image, ImageDraw

from vectorframes.pulse import Camera, Canvas, Clock, Paint, Pulse, Spin, ball, box, copies, cylinder, join
from vectorframes.pulse.canvas import Coarse
from vectorframes.pulse.machines import Chain, ElectricMotor, Engine, GearTrain, Planetary, Rack, Ram, battery, involute
from vectorframes.pulse.xray import Layer, Layers, lens, see, sweep, veil

RED, BLUE, GREEN = (Paint((c,), flat=1) for c in ("#ff0000", "#0000ff", "#00ff00"))
FRONT = Camera((0, 0, 0), 0.0, 0.0, 20, centre=(180, 320))


def area(outline, angle, at, scale=60, size=1400):
    """Pixels of an outline, turned and moved."""
    c, s = math.cos(angle), math.sin(angle)
    p = np.asarray(outline) @ np.array([[c, s], [-s, c]]) + at
    im = Image.new("1", (size, size))
    ImageDraw.Draw(im).polygon([(float(x * scale + size / 2), float(y * scale + size / 2)) for x, y in p], fill=1)
    return np.array(im)


def drawn(mesh, cam=FRONT, **k):
    return Canvas(line="#000000").fill("#ffffff").solids(mesh, cam, outline=False, **k)


# ----------------------------------------------------------------------------- gears
@pytest.mark.parametrize("teeth", [(12, 30), (17, 24), (10, 10)])
def test_teeth_enter_the_gaps_and_never_cross(teeth):
    g = GearTrain(list(teeth), angles=[37])
    a, b = (involute(n, g.module) for n in teeth)
    tooth = area(a, 0, (0, 0)).sum() / teeth[0]
    away = np.array(g.centres[1])
    for turns in np.linspace(0, 0.31, 7):
        # seen from the point where they touch
        p = np.array(g.contact(0))
        one, two = area(a, g.angle(0, turns), -p), area(b, g.angle(1, turns), away - p)
        assert (one & two).sum() < 0.03 * tooth


def test_a_gearbox_reduces_what_its_numbers_say():
    g = GearTrain([12, (36, 12), 48], angles=[0, 90])
    assert g.ratios[2] == pytest.approx(1 / 12) and g.turns(1, 3) == pytest.approx(-1) and g.period == 12
    with pytest.raises(ValueError, match="1 angles"):
        GearTrain([12, 24], angles=[0, 90])


def test_planets_mesh_with_the_sun_and_with_the_ring_all_the_way():
    p = Planetary(12, 15, 3)
    assert p.ratio == 4.5
    for turns in (0, 0.17, 1.3):
        for k in range(3):
            a = k * math.tau / 3 + p.arm(turns)
            # towards the ring there is a tooth of the planet exactly where the ring has its gap
            tooth = (p._planet_angle(k, turns) - a) * p.planet
            gap = (p._phase - a) * p.ring
            assert math.cos(tooth - gap) == pytest.approx(1, abs=1e-6)
    with pytest.raises(ValueError, match="do not fit"):
        Planetary(12, 15, 4)
    with pytest.raises(ValueError, match="touch"):
        Planetary(12, 30, 6)


def test_a_rack_goes_as_far_as_the_edge_of_its_gear():
    assert Rack(14, module=0.5).travel(1) == pytest.approx(math.pi * 7)


# ----------------------------------------------------------------------------- chains
@pytest.mark.parametrize("wheels", [[(0, 0, 10), (9, 1, 22)], [(0, 0, 12), (9, 2, 24), (4, 2.2, 9, -1)], [(0, 0, 10), (2, 8, 20), (-2, 8, 20)]])
def test_a_chain_closes_and_its_pins_sit_in_the_gaps(wheels):
    c = Chain(wheels)
    assert c.links % 2 == 0 and c._length == pytest.approx(c.links, abs=1e-6)
    for turns in (0, 0.13, 2.4):
        pins = [c.at(i, turns) for i in range(c.links + 1)]
        assert pins[0] == pytest.approx(pins[-1], abs=1e-5)
        steps = [math.dist(a[:2], b[:2]) for a, b in itertools.pairwise(pins)]
        assert min(steps) > 0.97 * c.pitch and max(steps) < 1.03 * c.pitch
        for i, (x, y, n, _) in enumerate(c.wheels):
            touching = [math.atan2(py - y, px - x) for px, py, _ in pins if abs(math.dist((px, py), (x, y)) - c.radius(i)) < 1e-4 * c.pitch]
            assert touching
            for a in touching:
                assert math.cos((a - c.angle(i, turns)) * n) < -0.98                 # half a step from a tooth: a gap


def test_a_chain_says_why_it_cannot_be():
    for wheels, says in (([(0, 0, 12)], "two sprockets"), ([(0, 0, 12), (1, 0, 24)], "too close"), ([(0, 0, 12), (9, 2, 24), (3, 6, 9, -1)], "from outside")):
        with pytest.raises(ValueError, match=says):
            Chain(wheels)


# ----------------------------------------------------------------------------- engines and motors
@pytest.mark.parametrize(("layout", "n", "strokes"), [("inline", 1, 4), ("inline", 1, 2), ("inline", 4, 4), ("inline", 6, 4), ("v", 2, 4), ("v", 8, 4), ("boxer", 4, 4)])
def test_an_engine_fires_when_its_piston_is_at_the_top(layout, n, strokes):
    e = Engine(n, layout=layout, strokes=strokes)
    ck = Clock(120, 4)
    spin = Spin(ck, 60, [(0, 1)])
    hits = e.fires(spin)
    assert len(hits) == n * 8 / (strokes / 2)                                      # 8 turns
    for i in range(n):
        t = e.fires(spin, cylinder=i)[0]
        assert e.height(i, spin.turns(t)) == pytest.approx(e.r + e.rod, abs=1e-6)
        assert e.stroke_of(i, spin.turns(t) + 0.01) == 0 and e.stroke_of(i, spin.turns(t) - 0.01 + e.cycle) == 3
        for turns in np.linspace(0, 2, 9):                                         # the rod always joins the pin of the crankshaft and the one of the piston
            a = e._pin0(i) - turns * math.tau
            pin, top = e.r * np.array([math.cos(a), math.sin(a)]), e.height(i, turns) * np.array([math.cos(e.banks[i]), math.sin(e.banks[i])])
            assert math.dist(pin, top) == pytest.approx(e.rod)


def test_the_v8_shares_its_pins_and_the_valves_never_hit_the_piston():
    e = Engine(8, layout="v")
    pins = sorted({round(math.degrees(e._pin0(i)) % 360) for i in range(8)})
    assert len(pins) == 4                                                          # two rods on each one, at 90 degrees
    one = Engine(1)
    for turns in np.linspace(0, 2, 80):
        if max(one.lift(0, turns)) > 0:
            crown = one.height(0, turns) + 0.45 * one.bore
            assert one.deck - 0.12 * one.bore * max(one.lift(0, turns)) - 0.02 * one.bore > crown - 1e-6


@pytest.mark.parametrize("coils", [3, 6, 9, 12])
def test_the_coils_always_pull_the_rotor_forward(coils):
    m = ElectricMotor(coils)
    for turns in np.linspace(0, 1, 97):
        now = [m.current(k, turns) for k in range(coils)]
        assert now.count(1) == now.count(-1) == coils // 3
        # red magnets are at the sine side; the push is the sum over the coils
        push = sum(q * math.sin(m.poles / 2 * (k * math.tau / coils - (turns + 1e-9) * math.tau)) for k, q in enumerate(now))
        assert push > 0
    with pytest.raises(ValueError, match="use 3, 6"):
        ElectricMotor(5)


def test_every_machine_is_where_it_began_after_its_period():
    for m in (GearTrain([12, 24, (36, 12), 24]), Planetary(12, 15, 3), Chain([(0, 0, 10), (9, 1, 20)]), Engine(1), ElectricMotor(6)):
        a, b = (m.mesh(k) for k in (0.0, float(m.period)))
        assert np.allclose(np.sort(a.v, 0), np.sort(b.v, 0), atol=1e-5), type(m).__name__


def test_a_ram_pushes_its_eye():
    r = Ram(2, 6)
    assert r.tip(1)[1] - r.tip(0)[1] == pytest.approx(6)
    assert r.mesh(0.5, "z>0").c.any()


# ----------------------------------------------------------------------------- cuts and X-rays
def test_a_cut_shows_solid_material_and_the_inside():
    m = join([cylinder(5, 6, RED, inner=3, name="tube"), cylinder(1, 6, BLUE, name="core")])
    c = drawn(m.cut("z>0", hatch=False), Camera((0, 0, 0), 0, 0, 20, lens=1e6, centre=(180, 320)))
    px = c.image()
    assert px[320, 180].tolist() == [0, 0, 255] and px[320, 180 + 80].tolist() == [255, 0, 0] and px[320, 180 + 40].tolist() == [255, 255, 255]
    ring = (px == [255, 0, 0]).all(2).sum() / 20**2
    assert ring == pytest.approx(math.pi * (25 - 9), rel=0.02) and c.section[320, 260]
    assert drawn(m).section.sum() == 0


def test_a_corner_keeps_the_other_three_quarters_and_the_cut_follows_the_piece():
    m = box(8, 8, 8, RED, name="b").cut("x>0", "z>0", hatch=False)
    side = Camera((0, 0, 0), 0.6, 0.0, 20)
    c = drawn(m, side)
    whole = drawn(box(8, 8, 8, RED, name="b"), side)
    assert 0 < c.section.sum() and (c.image() != 255).any(2).sum() < (whole.image() != 255).any(2).sum()
    moved = drawn(m.turn("z", 0.4).move(2, 1, 0), Camera((2, 1, 0), 0.0, 0.0, 20))
    assert moved.section.sum() > 0
    a = drawn(box(8, 8, 8, RED).cut("z>1").turn("y", math.pi)).section.sum()
    assert a == 0                                                                  # its cut looks to the other side now


def test_a_cut_through_overlapping_pieces_leaves_no_holes():
    m = join([ball(3, RED, name="a"), box(2, 9, 2, RED, name="a"), copies(cylinder(0.6, 4, GREEN, name="pin"), [(1, 0, 0), (-1, 0, 0)])])
    c = drawn(m.cut("z>0.2", hatch=False))
    solid = (c.image() != 255).any(2)
    rows = solid[320 - 50:320 + 50]
    for row in rows[rows.any(1)]:
        at = np.nonzero(row)[0]
        assert len(at) == at[-1] - at[0] + 1


def test_a_cut_says_how_it_is_written():
    m = box(1, 1, 1, RED)
    with pytest.raises(ValueError, match='z>0'):
        m.cut("front")
    with pytest.raises(ValueError, match="already cut"):
        m.cut("z>0").cut("x>0")


def test_x_rays_measure_thickness_and_density():
    ramp = tuple(f"#{v:02x}{v:02x}{v:02x}" for v in range(0, 256, 5))
    light = lambda d, depth: Canvas().radiograph(box(4, 4, depth, Paint(("#ffffff",), dense=d)), Camera((0, 0, 0), 0, 0, 20, lens=1e5), ramp).image()[300:340, 160:200].mean()
    assert Canvas().radiograph(box(1, 1, 1, RED), FRONT, ramp).image()[10, 10].max() == 0
    assert light(1, 2) > light(1, 1) > light(0.2, 1) > 0 and light(0.5, 2) == pytest.approx(light(1, 1), abs=2)


SHELL, HEART = box(10, 10, 6, RED, name="shell"), box(4, 4, 4, GREEN, name="heart")


def test_in_x_rays_the_shell_is_dark_with_a_bright_edge_and_the_inside_keeps_its_colours():
    c = Canvas()
    see(c, SHELL, HEART, FRONT)
    im = c.image().astype(int)
    row = im[320].sum(1)
    left = int(np.nonzero(row)[0][0])
    assert row[left] > 450 > 3 * row[left + 25] > 0                              # the line of the edge, and hardly anything a little further in
    assert row[left + 1] > row[left + 6] > row[left + 25]                        # its light fades inwards
    g = im[320, 180]
    assert g[1] > g[0] and np.abs(g - drawn(HEART).image()[320, 180]).max() < 70


def test_x_rays_cut_the_inside_and_leave_the_shell_and_what_must_stay_whole():
    pin = cylinder(0.5, 5, BLUE, name="pin")
    c, d = Canvas(), Canvas()
    see(c, SHELL, HEART, FRONT, cut="z>0", whole=pin)
    see(d, SHELL, HEART, FRONT, whole=pin)
    assert c.section.any() and not c.section[320, 180] and not d.section.any()
    assert (c.image()[320, :100] == d.image()[320, :100]).all()                  # the shell is the same


def test_the_windows_of_x_rays_leave_the_rest_closed():
    closed = Canvas().solids(join([SHELL, HEART]), FRONT).image()
    for f in (lambda c: lens(c, SHELL, HEART, FRONT, 180, 320, 40), lambda c: sweep(c, SHELL, HEART, FRONT, 0.5, top=240, bottom=400)):
        c = Canvas()
        f(c)
        after = c.image()
        assert (after[300, 180] != closed[300, 180]).any() and (after[395, 100] == closed[395, 100]).all()
    c = Canvas()
    sweep(c, SHELL, HEART, FRONT, 0)
    assert (c.image() == closed).all()


def test_a_shell_dissolves_and_works_with_large_pixels():
    closed = Canvas().solids(SHELL, FRONT).image()
    same = [(Canvas().solids(join([veil(SHELL, a), HEART]), FRONT).image() == closed).all(2).mean() for a in (0.0, 0.3, 0.7, 1.0)]
    assert same[0] == 1 and same[0] > same[1] > same[2] > same[3]
    for a in (0.5, 1.0):
        small, large = Canvas(), Coarse(6)
        for c in (small, large):
            see(c, SHELL, HEART, FRONT, amount=a)
        lit = [np.argwhere(c.image().sum(2) > 0) * c.k for c in (small, large)]
        assert np.abs(lit[0].min(0) - lit[1].min(0)).max() <= 2 and np.abs(lit[0].max(0) - lit[1].max(0)).max() <= 3


def test_a_battery_in_half_shows_its_sheets():
    c = drawn(battery(2, 8).turn("x", -math.pi / 2).cut("z>0"))
    assert c.section.sum() > 0.7 * 4 * 8 * 14 ** 2 * 0.5


# ----------------------------------------------------------------------------- layers
def parts(v, **k):
    return Layers(v, [Layer("CAJA", box(6, 6, 6, RED, name="case"), cut="z>0"), Layer("TAPA", box(4, 4, 1, BLUE, name="lid").move(0, 0, 1), "lift", by=(5, 0, 6), at=(0, 0, 1), to=(300, 200)), Layer("VIDRIO", ball(1.4, RED), "clear"), Layer("CORE", ball(1, GREEN), "stay")],
                  beats=[2, 4, 6, 8], camera=FRONT, **k)


def test_each_layer_opens_on_its_beat_with_its_sound_and_its_name():
    v = Pulse(Clock(120, 4))
    x = parts(v, close=14)
    at = v.clock.at
    assert v.times["layers"] == [at(b) for b in (2, 4, 6, 8)] and [e.sound for e in v.events if e.name == "layers"] == ["snip", "clack", "bell", "coin"]
    assert x.open(0, at(1)) == 0 and 0 < x.open(0, at(1.7)) < 1 and x.open(0, at(2)) == 1 and x.open(0, at(14)) == 0
    assert drawn(x.mesh(at(1))).section.sum() == 0 and drawn(x.mesh(at(2))).section.sum() > 0
    assert x._shift(1, at(4)) == (5, 0, 6) and x._shift(1, at(3.6))[0] == 0 < x._shift(1, at(3.6))[2]          # out first, aside later
    assert [s.data["text"] for s in v.signs] == ["TAPA"] and v.signs[0].b == 6
    assert np.allclose(x.mesh(0).v, x.mesh(at(15)).v)


def test_layers_say_what_is_missing():
    v = Pulse(Clock(120, 4))
    with pytest.raises(ValueError, match="as many beats"):
        Layers(v, [Layer("A", ball(1, RED))], beats=[1, 2])
    with pytest.raises(ValueError, match="before the last one opens"):
        parts(Pulse(Clock(120, 4)), until=7)
    with pytest.raises(ValueError, match="no way 'peel'"):
        Layer("A", ball(1, RED), "peel")
    with pytest.raises(ValueError, match="needs both"):
        Layer("A", ball(1, RED), at=(0, 0, 0))


def test_the_example_with_all_of_them_has_no_measured_problem():
    path = Path(__file__).parents[1] / "examples" / "machines.py"
    spec = importlib.util.spec_from_file_location("machines_example", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert m.v.check() == []
