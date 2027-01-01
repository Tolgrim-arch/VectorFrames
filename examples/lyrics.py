"""A lyric video without a voice-over: an office worker, a boss and a message at six. Made with `vectorframes.lyric` on the seconds of a song that is not in the repository.

    python -m vectorframes song song.m4a                          # where the beats and the accents are
    python -m vectorframes preview examples/lyrics.py --count 48
    python -m vectorframes song song.m4a --over examples/lyrics.py --level 0.85 -o /tmp/lyrics/mix.m4a  # the song, and over it the sound of what strikes
    python -m vectorframes render examples/lyrics.py --parts -o /tmp/lyrics/film.mp4

The words are ours. What was learnt from the reference, and with which figures: docs/research/LYRICS.md. To use it with another song, change CUTS and BEATS.
"""

import math
from itertools import pairwise
from pathlib import Path as File

from vectorframes import Composition, Ellipse, Group, Path, Rect, Scene
from vectorframes.animation import Fn, keys
from vectorframes.elastic import Stop, groove, perform, springy
from vectorframes.irasuto_cast import saved
from vectorframes.kinetic import Hit, W, backdrop, handheld, heard, join
from vectorframes.lyric import doodles, flash, hours, word
from vectorframes.rubble import crack
from vectorframes.shaders import Blend, Shader, flat, focus, glow, retimed, vignette

RED, MINT, LIME, PINK, GREEN, BLUE, YELLOW, INK, PAPER = "#f0123c", "#1effc8", "#d8ff00", "#ff1266", "#14ff8c", "#1200ff", "#ffee22", "#08080f", "#fbfbfd"
f30 = lambda t: round(t * 30) / 30
CUTS = [f30(t) for t in (0, 0.4, 1.25, 3.7, 6.95, 8.5, 10.2, 13.27, 15.03, 16.93, 18.3, 20.13, 21.63, 23.3, 25.1, 26.1667)]
LONG = [round(b - a, 5) for a, b in pairwise(CUTS)]
BEATS = [0.52, 0.95, 1.33, 1.95, 2.40, 2.82, 3.40, 3.87, 4.23, 4.72, 5.24, 5.66, 5.87, 6.28, 6.70, 7.14, 7.52, 7.91, 8.34, 8.54, 8.97, 9.37, 9.58, 9.98, 10.35, 10.80, 11.22, 11.84, 12.45, 12.85, 13.25, 13.73, 14.10, 14.52, 14.91, 15.32, 15.72, 16.17, 16.56, 16.92,
         17.37, 17.78, 18.24, 18.73, 19.00, 19.43, 19.83, 20.25, 20.66, 21.07, 21.48, 21.70, 22.11, 22.52, 22.92, 23.14, 23.54, 23.95, 24.36, 24.77, 25.22, 25.81]


def on(k: int) -> list[float]:
    """The beats of scene k, in its own seconds."""
    return [round(b - CUTS[k], 3) for b in BEATS if CUTS[k] - 0.02 <= b < CUTS[k + 1] - 0.1]


def S(k: int, t: float) -> float:
    """A second of the song, in scene k."""
    return t - CUTS[k]


def leo(k: int, x: float = 540, y: float = 1500, size: float = 1.5, **kw):
    return saved("empleado", f"leo{k}", x=x, y=y, size=size, **kw)


def jefe(k: int, x: float = 540, y: float = 1500, size: float = 1.5, tag: str = "", **kw):
    return saved("jefe", f"jefe{k}{tag}", x=x, y=y, size=size, **kw)


def again(e, tag: str):
    """The same figure a second time in the scene."""
    return retimed(e, lambda t: t, f"_{tag}")


def go(*ks, freq: float = 3.2, damp: float = 0.42) -> springy:
    return springy(keys(*ks), freq, damp)


def floor(id: str, x, y: float, w: float = 300) -> Ellipse:
    return Ellipse(id, x=x, y=y, rx=w, ry=w * 0.09, fill="#dfe0ea")


# 0 - somebody is about to be called
a = leo(0, 0, 0, 1.4, facing="left").feel("curious").gaze(-1, -0.2)
s0 = Scene("shh", LONG[0], PAPER, [floor("f0", 560, 1510), perform(a.element(LONG[0]), Stop(0, 560, 1510), Stop(0.36, 690, 1510, arc=60, dur=0.16, sound=None), feel="nervous"),
                                   word("w0", "shh...", 0.0, x=420, y=400, w=None, h=115, wide=1.35, by="slab", fill=INK)])

# 1 - his name, in neon, behind his own shape
b1 = [0.0, *on(1)]
a = leo(1, 620, 1790, 1.6).pose("startled").feel("surprised")
s1 = Scene("leo", LONG[1], "#07060e", [
    word("w1", "¡LEO!", 0.0, x=520, y=600, w=900, h=560, shape="wedge_left", by="over", fill="#0c1a18", stroke=GREEN, stroke_width=11, rough=0.06, boil=8, beats=b1[1:], sound="slam"),
    groove(Shader("n1", [a.element(LONG[1])], flat(PINK), glow(PINK, 20, 0.9)), b1, x=620, y=1790, much=1.3)])

# 2 - the boss comes out from behind him
t2, t3, t4 = S(2, 1.95), S(2, 2.37), S(2, 2.82)
a = leo(2, 300, 1560, 1.4, facing="back")
b = jefe(2, 0, 0, 1.2, facing="left").feel("cross").pose("hips").feel("enraged", at=t3).pose("point_up", at=t3).pose("scold", at=t4).talk(t2, 2.4)
pan = go((0, 0), (S(2, 3.3), 0), (S(2, 3.66), -420), freq=2.4, damp=0.6)
s2 = Scene("tarde", LONG[2], PAPER, [Group("pan", y=pan, children=[
    floor("f2", 300, 1560), floor("f2b", go((0, 420), (0.08, 420), (0.24, 745)), 1560, 280),
    perform(b.element(LONG[2]), Stop(0, 420, 1560, size=0.9), Stop(0.24, 745, 1560, arc=40, dur=0.16, sound="boing"), Stop(t3 + 0.16, 745, 1560, arc=130, dur=0.26, sound="thump"), Stop(t4 + 0.18, 760, 1560, arc=90, dur=0.2, size=1.08, sound="thump"), feel="jolly"),
    groove(a.element(LONG[2]), on(2), x=300, y=1560, much=0.8),
    word("w2", "llegas", S(2, 1.44), x=400, y=390, w=None, h=112, wide=1.35, by="slab", fill=INK),
    word("w2b", [(t2, "TAR"), (t3, "DE")], x=630, y=600, w=620, h=220, by="slab", fill=RED, rough=0.03, boil=7, beats=[t4]),
    word("w2c", "tu", S(2, 3.38), x=540, y=1680, w=None, h=120, wide=1.5, by="rise", fill=INK)])])

# 3 - the coffee; he is a black shape and the words strike behind and over him
on3 = on(3)
a = leo(3, 540, 2230, 2.05, facing="back")
body = lambda tag: groove(Shader(f"n3{tag}", [again(a.element(LONG[3]), tag)], flat("#000000")), on3, x=540, y=2230, much=0.7, id=f"g3{tag}")
ya, es, hie, lo, por, la = (S(3, t) for t in (4.47, 4.97, 5.24, 5.66, 5.90, 6.47))
s3 = Scene("cafe", LONG[3], RED, [
    backdrop("b3", "burst", color="#ff5a78", opacity=0.5, y=900, speed=2),
    word("w3", "CAFÉ", 0.0, y=800, w=1010, h=880, shape="waist", fill=MINT, beats=[x for x in on3 if x < es], leave=es - 0.11, sound="slam"),
    word("w3c", "ES", es, y=800, w=1040, h=1080, shape="wedge", fill=BLUE, beats=[hie, lo], leave=por - 0.1, sound="slam"),
    word("w3e", "POR", por, y=go((0, 800), (la, 800), (la + 0.06, 530)), w=1000, h=900, shape="wedge_left", fill=LIME, leave=la, sound="slam"),
    word("w3f", "POR", la, y=520, w=940, h=480, shape="wedge_left", fill=LIME, beats=[S(3, 6.7)], sound=None), word("w3g", "LA", la, y=1040, w=980, h=500, shape="wedge", fill=LIME, beats=[S(3, 6.7)], sound="slam"),
    body("a"),
    Blend("x3", [word("w3b", "YA", ya, y=1000, w=960, h=330, by="slab", fill="#ffffff", leave=es - 0.11)], "difference"),
    Blend("x3b", [word("w3d", [(hie, "HIE"), (lo, "LO")], y=830, w=960, h=640, shape="belly", by="burst", fill="#f8ec3c", beats=[lo], leave=por - 0.1, sound="slam")], "difference")])

# 4 - the meeting: the same boss, three times
on4 = on(4)
trio = [(540, 1620, 1.4, GREEN), (150, 1500, 1.15, "#4b54c8"), (930, 1500, 1.15, "#4b54c8")]
s4 = Scene("junta", LONG[4], "#05050c", [
    backdrop("b4", "squares", color="#3c44a8", opacity=0.75, speed=2.2, seed=4), Path("h4", d="M-60 1500Q200 1440 540 1478T1140 1470V1980H-60Z", fill="#343c8c"),
    word("w4", "JUNTA", 0.1, y=700, w=960, h=700, shape="belly", by="rise", fill=RED, rough=0.035, boil=7, beats=on4[1:], leave=S(4, 8.19), sound="slam"),
    *(groove(Shader(f"n4{i}", [jefe(4, x, y, z, f"{i}").feel("angry").pose(("explain", "point_up", "hips")[i]).element(LONG[4])], flat(c), *([glow(c, 14, 0.6)] if not i else [])), on4, x=x, y=y, much=1.4 - 0.3 * i, swing=1.6, id=f"g4{i}") for i, (x, y, z, c) in reversed(list(enumerate(trio)))),
    word("w4b", "que", S(4, 7.93), x=540, y=340, w=None, h=130, wide=1.4, by="drop", fill="#05050c", stroke="#ffffff", stroke_width=8),
    Blend("x4", [word("w4c", [(S(4, 8.19), "NA"), (S(4, 8.34), "DIE")], y=1150, w=860, h=230, by="slab", fill="#ffffff")], "difference")])

# 5 - white hot
on5 = on(5)
pid = S(5, 8.83)
face = Group("face", x=540, y=1010, opacity=keys((0, 0), (0.1, 1, "hold")), children=[
    Path("fa", d="M-120 0Q-85 -44 -50 0M50 0Q85 -44 120 0", fill=None, stroke=MINT, stroke_width=11, draw=keys((0.1, 0), (0.45, 1, "out"))), Path("fb", d="M-44 92Q0 44 44 92", fill=None, stroke=MINT, stroke_width=11, draw=keys((0.3, 0), (0.6, 1, "out"))),
    Path("fc", d="M96 30Q124 74 96 96Q68 74 96 30Z", fill="#48b9ff", y=Fn(lambda t: 150 * ((t * 1.25) % 1) ** 2), scale_x=Fn(lambda t: min(1, 4 * ((t * 1.25) % 1))), scale_y=Fn(lambda t: min(1, 4 * ((t * 1.25) % 1))))])
a = leo(5, 540, 1990, 2.1).pose("despair")
s5 = Scene("pidio", LONG[5], RED, [
    backdrop("b5", "burst", color="#ff4a68", opacity=0.6, y=900, speed=3), word("w5b", "¡PIDIÓ!", pid, y=640, w=1000, h=640, shape="flag", fill=LIME, rough=0.05, boil=7, beats=on5[2:], sound="slam"),
    groove(Group("white", children=[Shader("n5", [a.element(LONG[5])], flat("#ffffff"), glow("#ffffff", 30, 1.0)), face]), on5, x=540, y=1990, much=0.8),
    word("w5", "NADIE", 0.0, y=1400, w=640, h=180, by="cut", fill="#30303a", sway=0.6, beats=on5, sound=None)])

# 6 - he waits; the sky does not
on6 = on(6)
TOP, TALL = 430, 720
a = leo(6, 300, 1085, 0.84, facing="right").feel("bored").look_at((420, 760)).pose("crossed").pose("think", at=1.0).feel("determined", at=1.75).pose("guts", at=1.75).pose("grab", at=2.75, body="grab")
b = jefe(6, 760, 1085, 0.84, facing="left").feel("serious").pose("explain").talk(0, 3).pose("point_up", at=1.0).pose("explain", at=1.75).pose("hips", at=2.4)
dash = S(6, 13.05)
s6 = Scene("reloj", LONG[6], "#000000", [
    hours("sky", [(0, "day"), (S(6, 11.2), "dusk"), (S(6, 11.95), "night")], y=TOP, h=TALL),
    Group("stage", clip=Rect("sc", x=540, y=TOP + TALL / 2, w=W, h=TALL), children=[
        word("w6c", "Y", dash - 0.02, x=520, y=740, w=300, h=400, by="burst", fill=MINT, sound="thump"),
        groove(b.element(LONG[6]), on6, x=760, y=1085, much=1.1), groove(Group("la", x=go((0, 0), (dash - 0.3, 0), (dash, -90)), children=[a.element(LONG[6])]), on6, x=300, y=1085, much=0.8)]),
    word("w6", [(0.03, "mi"), (S(6, 10.45), "ras"), (S(6, 10.75), " el"), (S(6, 11.2), " re"), (S(6, 11.55), "loj,")], y=356, w=None, h=84, wide=1.12, by="burst", fill="#ffffff", lit=YELLOW, sway=0.4, sound="tick"),
    word("w6b", [(S(6, 11.95), "mi"), (S(6, 12.25), "ras"), (S(6, 12.45), " la"), (S(6, 12.74), " puer"), (S(6, 12.95), "ta")], x=490, y=1215, w=None, h=74, wide=1.05, by="burst", fill="#ffffff", lit=YELLOW, sway=0.4, sound="tick")])

# 7 - THE strike
on7 = on(7)
DY = 0.17
a = leo(7, 0, 330, 1.05, facing="right").pose("banzai").feel("excited")
b = jefe(7, 300, 1560, 1.15, facing="right").pose("cover").feel("scared")
fly = Group("fly", x=go((0, 430), (0.2, 600), (LONG[7], 590), freq=2), y=Fn(lambda t: 790 - 120 * math.sin(min(1, t / 1.5) * math.pi * 0.62) + 16 * math.sin(7 * t)), rotation=go((0, -40), (0.2, 34), (0.84, 22), (1.25, 42), freq=2, damp=0.3), children=[a.element(LONG[7])])
under = groove(b.element(LONG[7]), on7, x=300, y=1560, much=1.2)
s7 = Scene("huye", LONG[7], "#05030c", [
    Rect("r7", x=540, y=Fn(lambda t: 660 + 22 * math.sin(3 * t)), w=1140, h=go((0, 2400), (0.35, 900)), fill=RED), backdrop("b7", "stripes", color="#ff4a8c", opacity=0.14, speed=9),
    Blend("x7", [word("w7", "¡HUYE!", DY, y=930, w=900, h=820, shape="flag", by="over", fill="#3a18ff", rough=0.03, beats=[x for x in on7 if x > 0.3], kick=1.5, sound=None)], "screen"),
    under, fly, flash("fl", 0.0, [under, fly], ((YELLOW, RED), ("#05030c", RED)))])

# 8 - he lands, rolls and stays
dots = [S(8, t) for t in (15.72, 16.0, 16.36)]
a = leo(8, 0, 340, 1.0).pose("banzai").feel("relieved").feel("happy", at=0.75).pose("rest", at=0.6).feel("surprised", at=S(8, 16.5))
roll = perform(Group("rl", children=[a.element(LONG[8])]), Stop(0, 860, 620, size=1.1), Stop(0.34, 330, 1240, arc=40, dur=0.32, turn=-200, sound="thump"), Stop(0.72, 510, 1290, arc=170, dur=0.34, turn=-250, sound="boing"), feel="crisp")
breath = Group("br", x=480, y=1420, scale_y=Fn(lambda t: 1 + (0.05 * math.sin(6.5 * (t - 0.8)) if t > 0.8 else 0)), children=[Group("bri", x=-480, y=-1420, children=[roll])])
s8 = Scene("porfin", LONG[8], PAPER, [
    floor("f8", go((0, 800), (0.34, 320), (0.72, 500)), 1425, go((0, 60), (0.34, 250), (0.72, 430)).value(1.5)), breath,
    word("w8", [(0.0, "por fin"), *((d, ".") for d in dots)], x=520, y=480, w=None, h=118, wide=1.3, by="slab", fill=INK), word("w8b", "el", S(8, 16.56), x=330, y=690, w=None, h=150, wide=1.4, by="slab", fill=RED)])

# 9 - the telephone, and his reflection
on9 = on(9)
PHONE = lambda id: Group(id, children=[Rect(f"{id}a", w=58, h=104, r=12, fill="#20222e"), Rect(f"{id}b", y=-4, w=46, h=80, r=5, fill="#8ff0ff")])


def reader(k: int):
    return leo(k, 540, 1800, 1.75).hold(PHONE(f"ph{k}")).feel("curious").feel("worried", at=0.55 if k == 9 else 0).gaze(0.4, 0.6)


def room(k: int, t0: float = 0.0) -> list:
    """The wall, its mirror with light that crosses it, and him. Scenes 9 and 10 are the same place."""
    him = reader(k)
    d = LONG[k]
    shine = [Path(f"m{k}{i}", d="M-200 0L300 -260V-170L-200 90Z", y=Fn(lambda t, i=i: 500 + 620 * i + 60 * (t + t0)), x=90, fill="#ffffff", opacity=0.25) for i in range(3)]
    ghost = Shader(f"gh{k}", [Group(f"gg{k}", x=-640, children=[again(him.element(d), "g")])], focus(9))
    return [Rect(f"wl{k}", x=540, y=960, w=1400, h=2000, fill="#c9d0f4"), Rect(f"fl{k}", x=540, y=1790, w=1400, h=500, fill="#eef0ff"),
            Group(f"mr{k}", clip=Rect(f"mc{k}", x=60, y=960, w=330, h=2100), children=[Rect(f"mb{k}", x=60, y=960, w=340, h=2100, fill="#5a5f9c"), ghost, *shine]), Rect(f"me{k}", x=228, y=960, w=12, h=2100, fill="#f6f7ff"),
            groove(him.element(d), on(k), x=540, y=1800, much=0.7)]


s9 = Scene("jefe", LONG[9], "#c9d0f4", [*room(9),
    word("w9", "jefe", 0.0, x=650, y=300, w=None, h=120, wide=1.35, by="slab", fill=INK, stroke="#ffffff", stroke_width=7, beats=on9[1:]),
    word("w9b", "manda", S(9, 17.4), x=650, y=470, w=None, h=112, wide=1.3, by="slab", fill="#ff86b8", stroke="#ffffff", stroke_width=7), word("w9c", "UN", S(9, 18.0), x=835, y=905, w=None, h=100, wide=1.4, by="slab", fill="#ffffff", stroke=INK, stroke_width=9)])

# 10 - in two worlds
pan10 = go((0, 0), (S(10, 19.38), -40), (S(10, 19.55), -260), (S(10, 19.83), -640), (LONG[10], -860), freq=2.2, damp=0.7)
neon = [Rect("nb", x=1000, y=960, w=2400, h=2100, fill="#1c0808"), backdrop("nt", "torn", color=RED, opacity=1, seed=3), Group("nt2", x=1080, children=[backdrop("nt3", "torn", color=RED, opacity=1, seed=5)]),
        Path("ny", d="M300 2000L520 1560L760 2000ZM1250 2000L1560 1500L1700 2000Z", fill=YELLOW), Shader("n10", [groove(again(reader(10).element(LONG[10]), "neon"), on(10), x=540, y=1800, much=1.2)], flat("#9dff3c"), glow("#9dff3c", 12, 0.5))]
strip = Group("vert", x=780, y=go((0, 900), (S(10, 19.5), 900), (S(10, 20.1), 2100), freq=2), rotation=90, children=[word("w10", [(0.05, "MEN"), (S(10, 18.73), "SA"), (S(10, 19.0), "JE")], x=0, y=0, w=1240, h=250, by="burst", fill="#ffffff", beats=[S(10, 19.0)], sound="slam")])
s10 = Scene("mensaje", LONG[10], "#1c0808", [Group("pan10", x=pan10, children=[
    Group("two", children=[Rect("bg10", x=900, y=960, w=2600, h=2100, fill="#1c0808"), Group("nn", children=neon), Group("half", clip=Rect("hc", x=-60, y=960, w=1120, h=2100), children=room(10, LONG[9])), Blend("x10", [strip], "difference")]),
    word("w10b", "de", S(10, 19.43), x=1290, y=640, w=None, h=170, wide=1.3, by="burst", fill="#ffffff", stroke="#000000", stroke_width=14), word("w10c", "voz:", S(10, 19.72), x=1400, y=900, w=None, h=170, wide=1.3, by="burst", fill="#ffffff", stroke="#000000", stroke_width=14)])])

# 11 - monday
on11 = on(11)
a = leo(11, 0, 290, 0.84).pose("startled").feel("panicked")
s11 = Scene("lunes", LONG[11], "#21138a", [
    backdrop("b11", "beam", color="#aab6ff", opacity=0.9, speed=3),
    Blend("x11", [word("w11", "¡LUNES!", 0.03, y=760, w=900, h=800, shape="waist", by="burst", fill="#ff1f9a", rough=0.03, boil=6, beats=on11[1:], sound="slam")], "screen"),
    doodles("d11", 12, size=130, width=6, fps=6, seed=6),
    Group("fl11", x=540, y=Fn(lambda t: 1000 - 70 * (1 - math.exp(-5 * t)) + 20 * math.sin(4 * t)), rotation=go((0, 90), (0.12, -28), (LONG[11], 20), freq=1.5, damp=0.3), children=[a.element(LONG[11])]),
    word("w11b", "a las", S(11, 21.2), y=1235, w=None, h=130, wide=1.3, by="rise", fill="#ffffff", stroke=YELLOW, stroke_width=12)])

# 12 - six
on12 = on(12)
a = leo(12, 540, 1900, 2.1).feel("vacant").feel("crying", at=0.9)
clear = keys((0, 18), (0.5, 12), (0.95, 0, "out"))
glowing = Fn(lambda t: 0.25 + 0.55 * max([math.exp(-5 * (t - q)) for q in on12 if t >= q], default=0))
s12 = Scene("seis", LONG[12], "#0a0812", [
    backdrop("b12", "squares", color="#4a1030", opacity=0.6, speed=0.8, seed=9), backdrop("b12b", "burst", color="#ff1f4a", opacity=0.22, speed=4, y=700),
    Shader("f12", [word("w12", "SEIS", 0.06, y=560, w=940, h=470, shape="arch", by="over", fill=RED, beats=on12[1:], sound="slam")], focus(clear)),
    Shader("g12", [groove(a.element(LONG[12]), on12, x=540, y=1900, much=0.6)], focus(clear)),
    Blend("m12", [Rect("m12r", x=540, y=960, w=1200, h=2100, fill="#8f7fc0")], "multiply"), Blend("k12", [Group("k12o", opacity=glowing, children=[Shader("k12s", [Ellipse("k12e", x=540, y=1330, rx=150, fill="#ff3a5e")], focus(70))])], "screen"),
    heard(Group("cr", opacity=keys((0, 1), (0.45, 1), (0.95, 0)), children=[crack("ck", 0.0, reach=1250, dur=0.12, color=RED, lip=None, hot="#ffb0c0", arms=9, width=0.03, x=540, y=930)]), Hit(0.0, "glass"))])


# 13 - a smile of chalk, and who is behind
def grin(id: str, color: str) -> list:
    return [Path(f"{id}m", d="M-100 0Q0 120 110 -16Q0 46 -100 0Z", fill=None, stroke=color, stroke_width=11, draw=keys((0.2, 0), (0.5, 1, "out"))), Path(f"{id}e", d="M-96 -110Q-60 -150 -26 -106M36 -112Q72 -150 104 -104", fill=None, stroke=color, stroke_width=11, draw=keys((0.05, 0), (0.3, 1, "out")))]


on13 = on(13)
big = S(13, 24.22)
a = leo(13, 540, 1560, 1.6).pose("hips")
giants = [groove(Group(f"gi{i}", y=go((0, 1300), (big - 0.02, 1300), (big + 0.14, 0), freq=2.6), children=[Shader(f"n13{i}", [jefe(13, x, 1560, 1.75, f"{i}").pose("hips").element(LONG[13])], flat("#1a10a8", rim="#3a2cff", width=7)), Path(f"gx{i}", d="M-92 -52L-20 -18M92 -52L20 -18M-50 64Q0 24 50 64", x=x, y=560, fill=None, stroke="#4a3cff", stroke_width=10)]), on13, x=x, y=1560, much=0.9, id=f"g13{i}") for i, x in enumerate((175, 905))]
s13 = Scene("sonries", LONG[13], "#101013", [
    Group("bar", clip=Rect("bc", x=540, y=720, w=W, h=830), children=[Rect("bb", x=540, y=720, w=W, h=830, fill="#16161b"), backdrop("b13", "dots", color="#4a4ad0", opacity=0.16), *(heard(g, Hit(big + 0.08, "slam")) if not i else g for i, g in enumerate(giants)),
        groove(Group("gr", children=[Shader("n13", [a.element(LONG[13])], flat(GREEN), glow(GREEN, 12, 0.4)), Group("gf", x=540, y=770, scale_x=0.95, scale_y=0.95, children=grin("gn", "#08261a"))]), on13, x=540, y=1560, much=1.2)]),
    word("w13", [(0.05, "son"), (S(13, 23.6), "ríes"), (S(13, 23.95), " y"), (big, " llo"), (S(13, 24.5), "ras")], y=1215, w=None, h=76, wide=1.15, by="burst", fill="#ffffff", lit=YELLOW, sway=0.3, sound="tick")])


# 14 - ! ?
def mark(i: int, color: str, sign: str, x: float, at: float) -> Group:
    who = (leo if i else jefe)(14, 0, 560, 1.05)
    head = Group(f"hd{i}", clip=Rect(f"hk{i}", x=0, y=-300, w=620, h=1000), children=[Shader(f"n14{i}", [who.element(LONG[14])], flat(color))])
    return perform(Group(f"mk{i}", children=[head, word(f"s{i}", sign, at, x=0, y=10 if i else 40, w=150 if i else 62, h=230 if i else 170, fill="#101013", by="burst", beats=[S(14, 25.81)], sound=None)]), Stop(0, x, 1700), Stop(at, x, 960, arc=160, dur=0.1 + 0.1 * i, sound="thump"), Stop(at + 0.5, x, 960, arc=70, dur=0.2, sound="tick"), feel="rubber")


s14 = Scene("fin", LONG[14], "#101013", [backdrop("b14", "dots", color="#5a5ad0", opacity=0.14), Group("out", x=keys((0, 0), (0.86, 0), (LONG[14] + 0.06, 1500, "in")), children=[mark(0, RED, "!", 290, 0.13), mark(1, GREEN, "?", 790, 0.32)])])

scenes = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14]
for k, (sc, push, kick) in enumerate(zip(scenes, (0.10, -0.05, 0.05, 0.10, 0.07, -0.16, 0.0, 0.08, 0.05, 0.06, 0.0, 0.09, 0.07, 0.03, -0.04), (0, 0.05, 0.015, 0.05, 0.05, 0.05, 0.0, 0.05, 0.015, 0.02, 0.02, 0.04, 0.04, 0.02, 0), strict=True)):
    if k not in (6, 10):                                                       # those with black bars, or with a journey of their own
        handheld(sc, kicks=on(k), push=push, kick=kick, sway=9, seed=k)
composition = Composition(scenes=join(scenes, "cut"), shutter=0.5, title="Leo, lunes")
composition.overlay(vignette("vg", strength=0.34))

if (sound := File("/tmp/lyrics/mix.m4a")).is_file():                           # the mix, if it has been made: no song is kept in the repository
    from vectorframes.composition import Audio

    composition.audio = Audio(str(sound))
