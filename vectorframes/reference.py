"""Pictures that somebody gives as a reference, turned into something that any agent can open and measure.

    python -m vectorframes reference photo.jfif scan.webp folder/ [-o out]

Phones and chats save .jfif, .webp, .avif or .heic, and many readers return those as pages of bytes. Each picture becomes a PNG with its rotation applied, all of them
go to one numbered sheet, and the figures say what the eye only guesses: the main colours, how vivid they are, and what the shadows multiply.
A reference is for its light, colour and texture: its drawing belongs to whoever made it, so it is not traced and not committed.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

KINDS = {".jfif", ".jpg", ".jpeg", ".jpe", ".png", ".webp", ".avif", ".heic", ".gif", ".bmp", ".tif", ".tiff"}
MAX = 2000                                                                     # px of the long side: larger ones are cut down by the readers anyway


@dataclass
class Measured:
    source: Path
    png: Path
    size: tuple[int, int]
    colours: list[tuple[str, float]]
    saturation: float
    value: float
    shadow: str | None

    def __str__(self) -> str:
        row = " ".join(f"{c} {s:.0%}" for c, s in self.colours)
        shade = f"shadows multiply by about {self.shadow}" if self.shadow else "no clear cast shadow found"
        return f"{self.png}  {self.size[0]}x{self.size[1]}  (from {self.source.name})\n  colours: {row}\n  mean saturation {self.saturation:.2f}, mean value {self.value:.2f}; {shade}"


def _shadow(a) -> str | None:
    """The colour that turns the lit side of a hard border into its dark side, if enough borders keep the order of a cool shadow (red falls most). An estimate."""
    import numpy as np

    k, light = 4, a @ np.array([0.3, 0.59, 0.11])
    if a.shape[1] <= 4 * k:
        return None
    lo, hi, d = a[:, :-2 * k], a[:, 2 * k:], light[:, 2 * k:] - light[:, :-2 * k]
    ys, xs = np.nonzero(np.abs(d) > 0.2)
    if not len(ys):
        return None
    up = (d[ys, xs] > 0)[:, None]
    ratio = np.where(up, lo[ys, xs], hi[ys, xs]) / np.maximum(np.where(up, hi[ys, xs], lo[ys, xs]), 0.02)
    cool = (ratio[:, 0] < ratio[:, 1] + 0.02) & (ratio[:, 1] < ratio[:, 2] + 0.02) & (ratio.max(1) < 1) & (ratio.min(1) > 0.2)
    if cool.sum() < max(60, a.shape[0] * 0.1):
        return None
    return "#" + "".join(f"{round(float(v) * 255):02x}" for v in np.median(ratio[cool], 0))


def _open(f: Path):
    from PIL import Image, ImageOps, UnidentifiedImageError

    try:
        with Image.open(f) as im:
            im = ImageOps.exif_transpose(im).convert("RGBA")
    except UnidentifiedImageError:
        raise ValueError(f"{f} is not a picture that can be read here (HEIC needs `pip install pillow-heif`): ask for it as PNG or JPG") from None
    flat = Image.new("RGB", im.size, "white")
    flat.paste(im, mask=im.getchannel("A"))
    flat.thumbnail((MAX, MAX))
    return flat


def measure(f: Path, png: Path, colours: int = 8) -> Measured:
    import numpy as np
    from PIL import Image

    im = _open(f)
    im.save(png)
    small = im.copy()
    small.thumbnail((700, 700))
    q = small.quantize(colours, method=Image.Quantize.MEDIANCUT, kmeans=2)
    pal, total = q.getpalette() or [], small.width * small.height
    found = [("#" + "".join(f"{v:02x}" for v in pal[i * 3:i * 3 + 3]), n / total) for n, i in sorted(q.getcolors(), reverse=True)]
    a = np.asarray(small, np.float64) / 255
    top = a.max(2)
    return Measured(f, png, im.size, found, float(((top - a.min(2)) / np.maximum(top, 0.01)).mean()), float(top.mean()), _shadow(a))


def sheet(found: list[Measured], out: Path, side: int = 760) -> Path:
    """All of them side by side, numbered, each over its own colours."""
    from PIL import Image, ImageDraw, ImageFont

    cols = min(4, len(found))
    w, h = 1960 // max(cols, 2), side + 60
    page = Image.new("RGB", (w * cols, h * ((len(found) - 1) // cols + 1)), "#f4f1ea")
    d, font = ImageDraw.Draw(page), ImageFont.load_default(30)
    for i, m in enumerate(found):
        x, y = i % cols * w, i // cols * h
        with Image.open(m.png) as im:
            im.thumbnail((w - 16, side - 10))
            page.paste(im, (x + (w - im.width) // 2, y + 5))
        d.text((x + 14, y + 10), str(i + 1), font=font, fill="white", stroke_width=4, stroke_fill="black")
        left = x + 8.0
        for c, share in m.colours:
            d.rectangle((left, y + side, left + (w - 16) * share, y + side + 46), fill=c)
            left += (w - 16) * share
    page.save(out)
    return out


def convert(sources: list[str], out: str | Path = "build/reference") -> tuple[list[Measured], Path]:
    files: list[Path] = []
    for s in map(Path, sources):
        if not s.exists():
            raise FileNotFoundError(f"{s} does not exist")
        files += sorted(f for f in s.iterdir() if f.suffix.lower() in KINDS) if s.is_dir() else [s]
    if not files:
        raise ValueError(f"there are no pictures in {', '.join(sources)}")
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    if any(f.resolve().parent == folder.resolve() for f in files):
        raise ValueError(f"the pictures are already in {folder}: choose another folder with -o")
    found = [measure(f, folder / f"ref{i + 1:02d}.png") for i, f in enumerate(files)]
    return found, sheet(found, folder / "sheet.png")
