"""{name}. The plan is beats.md. Skill: vf-medical-short.
Look at it: python -m vectorframes boards {name}. Make it: python -m vectorframes render {name}"""

# STARTER: this is a whole film about a scraped knee, so that you begin from something that works. Tell YOUR story with it, part by part, and delete this line when nothing of the knee is left
import dataclasses
import math
from pathlib import Path

from vectorframes import Ellipse, Group, Rect, styles
from vectorframes.particles import dust, ring, sparks
from vectorframes.project import project_look
from vectorframes.pulse import Beat, Body, Clock, Pulse, Song, dive, hud, jolt, looped, push, smooth, still, track
from vectorframes.pulse.body import arrive, squash
from vectorframes.pulse.song import STYLES
from vectorframes.scenery import scenery

look = project_look(Path(__file__).parent)      # the characters, and what surrounds them
px = project_look(styles.HOME / "pixelbeat")    # the letters and colours of the pixels
W, H = 1080, 1920
ck = Clock(120, 16)                             # 32 s, 64 beats: what the references measure
BEAT = ck.beat

# ----------------------------------------------------------------------------- 1. THE SONG: minor and behind a filter while there is harm, major and open with the cure. Write your own TUNE (skill vf-composing)
TUNE = ((0, 4, 0.5), (0.5, 7, 0.5), (1, 9, 1), (2.5, 7, 0.5), (3, 8, 1), (4, 7, 0.5), (4.5, 4, 0.5), (5, 5, 1.5), (7, 4, 1),
        (8, 4, 0.5), (8.5, 7, 0.5), (9, 11, 1), (10.5, 9, 0.5), (11, 8, 1), (12, 9, 0.5), (12.5, 8, 0.5), (13, 7, 2.5))
harm = dataclasses.replace(STYLES["curious"], mode="minor", chords=(0, 3, 5, 4), swing=0.0, voices=("pad", "bass_pluck", "marimba", "epiano", "bell"),
                           kick="x...x...x...x...", snare="....x.......x..o", hat="..x...x...x...xo", clap=True, bass="0..0..7.0..0.4.7", arp=(0, 7, 4, 7, 9, 7, 4, 2, 0, 7, 4, 7, 11, 9, 7, 4),
                           stab="x..x..x...x..x..", stab_voice="epiano", lead=TUNE, phrase=4, tune="key")
CURE = {"mode": "major", "chords": (0, 4, 5, 3), "stab_voice": "piano"}
song = Song(ck, harm, [(0, "kick hat bass pad arp stab"), (2, "pad bass arp hat"), (4, "kick snare hat bass pad arp"), (6, "kick snare hat bass pad arp stab"), (8, "pad arp bass hat"), (9, "kick pad arp bass hat stab", CURE),
                       (10, "all", CURE), (12, "kick snare hat shaker bass pad arp stab bell", CURE), (14, "kick snare hat bass pad stab lead arp", CURE), (15, "kick hat bass pad arp stab")],
            root=82.41, volume=0.8, stops=[(30, 2)], builds=[(36, 4)], sweep=[(0, 18000), (7, 18000), (8.2, 700), (16, 2600), (24, 7000), (29, 5000), (30, 500), (32, 1000), (38, 5000), (40, 18000), (64, 18000)])
pulse = v = Pulse(ck, song, theme=px.THEME, line=px.LINE)

# ----------------------------------------------------------------------------- 2. WHAT HAPPENS, in beats: each action is seen and heard. The drawing asks for it by its name
v.on("trip", 2, "boom")
v.on("trip_wood", 2, "clack", gain=0.8)
v.on("fall", 3, "thump", gain=1.2)
v.on("ouch", 3.5, "blip", step=9, octave=1, gain=0.7)
v.on("hurt", 5, "pop", step=4)
v.on("into", 8, "whoosh", length=1.0, gain=0.8)
v.on("open", 8, "thump", gain=1.0)
BLOOD = [9, 9.5, 10, 10.5, 11, 11.5, 12, 12.5, 13, 13.5, 14, 14.5]
v.on("blood", BLOOD, "bubble", climb=True, gain=0.9)
PLUG = [16, 17, 18, 19, 20, 20.5, 21, 21.5, 22, 22.5]
v.on("plug", PLUG, "pop", step=[0, 2, 4, 5, 7, 9, 11, 12, 14, 16], gain=0.9)
v.on("stick", PLUG, "tick", gain=0.5)
NET = [24, 25, 26, 27, 28]
v.on("net", NET, "pluck", step=[0, 2, 4, 7, 9], gain=1.0)
v.on("firm", 28, "clack", gain=0.9)
v.on("heart", [30, 31], "thump", gain=0.9)
v.on("heart_2", [30.35, 31.35], "thump", gain=0.5)
WATER = [33, 34, 35]
v.on("water", WATER, "splash", gain=0.6)
v.on("water_low", WATER, "bubble", step=[0, 2, 4], gain=0.8)
v.on("plaster", 37, "clack", gain=1.0)
v.on("inside", 38.5, "whoosh", length=0.8, gain=0.7)
CATCH = [39, 40, 41, 42, 43, 43.5, 44, 44.5]
v.on("catch", CATCH, "bell", step=[0, 2, 4, 7, 9, 11, 14, 16], gain=0.9)
v.on("gulp", CATCH, "gulp", climb=True, gain=0.8)
v.on("all", 45, "coin", step=7)
v.on("crust", 46, "clack", gain=0.8)
GROW = [47, 48, 49, 50, 50.5, 51, 51.5]
v.on("grow", GROW, "pluck", step=[0, 2, 4, 5, 7, 9, 11], gain=1.0)
v.on("grow_soft", GROW, "pop", climb=True, gain=0.5)
v.on("free", 52, "pop", step=12, gain=1.0)
v.on("well", 53, "coin", step=9)
v.on("outside", 54.5, "whoosh", length=0.6, gain=0.6)
v.on("yes", [56, 57, 58], "clack", gain=0.8)
v.on("yes_high", [56, 57, 58], "bell", step=[0, 4, 7], gain=0.7)
v.on("steps", [60.5, 61.5, 62.5, 63.5], "tick", gain=0.35, pan=-0.3)

# ----------------------------------------------------------------------------- 3. THE SIGNS: one verb each. The question crosses the end of the video
v.sign(62, 64 + 4.75, ["¿QUÉ PASA", "*BAJO LA PIEL*", "SI TE RASPAS?"], y=78, bare=True)
for a_, b_, lines, note in [
    (8.5, 15.9, ["SE ROMPE", "*LA BARRERA*"], "y la sangre sale"), (16, 23.9, ["LAS PLAQUETAS", "*TAPAN EL HUECO*"], ""), (24, 30.4, ["UNA RED", "*LAS SUJETA*"], ""), (32, 37.5, ["AYÚDALAS:", "*AGUA LIMPIA*"], ""),
    (38.5, 45.9, ["LAS DEFENSAS", "*COMEN GÉRMENES*"], ""), (46, 53.9, ["Y LA PIEL", "*VUELVE A CRECER*"], ""), (54.5, 59.95, ["TU PARTE:", "*TRES PASOS*"], ""),
]:
    v.sign(a_, b_, lines, y=78, bare=True, note=note, note_at=a_ + 1 if note else None)

# ----------------------------------------------------------------------------- 3b. WHAT IS THAT? A name for each thing when it appears, and what it does. Whoever watches only sees little balls until somebody tells them
v.name(8.75, 11.5, "skin")
v.name(10.75, 15.5, "red:1")
v.name(11.75, 15.75, "fat")
v.name(16.5, 20.5, "platelet:0")
v.name(25, 29.4, "fibrin")
v.name(38.75, 42.75, "germ:7")
v.name(41.25, 45.75, "white")
v.name(46.25, 50, "crust")
v.name(50.25, 53.9, "skin:new", "PIEL NUEVA", note="cerró la herida")
v.say(4, 5.75, "¡Ay!", lambda t: tuple(k / 3 + (p - k / 3) * closer(t, ck.at) for p, k in zip((146, 297), KNEE)), to=(285, 215))            # and what they say gives the context
v.say(21, 23.8, "¡De aquí no pasas!", "platelet:4")
v.say(42.75, 44.45, "¡Oh, no!", "germ:7")
v.say(55, 59.95, "Si se hincha o duele\nmás, ve al médico", (238, 392), to=(128, 303))

# ----------------------------------------------------------------------------- 4. INSIDE THE BODY. Canvas of 360 x 640; the surface of the skin is at y = TOP of the body
TOP, WIDE, DEEP = -120, 92, 150
SPOTS = [(0, 2), (-8, -22), (11, -30), (-16, -49), (8, -56), (28, -72), (-24, -77), (3, -84), (-13, -107), (19, -106)]     # where each platelet stays, from the bottom of the wound up
GERMS = [(-96, -52), (92, -30), (-70, 34), (66, 52), (-118, 10), (112, 32), (-24, 74), (24, 98)]
ROUTE = [(38, (-250.0, 120.0)), *zip(CATCH, GERMS, strict=True), (46.5, (250.0, 190.0))]                       # a white cell goes from one to the next and ARRIVES on the beat
KEYS = [(8, (1.25, 0)), (15.4, (1.25, 0)), (16.4, (1.95, -34)), (23.5, (2.05, -34)), (24.5, (1.9, -40)), (29.5, (2.0, -40)), (32, (1.6, -30)), (38, (1.15, 12)), (45.8, (1.2, 12)), (47, (1.75, -48)), (53, (1.85, -52)), (55, (1.5, -40))]


def half(y):
    """Half of the width of the open wound at a height: from here come the ends of the threads."""
    return WIDE / 2 * max(0.0, 1 - (y - TOP) / DEEP) ** 0.75


def wound(b):
    """1 open .. 0 closed: it opens before the dive and closes one step on each beat of GROW."""
    return 1 - track(b, [(46, 0.0), *[(q, (k + 1) / len(GROW)) for k, q in enumerate(GROW)]], over=0.3)


def inside(c, t):
    b = ck.to_beat(t)
    zoom, y = track(b, KEYS, over=1)
    view = Body(c, t, at=(5 * math.sin(math.pi * b / 8) + v.shake("open", t, 6)[0], y), zoom=zoom, centre=(180, 392))
    hurt = 0.5 * min(1, max(0, (b - 8) / 6)) * (1 - smooth(min(1, max(0, (b - 46) / 7))))
    view.tissue(hurt)
    net = track(b, [(23.5, 0.0), *[(q, (k + 1) / len(NET)) for k, q in enumerate(NET)]], over=0.3) if b < 46 else 1.0
    beat = v.glow("heart", t, 0.2) if 29.9 < b < 32 else 0.0
    view.skin(TOP, wound=wound(b), wide=WIDE + 5 * beat, deep=DEEP, clot=1.0 if b >= 46 and wound(b) > 0.15 else 0, hurt=hurt)
    bleeding(view, t, b)
    if b < 47:                                                                        # the platelets: they come through the tissue and wake up when they touch
        for k, (q, (x, y_)) in enumerate(zip(PLUG, SPOTS, strict=True)):
            since = t - ck.at(q)
            if since > -0.5:
                s = -1 if k % 2 else 1
                x_, yy = arrive(since, (s * 210, y_ + 70), (x, y_), dur=0.5, bend=26)
                view.platelet(x_, yy, 13 * squash(since, 0.35) * (1 - smooth(min(1, max(0, b - 46)))), awake=min(1.0, max(0.0, since / 0.12)), mood="happy" if since > 0 else "wow", who=k)
                if 0 <= since < 0.4:
                    hud.sparks(c, *view.point(x, y_), since, n=7, reach=26, colour="#ffe98a")
    if net > 0 and b < 46:
        rows = [TOP + d for d in (6, 32, 58, 84)]
        view.fibrin([(-half(y_) - 4, y_) for y_ in rows], [(half(y_ + 12) + 4, y_ + 12) for y_ in rows], net)
    if b > 50:
        view.mark("skin", 15, TOP + 26, 5, "new")                                    # what has just grown, under the crust
    if b > 45.6:
        scab(view, t, b)
    defence(view, c, t, b)


def bleeding(view, t, b):
    """Red cells climb out of the wound and lie on the skin; they are washed away outside, at 32."""
    if b > 32:
        return
    for k, q in enumerate(BLOOD):
        u = min(1.0, max(0.0, (t - ck.at(q)) / 0.9))
        if t < ck.at(q):
            continue
        s, far = (-1 if k % 2 else 1), 66 + 21 * (k // 2 % 5) + 9 * (k // 10)
        climb, side = min(1.0, u / 0.55), smooth(max(0.0, (u - 0.35) / 0.65))
        lift = 34 * math.sin(math.pi * side)
        view.red(s * (6 + (far - 6) * side), 0 + (TOP - 14) * climb - lift - 13 * (k // 10), 14, spin=6 * (1 - u), mood="wow" if u < 1 else "sad", seed=k, who=k)


def scab(view, t, b):
    """The crust arrives at 46, and lets go when the skin under it is whole."""
    since = t - ck.at(52)
    x, y, r = (0.0, TOP - 4.0, 0.0) if since < 0 else (330 * since, TOP - 4 - 230 * since + 190 * since ** 2, 1.6 * since)
    w = WIDE / 2 + 18
    if since < 0.9:
        size = squash(t - ck.at(46), 0.2) * min(1.0, max(0.0, (b - 45.6) / 0.4))
        view.blob(x, y, w * size, 13 * size, "crust", angle=r, square=2.6, wobble=lambda a: 1 + 0.06 * _sin(7 * a) + 0.05 * _sin(13 * a))
        if b > 46:
            view.face(x, y, 0.8, mood="calm" if since < 0 else "happy")


def _sin(a):
    import numpy as np

    return np.sin(a)


def defence(view, c, t, b):
    if not 37 < b < 47.5:
        return
    for k, (q, (x, y)) in enumerate(zip(CATCH, GERMS, strict=True)):
        if b < q:
            view.germ(x + 3 * math.sin(math.tau * b / 2 + k), y + 3 * math.cos(math.tau * b / 2 + 2 * k), 14, mood="angry" if q - b > 0.6 else "wow", angle=0.3 * math.sin(k + b), who=k)
        elif t - ck.at(q) < 0.5:
            hud.wave(c, *view.point(x, y), t - ck.at(q), reach=54, colour="#ffffff")
    view.white(*track(b, ROUTE, over=0.8), 33, eat=v.glow("catch", t, 0.15), mood="happy", look=(0.4, 0.2))
    if b < 46:
        hud.write(c, f"{sum(b >= q for q in CATCH)}/{len(CATCH)}", 180, 206, "#a4ecff", size="big", align="center", outline="#1a0b26")


# ----------------------------------------------------------------------------- 5. THE ACCIDENT, 60..72: one shot that crosses the end of the film. at(2) is the second of beat 2; at(-4), of beat 60
SIZE, FLOOR, STOP = 1.5, 1600, 330
STONE = (STOP + 150, FLOOR + 6)
KNEE = (STOP + 34, FLOOR - 118)


def closer(t, at):
    """The camera of the accident. What is said there asks for it too, so that the tail of its balloon stays at the mouth."""
    return 1 + 0.05 * smooth(min(1, max(0, (t - at(-4)) / (6 * BEAT)))) + 0.75 * smooth(min(1, max(0, (t - at(4)) / (1.6 * BEAT)))) + 0.05 * math.exp(-max(0, t - at(3)) / 0.1) * (t >= at(3))


def accident(at, dur):
    place = still("bg", scenery("park", "morning").element("bg_p", dur), zoom=1.7)
    walker = look.who("victim", "kid", -60, FLOOR, SIZE).walk(STOP, 0.0, at(2.05)).feel("happy").feel("panicked", at=at(1.9)).pose("rest").pose("banzai", at=at(1.9)).feel("crying", at=at(3.3)).pose("despair", at=at(3.3))
    lean = Beat(lambda t: 74 * smooth(min(1, max(0, (t - at(2)) / BEAT))) ** 1.7 * (1 - smooth(min(1, max(0, (t - at(3.4)) / (0.8 * BEAT))))))     # it falls on 3, in the dust, and gets up
    up = Group("up", x=STOP, y=FLOOR, rotation=lean, children=[Group("up_o", x=-STOP, y=-FLOOR, children=[walker.element(dur)])])
    stone = Group("st", x=STONE[0], y=STONE[1], children=[Ellipse("st_s", y=4, rx=70, ry=12, fill="#4a4048", opacity=0.18), Ellipse("st_b", y=-24, rx=54, ry=34, fill="#a7a3ad"), Ellipse("st_l", x=-12, y=-36, rx=30, ry=14, fill="#cfccd4")])
    pop = Beat(lambda t: 0 if t < at(5) - 0.05 else 1 + 0.8 * math.exp(-max(0.0, t - at(5)) / 0.1))
    mark = Group("mk", x=KNEE[0], y=KNEE[1], scale_x=pop, scale_y=pop, children=[Ellipse("mk0", rx=24, ry=17, fill="#d8485a"), Ellipse("mk1", x=-4, y=2, rx=12, ry=8, fill="#a81c34")])
    blows = [sparks("hit", at(2), color="#ff9a4c", core="#fff1a8", reach=200, n=14, x=STONE[0] - 30, y=STONE[1] - 40), dust("puff", at(3), x=STOP + 60, y=FLOOR, w=620, n=18), ring("rg", at(5), r=110, color="#ff5a4c", x=KNEE[0], y=KNEE[1])]
    near = Beat(lambda t: closer(t, at))
    flash = Rect("red", x=540, y=960, w=W, h=H, fill="#ff3b2f", opacity=Beat(lambda t: 0.35 * math.exp(-(t - at(3)) / 0.08) if t >= at(3) - 1e-6 else 0.0))
    return [Group("jolt", x=jolt([at(2)], 16), y=jolt([at(3)], 30), children=[push("cam", near, *KNEE, [place, stone, up, mark, *blows])]), flash]


@v.scene(0, 8, "#8fc3e0")
def begins(s):
    return [dive("dv", looped(s, 60, accident), [s.pixels("in", inside)], s.at(8), dur=0.9, x=KNEE[0], y=KNEE[1], zoom=9, ring="#ffd9b0")]


@v.scene(8, 32, "#120a2c")
def harm_and_plug(s):
    return [s.pixels("in", inside)]


# ----------------------------------------------------------------------------- 6. OUTSIDE AGAIN: the treatment, and what to do
CHAIR, SEAT = (430, 1640), 1.6
SORE = (CHAIR[0] + 112, CHAIR[1] - 116)


def sitting(id, dur, *moods):
    """moods: (second, feeling, gesture)"""
    p = look.who("victim", id, *CHAIR, SEAT)
    for t, feeling, gesture in moods:
        p.feel(feeling, at=t).pose(gesture, at=t)
    p.sit(height=235, side=1)
    return [look.chair(f"{id}_ch", 375, "#7fb5a8", x=CHAIR[0] - 6, y=CHAIR[1]), p.element(dur)]


def room(id, k=1.0):
    return push(f"{id}_z", k, 540, 1100, [still(id, scenery("consultation", "noon").element(f"{id}_p", 4.0), zoom=1.3)])


@v.scene(32, 38.5, "#f6ead2")
def treated(s):
    a = s.at
    x, y = SORE
    red = Ellipse("sr", x=x, y=y, rx=26, ry=18, fill="#d8485a", opacity=Beat(lambda t: 1 - 0.3 * sum(t >= a(q) for q in WATER)))
    care = [red, *[look.splash(f"w{k}", a(q), reach=130, x=x, y=y) for k, q in enumerate(WATER)], look.plaster("pl", 130, at=a(37), x=x, y=y, rotation=-12), ring("pr", a(37), r=130, color="#ffffff", x=x, y=y)]
    world = [room("ro"), *sitting("sick", s.duration, (0, "sad", "cheer"), (a(33), "surprised", "cheer"), (a(37), "relieved", "cheer")), *care]
    near = s.of(lambda b: 1 + 0.14 * smooth(min(1, max(0, (b - 32) / 2))))
    return [dive("dv", [push("cam", near, x, y - 60, world)], [s.pixels("in", inside)], a(38.5), dur=0.6, x=x, y=y, zoom=7, ring="#a4ecff")]


@v.scene(38.5, 53.6, "#120a2c")
def cured(s):
    return [s.pixels("in", inside)]


@v.scene(53.6, 60, "#f6ead2")
def advice(s):
    a = s.at
    doc = look.who("doctor", "doc", 800, 1800, 1.0, turn=-0.4).feel("happy").pose("explain").pose("thumb", at=a(59))
    well = look.who("victim", "well", 330, 1800, 1.0).feel("happy").pose("rest").feel("joyful", at=a(59)).pose("banzai", at=a(59))
    cards = [look.card(f"c{k}", icon, name, a(56 + k), ok=True, x=215 + 325 * k, y=640) for k, (icon, name) in enumerate((("wash", "LAVA"), ("dry", "SECA"), ("cover", "CUBRE")))]
    world = [room("ro"), well.element(s.duration), doc.element(s.duration)]
    return [dive("dv", world, [s.pixels("in", inside)], a(54.5), dur=0.45, x=345, y=1710, zoom=7, back=True, ring="#a4ecff"), Group("cs", y=jolt([a(56), a(57), a(58)], 14), children=cards)]


@v.scene(60, 64, "#8fc3e0")
def again(s):
    return looped(s, 60, accident)
