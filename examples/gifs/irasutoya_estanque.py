"""Vector-irasutoya, birds of the water: two ducks swim, a goose defends its shore, and a gull arrives.
    python -m vectorframes gif examples/gifs/irasutoya_estanque.py"""

from pathlib import Path as File

from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, WATER, SECONDS = 1080, 1350, 960, 7.4
goose = look.bird("goose", "goose", 700, WATER - 190, 1.15, side=-1).walk(470, at=0.2, until=1.8).feel("angry", at=3.2).flap(3.3, 4.7).call(3.4, 4.8).feel("neutral", at=5.0)
gull = look.bird("gull", "seagull", 1300, 250, 1.5, side=-1, air=True).glide(760, 300, at=0.6, until=2.1).fly(-300, 330, at=2.1, until=5.2, land=False).feel("surprised", at=3.5)
mallard = look.bird("mallard", "mallard", -200, WATER + 60, 1.7).swim(430, at=0.0, until=3.6).dabble(3.9).swim(at=5.6).feel("happy", at=5.8)
duck = look.bird("duck", "duck", 1260, WATER + 260, 2.0, side=-1).swim(690, at=0.5, until=4.2).feel("curious", at=4.2).call(4.6, 5.4).feel("joyful", at=5.9)
composition = illustration(look.pond("pond", y=WATER, w=W, h=H), *[b.element(SECONDS) for b in (gull, goose, mallard, duck)], width=W, height=H, background="#e3f4fb", duration=SECONDS)
