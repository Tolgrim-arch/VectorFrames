"""A Friday deploy: seated, proud, one key, and everything turns red.
    python -m vectorframes gif examples/gifs/viernes.py"""

from pathlib import Path as File

from vectorframes import Group, Path, Rect, Text, keys
from vectorframes.colour import shadow
from vectorframes.drawing import contact, soft
from vectorframes.faces import Face
from vectorframes.particles import sparks
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vecinos")
W, H, FLOOR, SECONDS, CLICK, FAIL = 1080, 1350, 1190, 6.0, 1.7, 2.6
WOOD, DARK, INK = "#a8714e", "#3a3a48", look.INK
show = lambda *k: keys(*[(t, v, "hold") if n else (t, v) for n, (t, v) in enumerate(k)])
word = lambda id, text, x, y, size, color, **kw: Text(id, text=text, x=x, y=y, size=size, weight=800, fill=color, **kw)

office = Group("office", y=-320, children=[look.room(window=False)[0], *look.room("r2", window=False)[1:]])
calendar = look.paint("cal", Path("cal_p", d=soft([(110, 170), (370, 166), (374, 400), (112, 404)], 10), fill="#f5ead6"), Path("cal_t", d=soft([(110, 170), (370, 166), (371, 232), (110, 236)], 8), fill="#b0564a"))
words = Group("words", children=[word("cal_a", "VIERNES", 241, 203, 40, "#f5ead6"), word("cal_b", "18:00", 241, 320, 82, INK)])
screen = Group("screen", x=790, y=560, children=[
    look.paint("mon", Path("mon_s", d=soft([(-28, 180), (28, 180), (36, 285), (-36, 285)], 4), fill=shadow(DARK, 0.2)), Path("mon_f", d=soft([(-232, -200), (232, -204), (236, 190), (-236, 192)], 20), fill=DARK)),
    Rect("ok", y=-6, w=420, h=340, r=8, fill="#e8f0df"), word("ok_t", "¿Publicar?", 0, -92, 58, INK), Rect("bar", y=20, w=320, h=44, r=22, fill="#c3cfb8"),
    Rect("bar_f", x=-160, y=20 - 22, w=320, h=44, r=22, fill="#6f9a5c", anchor="top_left", scale_x=keys((CLICK, 0.05), (FAIL - 0.15, 0.97, "in"))),
    word("ok_b", "casi listo...", 0, 102, 40, "#5f7f58", opacity=show((0, 0), (CLICK + 0.1, 1))),
    Group("bad", opacity=show((0, 0), (FAIL, 1)), children=[Rect("bad_r", y=-6, w=420, h=340, r=8, fill="#c8402f"), word("bad_t", "ERROR", 0, -50, 104, "#fff3e2"), word("bad_n", "500", 0, 66, 104, "#fff3e2", )])])
screen.children[-1].scale(keys((FAIL, 1), (FAIL + 0.08, 1.07, "out"), (FAIL + 0.3, 1, "out")))
alarm = Rect("alarm", x=W / 2, y=H / 2, w=W, h=H, fill="#c8402f", opacity=keys((0, 0), (FAIL, 0, "hold"), *[(FAIL + 0.35 * (n + 1), 0.2 if n % 2 == 0 else 0.03, "sine_in_out") for n in range(9)], (SECONDS - 0.02, 0, "out")))
desk = look.paint("desk", Path("desk_l", d=soft([(520, 850), (560, 850), (556, 1190), (528, 1190)], 3) + soft([(1000, 850), (1042, 850), (1036, 1190), (1006, 1190)], 3), fill=shadow(WOOD, 0.4)), Path("desk_t", d=soft([(440, 832), (1100, 828), (1100, 872), (440, 874)], 6), fill=WOOD),
                  Path("keyb", d=soft([(468, 812), (612, 812), (622, 832), (460, 832)], 5), fill="#d8cdbb"), Path("mug", d=soft([(1000, 760), (1060, 760), (1054, 830), (1006, 830)], 8), fill="#d9b45a"))
chair = look.paint("chair", Path("ch_b", d=soft([(128, 640), (172, 634), (196, 930), (150, 936)], 14), fill="#5f7f78"), Path("ch_s", d=soft([(140, 912), (420, 912), (424, 954), (146, 958)], 16), fill="#5f7f78"), Path("ch_l", d=soft([(262, 950), (292, 950), (292, 1150), (262, 1150)], 3) + soft([(170, 1148), (384, 1148), (392, 1184), (162, 1184)], 12), fill=DARK))

type_a, type_b = ((20, -76, "relaxed"), (-16, 82, "relaxed")), ((24, -84, "relaxed"), (-22, 90, "relaxed"))
leo = look.person("leo", 290, FLOOR, 1.16, body="man_average", hair="short", fringe="messy", hair_color="#54423c", skin="#e6ab84", top="sweater", top_color="#c9805a", bottom_color="#46566e", shoes="sneakers", shoe_color="#ece0cc", extras=("glasses",), accent="#3a3a48",
                  face=Face(eyes="round", iris="#4f7390", brows="thick", nose="triangle", mouth="broad", skull="oval"))
leo.sit(height=290).feel("proud").feel("happy", at=0.8).feel("surprised", at=FAIL + 0.1).feel("scared", at=3.5).feel("crying", at=4.6).gaze(0.8, 0.1)
leo.pose(type_a).pose(type_b, at=0.4).pose(type_a, at=0.75).pose(((9, 3, "relaxed"), (-60, 170, "point")), at=1.15).pose(type_a, at=CLICK - 0.3).pose("shrug", at=FAIL + 0.15).pose("despair", at=3.5)
composition = illustration(office, calendar, words, contact("shade", 700, x=740, y=1196), chair, screen, leo.element(SECONDS), desk, sparks("boom", FAIL, x=790, y=560, reach=420, n=18), alarm, width=W, height=H, background=look.AIR, duration=SECONDS)
