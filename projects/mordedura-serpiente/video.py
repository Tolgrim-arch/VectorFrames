"""mordedura-serpiente: what the venom of a lancehead does inside a leg, and who repairs it. The plan is beats.md.
Look at it: python -m vectorframes boards mordedura-serpiente. Make it: python -m vectorframes render mordedura-serpiente"""

import dataclasses
import math
from pathlib import Path as File

from vectorframes import Ellipse, Group, Path, Rect, styles
from vectorframes.particles import dust, ring, sparks
from vectorframes.project import project_look
from vectorframes.pulse import Beat, Body, Clock, Pulse, Song, Vessel, dive, hud, smooth, still, track
from vectorframes.pulse.body import arrive, healed, squash
from vectorframes.pulse.song import STYLES
from vectorframes.scenery import scenery

look = project_look(File(__file__).parent)      # the style that draws the scenes
px = project_look(styles.HOME / "pixelbeat")    # materials, skies and signs of pixelbeat
W, H = 1080, 1920
ck = Clock(120, 16)                             # 32 s, 64 beats
BEAT = ck.beat

# ----------------------------------------------------------------------------- the song: minor while the venom works, major from the medicine on
TUNE = ((0, 7, 0.75), (0.75, 9, 0.75), (1.5, 11, 1), (3, 9, 0.5), (3.5, 8, 0.5), (4, 9, 1.5), (6, 7, 0.5), (6.5, 8, 0.5), (7, 9, 1),
        (8, 11, 0.75), (8.75, 9, 0.75), (9.5, 7, 1), (11, 8, 0.5), (11.5, 9, 0.5), (12, 8, 1.5), (14, 7, 2))
venom = dataclasses.replace(STYLES["curious"], mode="minor", chords=(0, 5, 2, 6), swing=0.0, voices=("pad", "bass_pluck", "marimba", "epiano", "bell"),
                            kick="x...x...x...x...", snare="....x.......x..o", hat="..x...x...x...xo", clap=True, bass="0..0..7.0..0.7.4", arp=(0, 4, 7, 4, 9, 7, 4, 7, 0, 4, 7, 11, 9, 7, 4, 2),
                            stab="x..x..x...x..x..", stab_voice="epiano", lead=TUNE, phrase=4, tune="key")
CURE = {"mode": "major", "chords": (3, 4, 2, 5), "stab_voice": "piano"}
HALF = {"kick": "x.........x.....", "snare": "........x.......", "clap": False, "bass": "0-----7---4---0-"}
song = Song(ck, venom, [(0, "kick hat bass pad arp stab"), (2, "pad bass arp"), (3, "kick hat bass pad arp"), (4, "kick snare hat bass pad arp stab"), (5, "kick snare bass pad stab", HALF), (6, "kick snare hat bass pad arp stab"),
                        (8, "pad arp bass hat"), (9, "kick pad arp bass hat stab", CURE), (10, "all", CURE), (12, "kick snare hat shaker bass pad arp stab bell", CURE), (14, "kick snare hat bass pad stab lead arp", CURE), (15, "kick hat bass pad arp stab")],
            root=73.42, volume=0.8, stops=[(30, 2)], builds=[(17, 3), (36, 4)], sweep=[(0, 18000), (7, 18000), (8.2, 620), (12, 1500), (20, 6000), (26, 3000), (30, 500), (32, 900), (38, 4000), (40, 18000), (64, 18000)])
pulse = v = Pulse(ck, song, theme=px.THEME, line=px.LINE)

# ----------------------------------------------------------------------------- what happens, in beats
v.on("warn", 1, "scratch", length=0.4, gain=0.5, pan=0.5)
v.on("bite", 2, "snip", gain=1.2)
v.on("bite_low", 2, "boom", gain=0.9)
v.on("ouch", 3, "blip", step=9, octave=1, gain=0.8)
v.on("hole", [5, 5.5], "pop", step=[4, 0])
v.on("into", 8, "whoosh", length=1.0, gain=0.8)
v.on("fang", 8, "thump", gain=1.1)
v.on("drop", [9, 9.5, 10, 10.5], "bubble", step=[9, 7, 4, 2], gain=1.0)
v.on("closer", 12, "whoosh", length=0.5, gain=0.6)
LAND, SNIP = [13, 14, 15], [16, 17, 18, 18.5, 19, 19.5]
v.on("land", LAND, "thump", gain=0.9)
v.on("land_metal", LAND, "clank", step=[0, 2, 4], gain=0.35)
v.on("cut", SNIP, "snip", gain=1.0)
v.on("twang", SNIP, "pluck", step=[7, 5, 4, 3, 2, 0], gain=0.7)
v.on("break", 20, "boom", gain=1.0)
v.on("break_wet", 20, "splash", gain=0.6)
SPILL = [20 + 0.5 * k for k in range(1, 12)] + [26.5, 27.5, 28.5, 29.5]
v.on("cell", SPILL[:11], "bubble", step=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], gain=0.9)
v.on("cell_late", SPILL[11:], "bubble", step=[4, 2, 1, 0], gain=0.7)
v.on("plug", [26, 26.25, 26.5, 26.75], "tick", gain=0.7)
v.on("unplug", [27, 28, 29], "snip", gain=1.0)
v.on("less", [27, 28, 29], "wrong", gain=0.35)
v.on("heart", [30, 31], "thump", gain=0.9)
v.on("heart_2", [30.35, 31.35], "thump", gain=0.5)
v.on("glass", [32, 33, 34], "ice", step=[0, 4, 2], gain=0.9)
v.on("slosh", [33, 34], "splash", gain=0.35)
v.on("drip", [35, 36, 37], "bell", step=[0, 2, 4], gain=0.8)
v.on("inside", 38, "whoosh", length=0.8, gain=0.7)
CATCH = [39, 40, 41, 42, 43, 43.5, 44, 44.5]
v.on("catch", CATCH, "bell", step=[0, 2, 4, 7, 9, 11, 14, 16], gain=0.9)
v.on("catch_pop", CATCH, "pop", climb=True, gain=0.9)
v.on("all", 45, "coin", step=7)
v.on("close", 47, "clack", gain=1.0)
v.on("close_low", 47, "thump")
KNOT = [48, 48.5, 49, 49.5, 50, 50.5]
v.on("knot", KNOT, "pluck", step=[0, 2, 4, 5, 7, 9], gain=1.0)
CLEAN = [50.75 + 0.125 * k for k in range(15)]
ROWS = sorted(range(15), key=lambda k: (k // 5, (k % 5 * 2 % 5) * (-1 if k // 5 % 2 else 1)))     # the white cell goes along each row of spilt cells and comes back by the next
EATEN = {k: q for q, k in zip(CLEAN, ROWS, strict=True)}
v.on("clean", CLEAN[::2], "gulp", climb=True, gain=0.6)
v.on("well", 53, "coin", step=9)
v.on("outside", 54.5, "whoosh", length=0.6, gain=0.6)
v.on("no", [56, 57, 58], "clack", gain=0.9)
v.on("no_low", [56, 57, 58], "wrong", gain=0.35)
v.on("ok", 59, "bell", step=[7], gain=0.8)
v.on("steps", [60.5, 61.5, 62.5, 63.5], "tick", gain=0.35, pan=-0.3)

v.sign(62, 64 + 4, ["¿QUÉ HACE", "*ESTE VENENO*", "EN TU CUERPO?"], bare=True)
SIGNS = [(8.5, 11.9, ["ENTRA", "*EL VENENO*"], ""), (12, 15.9, ["UNA RED SUJETA", "*TUS CAPILARES*"], ""), (16, 19.9, ["EL VENENO", "*LA CORTA*"], ""), (20, 25.9, ["*HEMORRAGIA*"], "la sangre se escapa"),
         (26, 30.4, ["Y GASTA LO QUE", "*LA COAGULA*"], ""), (31, 34.9, ["TU SANGRE", "*YA NO COAGULA*"], ""), (35, 38.2, ["EL REMEDIO:", "*ANTIVENENO*"], ""), (38.5, 45.9, ["ANTICUERPOS QUE", "*LO ATRAPAN*"], ""),
         (46, 53.4, ["EL DAÑO LO REPARA", "*TU CUERPO*"], "y eso lleva tiempo"), (54.5, 59.95, ["¿TE MUERDE?", "*QUIETO*", "Y AL HOSPITAL"], "")]
for a_, b_, lines, note in SIGNS:
    v.sign(a_, b_, lines, bare=True, note=note, note_at=a_ + 1 if note else None)

# what each thing is, when it appears, for whoever only sees little balls; and what they say
v.name(8, 10.75, "fang")
v.name(8.25, 10.75, "skin")
v.name(9.5, 11.5, "drop:0")
v.name(10, 11.5, "fat", note="")
v.name(12.25, 16, "vessel", "CAPILAR", note="lleva tu sangre")
v.name(12.5, 16.4, "red")
v.name(16.5, 19.9, "thread", note="red que sujeta")
v.name(16.25, 19.6, "toxin:0", note="corta como tijera")
v.name(26, 28.95, "fibrin", note="tapa la fuga")
v.name(32.5, 34.9, "tube", "SANGRE", note="líquida")
v.name(39, 42.75, "antibody:0")
v.name(46.5, 49.75, "platelet:2", note="tapa el hueco")
v.name(50.25, 53.9, "white", note="limpia todo")
v.say(3.5, 4.75, "¡Ay!", (172, 252), to=(280, 250))
v.say(21.5, 24.5, "¡Me escapo!", "red:out0")
v.say(43.25, 45.75, "¡Suéltame!", "toxin:1")


# ----------------------------------------------------------------------------- tools of this film
def around(id, k, x, y, children, **kw):
    """A camera that pushes in on a point, which stays where it is."""
    return Group(id, x=x, y=y, scale_x=k, scale_y=k, children=[Group(f"{id}_o", x=-x, y=-y, children=children)], **kw)


def shiver(events, size=26, fall=0.09):
    def f(t):
        u = min((t - e for e in events if t >= e - 1e-6), default=9)
        return size * math.exp(-u / fall) * math.cos(u * 62) if u < 0.6 else 0.0
    return Beat(f)


def iris(c, draw, x, y, k):
    """Another picture that opens over this one from a point. k: 0..1"""
    import numpy as np

    if k <= 0:
        return
    old = c.px.copy()
    draw()
    if k < 1:
        yy, xx = np.mgrid[0:c.h, 0:c.w]
        d = np.hypot((xx + 0.5) * c.k - x, (yy + 0.5) * c.k - y)
        r = 760 * k
        c.px[d > r] = old[d > r]
        c.px[(d > r) & (d < r + 5)] = 255


# ----------------------------------------------------------------------------- the skin, 6..12
def skin(c, t):
    b = ck.to_beat(t)
    fall = smooth(min(1, max(0, (b - 10.2) / 1.8)))
    near = 1.25 + 0.05 * math.sin(math.pi * b / 4) + 1.6 * fall ** 2
    view = Body(c, t, at=(-34 * fall, 0 + 118 * fall), zoom=near)
    deep = track(b, [(6.8, 0.0), (8, 1.0)], over=0.5) * (1 - 0.0 * b)
    push = 6 * v.glow("drop", t, 0.12)
    view.tissue()
    view.skin(holes=[(s * 34, 118 * deep) for s in (-1, 1)] if deep > 0.02 else (), hurt=0.6 * min(1, max(0, (b - 9) / 3)))
    for s in (-1, 1):
        view.fang(s * 34, -120, -120 + 180 * deep + push)
    for k, at in enumerate((9, 9.5, 10, 10.5)):                                        # from left and right by turns
        since = t - ck.at(at)
        if since < -0.2:
            continue
        s = -1 if k % 2 == 0 else 1
        u = max(0.0, since)
        r = 15 * min(1.0, (since + 0.2) / 0.2)
        view.drop(s * 34 + (9 if k > 1 else -5) * s * min(1, u * 2), 4 + 88 * (1 - math.exp(-1.3 * u)) - (24 if k > 1 else 0) + 3 * math.sin(6 * t + k), r, mood="angry" if since > 0.12 else "", stretch=max(0.0, 0.7 - 1.6 * u), who=k)


# ----------------------------------------------------------------------------- the vessel, 12..32 and 38..54
CUTS = [(1, 0, -1), (1, 0, 2), (1, 1, 0), (1, 0, 0), (1, 1, 1), (1, 0, 1)]
wall = Vessel(cut={k: healed(a, m) for k, a, m in zip(CUTS, SNIP, reversed(KNOT), strict=True)}, gap={(1, 0): healed(20, 47)})
MX, MY = wall.mouth(1, 0)
# the enzymes: (beat, where its blades are, degrees); the first three do the work
WORK = [
    [(12, (-190, 300), -60), (13, wall.thread(*CUTS[0]), -90), (19.4, wall.thread(*CUTS[0]), -90), (20, (-62, 150), -50), (26.4, (-62, 150), -50), (27, (MX - 16, MY + 12), -60), (28.6, (-70, 158), -50), (30, (-88, 150), -50)],
    [(13, (250, 280), -120), (14, wall.thread(*CUTS[1]), -90), (18.4, wall.thread(*CUTS[1]), -90), (18.9, wall.thread(*CUTS[4]), -90), (19.6, wall.thread(*CUTS[5]), -90), (20, (128, 152), -130), (27.4, (128, 152), -130), (28, (MX + 16, MY + 12), -120), (30, (152, 160), -130)],
    [(14, (40, 420), -90), (15, wall.thread(*CUTS[2]), -90), (18.2, wall.thread(*CUTS[2]), -90), (18.45, wall.thread(*CUTS[3]), -90), (19.6, wall.thread(*CUTS[3]), -90), (20, (34, 245), -90), (28.4, (34, 245), -90), (29, (MX, MY + 14), -90), (30, (34, 250), -90)],
]
OTHERS = [(-104, 262), (150, 272), (-36, 322), (100, 342), (190, 372)]                # more of them, that come while it bleeds
BLADES = [[0], [1, 4, 5], [2, 3]]


# the camera: beat, (zoom, height). From far the whole vessel is under the sign; from near the sign is over the blood
KEYS = [(12, (2.4, 0)), (13, (1.2, 88)), (15.6, (1.2, 88)), (16.4, (1.7, 134)), (19.6, (1.78, 134)), (20.4, (1.2, 90)), (26, (1.2, 92)), (27, (1.66, 136)), (29.5, (1.66, 136)), (32, (0.98, 150)),
        (38, (0.9, 165)), (39, (0.94, 165)), (45.9, (1.02, 158)), (46, (1.02, 158)), (47, (1.6, 136)), (50.4, (1.7, 136)), (51.2, (1.25, 64)), (54.6, (1.05, 60))]


def enzyme(n, b):
    """Where the blades of an enzyme are, and to where it looks."""
    if n < 3:
        x, y, a = track(b, [(q, (*p, d)) for q, p, d in WORK[n]], over=0.5)
        return x, y, a
    x, y = OTHERS[n - 3]
    u = smooth(min(1, max(0, (b - 21 - 1.2 * n) / 1.5)))
    return x, y + 300 * (1 - u), -90


def bite(n, t, b):
    """1 with the blades shut: it opens before each cut and shuts on it."""
    beats = [SNIP[k] for k in BLADES[n]] + [27 + n] if n < 3 else []
    near = min((abs(q - b) for q in beats if q >= b - 0.25), default=9)
    return 1.0 if any(0 <= b - q < 0.22 for q in beats) else 0.0 if near < 0.7 else 0.35 + 0.35 * math.sin(math.tau * b / 2 + n)


def antibodies(view, t, b):
    for n, q in enumerate(CATCH):
        x, y, a = enzyme(n, 46)
        gx, gy = view.toxin_middle(x, y, 17, a)
        since = t - ck.at(q)
        if since < -1.1:
            continue
        if since < -0.42:                                                             # it comes with the blood
            px_, py_ = arrive(since + 0.42, (-230, 10 - 30 * (n % 3 - 1)), (MX, MY - 22), dur=0.68, bend=10)
            view.antibody(px_, py_, 0.8, to=20, mood="happy", who=n)
        elif b < 46.8 + 0.25 * n:
            to = 90 if n not in (3, 5) else 60
            px_, py_ = arrive(since, (MX, MY - 22), (gx, gy), dur=0.42, bend=30)
            view.antibody(px_, py_, 0.8 * squash(since, 0.3), to=to, grip=min(1.0, max(0.0, since / 0.08)), mood="happy", who=n)


def vessel(c, t):
    b = ck.to_beat(t)
    hurt = min(1, max(0, (b - 19.5) / 6)) * (1 - smooth(min(1, max(0, (b - 46) / 7))))
    zoom, y = track(b, KEYS, over=7 if 39 < b < 46 else 1)
    shake = v.shake("break", t, 7)[0] if 19.9 < b < 22 else 0
    view = Body(c, t, at=(MX + 6 * math.sin(math.pi * b / 8) + shake, y), zoom=zoom, centre=(180, 392))
    view.tissue(hurt)
    beatpulse = math.exp(-((b % 1) * BEAT) / 0.12) if b < 30 or b > 32 else v.glow("heart", t, 0.2)
    worried = 16 <= b < 45.5
    view.vessel(wall, b, flow=t, pulse=0.8 * beatpulse, mood="wow" if worried else "happy", full=1 - 0.45 * min(1, max(0, (b - 20) / 10)) * (1 - smooth(min(1, max(0, (b - 46) / 6)))))
    # what has come out
    lie = {}
    for k, q in enumerate(SPILL):
        gone = min(1, max(0, (b - EATEN[k]) / 0.3)) if b > 38 else 0
        lie[k] = view.spill(wall, 1, 0, k, t - ck.at(q), gone=min(gone, 0.999), mood="wow" if b < 46 else "calm")
    # the threads of a clot that do not manage to stay
    if 25.9 < b < 30.5:
        have = min(1, (b - 25.9) / 0.95) if b < 27 else {27: 0.62, 28: 0.3}.get(int(b), 0.0)
        view.fibrin([(MX - 27, MY - 12 + 11 * j) for j in range(3)], [(MX + 27, MY - 8 + 11 * j) for j in range(3)], have, width=3.4)
    if 46.2 < b < 50.4:                                                                 # these ones do
        for j in range(5):
            u = arrive((b - 46.3 - 0.13 * j) * BEAT, (MX - 60 + 30 * j, -10), (MX - 24 + 12 * j, MY - 3 + 4 * (j % 2)), dur=0.3)
            view.platelet(*u, 9 * min(1, (50.4 - b) / 0.4), awake=min(1, max(0, (b - 46.4) * 2)), mood="happy", who=j)
    for n in range(8):
        x, y_, a = enzyme(n, b)
        shown = 1.0 if b < 46.8 + 0.25 * n else max(0.0, 1 - (b - 46.8 - 0.25 * n) / 0.5)
        if shown <= 0 or (n < 3 and b < 12 + n) or (n > 2 and b < 21 + 1.2 * n - 0.1):
            continue
        since = t - ck.at(CATCH[n])
        dead = min(1.0, max(0.0, since / 0.12))
        hop = squash(t - ck.at(LAND[n]), 0.3) if n < 3 and b < 16 else 1.0
        view.toxin(x, y_ + (0 if b < 20 else 3 * math.sin(math.tau * b / 4 + n)) * (1 - dead), 17, to=a, bite=bite(n, t, b), asleep=dead, size=hop * shown, who=n)
    antibodies(view, t, b)
    if b > 49.8:
        route = [(49.8, (-190.0, 180.0)), *[(EATEN[k] + 0.05, lie[k]) for k in ROWS], (54.6, (MX + 235.0, 205.0))]
        view.white(*track(b, route, ease=lambda u: u, over=9), 32, eat=v.glow("clean", t, 0.15), mood="happy", look=(0.6, 0.2))
    # light on every hit
    for name, spots, colour, q0 in (("cut", [wall.thread(*k) for k in CUTS], "#fff2b4", SNIP), ("knot", [wall.thread(*k) for k in reversed(CUTS)], "#ffe98a", KNOT)):
        for p, q in zip(spots, q0, strict=True):
            since = t - ck.at(q)
            if 0 <= since < 0.45:
                hud.sparks(c, *view.point(*p), since, n=9, reach=34, colour=colour)
    for n, q in enumerate(CATCH):
        since = t - ck.at(q)
        if 0 <= since < 0.5:
            x, y_, a = enzyme(n, 46)
            hud.wave(c, *view.point(*view.toxin_middle(x, y_, 17, a)), since, reach=58, colour="#a4ecff")
    if 20 <= b < 21:
        hud.wave(c, *view.point(MX, MY), t - ck.at(20), reach=150, colour="#ffb09a")
    if 26 <= b < 30.4:                                                                # what is left of it
        left = track(b, [(26, 1.0), (27, 0.68), (28, 0.36), (29, 0.08)], over=0.2)
        x0, y0, w = 60, 217, 240
        hud.write(c, "FIBRINÓGENO", 180, y0 - 30, "#fff4d2", size="big", align="center", outline="#1a0b26")
        c.rect(x0 - 4, y0 - 4, w + 8, 24, "#1a0b26")
        c.rect(x0, y0, w, 16, "#4a2a4c")
        c.rect(x0, y0, max(4, w * left), 16, "#ffd25e" if left > 0.4 else "#f7685c")
    if 38.6 < b < 46:
        done = sum(b >= q for q in CATCH)
        hud.write(c, f"{done}/8", 180, 226, "#a4ecff", size="big", align="center", outline="#1a0b26")


def inside(c, t):
    b = ck.to_beat(t)
    if b < 12.0:
        skin(c, t)
    if b >= 11.45:
        iris(c, lambda: vessel(c, t), 180, 360, smooth(min(1, (b - 11.45) / 0.55)) ** 1.5)


# ----------------------------------------------------------------------------- the path, 60..72: one shot that crosses the end of the film
SIZE, FLOOR, STOP, SNAKE = 1.45, 1590, 420, (868, 1625)
ANKLE = (STOP + 34, FLOOR - 62)
D = 12 * BEAT


def path(t0):
    """The path from beat 60. t0: seconds of it that have passed when the scene starts."""
    at = lambda b: (b + 4) * BEAT                                                      # beats of the film to seconds of this shot
    place = still("fo", scenery("forest", "morning").element("fo_p", D), zoom=1.6)
    man = look.who("hiker", "man", -40, FLOOR, SIZE).walk(STOP, 0.0, at(2.06))
    man.feel("happy").feel("panicked", at=at(2)).feel("crying", at=at(5)).pose("rest").pose("banzai", at=at(2)).pose("despair", at=at(5)).jump(at(2.75), 90)
    snake = look.snake("snake", *SNAKE, 1.35, facing=-1).feel("angry", at=at(0.8)).strike(at(2), to=ANKLE, hold=0.3)
    snake.feel("calm", at=at(4.5))
    holes = []
    for k, q in enumerate((5, 5.5)):
        s = Beat(lambda t, q=q: 0 if t < at(q) - 0.05 else min(1.0, (t - at(q) + 0.05) / 0.05) * (1 + 0.8 * math.exp(-max(0.0, t - at(q)) / 0.1)))
        x = ANKLE[0] - 11 + 20 * k - 18
        holes += [ring(f"hr{k}", at(q), r=80, color="#ff5a4c", x=x, y=ANKLE[1] - 6), Ellipse(f"ho{k}", x=x, y=ANKLE[1] - 6, rx=6.5, ry=8, fill="#b3122e", scale_x=s, scale_y=s)]
    hit = sparks("hit", at(2), color="#ff6a4c", core="#fff1a8", reach=230, n=16, x=ANKLE[0], y=ANKLE[1])
    puff = dust("puff", at(2.75) + 0.95, x=STOP, y=FLOOR)
    world = [place, man.element(D), snake.element(D), *holes, hit, puff]
    near = Beat(lambda t: 1 + 0.06 * smooth(min(1, max(0, (t - at(-4)) / (6 * BEAT)))) + 0.9 * smooth(min(1, max(0, (t - at(3.8)) / (1.4 * BEAT)))) + 0.05 * math.exp(-max(0, t - at(2)) / 0.1) * (t >= at(2)))
    red = Rect("red", x=540, y=960, w=W, h=H, fill="#ff3b2f", opacity=Beat(lambda t: 0.4 * math.exp(-(t - at(2)) / 0.08) if t >= at(2) - 1e-6 else 0.0))
    shot = [Group("jolt", x=shiver([at(2)], 26), children=[around("cam", near, *ANKLE, world)]), red]
    from vectorframes.shaders import retimed

    return [retimed(Group("shot", children=shot), lambda t: t + t0)]


@v.scene(0, 8, "#8fc3e0")
def bitten(s):
    return [dive("dv", path(4 * BEAT), [s.pixels("in", inside)], s.at(8), dur=0.9, x=ANKLE[0] - 19 * 1.96, y=ANKLE[1] - 6 * 1.96, zoom=9, ring="#ffd9b0")]


@v.scene(8, 32, "#120a2c")
def venom_works(s):
    return [s.pixels("in", inside)]


# ----------------------------------------------------------------------------- the hospital
def room(id, k=1.0, x=540, y=1100, dx=0):
    return Group(f"{id}_z", x=x + dx, y=y, scale_x=k, scale_y=k, children=[Group(f"{id}_zo", x=-x, y=-y, children=[still(id, scenery("consultation", "noon").element("room", 4.0), zoom=1.2)])])


def test_tube(c, t):
    b = ck.to_beat(t)
    c.sky(("#2a2350", "#3a3270", "#51489a"), centre=(180, 330), radius=300)
    tilt = track(b, [(32, 0), (33, 42), (34, -42), (34.9, 0)], over=0.35) + 6 * math.sin(7 * t) * v.glow("slosh", t, 0.3)
    a = math.radians(tilt)                                                            # it turns on its middle
    Body(c, t, zoom=1.15, centre=(180, 312)).tube(-55 * math.sin(a), 55 * math.cos(a), 0.62, tilt=tilt)
    hud.write(c, f"{round(20 * smooth(min(1, max(0, (b - 32) / 1.8))))} MIN", 180, 380, "#ffe98a", size="big", align="center", outline="#1a0b26")


@v.scene(32, 35, "#f6ead2")
def tested(s):
    a = s.at
    doc = look.who("doctor", "doc", 300, 1640, 1.5, turn=0.4).feel("serious").feel("worried", at=a(33.6)).pose("offer")
    grow = Beat(lambda t: min(1.0, 0.5 + t / 0.12) * (1 + 0.06 * math.exp(-t / 0.1) * math.cos(30 * t)))
    X, Y, R = 680, 1010, 300
    lens = Group("lens", x=X, y=Y, scale_x=grow, scale_y=grow, children=[Ellipse("le", rx=R + 16, fill="#ffffff"), Group("lc", clip=Ellipse("lh", rx=R), children=[Group("lp", x=-540, y=-960, children=[s.pixels("tube", test_tube)])])])
    return [room("ro", 1.12, dx=0), doc.element(s.duration), lens]


CHAIR, SEAT = (400, 1610), 1.4


def sitting(id, dur, mood, pose="rest", at=None):
    p = look.who("patient", id, *CHAIR, SEAT).feel(mood).pose(pose)
    p.sit(height=205, side=1)
    if at:
        for t, m, g in at:
            p.feel(m, at=t).pose(g, at=t)
    return [look.chair(f"{id}_ch", 330, "#7fb5a8", x=CHAIR[0] - 6, y=CHAIR[1]), p.element(dur)]


ARM = (512, 1350)


def line(id, x, y):
    return Path(id, d=f"M{x} {y}C{x} {y + 260} {ARM[0] - 160} {ARM[1] + 150} {ARM[0]} {ARM[1]}", fill=None, stroke="#8fd3ee", stroke_width=9)


@v.scene(35, 38, "#f6ead2")
def cured(s):
    a = s.at
    falls = [a(q) for q in (35, 36, 37)]
    doc = look.who("doctor", "doc", 850, 1640, 1.4, turn=-0.4).feel("determined").pose("explain")
    world = [room("ro"), look.drip("iv", falls, x=150, y=1640), doc.element(s.duration), *sitting("sick", s.duration, "queasy"), line("tb", 88, 1052), *[ring(f"dr{k}", q, r=90, color="#54bdf2", x=88, y=1020) for k, q in enumerate(falls)]]
    return [dive("dv", world, [s.pixels("in", inside)], a(38), dur=0.7, x=ARM[0], y=ARM[1], zoom=7, ring="#a4ecff")]


@v.scene(38, 53.6, "#120a2c")
def caught(s):
    return [s.pixels("in", inside)]


@v.scene(53.6, 60, "#f6ead2")
def advice(s):
    a = s.at
    doc = look.who("doctor", "doc", 830, 1800, 1.15, turn=-0.4).feel("happy").pose("explain").pose("no", at=a(56) - 0.15).feel("stern", at=a(56) - 0.1).feel("happy", at=a(59)).pose("thumb", at=a(59))
    pat = look.who("patient", "well", 330, 1800, 1.15).feel("relieved").pose("rest").feel("joyful", at=a(59)).pose("banzai", at=a(59))
    cards = [look.card(f"c{k}", 215 + 325 * k, 700, a(56 + k), kind) for k, kind in enumerate(("tie", "cut", "suck"))]
    world = [room("ro"), pat.element(s.duration), doc.element(s.duration)]
    return [dive("dv", world, [s.pixels("in", inside)], a(54.5), dur=0.45, x=330, y=1450, zoom=7, back=True, ring="#a4ecff"), Group("cs", x=540, y=745, scale_x=0.76, scale_y=0.76, children=[Group("cs_o", x=-540, y=-700, children=[Group("cs_s", y=shiver([a(56), a(57), a(58)], 14), children=cards)])])]


@v.scene(60, 64, "#8fc3e0")
def again(s):
    return path(0.0)
