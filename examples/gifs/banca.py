"""Waiting for a message on a bench: seated, bored, it arrives, up and a jump.
    python -m vectorframes gif examples/gifs/banca.py"""

from pathlib import Path as File

from vectorframes import Group, Path, Rect, Text, keys
from vectorframes.colour import shadow
from vectorframes.drawing import contact, leaf, soft
from vectorframes.faces import Face
from vectorframes.nature import tree
from vectorframes.particles import confetti, drift
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vecinos")
W, H, FLOOR, SECONDS, PING = 1080, 1350, 1200, 6.0, 2.0
WOOD = "#a8714e"
park = [look.sky(), look.hills(y=560), look.hills("hills2", y=760, color="#8f9a6e"), Rect("grass", x=W / 2, y=1200, w=W, h=340, fill="#b9b07c"), Rect("path", x=W / 2, y=1240, w=W, h=220, fill=look.PALETTE["ground"]), look.paint("trees", tree("t1", height=860, color="#c98a4e", x=930, y=1090), tree("t2", height=620, color="#b5703f", x=90, y=1060, seed=3))]
plank = lambda t, u: soft([(200, t), (740, t - 3), (742, u), (198, u + 2)], 5)
bench = Group("bench", children=[contact("bench_c", 600, x=470, y=1196), look.paint("bench_p", Path("legs", d=soft([(236, 690), (264, 690), (272, 1192), (232, 1192)], 4) + soft([(680, 690), (708, 690), (716, 1192), (676, 1192)], 4), fill="#4b4a50"), Path("backr", d=plank(700, 748) + plank(766, 814) + plank(832, 880), fill=shadow(WOOD, 0.12)), Path("seat", d=plank(936, 984), fill=WOOD))])
phone = Group("phone", rotation=8, children=[Path("ph", d=soft([(-24, -44), (24, -44), (24, 40), (-24, 40)], 8), fill="#33323e"), Path("ph_s", d=soft([(-18, -36), (18, -36), (18, 30), (-18, 30)], 4), fill="#bfe0dc")])
mia = look.person("mia", 430, FLOOR, 1.18, body="woman_slim", hair="long", fringe="hime", hair_color="#6d4a36", skin="#f3cdb0", top="hoodie", top_color="#7f9a94", bottom_color="#7a4a56", shoes="boots", shoe_color="#4a3532", accent="#e2b45a", held=phone, seed=2,
                  face=Face(eyes="round", iris="#6b3f2a", lashes="upper", brows="thin", nose="button", mouth="small", skull="oval", blush_style="circles", blush=0.6))
reads = ((14, -40, "relaxed"), (-6, 104, "hold"))
mia.sit(height=265).stand(at=3.0).jump(at=3.6, height=120, times=2).feel("tired").feel("surprised", at=PING + 0.1).feel("blushing", at=2.7).feel("joyful", at=3.5).gaze(0.7, 0.6)
mia.pose(reads).pose(((40, 150, "open"), (-6, 112, "hold")), at=PING + 0.1).pose("cheer", at=3.7)
bubble = Group("bubble", x=700, y=430, children=[look.paint("bub", Path("bub_p", d=soft([(-190, -90), (190, -90), (190, 70), (-60, 70), (-130, 130), (-120, 70), (-190, 70)], 26), fill="#f8efdf")), Text("bub_t", text="¡Dijo que sí!", y=-10, size=58, weight=800, fill=look.INK)]).scale(keys((PING, 0), (PING + 0.3, 1, "back_out"), (3.4, 1), (3.6, 0, "in")))
leaves = drift("leaves", W, 1150, make=lambda i, n: Path(i, d=leaf(44, 22, 6), rotation=40 * n, fill=("#c98a4e", "#b5563f", "#d9b45a")[n % 3]), n=12, fall=95, opacity=1.0, seed=4)
composition = illustration(*park, bench, leaves, mia.element(SECONDS), bubble, confetti("yes", 3.9, x=430, y=760, n=40, power=1700), width=W, height=H, background=look.AIR, duration=SECONDS)
