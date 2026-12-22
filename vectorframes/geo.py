"""The Earth as data: countries, lakes and cities by name, in Spanish or English, with outlines that have the detail that each zoom needs.

    from vectorframes.geo import place, countries
    place("Santiago").lon, place("Japón").box

`WorldMap` and `Globe` (`vectorframes.world`) draw it. The data comes from Natural Earth (public domain); docs/data/world.py makes world.dat."""

from __future__ import annotations

import difflib
import functools
import json
import math
import struct
import sys
import zlib
from array import array
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from vectorframes.styles import words

RAD = math.pi / 180
Box = tuple[float, float, float, float]                                         # west, south, east, north, in degrees; the east may pass 180

# What `view` and `fly` can frame besides countries and cities.
REGIONS: dict[tuple[str, ...], Box] = {
    ("mundo", "world", "tierra", "earth", "planeta"): (-180, -57, 180, 78),
    ("américa", "americas", "the americas"): (-130, -56, -34, 62),
    ("américa del sur", "sudamérica", "suramérica", "south america"): (-82, -56, -34, 13),
    ("américa del norte", "norteamérica", "north america"): (-140, 8, -55, 68),
    ("centroamérica", "américa central", "central america"): (-93, 7, -77, 19),
    ("caribe", "the caribbean", "caribbean"): (-86, 9, -59, 27),
    ("latinoamérica", "américa latina", "latin america"): (-118, -56, -34, 33),
    ("europa", "europe"): (-11, 35, 41, 70),
    ("áfrica", "africa"): (-18, -35, 52, 38),
    ("asia",): (26, -10, 146, 56),
    ("oriente medio", "medio oriente", "oriente próximo", "middle east"): (25, 12, 63, 42),
    ("sudeste asiático", "southeast asia", "south east asia"): (92, -11, 141, 28),
    ("asia oriental", "este de asia", "lejano oriente", "east asia"): (100, 18, 146, 50),
    ("oceanía", "oceania"): (112, -48, 180, 0),
    ("mediterráneo", "mediterranean"): (-6, 30, 37, 46),
    ("atlántico", "atlántico norte", "atlantic", "north atlantic"): (-82, 5, 5, 62),
    ("pacífico", "pacific"): (120, -50, 292, 58),
    ("índico", "océano índico", "indian ocean"): (32, -38, 120, 28),
    ("ártico", "arctic"): (-180, 62, 180, 84),
}
_EU = "AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE"
_LATIN = "MEX GTM HND SLV NIC CRI PAN CUB DOM HTI PRI COL VEN ECU PER BOL CHL ARG URY PRY BRA"
# What `country` can paint at once.
GROUPS: dict[tuple[str, ...], Any] = {
    ("unión europea", "european union", "ue", "eu"): _EU,
    ("latinoamérica", "américa latina", "latin america"): _LATIN,
    ("mercosur", "mercosul"): "ARG BRA PRY URY BOL",
    ("norteamérica", "américa del norte", "north america"): "CAN USA MEX",
    ("américa del sur", "sudamérica", "suramérica", "south america"): lambda c: c.continent == "South America",
    ("centroamérica", "américa central", "central america"): "GTM BLZ HND SLV NIC CRI PAN",
    ("caribe", "caribbean"): lambda c: c.sub == "Caribbean",
    ("américa", "americas"): lambda c: c.continent in ("South America", "North America"),
    ("europa", "europe"): lambda c: c.continent == "Europe",
    ("áfrica", "africa"): lambda c: c.continent == "Africa" or c.sub.endswith("Africa"),
    ("asia",): lambda c: c.continent == "Asia",
    ("oceanía", "oceania"): lambda c: c.continent == "Oceania",
    ("nórdicos", "países nórdicos", "nordic countries"): "NOR SWE FIN DNK ISL",
    ("mundo", "world"): lambda c: c.continent != "Antarctica",
}
# Where the rule of `Country.box` gives more than people have in mind: without Alaska and Hawaii, Svalbard, Okinawa...
BOXES = {"USA": (-125, 24.4, -66.6, 49.5), "NOR": (4.4, 57.8, 31.3, 71.3), "CHL": (-75.8, -56, -66.3, -17.4), "JPN": (129.4, 30.9, 146, 45.6)}
# Other names that people use.
ALIASES = {"eeuu": "USA", "ee uu": "USA", "estados unidos de america": "USA", "uk": "GBR", "gran bretana": "GBR", "inglaterra": "GBR", "england": "GBR", "holanda": "NLD", "holland": "NLD", "republica checa": "CZE",
           "czech republic": "CZE", "emiratos": "ARE", "emiratos arabes": "ARE", "uae": "ARE", "corea": "KOR", "korea": "KOR", "qatar": "QAT", "congo": "COD", "rd congo": "COD", "bielorusia": "BLR", "belarus": "BLR",
           "myanmar": "MMR", "swaziland": "SWZ", "ivory coast": "CIV", "east timor": "TLS", "kazajstan": "KAZ", "bahrein": "BHR", "bangladesh": "BGD", "arabia saudi": "SAU", "malawi": "MWI", "botswana": "BWA", "zimbabwe": "ZWE",
           "kenya": "KEN", "falkland": "FLK", "falklands": "FLK", "malvinas": "FLK", "turkiye": "TUR", "vaticano": "VAT"}
CITY_ALIASES = {"nyc": "nueva york", "cdmx": "ciudad de mexico", "mexico df": "ciudad de mexico", "la": "los angeles", "washington": "washington d c", "pekin": "beijing", "peking": "beijing", "bombay": "mumbai",
                "calcuta": "kolkata", "san pablo": "sao paulo", "kiev": "kyiv", "tel aviv": "tel aviv yafo", "santiago": "santiago de chile", "bangalore": "bengaluru"}


@dataclass
class Ring:
    """One closed outline. side: the side of a square with its area, in radians: times the scale, its size in px."""

    side: float
    hole: bool
    box: Box
    arcs: tuple[int, ...]


@dataclass
class Country:
    id: str
    names: list[str]
    continent: str
    sub: str
    lon: float
    lat: float
    rings: list[Ring] = field(repr=False)
    lakes: list[Ring] = field(repr=False, default_factory=list)

    @functools.cached_property
    def box(self) -> Box:
        """What people think of when they name it: the main land and what is near, not the islands on another ocean."""
        if self.id in BOXES:
            return BOXES[self.id]
        lands = sorted((r for r in self.rings if not r.hole), key=lambda r: -r.side)
        w, s, e, n = lands[0].box
        reach = 0.22 * max(e - w, n - s) + 0.3
        for r in lands[1:]:
            a, b, c, d = r.box
            turn = 360 * round(((w + e) / 2 - (a + c) / 2) / 360)
            a, c = a + turn, c + turn
            gap = max(a - e, w - c, b - n, s - d)
            if gap < reach or r.side > 0.6 * lands[0].side:
                w, s, e, n = min(w, a), min(s, b), max(e, c), max(n, d)
        return w, s, e, n


@dataclass
class Place:
    """A point with a name, and the box that shows it."""

    name: str
    lon: float
    lat: float
    box: Box
    country: str = ""                                                           # the id of its country
    area: bool = True                                                           # a country or a region, not a point


class _Data:
    def __init__(self) -> None:
        raw = zlib.decompress((Path(__file__).parent / "world.dat").read_bytes())
        n = struct.unpack("<I", raw[:4])[0]
        head = json.loads(raw[4:4 + n])
        at, arcs, points = 4 + n, head["arcs"], head["points"]
        lengths = array("i", raw[at:at + 4 * arcs])
        at += 4 * arcs
        self.levels = raw[at:at + points]
        at += points
        back = bytearray(8 * points)
        for k in range(8):
            back[k::8] = raw[at + k * points:at + (k + 1) * points]
        xy = array("i", bytes(back))
        if sys.byteorder == "big":
            lengths.byteswap()
            xy.byteswap()
        self.xy, self.unit, self.first, self.step = xy, head["unit"], head["first"], math.log(head["step"])
        self.start = [0]
        for k in lengths:
            self.start.append(self.start[-1] + k)
        ring = lambda r: Ring(r[0] / 1e5, bool(r[1]), tuple(v / self.unit for v in r[2]), tuple(r[3]))
        self.countries = [Country(c["id"], c["names"], c["continent"], c["sub"], *c["at"], [ring(r) for r in c["rings"]]) for c in head["countries"]]
        self.lakes = [ring(r) for r in head["lakes"]]
        for r, lake in zip(head["lakes"], self.lakes, strict=True):
            if r[4] >= 0:
                self.countries[r[4]].lakes.append(lake)
        self.borders = head["borders"]
        self.by_id = {c.id: c for c in self.countries}
        self.calls: dict[str, str] = dict(ALIASES)
        for rank in range(max(len(c.names) for c in self.countries)):            # a first name wins over somebody else's second name
            for c, h in zip(self.countries, head["countries"], strict=True):
                if rank < len(c.names):
                    self.calls.setdefault(words(c.names[rank]), c.id)
                if rank == 0 and h["iso2"]:
                    self.calls.setdefault(h["iso2"].lower(), c.id)
        self.cities: dict[str, list[list]] = {}
        for c in head["cities"]:
            for name in {words(x) for x in c[0]}:
                self.cities.setdefault(name, []).append(c)
        self._lines: dict[tuple[int, int], list[tuple[float, float]]] = {}

    def level(self, scale: float) -> int:
        """The level of detail for a scale in px per radian."""
        return max(0, min(99, round(math.log(max(scale, 1e-6) / self.first) / self.step)))

    def line(self, arc: int, level: int) -> list[tuple[float, float]]:
        """The points of an arc in degrees, with what is seen at that level."""
        key = (arc, level)
        if key not in self._lines:
            a, b, x, y, out = self.start[arc], self.start[arc + 1], 0, 0, []
            for k in range(a, b):
                x += self.xy[2 * k]
                y += self.xy[2 * k + 1]
                if self.levels[k] <= level:
                    out.append((x / self.unit, y / self.unit))
            self._lines[key] = out
        return self._lines[key]


@functools.lru_cache(maxsize=1)
def data() -> _Data:
    """The whole Earth, read once."""
    return _Data()


def _near(name: str, options: Iterable[str]) -> str:
    close = difflib.get_close_matches(words(name), list(options), 3, 0.72)
    return f"; did you mean {' or '.join(repr(c) for c in close)}?" if close else ""


def _country(name: str) -> Country | None:
    key = words(name)
    key = key.removeprefix("the ") if key.startswith("the ") else key
    d = data()
    return d.by_id.get(d.calls.get(key, ""))


def _among(table: dict[tuple[str, ...], Any], name: str) -> Any:
    return next((v for names, v in table.items() if words(name) in map(words, names)), None)


def countries(name: str | Sequence[str]) -> list[Country]:
    """The countries behind a name: one, a group such as "Unión Europea" or "América del Sur", or a list of names. ISO codes work too."""
    if not isinstance(name, str):
        return [c for n in name for c in countries(n)]
    if (one := _country(name)) is not None:
        return [one]
    group = _among(GROUPS, name)
    if group is None:
        raise ValueError(f"no country or group {name!r}{_near(name, data().calls)}; use its name in Spanish or English, its ISO code, or one of: {', '.join(n[0] for n in GROUPS)}")
    return [data().by_id[i] for i in group.split()] if isinstance(group, str) else [c for c in data().countries if group(c)]


def _city(name: str) -> Place | None:
    d = data()
    first, _, rest = name.partition(",")
    found = d.cities.get(words(first), []) if rest else []
    found = found or d.cities.get(CITY_ALIASES.get(words(first), words(first)), [])
    if rest.strip():
        land = _country(rest)
        found = [c for c in found if (land and c[1] == land.id) or words(c[2]) == words(rest)]
    if not found:
        return None
    best = sorted(found, key=lambda c: (-(c[6] == 2), -c[5]))
    if len(best) > 1 and best[0][6] < 2 and best[0][5] < 3 * best[1][5]:
        same = {c[1] for c in best}
        options = ", ".join(f"'{first.strip()}, {d.by_id[c[1]].names[0] if len(same) > 1 else c[2]}'" for c in best[:4] if c[1] in d.by_id)
        raise ValueError(f"there are several cities called {name!r}: write {options}")
    c = best[0]
    return Place(c[0][0], c[3], c[4], (c[3] - 5, c[4] - 4, c[3] + 5, c[4] + 4), c[1], False)


def place(spec: Any, area: bool = False) -> Place:
    """A city, a country, a region, (lon, lat) or a box (west, south, east, north).

    area: when a name is both ("Panamá", "Singapur"), the country and not its capital."""
    if isinstance(spec, Place):
        return spec
    if not isinstance(spec, str):
        v = tuple(float(x) for x in spec)
        if len(v) == 2:
            if not (-360 <= v[0] <= 360 and -90 <= v[1] <= 90):
                raise ValueError(f"{spec!r} is not (longitude, latitude): longitude goes first, -180 to 180, and latitude from -90 to 90")
            return Place("", *v, (v[0] - 5, v[1] - 4, v[0] + 5, v[1] + 4), area=False)
        if len(v) == 4 and v[0] < v[2] and v[1] < v[3]:
            return Place("", (v[0] + v[2]) / 2, (v[1] + v[3]) / 2, v)
        raise ValueError(f"{spec!r}: give (longitude, latitude), or (west, south, east, north) with west < east and south < north")
    land, zone = _country(spec), _among(REGIONS, spec)
    town = None
    if land is None or not area:
        town = _city(spec)
        if land is not None and town is not None and town.country != land.id:
            town = None
    if town is not None and (land is None or town.country == land.id) and not (area and land):
        return town
    if land is not None:
        return Place(land.names[0], land.lon, land.lat, land.box, land.id)
    if zone is not None:
        return Place(spec, (zone[0] + zone[2]) / 2, (zone[1] + zone[3]) / 2, zone)
    raise ValueError(f"no place {spec!r}{_near(spec, [*data().calls, *data().cities, *(words(n) for r in REGIONS for n in r)])}; "
                     "use a city, a country, a region (python -m vectorframes tools mapa-animado), or (longitude, latitude)")


def vector(lon: float, lat: float) -> tuple[float, float, float]:
    """The point on a sphere of radius 1."""
    a, b = lon * RAD, lat * RAD
    return math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)


def lonlat(v: Sequence[float]) -> tuple[float, float]:
    x, y, z = v
    return math.atan2(y, x) / RAD, math.atan2(z, math.hypot(x, y)) / RAD


def angle(a: Sequence[float], b: Sequence[float]) -> float:
    """Between two vectors, in radians."""
    c = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    return math.atan2(math.hypot(*c), sum(p * q for p, q in zip(a, b, strict=True)))


def along(a: Sequence[float], b: Sequence[float], u: float) -> tuple[float, float, float]:
    """The point at fraction u of the shortest way over the sphere between two vectors."""
    w = angle(a, b)
    if w < 1e-9:
        return tuple(a)                                                          # type: ignore[return-value]
    if math.pi - w < 1e-6:                                                       # opposite points: any way is the shortest; over the north
        b = (b[0], b[1], b[2] + 1e-4)
        w = angle(a, b)
    p, q = math.sin((1 - u) * w) / math.sin(w), math.sin(u * w) / math.sin(w)
    x, y, z = (p * i + q * j for i, j in zip(a, b, strict=True))
    n = math.sqrt(x * x + y * y + z * z)
    return x / n, y / n, z / n


def km(a: Any, b: Any) -> float:
    """Kilometres between two places, over the surface: a figure for the script that can be checked."""
    p, q = place(a), place(b)
    return 6371.0 * angle(vector(p.lon, p.lat), vector(q.lon, q.lat))
