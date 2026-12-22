"""Vector-irasutoya, birds of the city: a white pigeon brings a letter, and a crow wants it.
    python -m vectorframes gif examples/gifs/irasutoya_palomas.py"""

from pathlib import Path as File

from vectorframes import Ellipse, Group
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, FLOOR, SECONDS = 1080, 1350, 1060, 7.4
crumbs = Group("crumbs", children=[Ellipse(f"cr{n}", x=x, y=FLOOR + 70 + y, rx=7, ry=5, fill="#b98252") for n, (x, y) in enumerate(((330, 0), (372, 14), (410, -4), (450, 10), (300, 18), (490, 2)))])
grey = look.bird("grey", "pigeon", 60, FLOOR + 60, 2.6).walk(230, at=0.2, until=1.5).peck(1.6, 2.9).feel("surprised", at=3.0).feel("dazzled", at=3.9).walk(440, at=4.2, until=5.4)
white = look.bird("white", "white_pigeon", 1240, 430, 2.6, side=-1, air=True, carry=look.envelope("letter", 130, y=38)).fly(800, FLOOR + 60, at=0.9, until=3.2).feel("happy", at=3.4)
sparrow = look.bird("sparrow", "sparrow", 940, FLOOR + 190, 3.0, side=-1).peck(0.3, 1.3).hop(560, at=1.5, until=3.4).peck(3.6, 4.8).feel("happy", at=5.0)
crow = look.bird("crow", "crow", -260, 330, 1.6, air=True).fly(300, 340, at=4.4, until=5.5, land=False).glide(1400, 250, at=5.5, until=7.4).call(5.0, 6.3)
composition = illustration(look.town("town", y=FLOOR, w=W, h=H), crumbs, *[b.element(SECONDS) for b in (crow, white, grey, sparrow)], width=W, height=H, background="#cdeafa", duration=SECONDS)
