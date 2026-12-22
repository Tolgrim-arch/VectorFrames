"""He runs, the bus leaves, and there is nobody to shout at.
    python -m vectorframes gif examples/gifs/bus.py"""

from pathlib import Path as File

from vectorframes import Ellipse, Group, Path, keys, loop
from vectorframes.colour import light, shadow
from vectorframes.drawing import contact, soft
from vectorframes.faces import Face
from vectorframes.particles import dust
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vecinos")
W, H, FLOOR, SECONDS, GOES = 1080, 1350, 1210, 6.0, 0.9
RED, DARK = "#b0564a", "#3a3a48"
place = Group("place", y=-330, children=look.street())
wheel = lambda id, x: Group(id, x=x, y=-10, rotation=keys((GOES, 0), (GOES + 2.2, 900, "in")), children=[Ellipse(f"{id}_t", rx=66, fill=DARK), Ellipse(f"{id}_r", rx=30, fill="#cfc4b2"), Path(f"{id}_k", d="M-26 -4H26V4H-26ZM-4 -26H4V26H-4Z", fill=DARK)])
box = lambda a, b, t, u, r=10: soft([(a, t), (b, t), (b, u), (a, u)], r)
body = look.paint("body", Path("b_f", d=box(-420, 420, -520, -10, 44), fill=RED), Path("b_s", d=box(-420, 420, -150, -10, 30), fill=shadow(RED, 0.25)), Path("b_l", d=box(-420, 420, -196, -172, 3), fill="#f0dcb8"),
                  Path("b_w", d="".join(box(x, x + 130, -450, -270, 14) for x in (-380, -226, -72, 82)), fill=light("#8fb0b4", 0.3)), Path("b_d", d=box(250, 372, -450, -40, 10), fill=light("#8fb0b4", 0.15)), Path("b_e", d=box(306, 316, -450, -40, 1), fill=shadow(RED, 0.4)))
bus = Group("bus", x=keys((0, 640), (GOES, 640), (GOES + 1.7, 1640, "in")), y=1120, children=[contact("bus_c", 860, y=54), Group("shake", y=loop((0, 0), (0.09, -4), (0.18, 0)), children=[body]), wheel("w1", -250), wheel("w2", 190)])
ivan = look.person("ivan", -140, FLOOR, 1.14, body="man_average", hair="quiff", hair_color="#54423c", skin="#e6ab84", top="jacket", top_color="#d9b45a", bottom_color="#46566e", shoes="sneakers", shoe_color="#ece0cc", accent="#7a4a56",
                   face=Face(eyes="oval", iris="#6b3f2a", brows="thick", nose="triangle", mouth="broad", skull="square"))
ivan.walk(560, at=0, until=2.1, run=True).feel("worried").feel("scared", at=1.2).feel("surprised", at=2.2).feel("sad", at=2.9).feel("furious", at=3.6).gaze(0.9, 0).gaze(0, 0, at=3.4)
ivan.pose("rest").pose(((9, 3, "relaxed"), (60, 150, "open")), at=2.0).pose("despair", at=2.8).pose("cheer", at=3.6).jump(at=3.8, height=70, times=2)
composition = illustration(place, bus, dust("puff", GOES + 0.1, x=250, y=1165, w=420, n=14, dur=1.3), ivan.element(SECONDS), width=W, height=H, background=look.AIR, duration=SECONDS)
