"""Scenes, compositions and the HyperFrames compiler.

`Composition` = ordered `Scene`s (each with its own elements and local time) + optional audio.
`compile_hyperframes(comp, out_dir)` writes a self-contained HyperFrames project:
  - every scene as inline SVG,
  - every animated property baked per frame (Python is the single source of truth),
  - a dependency-free runtime registered in `window.__timelines` (no GSAP, no CDN).
"""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from vectorframes.elements import ANIMATABLE, Element


@dataclass
class Scene:
    id: str
    duration: float
    background: str = "#101418"
    elements: list[Element] = field(default_factory=list)

    def add(self, *els: Element) -> Scene:
        self.elements.extend(els)
        return self

    def all_elements(self) -> list[Element]:
        out: list[Element] = []
        for e in self.elements:
            out.extend(e.iter())
        return out

    def check_ids(self) -> None:
        seen: set[str] = set()
        for e in self.all_elements():
            if e.id in seen:
                raise ValueError(f"duplicate element id {e.id!r} in scene {self.id!r}")
            seen.add(e.id)

    def svg(self, t: float, width: int, height: int, prefix: str = "") -> str:
        body = "".join(e.to_svg(t, prefix) for e in self.elements)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
            f'<rect width="{width}" height="{height}" fill="{self.background}"/>{body}</svg>'
        )


@dataclass
class Audio:
    path: str  # local file; copied into the project
    volume: float = 1.0
    start: float = 0.0


@dataclass
class Composition:
    width: int = 1080
    height: int = 1920
    fps: int = 30
    scenes: list[Scene] = field(default_factory=list)
    audio: Audio | None = None
    title: str = "VectorFrames composition"

    def add(self, *scenes: Scene) -> Composition:
        self.scenes.extend(scenes)
        return self

    @property
    def duration(self) -> float:
        return round(sum(s.duration for s in self.scenes), 4)

    def windows(self) -> list[tuple[float, float]]:
        out, c = [], 0.0
        for s in self.scenes:
            out.append((round(c, 4), round(c + s.duration, 4)))
            c += s.duration
        return out

    def scene_at(self, t: float) -> tuple[int, float]:
        for i, (a, b) in enumerate(self.windows()):
            if a <= t < b:
                return i, t - a
        return len(self.scenes) - 1, self.scenes[-1].duration if self.scenes else 0.0

    def frame_svg(self, t: float) -> str:
        """Full-frame SVG at global time t (used by previews and parity checks)."""
        i, lt = self.scene_at(t)
        return self.scenes[i].svg(lt, self.width, self.height)


def _bake(scene: Scene, fps: int) -> dict[str, list[list[float]]]:
    n = max(1, round(scene.duration * fps))
    out: dict[str, list[list[float]]] = {}
    for e in scene.all_elements():
        if not e.animated_props():
            continue
        out[e.id] = [[round(e.prop(p, f / fps), 3) for p in ANIMATABLE] for f in range(n + 1)]
    return out


_RUNTIME = r"""
(function () {
  const C = window.__VF;
  const P = (n) => (Math.abs(n) < 1e-9 ? 0 : n);
  function apply(si, lt) {
    const sc = C.scenes[si];
    const f = Math.max(0, Math.min(sc.frames, Math.round(lt * C.fps)));
    for (const id in sc.bake) {
      const el = document.getElementById("s" + si + "_" + id);
      if (!el) continue;
      const v = sc.bake[id][f];
      el.setAttribute("transform", "translate(" + P(v[0]) + " " + P(v[1]) + ") rotate(" + P(v[2]) + ") scale(" + P(v[3]) + " " + P(v[4]) + ")");
      const op = Math.max(0, Math.min(1, v[5]));
      if (op >= 0.999999) el.removeAttribute("opacity"); else el.setAttribute("opacity", String(op));
    }
  }
  function seekTo(t) {
    const g = Math.max(0, Math.min(C.duration, Number(t) || 0));
    let idx = C.scenes.length - 1;
    for (let i = 0; i < C.scenes.length; i++) { if (g >= C.scenes[i].start && g < C.scenes[i].end) { idx = i; break; } }
    for (let i = 0; i < C.scenes.length; i++) {
      const w = document.getElementById("scene_" + i);
      if (w) w.style.display = i === idx ? "block" : "none";
    }
    apply(idx, g - C.scenes[idx].start);
  }
  let cur = 0;
  const tl = {
    seek(t) { cur = Math.max(0, Math.min(C.duration, Number(t) || 0)); seekTo(cur); return tl; },
    totalTime(t) { return t === undefined ? cur : tl.seek(t); },
    time(t) { return t === undefined ? cur : tl.seek(t); },
    progress(p) { return p === undefined ? cur / C.duration : tl.seek(p * C.duration); },
    totalProgress(p) { return tl.progress(p); },
    duration() { return C.duration; },
    totalDuration() { return C.duration; },
    pause(t) { if (t !== undefined) tl.seek(t); return tl; },
    play() { return tl; },
    paused() { return true; },
    isActive() { return false; },
    timeScale() { return 1; },
    getChildren() { return []; },
    eventCallback() { return tl; },
    invalidate() { return tl; },
    kill() { return tl; },
  };
  window.__timelines = window.__timelines || {};
  window.__timelines[C.id] = tl;
  window.vfSeek = seekTo;
  seekTo(0);
})();
"""


def compile_hyperframes(comp: Composition, out_dir: str | Path, *, composition_id: str = "main") -> Path:
    """Write `out_dir/index.html` (+ copied audio) as a HyperFrames project. Returns the html path."""
    if not comp.scenes:
        raise ValueError("composition has no scenes")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    w, h = comp.width, comp.height
    data = {"id": composition_id, "fps": comp.fps, "duration": comp.duration, "scenes": []}
    divs = []
    for i, (sc, (a, b)) in enumerate(zip(comp.scenes, comp.windows(), strict=True)):
        sc.check_ids()
        data["scenes"].append({"start": a, "end": b, "frames": max(1, round(sc.duration * comp.fps)), "bake": _bake(sc, comp.fps)})
        divs.append(f'    <div class="vf-scene" id="scene_{i}" style="display:{"block" if i == 0 else "none"}">{sc.svg(0.0, w, h, prefix=f"s{i}_")}</div>')
    audio_tag = ""
    if comp.audio is not None:
        src = Path(comp.audio.path)
        if not src.is_file():
            raise FileNotFoundError(src)
        (out / "audio").mkdir(exist_ok=True)
        shutil.copyfile(src, out / "audio" / src.name)
        audio_tag = (
            f'    <audio id="vf_audio" src="audio/{src.name}" data-start="{comp.audio.start}" '
            f'data-duration="{comp.duration}" data-track-index="2" data-volume="{comp.audio.volume}"></audio>\n'
        )
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>{comp.title}</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html, body {{ width: {w}px; height: {h}px; overflow: hidden; background: #000; }}
    #root {{ position: relative; width: {w}px; height: {h}px; overflow: hidden; }}
    .vf-scene {{ position: absolute; inset: 0; }}
    .vf-scene svg {{ display: block; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="{composition_id}" data-start="0" data-duration="{comp.duration}" data-width="{w}" data-height="{h}">
{chr(10).join(divs)}
{audio_tag}  </div>
  <script>window.__VF = {json.dumps(data, separators=(",", ":"))};</script>
  <script>{_RUNTIME}</script>
</body>
</html>
"""
    path = out / "index.html"
    path.write_text(html, encoding="utf-8")
    return path
