"""Vector-irasutoya, animals on four legs: the cat that supervises the code.
    python -m vectorframes gif examples/gifs/irasutoya_gato.py"""

from pathlib import Path as File

from vectorframes import Group, keys
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, FLOOR, SECONDS, TABLE, HIT = 1080, 1350, 1230, 7.0, 915, 4.3
show = lambda a, b=99: keys((0, 1 if a <= 0 else 0), (max(a, 0.001), 1, "hold"), (b, 0, "hold"))
leo = look.person("leo", 330, 1190, 1.55, hair="short", hair_color="#231a1d", skin="#fcc99c", top="hoodie", top_color="#7fb77e", extras=("glasses",))
leo.pose("type").feel("serious").gaze(0, 0.5).feel("curious", at=2.6).gaze(0.9, 0.1, at=2.6).feel("worried", at=3.5).feel("scared", at=HIT + 0.15).pose("despair", at=HIT + 0.15)
misu = look.pet("misu", "tuxedo", 940, FLOOR + 40, 1.3, side=-1, extras=("collar", "bell"), accent="#e0566a")
misu.crouch().feel("determined").jump(1.3, to=865, height=150, up=FLOOR + 40 - TABLE + 4).sit(2.55).feel("neutral", at=2.4).push(3.4, HIT + 0.35).gaze(1, 0.5, at=3.2).feel("arrogant", at=HIT + 0.7)
cup = Group("cup", x=keys((3.65, 688), (HIT, 660, "in_out"), (HIT + 0.5, 600, "linear")), y=keys((HIT, TABLE), (HIT + 0.5, H + 160, "in")), rotation=keys((HIT - 0.1, 0), (HIT + 0.5, -200, "in")), children=[look.cup("mug", 78, "#f0b95a")])
desk = look.desk("desk", 1020, "#c89058", x=540, y=FLOOR, h=(FLOOR - TABLE) / 1020)
crash = Group("crash", opacity=show(HIT + 0.55, 6.6), children=[look.bubble("b", 330, 170, "¡Crash!", kind="shout", x=600, y=1220, size=58).scale(keys((HIT + 0.55, 0.3), (HIT + 0.8, 1, "back_out")))])
composition = illustration(look.room(y=1110, h=H), leo.element(SECONDS), desk, look.laptop("lap", 300, back=True, x=330, y=TABLE), misu.element(SECONDS), cup, crash, width=W, height=H, background="#fdf3dd", duration=SECONDS)
