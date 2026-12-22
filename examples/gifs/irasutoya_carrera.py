"""Vector-irasutoya, animals on four legs: everybody runs, each one in its own way. It repeats without a jump.
    python -m vectorframes gif examples/gifs/irasutoya_carrera.py"""

from pathlib import Path as File

from vectorframes import Group, Rect, keys
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, SECONDS, LAP = 1080, 1350, 2.4, 1620
slide = lambda px: keys((0, 0), (SECONDS, -px, "linear"))
ground = Group("ground", x=slide(LAP), children=[look.tree(f"t{k}{n}", w, x=x + k * LAP, y=520, seed=n + 1) for k in (0, 1) for n, (x, w) in enumerate(((150, 260), (560, 200), (930, 280), (1370, 230)))])
marks = Group("marks", x=slide(LAP), children=[Rect(f"m{k}{n}", x=x + k * LAP, y=y, w=90, h=9, r=4, fill="#d9c08f") for k in (0, 1) for n, (x, y) in enumerate(((80, 735), (520, 745), (1000, 735), (1400, 745), (240, 985), (760, 995), (1240, 985), (60, 1245), (620, 1255), (1130, 1245), (1500, 1255)))])
run = lambda id, breed, x, y, mood, **k: look.pet(id, breed, x, y, 1.15, **k).feel(mood).walk(until=SECONDS, speed=LAP / SECONDS, run=True).element(SECONDS)
composition = illustration(Rect("sky", x=W / 2, y=H / 2, w=W, h=H, fill="#cdeafa"), ground, Rect("grass", x=W / 2, y=560, w=W, h=100, fill="#b9dc9a"), Rect("track", x=W / 2, y=980, w=W, h=740, fill="#ecdcb8"), marks,
                           run("fox", "red_fox", 230, 730, "determined"), run("cat", "calico", 830, 745, "serious"), run("husky", "husky", 270, 985, "excited"), run("bun", "dutch", 810, 985, "joyful"), run("dach", "dachshund", 280, 1245, "dazzled", extras=("scarf",)), run("pup", "tabby", 840, 1245, "happy", young=True),
                           width=W, height=H, background="#cdeafa", duration=SECONDS)
