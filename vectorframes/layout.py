"""Measured layout problems: text off screen, under the platform's buttons, colliding, tiny or low in contrast.

Only what can be measured. Whether a composition is any good is for the reviewer looking at the image.
Elements whose id starts with `deco` are texture (code on a monitor, a newspaper page) and are skipped.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from vectorframes.captions import measure
from vectorframes.colour import Colours
from vectorframes.composition import Composition
from vectorframes.elements import Element, Group, Text
from vectorframes.platforms import WHERE, hidden, vertical

Matrix = tuple[float, float, float, float, float, float]


@dataclass
class Box:
    id: str
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    px: float
    fill: str
    owner: str  # top-level element, so the words of one caption are not "colliding"


def _mul(m: Matrix, n: Matrix) -> Matrix:
    a, b, c, d, e, f = m
    g, h, i, j, k, o = n
    return a * g + c * h, b * g + d * h, a * i + c * j, b * i + d * j, a * k + c * o + e, b * k + d * o + f


def _local(el: Element, t: float) -> Matrix:
    r = math.radians(el.prop("rotation", t))
    sx, sy, c, s = el.prop("scale_x", t), el.prop("scale_y", t), math.cos(r), math.sin(r)
    return c * sx, s * sx, -s * sy, c * sy, el.prop("x", t), el.prop("y", t)


def text_boxes(elements: list[Element], t: float) -> list[Box]:
    out: list[Box] = []

    def walk(el: Element, m: Matrix, op: float, owner: str) -> None:
        op *= el.prop("opacity", t)
        if op < 0.35 or el.id.startswith("deco"):
            return
        m = _mul(m, _local(el, t))
        if isinstance(el, Group):
            for c in el.children:
                walk(c, m, op, owner or el.id)
        elif isinstance(el, Text) and el.text.strip():
            w = measure(el.text, el.size, el.weight, el.family) + el.letter_spacing * len(el.text)
            left = {"start": 0.0, "middle": -w / 2, "end": -w}[el.align]
            pts = [(m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5])
                   for x in (left, left + w) for y in (-el.size * 0.36, el.size * 0.36)]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            out.append(Box(el.id, el.text, min(xs), min(ys), max(xs), max(ys), el.size * math.hypot(m[2], m[3]),
                           el.fill if isinstance(el.fill, str) else el.fill.at(t) if isinstance(el.fill, Colours) else "", owner or el.id))

    for e in elements:
        walk(e, (1, 0, 0, 1, 0, 0), 1.0, "")
    return out


def _luminance(rgb: tuple[int, ...]) -> float:
    lin = [(c / 255 / 12.92) if c / 255 <= 0.03928 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb[:3]]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: tuple[int, ...], b: tuple[int, ...]) -> float:
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def check_frame(comp: Composition, t: float, image=None) -> list[tuple[str, str, str]]:
    """[(code, element id, message)] at global time t. `image`: that frame as a PIL image of any size, for contrast."""
    i, lt = comp.scene_at(t)
    boxes = text_boxes(comp.scenes[i].elements, lt) + text_boxes(comp.overlays, t)
    w, h, out = comp.width, comp.height, []
    for b in boxes:
        name = f"{b.text[:28]!r}"
        if b.x1 <= 0 or b.x0 >= w or b.y1 <= 0 or b.y0 >= h:  # waiting off stage: a mistake only if it never comes in
            out.append(("text-off", b.id, f"{name} is outside the frame"))
            continue
        if b.x0 < 0 or b.x1 > w or b.y0 < 0 or b.y1 > h:
            out.append(("text-cut", b.id, f"{name} leaves the frame"))
        elif vertical(w, h) and (why := hidden((b.x0, b.y0, b.x1, b.y1), w, h)):
            out.append(("text-under-ui", b.id, f"{name} (x {b.x0:.0f}-{b.x1:.0f}, y {b.y0:.0f}-{b.y1:.0f}): {WHERE[why]}"))
        if b.px < h * 0.0175:
            out.append(("text-small", b.id, f"{name} is {b.px:.0f} px high; under {h * 0.0175:.0f} px it is not read on a phone (prefix the id with deco if it is texture)"))
        if image is not None and b.fill.startswith("#") and len(b.fill) == 7:
            k = image.width / w
            area = image.crop((max(0, int(b.x0 * k)), max(0, int(b.y0 * k)), min(image.width, int(b.x1 * k) + 1), min(image.height, int(b.y1 * k) + 1)))
            ink = tuple(int(b.fill[j:j + 2], 16) for j in (1, 3, 5))
            if area.width > 2 and area.height > 2:
                raw = area.convert("RGB").tobytes()
                away = [p for p in zip(raw[::3], raw[1::3], raw[2::3], strict=True) if max(abs(x - y) for x, y in zip(p, ink, strict=True)) > 60]
                if len(away) < area.width * area.height * 0.15:
                    out.append(("contrast", b.id, f"{name} is nearly the colour of what is behind it"))
                else:
                    behind = sorted(away, key=sum)[len(away) // 2]
                    ratio = contrast(ink, behind)
                    if ratio < 3:
                        out.append(("contrast", b.id, f"{name} has contrast {ratio:.1f}:1 with its background (3:1 is the minimum for large text)"))
    boxes = [b for b in boxes if b.x1 > 0 and b.x0 < w and b.y1 > 0 and b.y0 < h]
    for a in range(len(boxes)):
        for c in boxes[a + 1:]:
            b = boxes[a]
            if b.owner == c.owner or b.text == c.text:
                continue
            ix, iy = min(b.x1, c.x1) - max(b.x0, c.x0), min(b.y1, c.y1) - max(b.y0, c.y0)
            small = min((b.x1 - b.x0) * (b.y1 - b.y0), (c.x1 - c.x0) * (c.y1 - c.y0))
            if ix > 0 and iy > 0 and small > 0 and ix * iy > 0.12 * small:
                out.append(("text-overlap", b.id, f"{b.text[:20]!r} and {c.text[:20]!r} are on top of each other"))
    return out


def _covered(comp: Composition, scene, eid: str, t: float, image) -> bool:
    """True when the frame is the same without this text: something in front hides it, so its contrast says nothing."""
    import io

    from PIL import Image

    from vectorframes.preview import frame_png

    def find(els):
        for e in els:
            if e.id == eid and isinstance(e, Text):
                return e
            if isinstance(e, Group) and (r := find(e.children)):
                return r
        return None

    el = find(scene.elements) or find(comp.overlays)
    if el is None:
        return False
    text, el.text = el.text, ""
    try:
        return Image.open(io.BytesIO(frame_png(comp, t, scale=0.25))).convert("RGB").tobytes() == image.tobytes()
    finally:
        el.text = text


def check_layout(comp: Composition, *, per_scene: int = 5, pixels: bool = True) -> list[str]:
    """Every problem once, with the first time it appears. `pixels` adds contrast (needs the preview extra)."""
    import io

    seen: dict[tuple[str, str], str] = {}
    often: dict[tuple[str, str], int] = {}  # one bad sample of several is a fade, a flicker, a flip or something passing over
    shown: dict[str, int] = {}
    entered: set[str] = set()
    above = {x.id for t in range(int(comp.duration) + 1) for x in text_boxes(comp.overlays, min(t, comp.duration - 1e-3))} if comp.overlays else set()
    for sc, (a, b) in zip(comp.scenes, comp.windows(), strict=True):
        own = lambda eid, scene=sc.id: eid if eid in above or eid.startswith("cap") else f"{scene}/{eid}"         # two scenes may use the same id for two texts
        for k in range(per_scene):
            t, image = a + (b - a) * (k + 0.5) / per_scene, None
            if pixels:
                from PIL import Image

                from vectorframes.preview import frame_png

                image = Image.open(io.BytesIO(frame_png(comp, t, scale=0.25))).convert("RGB")
            for x in {own(x.id) for x in text_boxes(sc.elements, t - a) + text_boxes(comp.overlays, t)}:
                shown[x] = shown.get(x, 0) + 1
            shown["captions"] = shown.get("captions", 0) + any(x.id.startswith("cap") for x in text_boxes(comp.overlays, t))
            late = False
            for code, eid, msg in check_frame(comp, t, image):
                if code == "text-under-ui" and eid.startswith("cap"):          # it is one decision, not one problem for each word
                    late = True
                    seen.setdefault((code, "captions"), f"{code} · captions, from {t:.1f} s: change `y`, `x`, `max_width` or `size` in CAPTION_OPTIONS of look.py, or leave them out: the default place is free ({msg})")
                    continue
                if code == "contrast" and _covered(comp, sc, eid, t, image):
                    shown[own(eid)] -= 1
                    continue
                eid = own(eid)
                often[code, eid] = often.get((code, eid), 0) + 1
                seen.setdefault((code, eid), f"{code} · scene {sc.id}, {t:.1f} s: {msg}")
            often["text-under-ui", "captions"] = often.get(("text-under-ui", "captions"), 0) + late            # a word that lands is larger for an instant
        if any(code == "text-off" for code, _ in seen):  # positions are cheap: look closely before saying that it never enters
            for k in range(61):
                t = a + (b - a) * min(k / 60, 0.999)
                boxes = text_boxes(sc.elements, t - a) + text_boxes(comp.overlays, t)
                entered |= {own(x.id) for x in boxes if x.x1 > 0 and x.x0 < comp.width and x.y1 > 0 and x.y0 < comp.height}
    return [msg for (code, eid), msg in seen.items()
            if not (code == "text-off" and eid in entered) and not (code in ("contrast", "text-small", "text-under-ui") and often[code, eid] * 2 <= shown[eid] and shown[eid] > 1)]
