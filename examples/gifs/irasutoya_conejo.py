"""Vector-irasutoya, animals on four legs: a rabbit finds a carrot.
    python -m vectorframes gif examples/gifs/irasutoya_conejo.py"""

from pathlib import Path as File

from vectorframes import Group, Rect, keys
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, FLOOR, SECONDS = 1080, 1350, 1090, 7.4
meadow = [Rect("sky", x=W / 2, y=H / 2, w=W, h=H, fill="#e3f4fb"), look.sun("sun", 190, x=880, y=230), look.cloud("c1", 260, x=keys((0, 260), (SECONDS, 320, "linear")), y=280), Rect("grass", x=W / 2, y=1080, w=W, h=540, fill="#bfe0a0"),
          *[look.flower(f"f{n}", w, c, x=x, y=y) for n, (x, y, w, c) in enumerate(((110, 900, 54, "#f28bab"), (330, 860, 40, "#fbc93d"), (980, 880, 50, "#f28bab"), (770, 850, 36, "#ffffff"), (90, 1240, 70, "#fbc93d"), (940, 1260, 76, "#a78bc4")))]]
nube = look.pet("nube", "bunny", -170, FLOOR, 2.0).feel("neutral").walk(420, at=0.0, until=2.0).beg(2.1).feel("curious", at=2.1).feel("dazzled", at=2.9).stand(3.35).jump(3.7, to=600, height=120, twist=True).feel("joyful", at=3.7).sniff(4.75).feel("happy", at=4.9)
carrot = Group("eaten", x=890, y=FLOOR + 6, children=[look.carrot("car", 200, rotation=180)], scale_x=keys((5.2, 1), (5.4, 0.82, "hold"), (5.8, 0.62, "hold"), (6.2, 0.4, "hold"), (6.6, 0.0, "hold")))
composition = illustration(*meadow, carrot, nube.element(SECONDS), width=W, height=H, background="#e3f4fb", duration=SECONDS)
