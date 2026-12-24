"""ShapeGuys: every body and mood draws, faces change without jumps, feet do not slide, and orders that cannot be are explained."""

import math
import re

import pytest

from vectorframes import Composition, Group, Rect, Scene, ShapeGuy, colour, compile_hyperframes
from vectorframes.pathmath import bounds, segments
from vectorframes.shapeguys import ACTS, HEARD, WALKS
from vectorframes.shapeguys_bodies import BODIES, SPANISH, Part, brow_tone, crossed, known_by, own, pick, tone
from vectorframes.shapeguys_brows import BROWS, brow, joined
from vectorframes.shapeguys_face import MOODS, MOUTHS, Eye, disc, pupil, still, white
from vectorframes.shapeguys_signs import SIGNS
from vectorframes.svgfile import svg_text

FRAME = 1 / 30


def ready(guy, duration=4.0):
    return guy, guy.element(duration)


@pytest.mark.parametrize("name", BODIES)
def test_every_body_stands_on_the_floor_with_its_eyes_on_it(name):
    b = BODIES[name]
    boxes = [bounds(p.d) for p in b.parts]
    assert min(q[1] for q in boxes) > -240 and -12 < max(q[3] for q in boxes) < 14
    x, _, r = b.face
    assert min(q[0] for q in boxes) - 6 < x - 2.1 * r and x + 2.1 * r < max(q[2] for q in boxes) + 6
    assert b.skin in b.colors and all(re.fullmatch("#[0-9a-f]{6}", tone(c, b.colors)) for c in (*(p.paint for p in b.parts), b.limbs or "main"))
    _, el = ready(ShapeGuy("g", name, legs=True), 1)
    Scene("s", 1, elements=[el]).check_ids()


def test_spanish_names_and_unknown_ones():
    assert all(v in BODIES for v in SPANISH.values()) and pick("Árbol") is BODIES["tree"]
    with pytest.raises(ValueError, match="carrot"):
        ShapeGuy("g", "banana")
    with pytest.raises(ValueError, match="leaf"):
        ShapeGuy("g", "carrot", colors={"hat": "#ffffff"})


@pytest.mark.parametrize("mood", MOODS)
def test_every_mood_draws_with_its_sign_and_its_mouth(mood):
    guy = ShapeGuy("g", "circle", size=500).feel(mood, at=0.3, sign=True, mouth="smile")
    el = guy.element(2)
    for t in (0, 0.35, 0.45, 1.2):
        assert "nan" not in el.to_svg(t)


@pytest.mark.parametrize("square", [False, True])
@pytest.mark.parametrize("mirrored", [False, True])
def test_the_pupil_is_seen_and_stays_inside_the_eye(square, mirrored):
    r = 50.0
    for m in MOODS.values():
        for e in still(m).eyes:
            if e.open < 0.15 or m.kind:
                continue
            eye = bounds(white(e, r, mirrored, square))
            for k in range(12):
                look = math.cos(k * math.pi / 6), math.sin(k * math.pi / 6)
                p = bounds(pupil(e, r, look, mirrored, square))
                assert eye[0] - 0.6 <= p[0] and p[2] <= eye[2] + 0.6 and p[3] <= eye[3] + 0.6
                assert (p[2] - p[0]) > r * e.pupil * 0.8 and (p[3] - p[1]) > 2


def test_an_eye_keeps_the_same_commands_while_it_closes():
    e = Eye(1, 0, 20, 0, 1, 1, 0.5, 0, 0, 0)
    said = set()
    for k in range(3, 21):
        e.open = k / 20
        said.add("".join(c for c in white(e, 40, False, False) if c.isalpha()))
    assert said == {"MAALAAZ"}
    assert disc(0, 0, 40, -80, 0, 80).count("A") == 4 and segments(disc(0, 0, 40, -80, 0, 80))


def test_the_face_changes_without_jumps():
    guy, _ = ready(ShapeGuy("g", "square", idle=0).feel("bored", 0).feel("furious", at=1).feel("pleading", at=2).feel("confused", at=3), 4)
    for f in range(int(4 / FRAME)):
        a, b = guy.face_at(f * FRAME), guy.face_at((f + 1) * FRAME)
        for p, q in zip(a.eyes, b.eyes, strict=True):
            assert abs(p.open - q.open) < 0.3 and abs(p.slant - q.slant) < 26 and abs(p.brow - q.brow) < 0.45


@pytest.mark.parametrize("how", WALKS)
@pytest.mark.parametrize("to", [900, 100])
def test_feet_on_the_floor_do_not_slide_nor_go_under_it(how, to):
    guy, _ = ready(ShapeGuy("g", "tree", x=1000 - to, size=400, legs=True).walk(to, at=0.3, how=how), 9)
    m, planted = guy.trips[0], 0
    assert guy.where(m.until + 1)[0] == to
    for f in range(int(m.until / FRAME)):
        t = f * FRAME
        for k in (0, 1):
            (x, y, r), (x2, y2, r2) = guy._foot(k, t), guy._foot(k, t + FRAME)
            sole = bounds(guy._shoe_d(k, t))
            assert max(y + px * math.sin(math.radians(r)) for px in (sole[0], sole[2])) < 6
            if m.at + 0.2 < t < m.until - 0.25 and y == y2 == r == r2 == 0:
                planted += 1
                assert abs(guy.where(t + FRAME)[0] + x2 - guy.where(t)[0] - x) < 0.5
    assert planted > (2 if how == "run" else 8)


@pytest.mark.parametrize("name", ACTS)
@pytest.mark.parametrize("legs", [False, True])
def test_every_act_ends_as_it_began(name, legs):
    guy, _ = ready(ShapeGuy("g", "circle", legs=legs, idle=0).act(name, at=1), 6)
    a, b = guy.pose(0.2), guy.pose(5.9)
    assert all(a[k] == pytest.approx(b[k], abs=0.6 if k != "sy" else 0.01) for k in ("x", "r", "h", "sy", "low"))
    moved = [guy.pose(0.8 + 0.05 * i) for i in range(30)]
    face = [guy._eye_now(0, 0.8 + 0.05 * i) for i in range(30)]
    assert max(abs(p[k] - a[k]) for p in moved for k in ("x", "r", "h")) > 1 or max(abs(p["sy"] - a["sy"]) for p in moved) > 0.03 or max(e.brow for e in face) > 0.4


def test_it_looks_at_whoever_moves_and_the_eyes_go_before_the_face():
    fly, frog = ShapeGuy("fly", "bolt", x=100, y=600, size=200), ShapeGuy("frog", "dome", x=540, y=1200, size=400, idle=0)
    fly.fly(980, 600, at=1, dur=1)
    frog.look(fly, at=0.5)
    ready(fly)
    ready(frog)
    assert frog.gaze(0.9)[0] < -0.5 < 0.5 < frog.gaze(2.3)[0] and frog.gaze(1)[1] < 0
    guy, _ = ready(ShapeGuy("g", "circle", idle=0).look("right", at=1))
    assert guy.gaze(1.14)[0] > 0.95
    assert guy.gaze(1.14, lazy=True)[0] < 0.6


def test_it_leans_when_it_flies_and_settles():
    guy, _ = ready(ShapeGuy("g", "star", x=200, idle=0).fly(900, 900, at=0.5, dur=0.8, trail=True), 5)
    lean = [guy.pose(k * FRAME)["r"] for k in range(150)]
    assert max(lean) > 6 and min(lean[25:]) < -0.5 and abs(lean[-1]) < 0.3
    assert guy.where(4) == (900, 900)


def test_journeys_that_overlap_and_other_impossible_orders_say_what_to_do():
    guy = ShapeGuy("g", "circle", legs=True).walk(900, at=1)
    with pytest.raises(ValueError, match="before walk ends, at"):
        guy.fly(100, 100, at=1.2)
    with pytest.raises(ValueError, match="legs=True"):
        ShapeGuy("h", "circle").walk(900)
    for wrong in (lambda g: g.feel("meh"), lambda g: g.act("fall", at=1), lambda g: g.look("nowhere"), lambda g: g.sign("skull", at=1), lambda g: g.feel("sad", mouth="teeth"), lambda g: g.feel("sad", opened=1), lambda g: g.leave("north", at=9)):
        with pytest.raises(ValueError):
            wrong(ShapeGuy("g"))
    guy.element(3)
    with pytest.raises(ValueError, match="already"):
        guy.element(3)


def test_it_enters_from_outside_leaves_and_hops_when_it_rests():
    guy, _ = ready(ShapeGuy("g", "bag", x=500, size=300, hover=0).enter("left", at=0.2).leave("right", at=3), 7)
    assert guy.where(0)[0] < -200 and guy.where(2.9)[0] == 500 and guy.where(7)[0] > 1300
    assert [m.kind for m in guy.trips] == ["hop", "hop"]
    pop, _ = ready(ShapeGuy("p", "coin").enter("pop", at=1).leave("pop", at=2))
    assert [round(pop.pose(t)["k"], 2) for t in (0.9, 1.9, 3)] == [0, 1, 0]


def test_a_body_of_your_own_is_scaled_and_stood_on_the_floor():
    b = own("M300 300H500V700H300Z", face=(400, 400, 40), color="#123456")
    x0, y0, x1, y1 = bounds(b.parts[0].d)
    assert (x0, y0, x1, y1) == pytest.approx((-50, -200, 50, 0)) and b.face == pytest.approx((0, -150, 20))
    two = own([Part("M0 0H10V10H0Z", "cap"), Part("M0 10H10V40H0Z")], cap="#ffffff")
    assert two.colors["cap"] == "#ffffff"
    _, el = ready(ShapeGuy("logo", Rect("r", x=100, y=100, w=200, h=200), box=(0, 0, 200, 200), size=300, legs=True))
    assert "logo_made" in el.to_svg(0)
    with pytest.raises(ValueError, match="box="):
        ShapeGuy("logo", Rect("r"))


def _paint(svg, id):
    return re.search(rf'id="{id}".*?<path [^>]*>', svg)[0]


@pytest.mark.parametrize("name", BODIES)
def test_the_brows_are_a_darker_and_warmer_tone_of_the_colour_by_which_it_is_known(name):
    b = BODIES[name]
    c, skin = known_by(b, b.colors), b.colors[b.skin]
    (light, _, hue), (l2, c2, h2) = colour.lch(c), colour.lch(brow_tone(c, skin, crossed(b, b.colors)))
    if name in ("cursor", "document"):                                         # nearly black, and white: there is no darker tone, or no colour
        return
    off = lambda a, b: abs((a - b + 180) % 360 - 180)
    assert c2 > 0.03 and off(hue, h2) < 20 and off(h2, 42) < off(hue, 42) + 0.5
    assert 0.7 < l2 / light < 0.91                                             # 10 % darker, and a little more only where it would not be read


def test_a_green_cube_has_dark_green_brows_and_a_white_thing_those_of_its_colour():
    known = lambda n: known_by(BODIES[n], BODIES[n].colors)
    assert known("rocket") == BODIES["rocket"].colors["fin"] and known("milk") == BODIES["milk"].colors["blue"] and known("mushroom") == BODIES["mushroom"].colors["main"]
    cube = ShapeGuy("g", "square", color="#6fae62").element(1).to_svg(0)
    r, g, b = colour.rgb(re.search(r'stroke="(#\w+)"', _paint(cube, "g_0_l_brow"))[1])
    assert g > r > b and g < colour.rgb("#6fae62")[1]
    assert 'stroke="#123456"' in _paint(ShapeGuy("g", "square", brow_color="#123456").element(1).to_svg(0), "g_0_l_brow")
    logo = Group("l", children=[Rect("w", w=200, h=200, fill="#ffffff"), Rect("v", w=100, h=100, fill="#e8606a")])
    assert ShapeGuy("g", logo, box=(-100, -100, 100, 100)).looks[0][2]["main"] == "#e8606a"


def plain(**k) -> Eye:
    return Eye(**{"open": 1, "low": 0, "tilt": 0, "shut": 0, "size": 1, "tall": 1, "pupil": 1, "brow": 0, "slant": 0, "bend": 0} | k)


@pytest.mark.parametrize("name", BROWS)
def test_each_shape_of_brow_animates_and_keeps_the_feeling(name):
    if name == "joined":
        shape = lambda e, m=False, sway=0.0: joined(e, e, 30, (-32, 32))
    else:
        shape = lambda e, m=False, sway=0.0: brow(name, e, 30, m, sway)
    rest, up = shape(plain()), shape(plain(brow=1))
    commands = lambda d: re.sub(r"[^A-Z]", "", d)
    assert len({commands(shape(plain(brow=b, slant=s, bend=c), m, w)) for b in (-0.3, 1) for s in (-20, 25) for c in (0, 0.6) for m in (False, True) for w in (-1, 1)}) == 1
    middle = lambda d: sum(bounds(d)[1::2]) / 2
    assert middle(up) < middle(rest) - 8
    if name != "joined":
        a, b = bounds(rest), bounds(shape(plain(), True))                        # the right one is the left one in a mirror
        assert (a[0], a[2], a[1]) == pytest.approx((-b[2], -b[0], b[1]), abs=0.6)
        ends = [float(v) for v in re.findall(r"-?[\d.]+", brow(name, plain(slant=25), 30, False))]
        xs, ys = ends[::2], ends[1::2]
        assert ys[xs.index(max(xs))] > ys[xs.index(min(xs))] + 2                # angry: lower next to the nose
    assert BROWS[name].says and _paint(ShapeGuy("g", "circle", brows=name).element(1).to_svg(0), "g_0_brow" if name == "joined" else "g_0_l_brow")


def test_every_body_has_brows_that_suit_it_and_keeps_them_when_it_becomes_another():
    assert all(b.brow in BROWS for b in BODIES.values()) and {b.brow for b in BODIES.values()} == set(BROWS)
    guy = ShapeGuy("g", "square").become("star", at=1)
    guy.element(3)
    assert guy._brows() == "thick" and ShapeGuy("g", "square", brows="thin")._brows() == "thin" and not ShapeGuy("g", "square", brows=False)._brows()
    assert "_brow" not in ShapeGuy("g", "square", brows=False).element(1).to_svg(0)
    assert ShapeGuy("g", "square", brows="joined", count=1)._brows() == "thick"
    with pytest.raises(ValueError, match="bushy"):
        ShapeGuy("g", "square", brows="peludas")
    with pytest.raises(ValueError, match="bushy"):
        own("M0 0H10V10H0Z", brow="hairy")


def test_the_hair_of_the_brows_swings_and_a_line_does_not():
    assert brow("bushy", plain(), 30, False, 1) != brow("bushy", plain(), 30, False, -1) and brow("thick", plain(), 30, False, 1) == brow("thick", plain(), 30, False, -1)
    assert all(bounds(brow("bushy", plain(), 30, m, 1))[0] > bounds(brow("bushy", plain(), 30, m, -1))[0] for m in (False, True))      # both to the same side


def test_brows_are_not_lost_on_a_part_of_their_own_tone():
    flap = own([Part("M-80 -200H80V0H-80Z"), Part("M-80 -200H80V-140H-80Z", "ink")], face=(0, -110, 24), color="#e8606a")
    behind = crossed(flap, flap.colors)
    brow = brow_tone(known_by(flap, flap.colors), flap.colors["main"], behind)
    assert len(behind) == 2 and all(math.dist(colour.oklab(brow), colour.oklab(c)) >= 0.075 for c in behind)
    for b in BODIES.values():
        brow = brow_tone(known_by(b, b.colors), b.colors[b.skin], crossed(b, b.colors))
        assert all(math.dist(colour.oklab(brow), colour.oklab(c)) >= 0.075 for c in crossed(b, b.colors))


def test_its_chalk_rides_on_each_piece_and_can_be_left_out():
    guy = ShapeGuy("g", "carrot", x=100, size=400, legs=True).walk(900, at=0.2)
    el = guy.element(3)
    found = {e.id: e for e in el.iter()}
    assert all(found[i].finish.kind == "soft_chalk" for i in ("g_0_p0", "g_0_g3", "g_leg0", "g_shoe1", "g_0_l_brow")) and not found["g_0_l_white"].finish and not found["g_0_l_pupil"].finish
    x, y, r = guy._leg_at(1, 1.0)                                              # the leg turns with its hip, and ends in its ankle
    end = [float(v) for v in guy._leg_d(1, 1.0).split()[-2:]]
    c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
    assert end[0] == 0 and (x - end[1] * s, y + end[1] * c) == pytest.approx(guy._ankle(1, 1.0), abs=0.1)
    assert "feTurbulence" not in ShapeGuy("g", "carrot", legs=True, finish=None).feel("crying", sign=True).element(1).to_svg(0.5)


def test_who_comes_from_below_the_floor_has_no_shadow_yet():
    _, el = ready(ShapeGuy("g", "circle", y=1000, size=300).enter("bottom", at=1), 3)
    shadow = next(e for e in el.iter() if e.id == "g_shadow")
    assert shadow.prop("opacity", 0.5) == 0 < shadow.prop("opacity", 2.9)


def test_white_bodies_have_a_ring_round_the_eyes_and_dark_ones_lighter_brows():
    svg = lambda **k: ShapeGuy("g", "square", **k).element(1).to_svg(0)
    assert "stroke=" in _paint(svg(color="#fbfbff"), "g_0_l_white") and "stroke=" not in _paint(svg(color="#ff6a3d"), "g_0_l_white")
    assert colour.grey(brow_tone("#16161e", "#16161e")) > colour.grey("#16161e") + 0.2


def test_it_becomes_another_and_only_one_is_seen():
    _, el = ready(ShapeGuy("g", "circle").become("star", at=1).become("heart", at=2), 3)
    looks = [e for e in el.iter() if re.fullmatch(r"g_look\d", e.id)]
    for t, n in ((0, 0), (0.99, 0), (1, 1), (1.5, 1), (2.5, 2)):
        assert [e.prop("opacity", t) for e in looks] == [1.0 if k == n else 0.0 for k in range(3)]


def test_its_sounds_are_real_and_fall_on_the_steps():
    from vectorframes.sfx import presets
    from vectorframes.sound import SoundDesign

    known = {p["id"] for p in presets()}
    assert all(what in known for rows in HEARD.values() for _, what, _, _ in rows) and set(HEARD) <= set(ACTS)
    s = SoundDesign(10)
    guy, _ = ready(ShapeGuy("g", "mug", x=100, legs=True).walk(900, at=1).act("jump", at=5).talk(6, 7).feel("in_love", at=7.5, sign=True), 9)
    guy.sounds(s, at=1)
    steps = [c.t for c in s.cues if c.sound == "footstep"]
    assert len(steps) >= 4 and all(2 <= t <= 1 + guy.trips[0].until + 0.01 for t in steps)
    assert {"jump", "landing", "blip", "sparkle"} <= {c.sound for c in s.cues} <= known


def test_it_is_always_the_same_and_compiles(tmp_path):
    make = lambda: ShapeGuy("g", "carrot", legs=True, eyes="tone").feel("happy", at=0.4, sign="idea").talk(0.5, 1.5, mouth=True).dance(1.5, 2.5).look("up", at=1)
    a, b = make().element(3), make().element(3)
    assert all(a.to_svg(t) == b.to_svg(t) for t in (0, 0.7, 1.1, 2.2))
    comp = Composition(scenes=[Scene("s", 3, elements=[a])])
    assert compile_hyperframes(comp, tmp_path).is_file() and "animate" in svg_text(comp)


def test_the_skill_names_everything_there_is_and_its_example_works(tmp_path):
    from pathlib import Path as File

    md = (File(__file__).parents[1] / ".claude/skills/vf-shapeguys/SKILL.md").read_text(encoding="utf-8")
    words = set(re.findall(r"[\w-]+", md))
    for names in (MOODS, BODIES, BROWS, ACTS, WALKS, SIGNS, MOUTHS):
        assert not set(names) - words
    code = re.search(r"```python\n(.*?)```", md, re.DOTALL)[1]
    ns: dict = {}
    exec(code, ns)  # noqa: S102 - our own document
    assert ns["composition"].frame_svg(3).count("<path") > 20
