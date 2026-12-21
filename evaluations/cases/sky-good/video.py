"""Composition of sky-good. storyboard.md drives timing; look.py holds the pieces."""

from pathlib import Path

from vectorframes import Rect, Storyboard, keys
from vectorframes.project import project_audio, project_look, project_words

HERE = Path(__file__).parent
look = project_look(HERE)
words = project_words(HERE)
board = Storyboard.load(HERE / "storyboard.md", words)


@board.scene("sin-aire")
def no_air(s):
    t = s.T("Incluso")
    ray = look.ray("ray", "M850 300L330 1290", look.PALETTE["lit"], t, 0.12, width=4)
    ray.opacity = keys((t + 0.4, 0.9), (t + 1.3, 0, "out"))
    return [look.void(), look.stars(), ray, look.sun(), look.plain()]


@board.scene("aire")
def air(s):
    d = s.duration
    sky = look.air(opacity=1.0)
    sky.y = keys((0, look.HORIZON * 1.35), (d * 0.8, look.HORIZON / 2, "smooth"))
    soft = look.plain("plain2", soft=0.9)
    soft.opacity = keys((d * 0.2, 0), (d * 0.8, 1, "linear"))
    return [look.void(), look.stars(), sky, look.sun(halo=keys((0, 0), (d * 0.8, 0.5, "linear"))), look.plain(), soft]


@board.scene("dentro")
def inside(s):
    t = s.T("El azul")
    bg = Rect("bg", x=540, y=960, w=3240, h=1920, fill=look.Gradient(("#dfeaf0", "#a9cbe0"), angle=90))
    blue = [look.ray(f"b{i}", look.bounces(i), look.PALETTE["scattered"], t + 0.22 * i, 1.1, width=6) for i in range(10)]
    return [bg, look.molecules(), look.ray("red", "M1000 60L120 1560", look.PALETTE["direct"], 0.15, 0.25, width=12), *blue]


@board.scene("arriba")
def above(s):
    paths = ["M-40 200L300 1000", "M420 -40L330 960", "M1100 700L400 1010", "M760 -40L380 980"]
    rays = [look.ray(f"r{i}", d, "#e8f1f7", 0.3 + 0.5 * i, 0.3, width=5, opacity=0.8) for i, d in enumerate(paths)]
    return [look.air(), *rays, look.plain(soft=0.9)]


@board.scene("ocaso")
def dusk(s):
    d = s.duration
    warm = look.air("warm", top="#51688c", low="#efb48a")
    warm.opacity = keys((0, 0), (d * 0.55, 1, "linear"))
    sun = look.sun(x=760, y=keys((0, 420), (d * 0.75, 1200, "smooth")), r=190, color=look.PALETTE["direct"], halo=0.35)
    sun.scale(keys((0, 0.35), (d * 0.75, 1, "smooth")))
    dark = look.plain("plain2", soft=0.9, color="#6d5560", shadow="#2b2433")
    dark.opacity = keys((0, 0), (d * 0.6, 1, "linear"))
    return [look.air(), warm, sun, look.plain(soft=0.9), dark]


composition = board.build(captions=look.CAPTIONS, caption_options=look.CAPTION_OPTIONS, text_style=look.TEXT_STYLE)
composition.audio = project_audio(HERE)
