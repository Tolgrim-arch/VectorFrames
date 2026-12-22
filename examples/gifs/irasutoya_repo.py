"""Vector-irasutoya: somebody carries a repository to the square, opens it and it fills with stars.
    python -m vectorframes gif examples/gifs/irasutoya_repo.py"""

import math
from pathlib import Path as File

from vectorframes import Group, Path, Text, keys
from vectorframes.irasuto import EYES3
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, FLOOR, SECONDS, OPEN = 1080, 1350, 1190, 6.0, 2.6
STAR = EYES3["star"]("s", 1, "", False)[0].d
show = lambda a, b=99: keys((0, 1 if a <= 0 else 0), (max(a, 0.001), 1, "hold"), (b, 0, "hold"))
box = look.parcel("carried", 200, label="mi-repo", y=78)
leo = look.person("leo", -160, FLOOR, 1.25, hair="short", hair_color="#231a1d", skin="#fcc99c", top="hoodie", top_color=look.PALETTE["sky"], extras=("backpack",), accent="#e0566a")
leo.walk(240, at=0.0, until=1.9).feel("neutral").feel("happy", at=1.2).pose("offer").pose("rest", at=2.0).feel("dazzled", at=OPEN + 0.2).pose("banzai", at=OPEN + 0.2).gaze(0.7, 0, at=2.1)
mia = look.person("mia", 845, FLOOR, 1.2, hair="twintails", hair_color="#8a6238", skin="#ffd2ab", top="tee", top_color=look.PALETTE["sun"], bottom="shorts", bottom_color="#7fb77e", turn=-0.5)
mia.feel("curious").gaze(-0.8, 0.1).feel("excited", at=OPEN + 0.25).pose("clasp", at=OPEN + 0.25).jump(at=3.6, height=70, times=3)
cat = look.person("cat", 960, FLOOR + 90, 0.8, kind="cat", turn=-0.5).feel("neutral").feel("joyful", at=OPEN + 0.35).pose("banzai", at=OPEN + 0.35)
body = leo.element(SECONDS)
carried = Group("carry", x=body.x, y=FLOOR - 330, opacity=show(0, 2.05), children=[box]).scale(1)
stars = []
for n in range(16):
    a, t = -math.pi / 2 + (n % 8 - 3.5) * 0.2, OPEN + 0.12 * n
    x, up = 600 + 620 * math.sin(a + math.pi / 2), 420 + 60 * (n % 4)
    stars.append(Path(f"st{n}", x=keys((t, 540), (t + 1.3, x, "out")), y=keys((t, FLOOR - 130), (t + 0.65, FLOOR - 130 - up, "out"), (t + 1.5, FLOOR + 40 - 25 * (n % 3), "in")), rotation=keys((t, 0), (t + 1.5, 200 * (-1) ** n, "linear")), d=STAR, fill="#fbc93d",
                      opacity=keys((0, 0), (t, 1, "hold"), (t + 1.4, 1), (t + 1.6, 0))).scale(1.5))
count = Group("count", x=540, y=190, opacity=show(OPEN + 0.2), children=[look.bubble("cb", 420, 170, x=0, y=0), Path("cs", x=-130, y=-2, d=STAR, fill="#fbc93d").scale(1.6),
              *[Text(f"cn{k}", text=v, x=45, y=4, size=84, weight=800, family=look.FONT, fill=look.INK, opacity=show(OPEN + 0.2 + 0.4 * k, OPEN + 0.6 + 0.4 * k if k < 6 else 99)) for k, v in enumerate(("1", "12", "87", "340", "980", "4.2k", "10k"))]])
count.scale(keys((OPEN + 0.2, 0.4), (OPEN + 0.5, 1, "back_out")))
on_floor = Group("on_floor", x=540, y=FLOOR + 10, opacity=show(2.05), children=[Group("shut", opacity=show(0, OPEN), children=[look.parcel("p1", 270, label="mi-repo")]), Group("wide", opacity=show(OPEN), children=[look.parcel("p2", 270, label="mi-repo", open=True)])])
on_floor.scale_y = keys((2.05, 0.8), (2.25, 1, "back_out"), (OPEN - 0.12, 0.9), (OPEN + 0.2, 1, "back_out"))
composition = illustration(look.town(y=1110, h=H), *stars, body, carried, mia.element(SECONDS), on_floor, cat.element(SECONDS), count, width=W, height=H, background="#cdeafa", duration=SECONDS)
