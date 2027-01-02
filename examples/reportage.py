"""A narrated piece of news in which the picture is made of evidence: a streamer, an AI and a game that was not out yet. Made with `vectorframes.reportage`, on the seconds of a voice and of a song that are not in the repository.

    python -m vectorframes voice lines.txt --test -o voice.wav                 # the phrases on their seconds; its .json is reportage_words.json
    python -m vectorframes preview examples/reportage.py --count 48
    python -m vectorframes song music.wav --over examples/reportage.py --voice voice.wav -o /tmp/reportage/mix.m4a
    python -m vectorframes render examples/reportage.py --parts -o /tmp/reportage/film.mp4

Facts (checked 2027-01-02). Insert Future, 25 Dec 2026: the broadcast of 21 Dec, the question to the chat, about 20 minutes to a partly playable prototype made with Claude, a game by one person for over a year, the e-mail that asked for credit, unanswered
as of 22 Dec, the U.S. Copyright Office on ideas. GamesRadar+, 23 Dec: "disappointed and stressed out", "ended up being better". Game*Spark, 24 Dec: he will not release it, and says that the original resembles Kerbal Space Program. The Nerd Stash, 22 Dec: 14.8 million followers.
xQc is a caricature that does only what those sources say; whoever makes the game has not shown a face, and is drawn without one.
"""

import math
from itertools import pairwise
from pathlib import Path as File

from vectorframes import Composition, Ellipse, Group, Path, Rect, Scene, Text, animate
from vectorframes.animation import Fn, keys
from vectorframes.elastic import Stop, groove, perform
from vectorframes.irasuto_cast import saved
from vectorframes.irasuto_props import bulb, desk, envelope, laptop, mic
from vectorframes.kinetic import H, Hit, W, backdrop, flip, handheld, heard, join, odometer, punch_in
from vectorframes.lyric import word
from vectorframes.moves import breathe, drop, pop, shake
from vectorframes.particles import sparks
from vectorframes.reportage import dotted, heard_words, hud, icons, night, peaks, pixels, recap, riffle, search, spoken, target, wires
from vectorframes.shaders import Shader, flat, vignette

NIGHT, RED, LIGHT, YELLOW, CYAN, GREEN, PAPER, INK = "#0c0820", "#ff1f35", "#f6f2ff", "#ffc42e", "#25b7ff", "#19d27a", "#f4efe4", "#17121f"
words = heard_words(File(__file__).with_name("reportage_words.json"))
marks = [0.0, 2.9, 5.85, 8.75, 14.3, 16.8, 19.8, 22.35, 28.5, 29.65, 33.8, 35.1, 37.85, 42.5, 46.1, 49.8, 51.4333]
long = [round(b - a, 4) for a, b in pairwise(marks)]
BEAT = 0.3422 * 2                                                              # of the song: 175.4 bpm, felt at half
on = lambda k: [round(b - marks[k], 3) for i in range(80) if marks[k] <= (b := 0.30 + i * BEAT) < marks[k + 1] - 0.15]


def T(text: str, k: int) -> float:
    """Second of scene k in which a word is said."""
    return next(w.start for w in words if w.start >= marks[k] - 0.02 and w.text.lower() == text.lower()) - marks[k]


def say(id: str, k: int, text: str, **kw) -> Group:
    return spoken(id, text, words, marks[k] + kw.pop("after", 0.0), start=marks[k], **kw)


def host(k: int, x: float, y: float, size: float, **kw):
    """xQc, a flat caricature (characters/xqc.json)."""
    return saved("xQc", f"host{k}", x=x, y=y, size=size, **kw)


def maker(k: int, x: float, y: float, size: float, **kw):
    """Who makes the game, alone. Nobody has shown their face, so neither does the film."""
    return saved("desconocido", f"maker{k}", x=x, y=y, size=size, **kw)


def rocket(id: str, h: float = 420, fire=None, **kw) -> Group:
    """A rocket made at home: a bottle, fins of cardboard and tape."""
    g = Group(id, **kw)
    flame = Group(f"{id}f", y=150, scale_y=fire if fire is not None else Fn(lambda t: 1 + 0.28 * math.sin(41 * t) + 0.15 * math.sin(67 * t)), children=[
        Path(f"{id}f1", d="M-44 0Q-70 90 0 200Q70 90 44 0Z", fill="#ff8a1f"), Path(f"{id}f2", d="M-24 0Q-38 60 0 118Q38 60 24 0Z", fill="#fff0a0")])
    g.add(flame, Path(f"{id}a", d="M-70 40L-140 150L-62 128ZM70 40L140 150L62 128Z", fill="#c98f52"), Path(f"{id}b", d="M-74 130V-60Q-74 -130 -26 -168V-206H26V-168Q74 -130 74 -60V130Q0 156 -74 130Z", fill="#bdeaf7"),
          Path(f"{id}c", d="M-50 110V-54Q-50 -106 -18 -140", fill=None, stroke="#ffffff", stroke_width=14), Rect(f"{id}d", y=8, w=150, h=72, fill=RED), Path(f"{id}e", d="M-30 -206L0 -268L30 -206Z", fill=RED), Rect(f"{id}t", y=92, w=154, h=22, fill="#d9d4c6"))
    return g.scale(h / 420)


def flames(id: str, y: float, color: str, high: float, n: int = 15, speed: float = 1.0) -> Path:
    from vectorframes.elements import Outline

    def d(t: float) -> str:
        out = f"M-60 {H + 60}L-60 {y:.0f}"
        for i in range(n):
            a, step = -60 + (W + 120) * i / n, (W + 120) / n
            tall = high * (0.55 + 0.45 * math.sin(6.1 * speed * t + 2.3 * i) * math.sin(3.7 * speed * t + 1.1 * i * i))
            out += f"Q{a + step * 0.16:.0f} {y - tall * 0.35:.0f} {a + step * (0.5 + 0.2 * math.sin(5 * t + i)):.0f} {y - tall:.0f}Q{a + step * 0.84:.0f} {y - tall * 0.3:.0f} {a + step:.0f} {y:.0f}"
        return out + f"L{W + 60} {H + 60}Z"
    return Path(id, d=Outline(d), fill=color)


# 0 - the name, on fire
def page(k: int, color: str, ink: str, size: float, x: float, y: float, mood: str, pose: str) -> Group:
    a = host(f"p{k}", x, y, size).feel(mood).pose(pose)
    return Group(f"pg{k}", children=[Rect(f"pg{k}b", w=W, h=H, anchor="top_left", fill=color), backdrop(f"pg{k}h", "burst", color=ink, opacity=0.5, x=x, y=y - 500, speed=5), Shader(f"pg{k}s", [a.element(1)], flat(ink))])


s0 = Scene("fuego", long[0], RED, [
    riffle("rf", [page(0, RED, INK, 4.2, 540, 3000, "curious", "rest"), page(1, "#ff8a1f", "#7a0f1a", 2.6, 640, 2050, "excited", "point"), page(2, YELLOW, RED, 5.4, 420, 3900, "proud", "rest"), page(3, "#ff5a1f", INK, 1.9, 540, 1650, "excited", "cheer")], 0.0, step=0.17),
    Group("land", opacity=keys((0.68, 0), (0.69, 1, "hold")), children=[
        Rect("lb", w=W, h=H, anchor="top_left", fill=RED), backdrop("lr", "burst", color="#ff7a5c", opacity=0.6, speed=2.4),
        flames("f1", 1520, "#b3101f", 620, 9), flames("f2", 1640, "#ff8a1f", 520, 12, 1.3), flames("f3", 1760, YELLOW, 360, 15, 1.6)]),
    word("xqc", "xQc", 0.69, y=610, w=900, h=430, by="over", fill=LIGHT, sound="slam", beats=[T("fuego", 0)]),
    Group("sm", x=540, y=1940, children=[groove(host(0, 0, 0, 1.15).feel("excited").pose("cheer", at=T("fuego", 0) - 0.1).element(long[0]), [0.98, 1.67, 2.35], x=0, y=0)], scale_x=keys((0.9, 0), (1.3, 1, "punch")), scale_y=keys((0.9, 0), (1.3, 1, "punch"))),
    say("t0", 0, "xQc= acaba de / prender ^fuego / a internet", y=1010, w=800, size=84, accent=YELLOW),
    *(heard(Group(f"sp{i}", x=x, y=1180, children=[sparks(f"sq{i}", T("fuego", 0) + 0.05 * i, n=18, reach=560, color=YELLOW, dur=0.7)]), Hit(T("fuego", 0), "glass")) for i, x in enumerate((240, 840)))])

# 1 - live
a = host(1, 0, 760, 1.5).feel("curious").pose("type").feel("excited", at=T("juego", 1))
screen = Group("scr", x=540, y=1080, children=[Rect("scb", w=900, h=760, r=40, fill="#241a4a"), Group("sci", clip=Rect("scc", w=860, h=720, r=26), children=[
    Rect("scg", w=900, h=760, fill="#5a34ff"), Group("scx", x=-540, y=-820, children=[backdrop("scd", "burst", color="#a48bff", opacity=0.6, speed=2)]), a.element(long[1]), Group("mic", x=250, y=250, rotation=-14, children=[mic("mc", 90)])])])
live = Group("live", x=230, y=760, children=[Rect("lv", w=230, h=74, r=14, fill=RED), Ellipse("lo", x=-72, rx=14, fill="#ffffff", opacity=Fn(lambda t: 1.0 if t % 0.7 < 0.45 else 0.15)), Text("lt", text="EN VIVO", x=22, size=38, weight=900, fill="#ffffff")])
s1 = Scene("directo", long[1], NIGHT, [
    night("n1"), pixels("px1", [screen], 0.02, dur=0.55, box=(70, 680, 1010, 1480), cell=34, seed=3), hud("h1", ["21 DIC 2026", "en su directo"], seed=2, at=(128, 1560)),
    heard(animate(live, pop(at=0.5)), Hit(0.5, "pop", 230)),
    say("t1", 1, "Abrió en *directo* / la página de un juego / que *todavía* *no* *sale*", y=500, size=88, w=860),
    target("g1", 540, 1010, 330, 330, T("juego", 1), "STREAMER", leave=long[1])])

# 2 - the question
chat = ["JAJAJA", "hazlo", "no lo hagas", "hazlooo", "???", "dale", "qué", "nooo", "SÍ", "jajaj", "pobre", "hazlo ya"]
bubbles = Group("chat", children=[Group(f"ch{i}", x=(190, 850, 400, 720)[i % 4] + 30 * math.sin(i), y=Fn(lambda t, i=i: 1900 - ((620 * max(0.0, t - 0.06 * i)) % 1900) + 60 * (i % 3)), opacity=0.5, children=[
    Rect(f"cb{i}", w=70 + 27 * len(s), h=84, r=42, fill=("#3a2a78", "#54329e", "#2b2160")[i % 3]), Text(f"ct{i}", text=s, size=40, weight=700, fill="#d9ccff")]) for i, s in enumerate(chat)])
rob = T("robo", 2)
a = host(2, 540, 2400, 2.7).feel("curious").feel("excited", at=rob).pose("chin").pose("point", at=rob - 0.05)
body = a.element(long[2])
s2 = Scene("pregunta", long[2], NIGHT, [
    night("n2", glow=("#4a2bd6", "#ff6a1f")), bubbles, groove(body, on(2), x=540, y=2400, much=0.5),
    say("t2", 2, "y le preguntó / a su *chat:*", y=440, size=96, leave=T("si", 2) - 0.14),
    say("t2b", 2, "¿y si se lo", y=400, size=104, after=1.0),
    word("rb", "ROBO?", rob - 0.04, y=670, w=880, h=340, by="over", fill=LIGHT, shape="arch", sound="slam", beats=[rob + 0.5, rob + 0.85]), hud("h2", seed=5)])

# 3 - what was asked, and what came out
q, n = "un juego de cohetes caseros", T("veinte", 3)
s3 = Scene("maquina", long[3], NIGHT, [
    night("n3"), hud("h3", ["modelo: Claude", "según Insert Future"], seed=7, at=(128, 1330)), icons("ic3", "M0 -46L10 -10L46 0L10 10L0 46L-10 10L-46 0L-10 -10Z", opacity=0.16, waves=[0.1, n + 0.9]),
    peaks("pk", n - 0.15, dur=1.5, w=1080, h=720, y=1920),
    say("t3", 3, "Se lo describió a una / *inteligencia* *artificial*", y=480, size=84, leave=T("unos", 3) - 0.3),
    search("se", q, 0.28, cps=17, y=800, w=880, up=(T("unos", 3) - 0.1, 380)),
    dotted("d3", 20, n - 0.1, dur=0.75, size=520, w=760, y=760, unit=""), say("t3b", 3, "minutos", y=1040, size=120, after=3.0),
    say("t3c", 3, "ya tenía un *prototipo* / *jugable*", y=1190, x=450, w=620, size=76, after=3.4),
    animate(rocket("rk3", 330, x=850, y=1420, rotation=Fn(lambda t: 14 + 5 * math.sin(9 * t))), pop(at=T("prototipo", 3)), shake(at=T("jugable", 3)))])

# 4 - the original
fly = T("Sky", 4)
up = keys((0, 2300), (0.5, 1330, "back_out"), (fly - 0.28, 1330), (fly - 0.05, 1420, "in_out"), (fly + 0.75, -500, "expo_in"))
smoke = [Ellipse(f"sm{i}", x=540 + (i - 4) * 120 + 22 * math.sin(i * 3), y=Fn(lambda t, i=i: 1850 + 40 * (i % 3) - 210 * max(0.0, 1 - math.exp(-5 * (t - fly)))), rx=150, ry=130, fill="#ffffff", scale_x=keys((fly - 0.05, 0), (fly + 0.35, 1.3, "out")), scale_y=keys((fly - 0.05, 0), (fly + 0.35, 1.3, "out"))) for i in range(9)]
clouds = [Path(f"cl{i}", d="M-150 40Q-190 -20 -110 -34Q-80 -100 0 -72Q70 -110 104 -40Q180 -30 150 40Z", fill="#ffffff", opacity=0.85, x=(180, 900, 300, 820)[i], y=Fn(lambda t, i=i: -200 + (i * 560 + 300 * t + 1700 * max(0.0, t - fly) ** 1.5) % 2300)) for i in range(4)]
s4 = Scene("original", long[4], CYAN, [
    backdrop("b4", "burst", color="#ffffff", opacity=0.4, y=1300, speed=2), *clouds,
    heard(rocket("rk4", 560, x=Fn(lambda t: 540 + (9 * math.sin(60 * t) if fly - 0.28 < t else 0)), y=up, fire=Fn(lambda t: (0.5 if t < fly - 0.3 else 2.3) + 0.3 * math.sin(50 * t))), Hit(0.2, "whoosh", W / 2, 0.8, 0.5), Hit(fly - 0.03, "riser", W / 2, 0.7, 0.7)), *smoke,
    say("t4", 4, "El original se llama", y=330, size=74, fill=INK),
    word("w4a", "BASEMENT", T("Basement", 4), y=540, w=840, h=250, by="slab", fill=INK, sound="thump"), word("w4b", "TO THE", T("to", 4), y=730, w=420, h=110, by="rise", fill=LIGHT, sound="tick"), word("w4c", "SKY", fly, y=960, w=840, h=330, by="burst", shape="arch", fill=RED, sound="slam")])

# 5 - one person, more than a year
a = maker(5, 540, 1500, 1.35, acting=0.2).feel("determined").pose("type").feel("tired", at=T("más", 5)).pose("think", at=T("más", 5))
bench = Group("bn", children=[a.element(long[5]), Group("ds", x=540, y=1420, children=[desk("dk", 860)]), Group("lp", x=540, y=1262, children=[laptop("lt5", 330, back=True)])])
light = Path("lg", d="M420 0L-60 1920H1140L660 0Z", fill="#fff3c0", opacity=Fn(lambda t: 0.5 + 0.06 * math.sin(7 * t)))
s5 = Scene("sola", long[5], "#2a1f5c", [
    icons("ic5", "M-34 34L14 -14M6 -30A26 26 0 1 0 34 -2L16 2L2 -12Z", color="#8f7be0", opacity=0.5, waves=[0.0, T("más", 5)]), light,
    heard(perform(bench, Stop(0, 0, 1000), Stop(0.34, 0, 190), feel="jolly"), Hit(0.34, "thump")),
    animate(rocket("rk5", 170, x=860, y=1280, fire=0.0), pop(at=0.5), breathe()),
    say("t5", 5, "Lo hace / una *sola* *persona*", y=420, size=104, accent=YELLOW, leave=T("desde", 5) - 0.02),
    say("t5b", 5, "desde hace más de", y=300, size=76, after=1.0),
    odometer("yr", "365", T("más", 5) - 0.1, dur=0.5, size=330, y=500, fill=YELLOW), say("t5c", 5, "un= año=DÍAS~Y~MÁS", y=692, size=82, after=1.7)])

# 6 - how they took it
sad, tired = T("decepcionado", 6), T("estresado", 6)
a = maker(6, 540, 2350, 2.9).feel("worried").feel("dejected", at=sad).feel("exhausted", at=tired).pose("rest").pose("despair", at=tired)
rain = [Path(f"rn{k}", d="".join(f"M{(i * 173 + 90 * k) % 1180 - 50} {j * 260 + (i * 97) % 240 - 300}l-22 90" for i in range(8) for j in range(9)), fill=None, stroke="#9fd0ff", stroke_width=5 + 2 * k, opacity=0.35, x=Fn(lambda t, k=k: -((t * (900 + 400 * k)) % 260) * 0.244), y=Fn(lambda t, k=k: (t * (900 + 400 * k)) % 260)) for k in range(2)]
s6 = Scene("animo", long[6], "#16327a", [
    backdrop("b6", "waves", color="#7fb0ff", opacity=0.5, speed=3), groove(a.element(long[6]), on(6), x=540, y=2350, much=0.35), *rain,
    say("t6", 6, "Dijo sentirse / *decepcionado* / y *estresado*", y=480, size=112, accent=YELLOW),
    target("g6", 540, 1180, 560, 560, sad + 0.25, "QUIEN LO CREÓ", tag=YELLOW, leave=long[6]), hud("h6", ["según GamesRadar+"], seed=11, at=(128, 1700))])

# 7 - the other side, in three cards
c1, c2, c3 = T("Que", 7), 2.65, 4.25


def claim(k: int, title: str, note: str, color: str) -> Group:
    return Group(f"cm{k}", children=[Rect(f"cm{k}s", x=10, y=14, w=620, h=400, r=34, fill="#000000", opacity=0.25), Rect(f"cm{k}b", w=620, h=400, r=34, fill=PAPER), Rect(f"cm{k}h", y=-150, w=620, h=100, fill=color), Rect(f"cm{k}r", y=-183, w=620, h=34, r=17, fill=color),
                                     Text(f"cm{k}n", text=f"{k}", x=-262, y=-150, size=64, weight=900, fill="#ffffff"), Text(f"cm{k}w", text="xQc dice:", x=-220, y=-150, size=44, weight=800, align="start", fill="#ffffff"),
                                     *(Text(f"cm{k}t{i}", text=s, y=-34 + 78 * i, size=68, weight=900, fill=INK) for i, s in enumerate(title.split("/"))), Text(f"cm{k}o", text=note, y=150, size=32, weight=600, fill="#6b6478")])


put = lambda c, t, x, y, turn: heard(perform(c, Stop(0, x + 900, y + 500), Stop(t + 0.1, x, y, arc=160, turn=turn, dur=0.3), feel="jolly"), Hit(t + 0.1, "shutter"), Hit(t + 0.13, "thump", W / 2, 0.7))
a = host(7, 540, 2220, 1.75).feel("sceptic").pose("shrug").feel("proud", at=c1).pose("hips", at=c1).feel("serious", at=c2).pose("no", at=c2).feel("proud", at=c3).pose("point_up", at=c3)
s7 = Scene("respuesta", long[7], "#0f7a4a", [
    backdrop("b7", "burst", color="#7dffbd", opacity=0.5, speed=3, y=1400), groove(a.element(long[7]), on(7), x=540, y=2220, much=0.8),
    word("w7", "¿Y xQc?", 0.0, y=560, w=860, h=330, by="over", fill=LIGHT, leave=c1 - 0.12, sound="thump"),
    put(claim(1, "su versión/quedó mejor", "en su directo, 22 dic", "#0a5c38"), c1, 500, 560, -5), put(claim(2, "no piensa/publicarla", "lo hizo por entretenimiento", "#3a2bd6"), c2, 570, 610, 4), put(claim(3, "se parece a/Kerbal", "Kerbal Space Program", "#c4122f"), c3, 530, 660, -2)])

# 8 - meanwhile
s8 = Scene("mientras", long[8], NIGHT, [night("n8"), wires("wr", 0.0, beats=[T("tanto", 8)]), Rect("pl8", x=540, y=800, w=760, h=330, r=30, fill=NIGHT, opacity=0.86), say("t8", 8, "Mientras / tanto,", y=800, size=150)])

# 9 - the letter without an answer
post, none = T("escribió", 9), T("sin", 9)
letter = Group("env", children=[envelope("ev", 420, seal=RED)])
wake = [Path(f"wk{i}", d="M0 0H-300", y=i * 60 - 60, x=Fn(lambda t, i=i: -180 - 40 * math.sin(20 * t + i)), fill=None, stroke=CYAN, stroke_width=10, opacity=keys((post, 0), (post + 0.05, 0.9), (post + 0.5, 0))) for i in range(3)]
s9 = Scene("carta", long[9], NIGHT, [
    night("n9", glow=("#2b6bff", "#4a2bd6")), hud("h9", seed=13), icons("ic9", "M-44 -28H44V28H-44ZM-44 -28L0 8L44 -28", color="#6f8cff", opacity=0.25, waves=[post, none]),
    groove(maker(9, 250, 1560, 1.0).feel("pleading").pose("wave").feel("sad", at=none).pose("rest", at=none).element(long[9]), on(9), x=250, y=1560, much=0.5),
    perform(Group("evg", children=[*wake, letter]), Stop(0, 250, 1180, size=0.25), Stop(post + 0.4, 690, 930, arc=420, turn=-370, size=1.0, dur=0.55, sound="thump"), Stop(none + 0.05, 690, 1230, turn=14, size=0.9, dur=0.35, sound="thump"), feel="rubber"),
    say("t9", 9, "el creador le escribió / *pidiendo* *crédito.*", y=470, size=92, accent=CYAN, leave=T("Al", 9) - 0.08),
    say("t9b", 9, "Al veintidós=22 de diciembre:", y=340, size=70, after=1.9), say("t9c", 9, "sin=0", y=560, size=10, after=1.9, sound=None, fill=NIGHT),
    heard(word("w9", "0", none - 0.05, y=580, w=300, h=360, by="over", fill=RED, beats=[none + 0.4]), Hit(none - 0.05, "slam")), say("t9d", 9, "respuesta=respuestas", y=830, x=450, w=620, size=96, after=1.9)])

# 10 - the turn
mad = T("loco", 10)
s10 = Scene("loco", long[10], YELLOW, [
    backdrop("b10", "stripes", color="#ff8a1f", opacity=0.6, speed=7), say("t10", 10, "Y acá viene", y=440, size=120, fill=INK),
    heard(word("w10", "LO LOCO", mad - 0.1, y=800, w=940, h=480, by="burst", shape="waist", fill=INK, sound="slam"), Hit(mad - 0.12, "riser", W / 2, 0.8, 0.6), Hit(mad - 0.1, "slam")),
    groove(host(10, 300, 1760, 1.05).feel("surprised").pose("startled").element(long[10]), on(10), x=300, y=1760), groove(maker(10, 780, 1760, 1.05).feel("speechless").pose("cheeks").element(long[10]), on(10), x=780, y=1760)])

# 11 - the law
no = T("no", 11)
copy = Group("cc", x=540, y=1060, children=[Ellipse("cc1", rx=330, ry=330, fill=None, stroke=LIGHT, stroke_width=58), Path("cc2", d="M118 -112A162 162 0 1 0 118 112", fill=None, stroke=LIGHT, stroke_width=58)])
s11 = Scene("derechos", long[11], "#3a10a8", [
    night("n11", glow=("#ff2bd6", "#2b6bff")), pixels("pc", [copy], 0.05, dur=0.5, leave=T("derechos", 11) + 0.1, box=(150, 670, 930, 1450), cell=39, grain=0.75, seed=8, spray=YELLOW), hud("h11", ["U.S. Copyright Office", "protege obras, no ideas"], seed=17, at=(128, 1560)),
    *(heard(perform(bulb(f"bu{i}", 210), Stop(0, x, 2200), Stop(T("derechos", 11) + 0.02 + 0.09 * i, x, y, arc=120, dur=0.3), feel="rubber"), Hit(T("derechos", 11) + 0.02 + 0.09 * i, "pop", x)) for i, (x, y) in enumerate(((540, 1060), (270, 900), (800, 930), (330, 1330), (760, 1350)))),
    say("t11", 11, "La idea / de un juego", y=420, size=124, accent=YELLOW, leave=no - 0.05),
    say("t11b", 11, "^no tiene / *derechos* *de* *autor*", y=450, size=92, accent=YELLOW, after=0.9)])

# 12 - fifteen million against one
alone = T("contra", 12)
head = lambda id: Path(id, d="M0 -42A24 24 0 1 1 -0.1 -42M-44 46Q-44 10 0 10Q44 10 44 46Z", fill=RED)
crowd = Group("cw", opacity=keys((alone + 0.1, 1), (alone + 0.25, 0.0)), children=[icons("ic12", head, gap=124, size=0.95, opacity=0.5, waves=[0.1, T("millones", 12), alone - 0.1], speed=2)])
giant = Shader("gs", [host(12, 540, 2560, 3.2).feel("serious").pose("hips").element(long[12])], flat("#5c0614"))
small = maker(12, 0, 0, 0.62).feel("scared").pose("cheeks").feel("determined", at=alone + 1.1).pose("hips", at=alone + 1.1)
s12 = Scene("contra", long[12], NIGHT, [
    night("n12", glow=("#c4122f", "#4a2bd6")), crowd, Group("giant", y=keys((alone - 0.05, 1500), (alone + 0.3, 0, "back_out")), children=[giant]),
    Group("big", opacity=keys((alone - 0.1, 1), (alone + 0.05, 0)), children=[Rect("pl12", x=540, y=650, w=1000, h=640, r=40, fill=NIGHT, opacity=0.78), dotted("d12", 14.8, T("quince", 12) - 0.35, dur=0.9, size=380, w=800, y=620, form=lambda v: f"{v:.1f}".replace(".", ","), cell=10),
                                                                                   say("t12", 12, "Así= que= quedan casi", y=390, size=72), say("t12b", 12, "*millones* *de* *seguidores*", y=860, size=70, after=0.9)]),
    say("t12c", 12, "contra un / ^*solo* / *desarrollador*", y=560, size=100, after=2.3, accent=YELLOW),
    heard(Group("one", x=430, y=1500, children=[Path("sl", d="M-60 -1700L-250 30Q0 90 250 30L60 -1700Z", fill="#fff3c0", opacity=0.34), animate(Group("om", children=[small.element(long[12])]), drop(at=alone + 0.25, height=900))], opacity=keys((alone + 0.05, 0), (alone + 0.06, 1, "hold"))), Hit(alone + 0.55, "thump")), hud("h12", ["seguidores: Twitch + Kick", "según The Nerd Stash"], seed=19, at=(128, 1700))])

# 13 - everything that has been seen, and the question
robo = T("robo", 13)
shown = [(s0, 2.3), (s1, 2.5), (s2, 2.2), (s3, 4.6), (s4, 1.75), (s5, 2.4), (s6, 2.2), (s7, 5.5), (s9, 1.6), (s10, 1.1), (s11, 1.5), (s12, 2.2)]
s13 = Scene("muro", long[13], NIGHT, [
    recap("rc", shown, 0.0, dim=(0.5, 0.58)), say("t13", 13, "Entonces, ¿esto es", y=480, size=84, leave=robo - 0.2), word("w13", "INSPIRACIÓN", T("inspiración", 13), y=720, w=900, h=260, by="slab", fill=GREEN, leave=T("o", 13) - 0.08, sound="thump", beats=[T("inspiración", 13) + 0.34 * i for i in (1, 2, 3)]),
    word("w13b", "¿O ROBO?", robo - 0.08, y=680, w=900, h=420, by="over", shape="waist", fill=RED, stroke=LIGHT, stroke_width=10, sound="slam", beats=[robo + 0.4])])

# 14 - the two clocks
m20, year = T("veinte", 14), T("original", 14)
fast, slow = keys((m20 - 0.1, 0), (m20 + 0.3, 70, "punch")), keys((year, 0), (long[14] - 0.15, 700, "in_out"))
track = lambda id, y, c: Rect(id, x=540, y=y, w=860, h=120, r=18, fill=c, opacity=0.16)
s14 = Scene("relojes", long[14], PAPER, [
    backdrop("b14", "grid", color="#b9a98a", opacity=0.5, speed=3), track("tr1", 740, RED), track("tr2", 1440, "#1a5fd0"),
    say("t14", 14, "El parecido", y=370, x=130, align="start", size=84, fill=INK), say("t14b", 14, "tomó= ^veinte=20 ^minutos=min", y=540, x=130, align="start", size=84, fill=RED),
    Rect("b20", x=Fn(lambda t: 110 + fast.value(t) / 2), y=740, w=100, h=120, r=18, fill=RED, scale_x=Fn(lambda t: max(0.001, fast.value(t) / 100))),
    groove(animate(Group("hs", x=850, y=680, children=[host(14, 0, 0, 0.56).feel("proud").pose("hips").element(long[14])]), pop(at=0.1)), on(14), x=850, y=680),
    say("t14c", 14, "El original", y=920, x=130, align="start", size=84, fill=INK), say("t14d", 14, "^más de un ^año", y=1060, x=130, w=640, align="start", size=100, fill="#1a5fd0", after=2.0),
    Rect("b365", x=Fn(lambda t: 110 + slow.value(t) / 2), y=1440, w=100, h=120, r=18, fill="#1a5fd0", scale_x=Fn(lambda t: max(0.001, slow.value(t) / 100))),
    heard(Group("run", x=Fn(lambda t: 190 + slow.value(t)), y=1380, children=[Group("rn", y=Fn(lambda t: -abs(26 * math.sin(11 * t)) * (t > year)), children=[maker("14", 0, 0, 0.38).feel("determined").pose("guts").element(long[14])])]), Hit(year + 0.5, "roll", W / 2, 0.8, 1.1), Hit(long[14] - 0.25, "thump")),
    *(Rect(f"tk{i}", x=130 + 68 * i, y=1550, w=7, h=44, fill=INK, scale_y=keys((year + 0.1 * i, 0.3), (year + 0.1 * i + 0.2, 1, "punch"))) for i in range(13))])

# 15 - and you
left, right = host(15, 250, 1840, 1.3).feel("proud").pose("hips"), maker(15, 830, 1840, 1.3).feel("determined").pose("guts")
s15 = Scene("lado", long[15], "#1a5fd0", [
    Group("lf", clip=Rect("lfc", x=270, y=960, w=540, h=1960), children=[Rect("lfb", x=540, y=960, w=1100, h=1960, fill=RED), backdrop("lfr", "burst", color="#ff8a7a", opacity=0.6, speed=4)]), Group("rg", clip=Rect("rgc", x=810, y=960, w=540, h=1960), children=[backdrop("rgr", "burst", color="#8ac0ff", opacity=0.6, speed=-4)]),
    Path("zig", d="M30 -60L-40 480L40 440L-30 1000L44 960L-20 1500L30 1460L0 2000", x=Fn(lambda t: 540 + 9 * math.sin(38 * t)), fill=None, stroke=LIGHT, stroke_width=20), groove(left.element(long[15]), on(15), x=250, y=1840, much=1.3), groove(right.element(long[15]), on(15), x=830, y=1840, much=1.3),
    word("w15", "¿TÚ", 0.08, y=430, w=560, h=230, by="over", fill=LIGHT, sound="slam"), say("t15", 15, "de qué *lado* / estás?", y=720, size=140, accent=YELLOW, sound="thump")])

flip(s2, (rob - 0.04, RED))
flip(s7, (c2, "#2b1fa8"), (c3, "#8a0f24"))
flip(s12, (alone, "#a80f28"))
punch_in(s1, (T("todavía", 1), 1.13, 540, 560))
punch_in(s3, (T("prototipo", 3), 1.12, 540, 900))
punch_in(s5, (T("sola", 5), 1.13, 540, 900), (T("más", 5) - 0.1, 1))
punch_in(s9, (none, 1.12, 540, 620))
scenes = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15]
for k, sc in enumerate(scenes):
    if k not in (1, 3, 5, 9, 13):                                              # those whose camera already jumps, and the wall, which has its own
        handheld(sc, kicks=on(k), push=0.05, kick=0.018, sway=8, seed=k)
composition = Composition(scenes=join(scenes, "pixels:540,1100", "whip:left", "pixels", "flood:540,760", "whip:up", "goo:down", "whip:right", "zoom", "cut", "zoom:690,1200", "pixels:540,800", "whip:up", "zoom", "flood:540,700", "wipe"),
                          shutter=0.6, title="xQc y el juego que no había salido")
composition.overlay(vignette("vg", strength=0.3))

if (sound := File("/tmp/reportage/mix.m4a")).is_file():                        # the mix, if it has been made: neither the song nor the voice is kept in the repository
    from vectorframes.composition import Audio

    composition.audio = Audio(str(sound))
