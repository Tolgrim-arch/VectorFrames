"""The pictures of README.md: one GIF per named tool, the poses of the Mano Gigante and four things it does. Run it after changing a tool:
python docs/images/tools.py [slug ...]"""

import io
import sys
from pathlib import Path as File

from PIL import Image

from vectorframes import BigHand, Composition, Group, Rect, Scene, Text, preview
from vectorframes.bighand import POSES
from vectorframes.cli import load

HOME, ROOT = File(__file__).parent / "tools", File(__file__).parents[2]
SAYS = {"relaxed": "relajada", "open": "abierta", "reach": "va a tomar", "pinch": "pinza", "spread": "va a agarrar", "grip": "agarre", "point": "señala", "fist": "puño", "thumb": "pulgar arriba", "cocked": "va a golpear"}

COVER = {"mano-gigante-person": 1.6, "mano-gigante-cards": 1.4, "mano-gigante-flick": 0.8, "mano-gigante-pencil": 3.9, "mano-gigante-eraser": 1.9, "mano-gigante-magnet": 2.9, "mano-gigante-lens": 3.4,
         "globo-terraqueo-flight": 1.6, "globo-terraqueo-place": 3.3, "mapa-animado-country": 3.0, "mapa-animado-journey": 3.9, "mapa-animado-data": 3.0, "mapa-animado-voyage": 3.8,
         "linea-de-tiempo-road": 4.9, "linea-de-tiempo-tape": 7.2, "linea-de-tiempo-path": 5.2, "linea-de-tiempo-depth": 2.8, "linea-de-tiempo-lanes": 4.6}     # the moment seen before the file moves; else at 60 %

def poses():
    """The ten poses, with the name that the code uses and what it means."""
    cells = []
    for k, name in enumerate(POSES):
        side = name == "thumb"
        hand = BigHand(f"h{k}", arm="right" if side else "top", size=0.62, cuff="#f3ece0" if k % 2 else None).pose({"like": name, "on": "hand"}, -1).move(0, 0, at=0, dur=0.1, arc=0)
        # each hand is cut to its cell, or the arm of the second row would cross the first
        cells.append(Group(f"c{k}", x=215 + k % 5 * 430, y=290 + k // 5 * 640, clip=Rect(f"r{k}", y=20, w=426, h=620), children=[
            hand.element(1), Text(f"n{k}", text=name, size=36, y=262, fill="#22304a", weight=800), Text(f"e{k}", text=SAYS[name], size=30, y=304, fill="#5b6472", weight=500)]))
    comp = Composition(2150, 1270, 30, [Scene("poses", 1, background="#f4efe6", elements=cells)])
    im = Image.open(io.BytesIO(preview.frame_png(comp, 0.9))).convert("RGB")
    im.resize((1300, round(1300 * im.height / im.width)), Image.LANCZOS).save(HOME / "mano-gigante-poses.jpg", quality=88, optimize=True)


def main(only):
    HOME.mkdir(exist_ok=True)
    jobs = [(s.id, Composition(1080, 1080, 30, [s]), 300) for s in load(str(ROOT / "examples" / "tools.py")).scenes]
    jobs += [(f"mano-gigante-{s.id}", Composition(1080, 1920, 30, [s]), 300) for file in ("bighand.py", "bigtools.py") for s in load(str(ROOT / "examples" / file)).scenes]
    jobs += [(f"{'globo-terraqueo' if s.id in ('flight', 'place') else 'mapa-animado'}-{s.id}", Composition(1080, 1920, 30, [s]), 320) for s in load(str(ROOT / "examples" / "world.py")).scenes]
    jobs += [(f"linea-de-tiempo-{s.id}", Composition(1080, 1920, 30, [s]), 240) for s in load(str(ROOT / "examples" / "chronology.py")).scenes]
    of = {"moves": "movimientos-vivos", "shaders": "shaders", "warps": "deformacion-elastica", "strokes": "trazos-a-mano", "tricks": "trucos-visuales"}
    jobs += [(f"{of[s.id]}-index", Composition(1080, 1080, 30, [s]), 480) for s in load(str(ROOT / "examples" / "motion.py")).scenes]
    for name, comp, width in jobs:
        if not only or name in only:
            out, _ = preview.render_gif(comp, HOME / f"{name}.gif", width=width, fps=12.5, colors=96, cover=COVER.get(name, 0.6 * comp.duration))
            print(f"{out.name}: {out.stat().st_size // 1024} KB")
    if not only or "poses" in only:
        poses()


if __name__ == "__main__":
    main(sys.argv[1:])
