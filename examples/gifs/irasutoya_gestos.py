"""Vector-irasutoya: two people go through the faces, hands and signs that belong together.
    python -m vectorframes gif examples/gifs/irasutoya_gestos.py"""

from pathlib import Path as File

from vectorframes import Group, keys
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
EACH, W, H = 1.5, 1080, 1080
LEO = {"hair": "short", "hair_color": "#231a1d", "skin": "#ffd2ab", "top": "polo", "top_color": "#45b5cb", "nose": "triangle"}
ANA = {"hair": "long", "hair_color": "#231a1d", "skin": "#ffd2ab", "top": "suit", "top_color": "#39404e", "nose": "triangle"}
ROWS = [("delighted", "invite", "stern", "ponder", "#fdf3dd"), ("wink", "like", "pleading", "clasp", "#fdeef0"), ("smug", "chin", "awestruck", "cheeks", "#e6f3fb"), ("queasy", "cover_mouth", "exhausted", "rest", "#eef0f6"), ("sheepish", "scratch_head", "dejected", "rest", "#fdf3dd")]
SECONDS = EACH * len(ROWS)
leo, ana = look.person("leo", 318, 1110, 1.38, **LEO), look.person("ana", 822, 1110, 1.38, **ANA)
pages = []
for n, (a, pose_a, b, pose_b, color) in enumerate(ROWS):
    t = n * EACH
    leo.feel(a, at=t).pose(pose_a, at=t)
    ana.feel(b, at=t).pose(pose_b, at=t)
    pages.append(Group(f"p{n}", opacity=keys((0, 1 if n == 0 else 0), (t or 0.01, 1, "hold")), children=[look.page(f"page{n}", color)]))
composition = illustration(*pages, leo.element(SECONDS), ana.element(SECONDS), width=W, height=H, background="#fdf3dd", duration=SECONDS)
