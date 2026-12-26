"""Vector-irasutoya: only what happens is written, without a pose, a position or a time to adjust. The hands, the gestures, the place of the cards and their entrance come alone.
    python -m vectorframes gif examples/gifs/irasutoya_solo.py"""

from pathlib import Path as File

from vectorframes import Group, Rect, Text
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look, D = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya"), 12.5


def card(id, big, small):
    return Group(id, children=[Rect(f"{id}_r", w=400, h=280, r=36, fill="#ffffff"), Text(f"{id}_a", text=big, y=-26, size=94, weight=900, fill="#e2574c"), Text(f"{id}_b", text=small, y=78, size=48, weight=700, fill="#5a6076")])


ana = look.cast("oficinista", 540).talk(0.3, 8.6).feel("excited", at=8.8).talk(9, 11).feel("neutral", at=11.4)
stars = ana.present(card("stars", "12k", "estrellas"), at=1.6, until=11.2)
price = ana.present(card("price", "0 €", "gratis"), at=4.2, until=11.2)
boom = ana.present(card("boom", "+300%", "este mes"), at=6.8, until=11.2)
composition = illustration(look.stage("st", "#fdf1d6", "#ecd7ab"), ana.element(D), stars, price, boom, width=1080, height=1920, background="#fdf1d6", duration=D)
