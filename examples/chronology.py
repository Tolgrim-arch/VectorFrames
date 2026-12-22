"""The Línea de Tiempo in its five forms, one scene each: consoles that open one by one, the wait between two games in true time, the road of a repository,
the days of Apollo 11 from the horizon, and two families of handhelds side by side.
    python -m vectorframes preview examples/chronology.py --count 25"""

from vectorframes import Chronology, Composition, Ellipse, Event, Group, Path, Rect, Scene, Text
from vectorframes.drawing import symmetric

INK, PAPER, RED, GOLD, TEAL, BLUE, NIGHT = "#22304a", "#f5efe2", "#d9553f", "#f2c14e", "#2f8f83", "#3f6f9a", "#141b33"

AREA = (70, 150, 1010, 1770)                                                   # nearly all the picture: here there are no captions. In a video leave it out


def box(id, x, y, w, h, fill, r=0, **kw):
    return Rect(id, x=x, y=y, w=w, h=h, r=r, fill=fill, **kw)


def dots(id, spots, r, fill):
    return [Ellipse(f"{id}{i}", x=x, y=y, rx=r, fill=fill) for i, (x, y) in enumerate(spots)]


# ---------------------------------------------------------------- five consoles, only with their masses
odyssey = Group("ody", children=[box("od1", 0, 0, 460, 190, "#f3efe6", 30), box("od2", 0, 62, 460, 66, "#2b2b30", 26), box("od3", 0, -24, 200, 60, "#8a5a3c", 10), box("od4", 0, 62, 120, 20, GOLD, 8)])
atari = Group("ata", children=[Path("at1", d="M-250 80L-222 -76H222L250 80Z", fill="#26242a"), Path("at2", d="M-250 80L-243 34H243L250 80Z", fill="#8a4f2d"),
                               *(box(f"at3{i}", 0, -50 + i * 20, 430 + i * 6, 6, "#4a464f") for i in range(4)), box("at4", 0, -96, 150, 60, "#3b3841", 8), box("at5", 0, -92, 120, 34, RED, 4)])
famicom = Group("fam", children=[box("fa1", 0, 0, 400, 210, "#f3efe6", 22), box("fa2", 0, 74, 400, 62, "#9c2f35", 18), box("fa3", 0, -78, 190, 74, "#9c2f35", 10), box("fa4", 0, -100, 130, 26, GOLD, 4),
                                 box("fa5", -160, -10, 58, 130, "#9c2f35", 10), box("fa6", 160, -10, 58, 130, "#9c2f35", 10), *dots("fa7", [(-160, 30), (160, 30)], 14, GOLD)])
gameboy = Group("gb", children=[Path("gb1", d="M-120 -190H120V130Q120 190 60 190H-120Z", fill="#cfcac0"), box("gb2", 0, -86, 200, 160, "#6b6a78", 14), box("gb3", 4, -86, 134, 118, "#9bb23c", 4),
                                box("gb4", -62, 72, 74, 25, "#2b2b30", 5), box("gb5", -62, 72, 25, 74, "#2b2b30", 5), *dots("gb6", [(38, 86), (84, 62)], 20, "#a03060")])
playstation = Group("psx", children=[box("ps1", 0, 0, 440, 230, "#b9bcc4", 22), box("ps2", 0, 80, 440, 70, "#a1a4ae", 18), Ellipse("ps3", x=0, y=-20, rx=104, ry=78, fill="#cdd0d6"), Ellipse("ps4", x=0, y=-20, rx=26, ry=20, fill="#a1a4ae"),
                                     *dots("ps5", [(-178, -20), (178, -20)], 26, "#8f929c")])
consoles = Chronology("con", [
    Event("1972", "Magnavox Odyssey", "La primera consola para el televisor.", odyssey, "#b8792f"),
    Event("1977", "Atari 2600", "Los juegos se cambian con cartuchos.", atari, RED),
    Event("1983", "Famicom", "Nintendo entra en las casas de Japón.", famicom, "#b03a40"),
    Event("1989", "Game Boy", "La consola cabe en el bolsillo.", gameboy, "#6d8a1f"),
    Event("1994", "PlayStation", "Sony trae el disco y el 3D.", playstation, BLUE)], form="road", area=AREA, color=INK, ink=INK, muted="#dfae55", gaps=True)
consoles.play(at=0.5, every=1.35).whole(at=7.2)

# ---------------------------------------------------------------- the wait, in true time
def disc(id, tone, mark):
    return Group(id, children=[box(f"{id}1", 0, 0, 260, 350, tone, 16), box(f"{id}2", 0, 118, 260, 114, "#ffffff", 16, opacity=0.14), Ellipse(f"{id}3", y=-40, rx=92, fill="#ffffff", opacity=0.92), Ellipse(f"{id}4", y=-40, rx=22, fill=tone),
                               Text(f"{id}5", text=mark, y=118, size=72, weight=900, fill="#ffffff")])


wait = Chronology("gta", [
    Event("1997", "Grand Theft Auto", art=disc("g1", "#b07a2a", "I")), Event("2001", "GTA III", art=disc("g3", "#3f6f9a", "III")), Event("2004", "San Andreas", art=disc("gs", "#4f8f5f", "SA")),
    Event("2008", "GTA IV", art=disc("g4", "#5b6472", "IV")), Event("2013", "GTA V", art=disc("g5", "#2f8f63", "V")), Event("2026", "GTA VI", art=disc("g6", "#c2457f", "VI"))],
    form="tape", area=AREA, color="#ff6f91", ink="#fff4e6", muted="#5a5f8a", card="#ffffff", gaps=True)
wait.play(at=[0.4, 1.4, 2.4, 3.4, 4.4]).go("GTA VI", at=6.7, dur=1.7).whole(at=8.4)

# ---------------------------------------------------------------- the road of a repository
car = Group("car", children=[Path("ca1", d="M-60 -20Q-58 -48 -34 -50L-20 -78Q-16 -86 -4 -86H26Q36 -86 42 -78L58 -50Q78 -46 78 -20Z", fill=INK), Path("ca2", d="M-8 -52L2 -74H26L40 -52Z", fill="#bfe0e6"), Ellipse("ca3", x=-28, y=-16, rx=17, fill="#0f1626"),
                             Ellipse("ca4", x=46, y=-16, rx=17, fill="#0f1626"), Ellipse("ca5", x=-28, y=-16, rx=7, fill=PAPER), Ellipse("ca6", x=46, y=-16, rx=7, fill=PAPER)])
branch = Group("br", children=[Path("br1", d="M-40 90V-90M-40 40Q-40 0 40 -10V-50", fill=None, stroke=RED, stroke_width=16), *dots("br2", [(-40, 90), (-40, -90), (40, -60)], 26, RED)])
cat = Group("cat", children=[Path("ct1", d=symmetric([(0, -66), (34, -66), (78, -104, "corner"), (88, -40), (92, 10), (60, 66), (0, 78)]), fill=INK), *dots("ct2", [(-36, 0), (36, 0)], 15, PAPER)])
deal = Group("deal", children=[box("de1", -46, -46, 82, 82, "#e0603f"), box("de2", 46, -46, 82, 82, "#7fae3f"), box("de3", -46, 46, 82, 82, "#4a9ac0"), box("de4", 46, 46, 82, 82, GOLD)])
robot = Group("rob", children=[box("ro1", 0, -78, 10, 40, INK), Ellipse("ro2", y=-100, rx=14, fill=RED), box("ro3", 0, 0, 190, 130, INK, 46), box("ro4", 0, 4, 140, 66, "#bfe0e6", 33), *dots("ro5", [(-30, 4), (30, 4)], 13, INK)])
road = Chronology("git", [
    Event("2005", "Nace Git", art=branch), Event("2008", "Se abre GitHub", art=cat), Event("2018", "Pasa a Microsoft", art=deal), Event("2021", "Llega Copilot", art=robot)],
    form="path", area=AREA, color=GOLD, ink=INK, muted="#a9c9c0", card="#ffffff", runner=car)
road.play(at=0.5, every=1.4).whole(at=5.9, dur=0.7)

# ---------------------------------------------------------------- four days that come from the horizon
rocket = Group("rk", children=[Path("rk1", d="M-34 70L-74 120V60L-34 10ZM34 70L74 120V60L34 10Z", fill=RED), Path("rk2", d=symmetric([(0, -150), (26, -112), (40, -50), (36, 90, "corner"), (0, 90, "corner")]), fill="#dfe4ee"), Ellipse("rk3", y=-46, rx=16, fill=BLUE),
                                Path("rk4", d="M-24 92H24L0 160Z", fill=GOLD)])
lander = Group("ld", children=[Path("ld1", d="M-50 20L-120 110M50 20L120 110", fill=None, stroke="#8a90a2", stroke_width=12), Path("ld2", d="M-150 112H-90M90 112H150", fill=None, stroke="#8a90a2", stroke_width=14), box("ld3", 0, 24, 150, 74, GOLD, 10),
                                Path("ld4", d="M-64 -14L-76 -60L-40 -104H40L76 -60L64 -14Z", fill="#c3c8d6"), Path("ld5", d="M-38 -44L-16 -72V-44ZM38 -44L16 -72V-44Z", fill=INK)])
step = Group("st", children=[Path("st1", d="M-46 -120Q0 -150 46 -120Q64 -40 44 20Q40 90 34 112Q0 136 -34 112Q-40 90 -44 20Q-64 -40 -46 -120Z", fill="#a7adbd"), *(box(f"st2{i}", 0, -92 + i * 34, 84 - abs(i - 2) * 6, 14, "#7d8498", 6) for i in range(6))])
chute = Group("ch", children=[Path("ch1", d="M-130 -30Q-120 -140 0 -140Q120 -140 130 -30Q87 -52 43 -30Q0 -52 -43 -30Q-87 -52 -130 -30Z", fill=RED), Path("ch2", d="M-43 -32Q-50 -120 0 -140Q50 -120 43 -32Q0 -52 -43 -32Z", fill="#f3efe6"),
                               Path("ch3", d="M-126 -30L-20 70M126 -30L20 70M0 -40V70", fill=None, stroke=INK, stroke_width=5), Path("ch4", d="M-24 66H24L48 124H-48Z", fill="#8a90a2")])
moon = Chronology("moon", [
    Event("1969-07-16 13:32", "Despega Apolo 11", art=rocket, color=RED), Event("1969-07-20 20:17", "Toca la Luna", art=lander, color="#b0740f"),
    Event("1969-07-21 02:56", "El primer paso", art=step, color=BLUE), Event("1969-07-24 16:50", "De vuelta en el mar", art=chute, color=TEAL)],
    form="depth", area=AREA, ink=INK, muted="#3a4675", card="#f7f3ea")
moon.play(at=0.5, every=1.6).whole(at=7.0)
stars = [Ellipse(f"s{i}", x=(i * 397) % 1080, y=(i * 211) % 160 + 16, rx=2 + i % 3, fill="#ffffff", opacity=0.7) for i in range(20)]

# ---------------------------------------------------------------- two families, side by side
rivals = Chronology("riv", [
    Event("2004-12-12", "PSP", until="2014-12", lane="Sony"), Event("2011-02-26", "Nintendo 3DS", until="2020-09-16", lane="Nintendo"), Event("2011-12-17", "PS Vita", until="2019-03-01", lane="Sony")],
    form="lanes", area=(70, 330, 1010, 1640), lanes={"Sony": BLUE, "Nintendo": RED}, ink=INK, muted="#c9c1b0")
rivals.go(0, at=0.4).go("Nintendo 3DS", at=2.2, dur=1.5).go("PS Vita", at=2.9).go("2015", at=4.2, dur=1.1).whole(at=5.5, dur=1.2)

composition = Composition(scenes=[
    Scene("road", 8.4, background="#f7d58d").add(consoles.element(8.4)),
    Scene("tape", 9.8, background="#1d1f3f").add(wait.element(9.8)),
    Scene("path", 6.9, background="#dcebe0").add(road.element(6.9)),
    Scene("depth", 8.2, background=NIGHT).add(*stars, Rect("ground", x=0, y=198, w=1080, h=1730, anchor="top_left", fill="#232d56"), moon.element(8.2)),
    Scene("lanes", 6.4, background=PAPER).add(rivals.element(6.4))])
