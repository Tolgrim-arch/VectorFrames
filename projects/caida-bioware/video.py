"""Composition of caida-bioware. storyboard.md drives timing, camera and text; look.py holds the pieces."""

import math
import random
from itertools import pairwise
from pathlib import Path as File

from vectorframes import Ellipse, Group, Path, Rect, Storyboard, Text, keys
from vectorframes.animation import Layered
from vectorframes.project import project_audio, project_look, project_words
from vectorframes.technical import shade

HERE = File(__file__).parent
look = project_look(HERE)
words = project_words(HERE)
board = Storyboard.load(HERE / "storyboard.md", words)
L = look
NEAR = 1.85                                      # distance of the roof scenes
FACE = L.center(*L.SALA)


def sky():
    return Rect("sky", x=540, y=960, w=3240, h=2400, fill=L.NOCHE)


def jitter(seed, spread=0.12):
    rnd = random.Random(seed)
    return lambda: rnd.random() * spread


@board.scene("puerta")
def puerta(s):
    a, b = s.T("encerraba"), s.T("llorar")
    gap = keys((0, 78), (a - 0.05, 78), (a + 0.42, 0, (0.6, 0, 0.9, 1)))
    poses = [(0, L.REACH), (a - 0.05, L.REACH), (a + 0.42, {**L.REACH, "arm": 112, "fore": 66, "torso": 6}, (0.6, 0, 0.9, 1)),
             (b - 0.25, L.SIT), (b + 0.2, L.CRY, "smooth"), (b + 0.42, {**L.CRY, "torso": 14, "head": 44}, "smooth"), (b + 0.7, L.CRY, "smooth")]
    s.text_style.update(size=52, weight=500, y=230)
    return L.big_window(L.room("rm", gap=gap, who=[L.crier(poses=poses)]))


@board.scene("tejado")
def tejado(s):
    ins = {L.SALA: L.small_room("rm", gap=0.0, who=[L.crier(poses=[(0, L.CRY)])])}
    lights = dict.fromkeys(L.ALL, 1.0)
    world = [L.facade(lights=lights, inside=ins), L.seven(watch=lambda i: s.T("esperar") if i == 4 else None)]
    g = Group("far", children=[Group("far_in", x=0, y=0, children=world)])
    # from the window that fills the screen to the whole building: the scale falls, the window goes to its place
    ease, t1 = (0.5, 0, 0.1, 1), 0.62
    z = keys((0, 0.0), (t1, 1.0, ease))
    ratio = 1 / L.RZ
    ks = [(i / 24 * t1, L.RZ * ratio ** z.value(i / 24 * t1), "linear") for i in range(25)]
    zoom = keys(*ks)
    g.x = keys(*[(t, (540 + (FACE[0] - 540) * z.value(t)) - FACE[0] * v, "linear") for t, v, _ in ks])
    g.y = keys(*[(t, (1010 + (FACE[1] - 1010) * z.value(t)) - FACE[1] * v, "linear") for t, v, _ in ks])
    g.scale(zoom)
    s.text_style.update(y=215, size=88, width=920, delay=0.3)
    return [sky(), g]


def ship_scene_lights(s):
    """Loose pieces that jump, dark, and then the ship. Returns {window: Anim}."""
    m, f, g = s.T("magia"), s.T("al final"), s.T("arreglaba")
    looks = [(0, set(L.wreck(3))), (m, set(L.wreck(11))), (m + 0.95, set(L.wreck(20))), (m + 1.85, set(L.wreck(29)))]
    jit, out = jitter(4, 0.16), {}
    for w in L.ALL:
        on, changes = w in looks[0][1], []
        first = on
        for t, lit in looks[1:]:
            if (w in lit) != on:
                changes.append(t + jit())
                on = not on
        if on:
            changes.append(f + jit() * 0.4)
        if w in L.SHIP:
            changes.append(g)
        out[w] = L.switch(changes, first)
    return out


@board.scene("desorden")
def desorden(s):
    lights = ship_scene_lights(s)
    ins = {L.SALA: L.small_room("rm", gap=0.0, who=[L.crier(poses=[(0, L.CRY)])])}
    t = s.T("solo")
    claps = lambda i: [t + 0.03 * (i % 3) + 0.2 * k for k in range(3)]
    return [sky(), L.facade(lights=lights, inside=ins), L.seven(clap=claps)]


def near(children, id="near"):
    return L.framed(id, children, NEAR, at=(540, L.ROOF), to=(540, 760))


@board.scene("otra-vez")
def otra_vez(s):
    jit = jitter(9, 0.1)
    lights = {w: L.switch([0.16 + 0.05 * (6 - min(w[1], 6)) + jit() * 0.3]) for w in L.DRAGON}
    f = s.T("funcionado")
    return [sky(), near([L.facade(lights=lights, rows=range(1, 9)),
                         L.seven(pose="lie", clap=lambda i: [f + 0.08, f + 0.34] if i == 4 else None, gaze=lambda i: L.GAZES[i] - 18)])]


@board.scene("nieve")
def nieve(s):
    p, prod, off = s.T("pasó"), s.T("producción"), s.T("no apareció")
    rnd = random.Random(12)
    lights = {}
    for w in L.ALL:
        if w[1] > 8:
            continue
        on, t, ch = rnd.random() < 0.42, rnd.random() * 1.2, []
        first = on
        while t < off - 0.1:
            ch.append(t)
            on = not on
            t += 0.45 + rnd.random() * 1.5
        if on:
            ch.append(off)
        lights[w] = L.switch(ch, first)
    steps = [p + i * (s.T("empezar") + 0.2 - p) / 4 for i in range(5)]
    gaze = lambda i: [(0, L.GAZES[i]), (prod, L.GAZES[i]), (prod + 0.3, 44 + 4 * (i % 3))]
    # the snow: a bank whose top rises in five blows, from the lap to the chin
    hs = [0, 12, 21, 29, 36, 42]
    bank = Path("bank", d="M-700 0C-560 -20 -400 -2 -345 -4C-300 -7 -262 -24 -210 -20C-170 -17 -160 0 -112 1C-60 2 -52 -15 -30 -14C10 -12 26 4 70 2C112 0 120 -22 160 -21C205 -19 214 2 262 0C330 -4 560 -16 700 -2V90H-700Z", fill=L.PAPEL, x=540)
    ks = [(0, 90.0)]
    for i, t in enumerate(steps):
        prev = ks[-1][1]
        ks += [(t, prev), (t + 0.16, -hs[i + 1], "out")]
    bank.y = keys(*ks)
    snow = Group("snow", y=L.ROOF - 8, children=[Group("snow_in", clip=Rect("snow_clip", x=540, y=8, w=1500, h=300, anchor="bottom"), children=[bank])])
    rnd = random.Random(3)
    flakes = []
    for i in range(46):
        x, t0, d, r = rnd.uniform(-20, 1100), rnd.uniform(-1.5, 1.2), rnd.uniform(1.5, 2.6), rnd.uniform(5, 13)
        n = int((s.duration - t0) / d) + 1
        ks = []
        for k in range(n):
            ks += [(t0 + k * d, -40.0, "hold"), (t0 + k * d + d - 0.001, 1960.0, "linear")]
        flakes.append(Rect(f"fl{i}", x=x, y=keys(*ks), w=r, h=r, rotation=20 * i, fill=L.PAPEL, opacity=keys((p - 0.1, 0), (p, 0.7, "hold"), (off + 0.1, 0.7), (off + 0.8, 0))))
    s.text_style.update(y=210, note="18 meses", note_size=58, size=84, width=900)
    return [sky(), *flakes[:23], near([L.facade(lights=lights, rows=range(1, 9)), L.seven(gaze=gaze), snow]), *flakes[23:]]


PILE = [(420, 1300, 0, -4), (540, 1322, 0, 8), (300, 1318, 0, 62), (640, 1336, 0, -70), (390, 1352, 0, 24), (520, 1372, 0, -28),
        (690, 1330, 0, 14), (330, 1190, 0, 150), (460, 1170, 0, -36), (590, 1190, 0, 105), (430, 1080, 0, 18), (530, 1050, 0, -160)]
HX, HZ = 640, 0.86                                # where the hook hangs, and the size of the bundle
CORNER, PLACE = 20, 210
ONE_Y = L.HOUSE_FLOOR + 90


def swinging(id, x, y, rot, children):
    return Group(id, x=x, y=y, rotation=rot, children=children)


@board.scene("sillas")
def sillas(s):
    ea, ln = s.T("EA"), s.T("línea")
    top, low = -900, 360
    cy = keys((0, top), (ea - 0.12, top), (ea + 0.72, low, (0.2, 0.6, 0.2, 1)))
    sway = keys((ea, 0), (ea + 0.55, 3.0, "sine_in_out"), (ea + 0.95, -1.6, "sine_in_out"), (ln, 0, "sine_in_out"))
    # each chair of the bundle has its own fall: it hangs, it is dropped and it lands in the pile
    fall = []
    for i, ((cx, cyy, r0), (px, py, sz, r1)) in enumerate(zip(L.CLUSTER, PILE, strict=True)):
        t0 = ln - 0.12 + 0.012 * i
        d = 0.26 + 0.016 * i
        x0, y0 = HX + cx * HZ, (cyy + 150) * HZ
        ch = L.chair(f"f{i}", 0, 0, L.CHAIR_S * HZ * 1.12, color=L.PAPEL if i % 3 else shade(L.PAPEL, -0.12), flip=i % 2 == 1)
        fall.append(Group(f"fg{i}", x=keys((t0, x0), (t0 + d, px, "linear")), rotation=keys((t0, r0), (t0 + d, r1, "in")),
                          y=keys((0, top + y0), (ea - 0.12, top + y0), (ea + 0.72, low + y0, (0.2, 0.6, 0.2, 1)), (t0, low + y0), (t0 + d, py - 40, "in"), (t0 + d + 0.07, py - 52, "out"), (t0 + d + 0.13, py - 40, "in")),
                          children=[ch]))
    hit = ln + 0.12
    one = L.chair("one", keys((hit, PLACE), (hit + 0.32, CORNER, "out")), ONE_Y, 1.1, rotation=keys((hit, 0), (hit + 0.12, -9, "out"), (hit + 0.34, 0, "in")))
    held = keys((ln - 0.12, 1), (ln - 0.119, 0, "hold"))
    behind = Group("rig_b", x=HX, y=cy, rotation=sway, children=[L.cable("cab_b", False, scale_x=HZ, scale_y=HZ, opacity=held)])
    tail = Path("tail", d="M0 -6C-40 90 -10 170 -30 260C-44 330 10 370 0 420", fill=None, stroke=L.ORDEN, stroke_width=15, opacity=L.switch([ln - 0.12]))
    dangling = Group("dang", rotation=keys((ln - 0.12, 0), (ln + 0.15, 9, "out"), (ln + 0.5, -5, "sine_in_out"), (s.duration, 2, "sine_in_out")), children=[
        tail, Group("dplug_g", x=keys((ln - 0.12, -17), (ln + 0.1, 0, "out")), y=keys((ln - 0.12, 700 * HZ), (ln + 0.1, 520, "out")), children=[L.plug("dplug", rotation=180, size=0.62 * HZ)])])
    rig = Group("rig", x=HX, y=cy, rotation=sway, children=[L.cable("cab_f", True, scale_x=HZ, scale_y=HZ, opacity=held), dangling, L.hook("hk", 0, 12)])
    s.text_style.update(width=480, y=215, size=80)
    return [L.house(), L.tv("tv", 850, L.HOUSE_FLOOR - 80), one, behind, *fall, rig]


def fist(id, x, y, flip=False, size=1.0):
    """A hand closed around something, seen from the side; the arm leaves the frame. Drawn for the left side."""
    line = shade(L.NOCHE, 0.16)
    g = Group(id, x=x, y=y, children=[
        Path(f"{id}_arm", d="M-900 250L-250 -30L-120 -150L-20 -170L30 -110L60 10L40 190L-60 260L-230 240L-900 700Z", fill=L.NOCHE),
        Path(f"{id}_f1", d="M-60 -170L150 -176L186 -150L180 -104L140 -88H-60Z", fill=L.NOCHE),
        Path(f"{id}_f2", d="M-60 -84L172 -86L204 -60L198 -12L160 2H-60Z", fill=L.NOCHE),
        Path(f"{id}_f3", d="M-60 6L164 6L194 32L186 78L150 90H-60Z", fill=L.NOCHE),
        Path(f"{id}_f4", d="M-60 94L132 94L158 118L150 158L118 170H-60Z", fill=L.NOCHE),
        Path(f"{id}_gaps", d="M-40 -90L170 -92V-84L-40 -82ZM-40 0L176 -2V6L-40 8ZM-40 88L150 86V94L-40 96Z", fill=line),
        Path(f"{id}_thumb", d="M-150 -140L-60 -250L30 -262L64 -226L40 -186L-30 -170L-70 -110Z", fill=L.NOCHE),
        Path(f"{id}_tl", d="M-70 -108L-28 -166L42 -184L38 -176L-24 -158L-62 -104Z", fill=line)])
    g.scale(size)
    if flip:
        g.scale_x = -size
    return g


@board.scene("enchufe")
def enchufe(s):
    a, b, c, d = s.T("sabemos"), s.T("hacer"), s.T("contestaron"), s.T("productor")
    far, hit = 190, 372
    x = keys((0, far), (a - 0.22, far - 30, "smooth"), (a, hit, "in"), (a + 0.07, hit - 34, "out"), (a + 0.2, hit - 110, "smooth"),
             (b - 0.12, hit - 130), (b, hit, "in"), (b + 0.07, hit - 40, "out"), (b + 0.2, hit - 46), (c, hit - 60, "smooth"), (c + 0.55, far, "smooth"),
             (d - 0.02, far), (d + 0.1, far + 10, "out"), (d + 0.5, far + 4, "smooth"))
    y = keys((0, 910), (c, 910), (c + 0.55, 1060, "smooth"), (d - 0.02, 1060), (d + 0.1, 1240, "out"), (d + 0.5, 1190, "smooth"))
    turn = keys((0, 90), (a + 0.12, 90), (b - 0.1, 126, "smooth"), (c, 126), (c + 0.55, 104, "smooth"), (d - 0.02, 104), (d + 0.1, 92, "out"), (d + 0.5, 100, "smooth"))
    knock = keys((0, 0), (a, 0), (a + 0.04, 16, "out"), (a + 0.2, 0, "smooth"), (b, 0), (b + 0.04, 18, "out"), (b + 0.2, 0, "smooth"))
    pull = keys((0, 0), (d - 0.02, 0), (d + 0.1, 1, "out"), (d + 0.6, 0.5, "smooth"))
    cable = Path("cable", d="M-70 60C-80 260 60 300 20 470C-20 640 -160 700 -260 1000", to="M-70 60C-62 220 -50 380 -42 540C-36 690 -30 850 -24 1000", morph=pull,
                 fill=None, stroke=L.ORDEN, stroke_width=44)
    left = Group("left", x=x, y=y, children=[cable, Group("turn", rotation=turn, children=[L.plug("pl", size=1.35, y=-262)]), fist("lh", -60, 60, size=0.92)])
    right = Group("right", x=knock, children=[
        Path("plate", d="M712 640H920V1330H712L690 1300V670Z", fill=L.PAPEL), Path("plate_sh", d="M712 640H740V1330H712L690 1300V670Z", fill=L.PAPEL_SOMBRA),
        Ellipse("hole_r", x=812, y=900, rx=66, ry=74, fill=L.PAPEL_SOMBRA), Ellipse("hole", x=816, y=900, rx=50, ry=58, fill=L.NOCHE),
        fist("rh", 1085, 1190, flip=True, size=0.92)])
    s.text_style.update(y=250, size=76, width=860, note="productor", note_size=52)
    return [Rect("wall", x=540, y=960, w=3240, h=2400, fill=L.EDIFICIO), Rect("skirt", x=540, y=1690, w=3240, h=36, fill=L.MURO_LUZ), right, left]


@board.scene("marcas")
def marcas(s):
    v, solo = s.T("volvió"), s.T("un solo")
    lift = keys((v - 0.3, 0), (v - 0.18, 10, "smooth"), (v + 0.55, -1750, (0.5, 0, 0.8, 0.6)))
    pile = [L.chair(f"f{i}", px, py - 40, L.CHAIR_S * HZ * 1.12, rotation=r, color=L.PAPEL if i % 3 else shade(L.PAPEL, -0.12), flip=i % 2 == 1) for i, (px, py, sz, r) in enumerate(PILE)]
    cable = Path("cable", d="M480 760C400 830 320 900 360 980C400 1060 600 960 640 1050C680 1130 300 1120 320 1200C350 1290 620 1160 690 1260", fill=None, stroke=L.ORDEN, stroke_width=15)
    hk = L.hook("hk", 480, keys((0, -400), (v - 0.42, 760, (0.2, 0.6, 0.2, 1))))
    cable.opacity = keys((0, 0), (v - 0.42, 1, "hold"))
    out = Group("load", y=lift, children=[*pile, cable, hk])
    t0, t1 = solo - 0.1, min(solo + 0.62, s.duration - 0.35)
    x = keys((t0, CORNER), (t1, PLACE, (0.4, 0, 0.3, 1)))
    lame = keys((0, 0), (t0, 0), (t0 + 0.12, -5, "out"), (t1, -5), (t1 + 0.1, 7, "in"), (t1 + 0.22, 3.5, "out"), (t1 + 0.32, 6, "in"))
    one = L.chair("one", x, ONE_Y, 1.1, rotation=lame, broken=True)
    hx = keys((t0 - 0.35, -420), (t0 - 0.02, CORNER - 125, "out"), (t1, PLACE - 125, (0.4, 0, 0.3, 1)), (t1 + 0.1, PLACE - 125), (t1 + 0.42, PLACE - 520, "in"))
    hand = Group("hand", x=hx, y=ONE_Y - 300, children=[
        Path("hand_a", d="M-900 -40L-80 -46L-20 -64L60 -60L84 -44L70 -30L16 -26L70 -14L74 4L14 6L58 18L56 34L4 32L30 44L22 56L-30 54L-90 40L-900 80Z", fill=L.NOCHE)])
    s.text_style.update(y=230, size=150)
    marks = keys((0, 0), (v - 0.1, 0), (v, 1, "hold"))
    return [L.house(scratches=marks), L.tv("tv", 850, L.HOUSE_FLOOR - 80, broken=True), one, hand, out]


# a chair from above: the legs, the seat, and a straight back apart from it, held by two posts; and somebody on it: thighs, shoes, shoulders
SEAT = "M-34 -34H-24V-28H24V-34H34V24H-34ZM-26 24H-16V36H-26ZM16 24H26V36H16ZM-40 36H40V48H-40Z"
LEGS = ["M-25 2L-23 -44L-24 -58H-8L-7 -44L-3 2ZM3 2L7 -44L8 -58H24L23 -44L25 2Z", "M-27 2L-32 -40L-35 -53L-20 -58L-15 -44L-3 2ZM3 2L15 -44L20 -58L35 -53L32 -40L27 2Z",
        "M-25 2L-10 -46L-6 -59L9 -55L6 -40L-3 2ZM3 2L9 -36L10 -50H26L24 -36L25 2Z"]


@board.scene("la-mitad")
def la_mitad(s):
    a, m = s.T("Tuvo"), s.T("mitad")
    els = [Rect("yard", x=540, y=960, w=3240, h=2400, fill=L.NOCHE),
           Path("tiles", d="".join(f"M0 {y}H1080v3H0Z" for y in range(390, 1920, 150)) + "".join(f"M{x} 390h3V1920h-3Z" for x in range(108, 1080, 216)), fill=shade(L.NOCHE, 0.05))]
    unlit = shade(L.EDIFICIO, 0.3)
    rnd = random.Random(2)
    for r in range(8):
        for c in range(5):
            x, y, id = 108 + c * 216, 465 + r * 134, f"c{r}{c}"
            seat = Path(f"{id}s", x=x, y=y, d=SEAT, fill=L.PAPEL if r >= 4 else unlit)
            if r < 4:
                els.append(seat)
                continue
            t = max(0.0, a) + (7 - r) * max(0.08, (m - a) / 3)
            cloth = shade(L.EDIFICIO, rnd.choice((0.0, 0.1, 0.2)))
            who = Group(f"{id}w", x=x + rnd.uniform(-3, 3), y=y + 4, rotation=rnd.uniform(-6, 6), children=[
                Path(f"{id}lg", d=LEGS[(r * 3 + c * 2) % 3], fill=L.NOCHE),
                Path(f"{id}sh", d="M-46 8L-38 -8L-14 -14H14L38 -8L46 8L42 26L18 24H-18L-42 26Z", fill=cloth, rotation=rnd.uniform(-8, 8)),
                Ellipse(f"{id}h", x=rnd.uniform(-7, 7), y=rnd.uniform(-8, 0), rx=17, ry=20, fill=L.NOCHE)])
            dark = Path(f"{id}d", x=x, y=y, d=SEAT, fill=unlit)
            els += [dark, Group(f"{id}l", opacity=L.switch([t + 0.02]), children=[Rect(f"{id}p", x=x, y=y - 6, w=210, h=128, fill=L.LAMPARA), seat]), who]
    s.text_style.update(y=215, size=84, width=920, note="1,5")
    s.text_style.update(note_size=76, note_weight=600)
    return els


@board.scene("microfono")
def microfono(s):
    out = s.T("compartidos") + 0.62
    q = s.T("quitado")
    go = keys((out, 0), (out + 0.6, 1500, "in"))
    mesh = "".join(f"M{-230 + i * 46} -330l10 0v640h-10Z" for i in range(11)) + "".join(f"M-240 {-300 + i * 46}h480v10h-480Z" for i in range(14))
    head = Group("mic_head", rotation=-34, x=690, y=960, children=[
        Path("mic_neck", d="M-46 300H46L70 1500H-70Z", fill=shade(L.NOCHE, -0.35)),
        Path("mic_foam", d="M-236 -120C-236 -300 -130 -380 0 -380C130 -380 236 -300 236 -120L214 250L120 340H-120L-214 250Z", fill=shade(L.NOCHE, -0.35)),
        Group("mic_mesh", clip=Path("mic_c", d="M-236 -120C-236 -300 -130 -380 0 -380C130 -380 236 -300 236 -120L222 120H-222Z"), children=[Path("mic_m", d=mesh, fill=shade(L.EDIFICIO, 0.2))]),
        Path("mic_ring", d="M-226 120H226L220 180H-220Z", fill=L.PAPEL_SOMBRA)])
    mic = Group("mic", y=go, x=keys((out, 0), (out + 0.6, 260, "in")), children=[head])
    swing = keys((0, 0), (q, 0), (q + 0.28, 4.5, "sine_in_out"), (q + 0.62, -2.5, "sine_in_out"), (q + 0.9, 0, "sine_in_out"))
    load = Group("load", x=600, y=620, rotation=swing, children=[L.cluster("cl", 1.12), L.hook("hk", 0, 12)])
    veil = Rect("veil", x=540, y=960, w=3240, h=2400, fill=L.EDIFICIO, opacity=keys((0, 0.88), (out + 0.15, 0.88), (out + 0.95, 0.0, "smooth")))
    s.text_style.update(y=210, size=74, width=800, note="Andrew Wilson", note_size=46, until=out)
    return [Rect("wall", x=540, y=960, w=3240, h=2400, fill=L.EDIFICIO), load, veil, mic]


LAST50 = sorted(random.Random(21).sample([w for w in L.ALL if w != L.SALA], 49)) + [L.SALA]


def watcher(id="wt"):
    """The window of the room with somebody at the glass, at the size of the facade."""
    kids = [Rect(f"{id}l", w=L.WW, h=L.WH, fill=L.LAMPARA), L.standing_front(f"{id}p", y=L.WH / 2 + 8, size=0.17)]
    return Group(id, children=kids)


@board.scene("mudanza")
def mudanza(s):
    d, tr, c = s.T("despidos"), s.T("traslados"), s.T("cincuenta")
    rnd = random.Random(33)
    gone = [w for w in L.ALL if w not in LAST50]
    # neighbours go together: patches around a few centres are switched off; the rest leave
    cs = [(2, 3), (10, 4), (6, 7), (11, 11), (3, 13), (8, 15)]
    near_c = lambda w: min(range(len(cs)), key=lambda i: (w[0] - cs[i][0]) ** 2 + (w[1] - cs[i][1]) ** 2)
    dist = lambda w: min((w[0] - x) ** 2 + (w[1] - y) ** 2 for x, y in cs)
    gone.sort(key=dist)
    fired, moved = gone[:94], gone[94:]
    lights = dict.fromkeys(LAST50, 1.0)
    for w in fired:
        lights[w] = L.switch([d + 0.075 * near_c(w)], True)
    squares = []
    order = sorted(moved, key=lambda w: (-w[0], w[1]))
    for i, w in enumerate(order):
        t0 = tr + 0.6 * i / len(order)
        lights[w] = L.switch([t0], True)
        x = L.center(*w)[0]
        lane = 470 + 88 * (w[1] - 1) + 6
        dur = (1130 - x) / 1500 + 0.12
        squares.append(Rect(f"mv{i}", w=L.WW, h=L.WH, fill=L.LAMPARA, x=keys((t0, x), (t0 + min(dur, c - t0), 1140, "in")), y=lane, opacity=L.switch([t0])))
    del rnd
    s.text_style.update(y=230, size=104)
    return [sky(), L.facade(lights=lights, inside={L.SALA: watcher()}), *squares]


# the outline of a ship like the one of scene 3, in tape over the glass: nose, cabin, one wing and engine; the other half barely begun
OUTLINE = [[(5, 7), (4, 8.6), (4, 10), (1, 11.6), (1, 12.3), (4, 11.8), (4.35, 12.5), (5, 12.5)], [(5, 7), (6, 8.6), (6, 9.8)], [(4, 10), (5, 10)]]
TAPE = [(a, b) for line in OUTLINE for a, b in pairwise(line)]


@board.scene("octubre")
def octubre(s):
    cerro, canc, last = s.T("cerró"), s.T("canceló"), s.T("Mass")
    cols, rows = range(1, 9), range(5, 16)
    z, at = 1.5, (360 + 45, L.center(4, 9)[1] - 10)
    seed = random.Random(8)
    pool = [(c, r) for c in cols for r in rows if (c, r) != L.SALA and r > 6]
    lit = seed.sample(pool, 19)
    jit = jitter(5, 0.04)
    lights = {w: L.switch([cerro + 0.075 * (w[1] - 5) + jit()], True) for w in lit}
    lights[L.SALA] = L.switch([last + 0.12], True)
    tape = []
    rnd = random.Random(6)
    for i, ((c0, r0), (c1, r1)) in enumerate(TAPE):
        x0, y0, x1, y1 = c0 * 90, L.ROOF + 56 + (r0 - 1.5) * 88, c1 * 90, L.ROOF + 56 + (r1 - 1.5) * 88
        ln = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        t0 = canc + rnd.uniform(0, 0.05)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        tape.append(Rect(f"tp{i}", x=keys((t0, cx), (t0 + 0.8, cx + rnd.uniform(-60, 60), "linear")), y=keys((t0, cy), (t0 + 0.85, cy + 1300, "in")),
                         rotation=keys((t0, ang), (t0 + 0.85, ang + rnd.uniform(-80, 80), "in")), w=ln + 20, h=20, fill=L.PAPEL))
    o = s.T("octubre")
    ty = keys((0, -640), (o - 0.1, -640), (o + 0.32, 0, (0.2, 0.6, 0.2, 1)))
    if o - 0.1 < 0.35:
        ty = keys((0, -420), (0.42, 0, (0.2, 0.6, 0.2, 1)))
    rock = keys((0, 0), (0.42, 1.6, "out"), (0.8, -0.8, "sine_in_out"), (1.1, 0, "sine_in_out"))
    tag = Group("tag", x=540, y=Layered(100, ty), children=[Group("tag_r", rotation=rock, children=[
        L.hook("hk", 0, 150), Path("tag_p", d="M-440 200L-400 160H400L440 200V500H-440Z", fill=L.PAPEL), Ellipse("tag_h", y=186, rx=15, fill=L.EDIFICIO),
        *[Text(f"tag_t{i}", text=r, x=-385, y=y, size=sz, weight=w, family=L.DISPLAY, align="start", fill=L.NOCHE)
          for i, (r, y, sz, w) in enumerate([("EA: invertir donde ve", 280, 58, 500), ("«mayores", 352, 84, 600), ("oportunidades»", 436, 84, 600)])]])])
    s.text_style.update(until=0.001, size=40)
    return [sky(), L.framed("fr", [L.facade(lights=lights, inside={L.SALA: watcher()}, rows=range(4, 17), cols=range(1, 10)), *tape], z, at=at, to=(540, 990)), tag]


@board.scene("lamparas")
def lamparas(s):
    n, solo, gente, como, sala = s.T("Ningún"), s.T("solo"), s.T("gente"), s.T("como"), s.T("sala")
    Z, foot = 6.6, L.FLOOR + 92
    up = [(0, L.SIT), (n - 0.05, L.SIT), (n + 0.55, L.CROUCH, "smooth"), (n + 1.05, L.STAND, "smooth"), (solo - 0.1, L.STAND),
          (solo + 0.25, {**L.PULL, "arm": 150, "fore": 116}, "smooth"), (como - 0.05, {**L.PULL, "arm": 150, "fore": 116}), (como, L.PULL, "in")]
    chain = keys((0, 0), (como - 0.05, 0), (como, 40, "in"), (como + 0.16, 0, "out"))
    who = [L.person("st", up, x=52, y=foot, size=1.6, flip=True)]
    ins = {L.SALA: Group("sala_m", scale_x=1 / L.RZ, scale_y=1 / L.RZ, children=[L.room("rm", on=L.switch([como]), gap=235.0, who=who, lamp_x=-150, chain=chain, lamp_size=1.5)])}
    jit = jitter(2, 0.12)
    for k, w in enumerate(L.NIGHT):
        ins[w] = Group(f"mini{k}", scale_x=1 / L.RZ, scale_y=1 / L.RZ, children=[L.lamp_room(f"lr{k}", k, t=gente + jit())])
    lights = {w: 1.0 for w in ins}
    lights |= {w: L.switch([sala - 0.05]) for w in L.SHIP if w not in ins}
    world = [L.facade(lights=lights, inside=ins), L.seven(clap=lambda i: [sala + 0.12 + 0.03 * (i % 3) + 0.2 * k for k in range(3)])]
    g = Group("fr", children=world)
    t0, t1 = sala - 0.05, min(sala + 0.45, s.duration)
    z = keys((t0, 0.0), (t1, 1.0, (0.5, 0, 0.1, 1)))
    ks = [(0, Z, "hold")] + [(t0 + i / 24 * (t1 - t0), Z * (1 / Z) ** z.value(t0 + i / 24 * (t1 - t0)), "linear") for i in range(25)]
    at, to = (360, FACE[1]), (540, 860)
    g.x = keys(*[(t, to[0] + (at[0] - to[0]) * z.value(t) - at[0] * v, "linear") for t, v, _ in ks])
    g.y = keys(*[(t, to[1] + (at[1] - to[1]) * z.value(t) - at[1] * v, "linear") for t, v, _ in ks])
    g.scale(keys(*ks))
    return [sky(), g]


@board.scene("creditos")
def creditos(s):
    cr, fav, ahi, nom, ape = s.T("créditos"), s.T("favorito"), s.T("ahí está"), s.T("nombre"), s.T("apellido")
    rnd = random.Random(14)
    # thirty lines by three columns, the window of the room last in the middle one
    others = [w for w in L.SHIP if w != L.SALA]
    cols = [[], [], []]
    for w in sorted(others, key=lambda w: (w[1], w[0])):
        k = 0 if w[0] < 5 else 2 if w[0] > 8 else 1
        cols[k].append(w)
    flat = [cols[0], cols[1], cols[2]]
    sizes = [30, 29, 30]
    while any(len(c) > n for c, n in zip(flat, sizes, strict=True)):
        big = max(range(3), key=lambda i: len(flat[i]) - sizes[i])
        small = min(range(3), key=lambda i: len(flat[i]) - sizes[i])
        flat[small].append(flat[big].pop())
    for c in flat:
        c.sort(key=lambda w: (w[1], w[0]))
    flat[1].append(L.SALA)
    t0, t1 = cr, cr + 0.75
    top, pitch, speed = 330, 50, 0.0
    colx = [90, 400, 710]
    y_last = top + 29 * pitch
    stop = 900
    speed = (y_last - stop) / (nom - fav)
    lines = []
    for k, c in enumerate(flat):
        for i, w in enumerate(c):
            x0, y0 = L.center(*w)
            a, b = rnd.randint(56, 92), rnd.randint(104, 158)
            y1, x1 = top + i * pitch, colx[k]
            dt = rnd.uniform(0, 0.16)
            mine = w == L.SALA
            end = s.duration
            yk = [(t0 + dt, y0), (t1 + dt * 0.6, y1, (0.6, 0, 0.2, 1)), (max(fav, t1 + 0.12), y1)]
            if mine:
                a, b = 112, 176
                yk += [(nom, stop, "linear")]
            else:
                yk += [(end, y1 - speed * (end - fav) * 1.0, "linear")]
            for n, (ww, dx, vis) in enumerate(((a, 0, 1.0), (b, a + 16, 1.0))):
                bar = Rect(f"ln{k}_{i}_{n}", w=1.0, h=1.0, fill=L.LAMPARA)
                half0 = L.WW / 4
                bar.x = keys((t0 + dt, x0 + (-half0 if n == 0 else half0)), (t1 + dt * 0.6, x1 + dx + ww / 2, (0.6, 0, 0.2, 1)))
                bar.y = keys(*yk)
                bar.scale_x = keys((t0 + dt, L.WW / 2), (t1 + dt * 0.6, ww, (0.6, 0, 0.2, 1)))
                bar.scale_y = keys((t0 + dt, L.WH), (t0 + dt + 0.35, 20, (0.6, 0, 0.2, 1)))
                show = [(0, 0), (t0, 1, "hold")]
                if mine and n == 1:
                    show += [(t1 - 0.2, 1), (t1 - 0.199, 0, "hold"), (ape, 1, "hold")]
                bar.opacity = keys(*show)
                if mine:                                   # it stops, and it is the one that stays: larger than any other
                    grown, gap = (168, 264)[n], 22
                    left = 540 - (168 + gap + 264) / 2 + (0 if n == 0 else 168 + gap)
                    g0, g1 = nom + 0.14, nom + 0.5
                    bar.x = keys((t0 + dt, x0 + (-half0 if n == 0 else half0)), (t1 + dt * 0.6, x1 + dx + ww / 2, (0.6, 0, 0.2, 1)), (g0, x1 + dx + ww / 2), (g1, left + grown / 2, "smooth"))
                    bar.scale_x = keys((t0 + dt, L.WW / 2), (t1 + dt * 0.6, ww, (0.6, 0, 0.2, 1)), (g0, ww), (g1, grown, "smooth"))
                    bar.scale_y = keys((t0 + dt, L.WH), (t0 + dt + 0.35, 20, (0.6, 0, 0.2, 1)), (g0, 20), (g1, 36, "smooth"))
                lines.append(bar)
    ins = {L.SALA: L.small_room("rm", gap=235.0, lamp_x=-150, lamp_size=1.5, who=[L.person("st", [(0, L.PULL)], x=52, y=L.FLOOR + 92, size=1.6, flip=True)])}
    lights = {w: L.switch([t0], True) for w in L.SHIP}
    night = keys((fav - 0.1, 1), (ahi - 0.1, 0, "sine_in_out"))
    world = Group("world", opacity=night, children=[L.facade(lights=lights, inside=ins), L.seven(clap=lambda i: [0.02 + 0.03 * (i % 3) + 0.2 * k for k in range(2)])])
    return [sky(), world, *lines]


composition = board.build(captions=look.CAPTIONS, caption_options=look.CAPTION_OPTIONS, text_style=look.TEXT_STYLE)
composition.audio = project_audio(HERE)
