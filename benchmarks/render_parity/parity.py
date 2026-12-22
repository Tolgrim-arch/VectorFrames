"""Python preview vs HyperFrames MP4: mean absolute error per sampled frame (0..1 scale).

Usage: python benchmarks/render_parity/parity.py <video.py> <rendered.mp4> [n_samples]
"""

import io
import runpy
import subprocess
import sys

from PIL import Image, ImageChops, ImageStat

from vectorframes.preview import frame_png
from vectorframes.tools import require

comp = runpy.run_path(sys.argv[1])["composition"]
mp4, n = sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8
errs = []
for k in range(n):
    f = int(comp.duration * comp.fps * (k + 0.5) / n)  # compare the exact same frame index
    t = f / comp.fps
    raw = subprocess.run([require("ffmpeg"), "-v", "error", "-i", mp4, "-vf", f"select=eq(n\\,{f})", "-frames:v", "1", "-s", "270x480",
                          "-f", "image2", "-c:v", "png", "-"], capture_output=True, check=True).stdout
    hf = Image.open(io.BytesIO(raw)).convert("RGB")
    py = Image.open(io.BytesIO(frame_png(comp, t, scale=0.25))).convert("RGB").resize(hf.size)
    m = sum(ImageStat.Stat(ImageChops.difference(hf, py)).mean) / 3 / 255
    errs.append(m)
    print(f"t={t:6.2f}s MAE={m:.4f}")
print(f"frames={n} mean MAE={sum(errs) / n:.4f} max={max(errs):.4f}")
