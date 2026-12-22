"""Every piece of the kit in one second each: `python -m vectorframes preview examples/kit.py --count 16`."""

from vectorframes import Composition, Ellipse, Group, Path, Rect, Scene, keys
from vectorframes.easing import spring
from vectorframes.motion import SplitText, Timeline, counter, drag, follow, rise, spread
from vectorframes.pixelscape import pixelscape
from vectorframes.technical import Iso, dimension, leader, phone, terminal
from vectorframes.textures import grain, halftone, hatch, misprint

INK, PAPER, RED, BLUE = "#1c1b19", "#ece6d8", "#c8553d", "#33586b"

scenes = [
    Scene(kind, 1.0, elements=[pixelscape("bg", kind, palette=pal, seed=3, pan=keys((0, 0), (1, 40, "linear")))])
    for kind, pal in (("mountains", "dusk"), ("city", "night"), ("forest", "mint"), ("sea", "ember"), ("space", "night"), ("cave", "ember"))
]

# exploded view: what is drawn on the chip rises with it
iso = Iso(540, 1050, scale=5.4)
chip = Group("chip", y=keys((0.1, 0), (0.7, iso.lift(45), spring(0.15))), children=[
    iso.box("body", -20, -20, 10, 44, 44, 8, BLUE),
    iso.on("mark", "M-10 -10L14 -10L14 14L-10 14Z", at=18, fill=None, stroke=PAPER, stroke_width=4),
    leader("name", iso.at(-8, 10, 18), (420, 760), "El procesador", color=INK, t=0.3),
])
scenes.append(Scene("iso", 1.0, background=PAPER, elements=[
    grain("paper", 1080, 1920, x=540, y=960), iso.box("base", -60, -45, 0, 130, 90, 10, "#c9b79c", r=8), iso.cylinder("cap", 50, 20, 10, 10, 26, RED), chip,
    dimension("depth", iso.at(70, -45), iso.at(70, 45), "90 mm", off=70, color=INK, t=0.2),
]))

scenes.append(Scene("phone", 1.0, background="#d9d2c3", elements=[
    phone("ph", 560, x=540, y=960, screen=[Rect("card", x=253, y=520, w=420, h=200, r=20, fill=RED)]),
    dimension("w", (260, 386), (820, 386), "71.5 mm", off=60, color=INK), dimension("h", (820, 386), (820, 1534), "147 mm", off=60, color=INK, plate="#d9d2c3"),
]))

scenes.append(Scene("terminal", 1.0, background=PAPER, elements=[
    terminal("t", ["$ rg TODO src/", ("dim", "src/main.rs"), "12: // TODO: cache", ("ok", "1 match")], times=[0, 0.6, 0.65, 0.7], cps=40, title="ripgrep", x=540, y=700),
    halftone("dots", 900, 500, x=540, y=1400, fill=RED),
]))

STAR = "M0 -200L50 -60L200 -60L80 30L120 180L0 90L-120 180L-80 30L-200 -60L-50 -60Z"
DISC = "M0 -180C99 -180 180 -99 180 0C180 99 99 180 0 180C-99 180 -180 99 -180 0C-180 -99 -99 -180 0 -180Z"
scenes.append(Scene("text", 1.0, background="#f3c14b", elements=[
    rise(SplitText("title", text="Este disco\nfuncionaba ayer", by="char", size=112, x=80, y=560, mask=True, fill=INK, letter_spacing=-2), 0.05),
    Path("shape", x=540, y=1080, d=STAR, to=DISC, morph=keys((0.1, 0), (0.9, 1, "smooth")), fill=INK),
    counter("n", 0, 48210, 0.1, 0.7, x=540, y=1500, size=130, family="JetBrains Mono", fill=INK),
]))

# a card that is carried: it leans with its speed, the tag that hangs from it arrives later
card = Rect("card", y=700, x=200, w=300, h=400, r=24, fill=RED)
Timeline(ease="smooth").to(card, 0.7, at=0.1, x=800)
card.rotation = drag(card.x, -0.012)
dots = [Ellipse(f"d{i}", x=140 + i * 100, y=1250, rx=30, fill=INK, scale_x=keys((t, 0), (t + 0.25, 1, "spring")), scale_y=keys((t, 0), (t + 0.25, 1, "spring")))
        for i, t in enumerate(spread(9, 0.1, 0.4, origin="center"))]
scenes.append(Scene("motion", 1.0, background=PAPER, elements=[
    card, Ellipse("tag", x=follow(card.x, 0.1), y=980, rx=40, fill=BLUE), *dots, hatch("shade", 320, 320, x=250, y=1550, wobble=2, stroke=INK, clip=Ellipse("round", rx=150)),
    misprint("two", lambda id, color: Ellipse(id, x=760, y=1550, rx=140, fill=color), (RED, BLUE), shift=(40, -20)),
]))

composition = Composition(scenes=scenes)
