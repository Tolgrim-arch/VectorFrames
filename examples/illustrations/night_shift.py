"""An interior at night with one source of light: the screen. The face is where the light, the contrast and the lines of the room meet. `python -m vectorframes draw examples/illustrations/night_shift.py --of dev`"""

from vectorframes import Ellipse, Gradient, Group, Path, Rect
from vectorframes.character import Character
from vectorframes.colour import light, mix
from vectorframes.drawing import glow, soft
from vectorframes.faces import Face
from vectorframes.particles import drift
from vectorframes.space import Space
from vectorframes.svgfile import illustration

W, H, SECONDS = 1080, 1350, 6.0
WALL, FLOOR, DESK, SCREEN = "#3b3f63", "#3a2b3f", "#6b4558", "#8fe0d8"
sp = Space(W, H, horizon=560, eye=1.45, light="right")
back = 4.6
wall = lambda u, v: (u, v, back)
room = sp.room("room", 4.4, 2.9, back, WALL, FLOOR, ceiling="#2b2e4d", skirting="#4d5078")
window = sp.opening("window", wall, -1.75, 1.05, 1.35, 1.45, Gradient(("#141a3c", "#3a3f78", "#80608a")), "#5b5f8c", (2, 2))
mx, my, m = sp.at(-0.72, back, 2.2)
moon = Ellipse("moon", x=mx, y=my, rx=m * 0.13, fill="#f7edcf")
city = Path("city", d="".join(sp.outline([wall(x, 1.05), wall(x + w, 1.05), wall(x + w, 1.05 + h), wall(x, 1.05 + h)]) for x, w, h in ((-1.75, 0.28, 0.42), (-1.47, 0.2, 0.62), (-1.2, 0.3, 0.33), (-0.88, 0.22, 0.55), (-0.66, 0.26, 0.38))), fill="#1a1f42")
shelf = [sp.box("shelf", 1.25, back - 0.3, 1.3, 0.06, 0.28, "#5a3c50", y=1.75), *[sp.box(f"book{i}", 0.75 + i * 0.13, back - 0.28, 0.1, h, 0.2, c, y=1.81) for i, (h, c) in enumerate(((0.34, "#d9573f"), (0.29, "#e0a030"), (0.36, "#3f7f86"), (0.31, "#8a6bb0"), (0.33, "#c9cdd2")))]]
rug = sp.floor("rug", -1.5, 1.5, 2.1, 3.9, "#5b3f6b")
x, y, m = sp.at(0.05, 3.25)
dev = Character("dev", body="man_average", face=Face(eyes="small", iris="#4a3426", brows="soft", nose="wide", mouth="brush", skull="oval"), x=x, y=y, size=m * 1.62 / 660, hair="curly", hair_color="#2b1d2b", skin=mix("#a5683f", SCREEN, 0.1), top="hoodie", top_color="#c4553d", extras=("glasses", "headphones"), accent="#e8b04a", sun=90, seed=4)
dev.feel("tired", look=(-0.15, 0.7)).feel("surprised", at=2.0, look=(-0.15, 0.6)).feel("happy", at=3.2, look=(0, 0.3)).pose("offer").pose("cheer", at=3.2)
desk = [sp.box("top", 0, 2.35, 2.2, 0.07, 0.72, DESK, y=0.72, shadow=False), sp.box("leg1", -1.0, 2.4, 0.08, 0.72, 0.6, DESK), sp.box("leg2", 1.0, 2.4, 0.08, 0.72, 0.6, DESK)]
dx, dy, dm = sp.at(-0.1, 2.55, 0.79)
laptop = Group("laptop", x=dx, y=dy, children=[Path("lid", d=soft([(-0.21 * dm, -0.27 * dm), (0.21 * dm, -0.27 * dm), (0.24 * dm, 0), (-0.24 * dm, 0)], 10), fill="#23263f"), Ellipse("mark", y=-0.13 * dm, rx=0.025 * dm, fill=SCREEN)])
cx, cy, cm = sp.at(0.62, 2.55, 0.79)
mug = Group("mug", x=cx, y=cy, children=[Path("ear", d=f"M{0.05 * cm} {-0.09 * cm}q{0.06 * cm} 0 {0.05 * cm} {0.04 * cm}t{-0.05 * cm} {0.03 * cm}", fill=None, stroke="#e8b04a", stroke_width=0.016 * cm), Path("cup", d=soft([(-0.055 * cm, -0.12 * cm), (0.055 * cm, -0.12 * cm), (0.05 * cm, 0), (-0.05 * cm, 0)], 8), fill="#e8b04a")])
shine = [glow("spill", 520, SCREEN, x=dx, y=dy - 200, strength=0.2), glow("warm", 300, "#ffd9a0", x=mx, y=my, strength=0.25)]
dark = Rect("vignette", x=W / 2, y=H / 2, w=W, h=H, fill=Gradient(((0, "#10122a", 0), (0.62, "#10122a", 0), (1, "#10122a", 0.72)), radial=True, center=(0.5, 0.48)))
composition = illustration(room, window, moon, city, *shelf, rug, shine[1], dev.element(SECONDS), shine[0], *desk, laptop, mug, drift("motes", W, H, n=22, fall=-9, size=4, color=light(SCREEN, 0.5), opacity=0.45, seed=6), dark,
                           width=W, height=H, background="#1d2040", duration=SECONDS)
