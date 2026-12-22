"""Vector-irasutoya, animals on four legs: a dog runs for the ball and brings it back.
    python -m vectorframes gif examples/gifs/irasutoya_pelota.py"""

from pathlib import Path as File

from vectorframes import Group, Rect, keys
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, FLOOR, SECONDS = 1080, 1350, 1130, 7.2
THROW, BITE, BACK = 0.7, 2.25, 3.9
show = lambda a, b=99: keys((0, 1 if a <= 0 else 0), (max(a, 0.001), 1, "hold"), (b, 0, "hold"))
park = [Rect("sky", x=W / 2, y=H / 2, w=W, h=H, fill="#cdeafa"), look.cloud("c1", 250, x=keys((0, 250), (SECONDS, 300, "linear")), y=210), look.cloud("c2", 180, x=keys((0, 820), (SECONDS, 780, "linear")), y=330),
        look.tree("t1", 300, x=700, y=880), look.tree("t2", 230, x=930, y=880, seed=3), look.tree("t3", 200, x=90, y=880, seed=5), Rect("grass", x=W / 2, y=1110, w=W, h=480, fill="#b9dc9a"), Rect("path", x=W / 2, y=FLOOR + 20, w=W, h=190, fill="#ecdcb8")]
ana = look.person("ana", 235, FLOOR - 40, 1.15, hair="ponytail", hair_color="#6d4a2c", skin="#ffd2ab", top="hoodie", top_color="#6fa8d6", bottom="trousers", turn=0.6)
ana.feel("happy").pose("punch", at=0.3).pose("point", at=THROW).pose("rest", at=1.7).feel("joyful", at=BACK - 0.2).gaze(0.8, 0.5, at=1).pose("clasp", at=BACK + 0.6).feel("in_love", at=BACK + 0.6)
at_mouth = Group("bite", children=[look.ball("b2", 62, y=16)], opacity=show(BITE, BACK + 0.35))
toby = look.pet("toby", "shiba", 480, FLOOR + 40, 1.25, extras=("collar", "bell"), accent="#4f9ed0", carry=at_mouth)
toby.bow().wag(0, THROW).feel("excited").walk(800, at=THROW + 0.15, until=2.05, run=True).sniff(1.95).feel("determined", at=THROW + 0.15).walk(540, at=2.55, until=BACK, gait="trot").feel("happy", at=2.5).sit(BACK + 0.1).feel("joyful", at=BACK + 0.5).wag(BACK + 0.3)
ball = Group("fly", opacity=show(THROW, BITE), children=[look.ball("b1", 62 * 1.0, rotation=keys((THROW, 0), (2.1, 900, "out")))], x=keys((THROW, 330), (1.35, 760, "linear"), (2.1, 935, "out")), y=keys((THROW, 700), (0.95, 640, "out"), (1.35, FLOOR + 24, "in"), (1.55, FLOOR - 60, "out"), (1.78, FLOOR + 24, "in"), (2.1, FLOOR + 24)))
floor_ball = Group("left", opacity=show(BACK + 0.35), x=keys((BACK + 0.35, 400), (BACK + 0.9, 330, "out")), y=keys((BACK + 0.35, FLOOR - 90), (BACK + 0.6, FLOOR + 24, "in"), (BACK + 0.7, FLOOR + 4, "out"), (BACK + 0.8, FLOOR + 24, "in")), children=[look.ball("b3", 62, rotation=keys((BACK + 0.6, 0), (BACK + 1.2, -180, "out")))])
composition = illustration(*park, ana.element(SECONDS), ball, toby.element(SECONDS), floor_ball, width=W, height=H, background="#cdeafa", duration=SECONDS)
