"""Scenes, compositions and the HyperFrames compiler.

`Composition` = ordered `Scene`s (each with its own elements and local time) + optional audio.
`compile_hyperframes(comp, out_dir)` writes a self-contained HyperFrames project:
  - every scene as inline SVG,
  - every animated property baked per frame (Python is the single source of truth),
  - a dependency-free runtime registered in `window.__timelines` (no GSAP, no CDN).
"""

from __future__ import annotations

import json
import math
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from vectorframes.animation import Anim
from vectorframes.colour import Colours
from vectorframes.elements import ANIMATABLE, PAGE, Element, Page, drawn
from vectorframes.elements import Path as VectorPath
from vectorframes.pathmath import matched


@dataclass
class Scene:
    id: str
    duration: float
    background: str = "#101418"
    elements: list[Element] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.elements = drawn(self.elements, self.duration)
        self._meet()

    def add(self, *els: Element) -> Scene:
        self.elements.extend(drawn(els, self.duration))
        self._meet()
        return self

    def _meet(self) -> None:
        """What somebody says finds its place among everything that the scene has."""
        from vectorframes.speech import gather

        gather(self.elements)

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
    overlays: list[Element] = field(default_factory=list)  # global-time layer above every scene (captions, logos)
    shutter: float = 0.0  # motion blur of a real camera on everything that moves fast: 0 none, 0.5 natural, 0.9 marked. Captions (overlays) stay sharp
    placeholders: list[str] = field(default_factory=list)  # scenes nobody has drawn yet (set by Storyboard.build)

    def overlay(self, *els: Element) -> Composition:
        self.overlays.extend(els)
        return self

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
        svg = self.scenes[i].svg(lt, self.width, self.height)
        if self.overlays:
            svg = svg[: -len("</svg>")] + "".join(e.to_svg(t) for e in self.overlays) + "</svg>"
        return svg

    def exposures(self, t: float) -> list[float]:
        """The instants that the open shutter sees around t: [t] when nothing moves fast."""
        if not self.shutter:
            return [t]
        i, lt = self.scene_at(t)
        a, sc = t - lt, self.scenes[i]
        n = exposures(px_per_frame(sc, lt, self.fps) * self.shutter)
        return [a + max(0.0, min(sc.duration - 1e-4, lt + (k / (n - 1) - 0.5) * self.shutter / self.fps)) for k in range(n)] if n > 1 else [t]

    def overlay_scene(self) -> Scene:
        return Scene("overlay", self.duration, background="none", elements=list(self.overlays))


def exposures(px: float) -> int:
    """How many pictures are summed for a trail of so many pixels. Few on purpose: the steps of the trail are seen, as in After Effects, and each one costs a whole painting."""
    return 1 if px < 5 else min(12, 3 + int(px / 16))


def _speed(rows: list[list[Any]], f: int, reach: float) -> float:
    a, b = rows[max(0, f - 1)], rows[min(len(rows) - 1, f + 1)]
    if max(a[5], b[5], rows[f][5]) < 0.05:
        return 0.0
    turn = math.radians(abs(b[2] - a[2])) * reach * max(abs(rows[f][3]), abs(rows[f][4]))
    return (math.hypot(b[0] - a[0], b[1] - a[1]) + turn + max(abs(b[3] - a[3]), abs(b[4] - a[4])) * reach) / 2


def px_per_frame(scene: Scene, t: float, fps: int = 30) -> float:
    """Speed of the fastest element at t, in px per frame, in the coordinates of its own group."""
    return max((_speed([[e.prop(p, max(0.0, t + k / fps)) for p in ANIMATABLE] for k in (-1, 0, 1)], 1, _reach(e)) for e in scene.all_elements() if e.animated_props()), default=0.0)


def _reach(e: Element) -> float:
    """Distance from its pivot to its furthest corner: what a turn or a growth moves."""
    if (r := getattr(e, "_far", None)) is None:
        try:
            b = e._local_box()
        except (ValueError, TypeError, RuntimeError):
            b = None
        r = e._far = min(1100.0, max(math.hypot(b[0], b[1]), math.hypot(b[2], b[3]))) if b else 0.0
    return r


def _runs(turns: list[int]) -> list[int] | int:
    """Which value shows on each frame, without repeating it: hundreds of things that lie still cost nothing."""
    if turns == list(range(len(turns))):
        return 0
    return [v for f, i in enumerate(turns) if not f or i != turns[f - 1] for v in (f, i)]


def _bake(scene: Scene, fps: int, start: float = 0.0) -> dict[str, dict]:
    """Per animated element: {"o": first stored frame, "v": [[x, y, rot, sx, sy, op], ...]}.

    A path whose `draw` is animated adds a seventh value and its length ("l"); one that morphs adds the mix and both outlines ("m"); one that bends (`Outline`) adds which of its outlines ("d").
    Colours that change come next; "c" says which attribute each one is and in which column. A finish that boils ends with its seed ("s"); "h" marks a finish between the element and its shape.

    Attributes from `Element.vary` go apart in "q": node suffix and attribute ("k"), the different values of each one ("s") and which one shows ("v"): 0 if there is a new one on each frame, else [frame, value, frame, value...] with the frames where it changes.

    Leading/trailing runs of identical frames are trimmed (the runtime clamps), which keeps long
    compositions with many short-lived elements (word captions) small.

    Samples sit on the GLOBAL frame grid (scene starts are word times, not frame multiples):
    stored frame k is global frame round(start * fps) + k, so preview and render show the same instant.
    """
    f0 = round(start * fps)
    n = max(1, round((start + scene.duration) * fps) - f0)
    out: dict[str, dict] = {}
    for e in scene.all_elements():
        draws = isinstance(e, VectorPath) and isinstance(e.draw, Anim)
        morphs = isinstance(e, VectorPath) and e.morphs()
        bends = isinstance(e, VectorPath) and e.bends()
        tints = [k for k in ("fill", "stroke") if isinstance(getattr(e, k), Colours)]
        boils = e.finish is not None and e.finish.boils
        varies = e.vary(f0 / fps - start)
        if not e.animated_props() and not draws and not morphs and not bends and not tints and not boils and not varies:
            continue
        v = [[round(e.prop(p, (f0 + f) / fps - start), 3) for p in ANIMATABLE] for f in range(n + 1)]
        if draws:
            for f, row in enumerate(v):
                row.append(round(max(0.0, min(1.0, e.prop("draw", (f0 + f) / fps - start))), 4))
        extra = {}
        if morphs:  # last value: how far; the two outlines are stored once and mixed by the runtime
            for f, row in enumerate(v):
                row.append(round(max(0.0, min(1.0, e.prop("morph", (f0 + f) / fps - start))), 4))
            pa, pb, closed = matched(e.d, e.to)
            extra = {"m": {"d": [e.d, e.to], "a": pa, "b": pb, "z": closed}}
        if bends:  # last value: which of the different outlines
            shapes: dict[str, int] = {}
            for f, row in enumerate(v):
                row.append(shapes.setdefault(e.d_at((f0 + f) / fps - start), len(shapes)))
            extra = {"d": list(shapes)}
        if tints:
            extra["c"] = {k: len(v[0]) + i for i, k in enumerate(tints)}
            for f, row in enumerate(v):
                row.extend(getattr(e, k).at((f0 + f) / fps - start) for k in tints)
        if boils:
            extra["s"] = len(v[0])
            for f, row in enumerate(v):
                row.append(e.finish.seed_at((f0 + f) / fps - start))
        if tints and e.finish:
            extra["h"] = 1
        if varies:
            rows = [e.vary((f0 + f) / fps - start) for f in range(n + 1)]
            tables: list[dict[str, int]] = [{} for _ in varies]
            turns = [[table.setdefault(row[k], len(table)) for table, k in zip(tables, varies, strict=True)] for row in rows]
            written = e.vary(0.0)                                              # what the page has before the runtime touches it
            moving = [i for i, (table, k) in enumerate(zip(tables, varies, strict=True)) if len(table) > 1 or written[k] not in table]
            if moving:
                names = list(varies)
                extra["q"] = {"k": [names[i].split("|") for i in moving], "s": [list(tables[i]) for i in moving], "v": [_runs([turn[i] for turn in turns]) for i in moving]}
        a, b = 0, len(v) - 1
        while a < b and v[a + 1] == v[a]:
            a += 1
        while b > a and v[b - 1] == v[b]:
            b -= 1
        out[e.id] = {"o": a, "v": v[a: b + 1], **({"l": round(e.length(), 3)} if draws else {}), **extra}
    return out


_RUNTIME = r"""
(function () {
  const C = window.__VF;
  const P = (n) => (Math.abs(n) < 1e-9 ? 0 : n);
  function outline(m, u) {
    if (u <= 0 || u >= 1) return m.d[u <= 0 ? 0 : 1];
    return m.a.map((s, i) => "M" + s.map((p, k) => {
      const q = m.b[i][k];
      return (p[0] + (q[0] - p[0]) * u).toFixed(2) + " " + (p[1] + (q[1] - p[1]) * u).toFixed(2);
    }).join("L") + (m.z ? "Z" : "")).join("");
  }
  // Between two frames, for the open shutter: what moves is mixed; what jumps (a cut, something that appears, a loop that begins again) is not.
  function between(b, x) {
    const n = b.v.length - 1, i = Math.max(0, Math.min(n, Math.floor(x))), u = Math.max(0, Math.min(1, x - i));
    const p = b.v[i], q = b.v[Math.min(n, i + 1)];
    if (u < 1e-6 || p === q) return p;
    const near = u < 0.5 ? p : q, far = Math.hypot(q[0] - p[0], q[1] - p[1]);
    if (Math.abs(q[5] - p[5]) > 0.9) return near;
    if (far > 420) {
      const o = b.v[Math.max(0, i - 1)], r = b.v[Math.min(n, i + 2)];
      if (Math.hypot(p[0] - o[0], p[1] - o[1]) + Math.hypot(r[0] - q[0], r[1] - q[1]) < far * 0.2) return near;
    }
    return p.map((a, k) => (typeof a === "number" && !(b.d && k === 6) && k !== b.s ? a + (q[k] - a) * u : near[k]));
  }
  const NUM = /-?\d+(?:\.\d+)?(?:e-?\d+)?/g;
  function midway(a, b, u) {
    if (a === b || a === undefined || b === undefined || a.replace(NUM, "#") !== b.replace(NUM, "#")) return u < 0.5 ? a : b;
    const y = b.match(NUM); let k = 0;
    return a.replace(NUM, (x) => String(+(+x + (+y[k++] - +x) * u).toFixed(3)));
  }
  const BLENDS = new Set(["transform", "d", "points", "x", "y", "width", "height", "rx", "ry", "r", "cx", "cy", "x1", "y1", "x2", "y2", "opacity"]);
  function which(r, now) {
    if (!r) return now;
    let lo = 0, hi = r.length / 2 - 1;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (r[2 * m] <= now) lo = m; else hi = m - 1; }
    return r[2 * lo + 1];
  }
  function apply(sc, prefix, g, at) {
    const f = at === undefined ? Math.max(0, Math.min(sc.frames, Math.round(g * C.fps) - sc.f0)) : at;
    for (const id in sc.bake) {
      const el = document.getElementById(prefix + id);
      if (!el) continue;
      const b = sc.bake[id];
      const v = between(b, f - b.o);
      el.setAttribute("transform", "translate(" + P(v[0]) + " " + P(v[1]) + ") rotate(" + P(v[2]) + ") scale(" + P(v[3]) + " " + P(v[4]) + ")");
      const op = Math.max(0, Math.min(1, v[5]));
      if (op >= 0.999999) el.removeAttribute("opacity"); else el.setAttribute("opacity", String(op));
      if (b.c) for (const k in b.c) (b.h ? el.lastElementChild : el).lastElementChild.setAttribute(k, v[b.c[k]]);
      if (b.s) el.querySelectorAll(":scope > defs feTurbulence").forEach((n, i) => n.setAttribute("seed", v[b.s] + 50 * i));
      if (b.q) {
        const now = Math.max(0, Math.min(sc.frames, f)), lower = Math.floor(now + 1e-6), part = now - lower;
        b.q.k.forEach((k, i) => {
          const w = which(b.q.v[i], lower), z = part > 1e-3 ? which(b.q.v[i], Math.min(sc.frames, lower + 1)) : w;
          const seen = (b.q.at || (b.q.at = {})), key = prefix + i, mark = w === z ? w : w + "/" + part; if (seen[key] === mark) return; seen[key] = mark;
          const n = document.getElementById(prefix + id + k[0]); if (n) n.setAttribute(k[1], w === z ? b.q.s[i][w] : BLENDS.has(k[1]) ? midway(b.q.s[i][w], b.q.s[i][z], part) : b.q.s[i][part < 0.5 ? w : z]);
        });
      }
      if (b.m) el.querySelector("path").setAttribute("d", outline(b.m, v[6]));
      if (b.d) { const x = f - b.o, i = Math.max(0, Math.min(b.v.length - 1, Math.floor(x + 1e-6))), j = Math.min(b.v.length - 1, i + 1), u = Math.max(0, Math.min(1, x - i));
        el.querySelector("path").setAttribute("d", u < 1e-3 ? b.d[b.v[i][6]] : midway(b.d[b.v[i][6]], b.d[b.v[j][6]], u)); }
      if (b.l !== undefined) el.querySelector("path").setAttribute("stroke-dashoffset", String(b.l * (1 - v[6]) + (v[6] <= 0 ? 50 : 0)));
    }
  }
  // Motion blur: a frame in which something runs is the average of several instants of the same scene, one over another (the k-th with opacity 1/k).
  const open = { of: -1, page: "" };
  function expose(idx, g) {
    const sc = C.scenes[idx], p = "s" + idx + "_", f = Math.max(0, Math.min(sc.frames, Math.round(g * C.fps) - sc.f0));
    const n = sc.e ? which(sc.e, f) : 1, root = document.getElementById("scene_" + idx);
    if (open.of !== idx) {
      document.querySelectorAll(".vf-open").forEach((x) => x.remove());
      open.of = idx; open.page = "";
    }
    const extra = root ? root.querySelectorAll(":scope > .vf-open") : [];
    const at = (k) => Math.max(0, Math.min(sc.frames, f + (k / (n - 1) - 0.5) * C.shutter));
    apply(sc, p, g, n > 1 ? at(0) : f);
    for (let k = 1; k < Math.max(n, extra.length + 1); k++) {
      let layer = extra[k - 1];
      if (k >= n) { layer.style.display = "none"; continue; }
      if (!layer) {
        if (!open.page) open.page = root.firstElementChild.outerHTML;
        layer = document.createElement("div");
        layer.className = "vf-open";
        layer.innerHTML = open.page.replace(new RegExp('(id="|url\\(#|url\\(&quot;#|href="#)' + p, "g"), "$1x" + k + p);
        // The grain and the ragged edge (finish) are noise, two thirds of the time of a painted frame: the first instant keeps them, the blurred ones over it do not need them.
        layer.querySelectorAll('[filter$="_finish)"]').forEach((x) => x.removeAttribute("filter"));
        root.appendChild(layer);
        for (const id in sc.bake) if (sc.bake[id].q && sc.bake[id].q.at) for (const key in sc.bake[id].q.at) if (key.startsWith("x" + k + p)) delete sc.bake[id].q.at[key];
      }
      layer.style.display = "block";
      layer.style.opacity = String(1 / (k + 1));
      apply(sc, "x" + k + p, g, at(k));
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
    expose(idx, g);
    if (C.overlay) apply(C.overlay, "ov_", g);
    if (window.VFPlaces) window.VFPlaces.paint();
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


def _trails(scene: Scene, bake: dict[str, dict], frames: int, shutter: float) -> list[int] | int:
    """Exposures of each frame of a scene, in the form of `_runs`, from the values that are already baked."""
    if any(hasattr(e, "clock") for e in scene.all_elements()):                 # a lit place is painted on a canvas, which cannot be copied
        return 0
    fast = [0.0] * (frames + 1)
    for e in scene.all_elements():
        if (b := bake.get(e.id)) is None or len(b["v"]) < 2:
            continue
        reach = _reach(e)
        for k in range(len(b["v"])):
            if b["o"] + k <= frames:
                fast[b["o"] + k] = max(fast[b["o"] + k], _speed(b["v"], k, reach))
    n = [exposures(px * shutter) for px in fast]
    return _runs(n) if max(n) > 1 else 0


def compile_hyperframes(comp: Composition, out_dir: str | Path, *, composition_id: str = "main") -> Path:
    """Write `out_dir/index.html` (+ copied audio) as a HyperFrames project. Returns the html path."""
    page = Page()
    token = PAGE.set(page)
    try:
        return _compile(comp, out_dir, composition_id, page)
    finally:
        PAGE.reset(token)


HEAVY = 100_000                                                                # characters: HyperFrames refuses a page of more than 16 MB, and a lit place has 2 MB of drawings


def _script(text: str, name: str, out: Path) -> str:
    """A script of the page; a heavy one goes to its own file next to it."""
    if len(text) < HEAVY:
        return f"  <script>{text}</script>\n"
    (out / "js").mkdir(exist_ok=True)
    (out / "js" / f"{name}.js").write_text(text, encoding="utf-8")
    return f'  <script src="js/{name}.js"></script>\n'


def _compile(comp: Composition, out_dir: str | Path, composition_id: str, page: Page) -> Path:
    if not comp.scenes:
        raise ValueError("composition has no scenes")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    w, h = comp.width, comp.height
    data = {"id": composition_id, "fps": comp.fps, "duration": comp.duration, "scenes": []}
    divs = []
    if comp.shutter:
        data["shutter"] = comp.shutter
    for i, (sc, (a, b)) in enumerate(zip(comp.scenes, comp.windows(), strict=True)):
        sc.check_ids()
        f0 = round(a * comp.fps)
        data["scenes"].append({"start": a, "end": b, "f0": f0, "frames": max(1, round(b * comp.fps) - f0), "bake": _bake(sc, comp.fps, a)})
        if comp.shutter and (trails := _trails(sc, data["scenes"][-1]["bake"], data["scenes"][-1]["frames"], comp.shutter)):
            data["scenes"][-1]["e"] = trails
        divs.append(f'    <div class="vf-scene" id="scene_{i}" style="display:{"block" if i == 0 else "none"}">{sc.svg(0.0, w, h, prefix=f"s{i}_")}</div>')
    if comp.overlays:
        ov = comp.overlay_scene()
        ov.check_ids()
        data["overlay"] = {"f0": 0, "frames": max(1, round(comp.duration * comp.fps)), "bake": _bake(ov, comp.fps)}
        body = "".join(e.to_svg(0.0, "ov_") for e in comp.overlays)
        divs.append(f'    <div class="vf-overlay"><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg></div>')
    audio_tag = ""
    if comp.audio is not None:
        src = Path(comp.audio.path)
        if not src.is_file():
            raise FileNotFoundError(src)
        (out / "audio").mkdir(exist_ok=True)
        shutil.copyfile(src, out / "audio" / src.name)
        try:
            from vectorframes.audio import probe_duration

            adur = round(min(comp.duration - comp.audio.start, probe_duration(src)), 3)
        except (RuntimeError, OSError, ValueError):
            adur = comp.duration
        audio_tag = (
            f'    <audio id="vf_audio" src="audio/{src.name}" data-start="{comp.audio.start}" '
            f'data-duration="{adur}" data-track-index="2" data-volume="{comp.audio.volume}"></audio>\n'
        )
    shutil.rmtree(out / "js", ignore_errors=True)                              # those of the last time
    scripts = [f"window.__VF = {json.dumps(data, separators=(',', ':'))};", *page.scripts.values(), _RUNTIME]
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
    .vf-scene svg, .vf-overlay svg {{ display: block; }}
    .vf-open {{ position: absolute; inset: 0; }}
    .vf-overlay {{ position: absolute; inset: 0; pointer-events: none; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="{composition_id}" data-start="0" data-duration="{comp.duration}" data-width="{w}" data-height="{h}">
{chr(10).join(divs)}
{audio_tag}  </div>
{"".join(_script(text, f"part{i}", out) for i, text in enumerate(scripts))}</body>
</html>
"""
    path = out / "index.html"
    path.write_text(html, encoding="utf-8")
    return path
