"""¿Cómo corta una motosierra? 16 bars at 101.587 bpm: an engine of 13,000 rpm seen 128 times slower explodes exactly once per beat."""

import dataclasses
import math
from pathlib import Path

import numpy as np

from vectorframes.project import project_look
from vectorframes.pulse import (
    STYLES,
    Belt,
    Camera,
    Clock,
    Paint,
    Pulse,
    Song,
    Spin,
    box,
    circle,
    coil,
    copies,
    cylinder,
    gear,
    ground,
    hud,
    join,
    lathe,
    ribbon,
    ring,
    rounded,
    sector,
    slab,
    smooth,
    smooth_path,
    track,
    tube,
)

look = project_look(Path(__file__).parent)
M, TH = look.MATERIALS, look.THEME
ORANGE, CREAM, BLACK, STEEL, DULL, BRASS, EDGE, RED, BARK, WOOD, RING, CHIP, MOSS = (M[k] for k in ["orange", "cream", "black", "steel", "dull", "brass", "edge", "red", "bark", "wood", "ring", "chip", "moss"])

ck = Clock(60 * 30 * 64 / 1134, 16)
RPM = ck.bpm * 128                                         # 13,003: the 13,000 of the real saw, moved 0.03 % so that the loop is a whole number of frames
spin = Spin(ck, RPM, [(0, 1), (8, 128), (16, 64), (20, 128), (50, 64), (51, 32), (52, 16), (53, 8), (54, 4), (55, 1)], glide=[0, 3, 0, 0, 0, 0, 0, 0, 0, 0])
engine = dataclasses.replace(STYLES["engine"], chords=(0, 5, 3, 6), bass="0..00.0.0..0.7.5", hat="..x...x...x.x.x.",
                             lead=((0, 7, 0.75), (1, 9, 0.5), (1.5, 11, 1), (3, 9, 0.5), (4, 7, 0.75), (5, 4, 0.5), (5.5, 5, 0.5), (6, 7, 1.5)))
song = Song(ck, engine, [(0, "kick snare hat bass arp"), (2, "bass pad shaker hat"), (3, "kick bass hat pad"), (4, "kick snare bass hat arp"), (5, "kick bass shaker pad"), (6, "bass pad shaker hat arp"),
                         (6.5, "kick snare bass hat arp"), (7, "bass pad shaker arp"), (8, "kick bass shaker pad"), (9, "kick bass shaker pad arp bell"), (10, "kick snare bass hat pad"),
                         (11, "kick snare bass hat arp"), (12, "kick bass hat arp pad"), (14, "all")], root=RPM / 60 / 4)
v = Pulse(ck, song, theme=TH, line=look.LINE, pixel=5, mix=0.75)      # asked by the user: larger pixels and a dithering that is seen on a phone


def pulse_in(b: float, beats: list[float], over: float = 0.3) -> float:
    """How many of these beats have been completed: each step travels in the last `over` beats and arrives on its beat."""
    return sum(smooth((b - x + over) / over) for x in beats)


# ============================================================================= the saw. cm; the nose of the bar at the origin, the body at the right
SPROCKET = 40.0
belt = Belt(3.1, 2.3, SPROCKET)
LINKS = 52                                                 # drive links of this chain: a cutter every two, left and right in turns
STEP = belt.length / LINKS


def chain_turns(t: float) -> float:
    """How far the chain has gone, in links: the sprocket has 7 teeth."""
    return spin.turns(t) * 7


cutter_s = [join([slab([(-0.95, 0.35), (0.95, 0.35), (1.0, -0.75), (0.55, -0.75), (0.3, -0.25), (0.05, -1.0), (-0.95, -0.85)], 0.3, STEEL, name="cs").move(0, 0, 0.2 * s),
                  box(0.95, 0.24, 0.75, EDGE, name="ct").move(-0.45, -1.0, 0.12 * s)]).scale(1.15) for s in (-1, 1)]
tie_s = slab(rounded(1.7, 0.75, 0.35, 3), 0.55, BLACK, name="ts")


def chain(moved: float):
    d = moved * STEP
    return join([copies(cutter_s[0], belt.links(LINKS, d, 4, 0)), copies(cutter_s[1], belt.links(LINKS, d, 4, 2)), copies(tie_s, belt.links(LINKS, d, 2, 1))])


bar = join([slab(belt.outline(-0.35), 0.42, DULL, name="bar"), slab(rounded(19, 1.5, 0.7), 0.46, STEEL, name="slot").move(18, 0, 0), cylinder(1.5, 0.5, STEEL, seg=18, name="nose"), cylinder(0.45, 0.6, BLACK, seg=10, name="nose2")])
outside = join([                                            # handles, guard and trigger: what is seen also when the body is clear
    tube([(40, 3.0, 11.0), (39.2, 11, 11.4), (39.4, 16.4, 9.8), (40, 17.6, 5), (40.4, 16.4, 0.2), (40.8, 10.5, -1.0)], 0.95, BLACK, sides=9, name="front"),
    slab(rounded(1.3, 9.4, 0.6), 9.5, RED, round_=0.4, name="guard").turn("z", 0.32).move(33.6, 14.6, 4.8),
    tube([(56, 8.6, 4.6), (62, 9.6, 4.6), (68, 7.0, 4.6), (70.5, 1.5, 4.6), (67.5, -4.4, 4.6), (60, -5.8, 4.6), (54, -5.0, 4.6)], 1.25, BLACK, sides=9, name="rear"),
    box(1.0, 2.2, 0.9, RED, name="trigger").turn("z", 0.3).move(62.6, 7.0, 4.6),
])
# with its nose to the left we see its left side: the starter. The bar and the chain come out of the far side, as in every saw
body = join([
    slab(smooth_path([(31, -4.2), (34, -5.6), (48, -5.8), (56, -4.8), (58, -1), (57.5, 6), (54, 10.5), (44, 12.0), (36, 10.5), (32.5, 6), (31, 1)], 5), 9.5, ORANGE, round_=1.6, name="shell").move(0, 0, 4.6),
    cylinder(5.2, 1.6, CREAM, bevel=0.6, seg=36, name="starter").move(44.6, 1.6, 9.6), cylinder(1.5, 0.7, ORANGE, bevel=0.2, seg=20, name="boss").move(44.6, 1.6, 10.5),
    *[slab(sector(4.4, 2.2, -0.13, 0.13, 4), 0.14, BLACK, name=f"slit{i}").turn("z", i * math.tau / 12).move(44.6, 1.6, 10.48) for i in range(12)],
    box(3.0, 1.0, 1.1, BLACK, round_=0.4, name="pull").turn("z", 0.5).move(50.6, 6.6, 9.8),
    *[cylinder(1.35, 0.8, BLACK, seg=10, name=f"cap{i}").move(x, y, 9.5) for i, (x, y) in enumerate(((36.0, -1.6), (53.8, -1.6)))],
    box(4.6, 5.2, 5.0, BLACK, round_=0.6, name="muffler").move(31.8, 5.4, 4.6), box(0.6, 1.4, 2.4, DULL, name="mouth").move(29.4, 5.8, 4.6),
    outside,
])

# ----------------------------------------------------------------------------- the log and its cut
LOG_X, LOG_R, GAP = 16.0, 11.5, 0.62
FRONT = 10.5                                                # thickness of each slice


def log_piece(length: float, name: str, *, both: bool = False):
    parts = [cylinder(LOG_R, length, BARK, bevel=0.25, seg=36, name=name)]
    for s in (1, -1) if both else (1,):
        for i, r in enumerate((10.6, 9.0, 7.5, 6.1, 4.6, 3.2, 1.9, 0.8)):
            wob = [(r * (1 + 0.035 * math.sin(3 * a + i * 0.4) + 0.02 * math.sin(5 * a)) * math.cos(a), r * (1 + 0.035 * math.sin(3 * a + i * 0.4)) * math.sin(a)) for a in np.linspace(0, math.tau, 30, endpoint=False)]
            parts.append(slab(wob, 0.06, WOOD if i % 2 == 0 else RING, name=f"{name}r{s}").move(0, 0, s * (length / 2 + 0.02 + i * 0.03)))
    return join(parts)


slice_ = log_piece(FRONT, "slice", both=True).move(LOG_X, 0, GAP / 2 + FRONT / 2)
back = log_piece(46, "back").move(LOG_X, 0, -GAP / 2 - 23)
supports = join([cylinder(2.3, 40, BARK, seg=14, name="p1").turn("x", math.pi / 2).turn("z", 0.55).move(LOG_X + 3, -14, -26), cylinder(2.3, 40, BARK, seg=14, name="p2").turn("x", math.pi / 2).turn("z", -0.55).move(LOG_X - 3, -14, -29)])
FLOOR = -24.0

#            the cut goes through the loop: it starts at 60, crosses 64 = 0 and ends at 56
PUSH = [*range(1, 8), *range(48, 56)]
START = [60, 61, 62, 63]
v.on("bite", PUSH, "chop", gain=0.9, pan=0.1)
v.on("bite", [0, *START], "chop", gain=0.9, pan=0.1)
HIGH, LOW = LOG_R + 4.4, -LOG_R - 1.6


def height(b: float) -> float:
    """Middle of the bar at this beat."""
    if b < 56:
        done = pulse_in(b, [1, 2, 3, 4, 5, 6, 7], 0.45) + 0.04 * min(b, 8)
        deep = 7.6 - 1.05 * done
        return deep + (LOW - 7.6 + 1.05 * 7.32) * (pulse_in(b, list(range(49, 57)), 0.5) / 8)
    if b < 60:
        top = track(b, [(56, LOW), (56.6, LOW), (59, HIGH), (60, HIGH)], over=1.9)
        return top + (7.6 - HIGH) / 5 * pulse_in(b, [60], 0.4)
    return HIGH + (7.6 - HIGH) * (pulse_in(b, [60, 61, 62, 63, 64], 0.4) / 5)


def uncut(y: float):
    """The wood that still joins the slice to the log: what is under the chain."""
    top = y - 3.1 - 1.15
    if top <= -LOG_R + 0.3:
        return None
    a = math.asin(min(top / LOG_R, 0.999))
    arc = circle(LOG_R - 0.12, 26, math.pi - a, math.tau + a)
    return slab(arc, GAP + 0.02, WOOD, name="uncut").move(LOG_X, 0, 0)


v.on("fall", 57, "boom", gain=1.0)
v.on("fall", 57, "thump", gain=0.8)
v.on("feed", 59, "clack", gain=0.8)
v.on("feed", 59, "whoosh", length=0.6, gain=0.7)
v.on("up", 59, "servo", length=1.0, step=0, gain=0.5)


def saw_camera(b: float) -> Camera:
    #       beat  target              yaw    pitch  zoom roll
    keys = [(0, (25.0, 0.5, 0.0, -0.52, 0.30, 6.5, 0.10)), (8, (23.0, 0.5, 0.0, -0.60, 0.34, 6.9, 0.06)), (11, (9.0, -1.0, 0.0, -0.42, 0.24, 13.5, 0.0)), (12, (9.6, -1.0, 0.0, -0.40, 0.24, 14.0, 0.0)),
            (48, (33.0, 0.0, 0.0, -0.34, 0.24, 8.6, 0.04)), (52, (31.5, -1.0, 0.0, -0.40, 0.25, 8.0, 0.05)), (56, (25.0, 0.5, 0.0, -0.52, 0.30, 6.5, 0.10)), (59, (26.0, 6.0, 0.0, -0.46, 0.32, 6.2, 0.08)), (61, (26.0, 6.0, 0.0, -0.46, 0.32, 6.2, 0.08)), (64, (25.0, 0.5, 0.0, -0.52, 0.30, 6.5, 0.10))]
    x, y, z, yaw, pitch, zoom, roll = track(b, keys, over=8 if b < 8 else 3 if b < 12 else 4 if b < 56 else 2.6)
    return Camera((x, y, z), yaw, pitch, zoom, roll, lens=760, centre=(180, 335))


# ----------------------------------------------------------------------------- the forest behind, drawn once
def forest() -> np.ndarray:
    c = v.blank()
    c.sky(look.SKY, centre=(200, 250), radius=430, bend=0.8)
    r = np.random.default_rng(4)
    c.disc(268, 196, 25, "#1f5a50").disc(268, 196, 22, "#cfe8c0").disc(260, 190, 4, "#a9cfae").disc(276, 203, 3, "#a9cfae")
    for depth, (ramp, n) in enumerate(((("#0f3231", "#15403b"), 11), (("#0a2527", "#0f3130", "#143c37"), 8))):
        for i in range(n):
            x, w = (i + r.uniform(0.1, 0.9)) * 360 / n, r.uniform(5, 9) + depth * 7
            c.shape([(x - w / 2, -5), (x + w / 2, -5), (x + w * 0.7, 560), (x - w * 0.7, 560)], ramp, round_=w / 3, outline=None)
            for k in range(3 + depth):                                             # broken branches
                y, s = r.uniform(20, 430), r.choice((-1, 1))
                c.stroke([(x, y), (x + s * (w + 8), y - r.uniform(4, 12))], ramp[0], width=1 + depth)
    return c.px.copy()


FOREST = forest()
lawn = ground(np.linspace(-90, 130, 60), FLOOR + 0.8 * np.sin(np.arange(60) * 1.7) + 0.5 * np.sin(np.arange(60) * 0.7), FLOOR - 60, 150, MOSS, name="lawn").move(0, 0, -30)


# ----------------------------------------------------------------------------- sawdust: every grain is born at its own time and the loop does not cut any
RATE, LIFE = 150, 0.62
GRAINS = round(ck.duration * RATE)
_g = np.random.default_rng(12)
G = np.stack([_g.uniform(-1, 1, GRAINS), _g.uniform(0.35, 1, GRAINS), _g.uniform(-1, 1, GRAINS), _g.uniform(0, 1, GRAINS)], 1)


def working(b: float) -> float:
    """How much wood is leaving."""
    return (1.0 if b < 8 else max(0.0, 1 - (b - 8) / 1.5)) if b < 48 else 0.0 if b < 50.5 else min(1.0, 0.25 + (b - 50.5) / 4) if b < 55.9 else 0.0 if b < 60 else 1.0


def sawdust(c, t: float, cam: Camera) -> None:
    now = int(t * RATE)
    for k in range(now - int(LIFE * RATE), now + 1):
        born = k / RATE
        age = t - born
        i = k % GRAINS
        a, speed, side, luck = G[i]
        b0 = ck.to_beat(born % ck.duration)
        if not 0 <= age < LIFE or luck > working(b0) * (0.55 + 0.45 * v.glow("bite", born % ck.duration, 0.12)):
            continue
        y0 = height(b0) - 3.6
        x0 = LOG_X + math.sqrt(max(LOG_R**2 - y0**2, 1.0))
        x = x0 + (46 * speed + 6) * age
        y = y0 + (-10 + 26 * a) * age - 95 * age**2
        z = side * 10 * age
        if y < FLOOR:
            y = FLOOR + 0.3
        px, py = cam.point(x, y, z)
        s = 3 if speed > 0.8 else 2
        c.rect(px, py, s, s if luck > 0.3 else 1, ("#fff0c0", "#ffd27a", "#e2a04a")[i % 3])


SHELL = Paint(("#a8481c", "#ff8f35", "#ffd9a0"), ghost=0.9)
clear = slab(smooth_path([(31, -4.2), (34, -5.6), (48, -5.8), (56, -4.8), (58, -1), (57.5, 6), (54, 10.5), (44, 12.0), (36, 10.5), (32.5, 6), (31, 1)], 5), 9.5, SHELL, round_=1.6, name="shell").move(0, 0, 4.6)
SMALL = 0.8                                                 # the engine of part 1 on the axis of the sprocket, inside the saw


def inside_saw(t: float):
    """The clear body at beats 48 to 56: piston, crank and clutch of the parts before, now moving one another."""
    turn = spin.turns(t) % 1
    works, rod = engine_parts(turn)
    a = spin.angle(t)
    grip = join([drum, hubs, *[shoe.move(0.45, 0, 0).turn("z", i * math.tau / 3 + math.pi / 3) for i in range(3)]]).turn("z", -a).scale(0.98, 0.98, 0.9).turn("y", math.pi).move(SPROCKET, 0, 1.4)
    return join([grip, join([works, rod.move(0, 0, 2.6)]).scale(-SMALL, SMALL, SMALL).move(SPROCKET, 0, 5.4), outside, clear])


def whole(c, t):
    b = ck.to_beat(t)
    cam = saw_camera(b)
    c.px[:] = np.roll(FOREST, round((cam.yaw + 0.52) * 60 / c.k), axis=1)
    y = height(b)
    s = 0.12 * math.sin(t * 91) * (1 if spin.divider(t) < 8 else 0)                 # the hands feel it
    tilt = -0.05 + 0.03 * math.sin(b * math.pi / 4)
    saw = join([bar, chain(chain_turns(t)), inside_saw(t) if 48 <= b < 56 else body]).turn("z", tilt, about=(LOG_X, 0, 0)).move(0, y + s, 0)
    c.solids(lawn, cam, outline=False)
    things = [supports, saw]
    feed = track(b, [(0, 0.0), (58, -FRONT - GAP), (59, 0.0)], over=0.0001) if b < 58 else -(FRONT + GAP) * (1 - smooth((b - 58.4) / 0.6))
    cut = b < 56 or b >= 60
    if b < 56 or b >= 58:
        z = 0.0 if b < 56 else feed
        things += [slice_.move(0, 0, z), back.move(0, 0, z)]
        if (u := uncut(y if cut else 99 if b >= 58 else y)) is not None:
            things.append(u.move(0, 0, z))
    else:
        things.append(back)
        u = b - 56
        if u < 1:
            things.append(slice_.move(0, 0, -FRONT / 2).turn("x", 1.35 * u**2.2, about=(0, -LOG_R, 0)).move(0, (FLOOR + LOG_R + 1.5) * u**2, FRONT / 2 + 5 * u))
    if b >= 57 or b < 9:                                                            # the slice that fell, face up on the grass
        things.append(slice_.move(0, 0, -FRONT / 2).turn("x", 1.35, about=(0, -LOG_R, 0)).move(0, FLOOR + LOG_R + 1.5, FRONT / 2 + 5))
    c.solids(join(things), cam)
    if b < 11.9 or b >= 48:
        sawdust(c, t, cam)
    x0 = LOG_X + math.sqrt(max(LOG_R**2 - (y - 3.6) ** 2, 1.0))
    if b < 8 or 48 <= b < 56 or b >= 60:
        g = v.glow("bite", t, 0.09)
        px, py = cam.point(x0, y - 3.6, 0.5)
        c.glow(px, py, 14 + 30 * g, "#ffdf90", 0.9 * g)
        hud.sparks(c, px, py, v.since("bite", t), n=12, reach=44, colour="#ffe2a0", seed=v.count("bite", t), gravity=130)
    if 48 <= b < 56:                                                                  # the explosions, through the clear body
        g = math.exp(-(spin.turns(t) % 1) * 5) if b < 53 else 0.6
        c.glow(*cam.point(SPROCKET, y + 7.6, 7), 12 + 30 * g, "#ffb050", 1.1 * g)
    if 57 <= b < 60:
        px, py = cam.point(LOG_X, FLOOR, 16)
        hud.wave(c, px, py, t - ck.at(57), reach=170, colour="#bfe0b0", life=0.5, squash=0.3)
        hud.sparks(c, px, py - 6, t - ck.at(57), n=34, reach=120, colour="#d8b070", life=0.7, seed=3)
        c.shift(*v.shake("fall", t, 6))


# ----------------------------------------------------------------------------- opening and close
v.sign(63, 64 + 7.75, ["¿CÓMO CORTA UNA", "*MOTOSIERRA*?"], note="TODO PASA EN *CADA DIENTE*", note_at=3)
v.on("ride", 8.5, "servo", length=1.6, step=0, gain=0.6)
v.sign(8, 11.75, ["HASTA", "*100 KM/H*"], note="ASÍ VA *LA CADENA*", note_at=9)
v.sign(48, 55.75, ["TODO *JUNTO*"], sound="boom")
v.sign(56, 59.5, ["MÁS DE *700*", "*DIENTES* POR SEGUNDO"], size="bold", sound="bell")
v.sign(59.75, 62.75, ["CADA UNO,", "UN *DELFÍN*"])
v.on("part", [12, 20, 28, 40], "whoosh", length=0.5, gain=0.8)
v.on("part", [12, 20, 28, 40], "clank", step=0, octave=3, gain=0.35)
v.on("pass", [10, 10.5, 11, 11.5], "tick", step=[0, 4, 7, 9], octave=3, gain=0.7)
v.on("ladder", [50, 51, 52, 53, 54, 55], "blip", climb=True, gain=1.0)
v.on("rise", 48, "swell", length=0.5, gain=0.5)
v.on("rise", 55.99, "swell", length=3.0, gain=0.8)
for beat in range(50, 55):
    v.shout(beat, "×2", (64, 236))
v.shout(55, "×4", (64, 236))
v.shout(57, "¡PUM!", (84, 452), size="huge", life=0.6)
v.on("turn", [t for t in spin.hits() if ck.at(48) - 0.01 <= t < ck.at(53) - 0.01], "bang", seconds=True, gain=0.5)

# ============================================================================= 1: the engine, cut open. cm; the crankshaft at the origin, its axis towards us
BORE, CRANK, ROD, CROWN, HEAD = 2.55, 1.8, 6.4, 1.7, 10.35
HITS = [t for t in spin.hits() if ck.at(12) - 0.01 <= t < ck.at(20) - 0.01]
v.on("fire", HITS, "bang", seconds=True, gain=1.0)
v.on("fire", HITS, "zap", seconds=True, gain=0.22)
v.on("smoke", [12.5, 13.5, 14.5, 15.5, *[16.25 + i / 2 for i in range(8)]], "scratch", length=0.14, gain=0.45, pan=0.5)
v.sign(12, 19.75, ["¿QUÉ LA *EMPUJA*?"], number=1, note="UNA EXPLOSIÓN *EN CADA VUELTA*", note_at=14)
v.shout(16, "×2", (276, 440))

upright = -math.pi / 2                                       # what is built around z stands up
fins = [(BORE, HEAD + 1.15), (4.3, HEAD + 1.15), (4.3, HEAD + 0.75), (3.35, HEAD + 0.6)]
for k in range(6):
    y0 = HEAD + 0.15 - k * 0.92
    fins += [(3.35, y0), (4.7, y0 - 0.06), (4.7, y0 - 0.34), (3.35, y0 - 0.4)]
fins += [(3.3, 3.7), (BORE, 3.7), (BORE, HEAD + 1.15)]
barrel = join([lathe(fins, CREAM, seg=22, a0=0, a1=math.pi, name="barrel"), lathe([(0.01, HEAD + 1.15), (BORE, HEAD + 1.15), (BORE, HEAD), (0.01, HEAD), (0.01, HEAD + 1.15)], CREAM, seg=16, a0=0, a1=math.pi, name="roof")]).turn("x", upright)
plug = join([cylinder(0.42, 1.7, CREAM, seg=14, name="pl").move(0, 0, HEAD + 2.2), cylinder(0.75, 0.5, BRASS, seg=6, name="pn").move(0, 0, HEAD + 1.35), cylinder(0.24, 0.9, BRASS, seg=10, name="pt").move(0, 0, HEAD + 3.3),
             cylinder(0.13, 0.5, STEEL, seg=8, name="pe").move(0, 0, HEAD - 0.12)]).turn("x", upright).move(0, 0, 0.35)
pipe = join([box(2.4, 1.5, 2.0, BLACK, name="port").move(3.9, 7.55, 0.2), box(3.4, 3.8, 3.4, DULL, round_=0.5, name="muff").move(6.6, 7.4, -0.4), box(1.3, 0.9, 1.0, BLACK, name="tail").move(8.6, 6.6, 0.4)])
carb = join([box(2.2, 1.3, 1.8, BLACK, name="inlet").move(-3.9, 5.5, 0.2), box(2.6, 3.0, 3.0, BRASS, round_=0.4, name="carb").move(-6.1, 5.5, -0.3)])
crankcase = join([ring(circle(4.35, 44), circle(3.75, 44), 2.6, CREAM, name="case").move(0, 0, -0.5), cylinder(3.8, 0.3, BLACK, seg=40, name="bottom").move(0, 0, -1.8)])
crank = join([slab(np.concatenate([circle(3.2, 24, math.pi * 1.08, math.pi * 1.92), circle(0.95, 10, 0.1, math.pi - 0.1) + (0, CRANK)]), 0.8, STEEL, round_=0.1, name="web").move(0, 0, -0.9),
              cylinder(0.62, 2.4, BRASS, seg=18, name="pin").move(0, CRANK, 0.2), cylinder(0.85, 1.2, DULL, seg=20, name="shaft").move(0, 0, -0.2)])
piston = join([cylinder(BORE - 0.08, 2.9, STEEL, bevel=0.12, seg=30, name="piston").move(0, 0, 0.25), *[cylinder(BORE - 0.02, 0.17, BLACK, seg=30, name=f"seg{i}").move(0, 0, 1.2 - i * 0.42) for i in range(2)]]).turn("x", upright)
FIRE = [Paint(r, glow=0.35) for r in (("#ffe27a", "#fff6c8", "#ffffff"), ("#ff9a2e", "#ffc94f", "#fff0a0"), ("#d8431c", "#f7741f", "#ffb03c"), ("#7a2c22", "#a8482a", "#cf6f35"))]
SMOKE = Paint(("#4a5a5c", "#6d7d7c", "#94a19c"), glow=0.1)
FRESH = [Paint(r, glow=0.1) for r in (("#123f4e", "#1b5a68", "#277684"), ("#17566a", "#23788a", "#34a0ab"), ("#1f7f8e", "#36adb6", "#6fdcd8"))]


def crown_at(angle: float) -> tuple[float, float]:
    """Height of the piston pin and of its crown. angle 0 = at the top."""
    pin = CRANK * math.cos(angle) + math.sqrt(ROD**2 - (CRANK * math.sin(angle)) ** 2)
    return pin, pin + CROWN


def engine_parts(turn: float):
    """The engine at this part of its turn, and its rod apart, which goes in front."""
    a = turn * math.tau
    pin, crown = crown_at(a)
    lean = math.atan2(CRANK * math.sin(a), pin - CRANK * math.cos(a))
    rod = join([slab([(-0.55, 0), (-0.38, ROD), (0.38, ROD), (0.55, 0)], 0.5, BRASS, name="rod"), cylinder(1.0, 0.7, BRASS, seg=20, name="big"), cylinder(0.62, 0.7, BRASS, seg=16, name="small").move(0, ROD, 0)])
    rod = rod.turn("z", lean).move(CRANK * math.sin(a), CRANK * math.cos(a), 0.6)
    gas = FIRE[min(3, int(turn / 0.085))] if turn < 0.34 else SMOKE if turn < 0.5 else FRESH[min(2, int((turn - 0.5) / 0.17))]
    room = cylinder(BORE - 0.05, max(HEAD - crown - 0.05, 0.12), gas, seg=26, name="gas").turn("x", upright).move(0, (HEAD + crown) / 2, 0)
    return join([crankcase, crank.turn("z", -a), barrel, pipe, carb, room, piston.move(0, pin, 0), plug]), rod


def motor_camera(b: float) -> Camera:
    x, y, yaw, pitch, zoom = track(b, [(12, (0.6, 5.2, -0.42, 0.16, 19.0)), (16, (0.4, 5.6, -0.20, 0.10, 20.5)), (20, (0.4, 5.6, 0.22, 0.14, 21.0))], over=4)
    return Camera((x, y, 0), yaw, pitch, zoom * (1 + 0.5 * (1 - smooth((b - 12) * 1.7)) ** 2), 0, lens=900, centre=(176, 332))


def motor(c, t):
    b = ck.to_beat(t)
    c.sky(look.EMBER, centre=(180, 250), radius=440, bend=0.9)
    cam, turn = motor_camera(b), spin.turns(t) % 1
    g = v.glow("fire", t, 0.1)
    c.glow(*cam.point(0, HEAD - 0.6, 0), 60 + 130 * g, "#ff8a30", 0.15 + 0.55 * g)
    works, rod = engine_parts(turn)
    c.solids(works, cam)
    c.solids(rod, cam)
    x, y = cam.point(0, HEAD - 0.35, 1.2)
    c.glow(x, y, 26 + 46 * g, "#fff0b0", 1.2 * g)
    hud.sparks(c, x, y, v.since("fire", t), n=12, reach=40, seed=v.count("fire", t), gravity=20, life=0.3)
    hud.wave(c, x, y, v.since("fire", t), reach=120, colour="#ffb060", life=0.4)
    s = v.since("smoke", t)                                                          # what is burnt leaves by the right
    if b >= 12.5 and s < 0.5:
        for i in range(7):
            q = s / 0.5
            px, py = cam.point(9.4 + (1.2 + i * 0.75) * q**0.6 * 1.3, 6.5 - 0.6 * i * q * 0.4 + 0.9 * math.sin(i * 2.1), 0.5)
            c.disc(px, py, (3 + i % 3 * 2) * (0.6 + q) * (1 - q * 0.6), ("#b7bdb0", "#8d9890", "#6b7974")[i % 3])
    c.shift(*v.shake("fire", t, 2, 0.05))


v.tag(12.75, 19.6, "BUJÍA", lambda t: motor_camera(ck.to_beat(t)).point(0, HEAD + 3.2, 0.5), (106, 168), colour="#cf9630")
v.tag(14.75, 19.6, "PISTÓN", lambda t: motor_camera(ck.to_beat(t)).point(-1.5, crown_at(spin.angle(t))[1] - 1.3, 2), (76, 282))
v.tag(17, 19.6, "CIGÜEÑAL", lambda t: motor_camera(ck.to_beat(t)).point(-1.6, -1.6, 0), (84, 480), colour="#1c8c95")

# ============================================================================= 2: the clutch. cm; its shaft at the origin. It is on the right side of the saw: seen from there, the bar leaves to the right
IDLE = 3000
REVS = [(24, 3300), (24.5, 3600), (25, 3900), (25.5, 4100), (26, 4200)]
v.on("idle", [20, 21, 22, 23], "bang", gain=0.45)
v.on("rev", [b for b, _ in REVS[:-1]], "blip", climb=True, gain=0.9)
v.on("rev", [b for b, _ in REVS[:-1]], "bang", gain=0.5)
v.on("rise", 25.99, "swell", length=1.1, gain=0.7)
v.on("grab", 26, "boom", gain=0.8)
v.on("grab", 26, "clank", step=0, octave=2, gain=1.0)
v.on("haul", [26 + i / 4 for i in range(1, 7)], "clack", gain=0.6, pan=0.3)
v.on("haul", [26 + i / 4 for i in range(1, 7)], "clank", step=[0, 4, 7], octave=3, gain=0.25, pan=0.3)
v.sign(20, 27.75, ["¿POR QUÉ PARA", "SIN *APAGARSE*?"], number=2, note="ACELERAS Y EL EMBRAGUE *LA ATRAPA*", note_at=24)


def revs(b: float) -> float:
    return IDLE + sum((r1 - r0) * smooth((b - at + 0.3) / 0.3) for (at, r1), r0 in zip(REVS, [IDLE, *(r for _, r in REVS)], strict=False)) + 2600 * smooth((b - 26.2) / 1.6)


_b = np.arange(20, 28.01, 0.01)
_turn = np.concatenate([[0], np.cumsum([revs(x) / IDLE * 0.01 for x in _b[:-1]])])              # one turn per beat at idle
_held = np.cumsum([0.01 * revs(x) / IDLE * smooth((x - 25.96) / 0.12) for x in _b])
DRUM = 4.1
shoe = join([slab(sector(3.35, 1.75, -0.86, 0.86, 14), 1.1, ORANGE, round_=0.1, name="shoe"), slab(sector(3.62, 3.3, -0.8, 0.8, 14), 1.0, BLACK, name="lining")])
hubs = join([cylinder(0.95, 1.5, STEEL, bevel=0.1, seg=24, name="hub"), cylinder(0.45, 1.8, BLACK, seg=6, name="hex"),
             *[box(1.5, 0.75, 0.8, DULL, name=f"arm{i}").move(1.3, 0, 0).turn("z", i * math.tau / 3) for i in range(3)]])
drum = join([ring(circle(DRUM + 0.35, 48), circle(DRUM, 48), 1.7, STEEL, name="drum"), cylinder(DRUM + 0.1, 0.25, DULL, seg=48, name="plate").move(0, 0, -0.85),
             *[cylinder(0.42, 0.1, BLACK, seg=14, name=f"hole{i}").move(3.55, 0, -0.7).turn("z", i * math.tau / 6 + 0.5) for i in range(6)],
             slab(sector(DRUM + 0.5, DRUM - 0.12, -0.13, 0.13, 6), 1.8, RED, name="markd")])
cbelt = Belt(2.7, 2.7, 60)
CL = 68
cstep = cbelt.length / CL
clink = [join([slab([(-0.9, 0.4), (0.9, 0.4), (0.95, -0.7), (0.5, -0.75), (0.25, -0.2), (0.05, -0.95), (-0.9, -0.8)], 0.35, STEEL, name="cs").move(0, 0, 0.25 * s),
               box(0.95, 0.25, 0.9, EDGE, name="ct").move(-0.42, -0.95, 0.15 * s)]).scale(-1, 1, 1) for s in (-1, 1)]
clutch_bar = slab(cbelt.outline(-0.45), 0.5, DULL, name="bar")


def clutch_camera(b: float) -> Camera:
    x, y, yaw, pitch, zoom, roll = track(b, [(20, (2.4, -0.4, -0.42, 0.22, 21.0, 0.42)), (26, (1.8, -0.2, -0.16, 0.12, 24.0, 0.36)), (28, (2.8, -0.5, 0.12, 0.10, 23.0, 0.30))], over=6 if b < 26 else 2)
    return Camera((x, y, 0), yaw, pitch, zoom * (1 + 0.4 * (1 - smooth((b - 20) * 1.7)) ** 2), roll, lens=900, centre=(186, 330))


def opening(b: float) -> float:
    """How far the weights have gone out, 0 to 1 = against the drum."""
    return 0.14 * pulse_in(b, [24, 24.5, 25, 25.5], 0.3) + 0.44 * smooth((b - 25.86) / 0.14)


def clutch(c, t):
    b = ck.to_beat(t)
    c.sky(look.DEEP, centre=(190, 330), radius=430, bend=0.9)
    cam = clutch_camera(b)
    fast, held = -math.tau * np.interp(b, _b, _turn), -math.tau * np.interp(b, _b, _held)
    out_ = 0.45 * opening(b) + 0.03 * v.glow("rev", t, 0.08) * (b >= 24)
    moved = np.interp(b, _b, _held) * 7 * (math.tau * 2.7 / 7) / cstep
    # the sprocket turns clockwise: the chain leaves over the top towards the nose and comes back along the bottom, with its wood
    links = [copies(clink[k], [(x, y, a, -1.9) for x, y, a in cbelt.links(CL, -moved * cstep, 4, 2 * k)]) for k in (0, 1)]
    ties = copies(slab(rounded(1.7, 0.75, 0.35, 3), 0.6, BLACK, name="ts"), [(x, y, a, -1.9) for x, y, a in cbelt.links(CL, -moved * cstep, 2, 1)])
    weights = [shoe.move(out_, 0, 0).turn("z", i * math.tau / 3 + math.pi / 3) for i in range(3)]
    springs = [coil(0.26, 1.35 + 0.9 * out_, 5, 0.09, BRASS, sides=5, name=f"sp{i}").turn("x", math.pi / 2).move(2.45 + out_, 0, 0.62).turn("z", i * math.tau / 3) for i in range(3)]
    c.solids(join([clutch_bar.move(0, 0, -1.9), *links, ties, gear(7, 2.3, 0.9, BRASS, name="sprocket").turn("z", held).move(0, 0, -1.9), drum.turn("z", held), join([hubs, *weights, *springs]).turn("z", fast)]), cam)
    x, y = cam.point(0, 0, 0.6)
    if b < 24:
        g = v.glow("idle", t, 0.1)
        c.glow(x, y, 20 + 30 * g, "#ffb060", 0.7 * g)
    elif b < 26:
        g = v.glow("rev", t, 0.1)
        for i in range(3):
            a = fast + i * math.tau / 3 + math.pi / 3
            c.glow(*cam.point(3.4 * math.cos(a), 3.4 * math.sin(a), 0.6), 12 + 26 * g, "#ffd070", 0.9 * g)
        hud.wave(c, x, y, v.since("rev", t), reach=70, colour="#ffcf5c", life=0.3)
    else:
        s, g = t - ck.at(26), v.glow("grab", t, 0.16)
        for r in (150, 210):
            hud.wave(c, x, y, s, reach=r, colour="#fff2c0", life=0.5)
        for i in range(3):
            a = fast + i * math.tau / 3 + math.pi / 3
            px, py = cam.point(DRUM * math.cos(a), DRUM * math.sin(a), 0.6)
            c.glow(px, py, 26 + 40 * g, "#ffe08a", 0.35 + 1.0 * g)
            hud.sparks(c, px, py, s, n=16, reach=70, seed=i + 5)
        px, py = cam.point(7, -2.9, -1.9)
        c.glow(px, py, 12 + 22 * v.glow("haul", t, 0.07), "#9ff6ee", 0.8 * v.glow("haul", t, 0.07) * (b > 26.2))
        c.shift(*v.shake("grab", t, 5))


v.tag(21, 25.6, "MOTOR: GIRA", lambda t: clutch_camera(ck.to_beat(t)).point(0, 0, 0.9), (150, 470), sound="pop")
v.tag(22, 25.6, "CADENA: QUIETA", lambda t: clutch_camera(ck.to_beat(t)).point(7.0, 2.9, -1.6), (232, 172), colour="#1c8c95", side="right")
v.tag(26.25, 27.7, "¡AVANZA!", lambda t: clutch_camera(ck.to_beat(t)).point(7.4, -2.9, -1.6), (232, 452), colour="#1c8c95", sound="pop", side="right")

# ============================================================================= 3: one tooth. Millimetres, true sizes; the chain is still and the wood passes to the left
v.sign(28, 39.75, ["¿CÓMO *MUERDE*?"], number=3, note="EL TOPE DEJA PASAR *0,6 MM*", note_at=30)
BITES = [float(x) for x in range(32, 40)]
v.on("dive", BITES, "chop", gain=1.15, pan=-0.1)
v.on("dive", BITES, "thump", gain=0.5)
v.on("chip", [x + 0.5 for x in BITES], "pop", step=[0, 4, 7, 9], octave=3, gain=0.8, pan=0.25)
v.on("splash", [36, 37, 38, 39], "splash", gain=0.75, pan=-0.2)
v.on("swim", [36.5, 37.5, 38.5, 39.5], "bubble", step=[4, 7, 9, 11], octave=3, gain=0.5, pan=-0.2)
v.on("measure", 30, "tick", gain=0.8)
v.on("drift", [28.5, 29.5, 30.5, 31, 31.5], "tick", step=[0, 4, 7], octave=3, gain=0.4)
v.on("rise", 32, "swell", length=0.7, gain=0.5)

PITCH = 9.525
side_plate = slab([(-8.0, 2.6), (8.0, 2.6), (8.9, 0.4), (8.4, -3.4), (7.5, -5.7), (6.2, -6.2), (4.9, -5.7), (4.0, -3.6), (2.5, -2.3), (1.0, -2.5), (0.1, -4.0), (0.7, -6.2), (-7.5, -5.4), (-8.7, -2.6), (-8.9, 0.2)], 1.6, STEEL, round_=0.15, name="cutter")
top_plate = join([slab([(-7.5, -5.0), (-7.5, -6.0), (0.7, -6.8), (1.0, -6.1)], 6.0, STEEL, name="blade"), slab([(0.35, -6.0), (0.45, -6.86), (1.5, -6.84), (1.1, -6.1)], 6.1, EDGE, name="edge")])


def tooth(side: int, paint: Paint = STEEL):
    """A cutter link: its plate on one side, its blade across the chain. side: 1 = towards us."""
    return join([side_plate.painted(paint).move(0, 0, 2.3 * side), top_plate.move(0, 0, 0.6 * side), slab(rounded(16, 6.4, 3.0), 1.4, DULL, name="far").move(0, 0, -2.3 * side),
                 slab(rounded(6.6, 0.5, 0.2), 0.1, DULL, name="scribe").move(-3.6, -3.6, (2.3 + 0.84) * side), *[cylinder(0.55, 7.0, DULL, seg=10, name=f"rivc{k}").move(k * PITCH / 2, 0, 0) for k in (-1, 1)],
                 *[cylinder(1.35, 6.6, BRASS, seg=12, name=f"riv{k}").move(k * PITCH / 2, 0, 0) for k in (-1, 1)]])


drive_link = slab([(-7.6, -2.6), (7.6, -2.6), (8.0, 0), (6.8, 2.6), (3.2, 4.2), (0.6, 8.4), (-1.6, 8.0), (-4.2, 4.0), (-7.2, 2.4), (-8.0, 0)], 1.5, BLACK, name="drive")
tie = join([*[slab(rounded(16, 6.2, 3.0), 1.4, DULL, name=f"tie{s}").move(0, 0, 2.3 * s) for s in (-1, 1)], *[cylinder(1.35, 6.4, BRASS, seg=12, name=f"rivt{k}").move(k * PITCH / 2, 0, 0) for k in (-1, 1)]])
others = join([drive_link.move(PITCH * k, 0, 0) for k in (-3, -1, 1, 3)] + [tie.move(PITCH * k, 0, 0) for k in (-2, 2)])
rail = join([slab([(-60, 3.2), (60, 3.2), (60, 40), (-60, 40)], 4.4, BLACK, name="rail"), box(120, 1.0, 4.8, DULL, name="lip").move(0, 3.7, 0)])
notch = join([cylinder(1.7, 0.3, DULL, seg=16, name="weld").move(0, 8.6, 2.2), cylinder(0.9, 0.35, BLACK, seg=12, name="weld2").move(0, 8.6, 2.25)])     # marks of the bar, which is still while the chain runs
REST, BITE, HOP = -6.2, 1.5, 1.4                             # where the stop touches; depth of the dive (the true 0.6 mm is measured before it) and jump
PER_BEAT = 21.0                                             # mm of wood per beat


def swim(b: float) -> tuple[float, float]:
    """Height and lean of the tooth: into the wood on the beat, out at the half, in the air before the next."""
    if b < 31.7:
        return 5.2 + 0.4 * math.sin(b * math.pi / 2), 0.0
    if b < 32:
        u = smooth((b - 31.7) / 0.3)
        return 5.2 * (1 - u), -0.16 * math.sin(math.pi * u)
    u = b % 1
    if u < 0.5:
        return -BITE * math.sin(math.pi * u / 0.5) ** 0.8, -0.17 * math.cos(math.pi * u / 0.5)
    return HOP * math.sin(math.pi * (u - 0.5) / 0.5), 0.17 * math.cos(math.pi * (u - 0.5) / 0.5)


def edge_y(b: float) -> float:
    return REST + (swim(b)[0] if b >= 32 else 5.2)


def flown(b: float) -> float:
    return (b - 28) * PER_BEAT if b >= 32 else 4 * PER_BEAT - (32 - b) * PER_BEAT * 0.45


def surface(b: float) -> tuple[np.ndarray, np.ndarray]:
    """The wood under the chain now: whole in front of the edge, cut behind it as the edge passed."""
    xs = np.concatenate([np.arange(-46, 1.0, 0.45), [1.05], np.linspace(1.12, 46, 24)])
    ys = np.full(len(xs), REST)
    for i, x in enumerate(xs):
        if x < 1.1:
            then = b - (1.1 - x) / PER_BEAT
            if then >= 32:
                ys[i] = min(REST, edge_y(then))
    return xs, ys


def shaving(b0: float, b: float):
    """The chip of the bite that began in b0: it curls in the hollow in front of the edge, lets go at the half and leaves."""
    u = min((b - b0) / 0.5, 1.0)
    n = 34
    a = np.linspace(0, 1, n) * (0.4 + 5.4 * u)
    r = 0.75 + 0.27 * a
    pts = np.stack([1.4 + 1.1 * u + r * np.sin(a) * 1.0, REST + 0.5 + r[0] - r * np.cos(a)], 1)
    m = ribbon(pts, 5.6, 0.55, CHIP, name="chip", edge=WOOD)
    s = b - b0 - 0.5
    if s > 0:
        mid = pts.mean(0)
        m = m.move(-mid[0], -mid[1], 0).turn("z", -9 * s).turn("y", 2.2 * s).scale(1 + 0.35 * s).move(mid[0] + 17 * s, mid[1] + 25 * s - 42 * s * s, 26 * s)
    return m


def tooth_camera(b: float) -> Camera:
    x, y, yaw, pitch, zoom = track(b, [(28, (0.0, -1.2, 0.50, 0.05, 12.8)), (32, (0.6, -3.4, 0.30, 0.13, 12.6)), (36, (0.6, -3.4, 0.22, 0.13, 12.0)), (40, (0.4, -5.2, 0.34, 0.15, 11.4))], over=3)
    return Camera((x, y, 0), yaw, pitch, zoom * (1 + 0.6 * (1 - smooth((b - 28) * 1.5)) ** 2), 0, lens=900, centre=(172, 318))


def grain(c, cam, b: float, xs, ys, z: float) -> None:
    """Rings of the trunk on the face of the wood, passing with it."""
    move = flown(b)
    for i in range(7):
        for k in range(-3, 4):
            cx = (k * 34 + i * 4.8 - move) % 170 - 85
            pts = [(cx + 3.2 * math.sin(q * 0.35 + i) + q * 0.42, -q - 7.2) for q in np.linspace(0, 44, 16)]
            seen = [cam.point(x, y, z) for x, y in pts if y < np.interp(x, xs, ys) - 0.4]
            if len(seen) > 1:
                c.stroke(seen, "#b9722f" if i % 3 else "#8f5222")


def dolphin(c, x: float, y: float, lean: float, size: float) -> None:
    body_ = [(-30, 1), (-20, -6), (-6, -11), (9, -10), (19, -5), (24, -3), (31, -1), (31, 2), (23, 3), (12, 7), (-4, 7), (-19, 4)]
    co, si = math.cos(lean), math.sin(lean)
    put = lambda pts: [(x + (p * co - q * si) * size, y + (p * si + q * co) * size) for p, q in pts]
    skin = ("#184a66", "#2a7898", "#4fb0c6", "#9fe6e6")
    c.shape(put(smooth_path([(-27, 0), (-39, -9), (-41, -6), (-36, 1), (-42, 8), (-38, 9), (-26, 4)], 4)), skin[1])
    c.shape(put([(-6, -9), (-9, -20), (-5, -20), (5, -9)]), skin[1])
    c.shape(put(smooth_path(body_, 5)), skin, round_=5 * size)
    c.shape(put(smooth_path([(-14, 5), (4, 3), (22, 2), (12, 7), (-4, 7)], 4)), "#e8fbf4", outline=None)
    c.shape(put([(3, 5), (-4, 15), (-1, 15), (10, 6)]), skin[1])
    ex, ey = put([(17, -3)])[0]
    c.rect(ex - 1, ey - 1, 2, 2, look.LINE)


WINDOW = (22, 410, 276, 88)


def sea(c, t: float, b: float) -> None:
    """A window to the sea: the same movement as the tooth above."""
    x, y, w, h = WINDOW
    grow = smooth((b - 35.75) / 0.25)
    w1 = w * grow
    x0 = x + (w - w1) / 2
    whole_ = lambda q: round(q / c.k) * c.k                                          # it begins and ends at whole pixels, whatever their size
    x0, y, w1, h = whole_(x0), whole_(y), whole_(w1), whole_(h)
    p = c.k                                                                          # its frame: a line of light on brass, and a dark one around, in whole pixels
    c.rect(x0 - 2 * p, y - 2 * p, w1 + 4 * p, h + 4 * p, TH.dark).rect(x0 - p, y - p, w1 + 2 * p, h + 2 * p, TH.frame).rect(x0 - p, y - p, w1 + 2 * p, p, TH.frame_light)
    keep = c.px.copy()
    c.rect(x0, y, w1, h, "#f7b46a").rect(x0, y + 14, w1, 14, "#f9c886").rect(x0, y + 28, w1, 24, "#fbdca6")
    c.disc(x + 226, y + 40, 13, "#fff6d4")
    level = y + 54
    wave_ = lambda q, k, s: level + k + 2.2 * math.sin(q * 0.07 + s * b * math.tau / 2)
    c.shape([(q, wave_(q, -4, 0.5)) for q in range(int(x), int(x + w) + 4, 4)] + [(x + w, y + h), (x, y + h)], "#2b8f9c", outline=None)
    if b >= 36:
        dip, lean = swim(b)
        k = dip / HOP if dip > 0 else dip / BITE
        dx, dy = x + 128 + 10 * math.sin(b * math.tau), level - 2 - (22 * k if k > 0 else 24 * k)
        dolphin(c, dx, dy, -4.6 * lean, 1.25)
    c.shape([(q, wave_(q, 5, 1)) for q in range(int(x), int(x + w) + 4, 4)] + [(x + w, y + h), (x, y + h)], "#1f7485", outline=None)
    c.shape([(q, wave_(q, 17, 1.5)) for q in range(int(x), int(x + w) + 4, 4)] + [(x + w, y + h), (x, y + h)], "#175a6e", outline=None)
    if b >= 36:
        s = v.since("splash", t)
        hud.sparks(c, x + 150, level, s, n=22, reach=44, colour="#dffbf6", seed=v.count("splash", t), gravity=120)
        hud.wave(c, x + 150, level + 2, s, reach=70, colour="#c8f6f0", life=0.5, squash=0.22)
    mask = np.zeros(c.px.shape[:2], bool)
    mask[round(y / c.k):round((y + h) / c.k), round(x0 / c.k):round((x0 + w1) / c.k)] = True
    c.px[~mask] = keep[~mask]


def bite(c, t):
    b = ck.to_beat(t)
    c.sky(look.DEEP, centre=(190, 300), radius=430, bend=0.9)
    cam = tooth_camera(b)
    xs, ys = surface(b)
    c.solids(ground(xs, ys, -60, 17, WOOD, top=CHIP, name="wood").move(0, 0, -4.4), cam)
    grain(c, cam, b, xs, ys, 4.1)
    dip, lean = swim(b)
    one = tooth(1).turn("z", lean, about=(0, 0, 0)).move(0, dip, 0)
    c.solids(join([rail, copies(notch, [((k * PER_BEAT / 2 - flown(b)) % (6 * PER_BEAT) - 3 * PER_BEAT, 0, 0) for k in range(12)]), others.move(0, (dip if dip > 0 else dip * 0.4) * (b >= 32) + (5.2 if b < 31.7 else swim(b)[0] if b < 32 else 0) * (b < 32), 0), one]), cam)
    for k in (0, 1):
        b0 = math.floor(b) - k
        if 32 <= b0 < 40 and b - b0 < 1.25:
            c.solids(shaving(b0, b), cam)
    x, y = cam.point(1.3, REST + dip - 0.6, 3)
    if b >= 32:
        g = v.glow("dive", t, 0.09)
        c.glow(x, y, 18 + 40 * g, "#b8fff4", 1.1 * g)
        hud.sparks(c, x, y, v.since("dive", t), n=14, reach=50, colour="#ffe2a0", seed=v.count("dive", t))
        c.shift(0, round(2 * g))
    elif b >= 30:                                                                    # the two heights, and what is between them
        u = min((b - 30) / 0.3, 1.0)
        y1, y2 = -6.2 + dip, -6.84 + dip
        for yy, x0, x1, colour in ((y1, 9.5, -10.5, "#ff8a50"), (y2, 1.5, -10.5, "#9ff6ee")):
            c.stroke([cam.point(x0, yy, 3.6), cam.point(x0 + (x1 - x0) * u, yy, 3.6)], colour, width=1, dash=3)
        if u == 1:
            a, z = cam.point(-10.2, y1, 3.6), cam.point(-10.2, y2, 3.6)
            c.stroke([(a[0], a[1] - 12), (a[0], a[1] - 2)], "#ffffff").stroke([(z[0], z[1] + 2), (z[0], z[1] + 12)], "#ffffff")
            c.stroke([(a[0] - 2, a[1] - 5), (a[0], a[1] - 2), (a[0] + 2, a[1] - 5)], "#ffffff").stroke([(z[0] - 2, z[1] + 5), (z[0], z[1] + 2), (z[0] + 2, z[1] + 5)], "#ffffff")
            hud.write(c, "0,6 MM", 12, z[1] + 16, "#ffffff", size="bold", outline=look.LINE)
    if b >= 35.75:
        sea(c, t, b)


def on_tooth(x: float, y: float, z: float = 3.0):
    return lambda t: tooth_camera(ck.to_beat(t)).point(x, y + swim(ck.to_beat(t))[0], z)


v.tag(28.75, 35.6, "TOPE", on_tooth(6.3, -5.0), (258, 404), colour="#e2511a", side="right")
v.tag(29.25, 35.6, "FILO", on_tooth(0.9, -6.4), (96, 432), colour="#1c8c95", side="left")
v.tag(33.5, 35.6, "VIRUTA", lambda t: (192, 322), (262, 232), colour="#b9781f", side="right")
v.sign(36, 39.75, ["COMO *UN DELFÍN*"], y=379, size="bold", sound="coin")

# ============================================================================= 4: the groove, seen from its end. Millimetres; the chain comes towards us and the section is at z = 0
v.sign(40, 47.75, ["¿POR QUÉ NO SE", "*ATASCA*?"], number=4, note="LA RANURA ES MÁS ANCHA *QUE LA ESPADA*", note_at=43)
ARRIVE = [41, 42, 43, 44, *[44.5 + i / 2 for i in range(7)]]
LEFT, RIGHT_ = ARRIVE[0::2], ARRIVE[1::2]
for name, when, pan, note in (("left", LEFT, -0.85, 0), ("right", RIGHT_, 0.85, 4)):
    v.on(name, when, "chop", gain=1.0, pan=pan)
    v.on(name, when, "pluck", step=note, octave=2, gain=0.55, pan=pan)
WIDE, DEEP_CUT = 4.35, 1.5
facing = -math.pi / 2
LEFTY = Paint(("#114a58", "#1d7480", "#36a3a8", "#7fd8d2", "#d8fff6"), shine=0.4)
teeth_front = {s: tooth(s, LEFTY if s > 0 else ORANGE).turn("y", facing).scale(1.18, 1, 1) for s in (-1, 1)}                 # its side 1 falls on the left of the screen
front_rail = join([slab([(-2.2, 3.2), (-0.8, 3.2), (-0.8, 9), (0.8, 9), (0.8, 3.2), (2.2, 3.2), (2.2, 60), (-2.2, 60)], 90, STEEL, name="rail").move(0, 0, -45)])
link_front = join([drive_link]).turn("y", facing)
tie_front = tie.turn("y", facing)


def teeth_passed(b: float) -> float:
    """How many teeth have crossed the section. It is whole on each beat of ARRIVE."""
    n = [(40, 0.0), *[(x, float(i + 1)) for i, x in enumerate(ARRIVE)], (48.0, len(ARRIVE) + 1.0)]
    return float(np.interp(b, [x for x, _ in n], [y for _, y in n]))


def groove_camera(b: float) -> Camera:
    x, y, yaw, pitch, zoom = track(b, [(40, (0, 0.5, -0.24, 0.34, 15.0)), (44, (0, -0.6, 0.0, 0.30, 16.5)), (48, (0, -0.6, 0.10, 0.34, 17.5))], over=4)
    return Camera((x, y, 0), yaw, pitch, zoom * (1 + 0.6 * (1 - smooth((b - 40) * 1.5)) ** 2), 0, lens=620, centre=(176, 326))


def groove(c, t):
    b = ck.to_beat(t)
    c.sky(look.DEEP, centre=(180, 300), radius=430, bend=0.9)
    cam, n = groove_camera(b), teeth_passed(b)
    nl, nr = sum(x <= b + 1e-6 for x in LEFT), sum(x <= b + 1e-6 for x in RIGHT_)
    sink = DEEP_CUT * (pulse_in(b, [x + 0.3 for x in LEFT], 0.25) + pulse_in(b, [x + 0.3 for x in RIGHT_], 0.25)) / 2     # the saw goes down: here, the wood comes up
    fl, fr = (-6.86 + sink - DEEP_CUT * k for k in (nl - 0.0, nr - 0.0))
    fl, fr = fl + DEEP_CUT * 0.5, fr + DEEP_CUT * 0.5
    top = 15 + sink * 0.0
    section = [(-60, top), (-60, -60), (60, -60), (60, top), (WIDE, top), (WIDE, fr), (0.0, fr), (0.0, fl), (-WIDE, fl), (-WIDE, top)]
    c.solids(slab(section, 80, WOOD, name="block").move(0, 0, -40), cam)
    inside = lambda x, y: y < top - 0.4 and not (abs(x) < WIDE + 0.2 and y > (fl if x < 0 else fr) - 0.3)
    for r in range(3, 60, 4):                                                       # rings of the trunk, rising with the wood
        run = []
        for a in np.linspace(0, math.tau, 90):
            x, y = -9 + (r + 0.7 * math.sin(3 * a + r)) * math.cos(a) * 1.25, -30 + sink * 1.0 + (r + 0.7 * math.sin(3 * a + r)) * math.sin(a)
            if inside(x, y) and abs(x) < 24:
                run.append(cam.point(x, y, 0.05))
            else:
                if len(run) > 1:
                    c.stroke(run, "#b9722f" if r % 3 else "#8f5222")
                run = []
        if len(run) > 1:
            c.stroke(run, "#b9722f")
    parts = [front_rail]
    for k in range(-4, 5):                                                          # one every 38 mm, left and right in turns; each one goes when it has crossed the section
        i = math.floor(n) + k
        z = (n - i) * PITCH * 4
        if z < 5.5:
            parts.append(teeth_front[1 if i % 2 else -1].move(0, 0, z - 1.0))
        for q, m in ((1, link_front), (2, tie_front), (3, link_front)):
            if z + q * PITCH < -4.5:
                parts.append(m.move(0, 0, z + q * PITCH))
    c.solids(join(parts), cam)
    for name, s in (("left", -1), ("right", 1)):
        if b < 41:
            continue
        since, g = v.since(name, t), v.glow(name, t, 0.09)
        px, py = cam.point(s * WIDE, -6.6, 0.5)
        c.glow(px, py, 22 + 40 * g, "#b8fff4", 1.1 * g)
        hud.sparks(c, px, py, since, n=16, reach=60, colour="#ffe2a0", seed=v.count(name, t) * 2 + (s > 0))
        if since < 0.75:                                                             # its chip
            a = np.linspace(0, 5.0, 24)
            r = 0.8 + 0.25 * a
            m = ribbon(np.stack([r * np.sin(a), -r * np.cos(a)], 1), 4.0, 0.55, CHIP, edge=WOOD).turn("y", s * (0.6 + 4 * since)).turn("z", -s * 8 * since)
            c.solids(m.move(s * (3.2 + 27 * since), -5.0 + 42 * since - 70 * since**2, 5 + 16 * since), cam)
    if b >= 41:
        c.shift(round(-2 * v.glow("left", t, 0.05) + 2 * v.glow("right", t, 0.05)), 0)


at_groove = lambda x, y: (lambda t: groove_camera(ck.to_beat(t)).point(x, y, 0.3))
v.tag(41.25, 47.6, "IZQUIERDO", at_groove(-3.0, -6.0), (92, 452), colour="#1c8c95", side="left")
v.tag(42.25, 47.6, "DERECHO", at_groove(3.0, -6.0), (232, 452), colour="#e2511a", side="right")
v.tag(43.75, 47.6, "AIRE", at_groove(3.3, 8.5), (266, 226), colour="#b9781f", side="right")


# ============================================================================= the frame
@v.draw
def picture(c, t):
    b = ck.to_beat(t)
    (motor if 12 <= b < 20 else clutch if 20 <= b < 28 else bite if 28 <= b < 40 else groove if 40 <= b < 48 else whole)(c, t)
    since = v.since("part", t)
    if b >= 12 and since < 0.12:
        c.flash(0.75 * (1 - since / 0.12), "#fff4dc")
    for beat in (48, 56):
        s = t - ck.at(beat)
        if 0 <= s < 0.16:
            c.flash(0.6 * (1 - s / 0.16), "#fff4dc")


@v.blur
def moments(t):
    b = ck.to_beat(t)
    return 5 if b < 10.5 or b >= 53 else 3 if b >= 51 else 1


def slower(b: float, t: float) -> tuple[str, float]:
    """What the badge says, and since when."""
    for a, z, k in ((20, 28, 30), (28, 40, 800), (40, 44, 448), (44, 48, 224)):
        if a <= b < z:
            return f"{k}× MÁS LENTO", t - ck.at(a)
    if 8 <= b < 11.5:
        return "FRENANDO...", t - ck.at(8)
    i = max(k for k, (x, _) in enumerate(spin.steps) if ck.at(x) <= t + 1e-9)
    k = spin.steps[i][1]
    return ("VELOCIDAD REAL" if k == 1 else f"{k:g}× MÁS LENTO"), (t - ck.at(48) if 48 <= b < 50 else t - ck.at(spin.steps[i][0]) if i else 9)


@v.over
def machine(c, t):
    b = ck.to_beat(t)
    text, since = slower(b, t)
    real = text == "VELOCIDAD REAL"
    hud.badge(c, text, 10, 60, since, TH, fill=TH.accent if real else "", colour=TH.light if real else "", w=100)
    if not 20 <= b < 28:
        k = {28: 800, 40: 448, 44: 224}[max(x for x in (28, 40, 44) if x <= b)] if 28 <= b < 48 else 13000 / spin.shown_rpm(t)
        hud.levels(c, 11 - math.log2(max(k, 1)), 11, 122, 60, TH, since)
    if 28 <= b < 48:
        n = max(0, math.floor(b + 1e-6) - 31) if b < 40 else round(teeth_passed(b) // 1)
        hud.counter(c, n, 318, 60, TH, name="MORDIDAS" if b < 40 else "DIENTES", digits=2)
    elif 20 <= b < 28:
        hud.counter(c, round(revs(b) / 50) * 50, 318, 60, TH, name="RPM", digits=5)
    else:
        hud.counter(c, 13000, 318, 60, TH, name="RPM", digits=5)


v.motor(spin, gain=lambda t: 0.0 if 12 <= ck.to_beat(t) < 48 else 1.1 if ck.to_beat(t) < 56 else 0.55 if ck.to_beat(t) < 60 else 1.1, rasp=0.7)

pulse = v
