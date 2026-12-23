"""The machines and the X-rays of pixelbeat, at work: a train of gears, a chain, an engine that opens, a motor that comes apart and a drill seen through.
python examples/machines.py [out.mp4]     24 seconds; to copy from, part by part. What each piece does: .claude/skills/vf-pulse/references/machines.md"""

import math
import sys
from pathlib import Path

from vectorframes.project import project_look
from vectorframes.pulse import Camera, Clock, Paint, Pulse, Song, Spin, box, cylinder, hud, join, lathe, slab, smooth_path, track
from vectorframes.pulse.machines import Chain, ElectricMotor, Engine, GearTrain, Planetary, battery, bearing
from vectorframes.pulse.xray import Layer, Layers, sweep

look = project_look(Path(__file__).parents[1] / "styles" / "pixelbeat")
M = look.MATERIALS
ck = Clock(120, 12)
song = Song(ck, "engine", [(0, "kick hat bass arp"), (2, "kick snare hat bass"), (4, "kick bass shaker pad"), (6, "kick snare hat bass arp"), (8, "bass pad shaker arp"), (10, "all")], root=60)
v = Pulse(ck, song, theme=look.THEME, line=look.LINE)

v.sign(47, 48 + 7.5, ["¿QUÉ HAY", "*DENTRO*?"], note="CADA DIENTE, *UN GOLPE*", note_at=1)
v.sign(8, 15.5, ["LA *CADENA*"], number=1, note="UN ESLABÓN *POR DIENTE*", note_at=10)
v.sign(16, 23.5, ["EL *MOTOR*"], number=2, note="UNA EXPLOSIÓN *POR GOLPE*", note_at=20)
v.sign(24, 32.5, ["SIN *GASOLINA*"], number=3)
v.sign(33, 46.5, ["¿Y UN *TALADRO*?"], number=4)
v.on("part", [8, 16, 24, 33], "whoosh", length=0.4, gain=0.7)

# 0..8 gears. 12 teeth and a turn every 3 beats: a tooth on each sixteenth, seen and heard
train = GearTrain([12, 24, (24, 12), 24], angles=[62, 128, 40], module=0.62, mark=True)
gears = Spin(ck, 40, [(0, 1)])
v.on("tooth", [t for t in gears.hits(train.teeth_per_turn) if t < ck.at(8) - 0.01], "tick", seconds=True, step=[0, 4, 7, 4], octave=3, gain=0.5)
v.on("turn", [0, 3, 6], "thump")


def part_gears(c, t):
    cam = Camera((2.0, 10.4, -1), 0.30 - 0.03 * (b if (b := ck.to_beat(t)) < 40 else b - ck.beats), -0.12, 13.6, lens=700, centre=(180, 318))
    c.solids(train.mesh(gears.turns(t)), cam)
    x, y = cam.point(*train.contact(0), 0.5)
    c.glow(x, y, 10 + 16 * v.glow("tooth", t, 0.05), "#ffe08a", 0.8 * v.glow("tooth", t, 0.05))
    hud.sparks(c, x, y, v.since("turn", t), n=12, reach=44, seed=v.count("turn", t))


# 8..16 a chain with its tensioner
bike = Chain([(0, 0, 12), (1.2, 11.5, 24), (-2.05, 6.0, 9, -1)], pitch=0.95, depth=0.75)
pedal = Spin(ck, 40, [(0, 1)])
v.on("link", [t for t in pedal.hits(bike.teeth_per_turn / 2) if ck.at(8) - 0.01 < t < ck.at(16) - 0.01], "clack", seconds=True, gain=0.45)


def part_chain(c, t):
    cam = Camera((0.4, 5.6, 0), 0.5 - 0.05 * (ck.to_beat(t) - 8), 0.08, 20.5, lens=700, centre=(184, 326))
    c.solids(bike.mesh(pedal.turns(t)), cam)


# 16..24 four cylinders. Two explosions in each turn of the crankshaft and a turn every two beats: one per beat. The block opens in three hits
engine = Engine(4)
crank = Spin(ck, 60, [(0, 1)])
side = lambda t: Camera((0, 5.2, 0), 1.02 + 0.03 * (ck.to_beat(t) - 16), 0.16, 13.4, lens=800, centre=(180, 322))
v.on("fire", engine.fires(crank, 16, 24), "bang", seconds=True, gain=0.8)
fixed = engine.parts(0)
opened = Layers(v, [Layer("CULATA", fixed["head"], cut="x>0"), Layer("BLOQUE", fixed["block"], cut="x>0"), Layer("CÁRTER", fixed["case"], cut="x>0")], beats=[17, 18, 19], name="open")
v.tag(20, 23.5, "PISTÓN", lambda t: side(t).point(2, engine.height(0, crank.turns(t)), engine.z[0]), (52, 432))
v.tag(21, 23.5, "CIGÜEÑAL", lambda t: side(t).point(1, 0, engine.z[3] - 2), (250, 470), side="right")


def part_engine(c, t):
    turns, cam = crank.turns(t), side(t)
    inside = engine.parts(turns)
    c.solids(join([opened.mesh(t), *[m for k, m in inside.items() if k not in ("head", "block", "case")]]), cam)
    opened.light(c, t)
    if ck.to_beat(t) >= 18:
        i = min(range(4), key=lambda k: engine._angle(k, turns))
        c.glow(*cam.point(*engine.spark(i)), 40, "#ffb050", 0.9 * v.glow("fire", t, 0.1))


# 24..33 an electric motor that comes apart: each layer on its beat, while it runs
motor = ElectricMotor(6)
volts = Spin(ck, 20, [(0, 1)])
view = lambda t: Camera((0, 0, 1.5), 0.55, -0.32, track(ck.to_beat(t), [(25, 25.0), (31, 27.0)], over=6), lens=760, centre=(196, 262))
v.on("step", [t for t in volts.hits(motor.steps) if ck.at(29) - 0.01 < t < ck.at(33) - 0.01], "zap", seconds=True, gain=0.35)
bare = motor.parts(0)
apart = Layers(v, [Layer("TAPA", bare["cover"], "lift", by=(-3.2, -7.4, 4), at=(3, -1.4, 2.2), to=(236, 482)), Layer("CARCASA", bare["case"], cut="x>1.2", at=(-4.2, 1, 1), to=(24, 176)),
                   Layer("BOBINAS", lambda t: join([bare["stator"], motor.windings(volts.turns(t), 0.75 if ck.to_beat(t) >= 29 else 0.0)]), "stay", at=(1.6, 2.6, 2), to=(262, 160)),
                   Layer("IMANES", lambda t: motor.rotor(volts.turns(t)), "stay", at=(1.0, -1.2, 1.6), to=(262, 398))], beats=[25, 27, 29, 31], camera=view, over=0.9, until=32.8)


def part_motor(c, t):
    c.solids(apart.mesh(t), view(t))
    apart.light(c, t)


# 33..47 a drill in X-rays: its shell turns into glass, and then the parts inside are cut in half too. Its axis goes along x
PLASTIC = Paint(("#6e3410", "#b85a18", "#ee8a2a", "#ffb14a", "#ffd98a"))
hit = Spin(ck, 40, [(0, 1)])
small, gearbox = ElectricMotor(6, r=2.2, depth=4.2), Planetary(12, 15, 3, module=0.115, depth=1.2)
along = lambda m: m.turn("y", math.pi / 2)
body = join([along(lathe([(0, 5.8), (1.9, 5.8), (2.3, 5.6), (2.8, 4.4), (3.0, 3.0), (3.0, -4.2), (2.85, -5.0), (2.4, -5.6), (1.7, -5.9), (0, -6.0)], PLASTIC, seg=40, name="body")), slab(smooth_path([(-4.6, -1.5), (0.4, -1.5), (-0.4, -5), (-1.0, -9.5), (-6.4, -9.5), (-5.6, -5)], 6), 3.2, PLASTIC, round_=0.7, name="body"),
             box(8.2, 3.0, 4.6, M["rubber"], round_=0.6, name="pack").move(-3.4, -11, 0), box(0.9, 2.2, 1.4, M["red"], round_=0.3, name="trigger").move(0.6, -3.7, 0),
             *[along(cylinder(3.08, 0.35, M["rubber"], seg=36, name=f"band{k}")).move(x, 0, 0) for k, x in enumerate((-4.2, 3.2))]])
fixed = join([*[battery(0.86, 2.4).turn("x", -math.pi / 2).move(-6.1 + 1.85 * k, -11, 0) for k in range(4)],
              along(bearing(0.95, 0.4, 0.7)).move(-4.5, 0, 0), along(bearing(1.5, 0.75, 0.8)).move(5.0, 0, 0)])
wires = join([cylinder(0.16, 7.0, M["red" if s > 0 else "blue"], seg=8, name=f"wire{s}").turn("x", math.pi / 2).move(-3.2 + s, -6.0, 0) for s in (-0.5, 0.5)])


def drill(t):
    a = hit.turns(t)
    front = join([cylinder(1.7, 2.6, M["rubber"], inner=0.75, seg=24, name="chuck").move(0, 0, 7.2), cylinder(1.0, 1.4, M["steel"], bevel=0.4, seg=18, name="jaws").move(0, 0, 9.0), cylinder(0.74, 4.6, M["steel"], seg=18, name="out").move(0, 0, 6.2),
                  slab([(-0.42, -0.16), (0.42, -0.16), (0.42, 0.16), (-0.42, 0.16)], 4.6, M["steel"], name="bit").move(0, 0, 11.6)]).turn("z", gearbox.arm(a))
    return join([along(front), fixed, along(join([small._stator, small.windings(a), small.rotor(a)])).move(-1.6, 0, 0), along(gearbox.mesh(a)).move(3.2, 0, 0)])


v.on("scan", [35, 36, 37, 38], "blip", climb=True)
v.on("scan", [35, 36, 37, 38], "servo", length=0.3, step=0, gain=0.5)
v.on("seen", 38, "boom", gain=0.8)
v.on("halves", 42, "snip")
v.on("knock", [*ck.every(0.5, 39, 41.5), *ck.every(0.5, 42.5, 47)], "tick", step=[0, 4, 7, 9], octave=3, gain=0.45)
spot = lambda *p: (lambda t: through(t).point(*p))
v.tag(39, 43, "BATERÍA", spot(-3.4, -11, 0), (232, 476), side="right")
v.tag(40, 46.5, "MOTOR", spot(-1.6, 0.6, 0), (60, 182))
v.tag(41, 46.5, "ENGRANAJES", spot(3.2, 0.4, 0), (196, 160), side="right")


def through(t):
    b = ck.to_beat(t)
    near = track(b, [(43, 0.0), (44, 1.0)], over=1.0)                          # after the cut, it goes up to the parts
    return Camera((1.4 - 0.6 * near, -3.6 + 3.3 * near, 0), track(b, [(33, -0.42), (42, -0.26)], over=6), 0.16, 15.2 + 13.8 * near, lens=800, centre=(180, 320))


def part_drill(c, t):
    b = ck.to_beat(t)
    enter = track(b, [(41, 3.2), (42, 0.0)], over=0.8)
    sweep(c, body, drill(t), through(t), track(b, [(34, 0.0), (35, 0.28), (36, 0.52), (37, 0.76), (38, 1.0)], over=0.6), top=0, bottom=640, cut=f"z>{enter:.4f}" if b > 41 else "", whole=wires)
    c.lit_section("#fff6d0", v.glow("halves", t, 0.16) if v.count("halves", t) else 0.0)


@v.draw
def picture(c, t):
    b = ck.to_beat(t)
    c.sky(look.SKY, centre=(180, 330), radius=430)
    k = 0 if b < 8 or b >= 47 else 1 if b < 16 else 2 if b < 24 else 3 if b < 33 else 4
    (part_gears, part_chain, part_engine, part_motor, part_drill)[k](c, t)
    if v.count("part", t) and v.since("part", t) < 0.12:
        c.flash(0.7 * (1 - v.since("part", t) / 0.12), "#fdf1dc")


pulse = v

if __name__ == "__main__":
    print("\n".join(v.check()) or "nothing measurable is wrong", v.facts(), sep="\n")
    print(v.render(sys.argv[1] if len(sys.argv) > 1 else "machines.mp4"))
