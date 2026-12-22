"""¿Cómo lee un disco duro? 16 bars at 112.5 bpm: a disc of 7,200 rpm seen 64 times slower makes exactly one turn per beat."""

import math

from vectorframes.pulse import (
    Camera,
    Clock,
    Paint,
    Pulse,
    Song,
    Spin,
    Theme,
    box,
    brushed,
    circle,
    cylinder,
    hud,
    join,
    ring,
    rounded,
    sector,
    slab,
    smooth,
    track,
)

RPM = 7200
ck = Clock(112.5, 16)
REAL, SLOW, SLOWEST = 1, 64, 512
spin = Spin(ck, RPM, [(0, REAL), (8, SLOW), (36, SLOWEST), (48, 64), (50, 32), (51, 16), (52, 8), (53, 4), (54, 2), (55, REAL)], glide=[0, 3, 1, 0, 0, 0, 0, 0, 0, 0])
theme = Theme(paper="#fdf1dc", ink="#1b1238", accent="#e8433f", second="#2b7fc4", frame="#c98a2d", frame_light="#ffd166", dark="#150d2c", light="#fdf1dc",
              lcd="#8ff0c0", lcd_ink="#0f4a3a", stripes=("#2fb7a8", "#fdf1dc"))
song = Song(ck, "engine", [(0, "kick snare hat bass arp"), (2, "pad"), (3, "kick bass"), (5, "kick bass hat arp"), (7, "bass pad shaker"), (8, "kick bass shaker pad"),
                           (9, "bass pad"), (11.5, "pad"), (12, "kick bass hat arp"), (14, "all")], root=60, stops=[(47.5, 0.5)])
v = Pulse(ck, song, theme=theme, handle="", line="#150d2c")

# ----------------------------------------------------------------------------- surfaces
STEEL = Paint(("#2a2850", "#565a8c", "#8f97c4", "#c9d0ee", "#ffffff"), shine=1)
MIRROR = Paint(("#3a3a6e", "#6068a2", "#8e98cc", "#bcc6ee", "#f4f7ff"), shine=0.9)
CASE = Paint(("#10203c", "#17395a", "#1f5a78", "#2f8296", "#6cc3c0"), shine=0.15)
FLOOR = Paint(("#0d1a33", "#13294a", "#1a3c5f", "#245270"))
GOLD = Paint(("#6e3410", "#b06a18", "#e29a2a", "#ffc02e", "#ffd35c"), shine=0.3)
COPPER = Paint(("#6b2413", "#a8441c", "#dc6f2e", "#f98a42", "#ffb070"), shine=0.3)
RED = Paint(("#6b1030", "#b1233f", "#e8433f", "#ff6a55", "#ff8f78"))
BLUE = Paint(("#1a2a6e", "#2450a8", "#2b7fc4", "#58b2ec", "#b8e6ff"))
INK = Paint(("#17132e", "#28224a", "#3d3668", "#5a5290"))
DIM = (Paint(("#0f1f45", "#152c5c", "#1c3a72")), Paint(("#1c1a4a", "#2a2460", "#382f76")))
WATER = Paint(("#1b1c48", "#2a2c66", "#3d4286", "#5a62ae"))
STREAK = (Paint(("#7a84cc", "#a9b4ee"), flat=1), Paint(("#4c55a0", "#6a74c0"), flat=1), Paint(("#2f9ec4", "#58d8ff"), flat=1))
HAIR = Paint(("#2a1212", "#4d221a", "#7a3b22", "#a65c30", "#d0894a"), shine=0.2)
GLASS = Paint(("#5a86b8", "#a6d4f0", "#e8faff"), ghost=0.93)
SKY = ("#0b0a22", "#110f30", "#191540", "#231b52")

# ----------------------------------------------------------------------------- the drive: x right, y up, z towards the viewer (cm)
AXIS, PIVOT, REACH = (0.0, 2.35), (2.6, -3.9), 5.9
BACK = math.atan2(AXIS[1] - PIVOT[1], AXIS[0] - PIVOT[0])                      # direction from the pivot to the centre of the disc
GAP = math.dist(AXIS, PIVOT)


def arm_angle(radius: float) -> float:
    """Angle of the arm that leaves the head at this distance from the centre of the disc."""
    return BACK + math.acos((GAP**2 + REACH**2 - radius**2) / (2 * GAP * REACH))


case = join([
    slab(rounded(10.2, 14.8, 0.9), 0.4, FLOOR, name="floor").move(0, 0, -0.9),
    ring(rounded(10.2, 14.8, 0.9, 9), rounded(9.95, 14.2, 0.8, 9), 1.9, CASE, name="rim").move(0, 0, 0.05),
    *[cylinder(0.26, 0.3, STEEL, seg=12, name=f"screw{x}{y}").move(x, y, 1.0) for x in (-4.6, 4.6) for y in (-6.9, 6.9)],
    box(3.6, 2.3, 0.25, CASE, name="board").move(-2.8, -5.5, -0.55),
    *[box(0.6, 0.6, 0.2, INK, name=f"chip{i}").move(-4.0 + i * 1.15, -5.3, -0.35) for i in range(3)],
])
disc = brushed(cylinder(4.75, 0.14, MIRROR, bevel=0.03, seg=96, inner=1.2, name="disc"), 0.9)
hub = join([cylinder(1.3, 0.34, STEEL, bevel=0.08, seg=40, name="hub").move(0, 0, 0.12),
            *[cylinder(0.17, 0.12, INK, seg=10, name=f"s{i}").move(0.85, 0, 0.32).turn("z", i * math.tau / 6) for i in range(6)]])
mark = join([slab(sector(4.55, 1.55, -0.055, 0.055, 6), 0.03, Paint(("#e8433f", "#ff5a4a"), flat=1), name="mark")]).move(0, 0, 0.09)
arm = join([
    slab([(-0.5, -0.75), (0.7, -0.8), (4.8, -0.16), (4.8, 0.16), (0.7, 0.8), (-0.5, 0.75)], 0.16, GOLD, name="arm"),
    cylinder(0.75, 0.5, STEEL, bevel=0.1, seg=28, name="pivot"), cylinder(0.3, 0.6, INK, seg=16, name="pivot2"),
    slab([(4.6, -0.12), (5.75, -0.1), (5.75, 0.1), (4.6, 0.12)], 0.05, STEEL, name="spring"),
    box(0.44, 0.34, 0.16, INK, name="head").move(5.85, 0, -0.06),
]).move(0, 0, 0.26)
wound = join([ring(sector(2.3, 0.8, math.pi - 0.52, math.pi + 0.52, 10), sector(1.85, 1.25, math.pi - 0.3, math.pi + 0.3, 10), 0.24, COPPER, name="coil")]).move(0, 0, 0.26)
magnets = join([slab(sector(2.5, 0.95, BACK + math.pi - 0.3, BACK + math.pi + 0.48, 16), 0.3, RED, name="mr"),
                slab(sector(2.5, 0.95, BACK + math.pi + 0.48, BACK + math.pi + 1.2, 16), 0.3, BLUE, name="mb")]).move(PIVOT[0], PIVOT[1], -0.35)
lid = slab(rounded(10.2, 14.8, 0.9), 0.2, GLASS, round_=0.08, name="lid")

# ----------------------------------------------------------------------------- where the head goes: every jump lands on a beat and is heard
HOOK = [(0, 4.3), (1, 2.0), (1.5, 3.4), (2, 2.4), (3, 4.4), (3.5, 1.9), (4, 3.6), (5, 2.2), (5.5, 4.1), (6, 2.8), (7, 4.4)]
PUSHED = [(21, 4.2), (22, 2.1), (23, 4.4), (24, 1.9), (24.5, 3.0), (25, 4.4), (26, 2.0), (26.5, 3.2), (27, 4.3)]
FAST = [(49, 2.2), (50, 4.2), (51, 2.6), (52, 4.4), (53, 2.0), (54, 3.9), (55, 2.4)]
END = [(b + 56, r) for b, r in HOOK]
SEEKS = [*HOOK, (12, 3.4), *PUSHED, *FAST, *END]


def radius(t: float) -> float:
    b = ck.to_beat(t)
    keys = [(0, HOOK[-1][1]), *SEEKS, (64, HOOK[0][1])]
    return HOOK[0][1] if b < 0.001 else track(b, keys, over=0.22)


v.on("seek", [b for b, _ in HOOK], "clack", gain=0.9, pan=0.2)
v.on("seek", [b for b, _ in END], "clack", gain=0.9, pan=0.2)
v.on("push", [b for b, _ in PUSHED], "zap", gain=0.8, pan=0.3)
v.on("push", [b for b, _ in PUSHED], "clack", gain=0.8, pan=0.2)
v.on("seek", [b for b, _ in FAST], "clack", gain=0.6, pan=0.2)
v.on("ride", 8, "servo", length=1.6, step=0, gain=0.7)
v.on("turn", [t for t in spin.hits() if ck.at(11) - 0.01 <= t < ck.at(28) - 0.01], "thump", seconds=True, gain=0.9)
v.on("turn", [t for t in spin.hits() if ck.at(48) - 0.01 <= t < ck.at(53) - 0.01], "thump", seconds=True, gain=0.7)
v.motor(spin, gain=1.0)

# ----------------------------------------------------------------------------- parts
v.sign(63, 64 + 7.75, ["¿CÓMO LEE UN", "*DISCO DURO*?"], note="7.200 VUELTAS *POR MINUTO*", note_at=2)      # through the loop: the question is back before the video begins again
v.on("start", 0, "boom", gain=0.5)
v.sign(8, 11.75, ["DEMASIADO", "*RÁPIDO*"], sound="wrong")
v.sign(12, 19.75, ["¿QUÉ *GIRA*?"], number=1, note="CADA GOLPE ES *UNA VUELTA*", note_at=15)
v.sign(20, 27.75, ["¿QUÉ LO *MUEVE*?"], number=2, note="LA CORRIENTE EMPUJA *EL BRAZO*", note_at=23)
v.sign(28, 35.75, ["VUELA: *NO TOCA*"], number=3, note="PASA A *NANÓMETROS* DEL DISCO", note_at=29)
v.sign(36, 47.5, ["¿Y LOS *DATOS*?"], number=4, note="CAMBIA = *1*   IGUAL = *0*", note_at=37)
v.sign(48, 55.75, ["TODO *JUNTO*"], sound="boom")
v.sign(56, 59.25, ["*120 VUELTAS*", "POR SEGUNDO"], sound="boom")
v.sign(59.5, 62.75, ["TUS JUEGOS", "VIVÍAN *AQUÍ*"])
v.on("part", [12, 20, 28, 36], "whoosh", length=0.5, gain=0.8)
v.on("part", [12, 20, 28, 36], "clank", step=0, octave=3, gain=0.35)
v.on("ladder", [50, 51, 52, 53, 54, 55], "blip", climb=True, gain=1.0)
v.on("rise", 48, "swell", length=0.27, gain=0.5)
v.on("rise", 55.99, "swell", length=3.4, gain=0.9)
for beat in (50, 51, 52, 53, 54, 55):
    v.shout(beat, "×2", (268, 300))
v.on("lap", [16, 17, 18, 19], "coin", climb=True, octave=1, gain=0.55)            # the viewer counts the turns before being told what they are
for i in range(4):
    v.shout(16 + i, str(i + 1), (300, 262), size="huge", life=0.5)


# ----------------------------------------------------------------------------- cameras
def camera(t: float) -> Camera:
    b = ck.to_beat(t)
    #      beat  target             yaw    pitch  zoom  roll
    keys = [(0, (0.0, 0.0, 0.0, 0.40, -0.60, 24.0, 0.16)), (8, (0.0, 0.0, 0.0, 0.32, -0.60, 25.5, 0.10)), (12, (0.0, 2.0, 0.0, 0.44, -0.84, 33.0, 0.0)),
            (19, (0.0, 2.0, 0.0, 0.26, -0.78, 34.5, 0.0)), (20, (1.7, -2.6, 0.0, 0.10, -0.55, 41.0, 0.0)), (27.9, (1.5, -2.2, 0.0, -0.18, -0.55, 38.0, 0.0)),
            (48, (0.0, 0.0, 0.0, -0.50, -0.70, 23.0, -0.14)), (56, (0.0, 0.0, 0.0, 0.40, -0.60, 24.0, 0.16)), (64, (0.0, 0.0, 0.0, 0.40, -0.60, 24.0, 0.16))]
    over = 8 if b < 8 else 3 if b < 12 else 7 if b < 19 else 0.9 if b < 20 else 8 if b < 28 else 1.0 if b < 48 else 7
    x, y, z, yaw, pitch, zoom, roll = track(b, keys, over=over)
    zoom *= 1 + 0.02 * v.glow("signs", t, 0.09) * (b >= 1)
    return Camera((x, y, z), yaw, pitch, zoom, roll, lens=900, centre=(180, 345))


def drive(t: float, *, glass: float = 0.0):
    a = arm_angle(radius(t))
    turn = -spin.angle(t)
    parts = [case, disc.move(*AXIS, 0), join([hub, mark]).turn("z", turn).move(*AXIS, 0), magnets, join([arm, wound]).turn("z", a).move(*PIVOT, 0)]
    if glass:
        parts.append(lid.move(0, 0, 1.2 + 8 * (1 - glass)))
    return join(parts)


def head_at(t: float) -> tuple[float, float]:
    a = arm_angle(radius(t))
    return camera(t).point(PIVOT[0] + 5.85 * math.cos(a), PIVOT[1] + 5.85 * math.sin(a), 0.3)


def whole(c, t):
    b, cam = ck.to_beat(t), camera(t)
    c.sky(SKY, centre=(180, 345), radius=430, bend=0.9)
    for i in range(3):                                                         # the beat travels through the background too
        r = ((b + i * 1.33) % 4) / 4
        c.circle(180, 345, 120 + 260 * r, "#33286e", alpha=(1 - r) * 0.8)
    c.solids(drive(t), cam)
    x, y = head_at(t)
    if b < 12 or b >= 48:
        g = v.glow("seek", t, 0.09)
        c.glow(x, y, 16 + 26 * g, "#ffe08a", 0.9 * g)
        hud.wave(c, x, y, v.since("seek", t), reach=34, colour="#ffe9a8", life=0.3)
        hud.sparks(c, x, y, v.since("seek", t), n=8, reach=30, seed=v.count("seek", t))
    if 12 <= b < 28 or 48 <= b < 53:                                           # one hit per turn, where the mark passes
        g = v.glow("turn", t, 0.1)
        mx, my = cam.point(AXIS[0] + 4.7, AXIS[1], 0.1)
        c.glow(mx, my, 14 + 34 * g, "#ff8a70", g)
        hud.wave(c, *cam.point(*AXIS, 0.1), v.since("turn", t), reach=150, colour="#ffb09a", life=0.45, squash=0.75)
    if 20 <= b < 28:
        g = v.glow("push", t, 0.12)
        px, py = cam.point(PIVOT[0] - 1.9 * math.cos(arm_angle(radius(t))), PIVOT[1] - 1.9 * math.sin(arm_angle(radius(t))), 0.4)
        c.glow(px, py, 20 + 44 * g, "#8fe8ff", 1.1 * g)
        hud.sparks(c, px, py, v.since("push", t), n=14, reach=52, colour="#b8f4ff", seed=v.count("push", t))


# ----------------------------------------------------------------------------- 3: the flight of the head
v.on("land", 32, "boom", gain=0.9)
v.on("land", 32, "whoosh", length=0.6, gain=0.9)
v.on("air", ck.every(0.5, 28, 32), "tick", step=[0, 4, 7, 4], octave=3, gain=0.35)
v.on("float", ck.every(1, 28, 36), "pluck", step=[0, 4, 7, 9], octave=2, gain=0.35)


HAIR_X = 1.9


def flight(c, t):
    b = ck.to_beat(t)
    c.sky(("#0d0c2a", "#15123a", "#1f1a50", "#2c2468"))
    cam = Camera((0, 0, 0), track(b, [(28, 0.75), (32, 0.42), (36, 0.3)], over=4), 0.13, 58 + 34 * (1 - smooth((b - 28) * 1.6)), 0, lens=640, centre=(165, 318))
    fly = 0.05 * math.sin(b * math.pi) + 0.16 * v.glow("float", t, 0.12)
    streaks = []
    for i in range(34):                                                        # marks of the disc that passes below
        z, long = -7 + (i * 7 % 34) * 0.33, 0.6 + (i * 5 % 7) * 0.5
        streaks.append(box(long, 0.02, 0.06, STREAK[i % 3], name=f"k{i}").move((i * 2.77 - t * 15) % 24 - 12, -0.99, z))
    floor = join([box(60, 6.0, 17, WATER, name="floor").move(0, -4.0, -2.5), *streaks])
    slider = join([box(2.8, 0.8, 2.0, INK, round_=0.1, name="slider"), box(3.2, 0.14, 0.9, GOLD, name="flex").move(1.1, 0.55, 0), box(5.2, 0.14, 0.6, STEEL, name="flex2").turn("z", 0.22).move(4.4, 1.05, 0),
                   box(0.3, 0.62, 0.6, RED, name="eye").move(-1.5, -0.06, 0)]).move(0, -0.05 + fly, 0)
    hair_in = smooth((b - 31.4) / 0.6) * (1 - smooth((b - 35.55) / 0.6))
    things = [slider]
    if hair_in > 0:
        hair = cylinder(3.6, 14, HAIR, seg=60, name="hair")
        scales = join([ring(circle(3.72, 60), circle(3.5, 60), 1.2, HAIR, name=f"h{i}").move(0, 0, i * 2.6 - 5.6) for i in range(5)])
        things.append(join([hair, scales]).turn("y", 0.35).move(HAIR_X + 16 * (1 - hair_in), 2.75, -9))
    c.solids(floor, cam)
    keep = c.px.copy()                                                         # the disc is a mirror: what is above, seen below
    c.solids(join([m.scale(1, -1, 1).move(0, -2, 0) for m in things]), cam, outline=False)
    c.px = keep * 0.62 + c.px * 0.38
    c.solids(box(60, 6.0, 0.1, WATER, name="front").move(0, -4.0, 6.0), cam)
    g = v.glow("float", t, 0.14)
    for i in range(9):                                                         # the air that holds it
        s = (t * 2.2 + i / 9) % 1
        x0, y0 = cam.point(3.0 - 6.6 * s, -0.62 - 0.12 * (i % 3), 0.9)
        c.stroke([(x0, y0), (x0 + 16, y0)], "#8ff0ff", alpha=math.sin(math.pi * s))
    x, y = cam.point(0, -0.75, 1)
    c.glow(x - 30, y, 34 + 14 * g, "#58d8ff", 0.35 + 0.4 * g).glow(x + 30, y, 34 + 14 * g, "#58d8ff", 0.35 + 0.4 * g)
    c.solids(join(things), cam)
    x, y = cam.point(-1.8, -0.4, 1)
    c.glow(x, y, 10 + 20 * g, "#ff9a86", 0.8 * g)
    c.shift(*v.shake("land", t, 5))


v.tag(29.5, 35.5, "CABEZAL", lambda t: (120, 318), (100, 262))
v.tag(30.5, 35.5, "AIRE", lambda t: (190, 364), (222, 420), colour="#2b7fc4")
v.tag(32, 35.6, "UN PELO: MILES DE VECES MÁS", (262, 212), (232, 172), colour="#7a3b22", side="left", sound="blip")

# ----------------------------------------------------------------------------- 4: the data. "HOLA" in ASCII, one bit each sixteenth
WORD = "HOLA"
BITS = [int(x) for ch in WORD for x in f"{ord(ch):08b}"]
START = 38.0
CELL = 1.25
ones = [START + (i + 1) / 4 for i, x in enumerate(BITS) if x]
zeros = [START + (i + 1) / 4 for i, x in enumerate(BITS) if not x]
v.on("one", ones, "pluck", step=[0, 4, 7, 9, 7, 4], octave=3, gain=1.0)
v.on("one", ones, "tick", gain=0.9)
v.on("zero", zeros, "tick", hz=1200, gain=0.45)
v.on("byte", [START + 2 * (i + 1) for i in range(4)], "coin", climb=True, octave=2, gain=0.9)
v.on("hello", [46.5, 47], "bell", step=[4, 7], octave=3, gain=0.9)


def polarity(k: int) -> int:
    """Direction of cell k: it changes before a 1 and stays before a 0."""
    return sum(BITS[:max(0, min(k, len(BITS)))]) % 2


def bits(c, t):
    b = ck.to_beat(t)
    c.sky(("#0b1230", "#101c42", "#162a58", "#1c3a6c"))
    read = (b - START) * 4
    enter = smooth((b - 36) / 0.8)
    cam = Camera((0, 0, 0), -0.32, 0.42, 43 + 16 * (1 - enter), 0.0, lens=700, centre=(180, 316))
    cells = []
    for k in range(int(read) - 6, int(read) + 7):
        # cell k passes under the eye between sixteenths k and k+1; its edge arrives exactly on the beat of bit k
        x = (k - read + 0.5) * CELL
        p = polarity(k)
        near = max(0.0, 1 - abs(k + 0.5 - read))
        cells.append(box(CELL * 0.94, 0.6 + 0.12 * near, 1.9, RED if p else BLUE, name=f"cell{k}").move(x, -0.6, 0))
        d = 1 if p else -1
        cells.append(slab([(-0.34 * d, -0.1), (0.05 * d, -0.1), (0.05 * d, -0.3), (0.4 * d, 0), (0.05 * d, 0.3), (0.05 * d, 0.1), (-0.34 * d, 0.1)], 0.06,
                          Paint(("#ffffff", "#fdf1dc", "#ffffff"), flat=1), name=f"a{k}").turn("x", -math.pi / 2).move(x, -0.23 + 0.06 * near, 0))
    for row in range(1, 6):                                                    # the neighbour tracks, asleep
        for k in range(int(read) - 9, int(read) + 10):
            cells.append(box(CELL * 0.94, 0.4, 1.9, DIM[(k * 7 + row * 5 + (k * k) % 3) % 2], name=f"d{row}.{k}").move((k - read + 0.5 + row * 0.31) * CELL, -0.95, -0.9 - row * 2.2))
            if row < 3:
                cells.append(box(CELL * 0.94, 0.4, 1.9, DIM[(k * 5 + row * 3 + (k * k) % 3) % 2], name=f"e{row}.{k}").move((k - read + 0.5 - row * 0.31) * CELL, -0.95, 0.9 + row * 2.2))
    bed = join([box(CELL * 14, 0.4, 0.9, STEEL, name=f"b{z}").move(0, -0.75, z) for z in (-1.7, 1.7)])
    g1, g0 = (v.glow("one", t, 0.09), v.glow("zero", t, 0.06)) if b >= START + 0.2 else (0.0, 0.0)
    lift = 0.10 * g1
    head = join([box(1.5, 1.0, 1.5, INK, round_=0.12, name="hd"), box(0.16, 0.5, 1.0, GOLD, name="eye").move(0, -0.66, 0),
                 box(0.8, 0.2, 4.6, GOLD, name="fl").move(0, 0.62, -1.9)]).move(0, 1.28 + lift, 0)
    c.solids(join([*cells, bed, head]), cam)
    x, y = cam.point(0, 0.15, 0.6)
    c.glow(x, y, 22 + 34 * g1, "#ffe08a", 1.15 * g1).glow(x, y, 10, "#9fd0ff", 0.6 * g0)
    if b >= START + 0.2:
        hud.wave(c, x, y, v.since("one", t), reach=46, colour="#ffe9a8", life=0.3)
        hud.sparks(c, x, y, v.since("one", t), n=9, reach=34, seed=v.count("one", t))
    done = max(0, min(len(BITS), math.floor(read + 1e-6)))                       # bits already read
    if b >= 37:
        byte = min(3, max(0, done - 1) // 8 if done else 0)
        for i in range(8):                                                     # the byte that is being written
            k = byte * 8 + i
            x0, on = 100 + i * 20, k < done
            fresh = v.since("one" if BITS[k] else "zero", t) if on and k == done - 1 else 9
            up = 4 * math.exp(-fresh / 0.05)
            c.rect(x0 - 1, 403 - up, 18, 20, theme.dark).rect(x0, 404 - up, 16, 18, ("#ffd166" if BITS[k] else "#4f8fd0") if on else "#24406e")
            if on:
                hud.write(c, str(BITS[k]), x0 + 8, 409 - up, theme.ink if BITS[k] else theme.light, size="bold", align="center")
        for i, ch in enumerate(WORD):                                          # and the word that appears
            x0, on = 110 + i * 38, done >= (i + 1) * 8
            s = t - ck.at(START + 2 * (i + 1))
            jump = 6 * math.exp(-max(s, 0) / 0.06) if on else 0
            if b >= 46.5:
                jump += 7 * max(0.0, math.sin((b - 46.5) * math.tau - i * 0.6)) * (b < 47.5)
            c.rect(x0 - 1, 435 - jump, 34, 38, theme.dark).rect(x0, 436 - jump, 32, 36, theme.paper if on else "#1c3464")
            if on:
                hud.write(c, ch, x0 + 17, 440 - jump, "#ffffff" if s < 0.05 else theme.accent, size="huge", align="center")
                hud.wave(c, x0 + 16, 454, s, reach=40, colour="#ffd166", life=0.35)
            else:
                hud.write(c, "?", x0 + 17, 447, "#4f8fd0", size="big", align="center")


# ----------------------------------------------------------------------------- names of the parts
v.tag(13, 19.5, "DISCO", lambda t: camera(t).point(-2.6, 3.6, 0.1), lambda t: (98, 232))
v.tag(14, 19.5, "MOTOR", lambda t: camera(t).point(*AXIS, 0.4), (210, 440), colour="#2b7fc4")
v.tag(21, 27.5, "BRAZO", lambda t: camera(t).point(PIVOT[0] + 2.6 * math.cos(arm_angle(radius(t))), PIVOT[1] + 2.6 * math.sin(arm_angle(radius(t))), 0.4), (90, 232), colour="#c98a2d")
v.tag(22, 27.5, "BOBINA", lambda t: camera(t).point(PIVOT[0] - 1.8 * math.cos(arm_angle(radius(t))), PIVOT[1] - 1.8 * math.sin(arm_angle(radius(t))), 0.4), (120, 452), colour="#dc6f2e")
v.tag(24, 27.5, "IMANES", lambda t: camera(t).point(PIVOT[0] + 2.2 * math.cos(BACK + math.pi + 1.3), PIVOT[1] + 2.2 * math.sin(BACK + math.pi + 1.3), -0.2), (228, 232), side="right")
v.tag(36.5, 47.4, "UN IMÁN DIMINUTO", (118, 338), (104, 380), colour="#2b7fc4")


@v.draw
def picture(c, t):
    b = ck.to_beat(t)
    if 28 <= b < 36:
        flight(c, t)
    elif 36 <= b < 48:
        bits(c, t)
    else:
        whole(c, t)
    since = v.since("part", t)
    if b >= 12 and since < 0.12:
        c.flash(0.75 * (1 - since / 0.12), "#fdf1dc")
    for beat in (48, 56):
        s = t - ck.at(beat)
        if 0 <= s < 0.16:
            c.flash(0.7 * (1 - s / 0.16))


@v.blur
def moments(t):
    b = ck.to_beat(t)
    return 5 if (b < 11 or b >= 52) else 3 if b >= 51 else 1


@v.over
def machine(c, t):
    """How much slower we are seeing it, in which step of the climb, and the speed of the disc."""
    div, i = spin.divider(t), max(k for k, (b, _) in enumerate(spin.steps) if ck.at(b) <= t + 1e-9)
    since = t - ck.at(spin.steps[i][0])
    gliding = 8 <= ck.to_beat(t) < 11
    text = "FRENANDO..." if gliding else "VELOCIDAD REAL" if div == 1 else f"{div:g}× MÁS LENTO"
    hud.badge(c, text, 10, 60, since if i else 9, theme, fill=theme.accent if div == 1 and not gliding else "", colour=theme.light if div == 1 and not gliding else "", w=100)
    rpm = spin.shown_rpm(t)
    hud.levels(c, 10 - math.log2(RPM / rpm), 10, 128, 60, theme, since)
    hud.counter(c, rpm, 306, 60, theme, name="RPM")


pulse = v
