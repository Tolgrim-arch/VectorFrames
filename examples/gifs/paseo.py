"""Two neighbours stroll and talk: they walk on the spot and the street goes by. The loop closes because ground, houses and steps end where they began.
    python -m vectorframes gif examples/gifs/paseo.py"""

from pathlib import Path as File

from vectorframes import Group, Path, Rect, keys
from vectorframes.colour import shadow
from vectorframes.drawing import soft
from vectorframes.faces import Face
from vectorframes.nature import bush, tree
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vecinos")
W, H, FLOOR, SECONDS, SPEED = 1080, 1350, 1190, 3.6, 300
back = lambda far: keys((0, 0), (SECONDS, -far, "linear"))


def strip(id, period, make):
    """The same things three times in a row, moving exactly one period."""
    return Group(id, x=back(period), children=[Group(f"{id}{k}", x=k * period, children=make(f"{id}{k}")) for k in range(3)])


street = [look.sky(), look.hills(y=640), strip("far", 540, lambda i: [look.house(f"{i}a", 20, 250, 560, look.WALLS[0], base=1090), look.house(f"{i}b", 300, 200, 690, look.WALLS[3], base=1090)]),
          Rect("ground", x=W / 2, y=1230, w=W, h=300, fill=look.PALETTE["ground"]), Rect("kerb", x=W / 2, y=1092, w=W, h=16, fill=shadow(look.PALETTE["ground"], 0.25)),
          strip("near", 1080, lambda i: [look.paint(f"{i}g", tree(f"{i}t", height=640, color="#8a9a62", x=250, y=1100), bush(f"{i}s", 240, x=800, y=1100, color="#7f8f62", seed=2)),
                                         *[Path(f"{i}c{k}", d=soft([(x, y), (x + w, y - 2), (x + w - 14, y + 11), (x + 10, y + 12)], 5), fill=shadow(look.PALETTE["ground"], 0.2)) for k, (x, y, w) in enumerate(((90, 1170, 90), (420, 1262, 120), (700, 1150, 70), (930, 1300, 110)))]])]
ana = look.person("ana", 360, FLOOR, 1.12, body="woman_curvy", hair="ponytail", fringe="curtain", hair_color="#8a4a2c", skin="#f0c0a0", top="tee", top_color="#d9b45a", bottom_color="#46566e", shoes="sneakers", shoe_color="#ece0cc", accent="#5f7f78",
                  face=Face(eyes="almond", iris="#4f7f74", lashes="upper", brows="arched", nose="button", mouth="full", skull="heart"))
beto = look.person("beto", 745, FLOOR + 34, 1.16, body="man_big", hair="curly", hair_color="#3a2a26", skin="#a8714e", top="hoodie", top_color="#5f7f78", bottom_color="#5a4a50", shoes="boots", shoe_color="#4a3532", accent="#e2b45a", extras=("backpack",),
                   face=Face(eyes="round", iris="#6b3f2a", brows="thick", nose="wide", mouth="broad", skull="round"), seed=4)
ana.walk(until=SECONDS, speed=SPEED).feel("happy").feel("laugh", at=2.2).feel("happy", at=3.3).gaze(0.8, 0).talk(0.2, 1.7)
beto.walk(until=SECONDS, speed=SPEED).feel("curious").feel("surprised", at=1.4).feel("laugh", at=2.1).feel("curious", at=3.35).gaze(-0.8, 0)
beto.turn = 0.3
composition = illustration(*street, ana.element(SECONDS), beto.element(SECONDS), width=W, height=H, background=look.AIR, duration=SECONDS)
