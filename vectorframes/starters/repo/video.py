"""{name}. The plan is beats.md. Skill: vf-repo-short.
Look at it: python -m vectorframes boards {name}. Make it: python -m vectorframes render {name}"""

# STARTER: this is a whole film about VectorFrames itself, so that you begin from something that works. Tell the story of YOUR repository with it, part by part, and delete this line when nothing of that one is left
import dataclasses
import math
from datetime import date
from pathlib import Path

from vectorframes import Ellipse, Group, Rect, Text, github, styles
from vectorframes import Path as Shape
from vectorframes.particles import dust, ring, sparks
from vectorframes.project import project_look
from vectorframes.pulse import Beat, Clock, Pulse, Song, jolt, looped, push, smooth, still
from vectorframes.pulse.song import STYLES
from vectorframes.scenery import scenery
from vectorframes.technical import phone, screen_size

HERE = Path(__file__).parent
look = project_look(HERE)                       # the characters, and the pieces of a program
px = project_look(styles.HOME / "pixelbeat")    # the letters and colours of the signs
REPO = github.load(HERE)                        # repo.json: every figure of the film comes from it. python -m vectorframes repo owner/name --project {name}
W, H = 1080, 1920
ck = Clock(120, 16)                             # 32 s, 64 beats
BEAT = ck.beat

# ----------------------------------------------------------------------------- 1. THE SONG: tired and behind a filter while it is done by hand, open from the moment the box opens. Write your own TUNE (skill vf-composing)
TUNE = ((0, 7, 0.5), (0.5, 9, 0.5), (1, 11, 1), (2.5, 9, 0.5), (3, 7, 1), (4, 4, 0.5), (4.5, 7, 0.5), (5, 9, 1.5), (7, 7, 1),
        (8, 11, 0.5), (8.5, 9, 0.5), (9, 7, 1), (10.5, 9, 0.5), (11, 11, 1), (12, 14, 0.5), (12.5, 11, 0.5), (13, 9, 2.5))
byhand = dataclasses.replace(STYLES["curious"], mode="minor", chords=(0, 5, 3, 4), swing=0.0, voices=("pad", "bass_pluck", "marimba", "epiano", "bell"),
                             kick="x...x...x...x...", snare="....x.......x...", hat="..x...x...x...x.", bass="0.....0.7...4...", arp=(0, -9, 4, -9, 7, -9, 4, -9, 0, -9, 4, -9, 9, -9, 7, -9))
FOUND = {"mode": "major", "chords": (0, 4, 5, 3), "snare": "....x.......x..o", "hat": "..x...x...x...xo", "clap": True, "bass": "0..0..7.0..0.4.7", "arp": (0, 7, 4, 7, 9, 7, 4, 2, 0, 7, 4, 7, 11, 9, 7, 4), "lead": TUNE}
song = Song(ck, byhand, [(0, "kick hat bass pad arp"), (2, "kick snare hat bass pad arp bell", FOUND), (4, "kick hat bass pad arp", FOUND), (6, "kick snare hat bass pad arp stab", FOUND), (7, "kick snare hat shaker bass pad arp stab lead", FOUND),
                         (10, "pad bass arp bell hat", FOUND), (11, "kick snare hat bass pad arp stab lead", FOUND), (13, "all", FOUND), (15, "kick hat bass pad arp stab", FOUND)],
            root=82.41, volume=0.7, stops=[(42, 2)], builds=[(26, 2)], sweep=[(0, 1500), (6, 1100), (7.8, 500), (8.2, 9000), (12, 18000), (60, 18000), (64, 1500)])
pulse = v = Pulse(ck, song, theme=px.THEME, line=px.LINE)

# ----------------------------------------------------------------------------- 2. WHAT HAPPENS, in beats: each action is seen and heard. The drawing asks for it by its name
CUTS = [-3, -2, -1, 0, 1, 2, 3, 3.5]            # the clips that she places by hand; the first ones, before the end of the film
v.on("place_clip", [b % 64 for b in CUTS], "clack", gain=0.6)
v.on("slip", 5, "wrong", gain=0.9)
v.on("slip_low", 5, "thump", gain=0.8)
v.on("falls", 7.5, "whoosh", length=0.5, gain=0.7)
v.on("lands", 8, "boom")
v.on("opens", 10, "pop", step=7)
v.on("opens_high", 10, "coin", step=4, gain=0.8)
CHIPS = [12, 13, 14]
v.on("chip", CHIPS, "pluck", step=[0, 4, 7])
v.on("enter", [17.75, 19.75, 21.5, 23.25], "clack", gain=0.8)
v.on("answer", [21.5, 23.25], "bell", step=[0, 7], gain=0.7)
v.on("type", ck.every(1 / 4, 16.5, 17.5), "tick", gain=0.4)
v.on("type", ck.every(1 / 4, 18.5, 19.5), "tick", gain=0.4)
v.on("type", [*ck.every(1 / 4, 20.25, 21.25), *ck.every(1 / 4, 22, 23)], "tick", gain=0.4)
v.on("result", 24, "boom", gain=0.8)
v.on("result_high", 24, "coin", step=7)
v.on("trot", ck.every(1 / 2, 24.5, 28), "tick", gain=0.35)
STEPS = [31, 35, 39]
v.on("machine", STEPS, "clank", gain=0.9)
v.on("machine_low", STEPS, "thump", gain=1.0)
v.on("changed", [b + 0.5 for b in STEPS], "pluck", step=[0, 4, 9])
v.on("runs", [30, 34, 38], "servo", length=0.45, gain=0.5)
v.on("scene", [36, 36.5, 37, 37.5], "pop", climb=True, gain=0.6)
v.on("note", [40, 40.5, 41, 41.5], "bell", step=[0, 4, 7, 11], gain=0.6)
v.on("done", 43, "coin", step=9)
v.on("count", ck.every(1 / 4, 45, 47), "tick", climb=True, gain=0.5)
v.on("count_end", 47, "thump", gain=0.9)
v.on("days", [48, 48.5, 49, 49.5, 50], "pop", climb=True, gain=0.8)
v.on("judge", [54, 55, 56], "clack", gain=0.8)
v.on("yes", [54, 55], "bell", step=[0, 4], gain=0.7)
v.on("no", 56, "wrong", gain=0.7)
v.on("again", 60, "whoosh", length=0.5, gain=0.5)

# ----------------------------------------------------------------------------- 3. THE SIGNS: a verb each. The question crosses the end of the video
v.sign(61, 64 + 6.9, ["¿SIGUES MOVIENDO", "*CLIP POR CLIP*?"], bare=True)
for a_, b_, lines in [
    (8.5, 15.9, ["ESTE REPO HACE", "*VIDEOS CON CÓDIGO*"]), (16.25, 23.9, ["SE LO PIDES", "*A TU IA*"]), (24.25, 28.9, ["Y SALE", "*UN VIDEO*"]),
    (29.25, 32.9, ["PRIMERO", "*UN PLAN*"]), (33.25, 36.9, ["LUEGO DIBUJA", "*CADA CUADRO*"]), (37.25, 43.9, ["Y COMPONE", "*LA MÚSICA*"]),
    (52.25, 59.9, ["¿ES", "*PARA TI*?"]),
]:
    v.sign(a_, b_, lines, bare=True)
day = date.fromisoformat(REPO["checked"])
MONTH = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"][day.month - 1]
v.sign(44.25, 51.9, ["EN GITHUB", "*HASTA HOY*"], bare=True, note=f"datos del {day.day} {MONTH} {day.year}", note_at=45)      # a figure without its date is false next month
v.say(5.25, 7.6, "¡Otra\nvez no!", (128, 398), to=(76, 340))
v.say(55.75, 59.9, "No dice si\npuedes reutilizarlo", (112, 372), to=(172, 326))


# ----------------------------------------------------------------------------- 4. BY HAND, 60..72: one shot that crosses the end of the film. at(2) is the second of beat 2; at(-4), of beat 60
DESK = 1560


def room(id, dur, light="night"):
    return still(id, scenery("studio-office", light).element(f"{id}_p", dur), zoom=1.35)


def behind_desk(id, person, dur, *things):
    """Somebody who works at the desk: first the person, then the desk, then what is on it."""
    return [person.element(dur), look.desk(f"{id}_dk", 1000, "#c98f5f", x=540, y=DESK + 330), *things]


def crate(id, open=False, **kw):
    """The box of the program, with the sign of code. A name written here would fall under the description of the app."""
    return Group(id, children=[look.parcel(f"{id}_b", 430, open=open), *[Shape(f"{id}_m{k}", d=d, y=-112, stroke="#5a4632", stroke_width=15, fill="none") for k, d in enumerate(("M-38 -26L-68 0L-38 26", "M38 -26L68 0L38 26", "M13 -34L-13 34"))]], **kw)


# acting=0.2: behind a desk, who shrinks with the whole body would hide the face
def by_hand(at, dur):
    ana = look.who("maker", "ana", 540, DESK + 380, 1.5, acting=0.2).feel("tired").pose("type").feel("surprised", at=at(5)).pose("cheeks", at=at(5)).feel("crying", at=at(5.8)).pose("despair", at=at(5.8))
    table = look.editor("ed", [at(b) for b in CUTS], broken=at(5), x=540, y=735)
    mug = look.cup("mug", 105, "#f0b95a", x=250, y=DESK - 12)
    red = Rect("red", x=540, y=960, w=W, h=H, fill="#ff3b2f", opacity=Beat(lambda t: 0.28 * math.exp(-(t - at(5)) / 0.09) if t >= at(5) - 1e-6 else 0.0))
    near = Beat(lambda t: 1 + 0.05 * smooth(min(1, max(0, (t - at(-4)) / (9 * BEAT)))))
    return [push("cam", near, 540, 1100, [room("bg", dur), Group("jolt", x=jolt([at(5)], 18), children=[*behind_desk("a", ana, dur, look.laptop("lap", 390, back=True, x=560, y=DESK - 10), mug), table])]), red]


@v.scene(0, 8, "#46425f")
def begins(s):
    a = s.at
    box = crate("box", x=540, y=Beat(lambda t: DESK + 10 - 2000 * (1 - min(1.0, max(0.0, (t - a(7.4)) / (a(8) - a(7.4)))) ** 2)))
    return [*looped(s, 60, by_hand), box]


# ----------------------------------------------------------------------------- 5. THE FIND: a box lands on the desk, and the card of the repository comes out of it
@v.scene(8, 16, "#8a5a40")
def found(s):
    a, D = s.at, s.duration
    ana = look.who("maker", "ana", 540, DESK + 380, 1.5, acting=0.2).feel("panicked").pose("stop").feel("curious", at=a(9)).pose("rest", at=a(9)).feel("dazzled", at=a(10)).pose("banzai", at=a(10)).feel("joyful", at=a(12)).pose("clasp", at=a(12))
    shut, wide = (crate(n, open=n == "wide", x=540, y=DESK + 10) for n in ("shut", "wide"))
    shut.opacity, wide.opacity = Beat(lambda t: float(t < a(10))), Beat(lambda t: float(t >= a(10)))
    rise = Beat(lambda t: 1300 - 525 * smooth(min(1.0, max(0.0, (t - a(10)) / 0.28))))
    tab = Group("tab", x=540, y=rise, children=[look.repo_card("rc", REPO, a(10), says="Videos verticales con código", chips=[a(b) for b in CHIPS])])
    squash = Beat(lambda t: 1 - 0.16 * math.exp(-t / 0.08) * math.cos(26 * t))
    boxes = Group("bx", x=540, y=DESK + 10, scale_y=squash, children=[Group("bxo", x=-540, y=-DESK - 10, children=[shut, wide])])
    return [Group("jolt", y=jolt([a(8)], 34), children=[room("bg", D, "morning"), *behind_desk("a", ana, D, boxes)]), dust("du", a(8), x=540, y=DESK, w=760, n=16), sparks("sp", a(10), color="#f0b95a", core="#fff6cf", reach=420, n=18, x=540, y=DESK - 240), tab]


# ----------------------------------------------------------------------------- 6. WATCH IT WORK: what is really typed and what it really answers, and what came out
TYPED = [("", "> Un short de un perro"), ("", "$ vectorframes new perro"), ("", "$ vectorframes check perro"), ("ok", "no measured problems"), ("", "$ vectorframes render perro"), ("ok", "build/video.mp4")]


@v.scene(16, 24, "#dcebf3")
def typed(s):
    a, D = s.at, s.duration
    screen = look.terminal("tm", TYPED, w=840, times=[a(16.1), a(18), a(19.75), a(21.5), a(21.5), a(23.25)], cps=44, largest=36, x=540, y=790)
    ana = look.who("maker", "ana", 400, 1960, 1.05, turn=0.3, acting=0.2).feel("happy").pose("type").feel("excited", at=a(23)).pose("clasp", at=a(23)).gaze(0.3, -0.7)
    return [look.stage("st", "#dcebf3", "#c3dbe8", y=1680), push("cam", s.of(lambda b: 1 + 0.03 * smooth((b - 16) / 8)), 540, 900, [Rect("sh", x=540, y=812, w=850, h=508, r=30, fill="#46525c", opacity=0.16), screen]), ana.element(D),
            look.desk("dk", 760, "#c98f5f", x=400, y=1950), look.laptop("lap", 300, back=True, x=420, y=1682)]


def small_video(id, dur, w):
    """The video that comes out: a dog that runs through the fields. Put here a REAL result of your program (Picture of assets/)."""
    sw, sh = screen_size(w)
    dog = look.pet(f"{id}_d", "shiba", x=540, y=1330, size=2.7).walk(until=dur, speed=620).feel("happy")
    hills = [Group(f"{id}_h{k}", x=Beat(lambda t, k=k: (k * 430 - 520 * t) % 1720 - 320), y=1420 + 60 * (k % 2), children=[look.flower(f"{id}_f{k}", 120, ("#f28bab", "#f0b95a", "#a78bc4", "#ffffff")[k])]) for k in range(4)]
    k = max(sw / W, sh / H)
    return Group(f"{id}_v", x=sw / 2 - W * k / 2, y=sh / 2 - H * k / 2, children=[look.field(f"{id}_fi", y=1330, farm=False), *hills, dog.element(dur), look.title(f"{id}_t", "¡CORRE!", 190, x=540, y=440)]).scale(k)


@v.scene(24, 29, "#fdeccb")
def result(s):
    a, D = s.at, s.duration
    grow = Beat(lambda t: 1 - 0.6 * math.exp(-(t + 0.02) / 0.06) * math.cos(22 * t))
    rays = Group("ry", x=540, y=1140, rotation=s.of(lambda b: 5 * b), children=[Shape(f"r{k}", d="M0 0L-120 -1500H120Z", fill="#fbdc9c", rotation=30 * k) for k in range(12)])
    ph = Group("ph", x=540, y=1160, scale_x=grow, scale_y=grow, rotation=s.of(lambda b: 1.6 * math.sin(math.pi * b / 2)), children=[phone("p", 560, screen=[small_video("sv", D, 560)])])
    return [rays, ring("rg", a(24), r=620, color="#ffffff", x=540, y=1160), ph, look.sparkles("sk", 900, 1100, 9, x=540, y=1100)]


# ----------------------------------------------------------------------------- 7. HOW IT DOES IT: one thing on a belt, and each machine changes it. Three steps, one word each
def frames(id, a):
    """Four drawings of the same dog, which pop one after another."""
    out = []
    for k, q in enumerate(map(a, (36, 36.5, 37, 37.5))):
        dog = look.pet(f"{id}{k}", "shiba", x=0, y=70, size=0.56).walk(until=1.0, speed=500)
        out.append(Group(f"{id}c{k}", x=-112 + 224 * (k % 2), y=-318 + 212 * (k // 2), scale_x=(z := Beat(lambda t, q=q: 1 + 0.25 * math.exp(-(t - q) / 0.08) if t >= q else 0.94)), scale_y=z,
                         children=[Rect(f"{id}b{k}", w=212, h=200, r=16, fill="#ffffff", stroke="#7fa8c4", stroke_width=6), Rect(f"{id}g{k}", y=70, w=200, h=46, fill="#bfe0a0"), Group(f"{id}p{k}", x=-28 + 8 * k, y=-4 * (k % 2), children=[dog.element(4.0)])]))
    return Group(id, children=out)


def plan(id):
    return Group(id, children=[Rect(f"{id}_p", y=-205, w=320, h=400, r=18, fill="#ffffff", stroke="#c9c3cd", stroke_width=6),
                               *[Rect(f"{id}_f{k}", x=-95, y=-330 + 116 * k, w=82, h=88, r=10, fill=c) for k, c in enumerate(("#6fa8d6", "#e8808a", "#7fb77e"))],
                               *[Rect(f"{id}_l{k}", x=(52, 34)[k % 2], y=-350 + 58 * k, w=(165, 130)[k % 2], h=17, r=8, fill="#b9b3bd") for k in range(6)]])


def wish(id):
    return Group(id, children=[look.bubble(f"{id}_b", 400, 230, x=0, y=-190), Text(f"{id}_t", text="un perro", y=-222, size=62, weight=800, family=look.FONT, fill=look.INK), Text(f"{id}_u", text="que corre", y=-150, size=62, weight=800, family=look.FONT, fill=look.INK)])


@v.scene(29, 44, "#e9e4f4")
def machines(s):
    a, D = s.at, s.duration
    notes = [Text(f"nt{k}", text="♪", x=540 + (-300, 160, -230, 190)[k], y=Beat(lambda t, q=q, k=k: 900 + 60 * (k % 2) - 90 * max(0.0, t - q)), size=130, weight=800, fill=("#e8808a", "#6fa8d6", "#f0b95a", "#7fb77e")[k],
                  opacity=Beat(lambda t, q=q: max(0.0, 1 - (t - q) / 1.6) if t >= q else 0.0)) for k, q in enumerate(map(a, (40, 40.5, 41, 41.5)))]
    last = Group("fin", y=-215, scale_x=(z := s.of(lambda b: 1 + 0.12 * math.exp(-(b - 43) / 0.15) if b >= 43 else 1)), scale_y=z, children=[phone("fp", 214, screen=[small_video("fv", D, 214)])])
    line = look.belt("bt", [("GUION", a(31)), ("DIBUJO", a(35)), ("MÚSICA", a(39))], [wish("ws"), plan("pl"), frames("fr", a), last], y=1330)
    return [Rect("wall", x=540, y=960, w=W, h=H, fill="#e9e4f4"), *[Rect(f"w{k}", x=Beat(lambda t, k=k: (k * 360 - 60 * t) % 1440 - 180), y=960, w=150, h=1920, fill="#e1daf0") for k in range(4)],
            Group("jolt", y=jolt([a(b) for b in STEPS], 16), children=[Rect("fl", x=540, y=1680, w=W, h=480, fill="#cfc6e4"), line]), *notes]


# ----------------------------------------------------------------------------- 8. THE FIGURES: from repo.json, never from memory
@v.scene(44, 52, "#d5ecdf")
def figures(s):
    a, D = s.at, s.duration
    days = (date.fromisoformat(REPO["pushed"]) - date.fromisoformat(REPO["created"])).days + 1
    big = look.count_up("cu", REPO["commits"], a(45), a(47), x=540, y=705, size=200, color="#2f7d5c", scale_x=(z := s.glow("count_end", 1, 1.12)), scale_y=z)
    pages = []
    for k in range(min(days, 7)):
        q = a(48 + k * 2 / max(1, min(days, 7) - 1))
        z = Beat(lambda t, q=q: 0.0 if t < q - 0.03 else 1 + 0.4 * math.exp(-(t - q + 0.03) / 0.06) * math.cos(24 * (t - q)))
        pages.append(Group(f"d{k}", x=450 + (k - (min(days, 7) - 1) / 2) * min(134, 660 / min(days, 7)), y=940, scale_x=z, scale_y=z, children=[Rect(f"d{k}b", w=118, h=128, r=18, fill="#ffffff", stroke="#8fc4a8", stroke_width=5), Rect(f"d{k}t", y=-47, w=113, h=32, r=10, fill="#e8808a"),
                           Text(f"d{k}n", text=str(k + 1), y=16, size=62, weight=800, family=look.FONT, fill=look.INK)]))
    ana = look.who("maker", "ana", 330, 1840, 1.0).feel("surprised").pose("point_up").feel("joyful", at=a(47)).pose("cheer", at=a(47)).feel("excited", at=a(50)).pose("banzai", at=a(50))
    cat = look.pet("cat", "tabby", x=760, y=1840, size=1.2).sit().feel("happy")
    return [look.stage("st", "#d5ecdf", "#b7dcc7", y=1690), big, Text("w1", text="cambios guardados", x=540, y=813, size=50, weight=800, family=look.FONT, fill=look.INK), *pages,
            Text("w2", text=f"en {days} días", x=450, y=1058, size=62, weight=800, family=look.FONT, fill=look.INK, opacity=Beat(lambda t: float(t >= a(50)))), ana.element(D), cat.element(D)]


# ----------------------------------------------------------------------------- 9. FOR WHOM, and its limit: what an advert would not say
def icon(kind):
    if kind == "agent":
        return [Rect("i_h", y=-6, w=136, h=112, r=30, fill="#8fb8d8"), Rect("i_f", y=-2, w=104, h=62, r=20, fill="#2f3a4a"), Ellipse("i_a", x=-26, y=-2, rx=11, fill="#a4ecff"), Ellipse("i_b", x=26, y=-2, rx=11, fill="#a4ecff"), Rect("i_n", y=-78, w=10, h=34, fill="#5d7f9c"), Ellipse("i_o", y=-98, rx=14, fill="#e8808a")]
    if kind == "hands":
        return [look.console("i_c", 170, y=42), Shape("i_s", d="M-70 -84H70V0H-70Z", fill="#4c5560"), Shape("i_p", d="M-18 -66L26 -42L-18 -18Z", fill="#ffffff")]
    return [look.sheet("i_l", 150, title="LICENCIA")]


@v.scene(52, 60, "#fbe9e4")
def for_whom(s):
    a, D = s.at, s.duration
    cards = [look.card("c0", icon("agent"), "USAS UNA IA", a(54), ok=True, x=250, y=700), look.card("c1", icon("hands"), "SIN EDITOR", a(55), ok=True, x=540, y=700)]
    if REPO["license"] == "":
        cards.append(look.card("c2", icon("license"), "SIN LICENCIA", a(56), x=830, y=700))
    ana = look.who("maker", "ana", 330, 1840, 1.1).feel("happy").pose("present").feel("curious", at=a(56)).pose("ponder", at=a(56))
    return [look.stage("st", "#fbe9e4", "#f1cfc6", y=1690), Group("cs", y=jolt([a(54), a(55), a(56)], 14), children=cards), ana.element(D), look.pet("cat", "tabby", x=770, y=1840, size=1.2).sit().feel("neutral").element(D)]


@v.scene(60, 64, "#46425f")
def again(s):
    return looped(s, 60, by_hand)
