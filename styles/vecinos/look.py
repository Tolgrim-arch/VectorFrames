"""The style Vecinos as code: art.md and every scene of this video use these pieces. Read it first: python -m vectorframes styles vecinos
Add the places, objects and people of this story below, and the frames in STYLEFRAMES. Colours can change; keep them muted and warm."""

from vectorframes import Gradient, Group, Path, Rect
from vectorframes.colour import haze, light, shadow
from vectorframes.drawing import curve, soft
from vectorframes.nature import bush
from vectorframes.painted import Painted

W, H, FLOOR = 1080, 1920, 1500            # FLOOR: where people stand, above the captions
PALETTE = {"air": "#f3dcc0", "dusk": "#f0c9a4", "ground": "#d3a383", "brick": "#b0564a", "mustard": "#d9b45a", "teal": "#5f7f78", "ink": "#3a2a26"}
AIR, INK = PALETTE["air"], PALETTE["ink"]
WALLS = ("#7f94a0", "#8fa58f", "#c9806a", "#d9b06a")

CAPTIONS = "clean"
CAPTION_OPTIONS = {"y": 1640, "size": 66, "weight": 800, "color": INK, "active": INK, "plate": AIR, "plate_opacity": 0.94}
TEXT_STYLE = {"size": 92, "weight": 800, "color": INK, "y": 330}


# ---------------------------------------------------------------- people: painted, each one with a body and a face of their own
def person(id, x, y=FLOOR, size=1.3, **who):
    """who: body, face=Face(...), skin, hair, clothes... Say them once, here, and the same person returns in every scene. Then .feel, .pose, .gaze, .talk and .element(seconds)."""
    return Painted(id, x=x, y=y, size=size, **who)


# ---------------------------------------------------------------- the world: clean, paler than the people, and painted only where it is touched
def paint(id, *elements, **kw):
    """An object that somebody uses, or that matters: with the same brush as the people."""
    return Group(id, finish="gouache", children=list(elements), **kw)


def sky(id="sky", top=PALETTE["dusk"]):
    return Rect(id, x=W / 2, y=H / 2, w=W, h=H, fill=Gradient((top, AIR), angle=90))


def hills(id="hills", y=900, color="#c98a6e"):
    return Path(id, y=y, d=curve([(-50, 120, "corner"), (180, 10), (520, 90), (840, -30), (1130, 60, "corner"), (1130, 700, "corner"), (-50, 700, "corner")]), fill=haze(color, AIR, 0.5))


def house(id, x, w, top, color, base=FLOOR - 90, far=0.38):
    """x: its left side. far: 0 near, 1 lost in the air."""
    c, box = haze(color, AIR, far), lambda a, b, t, u, r=3: soft([(a, t), (b, t), (b, u), (a, u)], r)
    rows = range(int(top + 80), int(base - 230), 210)
    panes = "".join(box(x + w * u, x + w * u + 62, y, y + 104, 5) for y in rows for u in (0.14, 0.56))
    door = Path(f"{id}_d", d=box(x + w * 0.36, x + w * 0.36 + 92, base - 190, base, 6), fill=shadow(c, 0.35))
    return Group(id, children=[Path(f"{id}_w", d=box(x, x + w, top, base), fill=c), Path(f"{id}_s", d=box(x + w * 0.76, x + w, top, base), fill=shadow(c, 0.16)),
                               Path(f"{id}_r", d=box(x - 18, x + w + 18, top - 30, top + 12), fill=shadow(c, 0.4)), Path(f"{id}_v", d=panes, fill=light(AIR, 0.3)), door])


def ground(id="ground", y=FLOOR - 90, color=PALETTE["ground"]):
    return Group(id, children=[Rect(f"{id}_g", x=W / 2, y=(y + H) / 2, w=W, h=H - y, fill=color), Rect(f"{id}_k", x=W / 2, y=y + 8, w=W, h=16, fill=shadow(color, 0.25))])


def street(id="street"):
    """A whole background: sky, hills, houses, ground and two bushes."""
    return [sky(f"{id}_sky"), hills(f"{id}_hills"), house(f"{id}_a", -90, 420, 760, WALLS[0]), house(f"{id}_b", 400, 300, 930, WALLS[1]), house(f"{id}_c", 740, 420, 690, WALLS[2]), ground(f"{id}_ground"),
            paint(f"{id}_green", bush(f"{id}_g1", 250, x=370, y=FLOOR - 86, color="#7f8f62"), bush(f"{id}_g2", 230, x=1050, y=FLOOR - 86, color="#7f8f62", seed=2))]


def room(id="room", wall="#8fa58f", floor="#b98a68", window=True):
    """An interior: wall, floor, skirting and a window with the evening outside."""
    c, y = haze(wall, AIR, 0.35), FLOOR - 90
    pane = [Rect(f"{id}_f", x=770, y=700, w=380, h=470, fill=light(c, 0.45)), Rect(f"{id}_o", x=770, y=700, w=330, h=420, fill=Gradient((PALETTE["dusk"], AIR), angle=90)),
            Path(f"{id}_x", d="M763 490H777V910H763ZM605 693H935V707H605Z", fill=light(c, 0.45))] if window else []
    return [Rect(f"{id}_wall", x=W / 2, y=y / 2, w=W, h=y, fill=c), *pane, Rect(f"{id}_floor", x=W / 2, y=(y + H) / 2, w=W, h=H - y, fill=floor), Rect(f"{id}_skirt", x=W / 2, y=y - 14, w=W, h=28, fill=light(c, 0.4))]


STYLEFRAMES = {}      # "name": function returning a list of elements (the first one covers the background). Draw 2 to 4 of this story
