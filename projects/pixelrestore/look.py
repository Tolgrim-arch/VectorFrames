"""The clinic for sprites, in the style vector-irasutoya. What is real (slime, rash, cure, potion, studio) comes from assets/: see research.md."""

from collections import Counter
from functools import cache
from pathlib import Path as File

from vectorframes import Group, Path, Picture, Rect, Text, keys, sprite
from vectorframes.animation import loop
from vectorframes.images import read_pixels
from vectorframes.irasuto import Irasuto
from vectorframes.irasuto_props import FONT, desk, magnifier, monitor, sheet  # noqa: F401
from vectorframes.shapes import pixel_art

ASSETS = File(__file__).parent / "assets"
W, H, FLOOR, BED = 1080, 1920, 1500, 1180
PALETTE = {"wall": "#e8f5f1", "floor": "#cfe6df", "slime": "#36d0c7", "rash": "#f0566a", "navy": "#46525c", "number": "#fbc93d", "ink": "#4a4048"}
INK, NAVY, RED, YELLOW = PALETTE["ink"], PALETTE["navy"], PALETTE["rash"], PALETTE["number"]
GREY = "#a9b8b4"

CAPTIONS = "clean"
CAPTION_OPTIONS = {"size": 66, "weight": 800, "family": FONT, "color": INK, "active": "#d9405a", "plate": "#ffffff", "plate_opacity": 0.94}
TEXT_STYLE = {"size": 66, "weight": 800, "color": INK, "y": 335, "family": FONT}
NEAR = 0.8                                                    # the camera stands back: the panel, the patient and its bed fit in what the apps leave free


def framed(els):
    """A scene drawn for the whole frame, smaller and higher. Its walls and floor are three frames wide, so no edge is seen."""
    return [Group("framed", x=W / 2, y=94, children=[Group("framed_in", x=-W / 2, children=list(els))]).scale(NEAR)]

SRC_W, SRC_H, COLS, ROWS = 619, 414, 30, 20
CELL, CELL_Y, OFF = SRC_W / COLS, SRC_H / ROWS, 1.71          # measured by the analyser of PixelRestore
GLINT = (20, 10)                                              # column and row of the white square in an eye
BERRY = {"#36d0c7": "#f0566a", "#6aede0": "#ff919e", "#1b7b7d": "#b52f4a", "#0e8c8c": "#c9384f", "#0ebcb2": "#e0455c", "#62dad1": "#fb7f8e", "#2eeac5": "#ffd27a"}


def es(v):
    return f"{round(v):,}".replace(",", ".")


# ---------------------------------------------------------------- people
def leo(x, y=FLOOR, size=1.15, **kw):
    return Irasuto("leo", x=x, y=y, size=size, hair="spiky", hair_color="#3b2620", top="hoodie", top_color="#6fa8d6", bottom="trousers", bottom_color="#5b6b86", **kw)


def doctor(x, y=FLOOR, size=1.15, **kw):
    return Irasuto("doc", x=x, y=y, size=size, hair="bun", hair_color="#231a1d", skin="#dc9a5f", top="coat", top_color="#ffffff", accent="#7fb8a8", bottom="trousers", bottom_color="#46525c", extras=("glasses",), **kw)


# ---------------------------------------------------------------- the clinic
def clinic(sign_=True):
    out = [Rect("wall", x=W / 2, y=705, w=W * 3, h=1410 + 600, fill=PALETTE["wall"]), Rect("floor", x=W / 2, y=1410 + 500, w=W * 3, h=1000, fill=PALETTE["floor"]), Rect("skirt", x=W / 2, y=1400, w=W * 3, h=20, fill="#b9d8cf")]
    return Group("clinic", children=[*out, *([sign("sign", 172, 360)] if sign_ else [])])


def sign(id, x, y):
    cross = "M-17 -50H17V-17H50V17H17V50H-17V17H-50V-17H-17Z"
    return Group(id, x=x, y=y, children=[Rect(f"{id}_b", w=264, h=220, r=26, fill="#ffffff", stroke=GREY, stroke_width=4), Path(f"{id}_c", y=-32, d=cross, fill=RED),
                                         Text(f"{id}_t", y=66, text="PixelRestore", size=39, weight=800, family=FONT, fill=INK)])


def panel(id, children, x=700, y=360, w=640, h=240):
    return Group(id, x=x, y=y, children=[Rect(f"{id}_arm", y=-h / 2 - 200, w=26, h=400, fill=GREY), Rect(f"{id}_f", w=w, h=h, r=34, fill=NAVY), Rect(f"{id}_g", w=w - 32, h=h - 32, r=22, fill="#5d6c78"), *children])


def big(id, text, size=150, color="#ffffff", **kw):
    return Text(id, text=text, size=size, weight=800, family=FONT, fill=color, **{"y": -22, **kw})


def small(id, text="colores", **kw):
    return Text(id, text=text, size=46, weight=800, family=FONT, fill="#d8ece6", **{"y": 74, **kw})


def bed(id="bed"):
    return Group(id, children=[Rect(f"{id}_l", x=170, y=1330, w=30, h=190, r=8, fill=GREY), Rect(f"{id}_r", x=910, y=1330, w=30, h=190, r=8, fill=GREY),
                               Rect(f"{id}_sheet", x=540, y=1262, w=960, h=150, r=16, fill="#ffffff", stroke=GREY, stroke_width=4), Rect(f"{id}_top", x=540, y=BED + 16, w=1010, h=52, r=26, fill="#a9d6ca")])


# ---------------------------------------------------------------- the patient
def breath(t0=0.0):
    return loop((0, 1.0), (1.1, 1.022, "sine_in_out"), (2.2, 1.0, "sine_in_out"))


def patient(id, *els, x=540, y=BED, w=860, alive=True, hop=None):
    """Whatever is given, drawn 860 px wide around (0, -h/2), resting on (x, y)."""
    k = w / 860
    g = Group(id, x=x, y=y, children=list(els)).scale(k)
    if alive:
        g.scale_y = loop((0, k), (1.1, k * 1.022, "sine_in_out"), (2.2, k, "sine_in_out"))
    if hop is not None:
        g.y = keys((hop, y), (hop + 0.16, y - 70, "out"), (hop + 0.34, y, "in"), (hop + 0.42, y - 14, "out"), (hop + 0.5, y, "in"))
    return g


SH = 860 * SRC_H / SRC_W
PX = 860 / COLS


def slime(id="raw", kind="slime", **kw):
    return Picture(id, src=ASSETS / f"{kind}.png", w=860, y=-SH / 2, **kw)


def cured(id="cured", recolour=None, **kw):
    g = sprite(id, ASSETS / "slime_30x20.png", PX, recolour=recolour, y=-SH / 2, **kw)
    g.scale_y = SH / (PX * ROWS)
    return g


def crown(id="crown", **kw):
    """The leaves of a strawberry, in pixels of the same size as the slime."""
    return pixel_art(id, ["....d.....", "....gd....", ".gg.gg.gg.", "ggggdgggg.", ".dg.gd.gd."], {"g": "#5fb760", "d": "#3f9150"}, PX, x=PX * 0.2, y=-SH - PX * 0.9, **kw)


def grid_x(i):
    return min(SRC_W, OFF + CELL * i) * 860 / SRC_W - 430


def grid_lines(id, xs=None, ys=None):
    """(vertical lines, horizontal lines) of the 30 x 20 grid, in the patient's coordinates."""
    vs = [Path(f"{id}v{i}", d=f"M{grid_x(i):.1f} 0V{-SH:.1f}", fill=None, stroke=YELLOW, stroke_width=4) for i in range(COLS + 1)]
    hs = [Path(f"{id}h{i}", d=f"M-430 {-SH * i / ROWS:.1f}H430", fill=None, stroke=YELLOW, stroke_width=4) for i in range(ROWS + 1)]
    return vs, hs


@cache
def rhythm():
    """How much the colour changes between each column of the real file and the next one: what the analyser measures."""
    rows = read_pixels(ASSETS / "slime.png")
    rgb = [[(int(c[1:3], 16), int(c[3:5], 16), int(c[5:], 16)) if c else None for c in r] for r in rows]
    return [sum(sum(abs(a - b) for a, b in zip(r[x], r[x + 1], strict=True)) for r in rgb if r[x] and r[x + 1]) / len(rgb) for x in range(SRC_W - 1)]


def pulse_d(y=0, high=105):
    e = rhythm()
    top = max(e)
    pts = [f"{(x + 1) * 860 / SRC_W - 430:.1f} {y - high * (v / top) ** 0.6 if v > 3 else y:.1f}" for x, v in enumerate(e)]
    return "M-540 {0}L{1}L540 {0}".format(y, "L".join(pts))


@cache
def turquoises(n=11):
    """The n most frequent colours of the file among those that look like its main turquoise."""
    c = Counter(p for r in read_pixels(ASSETS / "slime.png") for p in r if p)
    near = [p for p, _ in c.most_common() if max(abs(int(p[i:i + 2], 16) - v) for i, v in ((1, 54), (3, 208), (5, 199))) < 14]
    return near[:n]


def strip(id, color, angle, length=780, w=190):
    """A sample of the paint shop: its code runs along the edge that the next strip leaves in view."""
    return Group(id, rotation=angle, children=[Rect(f"{id}_p", y=-length / 2, w=w, h=length, r=18, fill="#ffffff", stroke=GREY, stroke_width=3), Rect(f"{id}_c", y=-length / 2 - 40, w=w - 22, h=length - 102, r=10, fill=color),
                                               Text(f"{id}_h", x=-w / 2 + 46, y=-length + 170, rotation=-90, text=color.upper(), size=46, weight=800, family=FONT, fill="#125654")])


def frame(id, inside, w=880, h=640, **kw):
    return Group(id, children=[Rect(f"{id}_a", w=w, h=h, r=16, fill="#e0a640"), Rect(f"{id}_b", w=w - 44, h=h - 44, r=8, fill="#f5cf72"), Rect(f"{id}_c", w=w - 84, h=h - 84, r=4, fill="#c98a2c"), Rect(f"{id}_d", w=w - 100, h=h - 100, fill="#fffaf0"), *inside], **kw)


def potion(id, kind="potion", h=560, **kw):
    """The other patient; kind: potion (the file), potion_13x17, potion_38x52 (results of the program)."""
    if kind == "potion":
        return Picture(id, src=ASSETS / "potion.png", h=h, **kw)
    rows = int(kind.split("x")[1])
    return sprite(id, ASSETS / f"{kind}.png", h / rows, **kw)


def drop(id, r=70, color=RED, **kw):
    return Group(id, children=[Path(f"{id}_d", d=f"M0 {-1.9 * r}C{0.3 * r} {-1.1 * r} {r} {-0.5 * r} {r} {0.1 * r}A{r} {r} 0 0 1 {-r} {0.1 * r}C{-r} {-0.5 * r} {-0.3 * r} {-1.1 * r} 0 {-1.9 * r}Z", fill=color), Path(f"{id}_s", d=f"M{-0.55 * r} {0.1 * r}A{0.55 * r} {0.55 * r} 0 0 0 {-0.1 * r} {0.62 * r}", fill=None, stroke="#ffb3bd", stroke_width=r * 0.16)], **kw)


# ---------------------------------------------------------------- styleframes
def _opening():
    return [clinic(), panel("scr", [big("n", "12.218"), small("c")]), bed(), patient("p", slime())]


def _rash():
    who = leo(205).feel("scared").pose("despair")
    return [clinic(), panel("scr", [big("n", "12.218"), small("c")]), bed(), patient("p", slime(kind="slime_rash"), x=720, w=640), who.element(1)]


def _xray():
    vs, hs = grid_lines("g")
    return [clinic(), panel("scr", [big("n", "30 × 20"), small("c", "cuadros")]), bed(), patient("p", slime(), *vs, *hs, alive=False), Path("pulse", x=540, y=1322, d=pulse_d(), fill=None, stroke=RED, stroke_width=8)]


def _berry():
    return [clinic(), panel("scr", [big("n", "10"), small("c")]), bed(), patient("p", cured(recolour=BERRY), crown())]


STYLEFRAMES = {"apertura": _opening, "sarpullido": _rash, "pulso": _xray, "fresa": _berry}
