"""Python previews: PNG frames, contact sheets and MP4 (optional extras: resvg_py, Pillow, ffmpeg)."""

from __future__ import annotations

import io
import subprocess
from pathlib import Path

from vectorframes.composition import Composition
from vectorframes.tools import require


def _need(mod: str):
    try:
        return __import__(mod)
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(f"preview needs the optional package {mod!r}: see `python -m vectorframes doctor`") from exc


def frame_png(comp: Composition, t: float, *, scale: float = 1.0) -> bytes:
    resvg = _need("resvg_py")
    return bytes(resvg.svg_to_bytes(svg_string=comp.frame_svg(t), zoom=scale))


def contact_sheet(comp: Composition, out: str | Path, *, count: int = 8, width: int = 240, columns: int = 8, start: float | None = None, end: float | None = None, at: list[float] | None = None) -> Path:
    """Frames at the seconds `at`, or sampled at the middle of `count` equal slices of the video (or of start-end), in rows of `columns`: one long row reaches an agent shrunk until nothing can be seen."""
    _need("PIL")
    from PIL import Image, ImageDraw

    h = round(width * comp.height / comp.width)
    if count < 1:
        raise ValueError("--count must be at least 1")
    a, b = start or 0.0, min(comp.duration, end or comp.duration)
    times = at or [a + (b - a) * (i + 0.5) / count for i in range(count)]
    if beyond := [t for t in times if not 0 <= t <= comp.duration]:
        raise ValueError(f"{beyond[0]:g} s is outside the video, which lasts {comp.duration:.2f} s")
    count = len(times)
    columns = max(1, min(columns, count, 1984 // (width + 8)))
    sheet = Image.new("RGB", (columns * (width + 8) + 8, -(-count // columns) * (h + 36)), "#111111")
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(times):
        im = Image.open(io.BytesIO(frame_png(comp, t, scale=width / comp.width))).convert("RGB").resize((width, h))
        x, y = 8 + i % columns * (width + 8), i // columns * (h + 36)
        sheet.paste(im, (x, y + 28))
        d.text((x + 2, y + 8), f"t={t:.2f}s", fill="#dddddd")
    p = Path(out)
    sheet.save(p)
    return p


def render_mp4(comp: Composition, out: str | Path, *, scale: float = 0.5) -> Path:
    """Python-side reference render (for parity checks against HyperFrames)."""
    ffmpeg = require("ffmpeg")
    w, h = round(comp.width * scale) // 2 * 2, round(comp.height * scale) // 2 * 2
    proc = subprocess.Popen(
        [ffmpeg, "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(comp.fps), "-i", "-", "-s", f"{w}x{h}", "-pix_fmt", "yuv420p", str(out)],
        stdin=subprocess.PIPE,
    )
    n = round(comp.duration * comp.fps)
    assert proc.stdin is not None
    for f in range(n):
        proc.stdin.write(frame_png(comp, f / comp.fps, scale=scale))
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    return Path(out)
