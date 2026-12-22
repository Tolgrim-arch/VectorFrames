"""Real pictures inside a video: screenshots, photographs, results of a program, sprites.

    Picture("shot", "assets/app.png", w=900, x=540, y=800)                  # the file itself, embedded; nothing is read at render time
    Picture("zoom", "assets/slime.png", w=900, crop=(180, 60, 60, 60), pixelated=True)
    sprite("slime", "assets/slime_30x20.png", px=30, recolour={"#36d0c7": "#f0566a"})   # pixel art as vector cells, one path per colour

Paths are absolute or relative to the working directory: in a project use `HERE / "assets" / "app.png"`.
"""

from __future__ import annotations

import base64
import struct
from dataclasses import dataclass
from pathlib import Path as File
from typing import Any

from vectorframes.elements import Element, Extent, Group, _n
from vectorframes.pixelscape import _paths

MIME = {"png": "image/png", "jpeg": "image/jpeg", "webp": "image/webp"}
HEAVY = 3_000_000


def picture_info(data: bytes) -> tuple[str, int, int]:
    """(kind, width, height) from the bytes: the extension lies often (a .png that is a WebP)."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return ("png", *struct.unpack(">II", data[16:24]))
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                break
            marker = data[i + 1]
            if marker == 0xFF or marker == 0x01 or 0xD0 <= marker <= 0xD8:     # padding and markers without a length
                i += 1 if marker == 0xFF else 2
                continue
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return "jpeg", w, h
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8X":
            return "webp", 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if kind == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return "webp", 1 + (bits & 0x3FFF), 1 + (bits >> 14 & 0x3FFF)
        if kind == b"VP8 ":
            w, h = struct.unpack("<HH", data[26:30])
            return "webp", w & 0x3FFF, h & 0x3FFF
    raise ValueError("not a PNG, JPEG or WebP picture: convert it first (an SVG is loaded with svgfile.load_svg)")


@dataclass
class Picture(Element):
    """A picture file, centred on its origin. Give `w` or `h`; the other follows. `crop`: x, y, width, height in pixels of the file.
    `pixelated`: enlarged with hard squares, for pixel art and for looking at pixels. Rounded corners: a Group with `clip=Rect(..., r=40)`."""

    src: str | File = ""
    w: float | None = None
    h: float | None = None
    crop: tuple[float, float, float, float] | None = None
    pixelated: bool = False

    def __post_init__(self) -> None:
        super().__post_init__()
        path = File(self.src)
        if not path.is_file():
            raise ValueError(f"picture {self.id!r}: there is no file {path}")
        data = path.read_bytes()
        if len(data) > HEAVY:
            raise ValueError(f"picture {self.id!r}: {path.name} weighs {len(data) / 1e6:.1f} MB and is copied into every frame: make it smaller (2160 px wide is enough)")
        kind, self._pw, self._ph = picture_info(data)
        self._uri = f"data:{MIME[kind]};base64,{base64.b64encode(data).decode()}"
        cx, cy, cw, ch = self.crop or (0, 0, self._pw, self._ph)
        if cw <= 0 or ch <= 0 or cx < 0 or cy < 0 or cx + cw > self._pw + 1e-6 or cy + ch > self._ph + 1e-6:
            raise ValueError(f"picture {self.id!r}: crop {self.crop} leaves the file, which measures {self._pw} x {self._ph}")
        if self.w is None and self.h is None:
            raise ValueError(f"picture {self.id!r}: give its width w or its height h in px of the video")
        self.w = self.w if self.w is not None else self.h * cw / ch
        self.h = self.h if self.h is not None else self.w * ch / cw

    def _local_box(self) -> Extent:
        return -self.w / 2, -self.h / 2, self.w / 2, self.h / 2

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        cx, cy, cw, ch = self.crop or (0, 0, self._pw, self._ph)
        how = ' style="image-rendering:pixelated"' if self.pixelated else ""
        image = f'<image x="0" y="0" width="{self._pw}" height="{self._ph}" preserveAspectRatio="none"{how} href="{self._uri}"/>'
        # a nested <svg> cuts to the crop without a clipPath, which costs a pass over the canvas
        return (f'<svg x="{_n(-self.w / 2)}" y="{_n(-self.h / 2)}" width="{_n(self.w)}" height="{_n(self.h)}" '
                f'viewBox="{_n(cx)} {_n(cy)} {_n(cw)} {_n(ch)}" preserveAspectRatio="none">{image}</svg>')


def read_pixels(src: str | File) -> list[list[str | None]]:
    """Rows of "#rrggbb", None where it is transparent. Needs Pillow."""
    from vectorframes.preview import _need

    _need("PIL")
    from PIL import Image

    im = Image.open(src).convert("RGBA")
    px = im.load()
    return [[None if px[x, y][3] < 128 else "#{:02x}{:02x}{:02x}".format(*px[x, y][:3]) for x in range(im.width)] for y in range(im.height)]


def sprite(id: str, src: str | File | list[list[str | None]], px: float = 24, *, recolour: dict[str, str] | None = None, **kw: Any) -> Group:
    """Pixel art at its real resolution (a small file, or rows from `read_pixels`) as vector cells of `px`, centred on its origin.
    recolour: {colour of the file: new colour}; one that the file does not have is an error, with the list of those it has."""
    rows = src if isinstance(src, list) else read_pixels(src)
    h, w = len(rows), max(map(len, rows))
    if w * h > 65536:
        raise ValueError(f"sprite {id!r} measures {w} x {h}: that is a picture, not pixel art at its real size. Use Picture(..., pixelated=True)")
    change = {k.lower(): v for k, v in (recolour or {}).items()}
    colours = sorted({c for row in rows for c in row if c})
    if unknown := sorted(set(change) - set(colours)):
        raise ValueError(f"sprite {id!r} has no {', '.join(unknown)}. Its colours: {', '.join(colours[:40])}")
    index = {c: i for i, c in enumerate(colours)}
    grid = [[index[c] if c else -1 for c in row] for row in rows]
    cells = Group(f"{id}_px", x=-w * px / 2, y=-h * px / 2, children=_paths(id, grid, [change.get(c, c) for c in colours], px))
    return Group(id, children=[cells], **kw)
