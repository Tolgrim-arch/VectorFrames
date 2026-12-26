"""Vector-irasutoya: the boss of the ready cast counts his money, and somebody asks him for a raise.
    python -m vectorframes gif examples/gifs/irasutoya_jefe.py"""

from pathlib import Path as File

from vectorframes import Group, keys
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, FLOOR, SECONDS = 1080, 1350, 1215, 6.6
ASKS, NO = 0.8, 2.3
boss = look.cast("jefe", 735, FLOOR, 1.32, facing="left")          # they talk to each other, not to us
boss.feel("greedy").hold(look.bill("bill", 110), until=NO - 0.2).feel("enraged", at=NO).pose("hips", at=NO).feel("cross", at=4.6).pose("crossed", at=4.6)
leo = look.cast("empleado", 265, FLOOR, 1.2, facing="right")
leo.feel("embarrassed").pose("clasp").talk(ASKS, ASKS + 1.0).feel("scared", at=NO + 0.15).pose("cheeks", at=NO + 0.15).feel("crying", at=4.4).pose("despair", at=4.4)


def says(id, text, at, until, **kw):
    b = Group(id, x=kw.pop("x"), y=kw.pop("y"), opacity=keys((0, 0), (at, 1, "hold"), (until, 0, "hold")), children=[look.bubble(f"{id}_b", kw.pop("w"), 200, text, **kw)])
    b.scale(keys((at, 0.4), (at + 0.25, 1, "back_out")))
    return b


room = look.room("room", wall="#e9eef5", floor="#c9a27a", y=FLOOR - 130, h=H, window=(880, 330))
composition = illustration(room, look.plant("plant", 130, x=520, y=FLOOR - 110), leo.element(SECONDS), boss.element(SECONDS),
                           says("ask", "¿Y mi aumento?", ASKS, NO, x=330, y=250, w=520, tail=(-60, 150)), says("no", "¡¿AUMENTO?!", NO, 4.4, x=560, y=235, w=620, tail=(150, 170), kind="shout"),
                           width=W, height=H, background="#e9eef5", duration=SECONDS)
