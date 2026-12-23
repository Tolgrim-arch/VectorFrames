"""¿Cómo cobra vida un dibujo? One paper dog, one giant hand and seven looks, on the beat. The plan is beats.md.
Look at it: python -m vectorframes boards siete-estilos. Make it: python -m vectorframes render siete-estilos"""

import dataclasses
import functools
import io
import math
from pathlib import Path as File

import numpy as np
from PIL import Image

from vectorframes import Deform, Ellipse, Group, Path, Rect, Shader, Text, animate, keys, styles
from vectorframes.deform import squash
from vectorframes.irasuto_props import FONT
from vectorframes.moves import breathe, hop, rattle, slam
from vectorframes.particles import dust
from vectorframes.preview import svg_png
from vectorframes.project import project_look
from vectorframes.pulse import Beat, Camera, Clock, Pulse, Song, box, cylinder, gear, hud, join, track
from vectorframes.pulse.song import STYLES
from vectorframes.shaders import chroma, contour, glitch, neon, retimed, stepped, water

look = project_look(File(__file__).parent)
px = project_look(styles.HOME / "pixelbeat")
M = px.MATERIALS
ck = Clock(120, 19)                             # 15 drawings per beat, 1140 in all
PER = 15

tune = dataclasses.replace(STYLES["arcade"], chords=(0, 5, 3, 4), seventh=True, voices=("pad", "bass_pluck", "marimba", "whistle", "bell"),
                           kick="x...x...x...x...", snare="....x.......x...", hat="..x...x...x...x.", bass="0.....7.7...4.7.",
                           arp=(0, -9, 4, 7, -9, 4, 2, -9, 0, -9, 4, 9, -9, 7, 4, -9),
                           lead=((0, 7, 0.5), (0.5, 9, 0.5), (1, 11, 1), (2.5, 9, 0.5), (3, 7, 1), (4, 9, 0.5), (4.5, 8, 0.5), (5, 7, 1), (6, 4, 1.5)))
song = Song(ck, tune, [(0, "pad bass hat arp"), (2, "pad bass arp"), (3, "pad bass hat arp"), (4, "kick bass hat pad arp"), (5, "kick snare hat bass arp pad"), (6, "kick snare hat bass pad arp lead"),
                       (8, "kick bass pad arp"), (10, "pad shaker bass arp lead"), (12, "pad"), (13, "kick hat bass pad arp"), (14, "all"), (16, "pad bass arp bell hat"), (18, "pad bass hat arp")], root=65.4, volume=0.85)
v = Pulse(ck, song, theme=look.SIGNS, line=px.LINE)

# ----------------------------------------------------------------------------- what happens, in beats
v.on("shake", [1, 2, 2.5, 3], "scratch", length=0.12, gain=0.8)
v.on("fall", 4.5, "clack")
v.on("flat", 5, "thump")
v.on("nothing", 5.5, "wrong", gain=0.7)
v.on("poke", 6, "clack", gain=0.7)
v.on("flick", 7, "snip")
v.on("gone", 7.25, "whoosh", gain=0.8)
v.on("in", 9, "thump")
STEPS = [*ck.every(1 / 2, 10, 12), *ck.every(1 / 4, 12, 16), *ck.every(1 / 8, 16, 20), *ck.every(1 / PER, 20, 24)]      # when each drawing arrives: 4, 8, 16 and 30 per second
v.on("draw", STEPS[:4], "clack", gain=0.9)
v.on("draw", STEPS[4:20], "clack", gain=0.6)
v.on("draw", STEPS[20:52], "tick", gain=0.7)
v.on("draw", STEPS[52:], "tick", gain=0.4)
v.on("gear", [12, 16, 20], "thump")
v.on("alive", 20, "coin", step=7)
v.on("turn", [21, 22, 23], "pop", climb=True)
v.on("out", 24, "boom", gain=0.8)
v.on("calm", [24, 28, 30], "bubble", gain=0.8, step=0, pan=-0.3)
JOY, FEAR, ANGER = [25, 26, 27, 28, 29, 30, 31], [26, 27.5, 28.5, 29.5, 30.5, 31.5], [27, 29, 31]
v.on("joy", JOY, "pop", step=4, pan=0.3)
v.on("fear", FEAR, "tick", gain=0.9, pan=-0.3)
v.on("anger", ANGER, "bang", pan=0.3)
v.on("names", [28.5, 29.5], "blip", step=4, gain=0.4)
v.on("press", [33, 34], "thump")
v.on("pull", 35.75, "swell", length=0.45)
v.on("snap", 36, "boom")
v.on("bounce", [37, 38, 39], "bubble", climb=True)
v.on("land", [37, 38, 39], "kick", gain=0.7)
v.on("matter", [40, 42, 44, 46], "scratch", length=0.3)
v.on("matter_hit", [40, 42, 44, 46], "pluck", climb=True)
v.on("foot", ck.every(1, 40.5, 48), "tick", gain=0.6)
v.on("dark", 48, "thump", gain=0.6)
v.on("switch", 49, "clack")
v.on("fail", [49.25, 49.5], "zap", gain=0.5)
v.on("lit", 50, "zap")
v.on("buzz", [51], "zap", gain=0.35)
v.on("wave", [52, 53, 54, 55], "bell", step=[0, 4, 7, 9], gain=0.8)
v.on("drop", 52, "boom")
CUTS = [56, 57, 58, 59, 60, 60.5, 61, 61.5]
v.on("cut", CUTS, "clack", climb=True)
v.on("cut_low", CUTS, "thump", gain=0.8)
v.on("four", 62, "boom")
v.on("quarter", [62, 62.25, 62.5, 62.75], "pop", climb=True)
v.on("stride", [63, 63.5], "thump", gain=0.7)
v.on("home", 64, "bell", step=7)
v.on("touch", [65, 65.5, 66], "bubble", step=4)
v.on("reveal", 67, "zap")
v.on("reveal_hit", 67, "boom")
v.on("bits", ck.every(0.5, 67.5, 74), "blip", step=[0, 4, 7, 9, 7], gain=0.5)
v.on("name", 71, "coin", step=7)
v.on("seal", 74, "thump", gain=0.7)
v.on("stiff", 75, "clack")

v.sign(75.75, 76 + 7.5, ["¿CÓMO COBRA *VIDA*", "UN DIBUJO?"], y=92)
v.sign(9, 23.75, ["*15 DIBUJOS*"], number=1, note="LOS MISMOS, *CADA VEZ MÁS RÁPIDO*", note_at=12, y=78)
v.sign(24, 31.75, ["MISMA CARA,", "*OTRO RITMO*"], number=2, y=70)
v.sign(32, 39.75, ["ESTIRA", "*Y APLASTA*"], number=3, note="PIERDE ALTO, *GANA ANCHO*", note_at=34, y=78)
v.sign(40, 47.75, ["QUE TIEMBLE", "*LA MANO*"], number=4, note="REDIBUJADO *8 VECES* POR SEGUNDO", note_at=42, y=78)
v.sign(49, 55.75, ["Y QUE", "*BRILLE*"], number=5, y=78)
v.sign(64.75, 67, ["¿Y *LA MANO*?"], y=92)
v.sign(67, 70.9, ["1140 DIBUJOS,", "*NINGUNO A MANO*"], y=88, sound="")
v.sign(71, 75.65, ["*VECTORFRAMES*"], note="ESTE VIDEO *ES CÓDIGO*", note_at=71.25, y=92, sound="")

# ----------------------------------------------------------------------------- 0..8 the hand and a dog that is only a drawing
HOLD = (640, 740)                                                              # where the fingers have it at the start and at the end
FLOOR = 1430


def paper_dog(s):
    """The card with the dog. It hangs from its ear; from beat 4.5 it falls on its nose, at 6 a finger pokes it and at 7 another blow takes it away."""
    def turn(b):
        if b < 4.5:
            return 0.0
        poke = 9 * math.exp(-5 * (b - 6)) * math.sin(14 * (b - 6)) if b > 6 else 0.0
        return track(b, [(4.5, 0), (5, 86), (5.2, 79), (5.4, 86)], over=0.5) + poke - (260 * (b - 7) if b > 7 else 0)

    slide = lambda b: 540 - 390 * track(b, [(4.5, 0), (5, 1)], over=0.5) - (1900 * (b - 7) if b > 7 else 0)
    lift = lambda b: FLOOR + 14 - (900 * (b - 7) if b > 7 else 0)
    body = look.cutout("card", look.still("doll"))
    return Group("paper", x=s.of(slide), y=s.of(lift), children=[Group("tip", x=185, children=[Group("tipped", x=-185, children=[body])], rotation=s.of(turn))])


@v.scene(0, 8, look.CREAM)
def lifeless(s):
    a = s.at
    h = look.hand()
    h.grab(paper_dog(s), at=-0.6, by=HOLD, swing=0.25).move(HOLD[0], HOLD[1] - 40, at=-0.3, dur=0.2)
    for b, x in ((1, 90), (2, -90), (2.5, 90), (3, 0)):
        h.move(HOLD[0] + x, at=a(b) - 0.16, dur=0.16)
    h.release(at=a(4), fall="back").move(860, 620, at=a(4.4), dur=0.3)
    h.pose("point", at=a(5.3)).move(820, 1080, at=a(6) - 0.2, dur=0.2, ease="in").move(860, 900, at=a(6.1), dur=0.2).pose("cocked", at=a(6.3)).move(900, 1130, at=a(6.6), dur=0.17).pose("point", at=a(7) - 0.05, dur=0.06).move(900, 700, at=a(7.4), dur=0.3)
    return [*look.table(), dust("dust", x=640, y=FLOOR, at=a(5)), h.element(s.duration)]


# ----------------------------------------------------------------------------- 8..24 the drum with 15 drawings, in pixels
CELL = 172                                                                      # px of the canvas (at 360 wide) of the large drawing


@functools.cache
def drawing(k: int, w: int, hot: bool = True) -> np.ndarray:
    """Drawing k of the 15 of a stride, in pixels, w wide, with transparency."""
    e = look.running("d", lambda t: k / 30, "neutral" if not hot else "joyful")
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="-400 -720 800 800">{e.to_svg(0.0, "")}</svg>'
    im = np.array(Image.open(io.BytesIO(svg_png(svg, w / 800))).convert("RGBA").resize((w, w), Image.Resampling.BOX))
    im[..., 3] = np.where(im[..., 3] > 127, 255, 0)
    return im


def shown(t: float) -> int:
    return v.count("draw", t) if ck.to_beat(t) >= 10 else 0


R, TALL, WALL = 5.0, 2.7, 0.22
SLIT = math.tau / PER


def _segment(k: int):
    """A piece of the wall between two slits, seen from outside, in the plane z = 0 of its own."""
    w = 2 * R * math.sin(SLIT / 2)
    low, top = box(w * 1.06, 1.15, WALL, M["red"], name=f"low{k}").move(0, -0.75, 0), box(w * 1.06, 0.3, WALL, M["gold"], name=f"top{k}").move(0, 1.3, 0)
    post = box(w * 0.62, 1.6, WALL * 0.9, M["red"], name=f"post{k}").move(0, 0.45, 0)
    return join([low, post, top]).move(0, 0, R)


SEGMENTS = [_segment(k) for k in range(PER)]
FOOT = join([cylinder(1.1, 0.5, M["gold"], seg=24, name="hub").turn("x", math.pi / 2).move(0, -1.75, 0), cylinder(0.4, 1.7, M["steel"], seg=16, name="axle").turn("x", math.pi / 2).move(0, -2.6, 0)])
BIG, SMALL = gear(30, 3.0, 0.4, M["steel"], hole=0.5), gear(12, 1.2, 0.4, M["gold"], hole=0.3)
CAM = Camera((0, 0, 0), 0.0, 0.42, 27.5, 0.0, centre=(180, 440))


def drum(c, t):
    b = ck.to_beat(t)
    c.sky(px.SKY, centre=(180, 230), radius=430)
    jump = v.glow("in", t) if b >= 9 else 0
    n = shown(t)
    late = min(1.0, v.since("draw", t, wrap=False) / 0.07) if n else 1.0          # it arrives with a jerk, as a strip that is pulled
    turn = (n - 1 + late if n else 0) * SLIT
    cam = dataclasses.replace(CAM, centre=(180, 440 + 3 * jump))
    c.solids(join([BIG.turn("z", turn * 0.4)]).turn("x", -math.pi / 2).move(0, -3.4, 0), cam)
    c.solids(join([SMALL.turn("z", -turn)]).turn("x", -math.pi / 2).move(4.2, -3.4, 0), cam)
    c.solids(FOOT, cam)
    angle = [(k * SLIT - turn + math.pi) % math.tau - math.pi for k in range(PER)]                    # 0 looks at us
    back = [k for k in range(PER) if math.cos(angle[k]) <= 0.05]
    c.solids(join([SEGMENTS[k].turn("y", angle[k]) for k in back]), cam)
    for k in sorted(back, key=lambda k: -abs(math.sin(angle[k]))):                                    # the strip of drawings, on the inside of the far wall
        x, y, z = (R - 0.2) * math.sin(angle[k]), 0.35, (R - 0.2) * math.cos(angle[k])
        sx, sy = cam.point(x, y, z)[:2]
        flat = abs(math.cos(angle[k]))
        if flat > 0.25:
            im = drawing((n + k) % PER, 39)
            w = max(3, round(39 * flat))
            im = im[:, np.linspace(0, 38, w).astype(int)]
            c.picture(im, sx - w / 2, sy - 23)
    c.solids(join([SEGMENTS[k].turn("y", angle[k]) for k in range(PER) if k not in back]), cam)
    # the window: the drawing that is in front, large
    x0, y0, w, h = 60, 168, 240, 172
    open_ = track(b, [(9, 0), (9.5, 1)], over=0.5)
    if open_ > 0.05:
        hh = h * open_
        yy = y0 + (h - hh) / 2
        c.rect(x0 - 8, yy - 8, w + 16, hh + 16, px.LINE).rect(x0 - 4, yy - 4, w + 8, hh + 8, "#c98a2d").rect(x0, yy, w, hh, "#fdf0d8")
        if open_ > 0.95:
            floor = y0 + h - 26
            c.rect(x0, floor, w, 26, "#e7cc9c")
            for i in range(9):                                                   # the ground goes back with each drawing
                gx = x0 + (i * 40 - n * (40 / PER) * 4) % (w - 12)
                c.rect(gx, floor + 8 + (i % 3) * 5, 10, 2, "#b08a55")
            pop = 1 if n and v.since("draw", t, wrap=False) < 0.05 and b < 16 else 0
            c.picture(drawing(n % PER, CELL, b >= 20), 180 - CELL / 2, floor + 6 - CELL * 720 / 800 - 2 * pop)
            if b >= 20:
                hud.sparks(c, 180, 240, v.since("alive", t), reach=120, n=18)
    rate = 0 if b < 10 else 4 if b < 12 else 8 if b < 16 else 16 if b < 20 else 30
    if b >= 10:
        kick = 2 if min(b - q for q in (10, 12, 16, 20) if b >= q) < 0.25 else 0
        c.rect(82 - kick, 349 - kick, 196 + 2 * kick, 24 + 2 * kick, look.SIGNS.dark)
        hud.write(c, f"*{rate}* POR SEGUNDO", 180, 354, look.SIGNS.light, size="big", align="center", accent="#ffd166")
    if b >= 20:
        c.glow(180, 440, 150, "#ffd166", 0.35 * v.glow("turn", t, 0.15))


def falling(c, t):
    """The paper dog that comes from above and falls in the drum."""
    b = ck.to_beat(t)
    if b < 9:
        u = b - 8
        e = look.put("fly", look.cutout("fc", look.still("fd")), 540, -200 + 1500 * u * u, 0.75 - 0.3 * u, rotation=200 * u)
        c.vector([e], 0.0, colours=look.PIXELS)


@v.scene(8, 24, "#0b0a22")
def fifteen(s):
    def paint(c, t):
        drum(c, t)
        falling(c, t)

    return [s.pixels("zoetrope", paint)]


# ----------------------------------------------------------------------------- 24..32 the same face, four movements
@v.scene(24, 32, look.CREAM)
def moods(s):
    a, _D = s.at, s.duration
    out = [Rect("bg", x=540, y=960, w=1080, h=1920, fill=look.CREAM)]
    cells = [("CALMA", "#cfe6f2", "#3f7ea6", 24, breathe(period=2.0)), ("ALEGRÍA", "#fbe3a6", "#b9791a", 25, None), ("MIEDO", "#ddd3ee", "#6f55a0", 26, None), ("ENFADO", "#f8cfc8", "#b8364a", 27, None)]
    for k, (name, pale, deep, b, _) in enumerate(cells):
        x, y = 285 + 510 * (k % 2), 715 + 535 * (k // 2)
        body = look.still(f"m{k}")
        moves = [[breathe(period=2.0)], [hop(at=a(j) - 0.35, dur=0.5, height=62) for j in JOY], [rattle(2.4, at=0)], [slam(at=a(27)), *[hop(at=a(j) - 0.35, dur=0.5, height=45) for j in ANGER[1:]]]][k]
        alive = animate(body, *moves, box=(-170, -560, 170, 0))
        if k == 0:
            alive = Group("deep", children=[alive], scale_y=s.of(lambda q: 1 + 0.035 * math.sin(math.pi * q / 2)), scale_x=s.of(lambda q: 1 - 0.025 * math.sin(math.pi * q / 2)))
        inside = [Rect(f"p{k}", w=480, h=505, fill=pale), Rect(f"g{k}", y=205, w=480, h=95, fill=deep, opacity=0.22), look.put(f"q{k}", alive, -30, 182, 0.52)]
        shut = keys((a(b) - 0.12, 0), (a(b), 1.06, "out"), (a(b) + 0.14, 1, "out"))
        shiver = s.of(lambda q: 16 * math.exp(-9 * min((q - j for j in ANGER if q >= j), default=9))) if k == 3 else 0
        out.append(Group(f"cell{k}", x=x, y=Sum(y, shiver), scale_x=shut, scale_y=shut, children=[Group(f"in{k}", clip=Rect(f"cut{k}", w=480, h=505, r=44), children=inside)]))
        when = a(28 + 0.5 * k)
        tab = keys((when, 0), (when + 0.12, 1.1, "out"), (when + 0.22, 1, "out"))
        out.append(Group(f"tag{k}", x=x, y=y + 245, scale_x=tab, scale_y=tab, children=[Rect(f"tb{k}", w=70 + 41 * len(name), h=82, r=41, fill=deep), Text(f"tt{k}", text=name, size=54, weight=800, family=FONT, fill="#fffaf0")]))
    return out


def Sum(base, more):
    return base if not more else Beat(lambda t: base + more.value(t))


# ----------------------------------------------------------------------------- 32..40 squash and stretch
@v.scene(32, 40, "#d9ecf5")
def rubber(s):
    a, D = s.at, s.duration
    G, SIZE = 1400, 0.95
    HIGH, KNUCKLES = 590 * SIZE, 175                                            # the dog as drawn; from the point of the hand to the lowest part of the fist
    top = lambda short: G - HIGH * (1 - short)
    h = look.hand("palm", arm="top", size=1.25)
    h.pose("fist").move(620, 330, at=0.0, dur=0.05)
    h.move(620, top(0.4) - KNUCKLES, at=a(32.5), dur=a(33) - a(32.5), ease="in").move(620, top(0) - KNUCKLES - 90, at=a(33.05), dur=0.2)
    h.move(620, top(0.44) - KNUCKLES, at=a(33.6), dur=a(34) - a(33.6), ease="in").move(620, 420, at=a(34.05), dur=0.25)
    h.pose("reach", at=a(34.35)).move(660, top(0) + 60, at=a(34.6), dur=0.2).pose("pinch", at=a(34.9)).move(660, top(-0.5) + 60, at=a(35), dur=a(35.85) - a(35), ease="in_out").pose("open", at=a(35.88)).move(760, -300, at=a(36.05), dur=0.3)
    # the bounces: short of its height at each landing, long while it falls
    after = keys(*[(a(b), k, *e) for b, k, *e in [(35.85, -0.5), (36, 0.44, "in"), (36.18, -0.35, "out"), (36.5, 0), (36.85, -0.25), (37, 0.42, "out"), (37.2, -0.3, "out"), (37.5, 0), (37.85, -0.22), (38, 0.38, "out"),
                                                  (38.2, -0.25, "out"), (38.5, 0), (38.85, -0.2), (39, 0.35, "out"), (39.25, -0.12, "out"), (39.5, 0.05), (39.75, 0)]])

    def short(t):
        """How short it is: 0 as drawn, 0.5 half as tall, negative stretched. While the hand is on it, the hand decides."""
        b, y = t * 2 + 32, h.where(t)[1]
        if b >= 35.85:
            return after.value(t)
        if b >= 35:
            return 1 - (G - (y - 60)) / HIGH
        pressed = max(0.0, 1 - (G - (y + KNUCKLES)) / HIGH)
        free = next((b - q for q in (34.2, 33.2) if b > q), None)
        return pressed if pressed > 0 or free is None else -0.16 * math.exp(-5 * free) * math.sin(11 * free)

    q = Beat(short)
    fly = keys((a(36.1), 0), (a(36.55), -240, "out"), (a(37), 0, "in"), (a(37.1), 0), (a(37.55), -190, "out"), (a(38), 0, "in"), (a(38.1), 0), (a(38.55), -130, "out"), (a(39), 0, "in"))
    body = retimed(look.dog("elastic").feel("neutral").feel("surprised", at=1.0).feel("neutral", at=1.4).feel("surprised", at=1.6).feel("joyful", at=2.0).element(D), lambda t: t, "")
    d = Deform("rubber", [body], squash(q, "bottom", belly=0.3))
    dogs = Group("up", x=512, y=Beat(lambda t: G + fly.value(t)), scale_x=SIZE, scale_y=SIZE, children=[d])
    shade = Ellipse("shade", x=512, y=G + 6, rx=210, ry=22, fill="#4a7fa0", opacity=0.25, scale_x=Beat(lambda t: (1 + 0.6 * q.value(t)) * (1 + fly.value(t) / 700)))
    return [Rect("bg", x=540, y=960, w=1080, h=1920, fill="#d9ecf5"), Rect("fl", x=540, y=(G + 1920) / 2, w=1080, h=1920 - G, fill="#b9d9e8"), shade, dogs, h.element(D),
            *[dust(f"d{b}", x=540, y=G, at=a(b)) for b in (33, 34, 37, 38, 39)]]


# ----------------------------------------------------------------------------- 40..48 made by hand
KINDS = (("gouache", "PINTADO"), ("cutout", "RECORTADO"), ("chalk", "CON TIZA"), ("handmade", "TEMBLANDO"))


def by_hand(kind, n=0, edge=None):
    from vectorframes.finish import Finish

    more = {"gouache": {"edge": 6}, "cutout": {"edge": 11}, "chalk": {"edge": 7}, "handmade": {"edge": 11}}[kind]
    more = more if edge is None else {"edge": edge}                              # letters bear less than drawings
    return Finish(kind, seed=3 + n, boil=8, **more)


def country(id, kind, dog_id, start=0.0, k=1.25):
    """The paper world with the dog that crosses it, 8 drawings per second."""
    go = lambda t: math.floor((t + start) * 8 + 1e-6) / 8
    f = by_hand(kind)
    sky = {"gouache": "#f7e3c0", "cutout": "#f3d9c9", "chalk": "#2f4a48", "handmade": "#fbf3e2"}[kind]
    walker = stepped(retimed(look.dog(dog_id).feel("happy").walk(until=60, speed=520, gait="walk").element(60), lambda t: 2 + t + start, ""), 8, "")
    hero = Group(f"{id}_dog", x=540, y=1420, scale_x=k, scale_y=k, children=[walker], finish=f)
    tones = ("#5d8a80", "#78a596", "#d9a765", "#c97d5c") if kind == "chalk" else ("#a9cfc0", "#79b39f", "#e9b872", "#d98c5f")
    return [Rect(f"{id}_sky", x=540, y=960, w=1080, h=1920, fill=sky), *look.paper_sky(f"{id}_a", f), *look.hills(f"{id}_h", lambda t: 520 * go(t), f, tones), hero]


@v.scene(40, 48, "#f7e3c0")
def handmade(s):
    a, out = s.at, []
    for k, (kind, name) in enumerate(KINDS):
        b = 40 + 2 * k
        seen = keys((0, int(k == 0)), (max(0.001, a(b) - 0.001), int(k == 0), "hold"), (max(0.002, a(b)), 1, "hold"), (a(b + 2) - 0.001, 1), (a(b + 2), 0, "hold"))
        tag = keys((a(b), 0.6), (a(b) + 0.12, 1.08, "out"), (a(b) + 0.2, 1, "out"))
        label = Group(f"w{k}", x=540, y=1530, scale_x=tag, scale_y=tag, rotation=-2, finish=by_hand(kind, 5, 5), children=[Rect(f"w{k}b", w=90 + 47 * len(name), h=106, r=14, fill="#fffaf0"), Text(f"w{k}t", text=name, size=66, weight=800, family=FONT, fill="#2b2145")])
        out.append(Gate(f"k{k}", children=[*country(f"c{k}", kind, f"hd{k}"), label], opacity=seen))
    return out


class Gate(Group):
    """A group that costs nothing while it is not seen."""

    def _shape(self, t=0.0, prefix=""):
        return super()._shape(t, prefix) if self.prop("opacity", t) > 0.001 else ""


# ----------------------------------------------------------------------------- 48..56 light
def neon_dog(id, power, tone="#ff5fb0", clock=lambda t: t, k=1.2):
    lines = Shader(f"{id}_l", [look.running(f"{id}_d", clock)], contour(width=7), neon(tone, power=power))
    return Group(f"{id}_g", children=[lines], scale_x=k, scale_y=k)


@v.scene(48, 56, look.NIGHT)
def light(s):
    a, D, SEA = s.at, s.duration, 1240

    on = Beat(lambda t: 0.0 if t < a(49) else [0.75, 0.05, 0.6, 0.0][min(3, int((t - a(49)) / (a(49.25) - a(49))))] if t < a(50) else 1.0 + 0.5 * v.glow("lit", t + s.start, 0.15) + (0.35 * v.glow("wave", t + s.start, 0.12) if t >= a(52) else 0))
    hit = Beat(lambda t: 16 * v.glow("wave", t + s.start, 0.09) if t >= a(52) else 0.0)
    move = lambda t: max(0.0, t - a(50))
    over = Shader("lens", [Group("nd", x=530, y=SEA - 20, children=[neon_dog("n", on, clock=move)])], chroma(hit), glitch(at=a(54), dur=0.3, amount=60))
    mirror = Group("mirror", x=530, y=SEA + 20, scale_y=-0.62, opacity=0.55, children=[neon_dog("m", on, "#58d8ff", clock=move)])
    pond = Group("pond", clip=Rect("sea", x=540, y=SEA + 400, w=1080, h=800), children=[Rect("deep", x=540, y=SEA + 400, w=1080, h=800, fill="#14264a"), Shader("ripples", [mirror], water(18))])
    glowing = Ellipse("halo", x=540, y=SEA - 330, rx=560, ry=480, fill=look.Gradient(((0, "#ff5fb0", 0.34), (1, "#ff5fb0", 0)), radial=True), opacity=Beat(lambda t: min(1.0, on.value(t))))
    plate = Group("wall", x=190, y=640, children=[Rect("wb", w=130, h=190, r=22, fill="#5b5292"), Rect("wk", w=62, h=104, r=12, fill="#2c2558"), Rect("wt", y=s.of(lambda b: -20 if b < 49 else 20), w=50, h=54, r=9, fill="#fffaf0")])
    h = look.hand("finger", arm="left").tap(215, 650, at=a(49)).leave(at=a(49.8))
    stars = [Ellipse(f"s{k}", x=(k * 397) % 1080, y=420 + (k * 211) % 760, rx=3 + k % 3, fill="#cfc4ff", opacity=Beat(lambda t, k=k: 0.35 + 0.3 * math.sin(3 * t + k))) for k in range(26)]
    return [*look.dark(), *stars, glowing, pond, over, plate, h.element(D)]


# ----------------------------------------------------------------------------- 56..64 all the worlds under the same dog
def world(name, id, s):
    """The dog runs in the same place of each world: only what it is made of changes."""
    run = lambda t: t
    if name == "page":
        return [*look.table(f"{id}_t", "#fbe3a6", 1400), look.put(f"{id}_p", look.running(f"{id}_d", run), 515, 1420, 1.3)]
    if name == "pixel":
        def paint(c, t):
            c.sky(px.SKY, centre=(180, 330), radius=430)
            c.rect(0, 473, 360, 170, "#2f2560")
            for i in range(10):
                c.rect((i * 60 - (t - s.start) * 540) % 420 - 40, 490 + (i % 4) * 22, 26, 3, "#7a48b8")
            c.vector([look.put("e", look.running("pd", lambda _: t - s.start), 515, 1420, 1.3)], 0.0, colours=look.PIXELS)
        return [s.pixels(f"{id}_w", paint)]
    if name == "paper":
        f = by_hand("handmade")
        return [Rect(f"{id}_sky", x=540, y=960, w=1080, h=1920, fill="#f3d9c9"), *look.paper_sky(f"{id}_a", f), *look.hills(f"{id}_h", lambda t: 900 * t, f), look.put(f"{id}_p", look.running(f"{id}_d", run), 515, 1420, 1.3, finish=f)]
    return [*look.dark(f"{id}_k"), Rect(f"{id}_fl", x=540, y=1660, w=1080, h=520, fill="#14264a"), Group(f"{id}_p", x=515, y=1420, children=[neon_dog(f"{id}_n", 1.1, clock=run, k=1.3)])]


NAMES = ("page", "pixel", "paper", "neon")


@v.scene(56, 64, look.NIGHT)
def together(s):
    _a, out = s.at, []
    for k, name in enumerate(NAMES):                                             # one world at a time
        mine = [(b, e) for i, (b, e) in enumerate(zip(CUTS, [*CUTS[1:], 62.75], strict=True)) if i % 4 == k]
        on = s.of(lambda b, mine=mine: float(any(p - 1e-4 <= b < q - 1e-4 for p, q in mine)))
        out.append(Gate(f"one{k}", opacity=on, children=world(name, f"o{k}", s)))
    edges = [0, 330, 570, 800, 1080]                                              # and then all of them, each with its piece of the dog
    for k, name in enumerate(NAMES):
        cut = Path(f"slice{k}", d=f"M{edges[k] + (60 if k else 0)} 0H{edges[k + 1] + (60 if k < 3 else 0)}L{edges[k + 1] - (60 if k < 3 else 0)} 1920H{edges[k] - (60 if k else 0)}Z")
        on = s.of(lambda b, k=k: float(b >= 62 + k * 0.25 - 1e-4))
        out.append(Gate(f"all{k}", opacity=on, clip=cut, children=world(name, f"a{k}", s)))
        if k:
            out.append(Gate(f"seam{k}", opacity=on, children=[Path(f"seam{k}l", d=f"M{edges[k] + 60} 0L{edges[k] - 60} 1920", fill=None, stroke="#fffaf0", stroke_width=12)]))
    push = s.of(lambda b: 1 + 0.05 * math.exp(-6 * min((b - q for q in [*CUTS, 62, 63, 63.5] if b >= q - 1e-4), default=9)))
    return [Group("push", x=540, y=960, scale_x=push, scale_y=push, children=[Group("pushed", x=-540, y=-960, children=out)])]


# ----------------------------------------------------------------------------- 64..76 and the hand
def home(s):
    """The page again. The dog is alive and lets itself be stroked, until the fingers take it by the ear and it is paper."""
    a, D = s.at, s.duration
    alive = look.dog("home").feel("joyful").wag(0.0).feel("in_love", at=a(65)).feel("happy", at=a(68)).element(D)
    body = [Gate("alive", children=[alive], opacity=s.of(lambda b: float(b < 75 - 1e-4))), Gate("dead", children=[look.cutout("lastcard", look.still("last"))], opacity=s.of(lambda b: float(b >= 75 - 1e-4)))]
    held = Group("paper", x=540, y=FLOOR + 14, children=body)
    h = look.hand().move(700, 620, at=a(64), dur=0.3)
    for b in (65, 65.5, 66, 67, 68, 69, 70, 71, 72):
        h.move(640, 745, at=a(b) - 0.12, dur=0.12).move(700, 690, at=a(b) + 0.02, dur=0.1)
    h.grab(held, at=a(74), by=HOLD, swing=0.25, dur=0.3).move(HOLD[0], HOLD[1] - 40, at=a(74.5), dur=0.25)
    return [*look.table(), h.element(D)]


def listing(s, id="src"):
    """The lines of this file that move the hand, as they are written."""
    rows = File(__file__).read_text(encoding="utf-8").splitlines()
    first = next(i for i, r in enumerate(rows) if r.startswith("def home("))
    rows = [r for r in rows[first - 60:first + 40] if r.strip()][-46:]
    first = next(i for i, r in enumerate(rows) if r.startswith("def home("))     # each blip reads one more line, from the one that says who the hand strokes
    reading = lambda t: first + v.count("bits", t) - 1 if ck.to_beat(t) >= 67.5 else -1
    return [Text(f"{id}{k}{'lit' * lit}", text=r.strip()[:74], x=40 + 9 * (len(r) - len(r.lstrip())), y=420 + 40 * k, size=25, weight=400, family="'DejaVu Sans Mono', monospace", align="start", fill="#ffd166" if lit else "#4f9aa8",
                 opacity=Beat(lambda t, k=k, lit=lit: float(lit == (reading(t + s.start) == k)) * (1.0 if lit else 0.7)))
            for k, r in enumerate(rows) for lit in (False, True)]


@v.scene(64, 76, look.CREAM)
def hand_too(s):
    edge = s.of(lambda b: track(b, [(67, -80), (68, 1180)], over=1) if b < 73.5 else track(b, [(73.5, 1180), (74.9, -80)], over=1.4))
    plan = [Rect("blue", x=540, y=960, w=1080, h=1920, fill="#14213d"), *listing(s), Shader("lines", [Rect("hole", x=-900, y=-900, w=1, h=1), *under(home(s))], contour("#fdf0d8", 6, detail=6), neon("#6cc3c0", 9, power=0.55))]
    return [*home(s), Gate("plan", opacity=s.of(lambda b: float(67 <= b < 74.9)), mask=Rect("maskr", x=Beat(lambda t: edge.value(t) - 1300), y=960, w=2600, h=1920), children=plan),
            Rect("edge", x=edge, y=960, w=14, h=1920, fill=look.CORAL)]


def under(things):
    """The same things with other names, to be in the scene twice; without the wall, which would hide the code."""
    return [retimed(e, lambda t: t, "_plan") for e in things if not e.id.startswith("table")]


pulse = v
