"""Makes vectorframes/world.dat, the countries, lakes and cities of `WorldMap` and `Globe`, from Natural Earth (public domain).

    python docs/data/world.py <folder>          # it downloads there what is missing (about 20 MB)

Borders in dispute: the version that Natural Earth publishes for Spain, the closest to the resolutions of the UN (Crimea in Ukraine, the whole of Western
Sahara apart from Morocco, one Cyprus, one Somalia), with Kosovo apart from Serbia, as most countries in the Americas and in Europe draw it.

Neighbours share their border: outlines are cut into arcs, each arc is stored once, and every point says from which scale it is worth drawing."""

import json
import math
import struct
import sys
import urllib.request
import zipfile
import zlib
from array import array
from collections import defaultdict
from heapq import heapify, heappop, heappush
from itertools import pairwise
from pathlib import Path

URL = "https://naciscdn.org/naturalearth/10m"
LAYERS = {"cultural": ("ne_10m_admin_0_countries_esp", "ne_10m_admin_0_countries", "ne_10m_populated_places"), "physical": ("ne_10m_lakes",)}
OUT = Path(__file__).parents[2] / "vectorframes" / "world.dat"
UNIT = 1000                                                                     # stored in thousandths of a degree
FINEST, FIRST, STEP = (1800.0, 24000.0), 60.0, 1.25                              # px per radian: detail of the largest and of the smallest countries, that of level 0, and between levels
LAKE = 1800                                                                     # km2 of the smallest lake that is kept
SPANISH = {"TWN": "Taiwán", "SWZ": "Esuatini", "CZE": "Chequia", "SMX": "Sint Maarten", "SXM": "Sint Maarten", "FLK": "Islas Malvinas", "QAT": "Catar", "USA": "Estados Unidos"}


def table(path):
    b = path.read_bytes()
    n, head, size = struct.unpack("<IHH", b[4:12])
    fields, o = [], 32
    while b[o] != 13:
        fields.append((b[o:o + 11].split(b"\0")[0].decode(), b[o + 16]))
        o += 32
    for i in range(n):
        q, row = head + i * size + 1, {}
        for name, w in fields:
            row[name] = b[q:q + w].decode("utf-8", "ignore").strip("\0 ")
            q += w
        yield row


def shapes(path):
    """The rings of every record, in whole units, without the repeated last point."""
    b, o = path.read_bytes(), 100
    while o < len(b):
        size = struct.unpack(">i", b[o + 4:o + 8])[0] * 2
        o += 8
        rings = []
        if struct.unpack("<i", b[o:o + 4])[0] == 5:
            parts, points = struct.unpack("<ii", b[o + 36:o + 44])
            starts = [*struct.unpack(f"<{parts}i", b[o + 44:o + 44 + 4 * parts]), points]
            xy = struct.unpack(f"<{2 * points}d", b[o + 44 + 4 * parts:o + 44 + 4 * parts + 16 * points])
            for i, j in pairwise(starts):
                ring = []
                for k in range(i, j):
                    p = (round(xy[2 * k] * UNIT), round(xy[2 * k + 1] * UNIT))
                    if not ring or p != ring[-1]:
                        ring.append(p)
                while len(ring) > 1 and ring[0] == ring[-1]:
                    ring.pop()
                if len(ring) > 2:
                    rings.append(ring)
        yield rings
        o += size


def area(ring):
    """Steradians, signed."""
    f = math.pi / 180 / UNIT
    return sum((b[0] - a[0]) * f * (math.sin(a[1] * f) + math.sin(b[1] * f)) for a, b in zip(ring, [*ring[1:], ring[0]], strict=True)) / 2


def weights(pts):
    """Visvalingam: for each point, the area (in steradians) that is lost without it. The ends are never lost."""
    f, n = math.pi / 180 / UNIT, len(pts)

    def tri(a, b, c):
        (ax, ay), (bx, by), (cx, cy) = pts[a], pts[b], pts[c]
        return abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) / 2 * f * f * math.cos(by * f)

    out, left, right = [math.inf] * n, [i - 1 for i in range(n)], [i + 1 for i in range(n)]
    now = [0.0] * n
    heap = []
    for i in range(1, n - 1):
        now[i] = tri(i - 1, i, i + 1)
        heap.append((now[i], i))
    heapify(heap)
    worst = 0.0
    while heap:
        w, i = heappop(heap)
        if w != now[i] or out[i] != math.inf:
            continue
        worst = max(worst, w)
        out[i] = worst
        a, b = left[i], right[i]
        right[a], left[b] = b, a
        for k in (a, b):
            if 0 < k < n - 1:
                now[k] = tri(left[k], k, right[k])
                heappush(heap, (now[k], k))
    return out


def level(w):
    """The first level at which an area is as large as one pixel."""
    if w <= 0:
        return 99
    return max(0, math.ceil(math.log(1 / math.sqrt(w) / FIRST, STEP))) if w != math.inf else 0


def topology(records):
    """Arcs (points, countries that use them) and, for each record, rings as lists of arcs: i, or ~i when it is walked backwards."""
    around = defaultdict(set)
    for rings in records:
        for r in rings:
            for a, p, b in zip([r[-1], *r[:-1]], r, [*r[1:], r[0]], strict=True):
                around[p].add((min(a, b), max(a, b)))
    joint = {p for p, pairs in around.items() if len(pairs) > 1}
    arcs, index, used, out = [], {}, [], []
    for who, rings in enumerate(records):
        mine = []
        for r in rings:
            cuts = [k for k, p in enumerate(r) if p in joint]
            if cuts:
                r = r[cuts[0]:] + r[:cuts[0]]
            else:
                k = r.index(min(r))
                r = r[k:] + r[:k]
            r = [*r, r[0]]
            cuts = [0, *(k for k in range(1, len(r) - 1) if r[k] in joint), len(r) - 1]
            chain = []
            for a, b in pairwise(cuts):
                pts = tuple(r[a:b + 1])
                if pts in index:
                    i = index[pts]
                elif pts[::-1] in index:
                    i = ~index[pts[::-1]]
                else:
                    i = index[pts] = len(arcs)
                    arcs.append(pts)
                    used.append(set())
                used[i if i >= 0 else ~i].add(who)
                chain.append(i)
            mine.append(chain)
        out.append(mine)
    return arcs, used, out


def inside(p, rings):
    odd = False
    for r in rings:
        for a, b in zip(r, [*r[1:], r[0]], strict=True):
            if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
                odd = not odd
    return odd


def owner(lake, geo):
    """The country that has a whole lake, or -1 when several share it."""
    some = lake[::max(1, len(lake) // 12)]
    for k, rings in enumerate(geo):
        if any(min(q[0] for q in r) <= some[0][0] <= max(q[0] for q in r) and min(q[1] for q in r) <= some[0][1] <= max(q[1] for q in r) for r in rings) and inside(some[0], rings):
            return k if all(inside(p, rings) for p in some) else -1
    return -1


def main(folder):
    folder = Path(folder)
    for kind, names in LAYERS.items():
        for name in names:
            if not (folder / name / f"{name}.shp").is_file():
                (folder / name).mkdir(parents=True, exist_ok=True)
                urllib.request.urlretrieve(f"{URL}/{kind}/{name}.zip", folder / name / f"{name}.zip")
                zipfile.ZipFile(folder / name / f"{name}.zip").extractall(folder / name)
    def read(name):
        base = folder / name / name
        return {row["ADM0_A3"]: (row, rings) for row, rings in zip(table(base.with_suffix(".dbf")), shapes(base.with_suffix(".shp")), strict=True)}

    chosen, common = read("ne_10m_admin_0_countries_esp"), read("ne_10m_admin_0_countries")
    chosen.update({k: common[k] for k in ("SRB", "KOS")})
    rows, geo = [row for row, _ in chosen.values()], [rings for _, rings in chosen.values()]
    km2 = 6371 ** 2
    geo = [[r for r in rings if abs(area(r)) * km2 > 1.5 or len(rings) < 4] for rings in geo]    # rocks that no zoom shows
    water = [rings for rings in shapes(folder / "ne_10m_lakes" / "ne_10m_lakes.shp") if sum(area(r) for r in rings) * km2 > LAKE]
    arcs, used, chains = topology([*geo, *water])
    n_land = len(geo)

    side = [math.sqrt(sum(abs(area(r)) for r in rings) or 1e-12) for rings in [*geo, *water]]
    xy, lengths, levels, points = array("i"), array("i"), bytearray(), 0
    for pts, who in zip(arcs, used, strict=True):
        fine = max(FINEST[0], min(FINEST[1], 450 / min(side[k] for k in who)))   # what lets its smallest owner fill the screen
        w = [level(v) for v in weights(pts)]
        if len(pts) > 2:                                                         # a shape never closes on itself: its strongest points always stay
            best = sorted(range(1, len(pts) - 1), key=lambda k: w[k])[:3 if pts[0] == pts[-1] else 1]
            for k in best:
                w[k] = 0
        top = level(1 / fine ** 2)
        keep = [k for k in range(len(pts)) if w[k] <= top]
        last = (0, 0)
        for k in keep:
            xy.extend((pts[k][0] - last[0], pts[k][1] - last[1]))
            last = pts[k]
            levels.append(w[k])
        lengths.append(len(keep))
        points += len(keep)
    size = lambda r: round(math.sqrt(abs(area(r))) * 1e5)                        # its side, in hundred-thousandths of a radian
    box = lambda r: [min(p[0] for p in r), min(p[1] for p in r), max(p[0] for p in r), max(p[1] for p in r)]
    countries = []
    for row, rings, chain in zip(rows, geo, chains, strict=False):
        a3 = row["ADM0_A3"]
        iso2 = row["ISO_A2_EH"] if row["ISO_A2_EH"] != "-99" else ""
        iso3 = row["ISO_A3_EH"] if row["ISO_A3_EH"] != "-99" else a3
        names = [SPANISH.get(a3, row["NAME_ES"]), row["NAME_EN"], row["NAME"], row["NAME_LONG"], row["NAME_ES"], row["FORMAL_EN"], iso3, a3]
        countries.append({"id": a3, "iso2": iso2, "names": list(dict.fromkeys(n for n in names if n)), "continent": row["CONTINENT"], "sub": row["SUBREGION"],
                          "at": [round(float(row["LABEL_X"]), 2), round(float(row["LABEL_Y"]), 2)],
                          "rings": [[size(r), int(area(r) < 0), box(r), c] for r, c in zip(rings, chain, strict=True)]})
    seas = [[size(r), int(area(r) < 0), box(r), c, owner(r, geo)] for rings, chain in zip(water, chains[n_land:], strict=True) for r, c in zip(rings, chain, strict=True)]
    borders = [i for i, u in enumerate(used) if len(u) > 1 and max(u) < n_land]
    cities = []
    for c in table(folder / "ne_10m_populated_places" / "ne_10m_populated_places.dbf"):
        pop, kind = int(float(c["POP_MAX"] or 0)), c["FEATURECLA"]
        cap = 2 if kind == "Admin-0 capital" else 1 if "Admin-0" in kind else 0
        if pop >= 50000 or cap or "capital" in kind:
            names = list(dict.fromkeys(n for n in (c["NAME_ES"], c["NAME_EN"], c["NAME"], c["NAMEASCII"]) if n))
            cities.append([names, c["ADM0_A3"], c["ADM1NAME"], round(float(c["LONGITUDE"]), 3), round(float(c["LATITUDE"]), 3), pop, cap])
    cities.sort(key=lambda c: (-c[6], -c[5], c[0][0]))
    head = json.dumps({"unit": UNIT, "first": FIRST, "step": STEP, "arcs": len(arcs), "points": points, "countries": countries, "lakes": seas, "borders": borders, "cities": cities},
                      ensure_ascii=False, separators=(",", ":")).encode()
    if sys.byteorder == "big":
        xy.byteswap()
        lengths.byteswap()
    # x and y apart and high bytes apart from low ones: it compresses to half
    raw = xy.tobytes()
    planes = b"".join(raw[k::8] for k in range(8))
    data = struct.pack("<I", len(head)) + head + lengths.tobytes() + bytes(levels) + planes
    OUT.write_bytes(zlib.compress(data, 9))
    print(f"{len(countries)} countries, {len(seas)} lakes, {len(arcs)} arcs, {points} points, {len(borders)} borders, {len(cities)} cities: {OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "natural-earth")
