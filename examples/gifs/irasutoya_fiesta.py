"""Vector-irasutoya: animals and a robot dance under falling petals. The loop closes.
    python -m vectorframes gif examples/gifs/irasutoya_fiesta.py"""

from pathlib import Path as File

from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, SECONDS, BEAT = 1080, 1350, 4.0, 0.5
who = [("rabbit", 170, 950, 0.86), ("robot", 540, 950, 0.86), ("bear", 910, 950, 0.95), ("cat", 355, 1260, 0.95), ("fox", 725, 1260, 0.95)]
steps = ("banzai", "peace", "cheer", "guts", "double_peace")
cast = []
for n, (kind, x, y, size) in enumerate(who):
    p = look.person(kind, x, y, size, kind=kind).dance(beat=BEAT).feel("joyful" if n % 2 else "happy", fx="notes" if n in (1, 3, 4) else "")
    for k in range(4):
        p.pose(steps[n] if k % 2 == 0 else "hips", at=k * 1.0)
    cast.append(p.element(SECONDS))
composition = illustration(look.stage("page", "#fdeef0", "#f9d5da", y=850, h=H), look.petals("fall", W, H, 16, x=W / 2, y=H / 2, period=SECONDS), look.title("t", "¡Fiesta!", 170, "#e8606a", edge="#fff6d6", x=W / 2, y=150), *cast, width=W, height=H, background="#fdeef0", duration=SECONDS)
