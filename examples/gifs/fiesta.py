"""Three neighbours dance under the lanterns, on the beat. It repeats without a jump: the beats of the loop are even.
    python -m vectorframes gif examples/gifs/fiesta.py"""

from pathlib import Path as File

from vectorframes import Gradient, Group, Path, Rect, loop
from vectorframes.colour import haze, shadow
from vectorframes.drawing import glow, soft, tube
from vectorframes.faces import Face
from vectorframes.particles import drift
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vecinos")
W, H, FLOOR, BEAT = 1080, 1350, 1180, 0.45
SECONDS = 8 * BEAT
NIGHT = "#3c4460"
sky = Rect("sky", x=W / 2, y=H / 2, w=W, h=H, fill=Gradient((NIGHT, "#8a7690", "#cf9a84"), angle=90))
houses = Group("houses", children=[look.house(f"n{k}", x, w, top, haze(c, "#6a6480", 0.55), base=1080, far=0) for k, (x, w, top, c) in enumerate(((-60, 380, 520, "#7f94a0"), (350, 300, 640, "#c9806a"), (680, 460, 470, "#8fa58f")))])
floor = Group("floor", children=[Rect("fl", x=W / 2, y=1220, w=W, h=290, fill="#a07c78"), Rect("kb", x=W / 2, y=1080, w=W, h=16, fill=shadow("#a07c78", 0.3))])


def lantern(id, x, y, color, side):
    paper = look.paint(f"{id}_p", Path(f"{id}_b", d=soft([(-40, 40), (40, 40), (54, 90), (40, 142), (-40, 142), (-54, 90)], 14), fill=color), Path(f"{id}_c", d="M-26 30H26V44H-26ZM-26 138H26V152H-26Z", fill="#7a3f38"))
    return Group(id, x=x, y=y, rotation=loop((0, -5 * side), (2 * BEAT, 5 * side, "sine_in_out"), (4 * BEAT, -5 * side, "sine_in_out")), children=[glow(f"{id}_g", 190, "#ffcf7d", y=90, strength=0.45), Path(f"{id}_s", d="M0 -6V36", fill=None, stroke="#2f3046", stroke_width=4), paper])


wire = Path("wire", d=tube([(-20, 90), (270, 190), (560, 210), (840, 180), (1100, 80)], (5, 5)), fill="#2f3046")
lights = [lantern(f"l{k}", x, y, c, 1 if k % 2 else -1) for k, (x, y, c) in enumerate(((130, 146, "#f0b65a"), (400, 206, "#d9705a"), (680, 206, "#f0b65a"), (950, 142, "#8fb08a")))]


def party(p, moves, first=0.0):
    p.dance(at=-first, beat=BEAT)
    for n in range(8):
        p.pose(moves[n % len(moves)], at=0 if n == 0 else n * BEAT - 0.16)
    return p.pose(moves[0], at=SECONDS - 0.4)


rosa = look.person("rosa", 215, FLOOR, 0.98, body="woman_big", hair="bun", fringe="straight", hair_color="#3a2a26", skin="#c98d68", top="dress", top_color="#c04f45", accent="#e2b45a", extras=("earrings",), face=Face(eyes="almond", iris="#6b3f2a", lashes="both", brows="arched", nose="button", mouth="lips", lips="#a8323c", skull="round"))
gil = look.person("gil", 555, FLOOR + 50, 1.04, body="man_slim", hair="spiky", hair_color="#c4703a", skin="#f3cdb0", top="shirt", top_color="#6f9a94", bottom="wide", bottom_color="#3e4654", shoes="sneakers", shoe_color="#ece0cc", extras=("freckles",), face=Face(eyes="round", iris="#4f7f74", brows="thick", nose="pointed", mouth="broad", skull="long"))
noa = look.person("noa", 885, FLOOR + 6, 1.02, body="woman_curvy", hair="pigtails_ball", fringe="hime", hair_color="#4a3a5a", skin="#8a573d", top="tee", top_color="#e2b45a", bottom_color="#7a4a56", shoes="boots", shoe_color="#3a2f35", accent="#d9705a", face=Face(eyes="cat", iris="#a8662c", lashes="wing", brows="thin", nose="upturned", mouth="full", skull="heart"))
party(rosa, [((52, 112, "open"), (40, -60, "fist")), ((40, -60, "fist"), (40, 128, "open"))]).feel("joyful").feel("laugh", at=1.8).feel("joyful", at=3.2)
party(gil, ["cheer", ((34, 96, "open"), (34, 96, "open"))], BEAT).feel("laugh").feel("proud", at=1.35).feel("laugh", at=2.7)
party(noa, [((52, -38, "fist"), (60, 170, "point")), ((60, 170, "point"), (52, -38, "fist"))]).feel("flirty").feel("happy", at=1.0).feel("flirty", at=3.1)
composition = illustration(sky, houses, floor, wire, *lights, rosa.element(SECONDS), noa.element(SECONDS), gil.element(SECONDS), drift("dots", W, H, n=22, color="#ffe2a0", size=6, fall=0, opacity=0.7), width=W, height=H, background=NIGHT, duration=SECONDS)
