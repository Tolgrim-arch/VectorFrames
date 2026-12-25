"""Vector-irasutoya: Ana eats ramen at the counter of a stall. `.eat` brings the arm, the chopsticks, the noodles and the mouth; `.fit` places her.
    python -m vectorframes gif examples/gifs/irasutoya_ramen.py"""

from pathlib import Path as File

from vectorframes import Circle, Ellipse, Group, Path, Rect, Text, wave
from vectorframes.drawing import curve
from vectorframes.irasuto_food import ramen
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, BITE, SECONDS = 1080, 1080, 3.2, 6.4                          # two bites; every wave below fits a whole number of times, so the loop closes
NAVY, WOOD, RED = "#3f5c86", "#c89058", "#e0566a"

wall = Group("wall", children=[Rect("wall_c", x=W / 2, y=H / 2, w=W, h=H, fill="#fdf3dd"), *(Rect(f"slat{n}", x=108 * n, y=H / 2, w=5, h=H, fill="#f3e2c0") for n in range(1, 10))])


def menu(id, x, text):
    return Group(id, x=x, y=470, rotation=wave(BITE, 1.2, phase=x / W), children=[Rect(f"{id}_p", y=110, w=84, h=250, r=6, fill="#ffffff"), Rect(f"{id}_e", y=-5, w=84, h=20, r=5, fill=RED),
                                                                               *(Text(f"{id}_{n}", text=c, y=62 + 64 * n, size=50, weight=800, family=look.FONT, fill=look.INK) for n, c in enumerate(text))])


def lantern(id, x, phase):
    ribs = "".join(f"M{-w} {y}H{w}" for y, w in ((66, 62), (98, 73), (130, 76), (162, 73), (194, 62)))
    return Group(id, x=x, y=150, rotation=wave(BITE, 3, phase=phase), children=[Rect(f"{id}_c", y=10, w=5, h=60, fill="#7a5238"), Ellipse(f"{id}_b", y=130, rx=77, ry=94, fill=RED), Path(f"{id}_r", d=ribs, fill=None, stroke="#c23f54", stroke_width=4),
                                                                                Rect(f"{id}_t", y=40, w=72, h=16, r=5, fill="#4a4048"), Rect(f"{id}_u", y=221, w=72, h=16, r=5, fill="#4a4048"), Circle(f"{id}_l", y=130, r=40, fill="#fdf3dd", opacity=0.9)])


# the short curtain over the counter: four cloths that sway one after the other
cloth = curve([(-138, 0), (138, 0), (138, 100), (130, 178), (0, 186), (-130, 178), (-138, 100)])
noren = Group("noren", children=[*(Group(f"cloth{n}", x=135 + 270 * n, y=22, rotation=wave(BITE, 1.2, phase=n * 0.12), children=[Path(f"cloth{n}_p", d=cloth, fill=NAVY), Text(f"cloth{n}_t", text=c, y=96, size=108, weight=800, family=look.FONT, fill="#ffffff")])
                                   for n, c in enumerate("ラーメン")), Rect("pole", x=W / 2, y=16, w=W, h=34, fill="#8a5a3c")])

ana = look.person("ana", W / 2, hair="medium", hair_color="#4a3532", top="sweater", top_color="#5d9c86").eat(ramen("bowl"), every=BITE, table=WOOD).fit(W, H * 0.86)
ana.y += H * 0.14
composition = illustration(wall, menu("m1", 110, "しお"), menu("m2", 970, "みそ"), lantern("l1", 225, 0), lantern("l2", 855, 0.5), ana, noren, width=W, height=H, background="#fdf3dd", duration=SECONDS)
