"""Python previews: PNG frames, contact sheets and MP4 (optional extras: resvg_py, Pillow, ffmpeg)."""

from __future__ import annotations

import io
import math
import re
import subprocess
from dataclasses import replace
from functools import cache
from itertools import pairwise
from pathlib import Path

from vectorframes.composition import Composition
from vectorframes.crop import present, visible
from vectorframes.fastfilter import flatten
from vectorframes.tools import require


def _need(mod: str):
    try:
        return __import__(mod)
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(f"preview needs the optional package {mod!r}: see `python -m vectorframes doctor`") from exc


def frame_png(comp: Composition, t: float, *, scale: float = 1.0) -> bytes:
    seen = comp.exposures(t)
    if len(seen) == 1:
        return svg_png(comp.frame_svg(t), scale)
    from PIL import Image

    whole, comp = comp, replace(comp, overlays=[])                              # the trail of the camera; the captions are written over it, sharp
    out = Image.open(io.BytesIO(svg_png(comp.frame_svg(seen[0]), scale))).convert("RGB")
    for k, at in enumerate(seen[1:], 2):
        out = Image.blend(out, Image.open(io.BytesIO(svg_png(comp.frame_svg(at), scale))).convert("RGB"), 1 / k)
    if whole.overlays:
        body = "".join(e.to_svg(t) for e in whole.overlays)
        top = f'<svg xmlns="http://www.w3.org/2000/svg" width="{comp.width}" height="{comp.height}" viewBox="0 0 {comp.width} {comp.height}">{body}</svg>'
        over = Image.open(io.BytesIO(svg_png(top, scale))).convert("RGBA")
        out.paste(over, (0, 0), over)
    page = io.BytesIO()
    out.save(page, "PNG")
    return page.getvalue()


@cache
def _squares() -> bool:
    """resvg_py 0.5 applied the scale of a displacement twice (4 moved like 16) and 0.6 does it right: the one installed is asked, not its number."""
    from PIL import Image

    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="40" height="4"><filter id="f" x="0" y="0" width="40" height="4" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB"><feFlood flood-color="#ff8080" result="m"/>'
           '<feDisplacementMap in="SourceGraphic" in2="m" scale="8" xChannelSelector="R" yChannelSelector="G"/></filter><g filter="url(#f)"><rect x="30" width="10" height="4"/></g></svg>')
    with Image.open(io.BytesIO(bytes(_need("resvg_py").svg_to_bytes(svg_string=svg)))) as im:
        return im.convert("RGBA").getpixel((4, 2))[3] > 127                   # 8 moves the edge from 30 to 26; squared, to the far left


def displaced(svg: str) -> str:
    """The drawing for the resvg of this machine: browsers displace right, so only this copy is corrected, and only when it is needed."""
    return re.sub(r'(<feDisplacementMap [^>]*scale=")([\d.]+)', lambda m: f"{m[1]}{math.sqrt(float(m[2])):.4f}", svg) if _squares() else svg


def svg_png(svg: str, zoom: float = 1.0) -> bytes:
    """Each clip costs a pass over the whole canvas, so a picture with many `solid` is much faster at a small zoom."""
    svg = flatten(visible(present(svg)), zoom)                                           # resvg is slow with filters, and also computes what falls outside the picture
    svg = displaced(svg)
    return bytes(_need("resvg_py").svg_to_bytes(svg_string=svg, zoom=zoom))


def _painted(comp: Composition, times: list[float], scale: float) -> list[bytes]:
    """The frames of these seconds, on every core."""
    import os
    from multiprocessing import get_all_start_methods, get_context

    key = id(comp)
    _JOBS[key] = comp
    jobs = [(key, t, scale) for t in times]
    try:
        if "fork" in get_all_start_methods() and len(jobs) > 3:
            with get_context("fork").Pool(min(len(jobs), os.cpu_count() or 1)) as pool:
                return pool.map(_frame, jobs, chunksize=1)
        return [_frame(j) for j in jobs]
    finally:
        del _JOBS[key]


def contact_sheet(comp: Composition, out: str | Path, *, count: int = 8, width: int = 240, columns: int = 8, start: float | None = None, end: float | None = None, at: list[float] | None = None, real: bool = False) -> Path:
    """Frames at the seconds `at`, or sampled at the middle of `count` equal slices of the video (or of start-end), in rows of `columns`: one long row reaches an agent shrunk until nothing can be seen.
    real: painted by a browser, as in the video, several at once."""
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
    if real:
        from vectorframes.placeview import shots

        painted = shots(comp, times)
    else:
        painted = _painted(comp, times, width / comp.width)
    sheet = Image.new("RGB", (columns * (width + 8) + 8, -(-count // columns) * (h + 36)), "#111111")
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(times):
        im = Image.open(io.BytesIO(painted[i])).convert("RGB").resize((width, h))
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


def _frame(job: tuple[int, float, float]) -> bytes:

    i, t, zoom = job
    return frame_png(_JOBS[i], t, scale=zoom)


_JOBS: dict[int, Composition] = {}


def render_gif(comp: Composition, out: str | Path, *, width: int = 540, fps: float = 100 / 6, colors: int = 160, start: float = 0.0, end: float | None = None, cover: float | None = None) -> tuple[Path, float]:
    """An animated GIF that repeats, and how much it jumps when it begins again: the last step against an ordinary one (about 1 is a perfect loop).
    cover: the second with which the file begins, seen while it loads or where animations are off; the loop is the same.
    What repeats itself is written once: three seconds of a dance of one second are a file of one."""
    _need("PIL")
    from PIL import Image, ImageChops, ImageStat

    ffmpeg = require("ffmpeg")
    delay = max(2, round(100 / fps))                                           # a GIF counts hundredths of a second
    end = min(comp.duration, end or comp.duration)
    if not 0 <= start < end:
        raise ValueError(f"there is nothing between {start:g} and {end:g} s: the picture lasts {comp.duration:g} s")
    if cover is not None and not start <= cover < end:
        raise ValueError(f"the cover, {cover:g} s, is not between {start:g} and {end:g} s")
    n, h = max(1, round((end - start) * 100 / delay)), round(width * comp.height / comp.width)
    pngs = _painted(comp, [min(comp.duration - 1e-6, start + i * delay / 100) for i in range(n)], width / comp.width)
    frames = [Image.open(io.BytesIO(p)).convert("RGB").resize((width, h)) for p in pngs]
    far = lambda a, b: sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3
    repeats = lambda p: n % p == 0 and all(far(frames[i], frames[i + p]) < 0.02 for i in range(n - p))
    once = next((p for p in range(max(2, 20 // delay), n // 2 + 1) if repeats(p)), n)
    if once < n and any(far(frames[0], f) > 0.02 for f in frames[1:once]):     # a still picture keeps its duration
        frames, n = frames[:once], once
        cover = None if cover is None else start + (cover - start) % (once * delay / 100)
    steps = sorted(far(a, b) for a, b in pairwise(frames)) or [0.0]
    jump = far(frames[-1], frames[0]) / max(0.05, steps[len(steps) * 9 // 10])
    first = min(n - 1, round((cover - start) * 100 / delay)) if cover is not None else 0
    frames = frames[first:] + frames[:first]
    look = f"split[a][b];[a]palettegen=max_colors={colors}:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle"
    done = subprocess.run([ffmpeg, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{h}", "-framerate", f"100/{delay}", "-i", "-", "-filter_complex", look, "-loop", "0", str(out)], input=b"".join(f.tobytes() for f in frames), check=False)
    if done.returncode:
        raise RuntimeError("ffmpeg failed")
    return Path(out), jump


def _alone(comp: Composition, wanted: str, t: float) -> Composition:
    """The same frame with one element only, in its place."""
    from dataclasses import replace

    from vectorframes.composition import Scene
    from vectorframes.elements import Element, Group

    def path_to(e: Element) -> Element | None:
        if e.id == wanted:
            return e
        for c in e.children if isinstance(e, Group) else ():
            if found := path_to(c):
                return replace(e, children=[found])
        return None

    i = comp.scene_at(t)[0]
    for e in comp.scenes[i].elements:
        if found := path_to(e):
            return type(comp)(comp.width, comp.height, comp.fps, [Scene("alone", comp.scenes[i].duration, background="none", elements=[found])])
    raise ValueError(f"no element {wanted!r} at {t:g} s; the first level has: {', '.join(e.id for e in comp.scenes[i].elements)}")


def study(comp: Composition, out: str | Path, *, at: float = 0.0, of: list[str] | None = None, frames: int = 0) -> Path:
    """One sheet to judge a drawing: large; in grey (does the subject separate by value?); blurred (is the focus clear?); at 120 px (is it read?);
    the silhouette of each element in `of` (is it recognised without colour?); and `frames` moments if it moves."""
    from PIL import Image, ImageDraw, ImageFilter

    from vectorframes.svgfile import svg_text

    k = min(1000 / comp.height, 1000 / comp.width)
    shot = lambda c, t, zoom, clear=False: Image.open(io.BytesIO(svg_png(svg_text(c, t, transparent=clear), zoom))).convert("RGBA")
    big = shot(comp, at, min(1.0, k)).convert("RGB")
    size = lambda f: (max(1, round(comp.width * k * f)), max(1, round(comp.height * k * f)))
    small = size(0.48)
    cells = [("grey", big.convert("L").convert("RGB").resize(small)), ("squint", big.filter(ImageFilter.GaussianBlur(big.height / 60)).resize(small))]
    tiny = Image.new("RGB", small, "#d0d0d0")
    th = big.resize((120, max(1, round(120 * big.height / big.width))), Image.Resampling.LANCZOS)
    tiny.paste(th, ((small[0] - th.width) // 2, max(0, (small[1] - th.height) // 2)))
    cells.append(("phone thumbnail", tiny))
    for name in of or []:
        mask = shot(_alone(comp, name, at), comp.scene_at(at)[1], 1.0, True).getchannel("A").point(lambda v: 255 if v > 140 else 0)
        box = mask.getbbox()
        if not box:
            raise ValueError(f"{name!r} is not visible at {at:g} s")
        cut = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), "#ffffff")
        cut.paste((20, 20, 20), mask=mask.crop(box))
        cut.thumbnail((small[0] - 30, small[1] - 60))
        cell = Image.new("RGB", small, "#ffffff")
        cell.paste(cut, ((small[0] - cut.width) // 2, 40 + (small[1] - 50 - cut.height) // 2))
        cells.append((f"silhouette of {name}", cell))
    cells += [(f"{t:.2f} s", shot(comp, t, 0.48 * k).convert("RGB").resize(small)) for t in (comp.duration * (i + 0.5) / frames for i in range(frames))]
    main, gap = size(1), 14
    cols = -(-len(cells) // 2)
    sheet = Image.new("RGB", (main[0] + gap * 2 + cols * (small[0] + gap), max(main[1], 2 * small[1] + gap) + 2 * gap), "#3a3d42")
    sheet.paste(big.resize(main, Image.Resampling.LANCZOS), (gap, gap))
    pen = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(cells):
        x, y = main[0] + 2 * gap + (i // 2) * (small[0] + gap), gap + (i % 2) * (small[1] + gap)
        sheet.paste(im, (x, y))
        pen.rectangle((x, y, x + 10 + 7 * len(label), y + 20), fill="#000000")
        pen.text((x + 5, y + 4), label, fill="#ffffff")
    sheet.save(out)
    return Path(out)
