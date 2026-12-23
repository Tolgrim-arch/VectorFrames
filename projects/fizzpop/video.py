"""FizzPop: a commercial without words. Heat pushes down, bubbles push up. The plan is beats.md.
Look at it: python -m vectorframes boards fizzpop. Make it: python -m vectorframes render fizzpop"""

import dataclasses
import itertools
import math
import random
from pathlib import Path as File

from vectorframes import Deform, Ellipse, Group, Outline, Path, Rect, Shader, animate, keys
from vectorframes.bighand import BigHand
from vectorframes.deform import lean, melt, squash
from vectorframes.irasuto import reach
from vectorframes.moves import pop, slam
from vectorframes.particles import confetti, rays, ring, sparks
from vectorframes.project import project_look
from vectorframes.pulse import Beat, Clock, Pulse, Song, track
from vectorframes.pulse.song import STYLES
from vectorframes.shaders import Shine, chroma, heat, retimed
from vectorframes.tricks import Glass

look = project_look(File(__file__).parent)
W, H = 1080, 1920
ck = Clock(1800 / 13.5, 16)                     # 133.33 bpm: 28.8 s, 864 frames
BEAT = ck.beat

# ----------------------------------------------------------------------------- the song: the royal road (IV V iii vi) in E flat
TUNE = ((0, 11, 0.75), (0.75, 9, 0.75), (1.5, 11, 0.5), (2, 12, 1), (3, 11, 0.5), (3.5, 9, 0.5),
        (4, 8, 0.75), (4.75, 9, 0.75), (5.5, 8, 0.5), (6, 11, 1.4), (7.5, 9, 0.5),
        (8, 11, 0.75), (8.75, 9, 0.75), (9.5, 11, 0.5), (10, 13, 1), (11, 12, 0.5), (11.5, 11, 0.5),
        (12, 12, 0.75), (12.75, 11, 0.75), (13.5, 9, 0.5), (14, 14, 1.8))
REPLY = ((2.5, 14, 0.25), (2.75, 16, 0.25), (3, 18, 0.5), (6.5, 15, 0.25), (6.75, 17, 0.25), (7, 18, 0.5), (10.5, 16, 0.25), (10.75, 18, 0.25), (11, 20, 0.5), (15, 16, 0.25), (15.25, 18, 0.25), (15.5, 21, 0.5))
pop_song = dataclasses.replace(
    STYLES["arcade"], chords=(3, 4, 2, 5), seventh=True, voices=("pad", "bass_pluck", "pluck", "steel", "bell"), kick="x...x...x...x...", snare="....x.......x..o", hat="..O...O...O...Ox", clap=True,
    bass="0..07.0..0.7.0.7", arp=(0, 4, 7, 4, 9, 7, 4, 7, 0, 4, 7, 11, 9, 7, 4, 2), stab="x..x..x...x..x..", stab_voice="piano", lead=TUNE, phrase=4, tune="key", answer=REPLY, answer_voice="marimba")
HALF = {"kick": "x.........x.....", "snare": "........x.......", "clap": False, "bass": "0-----7---4---0-", "stab": "x-----x---------".replace("-", "."), "voices": ("pad", "bass", "pluck", "steel", "bell")}
song = Song(ck, pop_song, [
    (0, "pad arp stab hat kick bass"), (2, "pad arp hat kick bass stab"), (4, "kick snare hat bass pad stab lead arp shaker"), (6, "kick snare pad bell bass arp stab", HALF),
    (8, "kick snare hat bass pad stab answer shaker", {"stab_voice": "brass", "stab": "x..x..o...x.x..."}), (10, "pad arp bass stab", {"bass": "0-------7-------"}), (12, "all", {"lead_double": "super"}),
    (14, "pad bell bass", {"chords": (3, 4, 0, 0), "bass": "0-------0-------"}), (15, "pad arp stab hat kick bass", {"chords": (3, 4, 0, 0)})],
    root=77.8, volume=0.9, stops=[(15, 1)], builds=[(12, 3), (44, 4)], sweep=[(0, 520), (7.9, 700), (15, 9000), (16, 18000), (39.9, 18000), (40.2, 700), (44, 1500), (47.9, 18000), (61.5, 18000), (62.5, 520), (64, 520)])
pulse = v = Pulse(ck, song)

# ----------------------------------------------------------------------------- what happens, in beats
v.on("drop", [1, 2, 3], "bubble", step=[4, 2, 0], gain=0.7, pan=0.3)
v.on("see", 4, "blip", step=7, gain=0.8)
v.on("coin", 5, "coin", step=4)
v.on("press", 6, "clack")
v.on("rattle", [6.5, 7], "clank", gain=0.5, octave=1, pan=-0.3)
v.on("tray", 7.5, "thump")
v.on("tray_metal", 7.5, "clank", gain=0.5)
v.on("land", 8, "boom")
v.on("spin", [9, 10, 11], "whoosh", length=0.3)
v.on("stop", [9, 10, 11], "clack", gain=0.8)
v.on("splash", [9, 10, 11], "splash", gain=0.6)
v.on("finger", 12, "thump", gain=0.7)
v.on("tug", [13, 14], "clank", step=[0, 2], gain=0.8)
v.on("tremble", ck.every(0.25, 14.25, 15), "tick", gain=0.6)
v.on("open", 16, "crack", length=1.0, gain=1.5)
v.on("burst", 16, "boom", gain=0.9)
v.on("gas", 16.5, "fizz", length=2.2, gain=0.8)
v.on("rider", [17, 18, 19], "pop", climb=True)
v.on("jet", [17, 18, 19], "splash", gain=0.7, pan=[0, -0.5, 0.5])
v.on("gulp", [20, 21, 22], "gulp", step=[0, 2, 4], gain=1.3)
v.on("wash", [20, 21, 22], "whoosh", length=0.3, gain=0.6)
v.on("alive", 23, "coin", step=7)
v.on("glitter", [23.25, 23.5, 23.75], "bell", step=[7, 9, 11], gain=0.5)
RISE = [24, 25, 26, 27, 28, 29, 30]
v.on("bubble", RISE, "bubble", step=[0, 2, 4, 7, 9, 11, 14], gain=1.1)
v.on("note", RISE, "bell", step=[0, 2, 4, 7, 9, 11, 14], gain=0.6)
v.on("pigeon", 31, "wrong", gain=0.4)
CUTS = [32, 34, 36, 38]
v.on("pop", CUTS, "pop", climb=True, gain=1.2)
v.on("cut", CUTS, "thump")
v.on("win", 33, "coin", step=7)
v.on("keys", [32.5, 32.75, 33.5, 33.75], "tick")
v.on("type", [34.5, 34.75, 35, 35.25, 35.5, 35.75], "tick", gain=0.8)
v.on("bow", 35, "blip", step=4)
v.on("charge", [36.5, 37, 37.5], "zap", gain=0.6)
v.on("robot", 37, "servo", length=0.3)
v.on("quack", [38.5, 39, 39.5], "blip", step=[0, 2, 4], octave=1, gain=0.8)
v.on("steps", ck.every(0.5, 38, 40), "tick", gain=0.6)
v.on("pour", 40, "pour", length=BEAT * 3.6, gain=1.0)
v.on("ice", [44, 45, 46], "ice", step=[0, 2, 4], gain=1.1)
v.on("plop", [44, 45, 46], "splash", gain=0.6)
v.on("duck", 47, "blip", step=2, octave=1)
v.on("foam", 41.5, "fizz", length=2.0, gain=0.6)
v.on("party", 48, "boom", gain=0.9)
v.on("paper", [48, 50], "pop", climb=True)
v.on("pose", ck.every(1, 49, 52), "clap", gain=0.35)
v.on("split", [52, 53, 54, 55], "clack", climb=True)
v.on("split_low", [52, 53, 54, 55], "thump")
v.on("flip", [52.5, 53.5, 54.5, 55.5], "pop", climb=True, gain=0.6)
v.on("hero", 56, "boom")
v.on("hero_gas", 56, "fizz", length=2.6, gain=0.7)
v.on("grow", [57, 57.5, 58.5, 59], "bubble", climb=True, gain=0.5)
v.on("shine", 58, "bell", step=11, gain=0.5)
MOTTO = [60, 60.5, 61, 61.5]
v.on("motto", MOTTO, "bell", step=[4, 2, 4, 7], gain=1.3)
v.on("motto_pop", MOTTO, "pop", step=[4, 2, 4, 7], gain=1.0)
v.on("back", 63, "whoosh", length=0.7, gain=0.6)


# ----------------------------------------------------------------------------- tools of this film
class Gate(Group):
    """A group that costs nothing while it is not seen."""

    def _shape(self, t=0.0, prefix=""):
        return super()._shape(t, prefix) if self.prop("opacity", t) > 0.001 else ""


def window(id, a, b, *children):
    """Seen only from second a to second b."""
    return Gate(id, children=list(children), opacity=Beat(lambda t: float(a - 1e-6 <= t < b - 1e-6)))


def wipes(id, s, colours, x=540, y=960, r=1250, first=None):
    """The page changes colour from a point: a circle per beat, that arrives on it."""
    out = [Rect(f"{id}_0", x=540, y=960, w=W, h=H, fill=first or colours[0][1])]
    for k, (b, c) in enumerate(colours if first else colours[1:]):
        out.append(Ellipse(f"{id}_{k + 1}", x=x, y=y, rx=keys((s.at(b) - 0.2, 0), (s.at(b) + 0.06, r, "in_out")), fill=c))
    return out


def shiver(events, size=26, fall=0.09):
    """px that a blow moves the picture, at each of these seconds."""
    def f(t):
        u = min((t - e for e in events if t >= e - 1e-6), default=9)
        return size * math.exp(-u / fall) * math.cos(u * 62) if u < 0.6 else 0.0
    return Beat(f)


def kick(events, size=0.05, fall=0.11):
    """Scale that jumps in on each beat and comes back."""
    return Beat(lambda t: 1 + size * math.exp(-min((t - e for e in events if t >= e - 1e-6), default=9) / fall))


def around(id, k, x, y, children, **kw):
    """A camera that pushes in on a point."""
    return Group(id, x=x, y=y, scale_x=k, scale_y=k, children=[Group(f"{id}_o", x=-x, y=-y, children=children)], **kw)


def flying(id, at, x, y, vx, vy, r, colour, g=2600):
    """A drop that is thrown and falls."""
    return Gate(id, x=Beat(lambda t: x + vx * max(0.0, t - at)), y=Beat(lambda t: y + vy * max(0.0, t - at) + g * max(0.0, t - at) ** 2 / 2), opacity=Beat(lambda t: float(at <= t < at + 1.6)), children=[Ellipse(f"{id}_e", rx=r, fill=colour)])


def drops(id, at, x, y, n=14, power=1100, colours=("#d9f3fb", "#8fd8e6"), seed=1, spread=150, r=(8, 20)):
    rnd = random.Random(seed)
    out = []
    for k in range(n):
        a = math.radians(-90 + rnd.uniform(-spread / 2, spread / 2))
        p = power * rnd.uniform(0.5, 1.15)
        out.append(flying(f"{id}{k}", at, x, y, p * math.cos(a), p * math.sin(a), rnd.uniform(*r), colours[k % len(colours)]))
    return out


def rising(id, n=26, seed=3, colour="#ffffff", speed=(260, 620), size=(8, 30), at=0.0, opacity=0.75):
    """Bubbles that go up for ever, from the bottom of the frame."""
    rnd, out = random.Random(seed), []
    for k in range(n):
        x, q, z, o, r = rnd.uniform(20, W - 20), rnd.uniform(*speed), rnd.uniform(0, 1), rnd.uniform(0, 6), rnd.uniform(*size)
        out.append(Ellipse(f"{id}{k}", x=Beat(lambda t, x=x, o=o: x + 16 * math.sin(3 * t + o)), y=Beat(lambda t, q=q, z=z: H + 60 - ((q * (t - at) + z * 2100) % 2100 if at <= 0 else q * (t - at) * 2.2 - z * 900 if t > at else -200)),
                           rx=r, fill=None, stroke=colour, stroke_width=max(3, r * 0.2), opacity=opacity))
    return out


# ----------------------------------------------------------------------------- the street and its poster: the first scene and the last one, in one drawing
ZERO = 11.2                                     # second of this drawing in which the film starts; before it, the end of the film
SX, SY, SW = 306, 1590, 500                     # the machine
PX, PY = look.vending_at(SW, "poster", SX, SY)
PK = 0.31 * SW / W                     # the poster is the packshot at this size


def T(b):
    """Second of the street for a beat; the beats before the film are negative: -8 is beat 56."""
    return ZERO + ck.at(b)


def q(t):
    return (t - ZERO) / BEAT


def packshot(id):
    """The can alone, with its rays and four bubbles that sing. From beat -8 (56)."""
    land = T(-8)
    X, Y, S = 540, 1540, 560
    out = [Rect(f"{id}_bg", x=540, y=960, w=W, h=H, fill="#fbe08c"), rays(f"{id}_ry", x=540, y=1010, n=16, turn=7, color="#fff4dc", opacity=0.75, r=1500), Ellipse(f"{id}_hl", x=540, y=1010, rx=Beat(lambda t: 520 + 16 * math.sin(math.pi * q(t))), fill=look.PALE), Ellipse(f"{id}_h2", x=540, y=1010, rx=462, fill="#e6f8f4")]
    rnd = random.Random(8)                                                      # a crown of drink around its foot
    n = 11
    crown = []
    for k in range(n):
        u = -1 + 2 * k / (n - 1)
        crown.append((u, 130 + 230 * (1 - u * u) * rnd.uniform(0.65, 1.1) if k % 2 else 60))

    def splash(t, wide=465, tall=1.0):
        up = min(1.0, max(0.0, t - land) / 0.16)
        g = up * (1 + 0.35 * math.exp(-(t - land) * 5)) if t > land else 0
        pts = [(X + u * wide * (0.7 + 0.3 * up) + 26 * u * h / 100, Y + 30 - h * g * tall - 6 * math.sin(3 * t + 5 * u)) for u, h in crown]
        d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        for (ax, ay), (bx, by) in itertools.pairwise(pts):
            d += f"C{ax + 24:.1f} {ay:.1f} {bx - 24:.1f} {by:.1f} {bx:.1f} {by:.1f}"
        return d + f"Q{X + wide * 1.02:.1f} {Y + 40} {X + wide * 0.8:.1f} {Y + 75}Q{X} {Y + 125} {X - wide * 0.8:.1f} {Y + 75}Q{X - wide * 1.02:.1f} {Y + 40} {pts[0][0]:.1f} {pts[0][1]:.1f}Z"

    out += [Path(f"{id}_c1", d=Outline(lambda t: splash(t)), fill=look.COLA)]
    turn = keys((land, -540), (T(-6.2), 0, (0.1, 0.7, 0.2, 1)))
    can = animate(look.fizz(f"{id}_can", S, turn=turn), slam(at=land), box=(-S / 2, -S * 1.86, S / 2, 0))
    lit = Shine(f"{id}_sh", [can], at=T(-6), dur=0.6, strength=0.8)
    beat = Beat(lambda t: 0.035 * math.exp(-(q(t) % 1) * 5) if -7 <= q(t) < 0 else 0.0)
    out += rising(f"{id}_up", 14, seed=12, opacity=0.9, size=(8, 24))
    out.append(Group(f"{id}_stand", x=X, y=Y, scale_x=Beat(lambda t: 1 + beat.value(t)), scale_y=Beat(lambda t: 1 - beat.value(t)), children=[lit]))
    out += [Path(f"{id}_c2", d=Outline(lambda t: splash(t, 372, 0.36)), fill="#8f5439")]
    for k, (dx, dy, r) in enumerate(((-300, 60, 26), (-390, -30, 18), (330, 40, 22), (400, -60, 15), (-210, 110, 16), (240, 110, 20))):
        out.append(Ellipse(f"{id}_dr{k}", x=X + dx, y=Y + dy, rx=Beat(lambda t, r=r, k=k: r * min(1.0, max(0.0, (t - land - 0.03 * k) / 0.15))), fill=look.COLA))
    for k, (ix, iy, a) in enumerate(((205, 1580, -14), (885, 1590, 18))):
        out.append(look.ice(f"{id}_i{k}", 150, x=ix, y=iy, rotation=a, opacity=Beat(lambda t: float(t >= land))))
    for k, (b, born, x, y, r) in enumerate(((-4, -7, 165, 590, 100), (-3.5, -6.5, 900, 430, 118), (-3, -5.5, 125, 1010, 78), (-2.5, -5, 958, 900, 88))):
        size = keys((T(born) - 0.05, 0), (T(born) + 0.16, 1.15, "out"), (T(born) + 0.3, 1, "in_out"))
        bob = Beat(lambda t, y=y, k=k: y + 12 * math.sin(2.4 * t + k))
        out.append(window(f"{id}_w{k}", 0, T(b), Group(f"{id}_b{k}", x=x, y=bob, scale_x=size, scale_y=size, children=[look.soap(f"{id}_s{k}", r)])))
        out.append(look.burst(f"{id}_u{k}", T(b), r * 1.1, look.MINT, x=x, y=y))
        star = keys((T(b), 0), (T(b) + 0.12, 1.5, "out"), (T(b) + 0.3, 1, "in_out"))
        out.append(Group(f"{id}_t{k}", x=x, y=y, scale_x=star, scale_y=star, children=[Path(f"{id}_tp{k}", d="M0 -66Q8 -8 66 0Q8 8 0 66Q-8 8 -66 0Q-8 -8 0 -66Z", fill="#ffffff")]))
    return out


def street(id="st"):
    """The heat. Beats 0 to 8 of the film, and before them the camera that leaves the poster."""
    sun = Group(f"{id}_sun", x=850, y=300, children=[
        Group(f"{id}_sr", rotation=Beat(lambda t: 11.25 * q(t)), children=[Path(f"{id}_sp", d="".join(f"M{math.cos(a - 0.13) * 262:.1f} {math.sin(a - 0.13) * 262:.1f}L{math.cos(a) * 372:.1f} {math.sin(a) * 372:.1f}L{math.cos(a + 0.13) * 262:.1f} {math.sin(a + 0.13) * 262:.1f}Z" for a in (math.tau * k / 16 for k in range(16))), fill="#f79a4a")]),
        Ellipse(f"{id}_sd", rx=225, fill="#f4703f"), Ellipse(f"{id}_sl", rx=176, fill="#f9874f")])
    throb = Beat(lambda t: 1 + 0.07 * math.exp(-(q(t) % 1) * 5))
    sun.scale(throb)
    back = look.town(f"{id}_town", "#fbd29a", y=1500, seed=4)
    ground = [Rect(f"{id}_gr", x=540, y=1720, w=W, h=440, fill="#f3cf9c"), Rect(f"{id}_kb", x=540, y=1500, w=W, h=12, fill="#d9a86c")]
    # the machine
    lit = Beat(lambda t: 1.0 if q(t) >= 6 else 0.55 * (1 + math.sin(math.pi * q(t))) / 2)
    shake = Beat(lambda t: 7 * math.exp(-((t - T(6.5)) % (BEAT / 2)) / 0.08) * math.cos(70 * t) if 6.5 <= q(t) < 7.4 else 0.0)
    poster = [look.put(f"{id}_poster", packshot(f"{id}_pk"), -540 * PK, -960 * PK, PK)]
    machine = Group(f"{id}_mg", x=Beat(lambda t: SX + shake.value(t)), y=SY, children=[look.vending(f"{id}_vm", SW, look.MINT, can=look.mini, poster=poster, lit=lit, rattle=shake)])
    tx, ty = look.vending_at(SW, "tray", SX, SY)
    fall = keys((T(7.2), -90), (T(7.5), 0, "in"), (T(7.62), -16, "out"), (T(7.75), 0, "in"))
    served = Group(f"{id}_sv", clip=Rect(f"{id}_sc", x=tx, y=ty, w=240, h=106), children=[window(f"{id}_sw", T(7.2), 99, Group(f"{id}_sf", x=tx, y=Beat(lambda t: ty + 52 + fall.value(t)), children=[look.mini(f"{id}_si", 56)]))])
    # who suffers it
    size, wx, wy = 1.5, 745, 1690
    slot, button = look.vending_at(SW, "slot", SX, SY), look.vending_at(SW, "button", SX, SY)
    to = lambda p: reach((wx - p[0]) / size, (p[1] - (wy - 250 * size)) / size, "point", -1)
    limp, idle = (6.0, 2.0, "relaxed"), (14.0, 5.0, "relaxed")
    p = look.who("worker", f"{id}_man", 0, 0, size, turn=-0.35)
    p.feel("exhausted", fx=()).feel("surprised", at=T(4)).feel("determined", at=T(4.6)).feel("dazzled", at=T(7))
    p.pose((limp, limp)).pose((idle, idle), at=T(4)).pose((to((slot[0] + 30, slot[1] - 50)), idle), at=T(4.6)).pose((to((button[0] + 40, button[1] - 95)), idle), at=T(5.6)).pose("guts", at=T(7.2))
    soft = Beat(lambda t: 1.0 if q(t) < 4 else math.exp(-(t - T(4)) * 9) * math.cos((t - T(4)) * 16))
    droop = lambda t: soft.value(t) * (0.22 + 0.04 * math.sin(math.pi * q(t) / 2))
    man = Deform(f"{id}_wax", [p.element(ZERO + 8 * BEAT)], squash(Beat(droop), "bottom", belly=0.5), lean(Beat(lambda t: 0.16 * soft.value(t))), melt(Beat(lambda t: 0.1 * max(0.0, soft.value(t)))), box=(-150, -760, 150, 0), detail=60)
    puddle = Ellipse(f"{id}_pud", x=wx, y=wy + 8, rx=Beat(lambda t: 205 if q(t) < 4 else 205 * max(0.0, 1 - (t - T(4)) * 2.5)), ry=Beat(lambda t: 30 if q(t) < 4 else 30 * max(0.0, 1 - (t - T(4)) * 2.5)), fill="#a9dcee", opacity=0.9)
    sweat = [window(f"{id}_d{k}", T(b) - 0.32, T(b), Path(f"{id}_dp{k}", d="M0 -34C16 -8 20 4 20 14A20 20 0 0 1 -20 14C-20 4 -16 -8 0 -34Z", fill="#8fd3ee", x=wx + dx, y=Beat(lambda t, b=b: wy - 480 + 480 * max(0.0, 1 - (T(b) - t) / 0.32) ** 2))) for k, (b, dx) in enumerate(((1, 150), (2, -120), (3, 170)))]
    rings = [ring(f"{id}_dr{k}", T(b), r=70, color="#8fd3ee", dur=0.35, x=wx + dx, y=wy + 6) for k, (b, dx) in enumerate(((1, 150), (2, -120), (3, 170)))]
    for e in rings:
        e.scale_y = 0.3
    u = lambda t: min(1.0, max(0.0, (t - T(4.55)) / (T(5) - T(4.55))))
    coin = window(f"{id}_cw", T(4.55), T(5), Group(f"{id}_cg", x=Beat(lambda t: wx - 90 + (slot[0] - wx + 90) * u(t)), y=Beat(lambda t: wy - 470 + (slot[1] - wy + 470) * u(t) - 330 * math.sin(math.pi * u(t))), scale_x=Beat(lambda t: math.cos(26 * u(t))), children=[look.coin(f"{id}_cn", 74, "")]))
    dog = look.pet(f"{id}_dog", "corgi", 330, 1835, 1.75, extras=("collar",), accent=look.CORAL).lie().feel("tired").feel("surprised", at=T(7.5))
    glint = [sparks(f"{id}_g1", T(5), color="#fff4dc", reach=110, n=8, x=slot[0], y=slot[1]), sparks(f"{id}_g2", T(6), color="#ffe27a", reach=140, n=10, x=button[0], y=button[1]), sparks(f"{id}_g3", T(7.5), color="#ffffff", reach=230, n=14, x=tx, y=ty)]
    hazy = Shader(f"{id}_haze", [back], heat(7))
    world = [hazy, sun, *ground, machine, served, puddle, Group(f"{id}_mp", x=wx, y=wy, children=[man]), *sweat, *rings, coin, *glint, dog.element(ZERO + 8 * BEAT)]
    far = 1 / PK

    def zoom(t):
        b = q(t)
        u = min(1.0, max(0.0, (b + 2.3) / 2.0))
        u = u * u * u * (u * (6 * u - 15) + 10)
        return far ** (1 - u), u

    def put(axis, p):
        def f(t):
            z, _ = zoom(t)
            k = (z - 1) / (far - 1)                                              # 1 with the poster in the frame, 0 with the whole street
            centre = p + ((540, 960)[axis] - p) * k
            return centre - z * p
        return Beat(f)

    k = Beat(lambda t: zoom(t)[0])
    return Group(id, x=put(0, PX), y=put(1, PY), scale_x=k, scale_y=k, children=world)


@v.scene(0, 8, "#fbd29a")
def heat_wave(s):
    push = keys((s.at(7.5), 1), (s.at(8), 1.5, "in"))
    tx, ty = look.vending_at(SW, "tray", SX, SY)
    return [around("cam", push, tx, ty, [retimed(street(), lambda t: t + ZERO)])]


# ----------------------------------------------------------------------------- 8..16 the can, closed
@v.scene(8, 16, look.SUNNY)
def closed(s):
    a = s.at
    X, Y, S = 540, 1610, 520
    turn = s.of(lambda b: 180 * (track(b, [(8, 0), (9, 1), (10, 2), (11, 3)], over=0.55)))
    pages = wipes("pg", s, [(8, look.SUNNY), (9, look.CORAL), (10, look.LILAC), (11, "#a9dcee"), (12, "#fbe9c6")], y=1100, r=1400)
    strain = lambda b: 0 if b < 13 else (b - 13) / 2 if b < 15 else 0.0
    angle = s.of(lambda b: 5.5 * strain(b) * math.sin(b * 34) + sum(5 * math.exp(-6 * (b - k)) * math.sin(15 * (b - k)) for k in (13, 14) if b > k))
    tall = s.of(lambda b: 1 - 0.07 * min(1, max(0, (b - 15) / 0.75)) ** 2 + 0.05 * math.exp(-8 * abs(b - 15)))
    fat = s.of(lambda b: 1 + 0.06 * min(1, max(0, (b - 15) / 0.75)) ** 2 + 0.025 * strain(b))
    body = lambda n: look.fizz(f"can{n}", S, turn=turn, tab=s.of(lambda b: 0.13 * sum(math.exp(-5 * (b - k)) for k in (13, 14) if b > k)))
    hit = animate(body(""), slam(at=a(8) + 0.001), box=(-S / 2, -S * 1.86, S / 2, 0))
    lens = Shader("lens", [animate(body("2"), slam(at=a(8) + 0.001), box=(-S / 2, -S * 1.86, S / 2, 0))], chroma(keys((0, 16), (0.25, 0, "out"))))
    thing = Group("thing", x=X, y=Y, rotation=angle, scale_x=fat, scale_y=tall, children=[window("early", 0, 0.24, lens), window("late", 0.24, 99, hit)])
    tab = (X + 16 / 100 * S, Y - 179 / 100 * S)
    h = BigHand("hand", arm="top right", size=1.3, **look.HAND)
    h.pose("pinch").move(tab[0] + 10, tab[1] - 4, at=a(12) - 0.42, dur=0.42, ease="in_out")
    for b in (13, 14):
        h.move(tab[0] + 34, tab[1] - 40, at=a(b) - 0.02, dur=0.08).move(tab[0] + 10, tab[1] - 4, at=a(b) + 0.09, dur=0.2)
    wet = [d for b, c in ((8, 5), (9, 1), (10, 2), (11, 3)) for d in drops(f"w{b}_", a(b), X, Y - 500, n=20, power=1500, seed=c, spread=340)]
    shade = Ellipse("floor", x=X, y=Y + 6, rx=330, ry=34, fill="#4a4048", opacity=0.16)
    push = s.of(lambda b: 1 + 0.16 * min(1, max(0, (b - 12) / 3.9)) ** 2)
    return [*pages, around("cam", push, X, 1000, [Group("jolt", y=shiver([a(b) for b in (8, 9, 10, 11, 12)], 18), children=[rays("ry", x=X, y=1100, n=14, turn=16, color="#ffffff", opacity=0.3, r=1700), shade, ring("rg", a(8), r=720, color="#ffffff", x=X, y=1100), *wet, thing]), h.element(s.duration)])]


# ----------------------------------------------------------------------------- 16..20 the burst
def jet(id, x0, y0, x1, y1, w0, w1, start, s, tone):
    """A column of drink from the can to a cloud of foam, that trembles as it pushes."""
    def grow(t):
        u = min(1.0, max(0.0, (t - start) / 0.24))
        return 1 - (1 - u) ** 3

    def d(t):
        g = grow(t)
        if g <= 0.001:
            return "M0 0"
        left, right, n = [], [], 14
        for i in range(n + 1):
            u = i / n * g
            x, y = x0 + (x1 - x0) * u**2, y0 + (y1 - y0) * (1 - (1 - u) ** 1.35)
            w = w0 + (w1 - w0) * u + 9 * math.sin(9 * u - 26 * t + x1)
            left.append((x - w, y))
            right.append((x + w + 7 * math.sin(11 * u - 22 * t), y))
        ps = [*left, *reversed(right)]
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in ps) + "Z"

    top = lambda t: (x0 + (x1 - x0) * grow(t) ** 2, y0 + (y1 - y0) * (1 - (1 - grow(t)) ** 1.35) + 18 * math.sin(math.tau * (t - start) / BEAT))
    light = lambda t: "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in stripe(t)) + "Z" if grow(t) > 0.001 else "M0 0"

    def stripe(t):
        g, left, right = grow(t), [], []
        for i in range(15):
            u = i / 14 * g
            x, y = x0 + (x1 - x0) * u**2, y0 + (y1 - y0) * (1 - (1 - u) ** 1.35)
            w = w0 + (w1 - w0) * u
            left.append((x - w * 0.55 + 8 * math.sin(9 * u - 26 * t + x1), y))
            right.append((x - w * 0.18 + 8 * math.sin(9 * u - 26 * t + x1 + 0.5), y))
        return [*left, *reversed(right)]

    return Group(id, children=[Path(f"{id}_a", d=Outline(d), fill=tone), Path(f"{id}_b", d=Outline(light), fill="#a8683f")]), top


def foam(id, x, y, k, t0=0.0, colour=None):
    """A heap of foam that boils."""
    blobs = ((-1.25, 0.12, 0.62), (-0.62, -0.1, 0.8), (0, -0.22, 0.95), (0.64, -0.08, 0.82), (1.26, 0.14, 0.6), (-0.3, 0.3, 0.78), (0.4, 0.32, 0.74))
    return Group(id, x=x, y=y, children=[Ellipse(f"{id}{n}", x=bx * k, y=by * k, rx=Beat(lambda t, r=r, n=n: r * k * (1 + 0.07 * math.sin(9 * t + 2.1 * n))), fill=colour or look.FOAM) for n, (bx, by, r) in enumerate(blobs)])


@v.scene(16, 20, look.PALE)
def burst(s):
    a, D = s.at, s.duration
    X, Y, S = 540, 2010, 400
    mouth = Y - 1.78 * S
    out = [*wipes("pg", s, [(16, look.PALE), (17, look.SUNNY), (18, look.CORAL), (19, "#a9dcee")], y=mouth, r=1700), rays("ry", x=X, y=mouth, n=18, turn=20, color="#ffffff", opacity=0.45, r=2000)]
    riders = (("worker", 540, 925, a(16), a(17), 78, 150, look.COLA, "banzai", "delighted"), ("cat", 200, 1130, a(17.6), a(18), 40, 92, "#8f5439", "cheer", "joyful"), ("granny", 885, 1010, a(18.6), a(19), 40, 96, "#8f5439", "double_peace", "joyful"))
    jets, tops = [], []
    for n, (name, x, y, start, on, w0, w1, tone, pose, mood) in enumerate(riders):
        shape, top = jet(f"jet{n}", X + (n and (-34 if n == 1 else 34)), mouth, x, y, w0, w1, start, s, tone)
        jets.insert(0, shape)
        fx, fy = Beat(lambda t, top=top: top(t)[0]), Beat(lambda t, top=top: top(t)[1])
        size = (1.12, 0.92, 0.92)[n]
        p = look.who(name, f"r{n}", 0, 0, size, shadow=False).feel(mood).pose(pose)
        for j in range(8):
            p.pose(pose if j % 2 == 0 else "guts", at=j * BEAT)
        seen = keys((on - 0.12, 0), (on, 1.12, "out"), (on + 0.12, 1, "in_out"))
        up = Beat(lambda t, on=on: -190 * math.sin(math.pi * min(1.0, max(0.0, (t - on + 0.1) / 0.42))))
        spray = drops(f"dr{n}_", on, x, y, n=14, power=1000, colours=(look.COLA, look.FOAM), seed=n + 4, spread=200, r=(9, 24))
        tops += [*spray, Gate(f"rg{n}", x=fx, y=Beat(lambda t, fy=fy, up=up: fy.value(t) + up.value(t) + 26), opacity=Beat(lambda t, on=on: float(t >= on - 0.12)), children=[Group(f"rk{n}", scale_x=seen, scale_y=seen, children=[p.element(D)])]),
                 Gate(f"fg{n}", opacity=Beat(lambda t, start=start: float(t >= start)), children=[foam(f"fm{n}", fx, fy, (118, 88, 88)[n])])]
    can = look.fizz("can", S, tab=1.0, x=X, y=Y)
    first = drops("fd", 0.0, X, mouth, n=46, power=2700, colours=(look.COLA, look.FOAM, "#8f5439"), seed=9, spread=120, r=(12, 40))
    white = Rect("white", x=540, y=960, w=W, h=H, fill="#ffffff", opacity=keys((0, 0.9), (0.16, 0, "out")))
    shaken = Group("shake", x=shiver([a(16), a(17), a(18), a(19)], 22), children=[*jets, *first, *tops, Group("cj", x=Beat(lambda t: 6 * math.sin(75 * t)), children=[can]), foam("lip", X - 20, mouth + 6, 74)])
    return [*out, *rising("bb", 22, opacity=0.8), shaken, ring("rg", 0.0, r=1100, color="#ffffff", x=X, y=mouth), white]


# ----------------------------------------------------------------------------- 20..24 the drink
@v.scene(20, 24, look.ORANGE)
def drink(s):
    a, D = s.at, s.duration
    size, X, Y = 3.1, 540, 2130
    lift = keys((a(23.2), 0), (a(24), -130, "in"))
    p = look.who("worker", "man", 0, 0, size, shadow=False)
    sip = lambda x, y: ((14.0, 5.0, "relaxed"), reach(x, y, "hold", 1))
    p.feel("proud", fx=()).feel("dazzled", at=a(22.6)).pose(sip(62, -190)).pose(sip(76, -212), at=a(21) - 0.1).pose(sip(80, -243), at=a(22) - 0.1).pose("banzai", at=a(22.6))
    MOUTH = 748
    gulp = kick([a(20), a(21), a(22)], 0.035, 0.12)
    drinking = Group("body", x=X, y=Beat(lambda t: Y + lift.value(t)), scale_x=gulp, scale_y=Beat(lambda t: 2 - gulp.value(t)), children=[p.element(D)])
    tip = keys((0, 52), (a(21) - 0.1, 58), (a(21) + 0.05, 74, "out"), (a(22) - 0.1, 78), (a(22) + 0.05, 96, "out"), (a(22.5), 98))
    fly = lambda t: max(0.0, t - a(22.6))
    fingers = [Rect(f"fi{k}", x=58, y=-66 - 47 * k, w=112, h=50, r=25, fill="#fbd0a8", stroke="#e9a36c", stroke_width=6) for k in range(4)]
    wrist = Path("wr", d="M70 -30C150 -20 190 -60 188 -128C186 -210 140 -262 84 -250Z", fill="#fbd0a8", stroke="#e9a36c", stroke_width=6)
    grip = Group("grip", x=20, y=374, children=[Gate("gw", children=[wrist], opacity=Beat(lambda t: float(t < a(22.6)))), look.fizz("sc", 215, tab=1.0), Gate("gf", children=fingers, opacity=Beat(lambda t: float(t < a(22.6))))])
    can = Group("sip", x=Beat(lambda t: 500 + 2900 * fly(t)), y=Beat(lambda t: MOUTH + lift.value(t) - 2600 * fly(t) + 4200 * fly(t) ** 2), rotation=Beat(lambda t: -tip.value(t) - 1300 * fly(t)), children=[grip])
    page = wipes("pg", s, [(20, "#fbd29a"), (21, look.SUNNY), (22, look.PALE)], x=540, y=1080, r=1400, first=look.ORANGE)
    around_ = [look.soap(f"so{k}", r, x=x, y=keys((a(b), 2100), (a(b) + 1.5, y, "out"))) for k, (b, x, y, r) in enumerate(((20, 130, 520, 62), (20.5, 960, 700, 84), (21, 220, 240, 96), (21.5, 850, 230, 70), (22, 90, 980, 50), (22.5, 985, 1200, 60)))]
    glad = [sparks("sp", a(23), color="#ffffff", core="#ffffff", reach=760, n=20, dur=0.5, x=540, y=960), look.sparkles("sk", 900, 1000, 8, "#ffffff", x=540, y=900, opacity=Beat(lambda t: float(t >= a(23))))]
    rim = keys((a(23.3), 0), (a(23.98), 1, (0.3, 0, 0.3, 1)))
    shell = Gate("shell", x=540, y=960, scale_x=rim, scale_y=rim, opacity=Beat(lambda t: float(t > a(23.3))), children=[look.soap("big", 1000)])
    return [*page, rays("ry", x=540, y=1000, n=16, turn=10, color="#ffffff", opacity=0.35, r=1500), *around_, drinking, window("cw", 0, a(23.4), can), *glad, shell]


# ----------------------------------------------------------------------------- 24..32 the lift
FLOAT = (("worker", 540, 900, 312, 0.74, 24, "delighted", "banzai"), ("corgi", 200, 520, 188, 1.0, 25, "joyful", ""), ("granny", 868, 500, 222, 0.52, 26, "happy", "cheeks"), ("cat", 205, 1230, 215, 0.52, 27, "joyful", "double_peace"),
         ("robot", 872, 1262, 222, 0.52, 28, "happy", "cheer"), ("child", 535, 1500, 205, 0.5, 29, "delighted", "banzai"), ("holstein", 545, 375, 172, 0.5, 30, "neutral", ""))


@v.scene(24, 32, "#bfe6f7")
def lift(s):
    a, D = s.at, s.duration
    down = keys((0, 0), (D, 1150, (0.3, 0.1, 0.5, 1)))
    town = Group("low", y=Beat(lambda t: 260 + down.value(t)), children=[look.town("tw", "#bfe6f7", y=1410, seed=4)])
    sky = [Rect("sky", x=540, y=960, w=W, h=H, fill="#bfe6f7")]
    puffs = [look.cloud(f"cl{k}", w, x=x, y=Beat(lambda t, y=y, q_=q_: y + down.value(t) * q_ - 500 * q_), opacity=0.95) for k, (x, y, w, q_) in enumerate(((160, 300, 420, 0.7), (930, 780, 360, 0.9), (240, 860, 300, 0.6), (820, -60, 520, 1.1), (180, -260, 380, 1.0)))]
    out = []
    for k, (name, x, y, r, size, b, mood, pose) in enumerate(FLOAT):
        t0 = a(b)
        come = keys((t0 - 0.42, 1500), (t0, 0, (0.15, 0.75, 0.3, 1))) if k else keys((0, 420), (0.7, 0, (0.15, 0.75, 0.3, 1)))
        grow = keys((t0 - 0.05, 0.86), (t0 + 0.1, 1.12, "out"), (t0 + 0.28, 0.97, "in_out"), (t0 + 0.42, 1, "in_out")) if k else keys((0, 2.0), (0.5, 1, (0.1, 0.7, 0.2, 1)))
        bob = Beat(lambda t, y=y, k=k, come=come: y + come.value(t) + 15 * math.sin(math.pi * t / BEAT / 2 + 1.3 * k))
        side = Beat(lambda t, x=x, k=k: x + 9 * math.sin(math.pi * t / BEAT / 4 + 2 * k))
        tilt = Beat(lambda t, k=k: 9 * math.sin(math.pi * t / BEAT / 4 + 1.7 * k))
        if name in look.CAST:
            who = look.who(name, f"f{k}", 0, 0, size, shadow=False).feel(mood).pose(pose)
            who.feel("surprised", at=a(31.5))
            half = 345 * size * (0.95 if name == "child" else 1)
        else:
            who = look.pet(f"f{k}", name, 0, 0, size, **({"extras": ("collar",), "accent": look.CORAL} if name == "corgi" else {"extras": ("bell",)})).feel(mood)
            if name == "corgi":
                who.walk(until=D, speed=500)
            half = {"corgi": 95, "holstein": 120}[name]
        inside = Group(f"in{k}", rotation=tilt, children=[Group(f"ic{k}", y=half, children=[who.element(D)])])
        out.append(Gate(f"bu{k}", x=side, y=bob, scale_x=grow, scale_y=grow, opacity=Beat(lambda t, t0=t0: float(t >= t0 - 0.43)), children=[look.soap(f"so{k}", r, inside=[inside])]))
        out.append(ring(f"rn{k}", t0, r=r * 1.35, color="#ffffff", dur=0.4, x=x, y=y))
    pigeon = look.bird("pig", "pigeon", -420, 1250, 2.6, air=True).fly(1500, 1040, 0.2 + a(28.6), a(32.2), land=False).feel("surprised", at=a(30))
    return [*sky, *puffs, town, *rising("bb", 16, seed=6, opacity=0.8, size=(8, 24)), *out, pigeon.element(D)]


# ----------------------------------------------------------------------------- 32..40 four situations
def opening(s, colour="#ffffff"):
    """The bubble of before bursts over the new page."""
    return [look.burst("pop1", 0.0, 330, colour, n=14, dur=0.3, x=540, y=880), look.burst("pop2", 0.02, 560, colour, n=18, dur=0.34, x=540, y=880)]


def entrance(e, at=0.0, box=None):
    return animate(e, pop(at=at - 0.1, dur=0.4), box=box)


@v.scene(32, 34, "#fbd3c8")
def champion(s):
    a, D = s.at, s.duration
    old = look.who("grandpa", "old", 0, 0, 1.75, held=look.gamepad("pad", 150)).feel("determined").feel("joyful", at=a(33)).pose("hold").pose("punch", at=a(33))
    sad = [look.who("teen", "sad", 0, 0, 1.12).feel("stern").feel("crying", at=a(33)).pose("type").pose("despair", at=a(33)), look.who("child", "kid", 0, 0, 1.2).feel("serious").feel("awestruck", at=a(33)).pose("clasp").pose("banzai", at=a(33))]
    cup = Group("cup", x=835, y=Beat(lambda t: 640 + 10 * math.sin(8 * t)), children=[entrance(look.trophy("tr", 210), a(33), (-105, -230, 105, 0))])
    return [look.stage("pg", "#fbd3c8", "#f0a99a", y=1460), rays("ry", x=560, y=900, n=14, turn=14, color="#ffffff", opacity=0.35, r=1500), Group("t", x=215, y=1530, children=[sad[0].element(D)]), Group("k", x=905, y=1560, children=[sad[1].element(D)]),
            Group("o", x=560, y=Beat(lambda t: 1620 - 60 * abs(math.sin(math.pi * (t - a(33)) / BEAT * 1.0)) * (t > a(33))), children=[old.element(D)]), look.fizz("can", 165, x=275, y=1760, tab=1.0), cup, confetti("cf", a(33), x=560, y=1200, n=40, dur=1.6, colors=("#f0b95a", "#2fb9ac", "#e8606a", "#ffffff")), *opening(s)]


@v.scene(34, 36, "#fdf3dd")
def office(s):
    a, D = s.at, s.duration
    cow = look.pet("cow", "holstein", 150, 1470, 1.5, extras=("glasses",)).feel("neutral").feel("happy", at=a(35))
    boss = look.who("boss", "bs", 930, 1530, 1.25, turn=-0.5).feel("surprised").feel("in_love", at=a(35)).pose("present").pose("like", at=a(35))
    tap = Beat(lambda t: 6 * math.exp(-((t - a(34.5)) % (BEAT / 4)) / 0.04) if t > a(34.5) else 0)
    straw = Path("straw", d="M0 0L-26 -150L-92 -178", fill=None, stroke="#e8606a", stroke_width=16)
    can = Group("cn", x=490, y=1258, children=[Group("st", x=-10, y=-215, children=[straw]), look.fizz("can", 130, tab=1.0)])
    pile = []                                                                   # every key that it presses is a page that is done
    for k, b in enumerate((34.5, 34.75, 35, 35.25, 35.5, 35.75)):
        land, y = a(b), 1262 - 44 * k
        drop = keys((land - 0.1, -260), (land, 0, "in"), (land + 0.05, 5), (land + 0.1, 0))
        leaf = [Rect(f"pa{k}{n}", x=(-1) ** (n + k) * 5, y=-11 * n, w=168, h=11, r=2, fill="#ffffff" if n % 2 else "#e3e8ec", stroke="#c3cbd1", stroke_width=2) for n in range(4)]
        pile.append(Gate(f"pl{k}", x=690, y=Beat(lambda t, y=y, drop=drop: y + drop.value(t)), opacity=Beat(lambda t, land=land: float(t >= land - 0.1)), children=leaf))
    return [look.room("rm", y=1440), cow.element(D), boss.element(D), look.desk("dk", 800, x=400, y=1540), Group("lp", x=215, y=Beat(lambda t: 1260 + tap.value(t)), children=[look.laptop("pc", 270, back=True)]), can, *pile,
            look.plant("pl", 170, x=1000, y=1720), *opening(s, look.MINT)]


@v.scene(36, 38, look.LILAC)
def plugged(s):
    a, D = s.at, s.duration
    bot = look.who("robot", "bot", 0, 0, 1.75).feel("tired").feel("dazzled", at=a(37)).pose("rest").pose("cheer", at=a(37)).pose("guts", at=a(37.5))
    hop = lambda t: 90 * abs(math.sin(math.pi * (t - a(37)) / BEAT * 2)) if t > a(37) else 0.0

    def cable(t, u):
        p0, p1, p2, p3 = (252, 1176), (270, 690), (560, 1560), (668, 1232 - hop(t))
        w = ((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u**3)
        return tuple(sum(k * p[i] for k, p in zip(w, (p0, p1, p2, p3), strict=True)) for i in (0, 1))

    wire = lambda t: f"M252 1176C270 690 560 1560 668 {1232 - hop(t):.1f}"
    pulse = []
    for k in range(5):
        def at(t, k=k):
            return cable(t, ((t - a(36.5)) / BEAT + k / 5) % 1)
        pulse.append(Gate(f"pu{k}", x=Beat(lambda t, at=at: at(t)[0]), y=Beat(lambda t, at=at: at(t)[1]), opacity=Beat(lambda t: float(t >= a(36.5))), children=[Ellipse(f"pe{k}", rx=17, fill=look.COLA)]))
    jump = Beat(lambda t: 1640 - hop(t))
    plug = Group("plug", x=690, y=Beat(lambda t: 1232 - hop(t)), children=[Rect("pl1", w=62, h=50, r=12, fill="#4c5560"), Rect("pl2", x=-6, w=10, h=50, fill="#8d99a6")])
    lit = [sparks("z1", a(37), color="#ffe27a", reach=520, n=18, x=700, y=1050), sparks("z2", a(37.5), color="#ffffff", reach=420, n=14, x=700, y=1050)]
    return [look.stage("pg", look.LILAC, "#b9a4d8", y=1480), rays("ry", x=700, y=1050, n=14, turn=14, color="#ffffff", opacity=keys((a(37) - 0.03, 0), (a(37), 0.45)), r=1500), Group("r", x=700, y=jump, children=[bot.element(D)]),
            Path("wire", d=Outline(wire), fill=None, stroke="#4c5560", stroke_width=20), Path("wire2", d=Outline(wire), fill=None, stroke="#8d99a6", stroke_width=8), *pulse, plug, look.fizz("can", 300, x=290, y=1700, tab=1.0), *lit, *opening(s)]


@v.scene(38, 40, "#cfeef0")
def parade(s):
    D = s.duration
    row, speed = [], 330
    for k, (breed, size) in enumerate((("duck", 3.0), ("duck", 3.0), ("mallard", 3.0), ("chick", 4.4))):
        x0 = 860 - 320 * k
        d = look.bird(f"du{k}", breed, 0, 0, size).walk(until=D, speed=speed)
        bob = Beat(lambda t, k=k: -10 * abs(math.sin(math.pi * t / BEAT * 2 + 0.4 * k)))
        hop = Beat(lambda t, k=k: 5 * math.sin(math.pi * t / BEAT * 2 + 0.4 * k))
        hx, hy, cw = HEAD[breed]
        row.append(Group(f"dg{k}", x=Beat(lambda t, x0=x0: x0 - 90 + 200 * t / D), y=1430 + 26 * (k % 2), children=[d.element(D), Group(f"cg{k}", x=hx, y=Beat(lambda t, bob=bob, hy=hy: hy + bob.value(t)), rotation=hop, children=[look.fizz(f"cn{k}", cw, drops=False) if cw > 90 else look.mini(f"cn{k}", cw)])]))
    grass = [Rect("gr", x=540, y=1660, w=W, h=520, fill="#a9d58f"), Path("hl", d="M0 1400Q270 1240 560 1390T1080 1360V1500H0Z", fill="#bfe3a4")]
    tufts = [Path(f"tf{k}", d="M-14 0l-7 -30M0 0v-38M14 0l7 -30", fill=None, stroke="#7fb56a", stroke_width=8, x=Beat(lambda t, k=k: (k * 263 - speed * t) % 1300 - 110), y=1530 + (k * 97) % 330) for k in range(9)]
    return [Rect("pg", x=540, y=960, w=W, h=H, fill="#cfeef0"), look.sun("sn", 260, x=200, y=430), look.cloud("c1", 380, x=760, y=480), look.cloud("c2", 260, x=420, y=720), *grass, *tufts, *row, *opening(s)]


HEAD = {"duck": (158, -384, 104), "mallard": (158, -388, 104), "chick": (30, -150, 62)}                 # top of the head of each bird, from its feet, and the width of its can


# ----------------------------------------------------------------------------- 40..48 the glass
@v.scene(40, 48, "#fbe9c6")
def glass(s):
    a, D = s.at, s.duration
    X, Y, GW, GH = 540, 1660, 700, 1190
    level = 0.8
    g = Glass("gl", GW, GH, look.COLA, foam=look.FOAM, bubbles=26, glass="#8ccbd8", x=X, y=Y).pour(a(40) + 0.1, BEAT * 3.3, level)
    wet = []
    for k, (b, x, r) in enumerate(((44, -190, -12), (45, 185, 10), (46, 0, 20))):
        g.drop(look.ice(f"ic{k}", 190, rotation=r), a(b), x, deep=26)
        wet += drops(f"dp{k}_", a(b), X + x, 700, n=16, power=1150, colours=(look.COLA, "#8f5439"), seed=k + 2, spread=110, r=(9, 24))
    duck = look.bird("dk", "duck", 0, 0, 1.9, shadow=False).feel("neutral").feel("joyful", at=a(47)).swim()
    g.drop(Group("dg", x=-40, y=40, children=[duck.element(D)]), a(47), 60, deep=-30, spin=0, power=0.7)
    lean_ = Beat(lambda t: 6 + 2.0 * math.exp(-2 * ((t - a(44)) % BEAT)) * math.sin(20 * t) if t > a(44) else 6)
    straw = Group("sw", x=X + 60, y=Y - 60, rotation=lean_, children=[Path("sw1", d="M0 0V-1330L150 -1400", fill=None, stroke="#e8606a", stroke_width=44), Path("sw2", d="".join(f"M-22 {-y}L22 {-y - 34}" for y in range(40, 1300, 110)), fill=None, stroke="#fff4dc", stroke_width=20)])
    people = []
    for k, (name, x, size) in enumerate((("child", 130, 0.95), ("worker", 965, 0.95), ("cat", 300, 0.72), ("granny", 805, 0.78))):
        p = look.who(name, f"p{k}", 0, 0, size, turn=0.4 if x < 540 else -0.4).feel("awestruck").feel("joyful", at=a(44)).pose("clasp" if k % 2 else "rest")
        for j, b in enumerate(range(44, 48)):
            p.pose(("banzai", "guts")[(j + k) % 2], at=a(b))
        up = Beat(lambda t, k=k: -70 * abs(math.sin(math.pi * (t - a(44)) / BEAT)) if t > a(44) else 0.0)
        people.append(Group(f"pg{k}", x=x, y=Beat(lambda t, up=up, k=k: 1800 + (0, 0, 60, 60)[k] + up.value(t)), children=[p.element(D)]))
    strain = lambda t: max(0.0, (t - a(46)) / (a(48) - a(46)))
    tremble = Beat(lambda t: 13 * strain(t) * math.sin(60 * t))
    push = Beat(lambda t: 1 + 0.12 * strain(t) ** 2)
    glow = [Ellipse("hl", x=X, y=1060, rx=640, fill="#fff7e2")]
    inner = [e for e in rising("bb", 24, seed=11, colour="#ffffff", at=a(46), speed=(500, 900), size=(10, 46))]
    return [Rect("pg", x=540, y=960, w=W, h=H, fill="#fbe9c6"), rays("ry", x=X, y=1060, n=16, turn=8, color="#fbd29a", opacity=0.5, r=1700), *glow, Rect("tb", x=540, y=1800, w=W, h=300, fill="#f0b98a"), Rect("tl", x=540, y=1652, w=W, h=12, fill="#d9976a"),
            around("cam", push, X, 1100, [Group("tr", x=tremble, children=[Ellipse("sh", x=X, y=Y + 4, rx=330, ry=26, fill="#4a4048", opacity=0.18), straw, g, *wet]), *people]), *inner]


# ----------------------------------------------------------------------------- 48..52 the party
def dancer(name, id, size, steps, D, every=BEAT, mood=("joyful", "delighted"), half=None):
    p = look.who(name, id, 0, 0, size).dance(beat=BEAT)
    for j in range(math.ceil(D / every)):
        p.pose(steps[j % len(steps)], at=j * every)
        p.feel(mood[j % len(mood)], at=j * every)
    return p.element(D)


@v.scene(48, 52, look.CORAL)
def party(s):
    a, D = s.at, s.duration
    beats = [a(b) for b in range(48, 52)]
    page = wipes("pg", s, [(48, look.CORAL), (49, look.SUNNY), (50, look.PALE), (51, look.LILAC)], y=1000, r=1400)
    big = Group("hero", x=540, y=1370, rotation=Beat(lambda t: 7 * math.sin(math.pi * t / BEAT)), scale_x=kick(beats, 0.05), scale_y=Beat(lambda t: 1 - 0.08 * math.exp(-(t % BEAT) / 0.1)), children=[look.fizz("can", 560, tab=1.0), jet("jt", -73, -978, -73, -1700, 62, 120, -1.0, s, look.COLA)[0], foam("lip", -80, -985, 92)])
    crowd = []
    for k, (name, x, y, size, steps) in enumerate((("granny", 150, 1560, 0.92, ("cheeks", "double_peace")), ("robot", 925, 1560, 0.9, ("cheer", "hips")), ("grandpa", 335, 1610, 0.92, ("peace", "punch")), ("boss", 745, 1610, 0.92, ("guts", "banzai")),
                                                   ("cat", 185, 1810, 0.98, ("banzai", "guts")), ("child", 895, 1810, 1.0, ("double_peace", "banzai")), ("worker", 540, 1820, 1.08, ("banzai", "punch", "cheer", "double_peace")))):
        jump = Beat(lambda t, y=y, k=k: y - 62 * abs(math.sin(math.pi * t / BEAT + (0 if k % 2 else 0.0))))
        crowd.append(Group(f"cg{k}", x=x, y=jump, children=[dancer(name, f"c{k}", size, steps, D)]))
    pet = look.pet("dog", "corgi", 0, 0, 1.3, extras=("collar",), accent=look.CORAL).feel("joyful").beg()
    shake = Group("punch", x=540, y=960, scale_x=kick(beats, 0.045), scale_y=kick(beats, 0.045), children=[Group("pin", x=-540, y=-960, children=[
        rays("ry", x=540, y=900, n=16, turn=26, color="#ffffff", opacity=0.42, r=1700), Ellipse("fl", x=540, y=1800, rx=1000, ry=370, fill="#ffffff", opacity=0.4), big, *crowd[:4], Group("dg", x=722, y=1880, children=[pet.element(D)]), *crowd[4:]])])
    papers = [confetti(f"cf{k}", a(b), x=x, y=1950, n=44, power=7500, dur=2.2, size=30, spread=46, angle=ang, seed=k + 1, colors=("#2fb9ac", "#e8606a", "#fbe08c", "#ffffff", "#a78bc4")) for k, (b, x, ang) in enumerate(((48, 60, -72), (48, 1020, -108), (50, 60, -72), (50, 1020, -108)))]
    return [*page, *rising("bb", 16, seed=5), shake, *papers, Rect("white", x=540, y=960, w=W, h=H, fill="#ffffff", opacity=keys((0, 0.75), (0.15, 0, "out")))]


# ----------------------------------------------------------------------------- 52..56 one, two, four, eight
CELLS = (("worker", look.MINT, ("banzai", "guts")), ("cat", look.SUNNY, ("double_peace", "cheeks")), ("granny", look.CORAL, ("peace", "cheer")), ("robot", "#a9dcee", ("cheer", "guts")),
         ("child", "#c9e3a8", ("banzai", "double_peace")), ("grandpa", look.LILAC, ("punch", "peace")), ("boss", look.ORANGE, ("guts", "like")), ("", look.PALE, ()))


def cell(id, k, w, h, x, y, D, t0):
    """A page with somebody who dances, w x h, around (x, y)."""
    name, colour, steps = CELLS[k]
    z = min(w / 520, h / 640)
    inside = [Rect(f"{id}_p", w=w, h=h, fill=colour), rays(f"{id}_r", n=12, turn=40, color="#ffffff", opacity=0.35, r=math.hypot(w, h) / 2 + 20)]
    bounce = Beat(lambda t: -34 * z * abs(math.sin(math.pi * t / BEAT * 2)))
    if name:
        inside.append(Group(f"{id}_g", y=Beat(lambda t: h / 2 + 130 * z + bounce.value(t)), children=[dancer(name, f"{id}_w", 0.98 * z, steps, D, BEAT / 2)]))
    else:
        inside.append(Group(f"{id}_g", y=Beat(lambda t: 250 * z + bounce.value(t)), rotation=Beat(lambda t: 12 * math.sin(math.pi * t / BEAT * 2)), children=[look.fizz(f"{id}_c", 265 * z, tab=0.0)]))
    grow = keys((0, 1.12), (0.12, 1, "out"))
    return Group(id, x=x, y=y, clip=Rect(f"{id}_k", w=w - 8, h=h - 8), children=[Group(f"{id}_z", scale_x=grow, scale_y=grow, children=inside)])


def division(cells, w, h):
    def scene(s):
        return [Rect("pg", x=540, y=960, w=W, h=H, fill="#ffffff"), *[cell(f"c{n}", k, w, h, x, y, s.duration, 0) for n, (k, x, y) in enumerate(cells)]]
    return scene


v.scene(52, 53, "#ffffff")(division([(0, 540, 960)], 1088, 1928))
v.scene(53, 54, "#ffffff")(division([(1, 540, 480), (2, 540, 1440)], 1088, 964))
v.scene(54, 55, "#ffffff")(division([(3, 270, 480), (4, 810, 480), (7, 270, 1440), (0, 810, 1440)], 544, 964))
v.scene(55, 56, "#ffffff")(division([(k, 270 + 540 * (n % 2), 240 + 480 * (n // 2)) for n, k in enumerate((0, 1, 2, 7, 4, 3, 5, 6))], 544, 484))


# ----------------------------------------------------------------------------- 56..64 the can again, and the way back to the street
@v.scene(56, 64, "#fbe08c")
def home(s):
    jolt = shiver([0.0], 24)
    return [Group("jolt", y=jolt, children=[retimed(street(), lambda t: t + ZERO - s.duration)]), window("early", 0, 0.5, *drops("dr", 0.0, 540, 1450, n=26, power=1900, colours=(look.COLA, look.FOAM, "#d9f3fb"), seed=4, spread=170, r=(10, 26))),
            Rect("white", x=540, y=960, w=W, h=H, fill="#ffffff", opacity=keys((0, 0.8), (0.16, 0, "out")))]

