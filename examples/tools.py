"""Every tool with a name, in one square scene each; the id of a scene is the slug of its tool (`python -m vectorframes tools`).
    python -m vectorframes preview examples/tools.py --count 40
    python docs/images/tools.py                            # the pictures of README.md"""

from pathlib import Path as File

from vectorframes import (
    Actor,
    BigEraser,
    BigHand,
    BigLens,
    BigMagnet,
    BigPencil,
    Chronology,
    Composition,
    Ellipse,
    Event,
    Globe,
    Group,
    Path,
    Picture,
    Rect,
    Scene,
    Text,
    WorldMap,
    keys,
    loop,
    sprite,
)
from vectorframes.align import Word
from vectorframes.captions import caption_elements
from vectorframes.character import Character
from vectorframes.charts import bars
from vectorframes.drawing import contact
from vectorframes.motion import SplitText, counter, rise, spread
from vectorframes.nature import bush, cloud, grass, ridge, tree, water
from vectorframes.particles import confetti, dust, rays, ring, sparks
from vectorframes.people import person, walk
from vectorframes.pixelscape import pixelscape
from vectorframes.space import Space
from vectorframes.svgfile import load_svg
from vectorframes.technical import Iso, leader, phone, terminal
from vectorframes.textures import grain, halftone, hatch, misprint

W, D = 1080, 2.8
INK, PAPER, RED, GOLD, TEAL, BLUE = "#22304a", "#f5efe2", "#d9553f", "#f2c14e", "#8fc1b5", "#3f6f9a"
ASSETS = File(__file__).parents[1] / "projects" / "pixelrestore" / "assets"
scenes = []


def show(slug, *elements, background=PAPER):
    scenes.append(Scene(slug, D, background=background, elements=list(elements)))


def word(id, text, x, y, size, fill=INK, **kw):
    return Text(id, text=text, x=x, y=y, size=size, fill=fill, weight=900, **kw)


# the giant hand: a word goes and another comes
takes = BigHand("takes", arm="right", sleeve=RED, frame=(W, W)).grab(word("w1", "TUYO", 540, 640, 230, RED), at=0.7).leave(at=0.9, dur=0.4)
brings = BigHand("brings", arm="left", skin="#8a573d", sleeve=INK, frame=(W, W)).bring(word("w2", "ALQUILADO", 540, 640, 160, RED), at=1.75).release(at=1.9).leave(at=2.1)
show("mano-gigante", word("w0", "Este juego es", 540, 420, 110), takes.element(D), brings.element(D), background=GOLD)

# the four giant tools, alone; in the hand they are in examples/bigtools.py
SQ = (W, W)
pencil = BigPencil("pencil", frame=SQ, size=0.85, color=RED).arrow((190, 330), (520, 520), at=0.45, dur=0.35, bend=-0.25, width=20).reveal(tree("oak", "round", 560, x=700, y=960), dur=1.1).leave(at=2.35, dur=0.4)
show("lapiz-gigante", word("w0", "Un árbol", 300, 230, 110), pencil.element(D))

wrong = Group("wrong", children=[Rect("wr", x=540, y=600, w=760, h=250, r=40, fill=RED), word("wt", "BETA", 540, 605, 210, PAPER)])
show("goma-gigante", word("w0", "Versión final", 540, 300, 120), BigEraser("eraser", frame=SQ, label="BORRA").erase(wrong, at=0.6, dur=1.3).leave(at=2.1).element(D), background=TEAL)

bolts = [word(f"b{i}", c, x, y, 190, INK) for i, (c, x, y) in enumerate([("L", 170, 760), ("I", 330, 900), ("K", 520, 770), ("E", 720, 910), ("S", 900, 770)])]
show("iman-gigante", BigMagnet("magnet", frame=SQ, x=540, y=440, size=0.9).pull(*bolts, at=0.6, dur=0.45).move(460, 390, dur=0.3).move(560, 400, dur=0.3).drop(at=2.15).element(D), background=GOLD)

code = Group("code", children=[Rect("cb", x=540, y=540, w=940, h=520, r=36, fill="#1b2438"), *(Rect(f"c{i}", x=130 + x + w / 2, y=370 + 68 * i, w=w, h=20, r=10, fill=c) for i, (x, w, c) in enumerate([(0, 420, BLUE), (60, 560, TEAL), (60, 380, GOLD), (120, 500, TEAL), (60, 240, BLUE), (0, 90, BLUE)])),
                               Group("bug", x=690, y=506, children=[Ellipse("bb", rx=20, ry=14, fill=RED), Path("bl", d="M-12 -12L-18 -22M0 -14V-26M12 -12L18 -22M-12 12L-18 22M0 14V26M12 12L18 22", fill=None, stroke=RED, stroke_width=5)])])
show("lupa-gigante", BigLens("lens", code, frame=SQ, paper=PAPER, zoom=2.4, r=215, size=0.95).move(260, 400, at=0.1, dur=0.5).move(470, 640, dur=0.6).move(690, 506, dur=0.5).leave(at=2.35, dur=0.4).element(D))

lea = Character("lea", x=310, y=1010, size=1.3, body="woman_average", hair="curly", skin="#a8683f", top="hoodie", top_color=RED, bottom_color=INK, turn=0.4).feel("curious").feel("joyful", at=1.1).pose("wave", at=1.0).talk(1.2, 2.4)
max_ = Character("max", x=770, y=1010, size=1.3, body="man_slim", hair="side", hair_color="#c98a3a", skin="#f0c4a0", top="shirt", top_color=GOLD, bottom_color="#4f5a6a", extras=("glasses",), turn=-0.4).feel("thinking").pose("think").feel("happy", at=1.6)
show("personajes-geometricos", Rect("fl", x=540, y=1010, w=W, h=260, fill="#6fa598"), lea.element(D), max_.element(D), background=TEAL)

show("siluetas-articuladas", Ellipse("sun", x=760, y=420, rx=210, fill=GOLD), Rect("fl", x=540, y=1000, w=W, h=200, fill="#1b2438"),
     person("a", [*walk(0.2, 1.1), (1.5, "stand"), (1.8, "point", "out")], x=keys((0.2, -170), (1.1, -170 + 2 * 165 * 1.7, "linear")), y=900, size=1.7, color="#1b2438", anchor="ground"),
     person("b", "sit", x=850, y=770, size=1.6, color="#1b2438", head="bun", anchor="hip", flip=True), Rect("bench", x=860, y=835, w=250, h=130, r=10, fill="#1b2438"), background=RED)

pet = Actor("pet", color=RED, x=540, y=900, size=460).express("neutral").express("shocked", 0.6).act("startle", 0.6).express("happy", 1.4).act("jump", 1.5)
show("mascota-expresiva", contact("sh", 520, 540, 905), pet.element(D), background=GOLD)

sp = Space(horizon=470, eye=1.6, lens=1, light="left")
gx, gy, m = sp.at(0.1, 4.4)
guest = Character("guest", x=gx, y=gy, size=m * 1.68 / 660, body="woman_slim", hair="bun", top="coat", top_color=GOLD, skin="#e8b08c").feel("curious").gaze(-0.8, 0.2, at=0.8).gaze(0.8, 0.2, at=1.8)
show("escenario-en-perspectiva", sp.room("room", 5, 3, 6, "#d9cbb2", "#a5735a"), sp.opening("win", lambda u, v: (u, v, 6), -1.7, 1.1, 1.5, 1.3, "#8fc7d9", "#f5efe2"), sp.opening("pic", lambda u, v: (u, v, 6), 0.7, 1.2, 1.1, 0.9, RED, INK, bars=(1, 1)),
     sp.box("chest", -1.6, 4.8, 1.0, 1.1, 0.6, BLUE), guest.element(D), sp.box("table", 1.2, 3.4, 1.3, 0.75, 0.8, "#7a4f3f"))

show("naturaleza-viva", ridge("far", "#a9c4c0", height=300, seed=3, y=560), ridge("near", "#7fa88f", height=200, seed=8, y=660), cloud("c1", 420, x=keys((0, 260), (D, 330, "linear")), y=220), cloud("c2", 260, x=keys((0, 800), (D, 840, "linear")), y=330, seed=4),
     water("lake", W, 240, "#4f8fa8", x=540, y=780), Rect("bank", x=540, y=1000, w=W, h=230, fill="#6c9a4e"), tree("t1", "round", 620, x=250, y=960), tree("t2", "pine", 480, "#4f7f58", x=820, y=940, seed=5), bush("b", 300, flowers="#f2c14e", x=560, y=990), grass("g", 500, 60, "#557f3d", x=760, y=1060), background="#dcebe6")

show("paisaje-pixel", Group("art", y=-560, children=[pixelscape("px", "city", palette="dusk", seed=4, pan=keys((0, 0), (D, 46, "linear")))]))

iso = Iso(540, 640, scale=5.6)
chip = Group("chip", y=keys((0.4, 0), (1.1, iso.lift(42), "back_out"), (2.3, iso.lift(42)), (2.7, 0, "smooth")), children=[iso.box("body", -22, -22, 10, 44, 44, 8, RED)])
show("vista-isometrica", iso.box("base", -60, -45, 0, 120, 90, 10, "#cbbd9f", r=8), iso.cylinder("cap", 48, 20, 10, 9, 24, BLUE), chip, leader("n", iso.at(20, -10, 60), (760, 230), "Procesador", color=INK, t=1.1))

show("pantallas-y-terminal", terminal("t", ["$ git push origin main", ("dim", "Friday, 17:59"), ("error", "500 en producción")], times=[0.1, 1.1, 1.5], title="deploy", x=540, y=440), Group("ph", x=850, y=900, rotation=8, children=[phone("p", 330, screen=[Rect("s", x=147, y=130, w=240, h=120, r=16, fill=RED)])]), background=BLUE)

history = Chronology("tl", [Event("1989", "Game Boy", art=phone("tg", 200, screen=[Rect("tgs", x=88, y=120, w=140, h=150, r=8, fill="#9bb23c")])), Event("2004", "Nintendo DS"), Event("2017", "Switch")], form="tape", frame=SQ, color=RED, ink=INK, muted="#c9c1b0", gaps=True)
show("linea-de-tiempo", history.play(at=[0, 0.75, 1.5], dur=0.45).whole(at=2.2).element(D))

show("graficos-animados", bars("bars", {"Rust": 88, "Go": 52, "C++": 31, "PHP": 14}, focus="Rust", w=820, h=640, at=0.3, x=110, y=220))

show("particulas", rays("rays", x=540, y=560, r=900, color="#ffffff", opacity=0.14), word("ok", "¡100 %!", 540, 560, 210, "#ffffff"), confetti("conf", 0.5, x=540, y=820), ring("ring", 0.5, x=540, y=560), sparks("sp", 1.5, x=850, y=330), dust("du", 0.5, x=540, y=900, w=500), background="#5b4b8a")

pair = lambda id, x, finish: Group(id, x=x, y=600, scale_x=1.45, scale_y=1.45, finish=finish, children=[tree(f"{id}t", "round", 420, "#5f8f4e", y=190), Rect(f"{id}h", x=70, y=120, w=150, h=140, fill=RED), Path(f"{id}r", d="M-25 50L70 -30L165 50Z", fill=INK)])
show("hecho-a-mano", pair("clean", 235, None), pair("paint", 770, "handmade"), word("l1", "vector", 270, 1000, 60), word("l2", "a mano", 800, 1000, 60), background="#e9dcc0")

def slide(at):
    return keys((0.2, at), (1.3, at + 1080, "smooth"), (2.0, at + 1080), (2.7, at, "smooth"))


# examples/ cannot run the filter on its own frames, so the picture is the same landscape before and after it
valley = File(__file__).parents[1] / "styles" / "dithering" / "images"
show("filtro-dithering", Picture("clean", src=valley / "valley.jpg", w=W, x=540, y=540),
     Group("pix", mask=Rect("wipe", x=slide(-540), y=540, w=W, h=W, fill="#ffffff"), children=[Picture("dith", src=valley / "valley_dither.png", w=W, x=540, y=540, pixelated=True)]),
     Rect("edge", x=slide(0), y=540, w=10, h=W, fill="#ffffff"))

show("texturas-de-imprenta", grain("gr", W, W, x=540, y=540), halftone("ht", 900, 420, x=540, y=270, fill=RED), misprint("two", lambda id, color: Ellipse(id, x=330, y=740, rx=190, fill=color), (RED, BLUE), shift=(36, -22)), hatch("ha", 380, 380, x=770, y=740, wobble=2, stroke=INK, stroke_width=5, spacing=20, clip=Ellipse("cl", rx=190)))

title = rise(SplitText("ti", text="Funcionaba\nayer", by="char", size=170, x=80, y=300, mask=True, fill=INK, letter_spacing=-3), 0.1, leave=2.3)
show("texto-en-piezas", title, counter("n", 0, 48210, 0.6, 1.2, x=540, y=800, size=190, family="JetBrains Mono", fill="#ffffff", weight=800), background=RED)

STAR = "M0 -330L85 -100L330 -100L135 50L200 300L0 150L-200 300L-135 50L-330 -100L-85 -100Z"
HEART = "M0 290C-120 190 -330 70 -330 -110C-330 -230 -240 -290 -160 -290C-80 -290 -20 -240 0 -180C20 -240 80 -290 160 -290C240 -290 330 -230 330 -110C330 70 120 190 0 290Z"
show("metamorfosis", Path("shape", x=540, y=540, d=STAR, to=HEART, morph=keys((0.5, 0), (1.1, 1, "smooth"), (2.1, 1), (2.7, 0, "smooth")), fill=GOLD), background=INK)

said = [Word("Tu", 0.1, 0.3), Word("disco", 0.3, 0.7), Word("no", 0.7, 0.95), Word("está", 0.95, 1.2), Word("LLENO.", 1.2, 1.7, pause_after=0.2), Word("Está", 1.9, 2.1, 1), Word("sucio.", 2.1, 2.7, 1)]
show("subtitulos-vivos", Group("cap", y=-760, children=caption_elements(said, "bold_pop")), background="#33465f")

show("imagenes-reales", Rect("frame", x=360, y=480, w=560, h=560, r=24, fill="#ffffff", rotation=-4), Picture("photo", src=ASSETS / "potion.png", w=350, x=360, y=480, rotation=-4), sprite("slime", ASSETS / "slime_30x20.png", px=15, x=770, y=loop((0, 800), (0.35, 700, "out"), (0.7, 800, "in"))), background="#a8c686")

logo = load_svg("logo", "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect x='6' y='6' width='40' height='40' rx='8' fill='#d9553f'/><circle cx='74' cy='26' r='20' fill='#f2c14e'/><path d='M26 54L46 94H6Z' fill='#3f6f9a'/><rect x='54' y='54' width='40' height='40' rx='20' fill='#22304a'/></svg>", w=620, x=540, y=540)
for part, t in zip(logo.parts, spread(4, 0.2, 0.5), strict=True):
    part.scale(keys((t, 0), (t + 0.45, 1, "spring")))
show("logo-vectorial", logo)

globe = Globe("globe", y=540, r=400, view="Madrid", tilt=-10, frame=(W, W)).route(["Madrid", "Nueva York"], at=0.2, dur=1.8, follow=True, size=1.4)
show("globo-terraqueo", globe.element(D), background="#101b33")

atlas = WorldMap("atlas", y=540, h=W, view=(-118, -40, -30, 34), scale=1.3).country(["Brasil", "México", "Perú"], at=0.2, step=0.15).route(["Ciudad de México", "Lima", "Río de Janeiro"], at=0.6, dur=1.8, labels=["CDMX", "Lima", "Río"], style="dashed")
show("mapa-animado", atlas.element(D))

composition = Composition(W, W, 30, scenes)
