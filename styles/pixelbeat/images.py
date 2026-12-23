"""The pictures of this style, for the README and for whoever has to draw with it. Run it after changing `vectorframes/pulse`:
python styles/pixelbeat/images.py"""

import io
import math
import sys
from pathlib import Path as File

import numpy as np
from PIL import Image

from vectorframes import Ellipse, Rect, dither, preview
from vectorframes.beats import load
from vectorframes.character import Character
from vectorframes.nature import bush, cloud, grass, ridge, tree
from vectorframes.project import project_look
from vectorframes.pulse import Camera, Canvas, Clock, Pulse, Song, ball, gear, hud, join, smooth_path
from vectorframes.svgfile import illustration, svg_text

HERE = File(__file__).parent
OUT, look = HERE / "images", project_look(HERE)


def side(images, gap=12, background="#ffffff"):
    im = Image.new("RGB", (sum(i.width for i in images) + gap * (len(images) - 1), images[0].height), background)
    x = 0
    for i in images:
        im.paste(i, (x, 0))
        x += i.width + gap
    return im


def materials():
    c = Canvas(720, 330, line=look.LINE).sky(look.SKY, centre=(360, 160), radius=480)
    cam = Camera((0, 0, 0), 0.0, 0.0, 26, lens=4000, centre=(360, 165))
    for i, (name, paint) in enumerate(look.MATERIALS.items()):
        x, y = -11.2 + i % 6 * 4.5, 2.6 - i // 6 * 5.6
        c.solids(join([ball(1.25, paint, seg=40, name="b").move(0, 0, 0.9), gear(12, 1.75, 0.6, paint, hole=0.9, name="g").turn("z", i * 0.2)]).turn("y", -0.35).turn("x", 0.3).move(x, y, 0), cam)
        px, py = cam.point(x, y - 2.35, 0)
        hud.write(c, name.upper(), px, py, look.THEME.paper, align="center")
    Image.fromarray(c.image()).resize((1440, 660), Image.Resampling.NEAREST).save(OUT / "materials.png", optimize=True)


def heart():
    """A soft body with a face, moved by the same list of events that would make it sound."""
    ck = Clock(100, 2)
    v = Pulse(ck, Song(ck, "curious", [(0, "all")]), theme=look.THEME, line=look.LINE)
    v.on("lub", [0, 2, 4, 6], "thump")
    v.on("dub", [0.5, 2.5, 4.5, 6.5], "bubble")
    shape = np.array([(0, 92), (-58, 48), (-92, -8), (-86, -58), (-46, -80), (0, -52), (48, -78), (88, -52), (90, -4), (56, 50)], float)

    @v.draw
    def picture(c, t):
        c.sky(look.SKIES["mint"], centre=(180, 320), radius=430)
        k = 1 + 0.10 * v.glow("lub", t, 0.12) + 0.05 * v.glow("dub", t, 0.1)
        for i, (x0, side_) in enumerate(((-34, -1), (30, 1))):                 # the two arteries, which push a drop at each beat
            pipe = [(180 + x0, 250), (180 + x0 + side_ * 14, 206), (180 + x0 + side_ * 62, 176), (180 + x0 + side_ * 130, 170), (180 + x0 + side_ * 230, 168)]
            line = smooth_path(pipe, 10, closed=False)
            c.stroke(line, look.LINE, width=24)
            c.stroke(line, ("#e8433f", "#58b2ec")[i], width=20)
            c.stroke(line, ("#ff9a80", "#b8e6ff")[i], width=5, dash=9, offset=v.count("lub", t) * 18 - 18 * math.exp(-v.since("lub", t) / 0.12))
        p = shape * np.array([k, 2 - k if k < 1 else 1 + (k - 1) * 0.5]) + (180, 330)
        c.shape(smooth_path(p, 9), look.MATERIALS["flesh"].ramp, round_=34)
        hit = v.since("lub", t)
        hud.face(c, 180, 330, mood="wow" if hit < 0.16 else "happy", size=1.7, gap=13)
        hud.wave(c, 180, 330, hit, reach=150, colour="#ffffff", life=0.5)
        hud.sparks(c, 180, 330, hit, n=16, reach=130, colour="#e8433f", seed=v.count("lub", t))

    v.gif(OUT / "heart.gif", width=360, end=ck.at(4), fps=20, colors=48)


def before_after():
    d = 2.0
    lea = Character("lea", x=640, y=960, size=1.25, body="woman_average", hair="curly", skin="#a8683f", top="hoodie", top_color="#d9553f", bottom_color="#22304a").feel("joyful").pose("wave")
    els = [Rect("sky", x=540, y=540, w=1080, h=1080, fill="#8fc7d9"), Ellipse("sun", x=800, y=250, rx=110, fill="#ffe08a"), cloud("c1", 380, x=300, y=230), ridge("far", "#7fa8b8", height=300, seed=3, y=640), ridge("near", "#5f9a7a", height=220, seed=8, y=760),
           Rect("floor", x=540, y=980, w=1080, h=260, fill="#4f8f52"), tree("t1", "round", 620, x=250, y=940), bush("b", 260, flowers="#f2c14e", x=920, y=970), grass("g", 1080, x=540, y=1080), lea.element(d)]
    svg = svg_text(illustration(*els, width=1080, height=1080, duration=d), 1.0)
    a = np.asarray(Image.open(io.BytesIO(preview.svg_png(svg, 1))).convert("RGB"))
    f = dither.Ditherer([a], colors=32, pixel=6)
    small = Image.fromarray(f(a))
    small.save(OUT / "valley_dither.png", optimize=True)                       # 180x180: whoever shows it scales it by whole numbers
    Image.fromarray(a).resize((540, 540), Image.LANCZOS).save(OUT / "valley.jpg", quality=88)


def disc():
    v = load(HERE.parents[1] / "projects" / "disco-duro" / "video.py")
    at = v.clock.at
    side([v.image(at(b), 1) for b in (0, 17.05, 25.05, 33.5, 45.02)]).save(OUT / "short.png", optimize=True)
    v.gif(OUT / "disco_bits.gif", start=at(40), end=at(44), width=360, fps=100 / 6, colors=64)
    v.gif(OUT / "disco_spin.gif", start=at(48), end=at(56), width=360, fps=100 / 6, colors=64)


def machines():
    v = load(HERE.parents[1] / "examples" / "machines.py")
    for name, a, b in (("engranajes", 1, 7), ("cadena", 9, 15), ("motor", 16.5, 23.5), ("capas", 24, 32.5), ("rayos_x", 33.5, 46.5)):
        v.gif(OUT / f"{name}.gif", start=v.clock.at(a), end=v.clock.at(b), width=360, fps=12.5, colors=48)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in (materials, heart, before_after, disc, machines):
        if not sys.argv[1:] or f.__name__ in sys.argv[1:]:
            f()
    print("\n".join(f"{p.name} {p.stat().st_size // 1024} KB" for p in sorted(OUT.glob("*"))))
