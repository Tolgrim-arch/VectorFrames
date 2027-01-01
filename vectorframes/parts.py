"""Render a film scene by scene: `python -m vectorframes render film.py --parts`.

One page with a whole film of filters, blends and an open shutter can take more memory than the machine has (26 s of `examples/lyrics.py` asked for 12 GB and died). Each scene is a page of its own here, it is
painted again only if something in it has changed, and the pieces are joined without encoding twice. `--scenes cafe,junta` paints only those: the quick way to look at a correction in movement.
"""

from __future__ import annotations

import copy
import hashlib
import shutil
import subprocess
from collections.abc import Callable, Sequence
from dataclasses import replace
from pathlib import Path

from vectorframes.composition import Composition, compile_hyperframes
from vectorframes.shaders import retimed
from vectorframes.tools import require


def part(comp: Composition, i: int) -> Composition:
    """Scene i as a film, with what goes over it at that moment and without sound."""
    sc, (a, b) = comp.scenes[i], comp.windows()[i]
    f0 = round(a * comp.fps)
    frames = max(1, round(b * comp.fps) - f0)
    over = [retimed(e, lambda t, s=f0 / comp.fps: t + s, "") for e in comp.overlays]
    alone = copy.copy(sc)
    alone.duration = frames / comp.fps
    return replace(comp, scenes=[alone], overlays=over, audio=None)


def _key(folder: Path, *more: str) -> str:
    h = hashlib.sha256("|".join(more).encode())
    for f in sorted([folder / "index.html", *folder.glob("js/*.js")]):
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


def render(comp: Composition, out: str | Path, paint: Callable[[Path], int], *, quality: str = "standard", scenes: Sequence[str] = (), say: Callable[[str], None] = print) -> Path:
    """out: folder of the work; the film is out/video.mp4. paint(folder) makes folder/video.mp4 from folder/index.html and returns 0."""
    out = Path(out)
    known = [s.id for s in comp.scenes]
    if missing := [s for s in scenes if s not in known]:
        raise ValueError(f"there is no scene {', '.join(missing)}; they are {', '.join(known)}")
    store = out / "parts"
    store.mkdir(parents=True, exist_ok=True)
    made, wanted = [], [i for i, s in enumerate(known) if not scenes or s in scenes]
    for n, i in enumerate(wanted, 1):
        work = out / f"part_{i:02d}"
        shutil.rmtree(work, ignore_errors=True)
        compile_hyperframes(part(comp, i), work)
        film = store / f"{i:02d}_{_key(work, quality)}.mp4"
        if film.is_file():
            say(f"{n}/{len(wanted)} {known[i]}: as it was")
        else:
            if code := paint(work):
                raise RuntimeError(f"the scene {known[i]!r} could not be painted (exit code {code}); what is done is kept in {store}")
            for old in store.glob(f"{i:02d}_*.mp4"):
                old.unlink()
            (work / "video.mp4").replace(film)
            say(f"{n}/{len(wanted)} {known[i]}: painted")
        shutil.rmtree(work, ignore_errors=True)
        made.append(film)
    listed = store / "list.txt"
    listed.write_text("".join(f"file '{f.name}'\n" for f in made), encoding="utf-8")
    video, args = out / "video.mp4", ["-f", "concat", "-safe", "0", "-i", str(listed)]
    if comp.audio is not None:
        start, end = comp.windows()[wanted[0]][0], comp.windows()[wanted[-1]][1]
        if wanted != list(range(wanted[0], wanted[-1] + 1)):
            say("note: the scenes are not one after another, so this film has no sound")
        else:
            ms = max(0, round((comp.audio.start - start) * 1000))
            args += ["-ss", f"{max(0.0, start - comp.audio.start):.4f}", "-i", str(comp.audio.path), "-map", "0:v", "-map", "1:a", "-af", f"volume={comp.audio.volume},adelay={ms}:all=1,apad", "-t", f"{end - start:.4f}", "-c:a", "aac", "-b:a", "192k"]
    subprocess.run([require("ffmpeg"), "-v", "error", "-y", *args, "-c:v", "copy", "-movflags", "+faststart", str(video)], check=True)
    return video


__all__ = ["part", "render"]
