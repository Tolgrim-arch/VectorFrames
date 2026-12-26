"""Pixelbeat mixed with everything else: a video on the beat whose picture is sharp vector scenes, with dithered pixels where you want them.

    v = Pulse(Clock(120, 16), song, theme=..., pixel=4)
    v.on("step", [8, 9, 10], "thump")

    @v.scene(8, 16, background="#fff6e6")             # from beat 8 to beat 16. The scenes cover the whole video, in order
    def jump(s):                                       # s.at(beat): seconds inside this scene. s.duration. s.glow("step"): 1 on the hit, as an animation
        dog = look.pet("dog").jump(at=s.at(10))
        return [dog.element(s.duration), s.pixels("tv", machine, w=720, x=540, y=600)]      # machine(c, t): what @v.draw would draw

    @v.overlay                                         # above every scene, in seconds of the video
    def above(s): return [...]

Everything else is as in any pulse project: events, `v.sign`, `v.name` and `v.say` (here drawn sharp, with the letters of `v.letters`), check, boards, mix and render. The frames are drawn
by the same engine as the previews, so what you review is what is delivered, without Node or a browser.
"""

from __future__ import annotations

import base64
import functools
import io
import math
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from vectorframes import platforms, speech
from vectorframes.animation import Anim
from vectorframes.composition import Composition, Scene
from vectorframes.elements import Element, Extent, Group, Rect, Text, _n
from vectorframes.platforms import SAFE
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


@functools.lru_cache(maxsize=16)
def _photo(svg: str, zoom: float, clear: bool) -> str:
    """The picture, kept in the temporary folder of the machine: every process of a render, and the next command, find it painted."""
    import hashlib
    import os
    import tempfile
    from pathlib import Path

    from PIL import Image

    from vectorframes.preview import svg_png

    kind = "png" if clear else "jpeg"
    file = Path(tempfile.gettempdir()) / "vectorframes-stills" / f"{hashlib.sha256(f'{zoom}|{svg}'.encode()).hexdigest()[:32]}.{kind}"
    if not file.is_file():
        im = Image.open(io.BytesIO(svg_png(svg, zoom)))
        file.parent.mkdir(parents=True, exist_ok=True)
        part = file.with_suffix(f".{os.getpid()}")                                # another process may be painting the same
        if clear:
            im.save(part, "PNG", compress_level=1)
        else:
            im.convert("RGB").save(part, "JPEG", quality=95, subsampling=0)
        part.replace(file)
    return f"data:image/{kind};base64,{base64.b64encode(file.read_bytes()).decode()}"


class Still(Element):
    """What does not move, painted once and shown in every frame. See `still`."""

    def __init__(self, id: str, child: Element, zoom: float, clear: bool, at: float) -> None:
        super().__init__(id)
        self.child, self.zoom, self.clear, self.moment = child, zoom, clear, at

    def _local_box(self) -> Extent:
        return 0.0, 0.0, W, H

    def vary(self, t: float) -> dict[str, str]:
        raise ValueError(f"{self.id!r}: a still picture lives in a pulse project; in a video with a voice use its element as it is")

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{self.child.to_svg(self.moment, "still_")}</svg>'
        return f'<image width="{W}" height="{H}" href="{_photo(svg, self.zoom, self.clear)}"/>'


def still(id: str, child: Element, *, zoom: float = 1.0, clear: bool = False, at: float = 0.0) -> Still:
    """A background that does not move (a place of `scenery`, a page with texture) costs seconds in every frame, and so once in all.

    child: an element that fills the frame, as it is at `at` seconds. zoom: how much the camera will come near it, so that it stays sharp. clear: it has holes. A leaf that sways or a lamp that blinks stops."""
    return Still(id, child, zoom, clear, at)


class _Bench:
    """What a window needs of a video, for a scene that has none."""

    def __init__(self, pixel: int, line: str) -> None:
        self.pixel, self.line = pixel, line

    def painted(self, draw: Callable, t: float, sharp: bool = False):
        c = Coarse(self.pixel, mix=0.75, line=self.line)
        draw(c, t)
        return (c.fine() if c.late else c).image()


def window(id: str, draw: Callable, w: float = W, *, pixel: int = 4, line: str = "#1a0b26", **kw: Any) -> Pixels:
    """Pixels of pixelbeat in any scene, also in a video with a voice: `draw(canvas, t)` paints 360x640 units, with t in seconds of the scene."""
    kw.setdefault("x", W / 2)
    kw.setdefault("y", H / 2)
    return Pixels(id, _Bench(pixel, line), draw, 0.0, w, **kw)                  # type: ignore[arg-type]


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


def headline(v: Pulse, a: float, b: float) -> float:
    """The y where the signs that are read between two beats end, with some air, or 0: who finds a place alone (a card of present()) goes under it."""
    from vectorframes.layout import text_boxes

    ends, keep = [0.0], v.signs
    for s in keep:
        if s.kind == "sign" and s.a < b - 0.5 and s.b > a + 0.5:
            v.signs = [s]
            try:
                ends += [q.y1 + 30 for q in text_boxes(signs(v, v.clock.at(s.a + 0.8 * (s.b - s.a)) % v.clock.duration), 0.0) if q.y1 < H / 2]
            finally:
                v.signs = keep
    return max(ends)


def build(v: Pulse) -> Composition:
    """The scenes in order, each one with its headline and who speaks in it. Every beat has to belong to one, or the video would have a hole."""
    ck, scenes, last = v.clock, [], 0.0
    for a, b, colour, f in sorted(v.parts, key=lambda p: p[0]):
        if abs(a - last) > 1e-6:
            raise ValueError(f"beats {min(a, last):g} to {max(a, last):g} have {'no scene' if a > last else 'two scenes'}: the parts of @v.scene follow one another from 0 to {ck.beats}")
        token, talks = platforms.HEADLINE.set(headline(v, a, b)), platforms.SPEECH.set(speech.windows(v, a, b))
        try:
            drawn = list(f(Part(v, a, b)))
        finally:
            platforms.HEADLINE.reset(token)
            platforms.SPEECH.reset(talks)
        s = Scene(f"b{a:g}".replace(".", "_"), ck.at(b - a), background=colour, elements=drawn)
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
    size = min(104.0, 82000 / wide)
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


def bare(id: str, lines: list[str], y: float, since: float, v: Pulse, *, note: str = "", note_since: float | None = None, until: float = 9.0) -> list[Element]:
    """The same without a card: light letters with a thick dark edge, that leave the picture whole. A line that is all accent is larger. y: middle of the first line."""
    from vectorframes.captions import measure

    th, fam = v.theme, v.letters
    if until <= 0:
        return []
    rise, leave = 34 * math.exp(-since / 0.05), min(1.0, max(0.0, until) / 0.08)
    grow = 1 + 0.16 * math.exp(-since / 0.07) * math.cos(since * 24) if since < 0.6 else 1.0
    common = min(80.0, 82000 / max(measure(x.replace("*", ""), 100, 800, fam) for x in lines))

    def row(k: str, line: str, at: float, size: float) -> list[Element]:
        letters, _ = _row(k, line, at, size, th.light, th.frame_light, fam)
        edge = [Text(f"{e.id}o", text=e.text, x=e.x, y=e.y, size=e.size, weight=800, family=fam, align="start", fill=th.dark, stroke=th.dark, stroke_width=size * 0.24) for e in letters]
        return [*edge, *letters]

    kids, at = [], 0.0
    for k, x in enumerate(lines):
        alone = x.startswith("*") and x.endswith("*") and x.count("*") == 2
        size = min(common * 1.5, 82000 / measure(x.replace("*", ""), 100, 800, fam)) if alone else common
        at += size * 0.62 if k else 0.0
        kids += row(f"{id}_l{k}_", x, at, size)
        at += size * 0.62
    out: list[Element] = [Group(id, x=W / 2, y=y + rise, children=kids, opacity=leave).scale(grow)]
    if note and note_since is not None and note_since >= 0:
        small = min(50.0, 80000 / measure(note.replace("*", ""), 100, 800, fam))
        out.append(Group(f"{id}_note", x=W / 2, y=y + at + small * 0.95 + 20 * math.exp(-note_since / 0.05), opacity=leave, children=row(f"{id}_n_", note, 0, small)))
    return out


def dive(id: str, outside: list[Element], inside: list[Element], at: float, *, dur: float = 0.8, x: float = W / 2, y: float = H / 2, zoom: float = 6.0, back: bool = False, ring: str = "#ffffff") -> Group:
    """The camera goes into a point of a scene and what is inside it opens: the bite of a leg, the screen of a phone, the drop of a glass.

    outside: the scene; inside: what is within, drawn for the whole frame (usually `[s.pixels("in", draw)]`). It ARRIVES at `at` (seconds of the scene), when the inside fills the frame.
    x, y: the point, in px. back: the other way: at `at - dur` the inside fills the frame, and at `at` the scene outside is whole again."""
    from vectorframes.elements import Ellipse

    def u(t: float) -> float:
        q = min(1.0, max(0.0, (t - at + dur) / dur))
        return 1 - q if back else q

    near = Beat(lambda t: zoom ** (u(t) ** 1.6))
    def slide(p: float, whole: float) -> Beat:                                    # towards the middle, but never so soon that an edge of the scene is seen
        return Beat(lambda t: min(p * near.value(t), max(whole - (whole - p) * near.value(t), p + (whole / 2 - p) * min(1.0, u(t) * 1.25))))

    far = math.hypot(max(x, W - x), max(y, H - y)) + 40
    size = Beat(lambda t: far * max(0.0, (u(t) - 0.3) / 0.7) ** 2.2)
    seen = Beat(lambda t: float(u(t) > 0.3))
    px, py = slide(x, W), slide(y, H)
    world = Group(f"{id}_out", x=px, y=py, scale_x=near, scale_y=near, opacity=Beat(lambda t: float(u(t) < 0.999)), children=[Group(f"{id}_pin", x=-x, y=-y, children=outside)])
    # the hole is still and its group grows; what is inside shrinks by the same amount, so that it stays in its place
    grow = Beat(lambda t: max(0.002, size.value(t) / 100))
    still = Group(f"{id}_still", x=Beat(lambda t: -px.value(t) / grow.value(t)), y=Beat(lambda t: -py.value(t) / grow.value(t)), scale_x=Beat(lambda t: 1 / grow.value(t)), scale_y=Beat(lambda t: 1 / grow.value(t)), children=inside)
    lens = Group(f"{id}_in", opacity=seen, x=px, y=py, scale_x=grow, scale_y=grow, clip=Ellipse(f"{id}_hole", rx=100), children=[still])
    edge = Ellipse(f"{id}_edge", x=px, y=py, rx=size, fill=None, stroke=ring, stroke_width=18, opacity=Beat(lambda t: float(0.3 < u(t) < 0.999)))
    return Group(id, children=[world, lens, edge])


def looped(s: Part, first: float, draw: Callable[[Callable[[float], float], float], list[Element]], suffix: str = "lp") -> list[Element]:
    """One shot that crosses the end of the video, for the scene of its start and for the one of its end: the last frame is then followed by the first with no difference.

    first: the beat of its start, before the end of the video (60 of 64). draw(at, duration) draws it once: `at(beat)` is the second of the shot in which a beat of the START happens (at(2) is the hit of beat 2; at(-3) is beat 61).

        @v.scene(0, 8)                                   @v.scene(60, 64)
        def begins(s): return looped(s, 60, path)        def again(s): return looped(s, 60, path)"""
    from vectorframes.shaders import retimed

    ck = s.video.clock
    lead = ck.beats - first
    if not 0 < lead < ck.beats:
        raise ValueError(f"looped(first={first:g}): it is the beat, before the end of the video ({ck.beats}), on which the shot of the start begins")
    gone = ck.at(s.a - first if s.a >= first else s.a + lead)                      # seconds of the shot that have passed when this scene starts
    after = min(s.video.parts, key=lambda p: p[0])[1]                              # the scene of the start
    talks = platforms.SPEECH.set({who: [(a + gone, b + gone) for a, b in when] for who, when in platforms.SPEECH.get().items()})
    try:
        shot = Group(f"{suffix}_shot", children=draw(lambda b: ck.at(b + lead), ck.at(lead + after)))
        speech.gather(shot.children)
    finally:
        platforms.SPEECH.reset(talks)
    return [retimed(shot, lambda t: t + gone)]


def push(id: str, near: Any, x: float, y: float, children: list[Element], **kw: Any) -> Group:
    """A camera that comes near a point, which stays where it is. near: a number or an animation, 1 = the whole picture."""
    return Group(id, x=x, y=y, scale_x=near, scale_y=near, children=[Group(f"{id}_o", x=-x, y=-y, children=children)], **kw)


def jolt(at: list[float], size: float = 26, fall: float = 0.09) -> Beat:
    """The shake of a blow, for the x or the y of a group that holds the scene. at: seconds of the scene."""
    def f(t: float) -> float:
        since = min((t - e for e in at if t >= e - 1e-6), default=9.0)
        return size * math.exp(-since / fall) * math.cos(since * 62) if since < 0.6 else 0.0
    return Beat(f)


def signs(v: Pulse, now: float) -> list[Element]:
    from vectorframes import callouts
    from vectorframes.pulse import names

    out: list[Element] = []
    for k, (s, since, left) in enumerate(v.open_signs(now)):
        d = s.data
        if s.kind == "sign":
            n = None if d["note_at"] is None else since if d["note_at"] == s.a else v.clock.at(s.a) + since - v.clock.at(d["note_at"])
            if d["bare"]:
                out += bare(f"p{k}", d["lines"], v.sign_y(s) * SCALE, since, v, note=d["note"], note_since=n, until=left)
                continue
            out += plate(f"p{k}", d["lines"], v.sign_y(s) * SCALE, since, v, number=d["number"], note=d["note"], note_since=n, until=left)
        elif s.kind == "shout":
            x, y = d["at"](now) if callable(d["at"]) else d["at"]
            u = since / d["life"]
            size = 150 if d["size"] == "big" else 90
            tone = d["colour"] or v.theme.accent
            word = [Text(f"p{k}{n}", text=d["text"], size=size, weight=800, family=v.letters, fill=c, stroke=c if n == "o" else None, stroke_width=size * 0.2) for n, c in (("o", v.theme.paper), ("i", tone))]
            out.append(Group(f"p{k}", x=x * SCALE, y=y * SCALE - 60 * u, rotation=-6, opacity=min(1.0, 3 * (1 - u)), children=word).scale(1 + 0.5 * math.exp(-since / 0.05)))
        elif s.kind == "say" and (spot := speech.on_beat(v, s)):
            out.append(callouts.balloon(f"p{k}", speech.lines(d["text"]), spot.tip(now), d["to"] and (d["to"][0] * SCALE, d["to"][1] * SCALE) or spot.to, start=-since, end=left, family=v.letters, style=d["style"] or v.balloons, tone=spot.tone, name=speech.named(v, s)))
        elif p := names.target(v, s, d["at"], now):
            if s.kind == "tag":
                to = names.place(v, s, now)
                x, y = names.rim(p, to)
                out.append(callouts.callout(f"p{k}", d["text"], (x * SCALE, y * SCALE), (to[0] * SCALE, to[1] * SCALE), start=-since, end=left, note=d["note"], family=v.letters, fill=v.theme.dark,
                                            accent=d["colour"] or v.theme.frame_light))
            else:
                out.append(callouts.balloon(f"p{k}", d["text"], (p[0] * SCALE, (p[1] - p[2]) * SCALE), d["to"] and (d["to"][0] * SCALE, d["to"][1] * SCALE), start=-since, end=left, family=v.letters, inside=SAFE, style=d["style"] or v.balloons, name=d["name"] or ""))
    return out


__all__ = ["Beat", "Coarse", "Part", "Pixels", "bare", "build", "dive", "frame", "held", "jolt", "looped", "plate", "push", "scene_svg", "signs", "still", "window"]
