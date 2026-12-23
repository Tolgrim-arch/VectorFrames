"""The dithered pixel look over anything that already exists: an MP4, a photograph, a render of VectorFrames.

    python -m vectorframes dither build/video.mp4 [-o out.mp4] [--colors 32] [--pixel 4]
    python -m vectorframes render <slug> --dither        # the same, at the end of a render

The picture goes down to big pixels, its whole length shares ONE palette (so nothing flickers when a scene changes) and the tones that the palette lacks
are woven with two neighbours in a Bayer pattern. The sound is copied as it is. A picture that is drawn for pixels from the start is sharper: `vectorframes.pulse`.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

IMAGES = {".png", ".jpg", ".jpeg", ".webp"}


def _table(palette, mix: float):
    """For every colour of 6 bits per channel: its two nearest in the palette and how much of the second it carries."""
    import numpy as np

    k = np.arange(64, dtype=np.float32) * 255 / 63
    all_ = np.stack(np.meshgrid(k, k, k, indexing="ij"), -1).reshape(-1, 1, 3)
    first, second, share = (np.empty(len(all_), t) for t in (np.uint8, np.uint8, np.float32))
    weight = np.array([0.55, 0.77, 0.33], np.float32)
    for i in range(0, len(all_), 8192):
        d = np.sqrt((((all_[i:i + 8192] - palette[None]) * weight) ** 2).sum(2))
        order = np.argsort(d, 1)[:, :2] if len(palette) > 1 else np.zeros((len(d), 2), int)
        a, b = (np.take_along_axis(d, order[:, j:j + 1], 1)[:, 0] for j in (0, 1))
        first[i:i + 8192], second[i:i + 8192], share[i:i + 8192] = order[:, 0], order[:, 1], a / (a + b + 1e-6)
    return first, second, np.clip((share - 0.5) / max(mix, 1e-3) + 0.5, 0, 0.5)


class Ditherer:
    """One palette for everything it converts. palette: colours of your own; without them they are chosen from `samples` (RGB arrays)."""

    def __init__(self, samples: list | None = None, *, colors: int = 32, palette: list[str] | None = None, pixel: int = 4, mix: float = 0.7, punch: float = 1.12, shade: float = 0.45) -> None:
        import numpy as np

        from vectorframes.pulse.canvas import palette_of, rgb

        if not 2 <= colors <= 256 or not 1 <= pixel <= 12:
            raise ValueError(f"--colors {colors} has to be between 2 and 256, and --pixel {pixel} between 1 and 12")
        self.pixel, self.punch, self.shade = pixel, punch, shade
        if palette:
            self.palette = np.array([rgb(c) for c in palette], np.float32)
        else:
            self.palette = palette_of(np.concatenate([self._small(s).reshape(-1, 3) for s in samples or []]), colors)
        self.table = _table(self.palette, mix)

    def _small(self, a):
        """To big pixels, with a little more colour and contrast: averaging greys what was fine detail."""
        import numpy as np
        from PIL import Image

        h, w = a.shape[:2]
        b = np.asarray(Image.fromarray(a).resize((max(1, round(w / self.pixel)), max(1, round(h / self.pixel))), Image.Resampling.BOX), np.float32)
        grey = b.mean(2, keepdims=True)
        b = np.clip((grey + (b - grey) * self.punch - 128) * (1 + (self.punch - 1) / 2) + 128, 0, 255)
        if self.shade:                                                         # a light from above: flat drawings have no tones to weave until something gives them some
            y, x = np.mgrid[0:b.shape[0], 0:b.shape[1]].astype(np.float32)
            far = np.hypot((x / b.shape[1] - 0.5) * 1.1, (y / b.shape[0] - 0.35) * 1.1)
            dark = (self.shade * np.clip(far - 0.18, 0, 1))[..., None]
            b = b * (1 - dark) + b * np.array([0.55, 0.45, 0.85], np.float32) * dark * 0.5
        return b

    def __call__(self, a):
        """RGB array (h, w, 3) of bytes to its dithered version, one value per big pixel."""
        import numpy as np

        from vectorframes.pulse.canvas import bayer

        b = self._small(a)
        q = np.rint(b * 63 / 255).astype(np.int32)
        i = q[..., 0] * 4096 + q[..., 1] * 64 + q[..., 2]
        first, second, share = (t[i] for t in self.table)
        return self.palette[np.where(share > bayer(b.shape[1], b.shape[0]) * 0.98 + 0.01, second, first)].astype(np.uint8)


def image(src: str | Path, out: str | Path, **options) -> Path:
    import numpy as np
    from PIL import Image

    a = np.asarray(Image.open(src).convert("RGB"))
    d = Ditherer([a], **options)
    im = Image.fromarray(d(a))
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.resize((im.width * d.pixel, im.height * d.pixel), Image.Resampling.NEAREST).save(out)
    return out


def video(src: str | Path, out: str | Path, *, crf: int = 15, **options) -> Path:
    import json

    import numpy as np

    from vectorframes.tools import require

    src, out = Path(src), Path(out)
    ffmpeg = require("ffmpeg")
    said = subprocess.run([require("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(src)],
                          capture_output=True, text=True, check=True).stdout
    info = json.loads(said)
    if not info.get("streams"):
        raise RuntimeError(f"{src} has no picture")
    s, seconds = info["streams"][0], float(info["format"]["duration"])
    w, h, fps = s["width"], s["height"], s["r_frame_rate"]

    def frames(*args: str):
        p = subprocess.Popen([ffmpeg, "-v", "error", *args, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        while len(raw := p.stdout.read(w * h * 3)) == w * h * 3:
            yield np.frombuffer(raw, np.uint8).reshape(h, w, 3)
        if p.wait():
            raise RuntimeError(f"ffmpeg could not read {src} (its message is above)")

    samples = list(frames("-i", str(src), "-vf", f"fps={min(24, max(2, 16 / max(seconds, 0.1)))}", "-frames:v", "16"))
    d = Ditherer(samples, **options)
    sh, sw = d(samples[0]).shape[:2]
    out.parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.Popen([ffmpeg, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{sw}x{sh}", "-r", fps, "-i", "-", "-i", str(src), "-map", "0:v", "-map", "1:a?",
                          "-vf", f"scale={w}:{h}:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-tune", "animation",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "copy", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    try:
        for f in frames("-i", str(src)):
            p.stdin.write(d(f).tobytes())
    except BrokenPipeError:
        pass
    finally:
        p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg could not write the video (its message is above)")
    return out


def convert(src: str | Path, out: str | Path | None = None, **options) -> Path:
    """An image or a video, by its extension. Default: next to it, with `_dither` in its name."""
    src = Path(src)
    if not src.is_file():
        raise FileNotFoundError(f"{src} not found: pass an MP4 or an image")
    out = Path(out) if out else src.with_name(f"{src.stem}_dither{src.suffix if src.suffix.lower() not in ('.jpg', '.jpeg', '.webp') else '.png'}")
    if out.resolve() == src.resolve():
        raise ValueError("the output is the same file as the input: give another name with -o")
    return image(src, out, **options) if src.suffix.lower() in IMAGES else video(src, out, **options)


__all__ = ["Ditherer", "convert", "image", "video"]
