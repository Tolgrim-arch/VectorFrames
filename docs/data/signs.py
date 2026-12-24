"""Makes vectorframes/signs.json: letters as flat polygons, for the signs of the places (`Place.write`). From Dela Gothic One (SIL Open Font License 1.1, (c) 2020 The Dela Gothic Project Authors).

    npm pack @fontsource/dela-gothic-one && tar xzf fontsource-dela-gothic-one-*.tgz
    pip install fonttools shapely                                       # only to make the file; VectorFrames does not need them
    python docs/data/signs.py package/files

Holes are cut open (a ring becomes two halves), so every piece is a simple polygon. Units: hundredths of the height of a letter, y up. To have another character on a sign, add it to MORE and run this again."""

import json
import sys
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from shapely import Polygon
from shapely.geometry import LineString, MultiPolygon
from shapely.ops import split, unary_union

OUT = Path(__file__).parents[2] / "vectorframes" / "signs.json"
LATIN = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,:;!?¡¿+-&/%'()#$°ÁÉÍÓÚÑÜáéíóúñü¥→←・ー、。々"
KANA = "".join(chr(c) for c in (*range(0x3041, 0x3094), *range(0x30A1, 0x30F7)))
COMMON = "".join(bytes((row, cell)).decode("euc_jp", "ignore") for row in range(0xB0, 0xD0) for cell in range(0xA1, 0xFF))      # the 2965 kanji of level 1 of JIS X 0208: all those of daily life
MORE = "丼餃饂飩麺珈琲蕎餡饅頭祗籤狐狸"                                                                      # and any other


def polygons(glyphs, cmap, ch):
    pen = DecomposingRecordingPen(glyphs)
    glyphs[cmap[ord(ch)]].draw(pen)
    rings, now, at = [], [], (0, 0)
    for op, args in pen.value:
        if op == "moveTo":
            now, at = [args[0]], args[0]
        elif op == "lineTo":
            now.append(args[0])
            at = args[0]
        elif op == "qCurveTo":
            pts = list(args)
            for i, c in enumerate(pts[:-1]):
                end = pts[-1] if i == len(pts) - 2 else ((c[0] + pts[i + 1][0]) / 2, (c[1] + pts[i + 1][1]) / 2)
                now += [tuple((1 - u) ** 2 * at[k] + 2 * u * (1 - u) * c[k] + u * u * end[k] for k in (0, 1)) for u in (1 / 3, 2 / 3, 1)]
                at = end
        elif op == "curveTo":
            a, b, end = args
            now += [tuple((1 - u) ** 3 * at[k] + 3 * u * (1 - u) ** 2 * a[k] + 3 * u * u * (1 - u) * b[k] + u ** 3 * end[k] for k in (0, 1)) for u in (0.25, 0.5, 0.75, 1)]
            at = end
        elif op == "closePath" and len(now) > 2:
            rings.append(now)
    area = lambda r: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1], strict=True)) / 2
    if not rings:
        return []
    solid = 1 if area(max(rings, key=lambda r: abs(area(r)))) > 0 else -1
    shape = unary_union([Polygon(r).buffer(0) for r in rings if area(r) * solid > 0]).difference(unary_union([Polygon(r).buffer(0) for r in rings if area(r) * solid < 0]))
    todo, out = [shape], []
    while todo:
        g = todo.pop()
        if isinstance(g, MultiPolygon) or g.geom_type == "GeometryCollection":
            todo += [x for x in g.geoms if x.geom_type in ("Polygon", "MultiPolygon")]
        elif g.interiors:
            c = Polygon(g.interiors[0]).representative_point()
            _, y0, _, y1 = g.bounds
            todo += list(split(g, LineString([(c.x, y0 - 9), (c.x + 0.01, y1 + 9)])).geoms)
        elif g.area > 30:
            out.append(g)
    return out


def main(folder):
    data, scale = {}, None
    fonts = [TTFont(f) for f in sorted(Path(folder).glob("*-400-normal.woff"))]
    for ch in dict.fromkeys(LATIN + KANA + COMMON + MORE):
        font = next((f for f in fonts if ord(ch) in f.getBestCmap()), None)
        if font is None:
            print("not in the font:", ch)
            continue
        scale = 100 / font["head"].unitsPerEm
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        polys = [[round(v * scale) for p in g.simplify(0.35 / scale).exterior.coords[:-1] for v in p] for g in polygons(glyphs, cmap, ch)]
        data[ch] = [round(glyphs[cmap[ord(ch)]].width * scale), *(p for p in polys if len(p) >= 6)]
    OUT.write_text(json.dumps({"font": "Dela Gothic One, (c) 2020 The Dela Gothic Project Authors, SIL Open Font License 1.1", "letters": data}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(len(data), "letters,", OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1])
