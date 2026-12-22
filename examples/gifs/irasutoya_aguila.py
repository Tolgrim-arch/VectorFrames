"""Vector-irasutoya, birds of prey: an eagle crosses the valley, a falcon dives, and a sparrow sees it all from its branch.
    python -m vectorframes gif examples/gifs/irasutoya_aguila.py"""

from pathlib import Path as File

from vectorframes import Path, Rect, keys
from vectorframes.drawing import curve
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
W, H, SECONDS = 1080, 1350, 7.6
peak = lambda i, x, y, w, c: [Path(f"{i}", d=curve([(x - w, H, "corner"), (x - w * 0.3, y + 160), (x, y, "corner"), (x + w * 0.36, y + 190), (x + w, H, "corner")]), fill=c), Path(f"{i}s", d=curve([(x - w * 0.17, y + 86, "corner"), (x, y, "corner"), (x + w * 0.19, y + 92, "corner"), (x + w * 0.08, y + 70, "corner"), (x + w * 0.01, y + 104, "corner"), (x - w * 0.08, y + 72, "corner")]), fill="#ffffff")]
valley = [Rect("sky", x=W / 2, y=H / 2, w=W, h=H, fill="#d6eefb"), look.sun("sun", 190, x=870, y=210), look.cloud("c1", 330, x=keys((0, 220), (SECONDS, 90, "linear")), y=270), look.cloud("c2", 240, x=keys((0, 720), (SECONDS, 540, "linear")), y=460),
          *peak("m1", 250, 640, 520, "#a9c3d6"), *peak("m2", 840, 560, 600, "#9bb7cd"), Path("hill", d=curve([(-60, 1120, "corner"), (220, 1040), (620, 1130), (1140, 1010, "corner"), (1140, 1400, "corner"), (-60, 1400, "corner")]), fill="#b9d99a")]
eagle = look.bird("eagle", "golden_eagle", -330, 760, 1.4, air=True).fly(330, 640, at=0.0, until=1.9, land=False).glide(1500, 740, at=1.9, until=5.0)
falcon = look.bird("falcon", "falcon", -380, 240, 1.6, air=True).glide(180, 330, at=3.6, until=4.6).dive(600, 860, at=4.6, until=5.5).fly(1330, 560, at=5.5, until=7.0, land=False)
sparrow = look.bird("sparrow", "sparrow", 560, 1150, 4.4, side=-1, shadow=False).feel("neutral").feel("curious", at=0.9).look_back(2.6).feel("surprised", at=4.9).feel("moved", at=6.2)
composition = illustration(*valley, eagle.element(SECONDS), falcon.element(SECONDS), look.branch("branch", 780, x=350, y=1146), sparrow.element(SECONDS), width=W, height=H, background="#d6eefb", duration=SECONDS)
