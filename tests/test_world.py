"""Maps and the globe: places by name, outlines that are true, a camera without jumps, marks that are seen, and errors that say what to do."""

import math
import re
from itertools import pairwise
from pathlib import Path

import pytest

from vectorframes import Composition, Globe, Rect, Scene, WorldMap, catalog, compile_hyperframes, geo
from vectorframes.pathmath import bounds
from vectorframes.world import PALETTES, VEHICLES

STEP = 1 / 30


def ids(el):
    return [e.id for e in el.iter()]


def part(el, name):
    return next(e for e in el.iter() if e.id == name)


# ---------------------------------------------------------------- the data
@pytest.mark.parametrize("said, country", [("Japón", "JPN"), ("japan", "JPN"), ("JP", "JPN"), ("EE. UU.", "USA"), ("Corea del Sur", "KOR"), ("Países Bajos", "NLD"), ("Holanda", "NLD"), ("Taiwán", "TWN"), ("Kosovo", "KOS")])
def test_countries_answer_to_their_names(said, country):
    assert [c.id for c in geo.countries(said)] == [country]


@pytest.mark.parametrize("said, lon, lat", [("Santiago", -70.7, -33.5), ("Tokio", 139.7, 35.7), ("CDMX", -99.1, 19.4), ("New York", -74, 40.7), ("Pekín", 116.4, 39.9), ("Córdoba, España", -4.8, 37.9), ("São Paulo", -46.6, -23.6)])
def test_cities_are_where_they_are(said, lon, lat):
    p = geo.place(said)
    assert abs(p.lon - lon) < 0.3 and abs(p.lat - lat) < 0.3 and not p.area


def test_a_name_that_is_a_city_and_a_country():
    assert not geo.place("Singapur").area and geo.place("Singapur", area=True).area
    assert geo.place("Chile").area


def test_groups_and_distances():
    assert len(geo.countries("Unión Europea")) == 27
    assert {"CHL", "BRA"} <= {c.id for c in geo.countries("América del Sur")}
    assert geo.km("Madrid", "Buenos Aires") == pytest.approx(10045, rel=0.01)


def test_the_box_of_a_country_is_its_main_land():
    west, south, _, north = geo.place("Francia", area=True).box
    assert west > -6 and south > 41 and north < 52                              # without Guiana
    assert geo.place("Rusia", area=True).box[2] > 180                           # it goes on over the date line


def test_outlines_have_the_area_of_the_country():
    c = geo.countries("Bolivia")[0]
    ring = max(c.rings, key=lambda r: r.side)
    assert (ring.side * 6371) ** 2 == pytest.approx(1.09e6, rel=0.03)
    few, many = (sum(len(geo.data().line(i if i >= 0 else ~i, level)) for i in ring.arcs) for level in (3, 20))
    assert 8 < few < many / 3


def test_an_unknown_place_suggests_and_an_ambiguous_one_asks():
    for call, says in ((lambda: geo.place("Guadalajra"), "guadalajara"), (lambda: geo.place("Valencia"), "'Valencia, España'"), (lambda: geo.countries("Narnia"), "no country or group"),
                       (lambda: geo.place((40, 200)), "longitude goes first"), (lambda: geo.place((10, 0, 5, 3)), "west < east")):
        with pytest.raises(ValueError, match=re.escape(says)):
            call()


# ---------------------------------------------------------------- the camera
def test_the_first_view_shows_every_place_that_is_named():
    m = WorldMap("m").pin("Lima", at=0).pin("Oslo", at=0.2).route(["Quito", "Dakar"], at=0.4)
    for name in ("Lima", "Oslo", "Quito", "Dakar"):
        x, y, _ = m._spot(m._fixed(geo.place(name)), m._state(1))
        assert abs(x) < 540 and abs(y) < 960


@pytest.mark.parametrize("make", [lambda: WorldMap("m", view="Chile").fly("Japón", at=0.5, dur=1.5).fly("Europa", at=2.2), lambda: Globe("g", view="Chile").fly("Japón", at=0.5, dur=1.5, laps=1, zoom=2).fly("Europa", at=2.2)])
def test_the_camera_never_cuts(make):
    m = make()
    rows = [m.camera(k * STEP) for k in range(120)]
    turn = 360 if isinstance(m, Globe) else math.tau
    for a, b in pairwise(rows):
        assert abs(a[0] - b[0]) < 0.15 * turn and abs(a[1] - b[1]) < 0.06 * turn and 0.6 < b[2] / a[2] < 1.7
    p = geo.place("Japón", area=True)
    assert m._spot(m._fixed(p), m._state(2.1))[2] == 1.0


def test_a_long_flight_goes_up_to_show_the_way():
    m = WorldMap("m", view="Portugal").fly("Uruguay", at=0, dur=1)
    assert m.camera(0.5)[2] < 0.5 * min(m.camera(0)[2], m.camera(1)[2])


def test_the_globe_follows_a_far_flight_and_stays_for_a_near_one():
    far, near = Globe("g").route(["Santiago", "Tokio"], at=0), Globe("h").route(["Madrid", "Roma"], at=0)
    assert far._moves and not near._moves
    assert near._start()[2] > near.r                                            # closer, or both ends would touch
    for t, city in ((0.05, "Santiago"), (1.6, "Tokio")):
        x, y, seen = far._spot(far._fixed(geo.place(city)), far._state(t))
        assert seen == 1 and math.hypot(x, y) < 0.5 * far.r


# ---------------------------------------------------------------- what is drawn
def test_nothing_leaves_the_ball_and_the_far_side_is_hidden():
    g = Globe("g", view=(150, -20), halo=None)
    el = g.element(1)
    x0, y0, x1, y1 = bounds(part(el, "g_land").d_at(0))
    assert min(x0, y0) >= -430.2 and max(x1, y1) <= 430.2
    shown = lambda who: "9999" not in g._land(who, g._state(0), lambda: geo.countries(who)[0].rings)
    assert shown("Australia") and not shown("España") and not shown("Marruecos")


def test_the_map_goes_on_over_the_pacific():
    m = WorldMap("m").route(["Santiago", "Tokio"], at=0, vehicle=None)
    xs = [p[0] for p in m._routes[0].legs[0][2]]
    assert max(xs) - min(xs) < math.pi                                          # the short way, not through Africa
    with pytest.raises(ValueError, match="mercator"):
        WorldMap("m", projection="equal").route(["Santiago", "Tokio"])


def test_equal_keeps_the_sizes():
    m = WorldMap("m", view="mundo", projection="equal")
    def side(who):
        ring = max(geo.countries(who)[0].rings, key=lambda r: r.side)
        pts = m._rings([ring], (0, 0, 2000, 1.0))[0] if m._box(ring) else []
        return math.sqrt(abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, [*pts[1:], pts[0]], strict=True)) / 2)) / ring.side
    m.w = m.h = 20000
    assert side("Groenlandia") == pytest.approx(side("República Democrática del Congo"), rel=0.02)


def test_a_route_grows_and_its_vehicle_is_at_the_end_of_the_line():
    m = WorldMap("m").route(["Lima", "Bogotá"], at=0.5, dur=1, style="solid")
    el = m.element(2)
    line, ship = part(el, "m_1l"), part(el, "m_1h")
    assert line.d_at(0.4) != line.d_at(1.0) != line.d_at(1.5) == line.d_at(1.9)
    end = re.findall(r"-?[\d.]+", line.d_at(1.0))
    x = float(end[0]) + sum(float(v) for v in end[2::2])
    y = float(end[1]) + sum(float(v) for v in end[3::2])
    assert math.dist((x, y), (ship.prop("x", 1.0), ship.prop("y", 1.0))) < 1


def test_labels_do_not_cover_each_other_or_leave_the_frame():
    m = WorldMap("m", view="Europa").pin("Bruselas", at=0).pin("Ámsterdam", at=0).pin("París", at=0).pin("Londres", at=0).pin("Lisboa", at=0)
    el, boxes = m.element(1), []
    for k in range(1, 6):
        g, tag, back = part(el, f"m_{k}m"), part(el, f"m_{k}t"), part(el, f"m_{k}tb")
        x, y = g.prop("x", 1) + tag.x, g.prop("y", 1) + tag.y
        boxes.append((x - back.w / 2, y - back.h / 2, x + back.w / 2, y + back.h / 2))
    assert all(b[0] > -540 and b[2] < 540 for b in boxes)
    assert not any(a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3] for i, a in enumerate(boxes) for b in boxes[i + 1:])


def test_a_tiny_country_gets_a_ring_and_a_large_one_does_not():
    el = WorldMap("m", view="mundo").country("Singapur", at=0).country("Brasil", at=0).element(1)
    assert "m_1ring" in ids(el) and "m_2ring" not in ids(el)


@pytest.mark.parametrize("vehicle", [*VEHICLES, None, "own"])
@pytest.mark.parametrize("cls", [WorldMap, Globe])
def test_every_vehicle_travels_in_a_valid_scene(cls, vehicle):
    v = Rect("mine", w=40, h=20) if vehicle == "own" else vehicle
    m = cls("m").route(["Madrid", (2, 41), "Berlín"], at=0, vehicle=v, how="curve").country("Francia", at=0.2).clear(at=1.8)
    s = Scene("s", 2.2, elements=[m.element(2.2)])
    s.check_ids()
    assert Composition(scenes=[s]).frame_svg(1).count("<path") > 5


def test_a_still_camera_costs_nothing(tmp_path):
    size = lambda m: compile_hyperframes(Composition(scenes=[Scene("s", 3, elements=[m.element(3)])]), tmp_path).stat().st_size
    still = size(WorldMap("m", view="Europa").pin("Madrid", at=0.5))
    assert still < 400_000
    assert size(WorldMap("m", view="Europa").pin("Madrid", at=0.5).fly("Asia", at=1, dur=1)) < 4_000_000


def test_errors_say_what_to_do():
    m = lambda **kw: WorldMap("m", **kw)
    for call, says in ((lambda: m(colors="neon"), "choose from earth"), (lambda: m(colors={"sea": "#fff"}), "not sea"), (lambda: m().route(["Lima"]), "at least two"), (lambda: m().route(["Lima", "Lima"]), "same place"),
                       (lambda: m().route(["Lima", "Quito"], vehicle="ufo"), "plane"), (lambda: m().route(["Lima", "Quito"], labels=["a"]), "1 labels for 2"), (lambda: m().fly("Perú", at=0).fly("Chile", at=0.5), "moving until 1.20"),
                       (lambda: m(view="Perú").pin("Tokio", at=0).element(2), "fly('Tokio')"), (lambda: Globe("g", view="Perú").pin("Yakarta", at=0).element(2), "behind the ball"),
                       (lambda: m().pin("Lima", at=5).element(2), "lasts 2.00"), (lambda: m().country(["Perú", "Chile"], label="x"), "one label for 2")):
        with pytest.raises(ValueError, match=re.escape(says)):
            call()


def test_palettes_have_every_role():
    assert len({tuple(p) for p in PALETTES.values()}) == 1


NAMES = ["Vuelo por el Globo", "Giro al Lugar", "Zoom al País", "Ruta con Paradas", "Travesía en Barco", "Mapa de Datos"]


def test_the_recipes_of_the_skill_run_and_have_the_names_of_the_readme():
    root = Path(__file__).parents[1]
    skill, readme = ((root / p).read_text(encoding="utf-8") for p in (".claude/skills/vf-maps/SKILL.md", "README.md"))
    made: dict = {}
    exec(re.search(r"```python\n(.*?)```", skill, re.DOTALL)[1], made)           # noqa: S102 - the file that an agent copies
    for name in NAMES:
        assert re.search(rf"^\|.*\b{name} \|", readme, re.MULTILINE), f"{name} is not over its GIF"
        assert name in skill.split("---")[1] and catalog.named_in(f"Utiliza {name} para el final")
        el = made[catalog.words(name).replace(" ", "_")].element(made["D"])
        Scene("s", made["D"], elements=[el]).check_ids()
        assert "<path" in Composition(scenes=[Scene("s", made["D"], elements=[el])]).frame_svg(3)
