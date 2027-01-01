"""An advertisement of 18.7 s without a voice: ÑAMBURGO, an invented brand, sells a burger with a drink at half price. Red, yellow and white take turns on the beat, on a song composed in this file. Skill: vf-promo.

    python -m vectorframes preview examples/promo.py --count 32
    python -m vectorframes dissect examples/promo.py                                  # where nothing strikes, before rendering
    python -m vectorframes song --over examples/promo.py --level 0.85 -o /tmp/promo/mix.m4a        # the song of this film and every strike over it; the film finds it
    python -m vectorframes render examples/promo.py --parts -o /tmp/promo/film.mp4

To make another: change the brand, the offer and the colours (below), the product, and TUNE. One idea per scene: hunger, the product built, the drink, both together, the price, the brand.
"""

import dataclasses
import math
from pathlib import Path as File

from vectorframes import Composition, Ellipse, Group, Rect, Scene, Text
from vectorframes.animation import Fn, keys
from vectorframes.composition import Audio
from vectorframes.elastic import Stop, bouncy_text, groove, perform
from vectorframes.irasuto_drinks import ice
from vectorframes.kinetic import Hit, backdrop, flip, handheld, heard, join, punch_in
from vectorframes.lyric import Cuts, word
from vectorframes.particles import confetti, ring, sparks
from vectorframes.promo import bites, burger, marquee, price, seal
from vectorframes.pulse import Clock, Song
from vectorframes.pulse.song import STYLES
from vectorframes.tricks import Glass

RED, YELLOW, WHITE, CREAM, COLA = "#e1251b", "#ffc21a", "#ffffff", "#ffe59a", "#5a1f12"
BRAND, BEFORE, NOW, OFF, WHEN = "ÑAMBURGO", "$9.980", "$4.990", "-50%", "SOLO ESTE FINDE"      # the percentage is true: 4.990 is half of 9.980

# ----------------------------------------------------------------------------- the song: 128.6 bpm, so that a beat is 14 frames exactly
ck = Clock(1800 / 14, 10)
B = ck.beat
TUNE = ((0, 7, 0.5), (0.75, 9, 0.5), (1.5, 11, 1), (3, 9, 0.5), (3.5, 7, 0.5), (4, 9, 0.5), (4.75, 11, 0.5), (5.5, 12, 1), (7, 11, 0.75),
        (8, 12, 0.5), (8.75, 11, 0.5), (9.5, 9, 1), (11, 7, 0.5), (11.5, 9, 0.5), (12, 11, 0.5), (12.75, 9, 0.5), (13.5, 8, 0.5), (14, 7, 1.75))
REPLY = ((2.5, 14, 0.25), (2.75, 16, 0.25), (6.5, 16, 0.25), (6.75, 18, 0.25), (10.5, 17, 0.25), (10.75, 16, 0.25), (15.5, 14, 0.25))
groovy = dataclasses.replace(STYLES["arcade"], chords=(0, 5, 3, 4), seventh=True, voices=("pad", "bass_pluck", "pluck", "brass", "bell"), kick="x...x...x...x..o", snare="....x.......x...", hat="..O...O...O...Ox", clap=True,
                             bass="0.....7...7...4.", stab="..x..x....x..x..", stab_voice="piano", lead=TUNE, phrase=4, tune="key", answer=REPLY, answer_voice="marimba")
song = Song(ck, groovy, [(0, "kick bass hat pad stab"), (1, "kick snare hat bass stab pad arp"), (3, "kick snare hat bass arp pad bell"), (4.5, "pad bass kick arp"), (5, "kick snare hat bass stab arp pad"), (5.5, "pad bass hat arp"),
                         (6.5, "all", {"lead_double": "super"})], root=98, builds=[(18, 2), (24, 2)], stops=[(25.5, 0.5)], front=2)

c = Cuts.on_clock(ck, [0, 4, 12, 18, 22, 30, 40])
on = lambda *beats: [round(b * B, 3) for b in beats]                                     # beats of a scene, in its seconds


def title(id: str, text: str, a: float, b: float | None, color: str, *, y: float = 470, h: float = 330, w: float = 860, by: str = "over", shape: str = "flat"):
    """A word of a scene, from beat a to beat b."""
    return word(id, text, a * B, x=540, y=y, w=w, h=h, by=by, shape=shape, fill=color, leave=None if b is None else b * B - 0.11)


def drink(id: str, w: float, x: float = 0, y: float = 0, pour: tuple[float, float] | None = None, cubes: tuple = (), straw: float | None = None) -> Group:
    """The glass of cola, full or being filled: pour (second, seconds), cubes (seconds in which ice falls), straw (the second in which it enters)."""
    glass = Glass(f"{id}g", w, w * 1.75, COLA, foam="#f0d3a8", glass="#ffffff", bubbles=14, full=0 if pour else 0.86)
    if pour:
        glass.pour(*pour, 0.86)
    for k, at in enumerate(cubes):
        glass.drop(ice(f"{id}i{k}", w * 0.27), at, (-0.22, 0.24, 0.0)[k] * w, deep=w * 0.05)
    tube = Group(f"{id}t", x=w * 0.2, y=-w * 1.35 if straw is None else keys((straw - 0.2, -w * 5), (straw, -w * 1.35, "in"), (straw + 0.08, -w * 1.42, "out"), (straw + 0.2, -w * 1.35, "in_out")), rotation=12, children=[
        Rect(f"{id}t0", w=w * 0.1, h=w * 1.7, r=w * 0.03, fill=WHITE), *(Rect(f"{id}t{k + 1}", y=(-0.68 + 0.27 * k) * w, w=w * 0.1, h=w * 0.12, fill="#ff6a3c") for k in range(6))])
    label = Group(f"{id}l", y=-w * 0.72, children=[Ellipse(f"{id}l0", rx=w * 0.29, fill=RED, stroke=WHITE, stroke_width=w * 0.022), Text(f"{id}l1", text=BRAND[0], size=w * 0.38, weight=900, family="Inter", fill=YELLOW, y=w * 0.02)])
    g = Group(id, x=x, y=y, children=[tube, glass, label])
    return heard(g, *(Hit(t, "glass", gain=0.9) for t in cubes), *([Hit(straw, "pop")] if straw is not None else []), *([Hit(pour[0], "roll", gain=0.5, dur=pour[1])] if pour else []))


# 0 — hunger: the word itself is eaten
s0 = Scene("hambre", c.long(0), RED, [
    title("w0", "¿HAMBRE?", -0.6, None, YELLOW, y=800, h=760, w=900, shape="belly"),
    bites("b0", [(1.5 * B, 930, 560, 205), (2.5 * B, 170, 1010, 225), (3.1 * B, 640, 1080, 190)], RED, crumb=(YELLOW, CREAM))])

# 1 — the product, built: a layer on each beat, and the place changes colour with it
names = [("PAN", RED), ("CARNE", WHITE), ("QUESO", YELLOW), ("TOMATE", RED), ("LECHUGA", RED)]
s1 = Scene("capas", c.long(1), YELLOW, [
    backdrop("b1", "burst", color=CREAM, opacity=0.4, y=1100, speed=2),
    *(title(f"w1{k}", text, k + 1, k + 2, color, by=("over", "slab")[k % 2]) for k, (text, color) in enumerate(names)), title("w15", "¡ÑAM!", 6, None, RED, y=520, h=340, by="burst"),
    ring("r1", 6 * B, r=900, color=WHITE, x=540, y=1000),
    burger("u1", 850, x=540, y=1450, lands=on(1, 2, 3, 4, 5, 6), apart=keys((6.6 * B, 0), (7 * B, 0.24, "out"), (7.5 * B, 0, "in")))])

# 2 — the drink
s2 = Scene("bebida", c.long(2), RED, [
    backdrop("b2", "stripes", color="#ff4a35", opacity=0.55),
    drink("d2", 480, 540, 1500, pour=(0.35 * B, 2.3 * B), cubes=tuple(on(3, 3.5, 4)), straw=4.75 * B),
    title("w20", "+ BEBIDA", 0.5, 3, WHITE), title("w21", "¡HELADA!", 3, None, YELLOW, by="burst")])

# 3 — both, and they meet
meet = 2 * B
s3 = Scene("combo", c.long(3), WHITE, [
    backdrop("b3", "burst", color=YELLOW, opacity=0.9, y=1150, speed=3),
    title("w3", "COMBO", 2, None, RED, h=430, by="burst"),
    perform(burger("u3", 560), Stop(0, -500, 1400), Stop(0.9 * B, 300, 1400, arc=260, dur=0.3, sound="thump"), Stop(meet, 372, 1400, arc=200, dur=0.34, sound="slam")),
    perform(drink("d3", 300), Stop(0, 1500, 1400), Stop(1.3 * B, 880, 1400, arc=260, dur=0.3, sound="thump"), Stop(meet, 800, 1400, arc=200, dur=0.34, sound=None)),
    sparks("k3", meet, n=22, reach=620, color=RED, core=YELLOW, dur=0.5, x=640, y=1150)])

# 4 — the price: it is read, crossed out, and thrown down
low = 4 * B
s4 = Scene("precio", c.long(4), WHITE, [
    backdrop("b4", "burst", color="#ff5a40", opacity=0.34, y=700, speed=2),
    burger("u4", 470, x=390, y=1640), drink("d4", 250, 770, 1640),
    price("p4", BEFORE, NOW, at=0.5 * B, cut=2 * B, now=low, size=350, y=700, ink=RED, line=YELLOW, hot=YELLOW, width=860),
    *(Group(f"cg{k}", x=x, y=1750, children=[confetti(f"cf{k}", low, colors=(YELLOW, WHITE, CREAM), n=34, angle=a, seed=k, power=2700)]) for k, (x, a) in enumerate(((60, -68), (1020, -112)))),
    seal("e4", [OFF, "EN TU COMBO"], 5.5 * B, r=225, color=YELLOW, ink=RED, x=540, y=1045, beats=on(6, 7))])

# 5 — who, what, how much, until when
beats5 = on(*range(2, 10))
letters5 = bouncy_text("t5", BRAND[:-1], 0.5 * B, by="jump", size=168, width=690, x=455, y=400, fill=RED, total=0.3)
s5 = Scene("marca", c.long(5), YELLOW, [
    backdrop("b5", "burst", color=WHITE, opacity=0.3, y=1150),
    marquee("m5b", "HAMBURGUESA + BEBIDA", 1765, h=120, angle=4, speed=-300, color=WHITE, ink=RED, at=1.5 * B),
    letters5, burger("o5", 156, x=886, y=462, lands=[B + 0.04 * k for k in range(6)], high=500),                                             # the O of the name is the product
    title("p5", NOW, 2, None, RED, y=630, h=260, w=800, by="burst"),
    Group("until", x=540, y=850, children=[Rect("un0", w=470, h=82, r=41, fill=RED), Text("un1", text=WHEN, size=46, weight=900, family="Inter", fill=WHITE)]).scale(Fn(lambda t: keys((2.9 * B, 0), (3.3 * B, 1, "punch")).value(t) * (1 + 0.05 * sum(math.exp(-8 * (t - b)) for b in beats5 if 0 <= t - b < 0.6)))),
    groove(Group("g5u", x=370, y=1470, children=[burger("u5", 590)]), beats5, x=370, y=1470, much=0.8, swing=0.6),
    groove(drink("d5", 290, 805, 1470), beats5, x=805, y=1470, much=0.8, swing=-0.7),
    seal("e5", [OFF], 4 * B, r=135, color=RED, x=212, y=985, beats=beats5[3:]),
    marquee("m5a", "LLEVA EL COMBO", 1600, h=120, angle=-4, speed=300, color=RED, ink=WHITE, at=B),
    Text("fict", text="Marca y promoción ficticias", x=540, y=1513, size=27, weight=700, family="Inter", fill="#8a4a00")])

flip(s1, (2 * B, RED), (4 * B, WHITE), (6 * B, YELLOW))
flip(s4, (low, RED))
punch_in(s1, (2 * B, 1.12, 540, 900), (3 * B, 1), (6 * B, 1.1, 540, 950), (7.4 * B, 1))
punch_in(s4, (2 * B, 1.1, 540, 700), (low, 1))
for s, kicks in ((s0, on(0, 1, 1.5, 2.5, 3.1)), (s2, on(1, 2, 3, 4, 5)), (s5, beats5)):
    handheld(s, kicks=kicks, kick=0.025, push=0.04)
composition = Composition(scenes=join([s0, s1, s2, s3, s4, s5], "goo:up", "whip:left", "zoom:540,1000", "wipe", "flood:540,1045"), shutter=0.6, title=BRAND)
if (sound := File("/tmp/promo/mix.m4a")).is_file():                            # its mix, once it has been made: it is not kept in the repository
    composition.audio = Audio(str(sound))
