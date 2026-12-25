"""Composition of pixelrestore. storyboard.md drives timing, camera and text; look.py holds the pieces."""

from pathlib import Path as File

from vectorframes import Ellipse, Group, Path, Picture, Rect, Storyboard, Text, keys
from vectorframes.motion import counter
from vectorframes.project import project_audio, project_look, project_words
from vectorframes.shapes import visible

HERE = File(__file__).parent
L = look = project_look(HERE)
words = project_words(HERE)
board = Storyboard.load(HERE / "storyboard.md", words)
OUT, INTO = "out", "in"


def shown(t0, t1=None):
    return visible(t0, t1) if t0 > 0 else keys((0, 1), (t1, 1, "hold"), (t1 + 0.001, 0, "hold")) if t1 else 1.0


def nudge(t, k=0.09):
    return keys((t, 1), (t + 0.09, 1 + k, OUT), (t + 0.3, 1, "smooth"))


@board.scene("paciente")
def paciente(s):
    ten, more = s.T("diez colores"), s.T("más")
    end = s.T("diez mil") + 0.35
    first = Group("ten", opacity=shown(0, more), children=[L.big("ten_t", "10")]).scale(nudge(ten))
    roll = Group("roll", opacity=shown(more), children=[counter("n", 10, 12218, more, end - more, form=L.es, y=-22, size=150, weight=800, family=L.FONT, fill="#ffffff", ease=INTO)])
    scr = L.panel("scr", [first, roll, L.small("c")])
    scr.x = keys((end, 700), *[(end + 0.04 * i, 700 + 14 * (-1) ** i * 0.7 ** i, "linear") for i in range(1, 8)], (end + 0.36, 700))
    return [L.clinic(), scr, L.bed(), L.patient("p", L.slime(), hop=end)]


@board.scene("sarpullido")
def sarpullido(s):
    ask, red, hit, rash = s.T("pixel art"), s.T("rojo"), s.T("turquesa"), s.T("sarpullido") + 0.12
    who = L.leo(205).feel("proud").pose("point_up").feel("happy", at=red - 0.5).pose("rest", at=red - 0.3).gaze(0.8, -0.6, at=red).gaze(0.9, 0.1, at=hit)
    who.feel("scared", at=rash + 0.18).pose("despair", at=rash + 0.18)
    order = Group("order", x=338, y=602, rotation=-2, children=[
        Rect("o_p", w=580, h=196, r=10, fill="#ffffff", stroke=L.GREY, stroke_width=4),
        Text("o_a", text="Pedido a la IA:", y=-48, size=40, weight=800, family=L.FONT, fill="#6b8a83"),
        Text("o_b", text="«crisp 16-bit pixel art»", y=26, size=45, weight=800, family=L.FONT, fill=L.INK)])
    order.scale(keys((0, 0.86), (ask, 0.86), (ask + 0.25, 0.97, "smooth")))
    order.y = keys((red - 0.35, 602), (red - 0.05, -200, INTO))
    dr = L.drop("drop", 62, x=712, y=keys((red - 0.1, -80), (red + 0.35, 640, OUT), (hit + 0.05, 640), (hit + 0.32, 860, INTO)), opacity=shown(red - 0.1, hit + 0.32))
    splash = [Ellipse(f"sp{i}", x=keys((hit + 0.32, 712), (hit + 0.75, 712 + dx, OUT)), y=keys((hit + 0.32, 800), (hit + 0.52, 800 - up, OUT), (hit + 0.78, 860, INTO)), rx=r, fill=L.RED, opacity=shown(hit + 0.32, hit + 0.78))
              for i, (dx, up, r) in enumerate(((-150, 90, 17), (-70, 150, 12), (40, 170, 16), (130, 110, 11)))]
    ill = L.patient("p", Group("clean", opacity=shown(0, rash), children=[L.slime()]), Group("ill", opacity=shown(rash), children=[L.slime("rash", "slime_rash")]), x=712, w=625)
    ill.x = keys((rash, 712), *[(rash + 0.045 * i, 712 + 22 * (-1) ** i * 0.82 ** i, "linear") for i in range(1, 13)], (rash + 0.6, 712))
    return [L.clinic(), L.panel("scr", [L.big("n", "12.218"), L.small("c")]), L.bed(), ill, *splash, dr, who.element(s.duration), order]


@board.scene("muestrario")
def muestrario(s):
    t, almost = s.T("turquesa"), s.T("casi")
    tones = L.turquoises(11)
    fan = [L.strip(f"st{i}", c, keys((t - 0.25, -32), (t + 0.75, -32 + 5.4 * i, (0.3, 0, 0.1, 1)))) for i, c in enumerate(tones)]
    doc = L.doctor(905, 1500, 1.2, turn=-0.5).feel("neutral").gaze(-0.8, -0.5).feel("sceptic", at=almost - 0.1).gaze(-0.9, -0.4, at=almost)
    doc.pose("rest").pose("think", at=almost - 0.05)
    s.text_style.update(y=400, size=62)
    return [L.clinic(False), Group("fan", x=480, y=1420, children=[*fan, Ellipse("pin", y=-40, rx=20, fill=L.GREY)]), doc.element(s.duration)]


@board.scene("cuadrito")
def cuadrito(s):
    near = s.T("debería")
    k, col, row = 860 / L.SRC_W, *L.GLINT                                     # the glint of an eye: one white square
    cx, cy = L.OFF + L.CELL * (col + 0.5) - 2.7, L.OFF + L.CELL_Y * (row + 0.5) - 1.6   # this square is drawn that far from its place
    px, py = (cx - L.SRC_W / 2) * k, (cy - L.SRC_H / 2) * k                   # the same point, from the middle of the slime
    a, b, big = near - 0.1, near + 1.15, 27.0
    steps = [(a + (b - a) * i / 30, i / 30) for i in range(31)]
    ease = keys((0, 0), (1, 1, (0.6, 0, 0.15, 1)))
    zs = [(t, big ** ease.value(v), ease.value(v)) for t, v in steps]
    # the point goes from where it is to the middle of the frame, in proportion to how much has been magnified
    way = lambda z: (1 - 1 / z) / (1 - 1 / big)
    sx, sy = 540 + px, 880 + py
    world = Group("world", x=keys(*[(t, sx + (540 - sx) * way(z), "linear") for t, z, _ in zs]), y=keys(*[(t, sy + (900 - sy) * way(z), "linear") for t, z, _ in zs]),
                  children=[Group("inner", x=-px, y=-py, children=[Picture("raw", src=L.ASSETS / "slime.png", w=860, pixelated=True)]),
                            Rect("cell", w=L.CELL * k, h=L.CELL_Y * k, fill=None, stroke=L.YELLOW, stroke_width=0.55, opacity=shown(a))])
    world.scale(keys(*[(t, z, "linear") for t, z, _ in zs]))
    t0 = s.T("cuadrito")
    ring = Rect("ring", x=sx, y=sy, w=58, h=58, r=8, fill=None, stroke=L.YELLOW, stroke_width=12, opacity=shown(t0, a + 0.12)).scale(keys((t0, 3.2), (t0 + 0.35, 1, OUT)))
    s.text_style.update(plate="#ffffff", radius=26, size=60, width=800)
    return [Rect("bg", x=540, y=960, w=1200, h=2000, fill=L.PALETTE["wall"]), world, ring]


@board.scene("retrato")
def retrato(s):
    turn = s.T("pixel art") + 0.42                                             # in the pause
    who = L.leo(185, 1520, 0.95, turn=0.4).feel("proud").pose("hips").gaze(0.6, -0.9).feel("surprised", at=turn + 0.3).gaze(0.6, -0.9, at=turn + 0.3)
    fr = L.frame("fr", [Picture("pic", src=L.ASSETS / "slime.png", w=600)], x=560, y=580)
    fr.scale_x = keys((turn, 1), (turn + 0.5, 0.022, (0.5, 0, 0.6, 1)))
    plate = Group("plate", x=590, y=960, children=[Rect("pl", w=520, h=74, r=10, fill="#f5cf72"), Text("pt", text="Slime, 256.266 píxeles", size=40, weight=800, family=L.FONT, fill="#7a5420")])
    return [Rect("wall", x=540, y=605, w=3240, h=1700, fill="#fdf3dd"), Rect("floor", x=540, y=1930, w=3240, h=1000, fill="#e9d6b4"), Rect("sk", x=540, y=1432, w=3240, h=22, fill="#dcc496"),
            Path("wire", d="M560 200L400 285M560 200L720 285", fill=None, stroke="#b98252", stroke_width=5, opacity=shown(0, turn)), Ellipse("nail", x=560, y=200, rx=11, fill="#8a6238"), fr, plate, who.element(s.duration)]


@board.scene("pulso")
def pulso(s):
    a, hidden, thirty = s.T("bordes"), s.T("escondida"), s.T("treinta")
    b = s.T("distancia") + 0.3
    vs, hs = L.grid_lines("g")
    for i, v in enumerate(vs):                                                 # each line grows when the pulse passes under it
        t = a + (b - a) * (L.grid_x(i) + 540) / 1080
        v.draw = keys((t, 0), (t + 0.3, 1, OUT))
    for i, h in enumerate(hs):
        h.draw = keys((hidden - 0.35 + 0.035 * i, 0), (hidden + 0.1 + 0.035 * i, 1, OUT))
    line = Path("pulse", x=540, y=1322, d=L.pulse_d(), fill=None, stroke=L.RED, stroke_width=8, draw=keys((a, 0), (b, 1, "linear")))
    dot = Ellipse("dot", x=keys((a, 0), (b, 1080, "linear")), y=1322, rx=15, fill=L.RED, opacity=shown(a, b))
    m0, m1 = s.T("mide"), hidden - 0.4                                         # one square at a time, at the measured step
    at = lambda i: m0 + (m1 - m0) * i / L.COLS
    ruler = Rect("ruler", x=keys((0, L.grid_x(0) + L.PX / 2), *[(at(i), L.grid_x(i) + L.PX / 2, "hold") for i in range(L.COLS)]), y=-L.SH / 2, w=L.PX, h=L.SH, fill=L.YELLOW, opacity=keys((0, 0), (m0, 0.8, "hold"), (m1, 0, "hold")))
    num = Group("num", opacity=shown(thirty - 0.05), children=[L.big("n", "30 × 20", color="#ffe08a"), L.small("c", "cuadros")])
    old = Group("old", opacity=shown(0, thirty - 0.05), children=[L.big("n0", "12.218"), L.small("c0")])
    s.text_style.update(y=536, size=52)
    return [L.clinic(), L.panel("scr", [num.scale(nudge(thirty)), old]), L.bed(), L.patient("p", L.slime(), ruler, *vs, *hs, alive=False), line, dot]


@board.scene("fresa")
def fresa(s):
    a, b = s.T("un solo color") - 0.1, s.T("cuadro") + 0.25
    ten, seven, berry = s.T("Diez"), s.T("siete"), s.T("fresa")
    edge = keys((a, -430), *[(a + (b - a) * i / 30, L.grid_x(i) if i < 30 else 470, "hold") for i in range(1, 31)])
    # two still windows whose common side is `edge`: the clean slime on its left, the raw one with its grid on its right
    far = lambda k: keys(*[(q.t, k * q.value, q.ease) for q in edge.keys])
    vs, hs = L.grid_lines("g")
    raw = Group("raw_w", x=far(1), clip=Rect("raw_c", x=450, y=-L.SH / 2, w=900, h=L.SH + 60), children=[Group("raw_i", x=far(-1), children=[L.slime(), *vs, *hs])])
    clean = Group("clean_w", x=far(1), clip=Rect("clean_c", x=-450, y=-L.SH / 2, w=900, h=L.SH + 60), children=[Group("clean_i", x=far(-1), children=[L.cured()])])
    t = seven + 0.12
    who = L.patient("p", Group("before", opacity=shown(0, t), children=[clean, raw]), Group("after", opacity=shown(t), children=[L.cured("red", L.BERRY)]),
                    Group("leaf", y=keys((berry - 0.05, -420), (berry + 0.22, 0, INTO)), opacity=shown(berry - 0.05), children=[L.crown()]), alive=False, hop=berry + 0.24)
    roll = counter("n", 12218, 10, a, b - a, form=L.es, y=-22, size=150, weight=800, family=L.FONT, fill="#ffffff", ease="linear")
    chips = []
    names = ["#36d0c7", "#6aede0", "#62dad1", "#0ebcb2", "#0e8c8c", "#1b7b7d", "#2eeac5", "#211d36", "#302330", "#fbfffe"]
    for i, c in enumerate(names):
        t0 = ten + 0.04 * i
        x, y = 135 + 90 * i, 1262
        chips.append(Rect(f"ch{i}", x=x, y=y, w=74, h=74, fill=c, stroke="#dfe8e5", stroke_width=3 if i == 9 else 0, opacity=shown(t0, t if c in L.BERRY else None)).scale(keys((t0, 0.4), (t0 + 0.16, 1, OUT))))
        if c in L.BERRY:
            chips.append(Rect(f"cr{i}", x=x, y=y, w=74, h=74, fill=L.BERRY[c], opacity=shown(t)).scale(keys((t, 1.18), (t + 0.25, 1, OUT))))
    return [L.clinic(), L.bed(), *chips, who, L.panel("scr", [Group("roll", children=[roll]).scale(nudge(ten)), L.small("c")])]   # the leaves fall from behind the screen


@board.scene("ordenador")
def ordenador(s):
    fail, fix = s.T("no acierta") - 0.1, s.T("corriges")
    w = 930
    sw, sh = w * 0.91, w * 0.54
    bg = lambda id: Rect(id, w=sw, h=sh, fill="#1d2126")
    one = Group("one", opacity=shown(0, fail), children=[Picture("app", src=L.ASSETS / "studio.png", w=sw, crop=(240, 100, 1260, 748))])

    def tag(id, text, y, on):
        return Group(id, x=sw / 2 - 165, y=y, children=[Rect(f"{id}_b", w=270, h=92, r=16, fill="#333a42"), Rect(f"{id}_o", w=270, h=92, r=16, fill=L.YELLOW, opacity=on), Text(f"{id}_t", text=text, size=50, weight=800, family=L.FONT, fill="#ffffff"),
                                                         Text(f"{id}_u", text=text, size=50, weight=800, family=L.FONT, fill=L.INK, opacity=on)])

    t = fix + 0.12
    two = Group("two", opacity=shown(fail), children=[bg("bg2"), Group("bad", x=-150, opacity=shown(0, t), children=[L.potion("bad_p", "potion_13x17", 440)]), Group("good", x=-150, opacity=shown(t), children=[L.potion("good_p", "potion_38x52", 440)]),
                                                      tag("t1", "13 × 17", -62, shown(0, t)), tag("t2", "38 × 52", 62, shown(t)).scale(keys((t - 0.1, 1), (t, 0.92), (t + 0.2, 1, OUT)))])
    cursor = Path("cur", d="M0 0V62L16 48L28 74L40 68L28 43H50Z", fill="#ffffff", stroke=L.INK, stroke_width=5, x=keys((fail, 1000), (fail + 0.3, 1000), (t - 0.12, 818, "smooth")), y=keys((fail, 1000), (fail + 0.3, 1000), (t - 0.12, 722, "smooth")), opacity=shown(fail))
    who = L.leo(190, 1560, 1.0, turn=0.5).feel("happy").gaze(0.7, -0.8).feel("confused", at=fail + 0.15).gaze(0.7, -0.7, at=fail + 0.15).feel("joyful", at=t + 0.15).pose("thumb", at=t + 0.15)
    s.text_style.update(y=318, size=58, until=fail - 0.05)
    screen = L.monitor("mon", w, screen=[one, two], x=560, y=1100)
    return [L.clinic(False), Rect("table", x=600, y=1118, w=1100, h=36, r=8, fill="#c89058"), Rect("leg", x=930, y=1330, w=44, h=390, fill="#a9713c"), screen, cursor, who.element(s.duration)]


@board.scene("siguiente")
def siguiente(s):
    go, count = s.T("suéltale"), s.T("cuántos")
    end = count + 0.95
    hops = lambda x0, x1, t0, n, dt=0.34: ([(t0 + dt * i, x0 + (x1 - x0) * i / n, "linear") for i in range(n + 1)], [v for i in range(n) for v in ((t0 + dt * (i + 0.5), 1540 - 60, OUT), (t0 + dt * (i + 1), 1540, INTO))])
    xs, ys = hops(215, -420, go - 0.3, 4)
    berry = L.patient("b", L.cured("red", L.BERRY), L.crown(), x=keys(*xs), y=1540, w=260, alive=False)
    berry.y = keys((go - 0.3, 1540), *ys)
    t = go + 0.1
    pot = Group("pot", x=keys((t, 800), (t + 0.62, 440, "linear")), y=keys((t, 1480), (t + 0.34, 960, OUT), (t + 0.62, L.BED, INTO)), children=[
        L.potion("pp", "potion", 560, y=-280),
        Group("turn", x=0, y=-190, rotation=-6, scale_x=1.4, scale_y=1.4, opacity=shown(0, t + 0.62), children=[Rect("tk", w=210, h=120, r=12, fill=L.YELLOW), Text("tt", text="turno 2", size=52, weight=800, family=L.FONT, fill=L.INK)])])
    pot.scale(keys((t, 0.44), (t + 0.62, 1, "linear")))
    zero = Group("zero", opacity=shown(0, count), children=[L.big("z", "0")])
    roll = Group("roll", opacity=shown(count), children=[counter("n", 0, 29546, count, end - count, form=L.es, y=-22, size=150, weight=800, family=L.FONT, fill="#ffffff", ease=INTO)])
    doc = L.doctor(858, 1510, 1.15, turn=-0.4).feel("neutral").gaze(-0.6, 0.3).pose("clasp", at=go).feel("surprised", at=end).pose("cheeks", at=end).gaze(-0.6, -0.5, at=end)
    s.text_style.update(y=552, size=44)
    return [L.clinic(), L.panel("scr", [zero, roll, L.small("c")]), Group("behind", children=[doc.element(s.duration)]), L.bed(), berry, pot]


for name in ("paciente", "sarpullido", "muestrario", "retrato", "pulso", "fresa", "ordenador", "siguiente"):       # all but the square that is magnified, which is not a place
    board.draw[name] = lambda s, f=board.draw[name]: L.framed(f(s))

composition = board.build(captions=look.CAPTIONS, caption_options=look.CAPTION_OPTIONS, text_style=look.TEXT_STYLE)
composition.audio = project_audio(HERE)
