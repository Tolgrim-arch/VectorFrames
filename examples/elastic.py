"""A narrated short where everything is made of rubber: why you cannot tickle yourself. Made with `vectorframes.elastic`; the seconds come from the words of the voice.

    python -m vectorframes preview examples/elastic.py --count 48
    python examples/elastic.py voice.wav /tmp/elastic/mix.m4a [folder of giggle.mp3, rat.mp3, splat.mp3, servo.mp3]

Facts (checked 2027-01-01): scientificamerican.com/article/why-cant-a-person-tickle (the cerebellum predicts what you do to yourself); Blakemore, Frith and Wolpert 1999 (a robot repeats the movement, and with 0.2 s of
delay it tickles as if somebody else did it); npr.org/sections/health-shots/2016/11/10/501447965 (rats laugh in ultrasound and jump for joy).
"""

import json
import math
import sys
from itertools import pairwise
from pathlib import Path as File

from vectorframes import Composition, Ellipse, Group, Path, Rect, Scene
from vectorframes.align import Word
from vectorframes.animation import Fn, keys
from vectorframes.captions import caption_elements
from vectorframes.elastic import Pose, Shifter, Stop, bouncy_text, eyes, glove, hose, springy, tail, toon
from vectorframes.elements import Outline
from vectorframes.kinetic import Hit, backdrop, flip, heard, join, punch_in
from vectorframes.particles import confetti, sparks

INK, CREAM, SUN, PINK, VIOLET, MINT, SKY, CORAL, NIGHT = "#1c1430", "#fff6e3", "#ffc928", "#ff6fae", "#7a5cff", "#1fcf95", "#6fd3ff", "#ff5a3c", "#241a4d"
words = [Word(*w) for w in json.loads(File(__file__).with_name("elastic_words.json").read_text(encoding="utf-8"))]
marks = [0.0, 2.7, 4.98, 6.75, 9.66, 12.88, 15.08, 20.42, 24.28, 30.1, 35.3]
long = [b - a for a, b in pairwise(marks)]
TAU = math.tau


def S(k: int, word: str) -> float:
    """Second of scene k in which a word begins."""
    return next(w.start for w in words if w.start >= marks[k] - 0.05 and w.text.strip("¿?¡!.,:").lower() == word) - marks[k]


def arm(id: str, root: tuple, to: tuple, *, color=CREAM, sleeve=INK, size=210, width=92, wiggle=1.0, length=700, bow=0.6, point=0.0) -> Group:
    """Somebody's arm that comes from outside the frame."""
    return hose(id, root, to, length=length, width=width, color=sleeve, bow=bow, end=glove(f"{id}h", size=size, color=color, line=INK, wiggle=wiggle, point=point))


def go(*ks) -> springy:
    """Keys through a spring: it leaves with intention, goes past its place and comes back."""
    return springy(keys(*ks), 3.4, 0.42)


def tickle(x: float, y: float, r: float = 26, hz: float = 4.5) -> tuple:
    return Fn(lambda t: x + r * math.sin(TAU * hz * t)), Fn(lambda t: y + r * 0.6 * math.sin(TAU * hz * 2 * t + 1))


FOLDS = [Path(f"fold{i}", d=f"M{-w} {y}Q{-w * .4} {y + 26} 0 {y + 4}T{w} {y}", fill=None, stroke="#c03f7d", stroke_width=13) for i, (y, w) in enumerate(((30, 120), (72, 105), (-150, 105)))]


def cerebellum(id: str, *stops: Stop, size: float = 330, **kw) -> Group:
    return toon(id, *stops, shape="cloud", color="#ff8fc0", size=size, tall=0.86, legs=size * 0.28, limb=size * 0.07, front=[Path(f"{id}{f.id}", d=f.d, fill=None, stroke="#d4528f", stroke_width=12, scale_x=size / 330, scale_y=size / 330) for f in FOLDS[:2]], **kw)


# 0 — it tickles itself, and nothing
nada = S(0, "nada")
s0 = Scene("nada", long[0], background=SUN, elements=[
    backdrop("b0", "burst", color="#ffffff", opacity=0.24, y=1000),
    toon("h0", Stop(0, 540, 560), Stop(0.3, 540, 1270, dur=0.3, sound="boing"), color=PINK, size=440, look=(go((0, 0), (0.7, 0.6), (nada, 0)), go((0, 0), (0.7, 1), (nada, 0))), blinks=[0.45, nada, nada + 0.24], mouth=go((0, 0.3), (0.8, 0.5), (1.5, 0.1), (nada + 0.1, -0.7)),
         left=(go((0, 220), (0.5, 220), (0.75, 470), (nada - 0.1, 470), (nada + 0.15, 190)), Fn(lambda t: go((0, 800), (0.5, 800), (0.75, 1060), (nada - 0.1, 1060), (nada + 0.15, 790)).value(t) + (22 * math.sin(TAU * 5 * t) if 0.7 < t < nada - 0.1 else 0))),
         right=(go((0, 860), (0.5, 860), (0.8, 615), (nada - 0.1, 615), (nada + 0.15, 890)), Fn(lambda t: go((0, 800), (0.5, 800), (0.8, 1040), (nada - 0.1, 1040), (nada + 0.15, 790)).value(t) + (22 * math.sin(TAU * 5 * t + 2) if 0.75 < t < nada - 0.1 else 0))),
         wiggle=(keys((0.6, 0), (0.75, 1), (nada - 0.1, 1), (nada, 0)), keys((0.6, 0), (0.75, 1), (nada - 0.1, 1), (nada, 0)))),
    bouncy_text("t0", "COSQUILLAS", S(0, "cosquillas"), by="domino", y=430, width=850, fill=INK, leave=nada - 0.16), bouncy_text("t0b", "¿NADA?", nada, by="grow", size=260, y=430, fill=CORAL)])

# 1 — somebody else's hand
otro = S(1, "otro")
s1 = Scene("normal", long[1], background=SKY, elements=[
    backdrop("b1", "dots", color="#a9e6ff", opacity=0.9),
    bouncy_text("t1", "NORMAL", S(1, "normal"), by="accordion", y=430, size=190, fill=INK, leave=S(1, "ahora") - 0.05), bouncy_text("t1b", "OTRO", otro, by="yank", y=430, size=330, fill=CREAM),
    toon("h1", Stop(0, 540, 1270), Stop(otro + 0.22, 420, 1270, arc=150, dur=0.34, sound="boing"), color=PINK, size=440, look=(go((0, 0), (0.95, 0), (1.05, 1)), 0), wide=go((0, 1), (1.0, 1), (1.1, 1.45)), mouth=go((0, -0.3), (0.3, 0.1), (1.1, -0.4), (otro, -1)), blinks=[0.35, 0.85]),
    arm("a1", (1240, 1500), (go((0, 1350), (0.85, 1350), (1.1, 900), (1.5, 930), (otro - 0.12, 1010), (otro + 0.12, 790)), go((0, 900), (1.1, 900), (1.5, 960), (otro - 0.12, 900), (otro + 0.12, 1130))), wiggle=keys((1, 0.4), (otro, 1)))])

# 2 — it writhes
ret = S(2, "retuerces")
s2 = Scene("retuerces", long[2], background=CORAL, elements=[
    backdrop("b2", "burst", color=SUN, opacity=0.4, speed=3, y=1000),
    heard(toon("h2", Stop(0, 540, 1280), color=PINK, size=480, squirm=[(0.05, 1.77)], happy=[(0.1, 1.77)], mouth=1), Hit(0.1, "giggle", gain=1.5)),
    arm("a2", (-180, 1500), tickle(215, 1170), bow=-0.6), arm("a3", (1260, 1350), tickle(868, 1110, hz=5.1)),
    bouncy_text("t2", "JAJAJA", 0.3, by="jump", size=290, y=420, total=0.5, fill=CREAM, feel="jelly")])

# 3 — the culprit, at the back of the head
atras, cer = S(3, "atrás"), S(3, "cerebelo")
HEAD = "M-62 96 Q-58 66 -72 62 Q-96 62 -94 40 Q-94 30 -104 24 Q-112 18 -100 2 Q-96 -66 -30 -92 Q60 -112 92 -40 Q104 20 62 52 Q54 70 62 96 Z"
head = Shifter("head", Pose(0, "circle", 540, 900, 330, VIOLET), Pose(0.62, HEAD, 540, 850, 830, dur=0.5, sound="boing"), feel="jolly")
brain = Shifter("brain", Pose(0, "circle", 560, 760, 4, "#ffb3d4"), Pose(1.05, "cloud", 540, 680, 480, "#ffb3d4", wide=1.25, dur=0.36))
s3 = Scene("culpable", long[3], background=MINT, elements=[
    backdrop("b3", "stripes", color="#ffffff", opacity=0.24),
    head, heard(Group("qm", children=[bouncy_text("q3", "?", 0.1, by="grow", size=300, x=540, y=850, fill=CREAM, leave=0.35)])), brain,
    *(Path(f"gy{i}", d=d, fill=None, stroke="#e377a8", stroke_width=17, draw=keys((1.0 + 0.08 * i, 0), (1.45 + 0.08 * i, 1, "out")), opacity=keys((0, 0), (1.0 + 0.08 * i, 1, "hold"))) for i, d in enumerate(("M360 690Q400 600 470 650T560 600", "M470 760Q520 690 590 740T690 670", "M610 600Q660 560 700 610"))),
    cerebellum("c3", Stop(0, 1330, 600), Stop(atras + 0.15, 745, 1010, arc=300, dur=0.5, sound="slam"), Stop(cer + 0.35, 745, 1010, arc=130, dur=0.42, sound="boing"), size=270, mouth=0.5, blinks=[cer - 0.2, cer + 0.6], look=(go((0, -0.5), (cer, 0)), 0)),
    bouncy_text("t3", "CEREBELO", cer - 0.03, by="hop", size=200, y=330, total=0.6, fill=INK)])

# 4 — it guesses before the hand arrives
adi, roce = S(4, "adivinó"), S(4, "roce")
bubble = Shifter("bub", Pose(0, "circle", 380, 1010, 6, CREAM), Pose(0.5, "cloud", 370, 560, 540, wide=1.3, dur=0.45), Pose(adi, "burst", 400, 560, 640, SUN, dur=0.34, sound="glass"), feel="jelly")
bx, by = bubble.rider()
guess = Group("guess", x=bx, y=by, children=[Group("gs", scale_x=go((0, 0), (0.55, 0), (0.7, 1)), scale_y=go((0, 0), (0.6, 0), (0.75, 1)), children=[
    Group("gm", x=go((0, -90), (adi - 0.15, -120), (adi, -60)), children=[glove("gg", size=150, color=PINK, line=INK, wiggle=1)]),
    heard(Group("gt", x=130, scale_x=go((0, 0), (adi - 0.05, 0), (adi, 1)), scale_y=go((0, 0), (adi - 0.05, 0), (adi, 1)), children=[Path("gtb", d="M0 -60L15 -18L60 0L15 18L0 60L-15 18L-60 0L-15 -18Z", fill=CORAL)]), Hit(roce, "pop"))])])
s4 = Scene("adivina", long[4], background=VIOLET, elements=[
    backdrop("b4", "burst", color="#9c86ff", opacity=0.6, x=380, y=560),
    bubble, guess, *(Ellipse(f"bd{i}", x=300 - 20 * i, y=760 + 70 * i, rx=go((0, 0), (0.3 - 0.07 * i, 0), (0.45 - 0.07 * i, 34 - 9 * i)), fill=CREAM) for i in range(3)),
    cerebellum("c4", Stop(0, 300, 1290), Stop(adi + 0.1, 300, 1290, arc=170, dur=0.45, sound="boing"), size=380, mouth=go((0, 0.1), (adi, 0.8)), look=(go((0, 0), (0.5, 0.9), (1.1, 0.4), (adi, 0)), go((0, 0), (1.1, -1), (adi, 0))), blinks=[0.3, 1.0]),
    arm("a4", (1300, 1500), (springy(keys((0, 1400), (0.9, 1180), (1.1, 1180), (2.0, 960), (2.2, 960), (long[4], 830)), 3, 0.5), Fn(lambda t: 1020 + 26 * math.sin(TAU * 0.9 * t))), color=PINK, size=230)])

# 5 — and switches it off
off = S(5, "apaga")
touch = Shifter("touch", Pose(0, "burst", 540, 640, 640, SUN), Pose(0.75, "flower", 540, 640, 700, SUN, turn=40, dur=0.5), Pose(off + 0.12, "circle", 540, 800, 120, "#5b4f86", dur=0.34, sound="thump"), feel="jelly")
pull = go((0, 0), (off - 0.3, -50), (off - 0.02, -60), (off + 0.08, 210), (off + 0.3, 60))
s5 = Scene("apaga", long[5], background=CORAL, elements=[
    backdrop("b5", "burst", color="#ffffff", opacity=0.24, y=640), touch,
    Group("fx", x=touch.rider()[0], y=touch.rider()[1], scale_x=Fn(lambda t: 1 if t < off - 0.1 else max(0.45, 1 - (t - off + 0.1) * 4)), scale_y=Fn(lambda t: 1 if t < off - 0.1 else max(0.45, 1 - (t - off + 0.1) * 4)), children=[eyes("fe", gap=150, size=52, blinks=[0.5], wide=go((0, 1), (off - 0.25, 1), (off - 0.1, 1.4), (off + 0.1, 0.5)))]),
    hose("cord", (860, -40), (860, Fn(lambda t: 800 + pull.value(t))), length=830, width=16, color=INK, bow=0.4, end=Ellipse("knob", rx=44, fill=CREAM, stroke=INK, stroke_width=12)),
    heard(cerebellum("c5", Stop(0, 760, 1290), size=360, right=(880, Fn(lambda t: 850 + pull.value(t))), look=(go((0, 0), (0.4, 0.9), (off + 0.2, -0.8)), go((0, 0), (0.4, -1), (off + 0.2, -0.6))), mouth=go((0, 0.1), (off + 0.2, 0.7)), blinks=[0.25]), Hit(off, "clack", 860, 1.2)),
    bouncy_text("t5", "APAGA", off + 0.05, by="accordion", size=250, y=430, fill=CREAM)])

# 6 — the robot that repeats the gesture, late
rob, late = S(6, "robot"), S(6, "tarde")


def gesture(t: float) -> tuple[float, float]:
    t = max(0.0, t)
    return 118 * math.sin(TAU * 0.72 * t), -95 * math.sin(TAU * 1.44 * t)


aside = go((0, 540), (rob - 0.3, 540), (rob + 0.05, 300))


def repeat(t: float) -> tuple[float, float]:
    """The same, and from the word «tarde» 0.35 s behind: the 0.2 of the experiment would not be seen."""
    return gesture(t - 0.35 * min(1.0, max(0.0, (t - late + 0.35) / 0.35)))


def trace(id: str, path, x: float, y: float, color: str) -> Path:
    """The wake of a gesture, thick where it is new."""
    def d(t: float) -> str:
        ps = [(x + path(t - 0.022 * i)[0], y + path(t - 0.022 * i)[1]) for i in range(20)]
        up, low = [], []
        for i, (a, b) in enumerate(pairwise(ps)):
            n = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
            w = 20 * (1 - i / 19)
            up.append((a[0] - (b[1] - a[1]) / n * w, a[1] + (b[0] - a[0]) / n * w))
            low.append((a[0] + (b[1] - a[1]) / n * w, a[1] - (b[0] - a[0]) / n * w))
        return "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in up + low[::-1]) + "Z"
    return Path(id, d=Outline(d), fill=color)


def reach(t: float, rest: float, there: float) -> float:
    """The hand of the robot goes from beside it to the gesture."""
    u = min(1.0, max(0.0, (t - rob + 0.1) / 0.45))
    return rest + (there - rest) * u * u * (3 - 2 * u)


antenna = lambda id, body: tail(id, (body[0], Fn(lambda t: body[1].value(t) - 190)), length=130, angle=-90, width=16, color=INK, tip=Ellipse(f"{id}t", rx=26, fill=CORAL))
robot = toon("r6", Stop(0, 1420, 1290), Stop(rob, 770, 1290, arc=260, dur=0.5, sound="servo"), color="#b9c6d8", shape="square", size=330, tall=1.0, legs=120, feel="crisp", hands="#dfe7f2", mouth=0.05, look=(go((0, -0.8), (late, -0.8), (late + 0.1, 0)), go((0, 0), (rob + 0.4, -1))), blinks=[rob + 0.6, late + 0.2],
             left=(Fn(lambda t: reach(t, 1320, 700 + repeat(t)[0])), Fn(lambda t: reach(t, 1180, 720 + repeat(t)[1]))), wiggle=(0, 0),
             front=[Rect("rp", y=40, w=150, h=70, r=18, fill="#8ea0ba"), *(Ellipse(f"rl{i}", x=-42 + 42 * i, y=40, rx=13, fill=(CORAL, SUN, MINT)[i]) for i in range(3))])


sci = S(6, "científicos") - 0.35


def coat(id: str) -> list:
    """The white coat and the glasses of a scientist."""
    return [Path(f"{id}c", d="M-96 10L-20 0L0 46L20 0L96 10L88 112Q0 138 -88 112Z", fill="#ffffff"), Path(f"{id}l", d="M0 46V122", fill=None, stroke="#c9cfe0", stroke_width=7), *(Ellipse(f"{id}g{s}", x=s * 35, y=-90, rx=39, fill=None, stroke=INK, stroke_width=9) for s in (-1, 1))]


s6 = Scene("robot", long[6], background=MINT, elements=[
    backdrop("b6", "grid", color="#ffffff", opacity=0.24),
    bouncy_text("t6", "TRAMPA", S(6, "trampa"), by="jump", size=240, y=400, fill=INK, leave=rob - 0.34), bouncy_text("t6b", "ROBOT", rob + 0.08, by="accordion", size=230, y=400, fill=CREAM, feel="crisp", leave=late - 0.3), bouncy_text("t6c", "TARDE", late + 0.1, by="yank", size=290, y=400, fill=CORAL, total=0.5),
    Group("w6x", x=aside, children=[trace("w6", gesture, 30, 720, SUN)]), heard(Group("w6g", opacity=keys((0, 0), (rob + 0.4, 0), (rob + 0.6, 1)), children=[trace("w6b", repeat, 700, 720, CORAL)])),
    toon("h6", Stop(0, 540, 560), Stop(0.34, 540, 1290, dur=0.3, sound="boing"), Stop(rob + 0.02, 300, 1290, arc=110, dur=0.36, sound="thump"), color=PINK, size=340, legs=120, right=(Fn(lambda t: aside.value(t) + 30 + gesture(t)[0]), Fn(lambda t: 720 + gesture(t)[1])), look=(go((0, 0.3), (rob, 1)), go((0, -1), (rob, 0), (rob + 0.5, -0.7))), mouth=0.4, blinks=[1.1, 2.2, 3.5]),
    *(toon(f"sc{i}", Stop(sci + 0.1 * i, x, 2400), Stop(sci + 0.42 + 0.1 * i, x, 1290, arc=160, dur=0.36, sound="boing"), Stop(rob + 0.02 + 0.05 * i, x + (700 if i else -700), 1290, arc=300, dur=0.4, sound=None), color=c, shape="drop", size=230, tall=1.3, legs=80, limb=20, mouth=0.1, look=(0.9 - 1.8 * i, -0.5), blinks=[sci + 0.8], front=coat(f"ct{i}"), feel="rubber") for i, (x, c) in enumerate(((165, SKY), (915, CORAL)))),
    robot, antenna("an6", robot.body)])

# 7 — two tenths, and it works
pum, otra = S(7, "pum"), S(7, "cosquillas")
bomb = Shifter("bomb", Pose(0, "circle", 540, 760, 60, CORAL), Pose(0.34, "circle", 540, 760, 620, CORAL, dur=0.3, sound="boing"), Pose(0.95, "square", 540, 760, 600, VIOLET, turn=45, dur=0.4), Pose(pum - 0.1, "circle", 540, 760, 190, CORAL, dur=0.42, sound="rush"), Pose(pum + 0.12, "burst", 540, 760, 4700, SUN, turn=25, dur=0.24, sound="splat"), feel="jelly", drag=0.25)
s7 = Scene("pum", long[7], background=NIGHT, elements=[
    backdrop("b7", "burst", color="#ffffff", opacity=0.24, speed=2), bomb,
    bouncy_text("t7", "0,2", S(7, "décimas") - 0.1, by="jump", size=300, y=730, fill=CREAM, leave=pum - 0.42), bouncy_text("t7b", "SEGUNDOS", S(7, "segundo"), by="grow", size=94, y=925, fill=CREAM, leave=pum - 0.42),
    sparks("sp7", pum + 0.05, n=26, reach=900, color=CORAL, dur=0.7, x=540, y=760), bouncy_text("t7c", "¡PUM!", pum, by="grow", size=400, y=430, fill=CORAL, feel="jelly", total=0.08),
    heard(toon("h7", Stop(pum - 0.3, 540, 2900), Stop(otra, 540, 1290, dur=0.42, arc=250, sound="boing"), color=PINK, size=450, squirm=[(otra + 0.1, long[7] + 0.3)], happy=[(otra + 0.1, 9)], mouth=0.8), Hit(otra + 0.1, "giggle", gain=1.4)),
    arm("a7", (1280, 1350), (Fn(lambda t: go((0, 1400), (otra - 0.2, 1400), (otra + 0.1, 860)).value(t) + 26 * math.sin(TAU * 4.5 * t)), Fn(lambda t: 1120 + 20 * math.sin(TAU * 9 * t))), color="#dfe7f2", sleeve="#8ea0ba", width=70)])

# 8 — the rats laugh too
rien, agudo, salt, ale = S(8, "ríen"), S(8, "agudo"), S(8, "saltan"), S(8, "alegría")


def rat(id: str, x: float, *stops: Stop, color: str, size: float, laugh: bool = True) -> Group:
    jumps = [Stop(salt + 0.12 + d, x + dx, 1290, arc=a, dur=0.46, sound="boing") for d, dx, a in ((0, 30, 360), (0.5, -20, 440), (1.0, 0, 300))]
    ears = [Group(f"{id}r{s}", x=s * size * 0.36, y=-size * 0.72, rotation=Fn(lambda t, s=s: s * (12 + 10 * math.sin(TAU * 2.6 * t + s))), children=[Ellipse(f"{id}r{s}a", rx=size * 0.21, fill=color, stroke=INK, stroke_width=0.1), Ellipse(f"{id}r{s}b", rx=size * 0.13, fill="#ffb3d4")]) for s in (-1, 1)]
    nose = [Ellipse(f"{id}n", y=-size * 0.27, rx=size * 0.065, ry=size * 0.05, fill=CORAL), *(Path(f"{id}k{s}", d=f"M{s * size * .15} {-size * .26}L{s * size * .46} {-size * .3}M{s * size * .15} {-size * .23}L{s * size * .46} {-size * .18}", fill=None, stroke=INK, stroke_width=5) for s in (-1, 1))]
    body = toon(f"{id}t", *stops, *jumps, color=color, shape="bean", size=size, tall=1.05, legs=size * 0.3, limb=size * 0.075, squirm=[(rien, rien + 0.75)] if laugh else (), happy=[(rien, agudo + 0.1), (salt - 0.1, 9)], mouth=go((0, 0.2), (rien, 0.9), (agudo, 0.3), (salt, 1)), blinks=[0.7, 2.1], front=nose, hands="#ffd9e8")
    back = tail(f"{id}q", (Fn(lambda t: body.body[0].value(t) + size * 0.25), Fn(lambda t: body.body[1].value(t) + size * 0.42)), length=size * 0.95, angle=-20, width=size * 0.075, color="#ff9fc6", curl=-95, sway=22, speed=1.5)
    crown = Group(f"{id}c", x=body.body[0], y=springy(body.body[1], 6, 0.4), children=ears)
    return Group(id, children=[back, crown, body])


def squeak(t: float) -> str:
    """The laugh as a wave: it climbs until nobody hears it."""
    high = min(1.0, max(0.0, (t - rien) / 1.1))
    hz, tall = 2 + 20 * high ** 2, (1 - 0.55 * high) * 95
    ps = [(120 + 840 * i / 240, 640 + math.sin(math.pi * i / 240) * tall * math.sin(TAU * (hz * i / 240 - 3 * t))) for i in range(241)]
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in ps)


s8 = Scene("ratas", long[8], background=SKY, elements=[
    backdrop("b8", "burst", color="#ffffff", opacity=0.24, speed=-1.4, y=1000),
    bouncy_text("t8", "¿RATAS?", S(8, "ratas"), by="domino", size=250, y=400, fill=INK, leave=rien - 0.2), bouncy_text("t8b", "JIJIJI", rien, by="jump", size=250, y=400, fill=CORAL, leave=agudo + 0.3, total=0.45), bouncy_text("t8c", "¡ALEGRÍA!", ale - 0.1, by="hop", size=230, y=400, fill=CREAM),
    Group("wv", opacity=keys((0, 0), (rien, 0), (rien + 0.1, 1), (salt - 0.25, 1), (salt - 0.1, 0)), children=[heard(Path("sq", d=Outline(squeak), fill=None, stroke=INK, stroke_width=17), Hit(rien, "rat", gain=1.1))]),
    rat("ra", 235, Stop(0.1, 235, 2300), Stop(0.5, 235, 1290, dur=0.4, arc=200, sound="boing"), color="#8b84a8", size=235), rat("rc", 860, Stop(0.25, 860, 2300), Stop(0.72, 860, 1290, dur=0.4, arc=200, sound="boing"), color="#c9a27e", size=250), rat("rb", 545, Stop(0, 545, 2300), Stop(0.34, 545, 1290, dur=0.34, arc=200, sound="boing"), color=CREAM, size=330),
    *(heard(Group(f"cg{i}", x=x, y=1300, children=[confetti(f"cf{i}", ale, colors=(SUN, PINK, CREAM, MINT), n=28, angle=a, seed=i)]), Hit(ale, "glass", x)) for i, (x, a) in enumerate(((60, -62), (1020, -118))))])

# 9 — a surprise that the brain did not see coming
sor, ven = S(9, "sorpresa"), S(9, "venir")
gift = Shifter("gift", Pose(0, "circle", 540, 1000, 8, CORAL), Pose(0.4, "square", 540, 560, 330, CORAL, dur=0.4, sound="boing"), Pose(S(9, "cosquilla"), "heart", 540, 540, 420, PINK, dur=0.4), Pose(S(9, "eso"), "square", 540, 560, 380, MINT, dur=0.4), Pose(sor + 0.05, "star", 540, 620, 960, SUN, turn=36, dur=0.34, sound="splat"), Pose(S(9, "cerebro"), "cloud", 540, 600, 500, "#ffb3d4", turn=-36, wide=1.2, dur=0.45), feel="jelly")
gx, gy = gift.rider()
boo = ven + 0.02
s9 = Scene("sorpresa", long[9], background=VIOLET, elements=[
    backdrop("b9", "burst", color="#ffffff", opacity=0.24, y=700), gift,
    Group("gf", x=gx, y=gy, children=[eyes("ge", gap=130, size=44, blinks=[0.9, 1.75], look=(go((0, 0), (1, 0.6), (1.7, -0.6), (3.2, -0.9)), go((0, 0), (1.5, 1), (sor, 0))), happy=[(sor + 0.1, S(9, "cerebro") - 0.2)], wide=go((0, 1), (boo, 1), (boo + 0.1, 1.5)))]),
    sparks("sp9", sor, n=22, reach=620, color=CREAM, dur=0.6, x=540, y=680),
    bouncy_text("t9", "SORPRESA", sor - 0.02, by="jump", size=220, y=330, fill=INK, total=0.3, leave=S(9, "cerebro") + 0.25),
    heard(toon("h9", Stop(0, 540, 1290), Stop(sor + 0.3, 540, 1290, arc=130, dur=0.4, sound="boing"), Stop(boo + 0.42, 540, 1290, arc=330, dur=0.46, sound="boing"), color=PINK, size=300, legs=110, look=(go((0, 0), (S(9, "no"), 0), (S(9, "no") + 0.1, -0.8)), go((0, -1), (S(9, "cerebro"), -1), (S(9, "no"), 0))), wide=go((0, 1), (boo, 1), (boo + 0.08, 1.5)), mouth=go((0, 0.3), (boo, 0.1), (boo + 0.1, 1)), squirm=[(boo + 0.5, 6)], blinks=[0.6, 1.4, 2.9]), Hit(boo + 0.45, "giggle", gain=1.3)),
    arm("a9", (1300, 1450), (Fn(lambda t: go((0, 1400), (S(9, "no") - 0.3, 1400), (S(9, "no"), 1010), (boo - 0.12, 1060), (boo + 0.05, 800)).value(t) + (22 * math.sin(TAU * 5 * t) if t > boo + 0.1 else 0)), 1150), size=200, wiggle=keys((0, 0.3), (boo, 1))),
    bouncy_text("t9b", "¡JA!", boo + 0.35, by="grow", size=330, y=330, fill=SUN, feel="jelly")])

flip(s0, (nada - 0.02, MINT))
flip(s3, (cer - 0.05, SUN))
flip(s5, (off + 0.02, NIGHT))
flip(s6, (rob - 0.1, VIOLET), (late, NIGHT))
flip(s7, (pum + 0.1, SUN))
flip(s8, (salt - 0.05, VIOLET))
flip(s9, (sor, CORAL), (boo + 0.3, MINT))
punch_in(s0, (0.72, 1.18, 540, 1050), (nada - 0.05, 1))
punch_in(s1, (1.0, 1.14, 620, 1000), (otro + 0.05, 1))
punch_in(s3, (atras - 0.05, 1.3, 740, 900), (cer - 0.1, 1))
punch_in(s4, (adi - 0.12, 1.2, 380, 800), (roce - 0.1, 1))
punch_in(s6, (S(6, "trampa") - 0.1, 1.16, 540, 800), (rob - 0.3, 1))
punch_in(s8, (agudo - 0.1, 1.16, 540, 800), (salt - 0.1, 1))
punch_in(s9, (S(9, "cosquilla") - 0.05, 1.2, 540, 800), (sor - 0.25, 1))
composition = Composition(scenes=join([s0, s1, s2, s3, s4, s5, s6, s7, s8, s9], "goo:left", "zoom:540,1000", "goo:up", "zoom:745,880", "goo:right", "whip:up", "goo:down", "flood:540,1000", "goo:up"), shutter=0.6, title="Cosquillas")
composition.overlay(*caption_elements(words, "kinetic", y=1440))

if (sound := File("/tmp/elastic/mix.m4a")).is_file():                          # the mix of this film, if it has been made: it is not kept in the repository
    from vectorframes.composition import Audio

    composition.audio = Audio(str(sound))

if __name__ == "__main__":
    from vectorframes.kinetic_sound import score
    from vectorframes.music import Score
    from vectorframes.sound import SoundDesign

    design = SoundDesign(composition.duration, narration=sys.argv[1], music=Score("playful", [(0.0, 2), (marks[2], 3), (marks[3], 1), (marks[6], 2), (marks[7], 1), (marks[7] + pum, 3), (marks[9], 2), (marks[9] + sor, 3)]))
    own = {k: File(sys.argv[3]) / f"{k}.mp3" for k in ("giggle", "rat", "splat", "servo")} if len(sys.argv) > 3 else {}
    sounds = {"giggle": "pop", "rat": "glass", "splat": "slam", "servo": "rush"}
    from vectorframes.kinetic import hits

    heard_ = hits(composition)
    for h in heard_:
        h.kind = h.kind if h.kind in own else sounds.get(h.kind, h.kind)
    print(len(score(design, heard_, files=own)), "sounds")
    print(design.export(sys.argv[2]))
