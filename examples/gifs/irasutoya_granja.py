"""Vector-irasutoya, animals of the farm: the rooster wakes everybody up.
    python -m vectorframes gif examples/gifs/irasutoya_granja.py"""

from pathlib import Path as File

from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, FLOOR, SECONDS = 1080, 1350, 880, 7.0
rail = FLOOR - 210 + 62 - 130 * 0.82                                           # the upper rail of the fence of `field`
rooster = look.bird("rooster", "rooster", 720, rail, 1.15, side=-1, shadow=False).call(0.5, 1.9).flap(2.1, 2.9).call(4.6, 5.9)
horse = look.pet("horse", "bay", -430, FLOOR + 30, 1.0).walk(1400, at=2.2, until=5.4, run=True).feel("joyful")
cow = look.pet("cow", "holstein", 250, FLOOR + 170, 1.08).sleep(0).stand(1.1).feel("surprised", at=1.0).feel("happy", at=2.4).graze(3.4)
pig = look.pet("pig", "pig", 1330, FLOOR + 350, 1.3, side=-1).walk(900, at=1.5, until=4.1).feel("happy").jump(4.5, height=70).feel("joyful", at=4.5)
hen = look.bird("hen", "brown_hen", -60, FLOOR + 400, 1.5).walk(330, at=0.6, until=3.4).peck(3.8, 6.4)
chicks = [look.bird(f"chick{n}", "chick", -190 - 110 * n, FLOOR + 410 + 14 * (n % 2), 1.9, seed=n + 2).walk(180 - 100 * n, at=0.75 + 0.1 * n, until=3.6 + 0.1 * n, run=True).peck(4.3 + 0.4 * n, 5.6 + 0.4 * n) for n in range(2)]
composition = illustration(look.field("field", y=FLOOR, w=W, h=H), *[a.element(SECONDS) for a in (rooster, horse, cow, pig, hen, *chicks)], width=W, height=H, background="#dff2fb", duration=SECONDS)
