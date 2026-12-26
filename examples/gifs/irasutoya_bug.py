"""Vector-irasutoya: a developer finds a bug on the desk, five minutes before going home.
    python -m vectorframes gif examples/gifs/irasutoya_bug.py"""

from pathlib import Path as File

from vectorframes import Group, keys
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, FLOOR, SECONDS, SEEN = 1080, 1350, 1290, 6.0, 2.3
show = lambda a, b=99: keys((0, 0), (a, 1, "hold"), (b, 0, "hold"))
pop = lambda at: keys((at, 0.4), (at + 0.28, 1, "back_out"))
place = look.room(y=1130, h=H)
ana = look.person("ana", 370, 1330, 1.5, hair="bob", hair_color="#231a1d", skin="#ffd2ab", top="sweater", top_color=look.PALETTE["pink"], bottom="skirt", acting=0.3)          # behind a desk who shrinks would hide the face
ana.pose("type").feel("happy").gaze(0.4, 0.8).feel("curious", at=1.5).gaze(1, 0.6, at=1.5).feel("surprised", at=SEEN).pose("banzai", at=SEEN).gaze(1, 0.8, at=SEEN).feel("crying", at=3.9).pose("despair", at=3.9)
insect = look.bug("insect", 120, x=keys((0, 1190), (SEEN - 0.1, 830, "linear"), (3.4, 830, "hold"), (SECONDS, 700, "linear")), y=905, rotation=-90)
composition = illustration(place, look.clock("time", 190, x=150, y=190, minute=keys((0, 318), (SECONDS, 330, "linear")), hour=177), ana.element(SECONDS),
                           look.desk("table", 1000, x=540, y=1330, h=0.37), look.laptop("pc", 300, x=370, y=950, back=True), look.plant("green", 110, x=110, y=952), insect,
                           Group("calm", opacity=show(0.35, 1.9), children=[look.bubble("b1", 430, 190, "¡Ya terminé!", x=830, y=520, tail=(-215, 120), size=54).scale(pop(0.35))]),
                           Group("oh", opacity=show(SEEN + 0.1, 3.8), children=[look.bubble("b2", 330, 170, "¡¿Un bug?!", kind="shout", x=850, y=520, size=54).scale(pop(SEEN + 0.1))]),
                           Group("sad", opacity=show(4.1), children=[look.bubble("b3", 400, 220, "Otra noche\naquí...", kind="thought", x=840, y=520, tail=(-190, 140), size=52).scale(pop(4.1))]), width=W, height=H, background="#fdf3dd", duration=SECONDS)
