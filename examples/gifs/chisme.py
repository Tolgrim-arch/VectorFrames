"""Gossip: one tells, the other cannot believe it, and a neighbour listens from the bush.
    python -m vectorframes gif examples/gifs/chisme.py"""

from pathlib import Path as File

from vectorframes import Group, Path, keys
from vectorframes.faces import Face
from vectorframes.nature import bush
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vecinos")
W, H, FLOOR, SECONDS = 1080, 1350, 1200, 6.0
place = Group("place", y=-330, children=look.street()[:-1])
hedge = look.paint("hedge", bush("h1", 420, x=540, y=1100, color="#7f8f62", seed=5))
pepe = look.person("pepe", 540, keys((0, 1640), (1.5, 1640), (1.95, 1470, "back_out"), (4.7, 1470), (4.95, 1640, "in")), 0.95, body="man_slim", hair="crew", hair_color="#8d8780", skin="#e6ab84", top="sweater", top_color="#c9805a", face=Face(eyes="round", iris="#4f7390", brows="bushy", nose="aquiline", mouth="line", skull="long"))
pepe.feel("curious").feel("surprised", at=3.2).feel("flustered", at=4.1).gaze(-1, 0.2, at=1.9).gaze(1, 0.2, at=2.7).gaze(0, 0, at=4.1)
bea = look.person("bea", 285, FLOOR, 1.22, body="woman_average", hair="braid_shoulder", fringe="swept", hair_color="#2b2a30", skin="#d99e78", top="sweater", top_color="#b0564a", bottom_color="#5a4a50", shoes="flats", accent="#e2b45a", turn=0.55,
                  face=Face(eyes="cat", iris="#a8662c", lashes="wing", brows="arched", nose="upturned", mouth="lips", lips="#a83c4c", skull="oval"))
lola = look.person("lola", 800, FLOOR + 16, 1.22, body="woman_big", hair="bob", fringe="uneven", hair_color="#c4803a", skin="#f0c0a0", top="tee", top_color="#5f7f78", bottom_color="#46566e", shoes="sneakers", shoe_color="#ece0cc", turn=-0.55,
                   face=Face(eyes="round", iris="#4f7f74", lashes="upper", brows="thin", nose="button", mouth="full", skull="round"))
whisper = ((9, 3, "relaxed"), (40, 128, "open"))
bea.feel("arrogant").feel("flirty", at=0.9).feel("proud", at=3.3).feel("laugh", at=4.2).feel("arrogant", at=5.6).gaze(0.9, 0).pose("rest").pose(whisper, at=0.3).pose("explain", at=1.9).pose("hips", at=3.2).pose("rest", at=5.5).talk(0.5, 3.0)
lola.feel("curious").feel("surprised", at=1.8).feel("scared", at=2.6).feel("laugh", at=4.0).feel("curious", at=5.6).gaze(-0.9, 0).pose("rest").pose("despair", at=2.6).pose("rest", at=3.9)
lola.jump(at=4.1, height=36, times=1)
composition = illustration(place, Group("hidden", children=[pepe.element(SECONDS)], clip=Path("hidden_c", d="M0 0H1080V1060H0Z")), hedge, bea.element(SECONDS), lola.element(SECONDS), width=W, height=H, background=look.AIR, duration=SECONDS)
