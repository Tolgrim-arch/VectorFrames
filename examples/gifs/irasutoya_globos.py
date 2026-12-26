"""Vector-irasutoya: the same conversation with each look of the balloons (vectorframes/balloons.py), to choose one.
    python -m vectorframes gif examples/gifs/irasutoya_globos.py                 # STYLE below, or BALLOONS=comic before the command"""

import os
from pathlib import Path as File

from vectorframes.project import project_look
from vectorframes.svgfile import illustration

STYLE = os.environ.get("BALLOONS", "nombre")                                     # nombre ficha sobrio suave papel color comic manga juego classic
look, D = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya"), 8.4

ana, boss = look.cast("oficinista", 300, 1650, id="ana"), look.cast("jefe", 770, 1650)
lines = [
    ana.say("Jefe, ¿me sube el sueldo?", 0.3, 2.3, to=boss, style=STYLE),
    boss.feel("angry", at=2.4).say("¡Ni en broma!", 2.5, 4.2, to=ana, style=STYLE),
    ana.feel("determined", at=4.3).say("Entonces hago videos con VectorFrames", 4.4, 6.6, to=boss, style=STYLE),
    boss.feel("surprised", at=6.7).say("¡Espera, espera!", 6.8, 8.2, to=ana, style=STYLE),
]
composition = illustration(look.stage("st", "#e6eee9", "#c5d8cd"), ana.element(D), boss.element(D), *lines, width=1080, height=1920, background="#e6eee9", duration=D)
