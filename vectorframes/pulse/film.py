"""Pixelbeat mixed with everything else: a video on the beat whose picture is sharp vector scenes, with dithered pixels where you want them.

    v = Pulse(Clock(120, 16), song, theme=..., pixel=4)
    v.on("step", [8, 9, 10], "thump")

    @v.scene(8, 16, background="#fff6e6")             # from beat 8 to beat 16. The scenes cover the whole video, in order
    def jump(s):                                       # s.at(beat): seconds inside this scene. s.duration. s.glow("step"): 1 on the hit, as an animation
        dog = look.pet("dog").jump(at=s.at(10))
        return [dog.element(s.duration), s.pixels("tv", machine, w=720, x=540, y=600)]      # machine(c, t): what @v.draw would draw

    @v.overlay                                         # above every scene, in seconds of the video
    def above(s): return [...]

Everything else is as in any pulse project: events, `v.sign` (here drawn sharp, with the letters of `v.letters`), check, boards, mix and render. The frames are drawn
by the same engine as the previews, so what you review is what is delivered, without Node or a browser.
"""

from __future__ import annotations

import base64
import io
import math
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from vectorframes.animation import Anim
from vectorframes.composition import Composition, Scene
from vectorframes.elements import Element, Extent, Group, Rect, Text, _n
from vectorframes.pulse.canvas import SCALE, Coarse

if TYPE_CHECKING:
    from vectorframes.pulse.video import Pulse

W, H = 1080, 1920


class Beat(Anim):
    """An animation from a function of the seconds."""

    def __init__(self, f: Callable[[float], float]) -> None:
        super().__init__([])
        self.f = f

    def value(self, t: float) -> float:
        return float(self.f(t))


class Pixels(Element):
    """A window to the world of pixelbeat, 360x640 of its numbers, centred on its origin. Its `draw(canvas, t)` receives seconds of the whole video."""

    def __init__(self, id: str, video: Pulse, draw: Callable, start: float = 0.0, w: float = W, sharp: bool = False, **kw: Any) -> None:
        super().__init__(id, **kw)
        self.video, self.draw, self.start, self.w, self.h, self.sharp = video, draw, start, w, w * 16 / 9, sharp

    def _local_box(self) -> Extent:
        return -self.w / 2, -self.h / 2, self.w / 2, self.h / 2

    def vary(self, t: float) -> dict[str, str]:
        raise ValueError(f"{self.id!r}: a window of pixels lives in a pulse project, which `python -m vectorframes render <slug>` draws; HyperFrames cannot play it")

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        from PIL import Image

        if self.prop("opacity", t) <= 0 or self.prop("scale_x", t) == 0:
            return ""
        px = self.video.painted(self.draw, t + self.start, self.sharp)
        data = io.BytesIO()
        Image.fromarray(px).save(data, "PNG", compress_level=1)
        return (f'<image x="{_n(-self.w / 2)}" y="{_n(-self.h / 2)}" width="{_n(self.w)}" height="{_n(self.h)}" preserveAspectRatio="none" style="image-rendering:pixelated" '
                f'href="data:image/png;base64,{base64.b64encode(data.getvalue()).decode()}"/>')


class Part:
    """What a scene function receives: where it is in the song."""

    def __init__(self, video: Pulse, a: float, b: float) -> None:
        self.video, self.a, self.b = video, a, b
        self.start, self.duration = video.clock.at(a), video.clock.at(b - a)

    def at(self, beat: float) -> float:
        """Seconds inside this scene of a beat of the video. A beat before the scene gives a negative number, which is a movement that had already begun."""
        return self.video.clock.at(beat) - self.start

    def beats(self, step: float = 1, a: float | None = None, b: float | None = None) -> list[float]:
        """Seconds inside this scene, one each `step` beats: what `headbop(beats=)` and its relatives ask for."""
        return [self.at(x) for x in self.video.clock.every(step, self.a if a is None else a, self.b if b is None else b)]

    def glow(self, name: str, low: float = 0.0, high: float = 1.0, fall: float = 0.1) -> Beat:
        """An animation that is `high` on each event called `name` and falls to `low`: for a light, a size, the strength of a shader."""
        self.video._need(name)
        return Beat(lambda t: low + (high - low) * self.video.glow(name, t + self.start, fall))

    def of(self, f: Callable[[float], float]) -> Beat:
        """An animation from a function of the BEAT of the video."""
        return Beat(lambda t: f(self.video.clock.to_beat(t + self.start)))

    def pixels(self, id: str, draw: Callable, w: float = W, sharp: bool = False, **kw: Any) -> Pixels:
        """A window of pixelbeat in the scene, `w` wide. sharp: with the finest pixels (3), for small windows."""
        kw.setdefault("x", W / 2)
        kw.setdefault("y", H / 2)
        return Pixels(id, self.video, draw, self.start, w, sharp, **kw)


def build(v: Pulse) -> Composition:
    """The scenes in order. Every beat has to belong to one, or the video would have a hole."""
    ck, scenes, last = v.clock, [], 0.0
    for a, b, colour, f in sorted(v.parts, key=lambda p: p[0]):
        if abs(a - last) > 1e-6:
            raise ValueError(f"beats {min(a, last):g} to {max(a, last):g} have {'no scene' if a > last else 'two scenes'}: the parts of @v.scene follow one another from 0 to {ck.beats}")
        s = Scene(f"b{a:g}".replace(".", "_"), ck.at(b - a), background=colour, elements=list(f(Part(v, a, b))))
        s.check_ids()
        scenes.append(s)
        last = b
    if abs(last - ck.beats) > 1e-6:
        raise ValueError(f"beats {last:g} to {ck.beats} have no scene: the parts of @v.scene follow one another from 0 to {ck.beats}")
    film = Composition(W, H, ck.fps, scenes)
    if v.above:
        film.overlay(*v.above(Part(v, 0, ck.beats)))
        film.overlay_scene().check_ids()
    return film


def scene_svg(v: Pulse, t: float) -> str:
    """What is under the signs."""
    return v.film.frame_svg(min(t + 1e-6, v.clock.duration - 1e-6))               # a cut on a beat belongs to the scene that begins


def held(v: Pulse, times: list[float], scale: float = 1.0, under: str = "") -> list:
    """The pictures of moments in which only the signs change: the scene is drawn once. under: its `scene_svg`, if it is known."""
    from PIL import Image

    from vectorframes.preview import svg_png

    under = under or scene_svg(v, times[0])
    if len(times) == 1:
        return [frame(v, times[0], scale, under)]
    size = (round(W * scale), round(H * scale))
    base = Image.open(io.BytesIO(svg_png(under, scale))).convert("RGB").resize(size)
    out = []
    for t in times:
        im = base.copy()
        if plates := "".join(e.to_svg(0.0, "sign_") for e in signs(v, t)):
            top = Image.open(io.BytesIO(svg_png(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{plates}</svg>', scale))).convert("RGBA").resize(size)
            im.paste(top, (0, 0), top)
        out.append(im)
    return out


def frame(v: Pulse, t: float, scale: float = 1.0, under: str = ""):
    """The picture at a moment, as an image of 1080x1920 (times `scale`)."""
    from PIL import Image

    from vectorframes.preview import svg_png

    svg = under or scene_svg(v, t)
    plates = "".join(e.to_svg(0.0, "sign_") for e in signs(v, t))
    svg = svg[: -len("</svg>")] + plates + "</svg>"
    size = (round(W * scale), round(H * scale))
    im = Image.open(io.BytesIO(svg_png(svg, scale))).convert("RGB")
    return im if im.size == size else im.resize(size)


# ----------------------------------------------------------------------------- the signs, sharp
def _runs(line: str) -> list[tuple[str, bool]]:
    return [(x, k % 2 == 1) for k, x in enumerate(line.split("*")) if x]


def _row(id: str, line: str, y: float, size: float, ink: str, accent: str, family: str) -> tuple[list[Element], float]:
    """One line of letters with its words in accent, centred; and its width."""
    from vectorframes.captions import measure

    runs = _runs(line)
    whole = measure("".join(x for x, _ in runs), size, 800, family)
    out, before = [], ""
    for k, (x, hot) in enumerate(runs):
        lead = len(x) - len(x.lstrip())                                         # the spaces at the start of a run are lost in SVG
        left = measure(before + x[:lead], size, 800, family) if before or lead else 0.0
        out.append(Text(f"{id}{k}", text=x.strip(), x=-whole / 2 + left, y=y, size=size, weight=800, family=family, align="start", fill=accent if hot else ink))
        before += x
    return out, whole


def plate(id: str, lines: list[str], y: float, since: float, v: Pulse, *, number: int | None = None, note: str = "", note_since: float | None = None, until: float = 9.0) -> list[Element]:
    """The sign of a part: a card with rounded letters that opens on its beat. y: middle of its first line, in px of the video."""
    from vectorframes.captions import measure

    th, fam = v.theme, v.letters
    if until <= 0:
        return []
    grow = 1 - 0.45 * math.exp(-since / 0.045) * math.cos(since * 26) if since < 0.5 else 1.0     # its first drawing is already a card, not a dot
    leave = min(1.0, max(0.0, until) / 0.1)
    wide = max(measure(x.replace("*", ""), 100, 800, fam) for x in lines)
    size = min(104.0, 84000 / wide)
    rows, w = [], 0.0
    for k, x in enumerate(lines):
        r, n = _row(f"{id}_l{k}_", x, k * size * 1.14, size, th.ink, th.accent, fam)
        rows, w = rows + r, max(w, n)
    h, pad = size * 1.14 * (len(lines) - 1) + size * 1.42, size * 0.42
    middle = size * 1.14 * (len(lines) - 1) / 2
    card = [Rect(f"{id}_sh", w=w + 2 * pad, h=h, r=size * 0.36, y=middle + 12, fill=th.ink, opacity=0.22), Rect(f"{id}_bg", w=w + 2 * pad, h=h, r=size * 0.36, y=middle, fill=th.paper)]
    if number is not None:
        r = size * 0.44
        spot = Group(f"{id}_no", x=-w / 2 - pad - r * 0.05, y=middle - h / 2 + r * 0.1, rotation=-8, children=[Rect(f"{id}_nb", w=2 * r, h=2 * r, r=r, fill=th.accent),
                     Text(f"{id}_nt", text=str(number), size=size * 0.62, weight=800, family=fam, fill=th.paper)])
        rows.append(spot)
    out: list[Element] = [Group(id, x=W / 2, y=y, children=[*card, *rows], opacity=leave).scale(grow)]
    if note and note_since is not None and note_since >= 0:
        small = min(52.0, 44000 / measure(note.replace("*", ""), 50, 800, fam))
        r, n = _row(f"{id}_n_", note, 0, small, th.light, th.frame_light, fam)
        up = 1 - 0.5 * math.exp(-note_since / 0.05)
        out.append(Group(f"{id}_note", x=W / 2, y=y + middle + h / 2 + small * 0.95, opacity=leave, scale_x=up,
                         children=[Rect(f"{id}_nbg", w=n + small * 1.3, h=small * 1.6, r=small * 0.8, fill=th.dark), *r]))
    return out


def signs(v: Pulse, now: float) -> list[Element]:
    out: list[Element] = []
    for k, (s, since, left) in enumerate(v.open_signs(now)):
        d = s.data
        if s.kind == "sign":
            n = None if d["note_at"] is None else since if d["note_at"] == s.a else v.clock.at(s.a) + since - v.clock.at(d["note_at"])
            out += plate(f"p{k}", d["lines"], d["y"] * SCALE, since, v, number=d["number"], note=d["note"], note_since=n, until=left)
        elif s.kind == "shout":
            x, y = d["at"](now) if callable(d["at"]) else d["at"]
            u = since / d["life"]
            size = 150 if d["size"] == "big" else 90
            tone = d["colour"] or v.theme.accent
            word = [Text(f"p{k}{n}", text=d["text"], size=size, weight=800, family=v.letters, fill=c, stroke=c if n == "o" else None, stroke_width=size * 0.2) for n, c in (("o", v.theme.paper), ("i", tone))]
            out.append(Group(f"p{k}", x=x * SCALE, y=y * SCALE - 60 * u, rotation=-6, opacity=min(1.0, 3 * (1 - u)), children=word).scale(1 + 0.5 * math.exp(-since / 0.05)))
        else:
            raise ValueError(f"v.{s.kind} is for a picture that is all pixels: with @v.scene, draw it inside the scene (a Text, a bubble, an arrow of strokes)")
    return out


__all__ = ["Beat", "Coarse", "Part", "Pixels", "build", "frame", "held", "plate", "scene_svg", "signs"]
