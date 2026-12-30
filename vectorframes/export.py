"""A copy of a video under a size limit, for a connector or an upload that refuses larger files (lesson L008).

Two passes of H.264 at the bitrate that fits, and AAC audio. The copy is measured after it is written and says so when it is still over.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from vectorframes import tools

AUDIO_KBPS = 96
CONTAINER_MARGIN = 0.97  # the MP4 box and the audio track take a little more than their bitrates say


def duration(path: Path) -> float:
    out = subprocess.run([tools.require("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(json.loads(out)["format"]["duration"])


def video_kbps(seconds: float, max_mb: float) -> int:
    """The video bitrate, in kbit/s, that makes the whole file fit in max_mb."""
    total_kbit = max_mb * 1000 * 1000 * 8 / 1000 * CONTAINER_MARGIN
    return max(100, int(total_kbit / seconds - AUDIO_KBPS))


def make(src: Path, dst: Path, max_mb: float) -> int:
    """Writes dst from src in two passes. Returns its size in bytes."""
    ff, seconds = tools.require("ffmpeg"), duration(src)
    kbps = video_kbps(seconds, max_mb)
    with tempfile.TemporaryDirectory() as tmp:
        base = ["-v", "error", "-y", "-i", str(src), "-c:v", "libx264", "-b:v", f"{kbps}k", "-pix_fmt", "yuv420p", "-preset", "slow",
                "-passlogfile", str(Path(tmp) / "pass")]
        subprocess.run([ff, *base, "-pass", "1", "-an", "-f", "null", os.devnull], check=True)
        subprocess.run([ff, *base, "-pass", "2", "-c:a", "aac", "-b:a", f"{AUDIO_KBPS}k", "-movflags", "+faststart", str(dst)], check=True)
    return dst.stat().st_size


def run(video: str, max_mb: float, out: str | None) -> int:
    """The command: `export <slug or folder or .mp4> [--max-mb 7] [-o file]`."""
    src = Path(video)
    if not src.exists() and (Path("projects") / video).is_dir():
        src = Path("projects") / video
    if src.is_dir():
        src = src / "build" / "video.mp4"
    if not src.is_file():
        print(f"error: no video at {src}. Render it first: python -m vectorframes render <slug>", file=sys.stderr)
        return 2
    dst = Path(out) if out else src.with_name(f"{src.stem}_{max_mb:g}mb.mp4")
    dst.parent.mkdir(parents=True, exist_ok=True)
    size = make(src, dst, max_mb)
    print(f"{dst} ({size / 1e6:.2f} MB, limit {max_mb:g} MB)")
    if size > max_mb * 1e6:
        print(f"error: still {size / 1e6:.2f} MB, over the limit. Make the video shorter (render --start/--end) or choose a larger --max-mb.", file=sys.stderr)
        return 1
    return 0
