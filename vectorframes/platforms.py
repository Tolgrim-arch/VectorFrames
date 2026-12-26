"""What TikTok, Instagram Reels and YouTube Shorts draw over a vertical video, and the part of it that all three leave free.

One source for every check, caption and label of the tool: change a number here and everything follows. All in px of 1080x1920.
The figures are those that each platform publishes (where they come from and what they do not say: docs/research/SAFE_AREAS.md).
They are made for ads, whose interface is the tallest; no platform publishes one for ordinary videos, so what respects these is free in both.

    python -m vectorframes safe <project | video.mp4 | picture>        # the picture with the three interfaces drawn over it
"""

from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass
from typing import Any

Box = tuple[float, float, float, float]
W, H = 1080, 1920
HEADLINE: ContextVar[float] = ContextVar("headline", default=0.0)          # while a scene is drawn: the y where its headline ends (pulse/film.py says it), so that what finds its own place goes under it
SPEECH: ContextVar[dict[str, list[tuple[float, float]]]] = ContextVar("speech", default={})     # and who has a balloon in it, in its seconds, so that their mouth moves (speech.py)  # noqa: B039


@dataclass(frozen=True)
class Zone:
    name: str
    top: float
    bottom: float                 # y where the description begins
    left: float
    right: float                  # x of the right limit
    rail: tuple[float, float] | None = None      # (x, y): right of x and under y are the buttons


ZONES = {
    "tiktok": Zone("TikTok", 240, 1260, 120, 960, (780, 840)),
    "reels": Zone("Instagram Reels", 269, 1248, 65, 1015),
    "shorts": Zone("YouTube Shorts", 192, 1440, 0, 972),
    "youtube-ads": Zone("YouTube, any ad format", 288, 1248, 48, 888),       # it also serves formats that are not Shorts: only its top and bottom are used for SAFE
}
SAFE: Box = (120, 288, 960, 1248)                # x0, y0, x1, y1: free in the three
RAIL = (780, 840)                                # from this x and under this y are the buttons of like, comment and share
APPS = ("tiktok", "reels", "shorts")


def vertical(w: float, h: float) -> bool:
    """Only a video that fills the phone has an interface on top: a square or a horizontal one is seen in a page."""
    return h > 1.5 * w


def scaled(w: float = W, h: float = H) -> tuple[Box, tuple[float, float]]:
    """SAFE and RAIL for a frame of another size."""
    kx, ky = w / W, h / H
    return (SAFE[0] * kx, SAFE[1] * ky, SAFE[2] * kx, SAFE[3] * ky), (RAIL[0] * kx, RAIL[1] * ky)


def right_of(y1: float) -> float:
    """How far to the right may go something that ends at y1."""
    return RAIL[0] if y1 > RAIL[1] else SAFE[2]


def row(y1: float) -> tuple[float, float]:
    """(centre, width) of the widest line that ends at y1: beside the buttons the free part is not in the middle of the frame."""
    return (SAFE[0] + right_of(y1)) / 2, right_of(y1) - SAFE[0]


def hidden(box: Box, w: float = W, h: float = H, slack: float = 6) -> str | None:
    """What would cover this box, or None: "tabs" (above), "description" (below), "buttons" (right, lower half) or "edge" (the sides, which tall phones cut)."""
    (x0, y0, x1, y1), (rx, ry) = scaled(w, h)
    slack *= w / W
    if box[3] > y1 + slack:
        return "description"
    if box[1] < y0 - slack:
        return "tabs"
    if box[2] > rx + slack and box[3] > ry + slack:
        return "buttons"
    return "edge" if box[0] < x0 - slack or box[2] > x1 + slack else None


WHERE = {
    "description": f"the description of the app covers it: end above y {SAFE[3]}",
    "tabs": f"the tabs of the app cover it: begin under y {SAFE[1]}",
    "buttons": f"the like and comment buttons cover it: under y {RAIL[1]} end left of x {RAIL[0]}",
    "edge": f"tall phones cut the sides: stay between x {SAFE[0]} and {SAFE[2]}",
}


# ----------------------------------------------------------------------------- the interfaces, to look at
def interface(app: str, *, limits: bool = False) -> list[Any]:
    """The interface of an app as elements, for a frame of 1080x1920. A drawing of ours that shows the usual places, not a capture: the limits are the figures of ZONES.
    limits: also the part that is not free, tinted, and the edge of what the three leave free."""
    from vectorframes.elements import Ellipse, Group, Path, Rect, Text

    if app not in APPS:
        raise ValueError(f"no app {app!r}: choose among {', '.join(APPS)}")
    out: list[Any] = []
    font = "Inter, 'Helvetica Neue', Arial, sans-serif"

    def say(id: str, text: str, x: float, y: float, size: float = 40, weight: int = 600, align: str = "start", alpha: float = 1.0) -> None:
        for n, dx, fill, a in (("s", 2, "#000000", 0.45), ("", 0, "#ffffff", 1.0)):
            out.append(Text(f"{app}_{id}{n}", text=text, x=x + dx, y=y + dx, size=size, weight=weight, align=align, family=font, fill=fill, opacity=a * alpha))

    if limits:
        z = ZONES[app]
        red = {"fill": "#ff2d55", "opacity": 0.3}
        out += [Rect(f"{app}_z0", x=W / 2, y=z.top / 2, w=W, h=z.top, **red), Rect(f"{app}_z1", x=W / 2, y=(z.bottom + H) / 2, w=W, h=H - z.bottom, **red)]
        if z.left:
            out.append(Rect(f"{app}_z2", x=z.left / 2, y=(z.top + z.bottom) / 2, w=z.left, h=z.bottom - z.top, **red))
        out.append(Rect(f"{app}_z3", x=(z.right + W) / 2, y=(z.top + z.bottom) / 2, w=W - z.right, h=z.bottom - z.top, **red))
        if z.rail:
            out.append(Rect(f"{app}_z4", x=(z.rail[0] + z.right) / 2, y=(z.rail[1] + z.bottom) / 2, w=z.right - z.rail[0], h=z.bottom - z.rail[1], **red))
        x0, y0, x1, y1 = SAFE
        out.append(Path(f"{app}_free", d=f"M{x0} {y0}H{x1}V{RAIL[1]}H{RAIL[0]}V{y1}H{x0}Z", fill=None, stroke="#3dff9e", stroke_width=6))

    heart = "M0 34C-52 -4 -38 -40 -14 -36C-6 -35 -2 -30 0 -24C2 -30 6 -35 14 -36C38 -40 52 -4 0 34Z"
    talk = "M-38 -4C-38 -46 38 -46 38 -4C38 24 10 30 -8 28L-26 40L-24 20C-34 14 -38 6 -38 -4Z"
    share = "M4 -36L42 -2L4 32V12C-20 10 -32 20 -40 34C-38 2 -22 -14 4 -16Z"
    thumb = "M-36 -4H-20V34H-36ZM-14 -2L4 -38C16 -38 18 -28 14 -12H36C42 -12 42 -4 38 2L28 30C26 34 24 34 20 34H-14Z"
    save = "M-24 -36H24V38L0 18L-24 38Z"

    def button(id: str, d: str, y: float, note: str, x: float, turn: float = 0) -> None:
        out.append(Group(f"{app}_{id}", x=x, y=y, rotation=turn, children=[Path(f"{app}_{id}_e", d=d, fill="#000000", stroke="#000000", stroke_width=10, opacity=0.25), Path(f"{app}_{id}_p", d=d, fill="#ffffff")]))
        if note:
            say(f"{id}_n", note, x, y + 66, 30, 600, "middle")

    def disc(id: str, x: float, y: float, r: float) -> None:
        out.extend([Ellipse(f"{app}_{id}o", x=x, y=y, rx=r, fill="#ffffff"), Ellipse(f"{app}_{id}i", x=x, y=y, rx=r - 5, fill="#7d8590")])

    if app == "tiktok":
        say("t1", "Siguiendo", 420, 150, 44, 600, "middle", 0.75)
        say("t2", "Para ti", 660, 150, 44, 800, "middle")
        disc("me", 990, 860, 56)
        for k, (d, note) in enumerate(((heart, "128 K"), (talk, "2.340"), (save, "9.812"), (share, "4.105"))):
            button(f"b{k}", d, 1010 + 155 * k, note, 990)
        disc("song", 990, 1660, 46)
        say("who", "@tucuenta", 40, 1490, 44, 800)
        say("d1", "Descripción del video, con dos líneas", 40, 1556, 38, 500)
        say("d2", "de texto y sus #hashtags... más", 40, 1608, 38, 500)
        say("s", "♪ sonido original", 40, 1674, 36, 500)
        out.append(Rect(f"{app}_bar", x=W / 2, y=1830, w=W, h=180, fill="#000000", opacity=0.92))
        for k, name in enumerate(("Inicio", "Amigos", "+", "Mensajes", "Perfil")):
            say(f"m{k}", name, 108 + 216 * k, 1810, 58 if name == "+" else 32, 700, "middle")
    elif app == "reels":
        say("t1", "Reels", 48, 150, 56, 800)
        for k, (d, note) in enumerate(((heart, "128 K"), (talk, "2.340"), (share, "4.105"), (save, ""))):
            button(f"b{k}", d, 1080 + 150 * k, note, 1000)
        disc("song", 1000, 1690, 34)
        disc("me", 84, 1540, 40)
        say("who", "tucuenta  ·  Seguir", 144, 1540, 40, 700)
        say("d1", "Descripción del reel con sus #hashtags...", 48, 1616, 38, 500)
        say("s", "♪ tucuenta · Audio original", 48, 1684, 34, 500)
        out.append(Rect(f"{app}_bar", x=W / 2, y=1840, w=W, h=160, fill="#000000", opacity=0.92))
        for k in range(5):
            out.append(Ellipse(f"{app}_m{k}", x=108 + 216 * k, y=1822, rx=24, fill=None, stroke="#ffffff", stroke_width=6))
    else:
        say("t1", "Shorts", 48, 150, 56, 800)
        for k, (d, note, turn) in enumerate(((thumb, "128 K", 0), (thumb, "No gusta", 180), (talk, "2.340", 0), (share, "Compartir", 0))):
            button(f"b{k}", d, 960 + 160 * k, note, 985, turn)
        disc("song", 985, 1640, 46)
        disc("me", 84, 1580, 40)
        say("who", "@tucuenta", 144, 1580, 40, 700)
        out += [Rect(f"{app}_sub", x=520, y=1580, w=230, h=72, r=36, fill="#ffffff"), Text(f"{app}_subt", text="Suscribirse", x=520, y=1580, size=34, weight=700, family=font, fill="#111111")]
        say("d1", "Título del Short con sus #hashtags", 48, 1670, 40, 600)
        out.append(Rect(f"{app}_bar", x=W / 2, y=1835, w=W, h=170, fill="#000000", opacity=0.92))
        for k, name in enumerate(("Inicio", "Shorts", "+", "Suscrip.", "Tú")):
            say(f"m{k}", name, 108 + 216 * k, 1815, 58 if name == "+" else 32, 700, "middle")
    return out


def overlay_png(app: str, width: int = W, *, limits: bool = False) -> bytes:
    """The interface alone, on a transparent ground, to put over any frame of 9:16."""
    from vectorframes.preview import svg_png

    body = "".join(e.to_svg(0.0) for e in interface(app, limits=limits))
    return svg_png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>', width / W)


def dressed(picture: Any, app: str, *, limits: bool = False) -> Any:
    """A PIL picture as it is seen inside the app."""
    import io

    from PIL import Image

    if not vertical(*picture.size):
        raise ValueError(f"the picture is {picture.width}x{picture.height}: the interfaces go over vertical videos of 9:16")
    over = Image.open(io.BytesIO(overlay_png(app, picture.width, limits=limits))).convert("RGBA")
    base = picture.convert("RGBA")
    return Image.alpha_composite(base, over.resize(base.size)).convert("RGB")


def sheet(pictures: list[tuple[str, Any]], out: Any, *, apps: tuple[str, ...] = APPS, limits: bool = True, width: int = 330) -> Any:
    """One row for each app and one column for each moment: is a word covered?"""
    from PIL import Image, ImageDraw

    h = round(width * H / W)
    page = Image.new("RGB", (len(pictures) * (width + 10) + 10, len(apps) * (h + 38) + 10), "#111111")
    d = ImageDraw.Draw(page)
    for r, app in enumerate(apps):
        for c, (label, im) in enumerate(pictures):
            x, y = 10 + c * (width + 10), 10 + r * (h + 38)
            page.paste(dressed(im, app, limits=limits).resize((width, h), Image.Resampling.LANCZOS), (x, y))
            d.text((x + 4, y + h + 8), f"{ZONES[app].name}  {label}", fill="#dddddd")
    page.save(out)
    return out


def dress_video(src: Any, out: Any, app: str, *, limits: bool = False) -> Any:
    """A copy of an MP4 with the interface over it: to watch, never to publish."""
    import subprocess
    import tempfile
    from pathlib import Path as File

    from vectorframes.tools import require

    with tempfile.TemporaryDirectory() as tmp:
        png = File(tmp) / "over.png"
        png.write_bytes(overlay_png(app, W, limits=limits))
        subprocess.run([require("ffmpeg"), "-v", "error", "-y", "-i", str(src), "-i", str(png), "-filter_complex", f"[0:v]scale={W}:{H}[v];[v][1:v]overlay=0:0", "-c:v", "libx264", "-crf", "20",
                        "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True)
    return out


__all__ = ["APPS", "RAIL", "SAFE", "WHERE", "ZONES", "Zone", "dress_video", "dressed", "hidden", "interface", "overlay_png", "right_of", "row", "scaled", "sheet", "vertical"]
