"""Vector-irasutoya: Makima, a saved character, who always knows something more than you.
    python -m vectorframes gif examples/gifs/irasutoya_makima.py"""

from pathlib import Path as File

from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, FLOOR, SECONDS = 1080, 1350, 1230, 6.0
her = look.cast("Makima", -200, FLOOR, 1.65)
her.walk(540, at=0.0, until=2.0).feel("neutral", mouth="flat", blush=-0.3).feel("sly", at=2.4).pose("think", at=2.4).pose("point", at=3.7).feel("happy", at=4.8).pose("wave", at=4.8)
composition = illustration(look.stage("page", "#e6f3fb", "#bfe0ee", h=H), her.element(SECONDS), width=W, height=H, background="#e6f3fb", duration=SECONDS)
