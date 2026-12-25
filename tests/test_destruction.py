"""Destruction: it stands in the place, lights it and shakes it, blinks hurt nobody, stones obey the floor, words break where they were, and it sounds."""

import math

import pytest

from vectorframes import Composition, Group, Rect, Scene
from vectorframes.animation import keys
from vectorframes.blasts import embers, explosion, fire, smoke
from vectorframes.catalog import named_in
from vectorframes.cli import main
from vectorframes.composition import compile_hyperframes
from vectorframes.destruction import KINDS, Destruction, destruction, floor_at, kind_of, smoky_light, wall_at
from vectorframes.places import Camera
from vectorframes.placeview import browser
from vectorframes.rubble import Flight, broken, crack, crack_lines, debris, dust_fall, flat_floor
from vectorframes.scenery import scenery
from vectorframes.sound import SoundDesign
from vectorframes.weather import weather


def page(elements, out, dur=2.0):
    """The page of the video; it refuses two elements with one id."""
    return compile_hyperframes(Composition(scenes=[Scene("s", dur, elements=elements)]), out).read_text(encoding="utf-8")


def drawn(e, t):
    return "".join(c.d_at(t) for c in e.iter() if hasattr(c, "d_at") and c.d_at(t) != "M0 0")


def who(z=4.9, x=0.15, id="who"):
    return Rect(id, w=200, h=600, y=-300, fill="#f2b84f"), x, z


def test_it_answers_to_its_names_in_both_languages():
    said = {"Explosión": "explosion", "incendio": "fire", "humo": "smoke", "escombros": "debris", "grietas": "cracks", "Terremoto": "earthquake"}
    assert {k: kind_of(k) for k in said} == said
    names = [n for k, (others, _) in KINDS.items() for n in (k, *others)]
    assert len(names) == len(set(names))
    with pytest.raises(ValueError, match="terremoto"):
        destruction("flood")
    assert named_in("Con un efecto de explosión cuando cierra el estudio") == ["Efectos de Destrucción"]


# ---- the pieces
def test_the_pieces_begin_and_end_at_their_second(tmp_path):
    boom, fuego, humo = explosion("b", 1.0), fire("f", at=1.0, until=2.0), smoke("m", at=1.0, until=2.0)
    for e in (boom, fuego, humo):
        assert not drawn(e, 0.95) and drawn(e, 1.4), e.id
        assert not drawn(e, 9.0), e.id
    assert drawn(fire("g"), 0.0) and drawn(smoke("n"), 0.0)                     # without `at`, they were already there
    assert len(page([boom, fuego, humo, embers("e"), crack("c"), debris("d"), dust_fall("u"), fire("l", line=((100, 500), (700, 520)), h=150)], tmp_path)) > 10_000


def test_what_is_thrown_never_goes_under_the_floor_and_comes_to_rest():
    f = Flight(1.0, (0.0, 0.5, 0.0), (1.5, 5.0, 0.4), low=0.1, spin=9)
    ys = [f.where(t / 60)[0][1] for t in range(60, 600)]
    assert min(ys) >= 0.1 - 1e-6 and max(ys) > 1.5
    assert f.where(f.end + 1) == f.where(f.end + 5) and f.where(0.0)[0] == (0.0, 0.5, 0.0)
    jumps = [math.dist(f.where(t / 60)[0], f.where((t + 1) / 60)[0]) for t in range(60, 400)]
    assert max(jumps) < 0.2                                                     # it flies, it does not teleport


def test_a_crack_runs_from_its_centre_outwards():
    pieces = crack_lines(2.0)
    far = lambda q: math.hypot(sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4)
    assert [w for w, _ in pieces] == sorted(w for w, _ in pieces) and max(far(q) for _, q in pieces) < 2.6
    assert far(pieces[0][1]) < 0.3
    c = crack("c", 1.0, dur=0.4)
    assert not drawn(c, 0.9) and len(drawn(c, 1.05)) < len(drawn(c, 1.2)) < len(drawn(c, 1.5)) == len(drawn(c, 5.0))


def test_a_word_is_whole_until_it_breaks_and_its_blocks_stay_on_the_floor():
    word = Rect("word", x=540, y=300, w=700, h=180)
    for push in (None, (540, 1500)):
        g = broken("b", word, 1.0, push=push, floor=1700)
        whole, blocks = g.children[0], g.children[1:]
        assert whole.opacity.value(0.9) == 1 and all(b.opacity.value(0.9) == 0 for b in blocks)
        assert whole.opacity.value(1.01) == 0 and all(b.opacity.value(1.01) == 1 for b in blocks)
        assert all(1600 < b.y.value(9) <= 1720 for b in blocks)
        ids = [e.id for e in g.iter()]
        assert len(ids) == len(set(ids))
    assert max(b.y.value(1.4) for b in broken("c", word, 1.0, push=(540, 1500)).children[1:]) < 300, "the explosion throws them up"


# ---- a lit place
def test_an_explosion_stands_in_the_place_and_lights_it(tmp_path):
    street = scenery("old-street", "night").stand(*who(), 1.5)
    out = Destruction().explosion(0.5, (0.9, 7.0)).over(street, 2.0)
    ids = [e.id for top in out for e in top.iter()]
    assert ids.index("place_d0_boom") < ids.index("who"), "she is nearer: she passes in front"
    live = [k for k in street.lamps if k.level is not None]
    assert len(live) == 1 and len(street.lamps) == 6, "a place paints six lamps: the street keeps its own"
    level = live[0].level.value
    assert level(0.4) == 0 and level(0.55) > 0.6 and level(2.5) < 0.1
    assert sum(s.born is not None for s in street.sheets) > 5                   # the crack and the scorch are floor
    assert "vf-place" in page(out, tmp_path)


def test_the_camera_trembles_only_when_something_happens_and_buildings_lean():
    walk = Camera(x=keys((0, 0), (4, 1, "linear")), zoom=1.1)
    d = Destruction().earthquake(1.0, 1.0)
    cam = d.camera(walk)
    assert cam.at(0.5) == walk.at(0.5) and cam.at(3.5) == pytest.approx(walk.at(3.5)) and cam.zoom == 1.1
    assert max(abs(cam.at(t / 30)[0] - walk.at(t / 30)[0]) for t in range(40, 60)) > 0.02
    assert Destruction().fire().camera(walk) is walk
    p = scenery("old-street", "noon")
    d.over(p, 3.0, walk)
    assert p.sway.value(0.5) == 0 and max(abs(p.sway.value(t / 30)) for t in range(40, 60)) > 0.02


def test_a_place_that_would_hide_it_is_refused_and_a_free_one_is_found():
    p = scenery("console-shop", "noon")
    with pytest.raises(ValueError, match="hidden.*The floor is seen"):
        Destruction().fire(None, (-1.0, 7.5)).over(p, 1)
    with pytest.raises(ValueError, match="outside the picture.*The floor is seen"):
        Destruction().fire(None, (1.4, 5.0)).over(p, 1)
    Destruction().fire(None, (1.4, 5.0)).over(scenery("console-shop", "noon"), 1, Camera(x=keys((0, 0), (1, 1.5))))          # the camera goes to it
    with pytest.raises(ValueError, match="no spot"):
        Destruction().fire(None, "moon").over(scenery("desert", "noon"), 1)
    with pytest.raises(ValueError, match="metres"):
        Destruction().fire(None, (540, 1500)).over(scenery("desert", "noon"), 1)
    for name in ("console-shop", "server-room", "old-street", "japanese-kitchen"):
        q = scenery(name, "noon")
        q.stand(who()[0], next(iter(q.spots)), tall=1.5)
        d = destruction("explosion")
        d.over(q, 1)
        x, z, _ = d.events[0].seat
        assert d._seen(q, x, z), name


def test_a_crack_on_a_wall_stays_on_its_wall():
    p = scenery("old-street", "noon")
    _, at, n = wall_at(p, 250, 800)
    assert p.space.point(*at) == pytest.approx((250, 800), abs=1)
    before = len(p.sheets)
    Destruction().cracks(0.5, wall=(250, 800), reach=1.0).over(p, 1)
    new = p.sheets[before:]
    assert new and all(abs(sum(n[c] * (q[c] - at[c]) for c in range(3))) < 0.03 for s in new for b, _ in s.body for q in b)
    assert floor_at(p, 0, 5) < 0.45


def test_it_goes_with_a_weather_and_with_the_sky_of_a_fire(tmp_path):
    storm = weather("storm", "afternoon", strikes=(0.5,))
    p = scenery("old-street", storm.light)
    out = Destruction().fire(None, (0.5, 7.0)).over(p, 1.0, sky=storm)
    ids = {e.id for top in out for e in top.iter()}
    assert "place_d0_fire" in ids and any("rain" in i for i in ids)
    assert page(out, tmp_path, 1.0)
    assert smoky_light("noche").name == "night" and smoky_light("tarde").cover > 0


def test_a_heavy_page_keeps_its_data_beside_it(tmp_path, monkeypatch):
    comp = Composition(scenes=[Scene("s", 1.0, elements=[fire("f"), fire("g", x=700, seed=3)])])
    light = compile_hyperframes(comp, tmp_path / "a").read_text(encoding="utf-8")
    assert "src=" not in light and not (tmp_path / "a" / "data").exists()
    monkeypatch.setattr("vectorframes.composition.PAGE_LIMIT", 100_000)
    heavy = compile_hyperframes(comp, tmp_path / "a").read_text(encoding="utf-8")
    assert 'src="data/vf_0.js"' in heavy and (tmp_path / "a" / "data" / "vf_0.js").read_text(encoding="utf-8") in light


# ---- a flat scene
@pytest.mark.parametrize("kind", KINDS)
def test_a_flat_scene_gets_each_one_between_its_things(kind, tmp_path):
    house, hero = Rect("house", x=300, y=1200, w=300, h=600), Rect("hero", x=540, y=1500, w=150, h=300)
    out = destruction(kind, 0.4).around(1.5, house, front=[hero], floor=1500)
    ids = [e.id for top in out for e in top.iter()]
    assert ids.index("house") < ids.index("hero")
    assert page(out, tmp_path, 1.5)


def test_a_word_burns_and_is_gone():
    word = Group("word", x=540, y=400, children=[Rect("plate", w=600, h=150)])
    out = Destruction().burns(word, 0.5, dur=1.0).around(3.0)
    burnt = next(e for top in out for e in top.iter() if e.id == "word_burnt")
    flames = next(e for top in out for e in top.iter() if e.id == "word_fire")
    assert burnt.to_svg(0.4) != burnt.to_svg(1.2) and not drawn(flames, 0.4) and drawn(flames, 0.9) and not drawn(flames, 4.0)


def test_explosions_never_blink_fast_enough_to_hurt():
    d = Destruction().explosion(1.0).explosion(1.3).explosion(1.6)
    with pytest.raises(ValueError, match="epilepsy"):
        d.explosion(1.9)
    assert len(d.explosion(2.0).events) == 4


# ---- sound
def test_everything_that_happens_is_heard_at_its_second():
    np = pytest.importorskip("numpy")
    sd = SoundDesign(3.0)
    Destruction().explosion(1.0).sound(sd, 0.0, 3.0)
    x = np.array(sd.render()[0])
    level = lambda a, b: float(np.sqrt(np.mean(x[int(a * 48000):int(b * 48000)] ** 2)))
    assert level(0.0, 0.95) < 1e-6 and level(1.0, 1.3) > 0.02 and float(np.max(np.abs(x))) < 1
    for kind in ("fire", "debris", "cracks", "earthquake"):
        sd = SoundDesign(1.6)
        destruction(kind, 0.1).sound(sd)
        assert max(float(np.max(np.abs(c.sound()[0]))) for c in sd.tracks) > 0.01, kind
    sd = SoundDesign(1.0)
    Destruction().breaks(Rect("r", w=300, h=90), 0.2).burns(Rect("q", w=300, h=90), 0.4).explosion(5.0).sound(sd)
    assert len(sd.tracks) == 3                                                  # what comes after the scene is not heard


def test_stones_sound_when_they_land():
    stones = debris("d", 1.0, seen=flat_floor())
    assert stones.hits and all(t > 1.2 for t, _ in stones.hits)


@pytest.mark.skipif(browser() is None, reason="no browser")
def test_the_command_place_shows_a_destruction(tmp_path):
    assert main(["place", "old-street", "--destruction", "explosión", "--moment", "noon", "-o", str(tmp_path)]) == 0
    assert (tmp_path / "old-street-explosion-noon.png").stat().st_size > 100_000


@pytest.mark.skipif(browser() is None, reason="no browser")
def test_the_layers_of_a_place_are_cut_from_its_picture(tmp_path):
    """A red plate between the camera and the end of the street: the character passes before it, and nothing else of the place changes."""
    from io import BytesIO

    Image = pytest.importorskip("PIL.Image")
    from vectorframes.placeview import shot

    def picture(name, *things):
        p = scenery("old-street", "noon")
        p.stand(*who(), 1.5)
        if things:
            p.amid(7.0, list(things))
        return Image.open(BytesIO(shot(Composition(scenes=[Scene("s", 1.0, elements=[p.element("p", 1.0)])]), 0.0))).convert("RGB")

    plain, cut = picture("a"), picture("b", Rect("plate", x=540, y=1200, w=1080, h=300, fill="#ff0000"))
    red = lambda im, x, y: im.getpixel((x, y))[0] > 230 and im.getpixel((x, y))[1] < 40
    assert red(cut, 540, 1100) and not red(cut, 20, 1200), "the houses at the sides are nearer than the plate"
    assert max(abs(a - b) for a, b in zip(plain.getpixel((20, 1200)), cut.getpixel((20, 1200)), strict=True)) < 12
