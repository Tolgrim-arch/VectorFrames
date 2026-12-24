"""Reference pictures that arrive in any format, and the study of lit places: where a shadow falls."""

import sys
from pathlib import Path

import pytest

from vectorframes.cli import main

image = pytest.importorskip("PIL.Image")
sys.path.insert(0, str(Path(__file__).parents[1] / "examples" / "backgrounds"))


def test_reference_opens_jfif_and_measures_its_shadow(tmp_path, capsys):
    im = image.new("RGB", (400, 300), (230, 210, 180))
    im.paste((round(230 * 0.5), round(210 * 0.65), round(180 * 0.85)), (200, 0, 400, 300))
    im.save(tmp_path / "a.jfif", "JPEG", quality=95)
    image.new("RGBA", (50, 60), (255, 0, 0, 0)).save(tmp_path / "b.webp")
    out = tmp_path / "out"
    assert main(["reference", str(tmp_path), "-o", str(out)]) == 0
    said = capsys.readouterr().out
    assert image.open(out / "ref01.png").format == "PNG" and image.open(out / "sheet.png").width > 900
    r, g, b = (int(said.split("multiply by about #")[1][i:i + 2], 16) / 255 for i in (0, 2, 4))
    assert abs(r - 0.5) < 0.04 and abs(g - 0.65) < 0.04 and abs(b - 0.85) < 0.04
    assert "no clear cast shadow" in said and image.open(out / "ref02.png").getpixel((5, 5)) == (255, 255, 255)


def test_reference_says_what_to_do_with_what_is_not_a_picture(tmp_path, capsys):
    (tmp_path / "x.jfif").write_text("no")
    assert main(["reference", str(tmp_path / "x.jfif"), "-o", str(tmp_path / "o")]) == 2 and "not a picture" in capsys.readouterr().err
    image.new("RGB", (9, 9)).save(tmp_path / "ref01.png")
    assert main(["reference", str(tmp_path / "ref01.png"), "-o", str(tmp_path)]) == 2 and "already in" in capsys.readouterr().err


def test_a_shadow_falls_where_the_sun_sends_it():
    from sunlight import Place

    from vectorframes.space import Space

    p = Place(Space(1080, 1920, eye=1.5), (1, -1, 1))
    ground = [(-9, 0, 1), (9, 0, 1), (9, 0, 20), (-9, 0, 20)]
    s = p.add((ground, "#ffffff"))
    n = p._facing(s)
    assert n[1] > 0.99 and p.lit(s)
    post = [(0, 0, 5), (0.1, 0, 5), (0.1, 2, 5), (0, 2, 5)]
    tip = max(p.thrown(post, n, ground[0]), key=lambda q: q[2])
    assert tip == pytest.approx((2, 0, 7), abs=0.12)                           # two metres high at 45 degrees: two metres to the right and two away
    assert p.thrown([(0, -1, 5), (1, -1, 5), (1, -2, 5)], n, ground[0]) == []    # what is under the ground throws nothing on it
    p.add((post, "#333333"))
    assert p.shade_of(s)[0] and not p.shade_of(p.sheets[1])[0]


def test_a_shelf_throws_with_the_faces_that_nobody_sees():
    """Seen from below, its top is hidden from the viewer and not from the sun: without it a line of light slipped under the shelf."""
    from sunlight import Place

    from vectorframes.space import Space

    p = Place(Space(1080, 1920, eye=1.5), (0.6, -0.5, 0.8))
    p.box(-1, 3, 6, 2, 0.1, 1, "#aa7744")
    top = [s for s in p.sheets if all(q[1] == 3.1 for q in s.body[0][0])]
    assert len(top) == 1 and top[0].casts and not top[0].seen
