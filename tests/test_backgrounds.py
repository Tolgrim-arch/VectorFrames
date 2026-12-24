"""Reference pictures that arrive in any format."""

import pytest

from vectorframes.cli import main

image = pytest.importorskip("PIL.Image")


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
