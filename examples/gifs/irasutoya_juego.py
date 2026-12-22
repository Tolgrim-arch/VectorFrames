"""Vector-irasutoya: one more game before sleeping.
    python -m vectorframes gif examples/gifs/irasutoya_juego.py"""

from pathlib import Path as File

from vectorframes import Group, Path, Rect, Text, keys
from vectorframes.drawing import soft
from vectorframes.irasuto import ink
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, FLOOR, SECONDS, LOST = 1080, 1350, 1230, 5.6, 2.8
show = lambda a, b=99: keys((0, 1 if a <= 0 else 0), (max(a, 0.001), 1, "hold"), (b, 0, "hold"))
word = lambda id, text, y, size, color: Text(id, text=text, y=y, size=size, weight=800, family=look.FONT, fill=color)
game = Group("game", opacity=show(0, LOST), children=[Rect("g_sky", w=334, h=196, fill="#9fdcf2"), Rect("g_floor", y=76, w=334, h=44, fill="#7fb86a"), look.cloud("g_cl", 80, x=keys((0, 110), (LOST, -110, "linear")), y=-52),
             Rect("g_hero", x=-70, y=keys((0, 38), (0.3, -30, "out"), (0.6, 38, "in"), (1.1, 38), (1.4, -30, "out"), (1.7, 38, "in"), (2.2, 38), (2.5, -20, "out"), (LOST, 38, "in")), w=32, h=34, r=7, fill="#e2453c"),
             Path("g_spike", x=keys((0, 210), (LOST, -62, "linear")), y=54, d="M-18 0L0 -34L18 0Z", fill="#6b7885")])
over = Group("over", opacity=show(LOST), children=[Rect("o_bg", w=334, h=196, fill="#3a3a48"), word("o1", "GAME", -36, 72, "#f0606a"), word("o2", "OVER", 38, 72, "#f0606a")])
couch = "#8fc0a9"
sofa = Group("sofa", children=[Path("so_b", d=soft([(120, 850), (610, 850), (610, 1210), (120, 1210)], 50), fill=couch), Path("so_s", d=soft([(150, 1060), (580, 1060), (580, 1180), (150, 1180)], 24), fill=ink(couch)), Path("so_l", d=soft([(70, 960), (170, 960), (170, 1215), (70, 1215)], 40), fill=couch)])
tomi = look.person("tomi", 390, FLOOR, 1.5, age="child", hair="spiky", hair_color="#3b2620", skin="#fcc99c", top="tee", top_color=look.PALETTE["sun"], bottom="shorts", bottom_color="#4a5a78", shoe_color="#ffffff", held=look.gamepad("pad", 120, x=-34, y=6))
tomi.sit(height=170).pose("offer").feel("determined").gaze(0.8, 0).feel("excited", at=1.5).feel("surprised", at=LOST).feel("crying", at=3.6).pose("offer", at=3.6)
cat = look.person("cat", 960, FLOOR + 100, 0.62, kind="cat", skin="#f0b46a").feel("asleep").feel("annoyed", at=LOST + 0.35).gaze(-0.8, -0.4, at=LOST + 0.4)
tv = look.monitor("tv", 370, x=850, y=1010, screen=[game, over])
stand = Group("stand", children=[look.desk("st", 440, "#c89058", x=850, y=1200, h=0.42), look.console("cs", 150, x=850, y=1100)])
scream = Group("scream", opacity=show(LOST + 0.75, 5.5), children=[look.bubble("b", 400, 180, "¡Una más!", x=690, y=430, tail=(-150, 130), size=66).scale(keys((LOST + 0.75, 0.4), (LOST + 1.05, 1, "back_out")))])
composition = illustration(look.room(y=1110, h=H, wall="#dfe3f5", night=True), sofa, stand, tv, tomi.element(SECONDS), cat.element(SECONDS), scream, width=W, height=H, background="#dfe3f5", duration=SECONDS)
