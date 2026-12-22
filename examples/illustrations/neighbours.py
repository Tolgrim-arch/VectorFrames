"""Eight neighbours, one of each body, with eight faces: what makes people different is the outline and the pieces of the face, not the colour of the shirt.
    python -m vectorframes draw examples/illustrations/neighbours.py --at 1.2"""

from vectorframes import Gradient, Group, Path, Rect
from vectorframes.colour import haze, light, shadow
from vectorframes.drawing import curve, soft
from vectorframes.faces import Face
from vectorframes.nature import bush
from vectorframes.painted import Painted
from vectorframes.svgfile import illustration

W, H, SECONDS, FLOOR = 2400, 1130, 6.0, 1190
AIR = "#f3dcc0"

sky = Rect("sky", x=W / 2, y=H / 2, w=W, h=H, fill=Gradient(("#f0c9a4", AIR), angle=90))
hills = Path("hills", d=curve([(-50, 700, "corner"), (300, 560), (760, 640), (1240, 500), (1700, 620), (2150, 520), (2450, 640, "corner"), (2450, 1000, "corner"), (-50, 1000, "corner")]), fill=haze("#c98a6e", AIR, 0.5))
house = lambda i, x, w, top, c: Group(i, children=[Path(f"{i}_w", d=soft([(x, top), (x + w, top), (x + w, 1080), (x, 1080)], 4), fill=c), Path(f"{i}_s", d=soft([(x + w * 0.7, top), (x + w, top), (x + w, 1080), (x + w * 0.7, 1080)], 2), fill=shadow(c, 0.16)),
                                                Path(f"{i}_r", d=soft([(x - 16, top - 26), (x + w + 16, top - 26), (x + w + 8, top + 12), (x - 8, top + 12)], 4), fill=shadow(c, 0.4)),
                                                *[Path(f"{i}_v{k}", d=soft([(x + w * u, top + 70), (x + w * u + 54, top + 70), (x + w * u + 54, top + 160), (x + w * u, top + 160)], 5), fill=light(AIR, 0.3)) for k, u in enumerate((0.12, 0.42, 0.76))]])
street = Group("street", children=[house("h1", -60, 520, 430, haze("#7f94a0", AIR, 0.35)), house("h2", 560, 380, 540, haze("#8fa58f", AIR, 0.4)), house("h3", 1420, 420, 470, haze("#c9806a", AIR, 0.4)), house("h4", 1880, 460, 560, haze("#d9b06a", AIR, 0.35))])
floor = Group("floor", children=[Rect("ground", x=W / 2, y=1215, w=W, h=280, fill="#d3a383"), Rect("kerb", x=W / 2, y=1082, w=W, h=16, fill="#b98268")])
green = Group("green", finish="gouache", children=[bush("b1", 230, x=30, y=1086, color="#7f8f62"), bush("b2", 260, x=1190, y=1086, color="#7f8f62"), bush("b3", 220, x=2380, y=1086, color="#7f8f62")])


def someone(id: str, x: float, size: float = 1.12, **look) -> Painted:
    return Painted(id, x=x, y=FLOOR + 24 * (id in ("rosa", "bea", "noa", "tomas")), size=size, **look)


people = [
    someone("tomas", 180, body="man_slim", hair="quiff", hair_color="#54423c", skin="#f0c0a0", top="shirt", top_color="#7f9a96", bottom_color="#5a4a50", shoes="boots", shoe_color="#4a3532", turn=0.4,
            face=Face(eyes="sharp", iris="#4f7390", brows="wedge", nose="aquiline", mouth="line", skull="long")).pose("hips").feel("thinking").feel("happy", at=3),
    someone("rosa", 465, body="woman_big", hair="bun", hair_color="#3a2a26", skin="#c98d68", top="dress", top_color="#b0564a", accent="#e2b45a", shoes="flats", extras=("earrings",), turn=0.2,
            face=Face(eyes="almond", iris="#6b3f2a", lashes="upper", lid="#a0584a", brows="arched", nose="button", mouth="full", lips="#a83c3c", skull="wide")).feel("happy").pose("think"),
    someone("marcos", 790, body="man_strong", hair="crew", hair_color="#2b2a30", skin="#8a573d", top="tee", top_color="#d9b45a", bottom_color="#46566e", shoes="sneakers", shoe_color="#ece0cc",
            face=Face(eyes="half", iris="#33231f", brows="thick", nose="wide", mouth="broad", skull="square")).pose("hips").feel("proud"),
    someone("noa", 1085, body="woman_slim", hair="blunt", hair_color="#c9785a", tips="#8f3f4a", skin="#f3cdb0", top="sweater", top_color="#5f7f78", bottom="shorts", bottom_color="#6b4a3a", shoes="boots", shoe_color="#6b3f36", extras=("mole",), turn=-0.3,
            face=Face(eyes="ringed", iris_style="flat", iris="#4f7390", lashes="flick", brows="thin", nose="pointed", mouth="small", skull="round")).pose("point_up", at=1.6).feel("neutral").feel("surprised", at=1.6),
    someone("pepe", 1360, body="man_big", hair="none", hair_color="#8d8780", skin="#e6ab84", top="sweater", top_color="#c9805a", bottom_color="#4b4a50", shoes="flats", extras=("beard",),
            face=Face(eyes="dot", brows="bushy", nose="wide", nose_color="#c9705a", mouth="brush", skull="wide", blush=0.9)).feel("happy"),
    someone("bea", 1640, body="woman_curvy", hair="parted", hair_color="#4a3a44", skin="#a8714e", top="tee", top_color="#e8d6b8", bottom_color="#7a4a56", shoes="flats", turn=0.35,
            face=Face(eyes="cat", iris="#c98a2e", lashes="wing", liner=1.4, lid="#7a5a86", brows="thin", nose="upturned", mouth="lips", lips="#8f3a4a", skull="heart")).pose("hips").feel("sceptic").feel("happy", at=3.4),
    someone("gil", 1930, body="man_average", hair="spiky", hair_color="#8a4a2c", skin="#f0c0a0", top="jacket", top_color="#5a6a78", bottom="wide", bottom_color="#3e4654", shoes="sneakers", shoe_color="#e8dcc8", extras=("freckles",), turn=-0.3,
            face=Face(eyes="joined", iris_style="pupil", brows="short", nose="triangle", mouth="broad", skull="oval")).pose("phone").feel("happy"),
    someone("lola", 2220, body="woman_average", hair="shag", hair_color="#6d4a36", skin="#d99e78", top="coat", top_color="#7a8a5c", bottom_color="#5a4a50", shoes="boots", shoe_color="#4a3532", extras=("scarf",), accent="#c9663e", turn=-0.5,
            face=Face(eyes="droopy", iris_style="split", iris="#6f7f45", lashes="both", lash_color="#5a3040", lid="none", brows="round", nose="line", mouth="pout", lips="#b8504e", skull="round")).feel("tired").feel("happy", at=2.4),
]
composition = illustration(sky, Group("scene", y=-205, children=[hills, street, floor, green, *[p.element(SECONDS) for p in people]]), width=W, height=H, background=AIR, duration=SECONDS)
