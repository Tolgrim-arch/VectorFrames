"""Half a minute with the library of movement in use: ready movements, 3D camera, shaders, bones, strokes and tricks, cut on the beat (120 bpm).
    python -m vectorframes preview examples/motion_reel.py --count 40
    python examples/motion_reel.py                                   # its music and effects, in examples/build
    python -m vectorframes render examples/motion_reel.py -o reel.mp4"""

from pathlib import Path as File

from vectorframes import (
    Anim,
    Audio,
    Camera3D,
    Composition,
    Deform,
    Ellipse,
    Gradient,
    Group,
    Key,
    Path,
    Rect,
    Rig,
    Scene,
    Shader,
    Text,
    animate,
    keys,
)
from vectorframes.bigtools import part
from vectorframes.deform import squash, wave
from vectorframes.moves import breathe, drop, headbop, heartbeat, hop, pop, slam, stretch_in, swoosh, tada, wiggle
from vectorframes.particles import confetti, rays
from vectorframes.shaders import Blend, Shine, bloom, flicker, glitch, neon, vignette
from vectorframes.strokes import arrow, mark, sparkle
from vectorframes.tricks import Glass, Liquid, bars, iris, shatter, splash, zipper

W, H, BPM = 1080, 1920, 120
INK, PAPER, RED, GOLD, TEAL, NIGHT = "#22304a", "#f5efe2", "#d9553f", "#f2c14e", "#8fc1b5", "#12162e"
scenes: list[Scene] = []
says = lambda id, text, y, size, fill="#ffffff", x=540, **kw: Text(id, text=text, x=x, y=y, size=size, fill=fill, weight=900, **kw)


def scene(id, dur, background, *els):
    scenes.append(Scene(id, dur, background=background, elements=list(els)))


# 1. two words that hit and a radio that lives to the beat -----------------------------------------------------------------
def radio(k, screen):
    cone = lambda n, x: Group(f"{k}c{n}", x=x, children=[Ellipse(f"{k}e{n}", rx=112, fill="#10182b"), animate(Group(f"{k}i{n}", children=[Ellipse(f"{k}b{n}", rx=86, fill="#5b6b86"), Ellipse(f"{k}m{n}", rx=66, fill="#2c3a55"), Ellipse(f"{k}d{n}", rx=28, fill=GOLD)]), heartbeat(bpm=BPM, amount=0.22))])
    return Group(k, children=[Path(f"{k}h", d="M-190 -170V-215Q-190 -250 -155 -250H155Q190 -250 190 -215V-170", fill=None, stroke=INK, stroke_width=26), Rect(f"{k}x", w=640, h=350, r=44, fill=INK), Rect(f"{k}t", y=-135, w=560, h=40, r=20, fill="#3d5078"),
                              *(Rect(f"{k}k{n}", x=-230 + 52 * n, y=-135, w=30, h=20, r=6, fill=RED if n == 0 else GOLD) for n in range(4)), Rect(f"{k}w", y=-20, w=150, h=96, r=14, fill=screen), *(Ellipse(f"{k}r{s}", x=36 * s, y=-20, rx=20, fill=INK) for s in (-1, 1)), cone(0, -205), cone(1, 205)])


notes = [Group(f"np{k}", x=x, y=y, children=[animate(Path(f"note{k}", d="M-22 40A24 18 0 1 1 -2 24V-60L46 -74V22A24 18 0 1 1 26 8V-40L-2 -32Z", fill=c), pop(at=t), wiggle(speed=1.6, amount=2, seed=k + 1))], scale_x=1.5, scale_y=1.5)
         for k, (x, y, t, c) in enumerate(((150, 1010, 1.5, RED), (930, 960, 1.75, "#ffffff"), (950, 1290, 2.0, RED), (120, 1330, 2.25, "#ffffff")))]
scene("dale", 3.0, GOLD, rays("sun", x=540, y=1290, r=1700, color="#ffffff", n=16, turn=13, opacity=0.22),
      Ellipse("shade", x=540, y=1500, rx=360, ry=30, fill="#c9962c"), Group("rp", x=540, y=1310, children=[animate(radio("radio", TEAL), drop(at=0.1, dur=0.38, height=1500), headbop(bpm=BPM, amount=1.5, at=1.0))]), *notes,
      Group("w1", x=540, y=430, children=[animate(says("dale", "DALE", 0, 330, INK, 0), slam(at=0.5), headbop(bpm=BPM, amount=0.6, at=1.5))]), Group("w2", x=540, y=750, children=[animate(says("vida", "VIDA", 0, 350, "#ffffff", 0), slam(at=1.0, turn=6), headbop(bpm=BPM, amount=0.6, at=1.5, offset=0.5))]),
      mark((130, 590, 950, 910), "burst", at=1.02, color=RED, width=20, leave=1.6, id="boom"))

# 2. a flight -------------------------------------------------------------------------------------------------------------
D = 4.5
cam = Camera3D("cam", lens=950, fog=("#141033", 1100, 5200))
cam.floor("grid", 1500, "#c65bff", field="#1d1547", long=9000)
for k in range(14):
    tall = 520 + 260 * (k * 5 % 4)
    cam.box(f"tower{k}", 260, tall, 260, ("#3a5bd9", "#e2557f", "#2aa6a0", "#f2a33c")[k % 4], x=540 + (-1 if k % 2 else 1) * (640 + 110 * (k % 3)), y=1500 - tall / 2, z=300 + 430 * k)
cam.letters("deep", "3D", 620, 150, "#ffffff", "#ff4f8b", x=540, y=820, z=2300)
ask = {f: [says(f"q_{f}", "?", 8, 220, "#7a4d00", 0)] for f in ("front", "back", "left", "right")}
cam.box("dice", 280, 280, 280, GOLD, ask, x=900, y=keys(*((0.5 * i / 2, 1340 if i % 2 == 0 else 1200, "out" if i % 2 else "in") for i in range(20))), z=1500, ry=keys((0, 0), (D, 540, "linear")))
cam.to(0.0, 1.5, z=1250, ry=-16, rx=-6, ease="in_out").whip(1.5, 0.5, z=1650, ry=34, x=-60).to(2.05, 1.4, z=1800, ry=-30, rx=-12, x=40, ease="in_out").whip(3.5, 0.5, z=2150, ry=0, rx=0, x=0).shake(2.0, 0.7).shake(4.0, 1.0)
scene("vuelo", D, "#141033", cam.element(D))

# 3. bones and jelly ------------------------------------------------------------------------------------------------------
D = 3.5
up = Anim([Key(0, 0)] + [Key(0.25 * i, 1.0 if i % 2 else 0.0, "in_out") for i in range(1, 15)])
arms = []
for side, nm in ((-1, "l"), (1, "r")):
    skin = [Path(f"arm_{nm}", d=f"M{side * 150} -30C{side * 260} -40 {side * 380} -34 {side * 470} -24V24C{side * 380} 34 {side * 260} 40 {side * 150} 30Z", fill="#e0703f"), Ellipse(f"hand_{nm}", x=side * 480, rx=58, fill="#e0703f"),
            *(Ellipse(f"thumb_{nm}{f}", x=side * (505 + 22 * (f != 1)), y=-44 + 44 * f, rx=24, fill="#e0703f") for f in range(3))]
    lift = Anim([Key(q.t, (-300 if side < 0 else -120) + (180 if side < 0 else -200) * q.value, q.ease) for q in up.keys])
    arms.append(Rig(f"rig_{nm}", skin, {"up": ((side * 150, 0), (side * 310, 0)), "low": ((side * 310, 0), (side * 480, 0), "up")}).reach(("up", "low"), side * 380, lift, bend=-side))
body = [Path("body", d="M-230 660C-260 260 -250 -40 -200 -180C-150 -320 150 -320 200 -180C250 -40 260 260 230 660Z", fill="#f0854f"), Path("belly", d="M-140 660C-150 320 -130 180 0 170C130 180 150 320 140 660Z", fill="#ffd9a8"),
        *(Ellipse(f"eye{s}", x=78 * s, y=-120, rx=58, ry=64, fill="#ffffff") for s in (-1, 1)), *(Ellipse(f"pup{s}", x=Anim([Key(q.t, 78 * s - 18 + 36 * q.value, q.ease) for q in up.keys]), y=-116, rx=24, ry=30, fill=INK) for s in (-1, 1)),
        Path("grin", d="M-80 10Q0 90 80 10Q0 40 -80 10Z", fill=INK), Path("tooth", d="M-26 24L-14 52L2 30Z", fill="#ffffff"),
        Path("band", d="M-206 -130C-220 -400 220 -400 206 -130", fill=None, stroke=INK, stroke_width=34), *(Rect(f"cup{s}", x=214 * s, y=-100, w=74, h=150, r=34, fill=RED) for s in (-1, 1))]
beast = Deform("beast", body, squash(Anim([Key(q.t, 0.13 * (1 - q.value) - 0.05, q.ease) for q in up.keys]), "bottom"))
title = [Group(f"lp{k}", x=150 + 156 * k, y=360, children=[animate(says(f"l{k}", c, 0, 196, "#ffffff", 0), drop(at=0.08 + 0.06 * k, dur=0.3, height=700), hop(at=1.5 + 0.09 * k, height=120, dur=0.5))]) for k, c in enumerate("HUESOS")]
scene("huesos", D, TEAL, Deform("flag", [Rect(f"stripe{k}", x=540, y=720 + 130 * k, w=1500, h=66, fill="#9fcdc2") for k in range(10)], wave(30, 700, 0.5)), *title,
      Group("dance", x=540, y=1400, rotation=Anim([Key(0, -4), *(Key(0.5 * i, 4 if i % 2 else -4, "in_out") for i in range(1, 8))]), children=[Group("shoulder", y=60, children=arms), beast]))

# 4. light ------------------------------------------------------------------------------------------------------------------
D = 3.5
wall = [Rect(f"b{r}_{c}", x=c * 216 - (108 if r % 2 else 0), y=60 + r * 120, w=206, h=110, r=9, fill=("#1b2140", "#1e2547", "#191e3a")[(r * 3 + c) % 3]) for r in range(15) for c in range(7)]
lit, lit2 = flicker(0.1, 0.7), flicker(0.75, 0.5)
frame = Path("tube", d="M-400 -330H400Q460 -330 460 -270V270Q460 330 400 330H-400Q-460 330 -460 270V-270Q-460 -330 -400 -330Z", fill=None, stroke="#ffffff", stroke_width=16)
pad = Path("pad", d="M-150 -50C-210 -50 -230 90 -180 96C-140 100 -120 50 -90 50H90C120 50 140 100 180 96C230 90 210 -50 150 -50ZM-110 -14V34M-134 10H-86M92 -8V-6M128 26V28", fill=None, stroke="#ffffff", stroke_width=13)
sign = Group("sign", x=540, y=880, children=[Shader("pink", [frame, says("game", "GAME", -130, 270, "#ffffff", 0)], neon("#ff4fd8", radius=18, power=lit)),
                                             Blend("cyan", [Shader("blue", [says("over", "OVER", 130, 270, "#ffffff", 0)], neon("#4fd8ff", radius=18, power=lit2), glitch([2.0, 2.5], 0.4, 120))], "screen"),
                                             Blend("gold", [Shader("yellow", [Group("padg", y=520, children=[pad], scale_x=1.3, scale_y=1.3)], neon("#ffd23f", radius=16, power=flicker(1.0, 0.4)))], "screen")])
scene("neon", D, NIGHT, *wall, Ellipse("halo", x=540, y=880, rx=800, ry=760, fill=Gradient(((0, "#ff4fd8", 0.32), (1, "#ff4fd8", 0)), radial=True), opacity=lit), sign, vignette("vig"))

# 5. a zip, and what fills ------------------------------------------------------------------------------------------------
D = 4.0
heart = "M0 330C-480 0 -380 -370 -180 -350C-60 -340 0 -220 0 -180C0 -220 60 -340 180 -350C380 -370 480 0 0 330Z"
love = Liquid("love", heart, RED, bubbles=16).pour(0.75, 1.6, 0.98)
glasses = [Glass(f"g{k}", 230, 330, c, foam=f, x=x, y=1690, shape=s).pour(1.0 + 0.25 * k, 1.2, 0.8) for k, (x, c, s, f) in enumerate(((210, "#f2a33c", "glass", None), (540, "#5fbf6a", "jar", None), (850, "#e9a23b", "mug", "#fff4d8")))]
scene("cremallera", D, INK, Rect("table", x=540, y=1810, w=W, h=240, fill="#1a2539"), *glasses,
      Group("hp", x=540, y=760, children=[animate(Group("heart", children=[Path("glass", d=heart, fill="#3b4c6e"), love, Path("edge", d=heart, fill=None, stroke="#ffffff", stroke_width=16), Path("gleam", d="M-255 -120C-262 -205 -215 -262 -160 -268", fill=None, stroke="#ffffff", stroke_width=22)]),
                                                 heartbeat(bpm=BPM / 2, amount=0.09, at=2.4))]),
      zipper("zip", [says("open", "ABRE", 800, 370)], at=0.0, dur=1.3, color="#e2a02f"))

# 6. a hand that corrects ---------------------------------------------------------------------------------------------------
D = 4.0
l1, l2, l3 = says("l1", "Animación", 440, 185, INK), says("l2", "aburrida", 670, 215, INK), says("l3", "con vida", 1260, 225, RED)
scene("trazos", D, PAPER, l1, l2, mark(l2, "scratch", at=0.5, dur=0.5, color=RED, width=26, id="no"), arrow("then", (540, 840), (540, 1070), at=1.0, dur=0.3, bend=0.22, color=INK, width=24, head=90),
      mark(part(l3, "vida"), "highlight", at=1.75, color=GOLD, id="hl"), Group("l3p", x=540, y=1260, children=[animate(says("l3b", "con vida", 0, 225, INK, 0), pop(at=1.4), tada(at=2.0))]),
      mark((110, 1130, 970, 1390), "circle", at=2.0, dur=0.5, color=RED, width=24, id="ok"), mark((250, 1500, 830, 1550), "double", at=2.5, color=RED, width=22, id="un"), mark((90, 1090, 990, 1430), "burst", at=2.75, color=GOLD, width=20, id="wow"),
      *(sparkle(f"sp{k}", 2.5 + 0.25 * k, size=s, color=GOLD, x=x, y=y) for k, (x, y, s) in enumerate(((180, 960, 90), (920, 960, 120), (860, 1690, 100)))))

# 7. a carousel -------------------------------------------------------------------------------------------------------------
D = 4.0
C = [RED, GOLD, "#3f6f9a", TEAL, "#9a5fb5", "#e0703f"]
icon = [lambda i: [radio(f"{i}rad", TEAL).scale(0.62)], lambda i: [Glass(f"{i}gl", 230, 330, RED, y=170).pour(0, 0.1, 0.7, stream=False)], lambda i: [Path(f"{i}he", d=heart, fill=RED).scale(0.6)], lambda i: [says(f"{i}aa", "Aa", 0, 280, INK, 0)],
        lambda i: [Path(f"{i}st", d="M0 -190L56 -62L190 -56L84 28L120 160L0 86L-120 160L-84 28L-190 -56L-56 -62Z", fill=GOLD)], lambda i: [Path(f"{i}pl", d="M-90 -140V140L150 0Z", fill="#ffffff")]]
wheel = Camera3D("wheel", lens=1500, fog=("#1a2238", 1500, 3600))
for k, (y, way) in enumerate(((330, 1), (1590, -1))):
    wheel.layer(f"back{k}", says(f"bw{k}", "MOVIMIENTO MOVIMIENTO", 0, 520, "#4c62a0", 0), x=keys((0, 540 + 900 * way), (4.0, 540 - 900 * way, "linear")), y=960 + (y - 960) * 1.9, z=1500)
wheel.ring("cards", [[Rect(f"card{k}", w=560, h=760, r=48, fill=c), Rect(f"inner{k}", w=500, h=700, r=34, fill="#fffaf0" if k < 4 else INK), *icon[k](f"k{k}")] for k, c in enumerate(C)], 860, z=860, tip=-9,
           turn=keys((0, -120), (1.0, 0, "expo_out"), (1.5, 0), (2.0, 60, (0.7, 0, 0.1, 1)), (2.5, 60), (3.0, 120, (0.7, 0, 0.1, 1)), (D, 128, "linear")))
wheel.to(0, 1.0, z=260, ease="expo_out").to(3.4, 0.6, z=700, rz=-8, ease="in").beat([1.0, 2.0, 3.0], 0.05)
scene("carrusel", D, "#1a2238", Ellipse("lampc", x=540, y=960, rx=1000, ry=1100, fill=Gradient(((0, "#3b4f86", 0.9), (1, "#1a2238", 0)), radial=True)), wheel.element(D))

# 8. it breaks, and the name -------------------------------------------------------------------------------------------------
D = 4.0
name = Shader("shine", [Shine("logo", [says("v1", "Vector", 780, 250), says("v2", "Frames", 1030, 250, GOLD)], 1.9, 0.8)], bloom(keys((0, 0.0), (0.5, 0.0), (0.6, 1.6, "out"), (1.4, 0.45, "in_out")), radius=26, threshold=0.6))
plate = [Rect("old", x=540, y=960, w=W + 20, h=H + 20, fill=RED), says("bye", "ROMPE", 820, 270), says("bye2", "LA PANTALLA", 1040, 145)]
scene("final", D, INK, Ellipse("lamp", x=540, y=900, rx=900, ry=900, fill=Gradient(((0, "#4a639a", 0.9), (1, "#4a639a", 0)), radial=True)), confetti("paper", 0.55, n=70, x=540, y=1500), animate(name, stretch_in(at=0.52, dur=0.5), breathe(2.0, 0.012)),
      mark((130, 1170, 950, 1175), "underline", at=1.5, dur=0.4, color=RED, width=24, id="line"), *(sparkle(f"spk{k}", 1.9 + 0.3 * k, size=s, x=x, y=y) for k, (x, y, s) in enumerate(((930, 640, 110), (140, 1120, 80), (890, 1210, 70)))),
      Group("tagp", x=540, y=1320, children=[animate(says("tag", "todo con código", 0, 84, "#cfe0ff", 0), swoosh(at=2.3))]), shatter("glassy", plate, 0.42, n=26, point=(620, 900), power=1.5, crack=0.1))

composition = Composition(W, H, 30, scenes, title="VectorFrames: motion")
cut = [b for _, b in composition.windows()]
composition.overlay(splash("s1", cut[0] - 0.42, 0.84), bars("s2", cut[1] - 0.4, 0.8, angle=-20, colors=(RED, GOLD)), splash("s3", cut[2] - 0.42, 0.84, side="left", colors=(RED, "#ff4fd8", NIGHT)), iris("s4", cut[5] - 0.5, 0.5, y=1260, hold=0.0, back=0.45, color="#1a2238"))


a = [0.0, *cut]
CUES = [(0.45, "landing", 0.7), (0.5, "punch", 0.9), (1.0, "cinematic-hit", 0.8), (1.5, "pop", 0.5), (1.75, "pop", 0.5), (2.0, "pop", 0.5), (2.25, "pop", 0.5), *((c, "whoosh", 0.8) for c in cut[:3]), (a[1] + 1.6, "swish", 0.7), (a[1] + 2.0, "thud", 0.6), (a[1] + 3.6, "swish", 0.7), (a[1] + 4.0, "punch", 0.8),
        *((a[2] + 1.6 + 0.09 * k, "jump", 0.3) for k in range(6)), (a[3] + 0.15, "switch", 0.8), (a[3] + 0.8, "switch", 0.7), (a[3] + 2.0, "glitch", 0.7), (a[3] + 2.5, "glitch", 0.7), (a[4] + 0.1, "slide", 0.9), (a[4] + 0.75, "sweep-up", 0.4), (a[4] + 2.4, "success", 0.5), (a[5] + 0.5, "slide", 0.5), (a[5] + 1.0, "swish", 0.4),
        (a[5] + 1.45, "pop", 0.8), (a[5] + 2.0, "slide", 0.4), (a[5] + 2.75, "sparkle", 0.6), (cut[5], "whoosh", 0.7), (a[6] + 1.6, "swish", 0.6), (a[6] + 2.6, "swish", 0.6), (a[7], "thud", 0.7), (a[7] + 0.42, "crash", 0.9), (a[7] + 0.52, "explosion", 0.5), (a[7] + 1.0, "logo-reveal", 0.7), (a[7] + 2.0, "sparkle", 0.5), (a[7] + 2.3, "swish", 0.4)]


def sound(out: str) -> None:
    from vectorframes.music import Score
    from vectorframes.sound import SoundDesign

    s = SoundDesign(composition.duration, music=Score("drive", [(0.0, 3), (cut[2], 2), (cut[3], 3)], bpm=BPM), music_db=5)
    for t, what, gain in CUES:
        s.add(t, what, gain=gain, align="peak" if what in ("whoosh", "swish") else "start")
    s.export(out)


track = File(__file__).parent / "build" / "reel.m4a"                          # build/ stays out of git
if track.exists():
    composition.audio = Audio(str(track))
if __name__ == "__main__":
    track.parent.mkdir(exist_ok=True)
    sound(str(track))
