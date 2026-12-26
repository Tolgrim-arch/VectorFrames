"""Vector-irasutoya: a conversation in which only the words are written. The balloons, their place, the gestures, the mouths and who looks at whom come alone.
    python -m vectorframes gif examples/gifs/irasutoya_charla.py"""

from pathlib import Path as File

from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look, D = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya"), 11.5

ana, boss = look.cast("oficinista", 300, 1650), look.cast("jefe", 770, 1650)
lines = [
    ana.say("Jefe, ¿me sube el sueldo?", 0.4, 2.7, to=boss),
    boss.feel("angry", at=3).say("¡Ni en broma!", 3, 4.8, to=ana),
    ana.feel("determined", at=5).say("Entonces renuncio y hago videos con VectorFrames", 5, 8, to=boss),
    boss.feel("surprised", at=8.2).say("¡Espera, espera!", 8.3, 10.8, to=ana),
]
composition = illustration(look.stage("st", "#e6eee9", "#c5d8cd"), ana.element(D), boss.element(D), *lines, width=1080, height=1920, background="#e6eee9", duration=D)
