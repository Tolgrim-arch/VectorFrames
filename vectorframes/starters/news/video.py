"""{name}. The plan is beats.md. Skill: vf-news-short.
Look at it: python -m vectorframes boards {name}. Make it: python -m vectorframes render {name}"""

# STARTER: this is a whole film about a game that was switched off (The Crew), so that you begin from something that works. Tell YOUR piece of news with it, part by part, and delete this line when nothing of that one is left
import dataclasses
import math
from pathlib import Path

from vectorframes import Group, Rect, Text, styles
from vectorframes import Path as Shape
from vectorframes.particles import dust, ring
from vectorframes.project import project_look
from vectorframes.pulse import Beat, Clock, Pulse, Song, jolt, looped, push, smooth, still
from vectorframes.pulse.song import STYLES
from vectorframes.scenery import scenery

HERE = Path(__file__).parent
look = project_look(HERE)                       # the characters, and the pieces of a piece of news
px = project_look(styles.HOME / "pixelbeat")    # the letters and colours of the signs
W, H = 1080, 1920
ck = Clock(120, 16)                             # 32 s, 64 beats
BEAT = ck.beat
TODAY = "25 dic 2026"                           # the day on which every claim of this film was checked for the last time

# ----------------------------------------------------------------------------- 1. THE SONG: a chase while the game is on, the floor goes at 5, low and tense for the facts, level for the two sides, open for today. Write your own TUNE (skill vf-composing)
TUNE = ((0, 0, 1), (1.5, 3, 0.5), (2, 7, 1), (3, 5, 0.5), (3.5, 3, 1.5), (6, 2, 0.5), (6.5, 3, 1.5),
        (8, 0, 1), (9.5, 3, 0.5), (10, 8, 1), (11, 7, 0.5), (11.5, 5, 1.5), (14, 3, 0.5), (14.5, 2, 1.5))
case = dataclasses.replace(STYLES["tension"], mode="minor", chords=(0, 5, 3, 4), swing=0.0, voices=("strings", "bass_pluck", "marimba", "epiano", "bell"),
                           kick="x..x..x...x..x..", snare="....x.......x...", hat="x.x.x.x.x.x.x.x.", bass="0...7...3...0...", arp=(0, 7, 3, 7, 12, 7, 3, 7, 0, 7, 3, 7, 10, 7, 3, 7), lead=TUNE)
WEIGH = {"kick": "x.......x.......", "snare": "............x...", "hat": "..x...x...x...x.", "bass": "0.......5......."}
OPEN = {"mode": "major", "chords": (0, 4, 5, 3), "bass": "0..0..7.0..0.4.7"}
song = Song(ck, case, [(0, "kick snare hat bass arp lead"), (2, "kick bass pad"), (3, "kick snare hat bass pad"), (4, "kick snare hat bass pad arp"), (6, "kick snare hat bass pad arp stab"),
                       (8, "kick hat bass pad arp", WEIGH), (11, "kick snare hat bass pad arp", OPEN), (13, "all", OPEN), (15, "kick snare hat bass arp lead")],
            root=87.31, volume=0.5, stops=[(5, 2.75), (42, 2)], builds=[(30, 2)], sweep=[(0, 18000), (4.9, 18000), (5.1, 500), (8, 700), (8.2, 9000), (31.5, 12000), (32.5, 2500), (44, 14000), (60, 18000), (64, 18000)])
pulse = v = Pulse(ck, song, theme=px.THEME, line=px.LINE)

# ----------------------------------------------------------------------------- 2. WHAT HAPPENS, in beats: each action is seen and heard. The drawing asks for it by its name
TURNS = [1, 2, 3, 4]                            # the car changes lane; it was already doing it before the end of the film
v.on("lane", [*TURNS, 61, 62, 63], "zap", step=[0, 3, 0, 5], gain=0.45)
v.on("off", 5, "wrong", gain=0.9)
v.on("off_low", 5, "boom", gain=0.7)
v.on("turns", 7.25, "whoosh", length=0.35, gain=0.7)
v.on("lands", 8, "thump", gain=1.0)
v.on("slap", 8, "clap", gain=0.7)
v.on("sure", 12, "clank", gain=0.9)
v.on("sure_low", 12, "thump", gain=0.9)
DATES = [16, 21, 27]
v.on("page", DATES, "scratch", gain=0.7)
v.on("page_low", DATES, "thump", gain=0.8)
v.on("shuts", 18, "clank", gain=0.9)
v.on("signs", ck.every(1 / 4, 22, 25), "tick", climb=True, gain=0.5)
v.on("enough", 24, "coin", step=5, gain=0.8)
v.on("signs_end", 25, "thump", gain=0.9)
v.on("answer", 28, "whoosh", length=0.3, gain=0.5)
v.on("no_law", 29, "clank", gain=0.9)
v.on("no_law_low", 29, "boom", gain=0.7)
v.on("side", [34, 38], "thump", gain=1.0)
v.on("side_high", [34, 38], "bell", step=[0, 4], gain=0.6)
v.on("creak", [32, 35.5, 39.5], "servo", length=0.4, gain=0.35)
v.on("level", 42, "bell", step=7, gain=0.7)
v.on("row", [45, 47, 49], "clank", gain=0.9)
v.on("row_low", [45, 47, 49], "thump", gain=0.8)
v.on("judge", [53, 54, 55], "clack", gain=0.8)
v.on("yes", [53, 54], "bell", step=[0, 4], gain=0.7)
v.on("no", 55, "wrong", gain=0.7)
v.on("begs", [57, 59], "pop", step=[4, 0], gain=0.6)
v.on("again", 60, "whoosh", length=0.5, gain=0.5)

# ----------------------------------------------------------------------------- 3. THE SIGNS: what happened, with a verb; who says it goes in the note. The question crosses the end of the video
v.sign(61, 64 + 6.9, ["¿PUEDEN APAGAR", "*UN JUEGO TUYO*?"], bare=True)
for a_, b_, lines, note in [
    (8.5, 15.9, ["YA PASÓ", "*CON ESTE*"], ""), (16, 20.9, ["Y QUITARON", "*LA LICENCIA*"], "según PC Gamer"), (21.25, 26.9, ["LOS JUGADORES", "*FIRMARON*"], ""), (27, 31.9, ["EUROPA NO HARÁ", "*UNA LEY*"], "por ahora"),
    (32.25, 43.9, ["CADA LADO TIENE", "*UNA RAZÓN*"], "empresas: Video Games Europe"), (44.25, 51.9, ["ASÍ ESTÁ", "*HOY*"], f"al {TODAY}"), (52.25, 59.9, ["ANTES DE PAGAR", "*MIRA ESTO*"], ""),
]:
    v.sign(a_, b_, lines, bare=True, note=note, note_at=a_ + 0.75 if note else None)
v.called = {"boss": "La empresa"}                                                # the name on their balloons, when the id is not one
v.say(5, 7.2, "¡Si lo pagué!", "leo")
v.say(34, 37.9, "Obligarnos sale muy caro", "boss")
v.say(38, 41.9, "Lo pagué para poder jugarlo", "leo")
v.say(55.5, 59.9, "Ese lo puede apagar su dueño", "leo")

# ----------------------------------------------------------------------------- 4. THE BLOW, 60..72: one shot that crosses the end of the film. at(2) is the second of beat 2; at(-4), of beat 60


def room(id, name, light, zoom=1.35):
    return still(id, scenery(name, light).element(f"{id}_p", 4.0), zoom=zoom)


def race(id, at):
    """A car on a road, drawn round (0, 0) in 640 x 380. An invented game: the real one is not drawn. at: the second on which it is switched off."""
    lanes = [at(b) for b in TURNS]
    side = lambda t: sum((-1) ** k * 2 * smooth(min(1.0, max(0.0, (t - q) / 0.16))) for k, q in enumerate(lanes)) - 1
    on = Beat(lambda t: float(t < at(5)))
    road = [Rect(f"{id}_sky", y=-95, w=640, h=190, fill="#f7b98a"), Shape(f"{id}_sun", d="M-70 -20A70 70 0 0 1 70 -20Z", fill="#fff0c0"), Shape(f"{id}_hill", d="M-320 0V-60L-210 -110L-120 -40L-20 -85L90 -30L200 -100L320 -50V0Z", fill="#b77a9c"),
            Rect(f"{id}_land", y=95, w=640, h=190, fill="#7fae7a"), Shape(f"{id}_road", d="M-34 0H34L300 190H-300Z", fill="#5b5f73")]
    for k in range(5):
        u = lambda t, k=k: ((t / BEAT * 0.5 + k / 5) % 1) ** 2.2
        road.append(Rect(f"{id}_dash{k}", x=0, y=Beat(lambda t, u=u: 190 * u(t)), w=Beat(lambda t, u=u: 3 + 26 * u(t)), h=Beat(lambda t, u=u: 3 + 34 * u(t)), fill="#ffe9a8"))
        road += [Group(f"{id}_tree{k}{s}", x=Beat(lambda t, u=u, s=s: s * (60 + 330 * u(t))), y=Beat(lambda t, u=u: 190 * u(t)), scale_x=(z := Beat(lambda t, u=u: 0.08 + 1.1 * u(t))), scale_y=z, children=[Rect(f"{id}_tr{k}{s}", y=-20, w=14, h=40, fill="#8a5f4a"), Shape(f"{id}_tl{k}{s}", d="M-50 -30L0 -150L50 -30Z", fill="#4f8a68")]) for s in (-1, 1)]
    car = Group(f"{id}_car", x=Beat(lambda t: 78 * side(t)), y=Beat(lambda t: 128 + 3 * math.sin(40 * t)), rotation=Beat(lambda t: 40 * (side(t + 0.03) - side(t - 0.03))), children=[
        Rect(f"{id}_c1", x=-48, y=34, w=30, h=30, r=8, fill="#2f2c3a"), Rect(f"{id}_c2", x=48, y=34, w=30, h=30, r=8, fill="#2f2c3a"), Shape(f"{id}_c3", d="M-46 -12L-32 -48H32L46 -12Z", fill="#cfe8f2", stroke="#c23a34", stroke_width=9), Rect(f"{id}_c4", y=10, w=138, h=46, r=16, fill="#e2453c"),
        Rect(f"{id}_c5", x=-48, y=6, w=28, h=16, r=5, fill="#ffd98a"), Rect(f"{id}_c6", x=48, y=6, w=28, h=16, r=5, fill="#ffd98a")])
    dead = Group(f"{id}_dead", opacity=Beat(lambda t: float(t >= at(5))), children=[Rect(f"{id}_blk", w=640, h=380, fill="#15131f"), Text(f"{id}_d1", text="YA NO TIENES ACCESO", y=-34, size=48, weight=800, family=look.FONT, fill="#ffffff"), Text(f"{id}_d2", text="A ESTE JUEGO", y=34, size=48, weight=800, family=look.FONT, fill="#ff7a6b"),
                                                                                    Rect(f"{id}_line", w=640, h=Beat(lambda t: 380 * math.exp(-(t - at(5)) / 0.05) if t >= at(5) else 0), fill="#ffffff")])
    return Group(id, clip=Rect(f"{id}_clip", w=640, h=380, r=8), children=[Group(f"{id}_on", opacity=on, children=[*road, car]), dead])


def switched_off(at, dur):
    leo = look.who("player", "leo", 720, 1950, 1.5, turn=-0.25).feel("excited").pose("hold").gaze(-0.5, -0.6).feel("surprised", at=at(5)).pose("cheeks", at=at(5)).feel("crying", at=at(6.25)).pose("despair", at=at(6.25)).hold(look.gamepad("pad", 210), until=at(5))
    tv = Group("tv", x=540, y=760, children=[Rect("tv_f", w=688, h=428, r=26, fill="#3b3947"), Rect("tv_n", y=236, w=120, h=52, fill="#2f2d3a"), Group("tv_s", children=[race("rc", at)])])
    red = Rect("red", x=540, y=960, w=W, h=H, fill="#0b0a14", opacity=Beat(lambda t: 0.34 * min(1.0, (t - at(5)) / 0.05) if t >= at(5) else 0.0))
    near = Beat(lambda t: 1 + 0.05 * smooth(min(1, max(0, (t - at(-4)) / (9 * BEAT)))))
    return [push("cam", near, 540, 900, [room("bg", "gamer-room", "night"), red, Group("jolt", x=jolt([at(5)], 18), children=[tv]), leo.element(dur)])]


def page(at):
    """The front page: it arrives turning from the last scene, and lands with the next one."""
    pic = Group("pc", children=[Rect("pc_b", w=274, h=214, fill="#2f2d3a"), look.lock("pc_l", 120, x=0, y=6)])
    return look.front_page("fp", ["Ubisoft apaga", "The Crew"], at, date="31 MAR 2024", source="Fuente: PC Gamer", picture=pic, x=540, y=880, w=760)


@v.scene(0, 8, "#2f2a45")
def begins(s):
    return [*looped(s, 60, switched_off), page(s.at(8))]


# ----------------------------------------------------------------------------- 5. THE FACT: what, who and when, on a front page with its source; and how sure it is
@v.scene(8, 16, "#46557a")
def fact(s):
    a, D = s.at, s.duration
    ana = look.who("anchor", "ana", 540, 1960, 1.1).feel("serious").pose("clasp").talk(a(8.5), a(11.5)).feel("stern", at=a(12)).pose("explain", at=a(12)).talk(a(12.5), a(15))
    return [Group("jolt", y=jolt([a(8), a(12)], 22), children=[room("bg", "news-set", "night"), ana.element(D), dust("du", a(8), x=540, y=1080, w=800, n=12), page(a(8)), look.stamp("st", "confirmed", a(12), w=380, x=580, y=1030)])]


# ----------------------------------------------------------------------------- 6. WHAT CAME AFTER, in order: the calendar jumps to each date, and one thing happens in it
@v.scene(16, 32, "#e8e4f2")
def dates(s):
    a, D = s.at, s.duration
    days = look.calendar("cal", [("2024-04", a(16)), ("2026-01", a(21)), ("2026-06-16", a(27))], w=230, x=235, y=780)
    part = lambda x, y: Beat(lambda t: float(a(x) - 1e-6 <= t < a(y) - 1e-6))
    # one: the box of the game, and a lock that shuts on it
    fall = Beat(lambda t: 900 - 1300 * (1 - min(1.0, max(0.0, (t - a(17.7)) / (a(18) - a(17.7))))) ** 2 if t < a(18) else 900 + 18 * math.exp(-(t - a(18)) / 0.08) * math.cos(30 * (t - a(18))))
    box = Group("gb", x=690, y=850, rotation=5, children=[Rect("gb_s", x=8, y=12, w=300, h=390, r=16, fill="#4a4048", opacity=0.2), Rect("gb_b", w=300, h=390, r=16, fill="#4f9bd0"), Rect("gb_t", y=-168, w=300, h=54, r=14, fill="#3a7fb3"), Rect("gb_p", y=30, w=262, h=280, r=8, fill="#f7b98a"), look.gamepad("gb_g", 190, x=0, y=40)])
    one = Group("one", opacity=part(16, 21), children=[box, look.lock("lk", 220, x=690, y=fall)])
    # two: the signatures, against the million that was needed
    two = Group("two", opacity=part(21, 27), children=[look.goal("go", 1294188, 1000000, a(22), a(25), label="hacía falta 1 millón", w=400, size=78, x=580, y=700)])
    crowd = [look.person(f"cr{k}", x, 1850 - 40 * (k % 2), 0.95, hair=h, hair_color=c, top=tp, top_color=tc, woman=k % 2 == 0).feel("happy").pose("rest").feel("determined", at=a(22 + 0.5 * k)).pose("punch" if k % 2 else "cheer", at=a(22 + 0.5 * k)) for k, (x, h, c, tp, tc) in enumerate(((330, "ponytail", "#8a5a3c", "tee", "#e8808a"), (560, "curly", "#2f2529", "polo", "#7fb77e"), (780, "bun", "#c98a4a", "sweater", "#f0b95a")))]
    # three: the answer arrives on paper, and is stamped
    down = Beat(lambda t: 840 + 1100 * (1 - smooth(min(1.0, max(0.0, (t - a(27.2)) / 0.35)))))
    three = Group("three", opacity=part(27, 32), children=[Group("shg", x=590, y=down, rotation=3, children=[look.sheet("sh", 270, title="RESPUESTA")]), look.stamp("nl", "no", a(29), text="SIN LEY NUEVA", w=380, x=575, y=850)])
    leo = look.who("player", "leo", 420, 1850, 1.05).feel("sad").pose("rest").feel("surprised", at=a(18)).pose("shrug", at=a(18))
    ana = look.who("anchor", "ana", 420, 1850, 1.05).feel("serious").pose("present").feel("speechless", at=a(29)).pose("shrug", at=a(29))
    return [look.stage("sg", "#e8e4f2", "#cdc5e0", y=1690), Group("jolt", y=jolt([a(18), a(29)], 18), children=[days, one, two, three]),
            Group("p1", opacity=part(16, 21), children=[leo.element(D)]), Group("p2", opacity=part(21, 27), children=[p.element(D) for p in crowd]), Group("p3", opacity=part(27, 32), children=[ana.element(D)])]


# ----------------------------------------------------------------------------- 7. THE TWO SIDES, with the best reason of each one, and the same time on screen
@v.scene(32, 44, "#e6eee9")
def sides(s):
    a, D = s.at, s.duration
    scales = look.balance("ba", look.server("sv", 130, y=0), Group("gp", y=-56, children=[look.gamepad("gp_g", 200)]), [(a(34), -1), (a(38), 1), (a(42), 0)], w=640, x=540, y=1140)
    column = Group("col", children=[Rect("col_t", x=540, y=1156, w=300, h=40, r=10, fill="#b9a58c"), Rect("col_b", x=540, y=1440, w=220, h=530, fill="#d8c9b2"), *[Rect(f"col_{k}", x=486 + 54 * k, y=1440, w=16, h=500, r=8, fill="#c5b398") for k in range(3)], Rect("col_f", x=540, y=1712, w=300, h=44, r=10, fill="#b9a58c")])
    # they argue with each other, not with the camera; when the scales are level they turn to us: who is right is for whoever watches
    boss = look.who("company", "boss", 200, 1850, 0.9)
    leo = look.who("player", "leo", 870, 1850, 0.9)
    boss.facing(leo, profile=True, mutual=True).feel("serious").pose("crossed").pose("explain", at=a(34)).talk(a(34), a(37)).pose("scold", at=a(36)).feel("sceptic", at=a(38)).pose("crossed", at=a(38)).facing("right", at=a(42)).feel("neutral", at=a(42)).pose("shrug", at=a(42))
    leo.feel("sceptic").pose("hips").feel("determined", at=a(38)).pose("scold", at=a(38)).talk(a(38), a(41)).pose("explain", at=a(40)).facing("left", at=a(42)).feel("neutral", at=a(42)).pose("shrug", at=a(42))
    return [look.stage("sg", "#e6eee9", "#c5d8cd", y=1690), column, scales, boss.element(D), leo.element(D)]


# ----------------------------------------------------------------------------- 8. TODAY: what is known, what is on its way and what nobody knows. Without this a piece of news grows old in silence
@v.scene(44, 52, "#dcebf3")
def today(s):
    a, D = s.at, s.duration
    rows = [look.verdict("r0", "¿Hay ley nueva?", "no", a(45), x=450, y=700), look.verdict("r1", "Código voluntario", "ongoing", a(47), x=450, y=840), look.verdict("r2", "¿El próximo?", "unknown", a(49), x=450, y=980)]
    ana = look.who("anchor", "ana", 470, 1850, 1.05).feel("serious").pose("explain").talk(0.2, a(50)).feel("thinking", at=a(49)).pose("shrug", at=a(49))
    return [look.stage("sg", "#dcebf3", "#bcd3e0", y=1690), Group("jolt", y=jolt([a(45), a(47), a(49)], 12), children=rows), ana.element(D)]


# ----------------------------------------------------------------------------- 9. WHAT TO DO: something that whoever watches can check tonight
@v.scene(52, 60, "#fdeccb")
def check_first(s):
    a, D = s.at, s.duration
    cards = [look.card("c0", [look.sheet("i_s", 105, x=-10, y=-8), look.magnifier("i_m", 105, x=36, y=14)], "LEE EL AVISO", a(53), ok=True, x=250, y=700), look.card("c1", [look.gamepad("i_g", 190)], "MODO SIN RED", a(54), ok=True, x=540, y=700),
             look.card("c2", [look.server("i_v", 84, y=62)], "SOLO EN LÍNEA", a(55), x=830, y=700)]
    leo = look.who("player", "leo", 330, 1850, 1.1).feel("curious").pose("think").feel("happy", at=a(53)).pose("ok", at=a(53)).feel("sceptic", at=a(55)).pose("ponder", at=a(55))
    return [look.stage("sg", "#fdeccb", "#f0d6a0", y=1690), ring("rg", a(53), r=300, color="#ffffff", x=250, y=700), Group("cs", y=jolt([a(53), a(54), a(55)], 14), children=cards), leo.element(D), look.pet("dog", "shiba", x=770, y=1850, size=1.1).sit().feel("happy").beg(a(57)).sit(a(59)).element(D)]


@v.scene(60, 64, "#2f2a45")
def again(s):
    return looped(s, 60, switched_off)
