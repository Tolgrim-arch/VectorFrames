"""Vector-irasutoya: every age of the ready cast, at its real size: a mother with a newborn, a father, the grandparents, a girl and a baby on the floor.
    python -m vectorframes gif examples/gifs/irasutoya_familia.py"""

from pathlib import Path as File

from vectorframes import Path
from vectorframes.irasuto import EYES3
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, FLOOR, SECONDS = 1080, 1080, 815, 6.0
father = look.cast("papá", 385, FLOOR, 0.9).feel("happy").gaze(0.7, 0.4)
mother = look.cast("mamá", 665, FLOOR, 0.9).feel("neutral").hold(look.swaddle("newborn", 180)).gaze(-0.3, 0.6).feel("happy", at=2.2)
grandfather = look.cast("abuelo", 130, FLOOR + 40, 0.9).hold(look.cane("cane")).feel("neutral").feel("joyful", at=2.6)
grandmother = look.cast("abuela", 935, FLOOR + 40, 0.9, turn=-0.7).feel("neutral").pose("cheeks", at=2.4).feel("in_love", at=2.4)
girl = look.cast("niña", 300, FLOOR + 190, 0.82).feel("happy").jump(at=1.2, height=60, times=2).pose("cheer", at=1.2).pose("rest", at=3.2)
baby = look.cast("bebé", 775, FLOOR + 190, 0.86).feel("neutral").feel("laugh", at=1.6, fx=None).pose("cheer", at=1.6).feel("happy", at=3.6).pose("rest", at=3.6)
heart = Path("heart", x=525, y=110, d=EYES3["heart"]("h", 1, "", False)[0].d, fill="#e8606a").scale(3)
composition = illustration(look.stage("page", "#fdf3dd", "#f3dcb4", y=700, h=H), heart, father.element(SECONDS, repeats=True), mother.element(SECONDS, repeats=True), grandfather.element(SECONDS, repeats=True), grandmother.element(SECONDS, repeats=True),
                           girl.element(SECONDS, repeats=True), baby.element(SECONDS, repeats=True), width=W, height=H, background="#fdf3dd", duration=SECONDS)
