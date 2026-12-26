"""Vector-irasutoya: somebody explains with motion graphics. The eyes go first, the arm shows the place and the card enters with it (`present`); hair and skirt arrive later by themselves.
    python -m vectorframes gif examples/gifs/irasutoya_explica.py"""

from pathlib import Path as File

from vectorframes import Group, Path, Rect, Text, animate
from vectorframes.charts import bars
from vectorframes.motion import counter
from vectorframes.moves import breathe, shrink, slam, tada
from vectorframes.project import project_look
from vectorframes.shapeguys_face import star
from vectorframes.strokes import mark
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, FLOOR, SECONDS = 1080, 1350, 1265, 8.4
STARS, MONTHS, TREND, OVER = 1.0, 3.3, 5.5, 7.6                     # with a voice: s.T("estrellas"), s.T("cada mes")...
INK = "#3c4660"


def card(id, x, y, w, h, *inside):
    return Group(id, x=x, y=y, children=[Rect(f"{id}_s", y=9, w=w, h=h, r=34, fill="#d9c8a4"), Rect(f"{id}_r", w=w, h=h, r=34, fill="#ffffff"), *inside])


ana = look.person("ana", 540, FLOOR, 1.12, woman=True, hair="ponytail", hair_color="#6d4a2c", skin="#ffd2ab", face="classic", figure="classic", eyes="dot", brows="thin", nose="dot", top="sweater", top_color="#e8808a", bottom="skirt", bottom_color="#5a6a9a", extras=("earrings",))
ana.feel("neutral").feel("excited", at=TREND).feel("neutral", at=OVER)          # until the end with open eyes: a feeling that closes them hides where they look

fame = card("fame", 200, 440, 330, 300, Path("fame_i", y=-62, d=star(62), fill="#f6b93b"), counter("fame_n", 0, 12000, STARS + 0.1, 1.1, y=52, size=68, weight=900, fill=INK), Text("fame_t", text="estrellas", y=108, size=36, weight=700, fill="#8a90a0"))
months = card("months", 880, 440, 330, 300, Text("months_t", text="cada mes, más", y=-108, size=34, weight=800, fill=INK),
              bars("months_b", {"ene": 2, "feb": 5, "mar": 12}, w=280, h=230, focus="mar", color="#e8606e", muted="#c9cfdb", ink="#8a90a0", size=30, at=MONTHS + 0.25, flat=False, form=lambda v: f"{v:.0f}k", x=-140, y=-95))
trend = Text("trend", text="¡En tendencia!", x=540, y=175, size=118, weight=900, fill="#d8475a")

shown = [ana.present(fame, at=STARS, accent="punch", until=OVER, leave="shrink"),               # the place, the arm and the entrance, in one order
         ana.present(months, at=MONTHS, enter="swoosh", accent=tada(at=TREND + 0.15), pose="point", until=OVER + 0.1, leave="shrink")]
title = animate(trend, slam(at=TREND), breathe(), shrink(at=OVER))
ana.look_at(trend, at=TREND - 0.1, until=TREND + 0.9).pose("cheer", at=TREND).pose("rest", at=OVER)          # the last word is said with the whole body
composition = illustration(Rect("wall", x=540, y=675, w=W, h=H, fill="#fdf1d6"), Rect("floor", x=540, y=1290, w=W, h=130, fill="#ecd7ab"), *shown, title, mark(trend, "underline", at=TREND + 0.5, leave=OVER, color="#f6b93b", width=12),
                           ana.element(SECONDS), width=W, height=H, background="#fdf1d6", duration=SECONDS)
