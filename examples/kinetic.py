"""A narrated short in which something happens all the time: why Tetris hooks. Made with `vectorframes.kinetic`; the seconds come from the words of the voice.

    python -m vectorframes preview examples/kinetic.py --count 48
    python examples/kinetic.py voice.wav /tmp/kinetic/mix.m4a      # its sound: the voice, the music and every strike of the picture

Facts (checked 2027-01-01): en.wikipedia.org/wiki/Tetris (creator, name, 35 million on Game Boy, the 40 minutes of Willis Gibson); npr.org/2024/01/03/1222737191 (he was 13).
"""

import json
import math
import sys
from itertools import pairwise
from pathlib import Path as File

from vectorframes import Composition, Ellipse, Group, Path, Rect, Scene, Text, animate
from vectorframes.align import Word
from vectorframes.animation import Fn, keys
from vectorframes.captions import caption_elements
from vectorframes.kinetic import Hit, backdrop, balloon, flip, heard, join, letters, mosaic, odometer, punch_in, type_wall
from vectorframes.moves import breathe, drop, headbop, hop, leave, nope, pop, punch
from vectorframes.particles import confetti, sparks
from vectorframes.tricks import shatter

INK, CREAM = "#14131a", "#fff7e0"
BLUE, YELLOW, PINK, GREEN, RED, CYAN, VIOLET = "#2745ff", "#ffd22e", "#ffbdf0", "#16c95a", "#ff4b3a", "#43c9ff", "#9a7bff"
PIECES = {"I": ("####", CYAN), "O": ("##/##", YELLOW), "T": ("###/.#.", VIOLET), "S": (".##/##.", GREEN), "Z": ("##./.##", RED), "J": ("#../###", BLUE), "L": ("..#/###", "#ff9a2e")}
words = [Word(*w) for w in json.loads(File(__file__).with_name("kinetic_words.json").read_text(encoding="utf-8"))]
END = 29.0


def T(word: str, nth: int = 1) -> float:
    """Second in which a word begins."""
    return [w.start for w in words if w.text.lower() == word.lower()][nth - 1]


def piece(id: str, kind: str, px: float = 90, color: str | None = None, eyes: bool = False, blink: float = 1.3, **kw) -> Group:
    """A piece of four blocks with its bevel, around (0, 0); with eyes, a character."""
    rows, c = PIECES[kind][0].split("/"), color or PIECES[kind][1]
    w, h, g = max(map(len, rows)) * px, len(rows) * px, Group(id, **kw)
    for r, row in enumerate(rows):
        for k, on in enumerate(row):
            if on == "#":
                x, y = k * px - w / 2, r * px - h / 2
                g.add(Rect(f"{id}_{r}{k}", x=x + 2, y=y + 2, w=px - 4, h=px - 4, r=px * 0.12, anchor="top_left", fill=c),
                      Path(f"{id}_{r}{k}a", d=f"M{x + px * .14} {y + px * .8}V{y + px * .14}H{x + px * .8}", fill=None, stroke="#ffffff", stroke_width=px * 0.09, opacity=0.55),
                      Path(f"{id}_{r}{k}b", d=f"M{x + px * .2} {y + px * .88}H{x + px * .88}V{y + px * .2}", fill=None, stroke="#000000", stroke_width=px * 0.09, opacity=0.2))
    if eyes:
        for s in (-1, 1):
            e = Group(f"{id}_e{s + 1}", x=s * px * 0.42, y=-h / 2 + px * 0.5, children=[Ellipse(f"{id}_w{s + 1}", rx=px * 0.24, ry=px * 0.3, fill="#ffffff"), Ellipse(f"{id}_p{s + 1}", rx=px * 0.11, ry=px * 0.15, x=Fn(lambda t: px * 0.08 * (1 if int(t * 1.1) % 2 else -1)), fill=INK)])
            e.scale_y = keys((blink, 1), (blink + 0.07, 0.08), (blink + 0.16, 1))
            g.add(e)
    return g


def rain(id: str, color: str, opacity: float = 0.5, n: int = 9, speed: float = 620) -> Group:
    """Pieces that fall behind, by steps, as in the game."""
    g = Group(id, opacity=opacity)
    for i in range(n):
        x, late, size = 110 + (i * 397) % 880, (i * 733) % 2300, 46 + 12 * (i % 3)
        g.add(piece(f"{id}{i}", "IOTSZJL"[i % 7], size, color, x=x, y=Fn(lambda t, a=late, s=size, v=speed * (0.7 + 0.1 * (i % 4)): (a + int(t * v / s) * s) % 2300 - 190), rotation=90 * (i % 4)))
    return g


def card(id: str, w: float, h: float, color: str, **kw) -> Group:
    return Group(id, children=[Rect(f"{id}s", x=10, y=16, w=w, h=h, r=36, fill="#000000", opacity=0.22), Rect(f"{id}c", w=w, h=h, r=36, fill=color)], **kw)


def at(e, x: float, y: float):
    e.x, e.y = x, y
    return e


marks = [0.0, 1.55, 2.9, 6.15, 10.5, 13.3, 17.15, 18.75, 20.42, 22.3, 24.45, 25.9, END]
long = [b - a for a, b in pairwise(marks)]
S = lambda k, word, nth=1: T(word, nth) - marks[k]                              # a word in the seconds of scene k

hero = piece("hero", "T", 130, VIOLET, eyes=True, blink=0.9)
s0 = Scene("nunca", long[0], background=YELLOW, elements=[
    backdrop("b0", "burst", color="#ffffff", opacity=0.45), rain("r0", "#ffffff", 0.35),
    balloon("t0", "TETRIS", 0.02, color=BLUE, y=880, total=0.2, size=300),
    heard(at(animate(hero, drop(at=0.12, dur=0.3, height=1100), headbop(bpm=128)), 540, 620), Hit(0.42, "thump"))])

s1 = Scene("creiamos", long[1], background=BLUE, elements=[type_wall("w1", "¿SEGURO?", 0.2, focus=YELLOW, colors=(INK, "#4a66ff"))])

screen = Group("screen", children=[Rect("sb", w=820, h=640, r=50, fill="#3a3632"), Rect("sg", y=-16, w=740, h=540, r=26, fill="#08170d"), Rect("sf", y=390, w=320, h=130, fill="#3a3632"), Rect("sh", y=455, w=560, h=46, r=20, fill="#2b2825")])
typed = ["10 NEW GAME", "20 PIECES = 7", "30 GOTO 10"]
code = [Text(f"c{i}", text=line, x=-320, y=-210 + i * 82, size=58, weight=700, family="DejaVu Sans Mono, monospace", align="start", fill="#58ff8d", opacity=keys((0, 0), (S(2, "programador") + 0.2 * i, 0, "hold"), (S(2, "programador") + 0.2 * i + 0.01, 1, "hold"), (S(2, "soviético") - 0.02, 1, "hold"), (S(2, "soviético"), 0, "hold"))) for i, line in enumerate(typed)]
seven = []
for i, kind in enumerate("IOTSZJL"):
    t = S(2, "siete") - 0.15 + 0.1 * i
    seven.append(heard(at(animate(piece(f"p{i}", kind, 78 if kind != "I" else 66), pop(at=t, dur=0.45), hop(at=t + 0.75 + 0.04 * i, height=110, dur=0.4)), (250, 540, 820, 250, 540, 820, 540)[i], (430, 430, 430, 680, 680, 680, 930)[i]), Hit(t, "pop", 150 + 130 * i, 0.9)))
s2 = Scene("creador", long[2], background=RED, elements=[
    backdrop("b2", "burst", color="#ff8a5c", opacity=0.7, speed=1.6),
    heard(at(animate(Group("pc", children=[screen, *code]), pop(at=0.12, dur=0.5), punch(at=S(2, "soviético"), amount=0.1), leave(at=S(2, "con") - 0.05, side="down")), 540, 1000), Hit(0.15, "thump"), *(Hit(S(2, "programador") + 0.2 * i, "tick", gain=1.2) for i in range(3))),
    letters("y2", "URSS", S(2, "soviético"), by="drop", size=200, y=500, total=0.16, fill=YELLOW, leave=S(2, "con")), *seven])

ball = Group("ball", children=[Ellipse("bb", rx=74, fill="#d8ff3e"), Path("bl", d="M-62 -40Q0 0 -62 40M62 -40Q0 0 62 40", fill=None, stroke="#ffffff", stroke_width=9)])
tb = S(3, "tenis")
ball.x = keys((tb - 0.35, 1250), (tb, 800, "linear"), (tb + 0.4, 330, "linear"), (tb + 0.8, 760, "linear"), (tb + 1.3, 1300, "linear"))
ball.y = keys((tb - 0.35, 300), (tb, 770, "in"), (tb + 0.2, 640, "out"), (tb + 0.4, 770, "in"), (tb + 0.6, 670, "out"), (tb + 0.8, 770, "in"), (tb + 1.3, 330, "out"))
ball.rotation = Fn(lambda t: t * -500)
fuse = S(3, "favorito") - 0.1
s3 = Scene("nombre", long[3], background=PINK, elements=[
    backdrop("b3", "grid", color="#e77bd2", opacity=0.55, speed=3),
    animate(Group("ask", x=540, y=640, children=[heard(at(animate(piece(f"a{i}", "IOTSZJL"[i], 58), pop(at=0.1 + 0.05 * i)), (-300, 0, 300, -330, 330, -230, 230)[i], (-230, -290, -230, 0, 20, 260, 270)[i]), Hit(0.1 + 0.05 * i, "tick")) for i in range(7)]
                                                 + [balloon("qm", "¿?", 0.12, size=420, x=0, y=0, color=BLUE)]), leave(at=S(3, "tetra") - 0.35, side="left")),
    animate(Group("four", children=[heard(at(animate(piece(f"q{i}", "O", 46, c), pop(at=S(3, "cuatro") + 0.09 * i)), 270 + 180 * i, 340), Hit(S(3, "cuatro") + 0.09 * i, "pop", 270 + 180 * i)) for i, c in enumerate((BLUE, GREEN, RED, VIOLET))]), leave(at=fuse - 0.25, side="top")),
    letters("n1", "TETRA", S(3, "tetra") - 0.05, by="arc", size=230, y=510, fill=INK, leave=fuse - 0.1),
    letters("n2", "TENIS", tb - 0.05, by="rush", size=230, y=930, fill=BLUE, leave=fuse - 0.05),
    heard(ball, *(Hit(t, "thump", x, 0.7) for t, x in ((tb, 800), (tb + 0.4, 330), (tb + 0.8, 760)))),
    balloon("n3", "TETRIS", fuse + 0.15, size=300, color=RED, y=760, total=0.14),
    at(sparks("n4", fuse + 0.3, n=22, reach=620, color=YELLOW, dur=0.6), 540, 760)])

sold, unit = S(4, "treinta") - 0.25, 420 / 10
console = Group("gb", children=[Rect("g0", x=12, y=18, w=560, h=860, r=50, fill="#000000", opacity=0.25), Rect("g1", w=560, h=860, r=50, fill="#d9d6cf"), Rect("g2", y=-190, w=470, h=400, r=26, fill="#57586b"), Rect("g3", y=-190, w=360, h=320, fill="#a5b82c"),
                                Path("g4", d="M-30 -90h60v60h60v60h-60v60h-60v-60h-60v-60h60Z", x=-150, y=190, fill=INK), Ellipse("g5", x=95, y=225, rx=46, fill="#b3245f"), Ellipse("g6", x=205, y=170, rx=46, fill="#b3245f"),
                                *(Rect(f"g7{i}", x=-60 + 120 * i, y=350, w=86, h=24, r=12, rotation=-22, fill="#8b8a92") for i in range(2)),
                                Group("lcd", y=-190, clip=Rect("lcdc", w=360, h=320), children=[piece(f"d{i}", k, 40, "#3c4a12", x=(-120, 20, 130, -40, 90)[i], y=Fn(lambda t, a=i: -230 + min(360 - 80 * (a // 3), int(max(0, t - 0.25 * a) * 14) * 40))) for i, k in enumerate("LTZOJ")])])
s4 = Scene("gameboy", long[4], background=GREEN, elements=[
    backdrop("b4", "burst", color="#9dffbf", opacity=0.6, x=540, y=560, speed=-1.6),
    heard(at(animate(console, pop(at=0.1, dur=0.5), headbop(bpm=128)), 540, 860), Hit(0.12, "thump")),
    at(animate(card("plate", 980, 240, INK), pop(at=sold - 0.05, dur=0.35)), 540, 400), odometer("m", "35 MILLONES", sold, dur=0.95, size=150, y=400, fill=YELLOW),
    *(heard(at(confetti(f"k{i}", sold + 0.95, colors=(YELLOW, CREAM, RED, BLUE), n=30, angle=a, seed=i + 3), x, 1250), Hit(sold + 0.95, "slam", x, 0.35)) for i, (x, a) in enumerate(((60, -62), (1020, -118))))])

shut = S(5, "cierras") + 0.1
eye = lambda s: Group(f"eye{s}", x=540 + s * 235, y=640, scale_y=keys((0.15, 0.05), (0.4, 1, "punch"), (shut, 1), (shut + 0.14, 0.0, "in")), children=[
    Ellipse(f"ew{s}", rx=205, ry=250, fill=CREAM), Ellipse(f"ei{s}", rx=120, ry=130, fill=BLUE, x=Fn(lambda t: 46 * (1 if int(t * 2.6) % 2 else -1)), y=20),
    Ellipse(f"ep{s}", rx=62, ry=70, fill=INK, x=Fn(lambda t: 46 * (1 if int(t * 2.6) % 2 else -1)), y=20), Ellipse(f"eg{s}", rx=26, fill="#ffffff", x=-30, y=-50)])
lids = [Path(f"lid{s}", d="M-190 0Q0 120 190 0M-120 52l-26 44M0 62v52M120 52l26 44", x=540 + s * 235, y=640, fill=None, stroke=CREAM, stroke_width=24, opacity=keys((0, 0), (shut + 0.12, 0, "hold"), (shut + 0.13, 1, "hold"))) for s in (-1, 1)]
inside = Group("inside", opacity=keys((0, 0), (shut + 0.1, 0), (shut + 0.35, 1)), children=[
    piece(f"v{i}", "IOTSZJL"[i % 7], 84, x=140 + (i * 331) % 820, y=Fn(lambda t, i=i: -200 + int(max(0.0, (t - shut) * 11 - i * 1.7)) * 84), rotation=90 * (i % 4)) for i in range(14)])
s5 = Scene("ojos", long[5], background=INK, elements=[
    backdrop("b5", "dots", color="#3a2f7a", opacity=0.9), rain("r5", "#ffffff", 0.07), heard(inside, *(Hit(shut + 0.35 + 0.31 * k, "thump", 140 + (k * 331) % 820, 0.5) for k in range(6))),
    heard(eye(-1), Hit(0.2, "pop", 300), Hit(0.27, "pop", 780), Hit(shut + 0.1, "thump")), eye(1), *lids])

s6 = Scene("efecto", long[6], background=INK, elements=[
    mosaic("mo", [0.05, S(6, "efecto") - 0.05, S(6, "Tetris", 2)], colors=(VIOLET, GREEN, RED, YELLOW, INK, BLUE), rows=11),
    at(animate(card("pl6", 960, 420, INK), pop(at=S(6, "efecto") - 0.12, dur=0.3)), 540, 740),
    letters("e1", "EFECTO", S(6, "efecto") - 0.05, by="drop", size=170, y=650, total=0.12, fill=CREAM), letters("e2", "TETRIS", S(6, "Tetris", 2) - 0.1, by="stretch", size=200, y=840, total=0.1, fill=YELLOW)])

s7 = Scene("anio", long[7], background=CYAN, elements=[
    backdrop("b7", "stripes", color="#ffffff", opacity=0.35, speed=2.4), odometer("yr", "2023", 0.1, dur=1.5, size=420, y=720, fill=INK),
    heard(at(animate(piece("h7", "S", 90, RED, eyes=False), drop(at=S(7, "veintitrés") + 0.15, dur=0.3)), 540, 400), Hit(S(7, "veintitrés") + 0.45, "thump"))])

boy = Group("boy", children=[Path("bd", d="M-190 330Q-190 150 0 150Q190 150 190 330Z", fill=BLUE), Rect("bn", y=130, w=80, h=90, fill="#e9a77d"), Ellipse("bf", rx=140, ry=155, fill="#f6bd94"), Path("bh", d="M-150 -10Q-170 -190 0 -185Q175 -190 150 -10Q120 -90 30 -95Q-90 -95 -150 -10Z", fill="#5a3520"),
                             *(Ellipse(f"be{s}", x=s * 52, y=10, rx=17, ry=23, fill=INK, scale_y=keys((0.9, 1), (0.97, 0.1), (1.05, 1))) for s in (-1, 1)), Path("bm", d="M-42 66Q0 108 42 66", fill=None, stroke="#8f3b2a", stroke_width=13),
                             Path("bp", d="M-150 -20Q-160 -215 0 -215Q160 -215 150 -20", fill=None, stroke=INK, stroke_width=26), *(Rect(f"bq{s}", x=s * 152, w=56, h=104, r=26, fill=RED) for s in (-1, 1)),
                             Rect("pad", y=300, w=230, h=110, r=50, fill=INK), Ellipse("pa", x=62, y=300, rx=20, fill=RED, scale_x=Fn(lambda t: 1.25 if int(t * 9) % 2 else 0.9)), Path("pb", d="M-84 300h44M-62 278v44", fill=None, stroke=CREAM, stroke_width=14)])
teen = S(8, "trece")
s8 = Scene("willis", long[8], background=VIOLET, elements=[
    backdrop("b8", "burst", color="#c9b6ff", opacity=0.6, speed=1.5), rain("r8", "#ffffff", 0.16),
    heard(at(animate(boy, pop(at=0.1, dur=0.5), headbop(bpm=128)), 540, 950), Hit(0.12, "thump")),
    letters("w8", "Willis Gibson", 0.12, by="arc", size=124, y=360, total=0.4, fill=CREAM, leave=teen - 0.05),
    heard(at(animate(Group("age", children=[Path("ag", d="".join(("M" if k == 0 else "L") + f"{(190 if k % 2 == 0 else 150) * math.cos(k * 0.2618):.0f} {(190 if k % 2 == 0 else 150) * math.sin(k * 0.2618):.0f}" for k in range(24)) + "Z", fill=YELLOW), Text("an", text="13", size=190, weight=900, fill=INK, y=4)]), pop(at=teen - 0.03, dur=0.4), nope(at=teen + 0.4, amount=12)), 850, 560), Hit(teen, "slam", 830, 0.6))])

crash = S(9, "rompió") - 0.02
stack = [piece(f"st{i}", "IOTSZJL"[(i * 3) % 7], 74, x=-230 + (i * 222) % 480, y=Fn(lambda t, i=i: max(-620, min(430 - 148 * (i // 3), -620 + int(max(0.0, t - 0.085 * i) * 52) * 74)))) for i in range(20)]
board = Group("board", children=[Rect("bo", w=700, h=1000, r=24, fill="#0c0c18", stroke=CREAM, stroke_width=14), Group("in", clip=Rect("inc", w=676, h=976), children=stack), Rect("lv", y=-570, w=420, h=100, r=20, fill=INK), Text("lt", text="NIVEL 157", y=-568, size=66, weight=900, fill=YELLOW)])
s9 = Scene("rompe", long[9], background="#ff2f6d", elements=[
    backdrop("b9", "stripes", color="#ffffff", opacity=0.2, speed=4),
    heard(Group("sh", x=540, y=705, scale_x=0.8, scale_y=0.8, children=[shatter("broken", [board], at=crash, n=18, power=1.3, crack=0.1)]), *(Hit(0.25 + 0.085 * i, "tick", 300 + (i * 222) % 480, 1.1) for i in range(15)), Hit(crash, "slam", gain=1.2), Hit(crash + 0.08, "clack", gain=1.2)),
    letters("cr", "¡CRASH!", crash + 0.08, by="spin", size=230, y=760, total=0.1, fill=YELLOW)])

s10 = Scene("cuarenta", long[10], background=YELLOW, elements=[
    backdrop("b10", "burst", color="#ffffff", opacity=0.45, speed=4), Ellipse("o1", x=540, y=700, rx=400, fill=INK),
    Path("o2", d="M0 -345A345 345 0 1 1 -1 -345", x=540, y=700, fill=None, stroke=RED, stroke_width=46, draw=keys((0.1, 0), (long[10], 0.98, "in_out"))),
    odometer("mn", "40", 0.08, dur=0.7, size=380, y=670, fill=CREAM, turns=2), at(Text("mi", text="MINUTOS", size=86, weight=900, fill=YELLOW), 540, 890)])

flag = Group("flag", x=150, y=-30, rotation=Fn(lambda t: 16 * math.sin(t * 9)), children=[Rect("fp", y=-120, w=16, h=300, r=8, fill=CREAM), Path("fl", d="M8 -268Q70 -300 130 -262T240 -262V-120Q180 -90 124 -122T8 -120Z", fill="#ffffff")])
give = S(11, "rindió")
s11 = Scene("fin", long[11], background=BLUE, elements=[
    backdrop("b11", "burst", color="#7f93ff", opacity=0.6), rain("r11", "#ffffff", 0.14),
    balloon("go", "GAME", 0.12, size=330, color=YELLOW, y=350, total=0.2), balloon("gv", "OVER", S(11, "Tetris", 3) - 0.1, size=330, color=PINK, y=590, total=0.2, seed=4),
    heard(at(animate(Group("sad", children=[piece("h11", "T", 105, VIOLET, eyes=True, blink=give), flag]), drop(at=0.35, dur=0.35, height=1000), hop(at=give, height=120, dur=0.5), breathe()), 470, 1100), Hit(0.7, "thump"), Hit(give + 0.35, "thump")),
    *(heard(at(confetti(f"z{i}", give + 0.05, n=36, angle=a, seed=i, colors=(YELLOW, PINK, CREAM, GREEN)), x, 1500), Hit(give + 0.05, "glass", x)) for i, (x, a) in enumerate(((80, -66), (1000, -114))))])

flip(s2, (S(2, "con"), VIOLET))
flip(s3, (tb - 0.05, CYAN), (fuse + 0.12, YELLOW))
flip(s4, (sold + 0.95, RED))
flip(s7, (S(7, "veintitrés") + 0.42, YELLOW))
flip(s8, (teen, RED))
flip(s10, (S(10, "sin"), PINK))
flip(s11, (give, RED))
punch_in(s0, (S(0, "termina"), 1.14, 540, 700))
punch_in(s2, (S(2, "programador") - 0.05, 1.5, 480, 560), (S(2, "soviético") - 0.1, 1))
punch_in(s5, (S(5, "tanto"), 1.5, 775, 640), (S(5, "cierras") - 0.25, 1))
punch_in(s8, (S(8, "Gibson"), 1.14, 540, 700), (teen, 1.6, 850, 600), (teen + 0.5, 1))
punch_in(s9, (S(9, "el"), 1.3, 540, 560), (crash - 0.05, 1))
punch_in(s11, (give, 1.14, 540, 760), (give + 0.8, 1))
composition = Composition(scenes=join([s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11], "whip:up", "zoom", "whip:left", "flood:540,760", "whip:down", "zoom:540,640", "whip:right", "wipe", "whip:left", "zoom:540,760", "flood"),
                          shutter=0.8, title="Tetris")
composition.overlay(*caption_elements(words, "kinetic"))


if (sound := File("/tmp/kinetic/mix.m4a")).is_file():                          # the mix of this film, if it has been made: it is not kept in the repository
    from vectorframes.composition import Audio

    composition.audio = Audio(str(sound))

if __name__ == "__main__":
    from vectorframes.kinetic_sound import score
    from vectorframes.music import Score
    from vectorframes.sound import SoundDesign

    parts = [(0.0, 2), (marks[2], 3), (marks[5], 1), (marks[6], 3), (crash + marks[9], 1), (marks[11], 3)]
    design = SoundDesign(composition.duration, narration=sys.argv[1], music=Score("arcade", parts))
    print(len(score(design, composition)), "sounds")
    print(design.export(sys.argv[2]))
