"""Every tool with a name, in one square scene each; the id of a scene is the slug of its tool (`python -m vectorframes tools`).
    python -m vectorframes preview examples/tools.py --count 40
    python docs/images/tools.py                            # the pictures of README.md"""

import math
from pathlib import Path as File

from vectorframes import (
    Actor,
    Anim,
    BigEraser,
    BigHand,
    BigLens,
    BigMagnet,
    BigPencil,
    Camera3D,
    Chronology,
    Composition,
    Deform,
    Ellipse,
    Event,
    Globe,
    Gradient,
    Group,
    Key,
    Path,
    Picture,
    Rect,
    Scene,
    Shader,
    ShapeGuy,
    Text,
    WorldMap,
    animate,
    elastic,
    keys,
    kinetic,
    loop,
    lyric,
    promo,
    reportage,
    sprite,
)
from vectorframes.align import Word
from vectorframes.bigtools import part
from vectorframes.callouts import balloon, callout
from vectorframes.captions import caption_elements
from vectorframes.celebration import celebration
from vectorframes.character import Character
from vectorframes.charts import bars
from vectorframes.deform import squash, wave
from vectorframes.destruction import Destruction
from vectorframes.drawing import contact
from vectorframes.dynamic_text import dynamic
from vectorframes.faults import fault
from vectorframes.irasuto_cast import saved
from vectorframes.irasuto_props import cane
from vectorframes.irasuto_snake import Snake
from vectorframes.magic import magic
from vectorframes.motion import SplitText, counter, rise, spread
from vectorframes.moves import bounce, drop, headbop, heartbeat, pop, wiggle
from vectorframes.nature import bush, cloud, grass, ridge, tree, water
from vectorframes.particles import confetti, dust, rays, ring, sparks
from vectorframes.people import person, walk
from vectorframes.pixelscape import pixelscape
from vectorframes.pulse import Body, Vessel
from vectorframes.pulse.body import arrive, healed
from vectorframes.pulse.film import window
from vectorframes.scenery import scenery
from vectorframes.shaders import Blend, flicker, glitch, neon, vignette
from vectorframes.space import Space
from vectorframes.spectacle import spectacle
from vectorframes.strokes import arrow, mark, sparkle
from vectorframes.svgfile import load_svg
from vectorframes.technical import Iso, leader, phone, terminal
from vectorframes.textures import grain, halftone, hatch, misprint
from vectorframes.tricks import Glass, zipper
from vectorframes.weather import weather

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
valley = File(__file__).parents[1] / "styles" / "pixelbeat" / "images"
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
told = [Word(w, a, a + 0.2, pause_after=p) for w, a, p in (("Steam", 0.1, 0), ("se", 0.4, 0), ("queda", 0.55, 0), ("con", 0.85, 0), ("el", 1.0, 0), ("30%", 1.1, 1.0))]
show("texto-dinamico", kinetic.backdrop("tdb", "burst", opacity=0.3), Group("td", children=dynamic(told, y=540)), background="#2745ff")

show("subtitulos-vivos", Group("cap", x=90, y=-580, children=caption_elements(said, "bold_pop")), background="#33465f")

show("imagenes-reales", Rect("frame", x=360, y=480, w=560, h=560, r=24, fill="#ffffff", rotation=-4), Picture("photo", src=ASSETS / "potion.png", w=350, x=360, y=480, rotation=-4), sprite("slime", ASSETS / "slime_30x20.png", px=15, x=770, y=loop((0, 800), (0.35, 700, "out"), (0.7, 800, "in"))), background="#a8c686")

logo = load_svg("logo", "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect x='6' y='6' width='40' height='40' rx='8' fill='#d9553f'/><circle cx='74' cy='26' r='20' fill='#f2c14e'/><path d='M26 54L46 94H6Z' fill='#3f6f9a'/><rect x='54' y='54' width='40' height='40' rx='20' fill='#22304a'/></svg>", w=620, x=540, y=540)
for piece, t in zip(logo.parts, spread(4, 0.2, 0.5), strict=True):
    piece.scale(keys((t, 0), (t + 0.45, 1, "spring")))
show("logo-vectorial", logo)

show("makima", Ellipse("mk_halo", x=540, y=560, rx=430, fill="#ffffff"), saved("Makima", x=540, y=1010, size=1.32, turn=-0.5).feel("neutral", mouth="flat").feel("sly", at=0.5).pose("think", at=0.5).pose("point", at=1.7).element(D), background="#f3c9cc")

crew = [saved("jefe", x=215, y=960, size=1.0).feel("cross").pose("crossed", at=0.4).feel("furious", at=1.5), saved("musculoso", x=560, y=960, size=1.0).feel("happy").pose("guts", at=0.5), saved("abuela", x=890, y=960, size=1.0, turn=-0.7).hold(cane("cane")).feel("joyful", at=1.2),
        saved("bebé", x=735, y=1035, size=0.85).feel("neutral").feel("happy", at=1.0).pose("cheer", at=1.0)]
show("elenco-irasutoya", Rect("cast_floor", x=540, y=970, w=W, h=240, fill="#f3dcb4"), *(p.element(D) for p in crew), background="#fdf3dd")

walks = ShapeGuy("carrot", "carrot", x=300, y=930, size=520, legs=True, frame=SQ).enter("left", at=-0.5, how="strut", dur=1.6).feel("in_love", at=1.35, sign="hearts").act("hops", at=1.6)
flies = ShapeGuy("star", "star", x=790, y=800, size=360, frame=SQ).enter("right", at=0.1).look(walks, at=0.7).feel("sceptical", at=1.75).act("no", at=1.95)
show("shapeguys", Rect("sgf", x=540, y=970, w=W, h=220, fill="#c5e3c4"), flies.element(D), walks.element(D), background="#eaf6ee")

stall = scenery("noodle-stall", "night")
stall.stand(saved("Makima", size=1), "guest", tall=1.62)
show("escenarios-3d", Group("stall3d", y=-660, children=[stall.element("stall", D)]))

gale = weather("storm", "afternoon", strikes=(0.9, 2.1), seed=3)
soil = [ridge("hills", "#5f7583", height=260, seed=3, y=900), Rect("soil", x=540, y=990, w=W, h=240, fill="#5b6b5a"), tree("elm", "round", 560, "#5f8170", x=800, y=960), Group("home", x=330, y=900, children=[Rect("hw", y=-90, w=300, h=200, fill="#c9a98c"), Path("hr", d="M-190 -180L0 -330L190 -180Z", fill="#8a4f4a"), Rect("hd", x=-70, y=-60, w=74, h=140, fill="#6d4a3f"), Rect("hn", x=70, y=-100, w=84, h=84, fill="#ffdf8f")])]
show("efectos-climaticos", *gale.around(D, *soil, floor=930, horizon=880, w=W, h=W))

spell = magic("violet").motes("rise", n=26)
friend = Group("friend", x=290, y=965, children=[ShapeGuy("star_m", "star", x=0, y=0, size=300, idle=0, shadow=0).feel("determined", 0.9).element(D)])
spell.portal((740, 960), at=0.15, size=0.95).take(Group("ayer", x=540, y=170, children=[word("ayer_t", "AYER", 0, 0, 200, "#ffffff")]), at=1.1, dur=0.9)
spell.aura("power", at=0.9, on=friend)
night = Group("night", children=[Rect("dusk", x=540, y=540, w=W, h=W, fill="#33335f"), ridge("far_hills", "#45457c", height=300, seed=5, y=900), Rect("lawn", x=540, y=990, w=W, h=240, fill="#4d5a86")])
show("energia-y-magia", *spell.around(D, night, friend, w=W, h=W))
burst = spectacle("volcano", "afternoon", at=0.6)
shore = [ridge("dunes", "#6d8a72", height=120, seed=6, y=930), Rect("shore", x=540, y=1000, w=W, h=180, fill="#58705c"), tree("oak", "round", 420, "#4f7a5c", x=860, y=990), Group("house", x=250, y=960, scale_x=0.8, scale_y=0.8, children=[Rect("uw", y=-90, w=300, h=200, fill="#d9b48f"), Path("ur", d="M-190 -180L0 -330L190 -180Z", fill="#8a4f4a"), Rect("ud", x=-70, y=-60, w=74, h=140, fill="#6d4a3f"), Rect("un", x=70, y=-100, w=84, h=84, fill="#ffdf8f")])]
show("efectos-espectaculares", *burst.around(D, *shore, floor=930, horizon=880, w=W, h=W))

wreck = Destruction(seed=2).explosion(0.45, (620, 960), size=0.72, stones=11, linger=0.7).breaks(Group("shut", x=330, y=250, children=[Rect("shutp", w=470, h=150, r=26, fill="#fff6e2"), word("shutw", "ADIÓS", 0, 0, 110, INK)]), 0.5, floor=1000, n=12)
yard = [ridge("dhills", "#8fb3a8", height=230, seed=5, y=900), Rect("dsoil", x=540, y=990, w=W * 1.1, h=240, fill="#d8b98f"), Group("dhome", x=250, y=905, children=[Rect("dw", y=-110, w=300, h=240, fill="#e9c9a4"), Path("dr", d="M-190 -220L0 -370L190 -220Z", fill="#c8553d"), Rect("dd", x=-70, y=-60, w=74, h=140, fill="#6d4a3f"), Rect("dn", x=70, y=-120, w=84, h=84, fill="#8fc1d6")])]
show("efectos-de-destruccion", *wreck.around(D, *yard, floor=900, w=W, h=W), background="#bfe0ea")
yard = [Rect("fsky", x=540, y=540, w=W, h=W, fill="#8fc9e6"), ridge("fhills", "#6fa287", height=260, seed=3, y=900), Rect("fsoil", x=540, y=990, w=W, h=240, fill="#d9b98a"), tree("felm", "round", 560, "#4f8f6a", x=800, y=960), Group("fhome", x=330, y=900, children=[Rect("fw", y=-90, w=300, h=200, fill="#f0d9b8"), Path("fr", d="M-190 -180L0 -330L190 -180Z", fill="#c8553f"), Rect("fd", x=-70, y=-60, w=74, h=140, fill="#6d4a3f"), Rect("fn", x=70, y=-100, w=84, h=84, fill="#7fb9d8")])]
show("fallos-digitales", *fault("pixels", at=0.3, dur=1.2, cell=54).around(D, *yard, w=W, h=W))
party = celebration("coins", "noon", at=0.6, until=1.5, strength=1.0, seed=2).burst(Group("price", x=540, y=330, children=[Rect("pr_plate", w=800, h=270, r=36, fill="#fff6e2"), word("pr", "$ 1.999", 0, 0, 170, "#22304a")]), at=0.7)
show("efectos-de-celebracion", *party.around(D, Rect("lawn", x=540, y=820, w=W, h=520, fill="#9cc77a"), Rect("path", x=540, y=880, w=W, h=400, fill="#e9c48d"), floor=730, horizon=560, w=W, h=W))

globe = Globe("globe", y=540, r=400, view="Madrid", tilt=-10, frame=(W, W)).route(["Madrid", "Nueva York"], at=0.2, dur=1.8, follow=True, size=1.4)
show("globo-terraqueo", globe.element(D), background="#101b33")

atlas = WorldMap("atlas", y=540, h=W, view=(-118, -40, -30, 34), scale=1.3).country(["Brasil", "México", "Perú"], at=0.2, step=0.15).route(["Ciudad de México", "Lima", "Río de Janeiro"], at=0.6, dur=1.8, labels=["CDMX", "Lima", "Río"], style="dashed")
show("mapa-animado", atlas.element(D))

# ready movements: letters that drop, a radio that lives to the beat
BPM = 120
letters = [animate(word(f"dale{i}", c, 0, 0, 250, "#ffffff"), drop(at=0.1 + 0.09 * i, dur=0.36), headbop(bpm=BPM, at=1.0, offset=0.06 * i)) for i, c in enumerate("DALE")]
for i, e in enumerate(letters):
    letters[i] = Group(f"dalep{i}", x=(210, 445, 665, 860)[i], y=300, children=[e])
cone = lambda k, x: Group(f"cone{k}", x=x, y=0, children=[Ellipse(f"cn{k}", rx=112, fill="#10182b"), animate(Group(f"ci{k}", children=[Ellipse(f"cb{k}", rx=86, fill="#5b6b86"), Ellipse(f"cc{k}", rx=66, fill="#2c3a55"), Ellipse(f"cd{k}", rx=28, fill=GOLD)]),
                                                                                                                 heartbeat(bpm=BPM, amount=0.2))])
radio = Group("radio", children=[Path("handle", d="M-190 -170V-215Q-190 -250 -155 -250H155Q190 -250 190 -215V-170", fill=None, stroke=INK, stroke_width=26), Rect("rbox", w=640, h=350, r=44, fill=INK), Rect("rtop", y=-135, w=560, h=40, r=20, fill="#3d5078"),
                                  *(Rect(f"rb{k}", x=-230 + 52 * k, y=-135, w=30, h=20, r=6, fill=RED if k == 0 else GOLD) for k in range(4)), Rect("rwin", y=-20, w=150, h=96, r=14, fill="#8fc1b5"),
                                  *(Ellipse(f"rr{s}", x=36 * s, y=-20, rx=20, fill=INK) for s in (-1, 1)), cone(0, -205), cone(1, 205)])
notes = [Group(f"np{k}", x=x, y=y, children=[animate(Path(f"note{k}", d="M-22 40A24 18 0 1 1 -2 24V-60L46 -74V22A24 18 0 1 1 26 8V-40L-2 -32Z", fill=c), pop(at=t), wiggle(speed=1.6, amount=1.6, seed=k + 1))]) for k, (x, y, t, c) in enumerate(((150, 560, 1.0, RED), (930, 520, 1.25, TEAL), (965, 760, 1.5, RED)))]
show("movimientos-vivos", Ellipse("floor", x=540, y=958, rx=330, ry=26, fill="#c9962c"), Group("radiop", x=540, y=775, children=[animate(radio, pop(at=0.35), bounce(bpm=BPM, height=54, at=0.9))]), *letters, *notes, background=GOLD)

# the camera in 3D
cam = Camera3D("cam", width=W, height=W, lens=900, fog=("#141033", 900, 4200))
cam.floor("grid", 860, "#c65bff", field="#1d1547")
for k in range(9):
    cam.box(f"tower{k}", 190, 380 + 170 * (k * 5 % 4), 190, ("#3a5bd9", "#e2557f", "#2aa6a0")[k % 3], x=540 + (-1 if k % 2 else 1) * (620 + 90 * (k % 3)), y=860 - (380 + 170 * (k * 5 % 4)) / 2, z=300 + 380 * k)
cam.letters("solid", "3D", 460, 120, "#ffffff", "#ff4f8b", x=540, y=500, z=900)
cube = cam.box("dice", 170, 170, 170, GOLD, {f: [word(f"q_{f}", "?", 0, 6, 130, "#7a4d00")] for f in ("front", "back", "left", "right")}, x=930, y=770, z=560, ry=keys((0, 0), (D, 420, "linear")))
cam.to(0, 1.5, z=560, ry=-34, rx=-7).to(1.55, 1.2, z=760, ry=30, rx=-3).shake(0.12, 0.4)
show("camara-3d", cam.element(D), background="#141033")

# light made with shaders
wall = [Rect(f"brick{r}_{c}", x=c * 180 - (90 if r % 2 else 0), y=45 + r * 90, w=172, h=82, r=8, fill=("#1b2140", "#1e2547", "#191e3a")[(r * 3 + c) % 3]) for r in range(12) for c in range(8)]
sign = [Path("tube", d="M-330 -190H330Q390 -190 390 -130V130Q390 190 330 190H-330Q-390 190 -390 130V-130Q-390 -190 -330 -190Z", fill=None, stroke="#ffffff", stroke_width=12), word("on", "GAME", 0, -70, 190, "#ffffff")]
over = Blend("light", [Shader("over", [word("ov", "OVER", 0, 92, 190, "#ffffff")], neon("#4fd8ff", power=flicker(0.7, 0.6)), glitch([1.75], 0.4, 70), x=540, y=520)], "screen")
show("shaders", *wall, Ellipse("halo", x=540, y=520, rx=620, ry=430, fill=Gradient(((0, "#ff4fd8", 0.30), (1, "#ff4fd8", 0)), radial=True), opacity=flicker(0.15, 0.7)), Shader("sign", sign, neon("#ff4fd8", power=flicker(0.15, 0.7)), x=540, y=520), over,
     Rect("wet", x=540, y=1010, w=W, h=140, fill="#0c1024"), vignette("vig", W, W), background="#12162e")

# a drawing that behaves as jelly
jump = Anim([Key(0, 0), Key(0.55, 0), Key(0.95, -330, "out"), Key(1.35, 0, "in"), Key(D, 0)])
body = keys((0, 0), (0.3, 0.0), (0.55, 0.42, "in_out"), (0.68, -0.38, "out"), (0.95, -0.04), (1.33, -0.3, "in"), (1.43, 0.34, "out"), (1.62, -0.16, "in_out"), (1.8, 0.1, "in_out"), (1.98, -0.04, "in_out"), (2.15, 0, "in_out"))
slime = [Path("goo", d="M-210 0C-250 -10 -240 -120 -215 -190C-180 -320 -95 -370 0 -370C95 -370 180 -320 215 -190C240 -120 250 -10 210 0Z", fill="#7fce5c"), Path("goo2", d="M-150 -240C-130 -300 -90 -330 -40 -338", fill=None, stroke="#c9f2b0", stroke_width=24),
         *(Ellipse(f"eye{k}", x=k * 78, y=-205, rx=46, ry=54, fill="#ffffff") for k in (-1, 1)), *(Ellipse(f"pup{k}", x=k * 70, y=keys((0, -205), (0.5, -205), (0.65, -225), (1.0, -190), (1.5, -205)), rx=20, ry=26, fill=INK) for k in (-1, 1)),
         Path("lips", d="M-52 -112Q0 -58 52 -112Q0 -92 -52 -112Z", fill=INK)]
ground = Deform("ground", [word("boing", "BOING", 540, 942, 250, "#ffffff")], squash(keys((0, 0), (1.35, 0), (1.45, 0.26, "out"), (1.62, -0.14, "in_out"), (1.8, 0.12, "in_out"), (2.0, 0, "in_out")), "bottom"), wave(keys((0, 0), (1.35, 0), (1.5, 16), (2.6, 0, "out")), 320, 2.4))
show("deformacion-elastica", ground, Group("slimep", x=540, y=jump, children=[Group("slimeg", y=846, children=[Deform("slime", slime, squash(body, "bottom"))])]), background=RED)

# lines by hand
offer, ever = word("offer", "Es gratis", 540, 330, 170), word("ever", "para siempre", 540, 520, 130)
show("trazos-a-mano", mark(part(offer, "gratis"), "highlight", at=0.2, color=GOLD, id="hi"), offer, ever, mark(part(offer, "gratis"), "circle", at=0.5, color=RED, id="ci", width=16), mark(ever, "scratch", at=1.0, color=INK, width=17),
     arrow("why", (330, 790), (420, 590), at=1.45, bend=-0.35, color=RED, width=18), word("month", "solo 1 mes", 540, 870, 110, RED, opacity=keys((0, 0), (1.25, 0), (1.35, 1))), mark((250, 815, 830, 925), "double", at=1.85, color=RED, id="db", width=16),
     sparkle("spk", at=0.9, x=905, y=190, color=GOLD, size=90))

# the inside of a body: what a venom does, and how it heals
wall = Vessel(cut={(1, 0, 0): healed(0.5, 2.3, 0.3), (1, 0, 1): healed(0.8, 2.5, 0.3), (1, 1, 1): healed(0.65, 2.4, 0.3)}, gap={(1, 0): healed(1.0, 2.2, 0.3)})


def inside(c, t):
    b = Body(c, t, at=(33, 40), zoom=1.05, centre=(180, 320), loop=D * 4)
    b.tissue(max(0.0, min(1.0, t - 0.8) * (1 - max(0.0, t - 2.0) / 0.8)))
    b.vessel(wall, t, flow=t, mood="wow" if 0.5 < t < 2.2 else "happy")
    for k in range(5):
        b.spill(wall, 1, 0, k, t - 1.05 - 0.2 * k)
    for (n, side), cut in {(0, -1): 0.5, (1, 1): 0.8}.items():
        x, y = arrive(t - cut + 0.1, (33 + 190 * side, 260), wall.thread(1, 0, n)) if t < 1.0 else arrive(t - 1.4, wall.thread(1, 0, n), (33 + 110 * side, 140))
        b.toxin(x, y, bite=float(0 <= t - cut < 0.15), asleep=min(1.0, max(0.0, (t - 1.9 - 0.15 * n) / 0.12)))
        if t > 1.5:
            b.antibody(*arrive(t - 1.9 - 0.15 * n, (33, -20), b.toxin_middle(x, y)), 0.8, grip=float(t > 1.9 + 0.15 * n))


show("cuerpo-por-dentro", window("in", inside, x=540, y=540), background="#120a2c")


def two(c, t):
    b = Body(c, t, centre=(180, 320), loop=D * 4)
    b.tissue()
    b.red(-85 + 22 * t, -30 + 12 * math.sin(3 * t), 46, mood="calm")
    b.platelet(95, 78, 38, awake=min(1.0, max(0.0, (t - 1.2) / 0.2)), mood="happy")


show("nombres-y-globos", window("in2", two, x=540, y=540), callout("nm", "GLÓBULO ROJO", lambda t: (540 + 3 * (-85 + 22 * t) + 40, 450 + 36 * math.sin(3 * t) - 90), (690, 170), start=0.4, end=D - 0.2, note="lleva el oxígeno", size=62),
     balloon("sp", "¡Yo tapo la herida!", (800, 670), to=(420, 890), start=1.3, end=D - 0.2, size=62), background="#120a2c")
boot = Path("boot", d="M-60 -330V-70C-60 -40 -70 0 -66 0H150C150 -44 110 -72 66 -84V-330Z", fill="#8a5a3c", x=250, y=900)
sole = Path("sole", d="M-74 -14H156V16H-74Z", fill="#4b3226", x=250, y=900)
bite = Snake("viper", 790, 920, 1.5, facing=-1).feel("angry", at=0.4).strike(1.3, to=(330, 800)).feel("calm", at=2.0).element(D)
show("serpientes", Rect("grass", x=540, y=1000, w=W, h=240, fill="#bcd99a"), boot, sole, sparks("hurt", 1.3, color=RED, reach=190, x=330, y=800), bite, background="#e4f0d4")

# kinetic: three strikes in under three seconds, over a background that never stops
show("edicion-cinetica", kinetic.backdrop("kb", "burst", y=540, opacity=0.4),
     Rect("kf", x=540, y=540, w=W, h=W, fill="#2745ff", opacity=keys((0, 0), (1.35, 0, "hold"), (1.36, 1, "hold"))), kinetic.backdrop("kd", "dots", y=540, opacity=0.2),
     kinetic.letters("k1", "CADA", 0.05, by="arc", size=270, y=430, fill=INK, leave=1.1), kinetic.letters("k2", "FRAME", 0.5, by="rush", size=250, y=700, fill="#ffffff", leave=1.1),
     kinetic.odometer("k3", "100%", 1.45, dur=0.8, size=380, y=560, fill="#ffd22e"), background="#ff7a3c")

# elastic: somebody of rubber lands and laughs, a shape becomes others, and the letters have a body
show("movimiento-elastico", kinetic.backdrop("eb", "burst", y=700, opacity=0.24),
     elastic.bouncy_text("el1", "¡BOING!", 0.75, by="jump", size=230, y=215, fill=INK), elastic.Shifter("es", elastic.Pose(0, "circle", 800, 560, 250, "#1fcf95"), elastic.Pose(0.8, "star", 800, 520, 380, "#fff6e3"), elastic.Pose(1.7, "heart", 800, 540, 330, "#ff5a3c")),
     elastic.toon("et", elastic.Stop(0, 340, -200), elastic.Stop(0.42, 340, 980, dur=0.36), color="#7a5cff", size=360, legs=120, squirm=[(1.15, 2.4)], look=(0.7, -0.4)), background="#ffc928")

# living lyrics: a word that is scenery behind a shape that dances, and another that turns over its colours
beat = (0.1, 0.5, 0.9, 1.3, 1.7, 2.1)
show("letra-viva", kinetic.backdrop("lb", "burst", color="#ff5a78", opacity=0.5, y=540), lyric.word("lw", "RITMO", 0.0, y=450, w=980, h=720, shape="waist", fill="#1effc8", beats=beat[2:], sway=1.2),
     elastic.groove(Ellipse("lh", x=540, y=830, rx=250, ry=330, fill="#08080f"), beat, x=540, y=1100, much=1.2), Blend("lx", [lyric.word("lv", [(0.9, "VI"), (1.3, "VA")], y=760, w=900, h=300, by="slab", rough=0.03, boil=7)], "difference"), background="#f0123c")

# reportage: what was asked goes up, and a figure in lights takes its place
show("edicion-reportaje", reportage.night("rn"), reportage.peaks("rp", 1.1, h=420, y=1080), reportage.search("rs", "un juego", 0.15, y=520, w=860, up=(1.0, 200)),
     reportage.dotted("rd", 20, 1.15, dur=0.6, size=420, w=620, y=520, unit=""), reportage.target("rt", 540, 520, 660, 400, 1.9, "MINUTOS"), background="#0c0820")

# promo: a burger that is built, and the price that falls
show("anuncio-de-producto", kinetic.backdrop("pb", "burst", y=540, opacity=0.35), promo.price("pp", "$9.980", "$4.990", at=0.15, cut=0.8, now=1.5, size=300, y=230, ink="#e1251b", hot="#e1251b", width=800),
     promo.burger("pu", 620, x=540, y=940, lands=[0.1, 0.3, 0.5, 0.7, 0.9, 1.1]), promo.seal("ps", ["-50%"], 1.9, r=130, x=900, y=560), background="#ffc21a")

# tricks: a zip that opens a scene, where a glass fills
glass = Glass("glass", 330, 520, "#f2a33c", x=540, y=930, foam="#fff4d8").pour(0.95, 1.2, 0.8)
show("trucos-visuales", Ellipse("sun", x=540, y=560, rx=400, fill="#a9d4ca"), Rect("table", x=540, y=1000, w=W, h=160, fill="#5d8f86"), glass, zipper("zip", [word("zz", "ABRE", 540, 420, 330, "#ffffff")], at=0.15, dur=1.25, w=W, h=W, color=RED), background=TEAL)

composition = Composition(W, W, 30, scenes)
