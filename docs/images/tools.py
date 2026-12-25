"""The pictures of README.md: one GIF per named tool, one per piece of the library of movement, and the poses of the Mano Gigante. Run it after changing a tool:
python docs/images/tools.py [slug ...]        # `motion`: the whole library of movement, and its gallery in README.md; `motion-tricks-zipper`: one of them; `gallery`: only the table"""

import io
import re
import runpy
import subprocess
import sys
from pathlib import Path as File

from PIL import Image

from vectorframes import BigHand, Composition, Group, Rect, Scene, ShapeGuy, Text, library, preview
from vectorframes.audio import _ffmpeg
from vectorframes.bighand import POSES
from vectorframes.cli import load
from vectorframes.placeview import look
from vectorframes.scenery import GROUPS, SCENERY
from vectorframes.shapeguys_bodies import BODIES
from vectorframes.shapeguys_brows import BROWS
from vectorframes.shapeguys_face import MOODS

HOME, ROOT = File(__file__).parent / "tools", File(__file__).parents[2]
SECOND = {"Rig.turn": " que giran", "Rig.reach": " que alcanzan", "Liquid (letters)": ": letras"}
SAYS = {"relaxed": "relajada", "open": "abierta", "reach": "va a tomar", "pinch": "pinza", "spread": "va a agarrar", "grip": "agarre", "point": "señala", "fist": "puño", "thumb": "pulgar arriba", "cocked": "va a golpear"}

COVER = {"efectos-de-destruccion": 0.8, "mano-gigante-person": 1.6, "mano-gigante-cards": 1.4, "mano-gigante-flick": 0.8, "mano-gigante-pencil": 3.9, "mano-gigante-eraser": 1.9, "mano-gigante-magnet": 2.9, "mano-gigante-lens": 3.4,
         "globo-terraqueo-flight": 1.6, "globo-terraqueo-place": 3.3, "mapa-animado-country": 3.0, "mapa-animado-journey": 3.9, "mapa-animado-data": 3.0, "mapa-animado-voyage": 3.8,
         "linea-de-tiempo-road": 4.9, "linea-de-tiempo-tape": 7.2, "linea-de-tiempo-path": 5.2, "linea-de-tiempo-depth": 2.8, "linea-de-tiempo-lanes": 4.6,
         "shapeguys-wake": 1.8, "shapeguys-kinds": 3.2, "shapeguys-moods": 2.8, "shapeguys-brows": 2.0, "shapeguys-love": 3.2, "shapeguys-temper": 1.5, "shapeguys-present": 3.4, "shapeguys-dance": 2.4}     # the moment seen before the file moves; else at 60 %


def places(only=()):
    """The five moments of every ready place, painted in 3D by the browser, and the page that shows them all."""
    page = ["# Escenarios 3D: every ready place", "", "Each one at dawn, morning, noon, afternoon and night. Ask for it by its name in Spanish or English, with the hour: *\"en la cocina japonesa, de noche\"*.",
            "`python -m vectorframes place <name>` paints its sheet. This page is made by `python docs/images/tools.py escenarios-3d` (with names of places after it, only those are painted again)."]
    for group, names in GROUPS.items():
        page += ["", f"## {group}"]
        for name in names:
            if not only or name in only:
                sheet = Image.open(look(name, out=ROOT / "build" / "place")[0])
                sheet.crop((0, 24, sheet.width, sheet.height)).resize((1470, round((sheet.height - 24) * 1470 / sheet.width)), Image.Resampling.LANCZOS).save(HOME / f"escenarios-3d-{name}.jpg", quality=86, optimize=True)
                print(name)
            _, others, says = SCENERY[name]
            page += ["", f"### {others[0][0].upper()}{others[0][1:]} · `{name}`", f"{says[0].upper()}{says[1:]}.", "", f"![{others[0]}](images/tools/escenarios-3d-{name}.jpg)"]
    (ROOT / "docs" / "PLACES.md").write_text("\n".join(page) + "\n", encoding="utf-8")


SPELLS = {"portal": ("portal", 0.4, 3.0), "poder": ("poder", 0.6, 2.4), "calma": ("calma", 0.4, 2.4), "oscura": ("oscura", 0.4, 2.4), "particulas": ("particulas", 0.4, 2.4),
          "ciudad": ("ciudad", 2.6, 3.2), "latigo": ("oscura", 2.9, 1.6), "ola": ("particulas", 3.1, 2.2)}      # the same of examples/magic.py, with the name of each GIF; the last three cross to the next scene
CLIMATES = {"lluvia": (0.3, 2.4), "tormenta": (0.7, 2.8), "tornado": (0.8, 3.2), "calor": (0.7, 2.8), "arena": (0.5, 2.4)}      # scene of examples/weather.py: where its GIF begins, how long it is
NATURE = {"nieve": (0.8, 2.4), "ventisca": (0.9, 2.3), "niebla": (0.6, 2.6), "petalos": (1.4, 2.4), "otono": (1.0, 2.4), "aurora": (0.6, 2.4), "arcoiris": (0.3, 2.4), "filtracion": (0.3, 3.0)}      # of examples/nature.py
PARTIES = {"confeti": (0.3, 2.6), "fuegos": (1.4, 2.9), "monedas": (0.6, 2.6), "billetes": (0.6, 2.6), "fiesta": (0.3, 2.8)}      # the same, of examples/celebration.py
FAILURES = {"glitch": (0.6, 2.8), "azul": (0.8, 3.4), "apagon": (0.6, 3.6), "pixeles": (0.5, 3.4), "cambio": (0.3, 3.0)}
EVENTS = {"meteorito": (0.6, 2.9), "eclipse": (0.5, 2.6), "gravedad": (0.6, 3.4), "volcan": (0.8, 3.2), "tsunami": (1.2, 2.9)}      # the same of examples/spectacle.py
RUINS = {"explosion": (0.6, 2.6), "incendio": (0.6, 2.6), "terremoto": (0.5, 2.8), "derrumbe": (0.5, 2.8), "humo": (0.5, 2.8)}     # the same, of examples/destruction.py


def cut(example, prefix, table):
    """The GIFs of README.md that come from the finished video (minutes): the places are painted in 3D, which `gif` does not do. build/<example>.mp4 is used if it is there.
    table: scene: (where in it the GIF begins, how long it is), or name of the GIF: (scene, where, how long)."""
    video, starts, t = ROOT / "build" / f"{example}.mp4", {}, 0.0
    if not video.is_file():
        subprocess.run([sys.executable, "-m", "vectorframes", "render", str(ROOT / "examples" / f"{example}.py"), "-o", str(video)], cwd=ROOT, check=True)
    for s in load(str(ROOT / "examples" / f"{example}.py")).scenes:
        starts[s.id] = t
        t += s.duration
    for name, row in table.items():
        scene, at, dur = row if len(row) == 3 else (name, *row)
        out = HOME / f"{prefix}-{name}.gif"
        subprocess.run([_ffmpeg(), "-v", "error", "-y", "-ss", f"{starts[scene] + at:.3f}", "-t", str(dur), "-i", str(video), "-vf", "fps=10,scale=216:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=72:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", str(out)], check=True)
        print(f"{out.name}: {out.stat().st_size // 1024} KB")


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


def shapeguys():
    """Every body, mood and shape of brow of the ShapeGuys, with the names that the code uses."""
    paints = ("#f08a3c", "#5f9bd1", "#fbc93d", "#8cc474", "#f28bab", "#a78bc4")
    cells = []
    for k, name in enumerate(BROWS):
        cells += [ShapeGuy(f"g{k}_{n}", "circle" if k % 2 else "square", x=135 + k * 260, y=230 + n * 235, size=190, color=paints[k % 6], brows=name, idle=0, shadow=0, hover=0).feel(mood, 0).element(1)
                  for n, mood in enumerate(("neutral", "angry", "sad", "sceptical", "happy"))]
        cells.append(Text(f"t{k}", text=name, x=135 + k * 260, y=1230, size=44, fill="#4a4048", weight=700))
    im = Image.open(io.BytesIO(preview.frame_png(Composition(2870, 1290, 30, [Scene("brows", 1, background="#ffffff", elements=cells)]), 0.9))).convert("RGB")
    im.resize((1300, round(1300 * im.height / im.width)), Image.LANCZOS).save(HOME / "shapeguys-brows.jpg", quality=88, optimize=True)
    moods = [("circle" if k % 2 else "square", m, paints[(k * 5 + k // 9) % 6]) for k, m in enumerate(MOODS)]
    for name, rows, columns in (("moods", moods, 9), ("bodies", [(b, "neutral", None) for b in BODIES], 10)):
        cells = []
        for k, (body, mood, color) in enumerate(rows):
            x, y = 135 + k % columns * 260, 250 + k // columns * 300
            guy = ShapeGuy(f"g{k}", body, x=x, y=y, size=180, color=color, idle=0, shadow=0, hover=0).feel(mood, 0, sign=name == "moods")
            cells += [guy.element(1), Text(f"t{k}", text=mood if name == "moods" else body, x=x, y=y + 32, size=30, fill="#4a4048", weight=700)]
        comp = Composition(columns * 260 + 10, 300 * -(-len(rows) // columns) + 20, 30, [Scene(name, 1, background="#ffffff", elements=cells)])
        im = Image.open(io.BytesIO(preview.frame_png(comp, 0.9))).convert("RGB")
        im.resize((1300, round(1300 * im.height / im.width)), Image.LANCZOS).save(HOME / f"shapeguys-{name}.jpg", quality=88, optimize=True)


# ---- the library of movement: one GIF for each piece, and the table that shows them
FAMILIES = {"entrances": "Movimientos Vivos: entradas", "exits": "Movimientos Vivos: salidas", "loops": "Movimientos Vivos: mientras está en pantalla", "accents": "Movimientos Vivos: golpes y acentos",
            "camera": "Cámara 3D", "shaders": "Shaders", "deform": "Deformación Elástica", "strokes": "Trazos a Mano", "tricks": "Trucos Visuales"}
SHORT = {"motion-shaders-film", "motion-shaders-vhs"}                          # grain that changes everywhere: a second is enough, and it is a tenth of the file
SOFT = {"motion-shaders-leak", "motion-shaders-vignette"}                      # gradients, which need more colours
FIRST = {"motion-tricks-slice": 1.3, "motion-tricks-shatter": 1.05, "motion-shaders-dissolve": 1.0, "motion-tricks-iris": 0.95, "motion-tricks-splash": 0.85, "motion-tricks-bars": 0.85, "motion-tricks-zipper": 0.95, "motion-tricks-curtains": 1.0,
         "motion-tricks-peel": 1.1, "motion-tricks-scratch": 1.2, "motion-shaders-flicker": 2.2, "motion-shaders-glitch": 0.7, "motion-shaders-chroma": 0.9, "motion-moves-appear": 0.95}     # the moment seen before the file moves; else 1.6


def pieces():
    """family of the library, group of examples/motion.py, name in the code, Spanish name."""
    cells = runpy.run_path(str(ROOT / "examples" / "motion.py"))["CELLS"]
    for family in FAMILIES:
        for name in cells["moves" if family in library.MOVING else family]:
            if family not in library.MOVING or name in library.SPANISH[family]:
                yield family, "moves" if family in library.MOVING else family, name, library.spanish(family, name.partition(" ")[0].partition(".")[0]) + SECOND.get(name, "")


def picture(group, name):
    return f"motion-{group}-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def motion(only, some):
    if some and not only:
        return
    alone, total = runpy.run_path(str(ROOT / "examples" / "motion.py"))["alone"], 0
    (HOME / "motion").mkdir(exist_ok=True)
    for _, group, name, _ in pieces():
        slug = picture(group, name)
        if not only or "motion" in only or slug in only:
            out, _ = preview.render_gif(alone(group, name), HOME / "motion" / f"{slug.removeprefix('motion-')}.gif", width=240, fps=12.5 if slug in SHORT else 20, colors=220 if slug in SOFT else 96, end=1.2 if slug in SHORT else None, cover=0.6 if slug in SHORT else FIRST.get(slug, 1.6))
            total += out.stat().st_size
            print(f"{out.name}: {out.stat().st_size // 1024} KB", flush=True)
    print(f"motion: {total // 1024} KB")


def gallery(columns=5):
    """The table of README.md, between its two marks."""
    lines = []
    for family, title in FAMILIES.items():
        mine = [p for p in pieces() if p[0] == family]
        lines += [f"#### {title}", "<table>"]
        for k in range(0, len(mine), columns):
            lines.append("<tr>")
            for _, group, name, spanish in mine[k:k + columns]:
                code = name.partition(" ")[0].rstrip("_")
                lines.append(f'<td align="center"><img src="docs/images/tools/motion/{picture(group, name).removeprefix("motion-")}.gif" width="136" alt="{spanish}"><br><b>{spanish}</b><br><code>{code}</code></td>')
            lines.append("</tr>")
        lines += ["</table>", ""]
    file = ROOT / "README.md"
    before, _, rest = file.read_text(encoding="utf-8").partition("<!-- gallery: python docs/images/tools.py gallery -->\n")
    file.write_text(before + "<!-- gallery: python docs/images/tools.py gallery -->\n" + "\n".join(lines) + "<!-- end of the gallery -->" + rest.partition("<!-- end of the gallery -->")[2], encoding="utf-8")


def main(only):
    HOME.mkdir(exist_ok=True)
    jobs = [(s.id, Composition(1080, 1080, 30, [s]), 300) for s in load(str(ROOT / "examples" / "tools.py")).scenes if s.id != "escenarios-3d"]
    jobs += [(f"mano-gigante-{s.id}", Composition(1080, 1920, 30, [s]), 300) for file in ("bighand.py", "bigtools.py") for s in load(str(ROOT / "examples" / file)).scenes]
    jobs += [(f"{'globo-terraqueo' if s.id in ('flight', 'place') else 'mapa-animado'}-{s.id}", Composition(1080, 1920, 30, [s]), 320) for s in load(str(ROOT / "examples" / "world.py")).scenes]
    jobs += [(f"linea-de-tiempo-{s.id}", Composition(1080, 1920, 30, [s]), 240) for s in load(str(ROOT / "examples" / "chronology.py")).scenes]
    jobs += [(f"shapeguys-{s.id}", Composition(1080, 1920, 30, [s]), 220) for s in load(str(ROOT / "examples" / "shapeguys.py")).scenes]
    for name, comp, width in jobs:
        if not only or name in only:
            out, _ = preview.render_gif(comp, HOME / f"{name}.gif", width=width, fps=12.5, colors=96, cover=COVER.get(name, 0.6 * comp.duration))
            print(f"{out.name}: {out.stat().st_size // 1024} KB")
    if not only or "escenarios-3d" in only:
        places([w for w in only if w in SCENERY])
    if not only or "climates" in only:
        cut("weather", "efectos-climaticos", CLIMATES)
    if not only or "nature" in only:
        cut("nature", "efectos-climaticos", NATURE)
    if not only or "destruction" in only:
        cut("destruction", "efectos-de-destruccion", RUINS)
    if not only or "failures" in only:
        cut("faults", "fallos-digitales", FAILURES)
    if not only or "events" in only:
        cut("spectacle", "efectos-espectaculares", EVENTS)
    if not only or "parties" in only:
        cut("celebration", "efectos-de-celebracion", PARTIES)
    if not only or "magic" in only:
        cut("magic", "energia-y-magia", SPELLS)
    if not only or "poses" in only:
        poses()
    if not only or "shapeguys-sheets" in only:
        shapeguys()
    motion([w for w in only if w.startswith("motion")], bool(only))
    if not only or "motion" in only or "gallery" in only:
        gallery()


if __name__ == "__main__":
    main(sys.argv[1:])
