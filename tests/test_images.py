"""Pictures from files and pixel art as vectors."""

import base64
import io

import pytest

from vectorframes import Composition, Group, Picture, Rect, Scene, compile_hyperframes, sprite
from vectorframes.images import picture_info

Image = pytest.importorskip("PIL.Image")
pytest.importorskip("resvg_py")


def save(path, kind="PNG", size=(4, 2), **kw):
    im = Image.new("RGB", size, "#ff0000")
    im.paste("#0000ff", (size[0] // 2, 0, size[0], size[1]))
    im.save(path, kind, **kw)
    return path


def frame(*els, w=80, h=40):
    from vectorframes.preview import svg_png

    return Image.open(io.BytesIO(svg_png(Scene("a", 1, "#ffffff", list(els)).svg(0, w, h)))).convert("RGB")


@pytest.mark.parametrize(("kind", "kw"), [("PNG", {}), ("JPEG", {}), ("JPEG", {"progressive": True}), ("WEBP", {}), ("WEBP", {"lossless": True})])
def test_the_bytes_say_what_a_picture_is_not_its_extension(tmp_path, kind, kw):
    data = save(tmp_path / "x.png", kind, (37, 21), **kw).read_bytes()
    assert picture_info(data) == (kind.lower(), 37, 21)


def test_a_picture_is_embedded_cropped_and_pixelated(tmp_path):
    f = save(tmp_path / "a.png")
    im = frame(Picture("p", src=f, w=80, pixelated=True, x=40, y=20))
    assert im.getpixel((36, 20)) == (255, 0, 0) and im.getpixel((44, 20)) == (0, 0, 255)  # a hard edge
    only = frame(Picture("p", src=f, w=80, crop=(2, 0, 2, 2), x=40, y=20))
    assert only.getpixel((40, 20)) == (0, 0, 255)
    html = compile_hyperframes(Composition(scenes=[Scene("a", 0.2).add(Picture("p", src=f, h=100))]), tmp_path / "out").read_text()
    assert base64.b64encode(f.read_bytes()).decode() in html and str(tmp_path) not in html
    assert Group("g", children=[Picture("q", src=f, h=100)])._local_box() == (-100, -50, 100, 50)


def test_a_wrong_picture_says_what_to_do(tmp_path):
    f = save(tmp_path / "a.png")
    for kw, says in (({"src": tmp_path / "no.png", "w": 9}, "no file"), ({"src": f}, "width w or its height h"), ({"src": f, "w": 9, "crop": (0, 0, 9, 9)}, "4 x 2")):
        with pytest.raises(ValueError, match=says):
            Picture("p", **kw)
    (tmp_path / "b.png").write_text("<svg/>")
    with pytest.raises(ValueError, match="load_svg"):
        Picture("p", src=tmp_path / "b.png", w=9)


def test_a_sprite_is_cells_whose_colours_can_change(tmp_path):
    f = save(tmp_path / "a.png")
    im = frame(Rect("bg", w=1, h=1), sprite("s", f, 10, x=20, y=10, recolour={"#0000FF": "#00ff00"}))
    assert im.getpixel((5, 5)) == (255, 0, 0) and im.getpixel((35, 15)) == (0, 255, 0) and im.getpixel((45, 5)) == (255, 255, 255)
    with pytest.raises(ValueError, match="#0000ff, #ff0000"):
        sprite("s", f, 10, recolour={"#123456": "#fff"})
