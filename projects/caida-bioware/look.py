"""How "caida-bioware" looks: art.md in code. A building at night, 12 x 17 windows; behind each light there is a person."""

import math
import random

from vectorframes import Anim, Ellipse, Gradient, Group, Path, Rect, Text, keys
from vectorframes.animation import Layered
from vectorframes.technical import shade

NOCHE, EDIFICIO, LAMPARA, PAPEL, ORDEN = "#0E1A22", "#1C2F3A", "#F4B942", "#E9E1CF", "#C8452F"
TEJADO = "#5C7887"                       # those who wait on the roof: the wall's hue, lighter, because behind them there is only night
MURO_LUZ = shade(EDIFICIO, 0.09)         # ledges and edges of the wall
SUELO = "#C98A2B"                        # floor of a lit room: lamp light on wood
PAPEL_SOMBRA = "#B5AC97"
ORDEN_SOMBRA = "#8E2C1D"

BACKGROUND = NOCHE
DISPLAY = "Inter Display"
CAPTIONS = "clean"
CAPTION_OPTIONS = {"y": 1500, "size": 60, "family": "Inter", "weight": 600, "color": PAPEL, "active": PAPEL, "plate": NOCHE, "plate_opacity": 0.86}
TEXT_STYLE = {"size": 84, "weight": 600, "family": DISPLAY, "color": PAPEL, "x": 90, "y": 230, "align": "start", "enter": "cut",
              "width": 860, "note_size": 44, "note_weight": 500, "leading": 1.08}

EASE, HEAVY = (0.2, 0, 0, 1), (0.8, 0, 0.3, 1)

# ---------------------------------------------------------------- the facade
COLS, ROWS, PX, PY, ROOF = 12, 17, 90, 88, 420
WW, WH = 62, 78
SALA = (4, 9)                            # column, row: always the same window


def center(c, r):
    return 45 + (c - 1) * PX, ROOF + 56 + (r - 1) * PY


ALL = [(c, r) for r in range(1, ROWS + 1) for c in range(1, COLS + 1)]
SHIP_ROWS = dict(zip(range(2, 17), (2, 2, 2, 4, 4, 4, 6, 8, 10, 12, 12, 10, 4, 4, 6), strict=True))
SHIP = [(c, r) for r, n in SHIP_ROWS.items() for c in range(7 - n // 2, 7 + n // 2)]
DRAGON_ART = ["X..........X", "XX..X..X..XX", ".XX.XXXX.XX.", "..XXXXXXXX..", "..X..XX..X..", "..XXXXXXXX..", "...XXXXXX...",
              "...X.XX.X...", "...XXXXXX...", "....X..X....", ".....XX....."]
DRAGON_NEAR = ["X....X", "XX..XX", ".XXXX.", "XXXXXX", "X.XX.X", "XXXXXX", ".XXXX.", ".X..X."]     # the same head, for the roof seen from near
DRAGON = [(c + 4, r + 1) for r, row in enumerate(DRAGON_NEAR) for c, v in enumerate(row) if v == "X"]


def wreck(seed):
    """The ship in loose pieces: blocks moved, a wing turned, rows shifted. Always ninety lights."""
    rnd = random.Random(seed)
    out = set()
    for c, r in SHIP:
        if c <= 4:
            q = (r - 6 + seed % 3, 15 - c - seed % 2)            # the left wing, turned
        elif r <= 6:
            q = (c + 2 + seed % 2, r + 10)                       # the nose, at the bottom
        else:
            q = (c + (2 if (r + seed) % 3 == 0 else -1), r - 3 - seed % 3)
        out.add((min(12, max(1, q[0])), min(17, max(1, q[1]))))
    rest = [w for w in ALL if w not in out]
    rnd.shuffle(rest)
    return sorted(out | set(rest[:90 - len(out)]))


def _furniture(kind):
    """What is seen against the light, as one outline in the window's coordinates."""
    b = WH / 2
    return {
        "blind": f"M-31.6 {-b - 1}H31.6V-15H-31.6Z",
        "plant": f"M-24 {b}V22H-8V{b}ZM-16 24L-30 4L-18 12L-15 -8L-10 12L2 2L-12 24Z",
        "monitor": f"M-22 {b}V22H26V{b}ZM-10 -2H20V18H-10Z",
        "chair": f"M6 {b}V2H11V18H24V{b}H20V24H11V{b}Z",
        "empty": "",
        "person": f"M-16 {b}V16L-8 8H-5V4L-9 -1V-10L-4 -15H4L9 -10V-1L5 4V8H8L16 16V{b}Z",
    }[kind]


_KINDS = random.Random(7)
KIND = {w: _KINDS.choice(["blind", "plant", "monitor", "chair", "empty", "person"]) for w in ALL}


def switch(times, on=False):
    """Opacity of a light that is switched, never faded: times at which it changes."""
    if not times:
        return 1.0 if on else 0.0
    ks, v = [(0, float(on))], on
    for t in times:
        v = not v
        ks.append((max(t, 0.001), float(v), "hold"))
    return keys(*ks)


def window(id, c, r, light=1.0, inside=None):
    x, y = center(c, r)
    g = Group(id, x=x, y=y, children=[Rect(f"{id}d", w=WW, h=WH, fill=NOCHE)])
    if isinstance(light, Anim) or light > 0:
        d = _furniture(KIND[c, r])
        lit = [Rect(f"{id}l", w=WW, h=WH, fill=LAMPARA)]
        if inside is not None:
            lit = [inside]
        elif d:
            lit.append(Path(f"{id}f", d=d, fill=EDIFICIO))
        g.add(Group(f"{id}o", opacity=light, children=lit))
    g.add(Rect(f"{id}m", y=-WH / 2 + 20, w=WW, h=4, fill=EDIFICIO), Rect(f"{id}s", y=WH / 2 + 4, w=WW + 10, h=6, fill=MURO_LUZ))
    return g


def facade(id="fac", lights=None, inside=None, rows=range(1, ROWS + 1), cols=range(1, COLS + 1)):
    """lights: {(col, row): opacity or Anim}; a window that is not there is dark. inside: {(col, row): element drawn in that window}."""
    lights, inside = lights or {}, inside or {}
    els = [Rect(f"{id}_wall", x=540, y=ROOF, w=3240, h=2600, fill=EDIFICIO, anchor="bottom")]
    els[0].y = ROOF + 2600
    els += [Rect(f"{id}_cap", x=540, y=ROOF - 3, w=3240, h=14, fill=MURO_LUZ)]
    for c, r in ALL:
        if r in rows and c in cols:
            els.append(window(f"{id}_{c}_{r}", c, r, lights.get((c, r), 0.0), inside.get((c, r))))
    return Group(id, children=els)


def framed(id, children, z=1.0, at=(540, 960), to=(540, 960)):
    """The world seen from a distance z, with its point `at` on the point `to` of the screen."""
    g = Group(id, x=to[0], y=to[1], children=[Group(f"{id}_in", x=-at[0], y=-at[1], children=children)])
    return g.scale(z)


# ---------------------------------------------------------------- people
HEAD = "M-10 2C-12 -9 -5 -14 2 -13.5C9 -13 12.5 -8 12.5 -2C12.5 4 11 10 5 12L3 17H-7L-6 9C-9 7 -10 5 -10 2Z"
HOOD = "M-17 25C-18 14 -17 6 -17 -1C-18 -9 -22 -14 -20 -19C-10 -23 5 -21 11 -13C15.5 -6 15 3 12 9C10 14 10 19 13 25Z"
HOOD_HOLE = "M8 -13.5C13.5 -8 14 2 10.5 9.5C6.5 5 5 -7 8 -13.5Z"                 # the dark opening: no face to be seen
PROFILE = "M-10 2C-12 -9 -5 -14 2 -13.5C8 -13 11 -9 11.5 -4L14.5 1L11.5 3C11.5 7 10 11 5 12L3 17H-7L-6 9C-9 7 -10 5 -10 2Z"


def limb(id, length, w0, w1, fill, **kw):
    """A bone drawn upwards from (0, 0), as cut paper."""
    a, b, n = w0 / 2, w1 / 2, length
    return Path(id, d=f"M{-a} 0L{-b} {-n}L{-b * .6:.1f} {-n - b * .8:.1f}H{b * .6:.1f}L{b} {-n}L{a} 0L{a * .6:.1f} {a * .8:.1f}H{-a * .6:.1f}Z", fill=fill, **kw)


# absolute angles of each bone, clockwise from vertical, facing right: shin, thigh, torso, head, upper arm, forearm
STOOL = {"shin": 0, "thigh": -90, "torso": 3, "head": 4, "arm": 150, "fore": 96}
STOOL_PULL = {**STOOL, "torso": 10, "arm": 122, "fore": 96}
LEAN = {"shin": 4, "thigh": -3, "torso": 13, "head": 8, "arm": 165, "fore": 120}
SIT = {"shin": -14, "thigh": -132, "torso": 4, "head": 6, "arm": 118, "fore": 62}
CRY = {"shin": -14, "thigh": -132, "torso": 22, "head": 50, "arm": 110, "fore": 184}
REACH = {"shin": -14, "thigh": -132, "torso": 8, "head": 4, "arm": 98, "fore": 84}
CROUCH = {"shin": 30, "thigh": -78, "torso": 48, "head": 20, "arm": 150, "fore": 110}
STAND = {"shin": 0, "thigh": 0, "torso": 0, "head": 0, "arm": 176, "fore": 168}
PULL = {"shin": 0, "thigh": 0, "torso": 4, "head": 14, "arm": 156, "fore": 124}


def person(id, poses, x=0, y=0, size=1.0, hood=False, color=EDIFICIO, flip=False, head=None, far=None, wrist=None):
    """A jointed silhouette, 400 px tall when standing, whose foot is at (x, y). poses: [(time, POSE, ease)].

    far: colour of the other arm and the other leg, whose angles are arm2, fore2, thigh2 and shin2. wrist: something worn on it."""
    poses = [(p[0], p[1], p[2] if len(p) > 2 else "smooth") for p in poses]

    def rel(child, parent):
        ks = [(t, p[child] - (p[parent] if parent else 0), e) for t, p, e in poses]
        return ks[0][1] if len(ks) == 1 else keys(*ks)

    skull = head or (HOOD if hood else HEAD)
    head = Group(f"{id}_head", y=-124, rotation=rel("head", "torso"),
                 children=[Path(f"{id}_hd", y=-28, d=skull, fill=color, scale_x=2.1, scale_y=2.1),
                           *([Path(f"{id}_ho", y=-28, d=HOOD_HOLE, fill=shade(color, 0.22), scale_x=2.1, scale_y=2.1)] if hood else [])])
    fore = Group(f"{id}_fore", y=-74, rotation=rel("fore", "arm"), children=[limb(f"{id}_fb", 72, 24, 17, color), *([wrist] if wrist else [])])
    arm = Group(f"{id}_arm", y=-112, rotation=rel("arm", "torso"), children=[limb(f"{id}_ab", 74, 32, 24, color), fore])
    torso = Group(f"{id}_torso", y=-104, rotation=rel("torso", "thigh"), children=[
        Path(f"{id}_tb", d="M-26 14L-33 -60L-32 -112L-16 -132H14L28 -108L27 -50L24 14L10 24H-14Z", fill=color), head, arm])
    if far:
        fore2 = Group(f"{id}_fore2", y=-74, rotation=rel("fore2", "arm2"), children=[limb(f"{id}_fb2", 72, 24, 17, far)])
        torso.children.insert(0, Group(f"{id}_arm2", x=8, y=-112, rotation=rel("arm2", "torso"), children=[limb(f"{id}_ab2", 74, 30, 24, far), fore2]))
        shin2 = Group(f"{id}_shin2", y=-98, rotation=rel("shin2", "thigh2"), children=[limb(f"{id}_sb2", 98, 34, 24, far), Path(f"{id}_shoe2", y=-98, d="M-12 -4H14V22L-10 40L-16 28Z", fill=far, rotation=0)])
        torso.children.insert(0, Group(f"{id}_thigh2", y=6, rotation=rel("thigh2", "torso"), children=[limb(f"{id}_hb2", 98, 46, 36, far), shin2]))
    thigh = Group(f"{id}_thigh", y=-98, rotation=rel("thigh", "shin"), children=[limb(f"{id}_hb", 104, 34, 48, color), torso])
    shin = Group(f"{id}_shin", rotation=rel("shin", None), children=[limb(f"{id}_sb", 98, 24, 34, color), thigh])
    body = Group(id, x=x, y=y, children=[Path(f"{id}_shoe", d="M-16 2V-16L12 -20L42 -6V2Z", fill=color), shin])
    body.scale(size)
    if flip:
        body.scale_x = -size
    return body


def standing_front(id, x=0, y=0, size=1.0, color=EDIFICIO):
    """Someone seen from outside, facing us, with one hand on the glass. 400 px tall, foot at (x, y)."""
    d = ("M-34 0L-30 -190L-46 -200L-52 -300L-30 -326L-12 -334V-346L-24 -360V-388L-12 -402H12L24 -388V-360L12 -346V-334L30 -326"
         "L74 -352L84 -400L78 -430H104L102 -396L96 -336L48 -282L40 -190L34 0H6L2 -170H-4L-6 0Z")
    return Path(id, d=d, x=x, y=y, fill=color, scale_x=size, scale_y=size)


WAIT = {"shin": -5, "thigh": -88, "torso": -9, "head": -40, "arm": 205, "fore": 192, "arm2": 160, "fore2": 120, "thigh2": 90, "shin2": 172}
LIE = {"shin": -24, "thigh": -82, "torso": -36, "head": -62, "arm": 222, "fore": 206, "arm2": 208, "fore2": 196, "thigh2": 84, "shin2": 140}
HANDS_UP = {"arm": 140, "fore": 44, "arm2": 124, "fore2": 26}
WATCH = {"arm": 128, "fore": 38}


def waiter(id, x, gaze=-40, pose="sit", clap=None, watch=None, flip=False, tall=1.0, tilt=0, color=TEJADO):
    """One of the seven, sitting on the edge of the roof with the legs hanging over the facade; x is the seat. gaze: degrees or Anim
    keys [(t, degrees)], negative looks up. clap: times of its claps. watch: when it looks at its watch."""
    k = 0.42 * tall
    base = {**(LIE if pose == "lie" else WAIT)}
    base["torso"] += tilt
    base["shin"] += tilt / 2
    if not isinstance(gaze, list):
        gaze = [(0, gaze)]
    base["head"] = gaze[0][1]
    poses = [(0, base)] + [(t, {**base, "head": g}, "smooth") for t, g in gaze[1:]]
    if clap:
        up, shut = {**base, **HANDS_UP}, {**base, **HANDS_UP, "fore": 30, "fore2": 40, "arm": 132, "arm2": 132}
        poses += [(max(0.001, clap[0] - 0.24), base), (max(0.002, clap[0] - 0.1), up, "smooth")]
        for t in clap:
            poses += [(max(0.003, t - 0.05), up, "out"), (max(0.004, t), shut, "in"), (t + 0.05, shut)]
        poses += [(clap[-1] + 0.2, up, "out")]
    dial = None
    if watch is not None:
        poses += [(watch - 0.12, base), (watch + 0.12, {**base, **WATCH, "head": 24}, "smooth")]
        dial = Rect(f"{id}_dial", y=-50, w=30, h=26, fill=PAPEL)
    s = -1 if flip else 1
    a, b = base["shin"], base["thigh"]
    dx = 98 * (math.sin(math.radians(a)) + math.sin(math.radians(b)))
    dy = -98 * (math.cos(math.radians(a)) + math.cos(math.radians(b)))
    return person(id, poses, x=x - s * k * (dx + 40), y=ROOF - 13 - k * dy, size=k, color=color, flip=flip, head=PROFILE, far=shade(color, -0.24), wrist=dial)


SEATS = [284, 360, 432, 508, 580, 652, 778]
TALL = [1.04, 0.96, 1.0, 1.08, 0.98, 1.05, 0.96]
FLIPS = [False, False, False, False, False, False, True]
GAZES = [-46, -36, -52, -40, -34, -50, -42]
LIE_X = [24, 18, 16, 10, 8, 6, -36]                  # leaning back on their hands they need the whole width of the near view
TILTS = [0, -7, 4, -4, 5, -8, 2]


def seven(id="w", **kw):
    """kw may hold functions of the index: gaze, clap, watch; or constants."""
    out = []
    for i, x in enumerate(SEATS):
        args = {k: (v(i) if callable(v) else v) for k, v in kw.items()}
        args.setdefault("gaze", GAZES[i])
        out.append(waiter(f"{id}{i}", x + (LIE_X[i] if args.get("pose") == "lie" else 0), flip=FLIPS[i], tall=TALL[i], tilt=TILTS[i], color=TEJADO if i % 2 else shade(TEJADO, 0.16), **args))
    return Group(f"{id}_all", children=out)


# ---------------------------------------------------------------- the room behind the window (4, 9)
RW, RH, RZ = 1010, 1010 * WH / WW, 1010 / WW   # the same room, large: RZ times the size of the window
FLOOR = 330                                     # y of the floor line, from the centre of the window


def lamp(id, x, y=FLOOR + 60, on=1.0, chain=0.0, size=1.0, color=EDIFICIO):
    """Floor lamp with a pull chain. on: opacity of its light. chain: how far it is pulled, px."""
    return Group(id, x=x, y=y, scale_x=size, scale_y=size, children=[
        Path(f"{id}_foot", d="M-46 0L-34 -14H34L46 0Z", fill=color), Rect(f"{id}_pole", w=12, h=250, y=-130, fill=color),
        Rect(f"{id}_ch", x=52, y=Layered(-232, chain) if isinstance(chain, Anim) else -232 + chain, w=6, h=100, fill=color, anchor="top_left"),
        Path(f"{id}_shade", y=-250, d="M-40 -88H40L84 20H-84Z", fill=color),
        Path(f"{id}_lit", y=-250, d="M-40 -88H40L84 20H-84Z", fill="#FFE7AE", opacity=on)])


def room(id, on=1.0, gap=90.0, who=None, lamp_x=-370, chain=0.0, lamp_size=1.0):
    """The back wall with its tall door, seen from the street. gap: width of the strip of light (number or Anim), door hinged at the right."""
    DX, DW, DT = 10, 270, -400                  # left jamb, width of the leaf, top of the door
    edge = keys(*[(k.t, DX + k.value, k.ease) for k in gap.keys]) if isinstance(gap, Anim) else DX + gap
    kids = [Rect(f"{id}_dark", w=RW, h=RH, fill=NOCHE),
            Rect(f"{id}_dfl", y=(FLOOR + RH / 2) / 2, w=RW, h=RH / 2 - FLOOR, fill=shade(NOCHE, -0.25)),
            Group(f"{id}_light", opacity=on, children=[
                Rect(f"{id}_wall", w=RW, h=RH, fill=LAMPARA),
                Rect(f"{id}_floor", y=(FLOOR + RH / 2) / 2, w=RW, h=RH / 2 - FLOOR, fill=SUELO),
                Ellipse(f"{id}_pool", x=lamp_x, y=FLOOR + 90, rx=430, ry=120, fill=Gradient(((0, "#FFE7AE", 0.85), (1, "#FFE7AE", 0)), radial=True)),
                Rect(f"{id}_skirt", y=FLOOR - 12, w=RW, h=24, fill=SUELO)])]
    h = FLOOR - DT
    kids += [Rect(f"{id}_jamb", x=DX + DW / 2, y=DT - 26, w=DW + 72, h=h + 26, fill=EDIFICIO, anchor="top_left")]
    kids[-1].x = DX - 36
    kids += [Rect(f"{id}_slit", x=DX, y=DT, w=DW, h=h, fill=PAPEL, anchor="top_left"),
             Path(f"{id}_spill", d=f"M{DX} {FLOOR}H{DX + 70}L{DX + 150} {RH / 2}H{DX - 110}Z", fill=PAPEL,
                  opacity=keys(*[(k.t, 0.9 if k.value > 4 else 0, "hold") for k in gap.keys]) if isinstance(gap, Anim) else (0.9 if gap > 4 else 0)),
             Group(f"{id}_leafclip", clip=Rect(f"{id}_lc", x=DX, y=DT, w=DW, h=h, anchor="top_left"), children=[
                 Group(f"{id}_leaf", x=edge, y=DT, children=[
                     Rect(f"{id}_lf", w=DW, h=h, fill=shade(EDIFICIO, 0.14), anchor="top_left"),
                     Rect(f"{id}_p1", x=44, y=50, w=DW - 88, h=260, fill=EDIFICIO, anchor="top_left"),
                     Rect(f"{id}_p2", x=44, y=360, w=DW - 88, h=300, fill=EDIFICIO, anchor="top_left"),
                     Ellipse(f"{id}_knob", x=24, y=400, rx=11, fill=PAPEL)])])]
    kids.append(lamp(f"{id}_lamp", lamp_x, on=on, chain=chain, size=lamp_size))
    kids += who or []
    return Group(id, children=kids, clip=Rect(f"{id}_clip", w=RW, h=RH))


def crier(id="cr", poses=None, hood=True, x=-14, size=1.6):
    return person(id, poses or [(0, REACH)], x=x, y=FLOOR + 92, size=size, hood=hood)


def big_window(content, id="bw", y=1010):
    """One window that fills the screen: the same drawing as in the facade, RZ times larger."""
    return [Rect(f"{id}_wall", x=540, y=960, w=3240, h=2400, fill=EDIFICIO),
            Group(f"{id}_g", x=540, y=y, children=[content, Rect(f"{id}_mull", y=-RH / 2 + 20 * RZ, w=RW, h=4 * RZ, fill=EDIFICIO),
                                                   Rect(f"{id}_sill", y=RH / 2 + 4 * RZ, w=RW + 10 * RZ, h=6 * RZ, fill=MURO_LUZ)])]


def small_room(id, **kw):
    """The room, at the size it has in the facade."""
    return Group(f"{id}_mini", scale_x=1 / RZ, scale_y=1 / RZ, children=[room(id, **kw)])


def lamp_room(id, k, t=None, on=None):
    """One of the rooms seen from inside the night of the ship: someone by a lamp that is off, until its chain is pulled at time t."""
    light = on if on is not None else (switch([t]) if t is not None else 0.0)
    flip, lx = k % 2 == 1, (150 if k % 2 else -150)
    seated = k in (1, 4)
    away = 75 if seated else 205
    x = lx + (away if k % 2 == 0 else -away)
    before, after = (STOOL, STOOL_PULL) if seated else (LEAN if k == 3 else STAND, PULL)
    hip = x + (157 if k % 2 == 0 else -157)
    pull = (keys((t - 0.45, 0), (t - 0.08, 16, "out"), (t, 40, "in"), (t + 0.16, 0, "out")) if t is not None else 0.0)
    poses = [(0, before), (t - 0.75, before), (t - 0.3, after, "smooth")] if t is not None else [(0, after)]
    back = [f"M-505 {FLOOR}V60H-330V{FLOOR}ZM-480 85V150H-355V85ZM-480 180V245H-355V180Z", f"M250 {FLOOR}V-250H470V{FLOOR}Z",
            f"M-440 {FLOOR}V120H-200V150H-222V{FLOOR}H-242V150H-398V{FLOOR}ZM-400 120V-10H-250V120Z", "M230 -330H440V-120H230Z",
            f"M300 {FLOOR}V200H460V{FLOOR}ZM380 210L300 20L370 110L380 -40L396 100L470 30L392 210Z"][k % 5]
    dim = shade(EDIFICIO, -0.12)
    stool = Path(f"{id}_stool", d=f"M{hip - 62} {FLOOR - 62}H{hip + 62}V{FLOOR - 42}H{hip + 46}L{hip + 58} {FLOOR + 100}H{hip + 40}L{hip + 28} {FLOOR - 42}H{hip - 28}L{hip - 40} {FLOOR + 100}H{hip - 58}L{hip - 46} {FLOOR - 42}H{hip - 62}Z" if seated else "M0 0Z", fill=dim)
    return Group(id, clip=Rect(f"{id}_clip", w=RW, h=RH), children=[
        Rect(f"{id}_dark", w=RW, h=RH, fill=NOCHE),
        Group(f"{id}_light", opacity=light, children=[
            Rect(f"{id}_wall", w=RW, h=RH, fill=LAMPARA), Rect(f"{id}_floor", y=(FLOOR + RH / 2) / 2, w=RW, h=RH / 2 - FLOOR, fill=SUELO),
            Ellipse(f"{id}_pool", x=lx, y=FLOOR + 90, rx=430, ry=120, fill=Gradient(((0, "#FFE7AE", 0.85), (1, "#FFE7AE", 0)), radial=True))]),
        Path(f"{id}_back", d=back, fill=dim), stool,
        _flipped(lamp(f"{id}_lamp", lx, on=light, chain=pull, size=1.5, color=DARK_FIGURE), flip),
        person(f"{id}_p", poses, x=x, y=FLOOR + 100, size=[1.6, 1.52, 1.5, 1.66, 1.56][k % 5], flip=not flip, color=DARK_FIGURE)])


DARK_FIGURE = shade(EDIFICIO, 0.2)


def _flipped(g, flip):
    if flip:
        g.scale_x = -g.scale_x
    return g


# ---------------------------------------------------------------- chairs, hook, screen
def chair(id, x=0, y=0, size=1.0, rotation=0.0, color=PAPEL, broken=False, flip=False):
    """A plain wooden chair, three-quarter view, 300 px tall, feet at (x, y)."""
    dark = shade(color, -0.24)
    front = "M92 -150H110L114 -34H98Z" if broken else "M92 -150H110L116 0H98Z"
    g = Group(id, x=x, y=y, rotation=rotation, children=[
        Path(f"{id}_far", d="M-40 -150H-26L-30 -22H-44ZM40 -178H54L60 -22H46Z", fill=dark),
        Path(f"{id}_back", d="M-92 -320L-74 -324L-66 -150L-74 0H-92L-86 -150ZM-26 -344L-10 -346L-6 -176H-22ZM-84 -306L-18 -332L-17 -296L-82 -268ZM-81 -240L-15 -264L-14 -234L-79 -208Z", fill=color),
        Path(f"{id}_seat", d="M-94 -160L-24 -190L64 -186L122 -156V-138L-94 -138Z", fill=color),
        Path(f"{id}_edge", d="M-94 -150H122V-134H-94Z", fill=dark),
        Path(f"{id}_front", d=front, fill=color)])
    g.scale(size)
    if flip:
        g.scale_x = -size
    return g


CLUSTER = [(-120, 40, -28), (10, 10, 12), (140, 50, 34), (-190, 170, -62), (-50, 160, 150), (90, 170, -18), (200, 190, 74),
           (-140, 300, 24), (10, 300, -140), (140, 320, 40), (-60, 420, -12), (80, 440, 58)]
CLUSTER = [(round(x * 0.78), round(y * 0.9), r) for x, y, r in CLUSTER]
CHAIR_S = 0.6                            # size of the tied chairs
CABLE = ["M0 -8C-60 30 -150 40 -160 110C-170 180 -60 170 0 160", "M0 160C80 150 190 130 210 210C225 280 90 260 10 280",
         "M10 280C-80 300 -200 300 -170 380C-150 440 -40 410 40 410", "M40 410C120 410 190 430 150 500C120 560 0 520 -20 590"]


def cable(id, front, **kw):
    """The cable that ties the bundle: it passes behind some chairs (front=False) and in front of others."""
    return Path(id, d="".join(CABLE[k] for k in ((1, 3) if front else (0, 1, 2, 3))) if front else "".join(CABLE), fill=None, stroke=ORDEN if front else ORDEN_SOMBRA, stroke_width=16, **kw)


def cluster(id="cl", size=1.0, plug_too=True):
    """Twelve chairs tied together, hanging from (0, 0), with the plug below."""
    kids = [cable(f"{id}_cb", False)]
    kids += [chair(f"{id}{i}", x, y + 150, CHAIR_S, rot, color=PAPEL if i % 3 else shade(PAPEL, -0.12), flip=i % 2 == 1) for i, (x, y, rot) in enumerate(CLUSTER)]
    kids += [cable(f"{id}_cf", True)]
    if plug_too:
        kids += [plug(f"{id}_plug", -20, 700, rotation=180, size=0.62)]
    return Group(id, children=kids).scale(size)


def hook(id="hk", x=0, y=0, length=2200):
    """Crane hook whose bottom is at (x, y)."""
    return Group(id, x=x, y=y, children=[
        Rect(f"{id}_wire", y=-190, w=14, h=length, fill=ORDEN, anchor="bottom"),
        Path(f"{id}_block", d="M-52 -270H52L62 -190L34 -150H-34L-62 -190Z", fill=ORDEN), Rect(f"{id}_stripe", y=-212, w=112, h=16, fill=ORDEN_SOMBRA),
        Path(f"{id}_hook", d="M-14 -160H14V-112C50 -100 66 -72 62 -40C56 4 6 26 -36 6C-62 -6 -72 -30 -70 -52L-40 -44C-38 -24 -20 -14 -2 -18C22 -22 32 -42 26 -62C22 -78 6 -84 -14 -86Z", fill=ORDEN)])


def pins(id, n=5, w=150, color=PAPEL):
    return Path(id, d="".join(f"M{-w / 2 + i * w / (n - 1) - 9:.1f} 0h18v-70l-5 -8h-8l-5 8Z" for i in range(n)), fill=color)


def plug(id, x=0, y=0, rotation=0.0, size=1.0):
    """Large plug with five pins that point up; its cable leaves from below."""
    g = Group(id, x=x, y=y, rotation=rotation, children=[pins(f"{id}_pins", w=170), Path(f"{id}_body", d="M-112 0H112L104 96L52 168H-52L-104 96Z", fill=ORDEN),
        Path(f"{id}_grip", d="M-104 96H104L88 118H-88ZM-70 142H70L58 160H-58Z", fill=ORDEN_SOMBRA)])
    return g.scale(size)


def tv(id, x, y, w=360, broken=False, size=1.0):
    """Old set with the dragon of the windows on its screen. broken: rows shifted and dots missing."""
    px, h = w / 14, w * 0.98
    rnd, dots = random.Random(5), []
    for r, row in enumerate(DRAGON_ART):
        shift = {3: 1, 4: 1, 8: -2, 9: -2}.get(r, 0) if broken else 0
        for c, v in enumerate(row):
            if v == "X" and not (broken and rnd.random() < 0.24):
                dots.append(f"M{(c + shift - 6) * px + 3:.1f} {(r - 5.5) * px + 3:.1f}h{px - 6:.1f}v{px - 6:.1f}h{-(px - 6):.1f}Z")
    return Group(id, x=x, y=y, scale_x=size, scale_y=size, children=[
        Path(f"{id}_legs", d=f"M{-w * .4:.0f} 0L{-w * .46:.0f} 130H{-w * .41:.0f}L{-w * .3:.0f} 0ZM{w * .4:.0f} 0L{w * .46:.0f} 130H{w * .41:.0f}L{w * .3:.0f} 0Z", fill=shade(NOCHE, -0.3)),
        Rect(f"{id}_case", y=20, w=w + 70, h=h + 80, fill=shade(NOCHE, -0.3), anchor="bottom"),
        Rect(f"{id}_glass", y=-16, w=w + 6, h=h + 6, fill=shade(NOCHE, 0.05), anchor="bottom"),
        Path(f"{id}_dots", y=-h / 2 - 16, d="".join(dots), fill=PAPEL_SOMBRA)])


HOUSE_FLOOR = 1240


def house(id="ho", scratches=0.0):
    """A room cut open, like a doll's house: plain wall, wooden floor, the slab above and below."""
    boards = "".join(f"M-600 {HOUSE_FLOOR + 40 + i * 44}H1700v5H-600Z" for i in range(5))
    joints = "".join(f"M{x} {HOUSE_FLOOR + 44 + (i % 5) * 44}h5v40h-5Z" for i, x in enumerate(range(-540, 1700, 137)))
    marks = "".join(f"M{x} {y}l{dx} {dy}l1 4l{-dx} {-dy}ZM{x + 14} {y + 11}l{dx * .8:.0f} {dy * .8:.0f}l1 3l{-dx * .8:.0f} {-dy * .8:.0f}Z" for x, y, dx, dy in
                    [(250, 1290, 210, 44), (330, 1330, 260, 20), (180, 1360, 150, 60), (480, 1300, 190, 70), (560, 1400, 230, -40), (130, 1420, 260, 14),
                     (640, 1310, 150, 60), (400, 1420, 180, 24), (90, 1300, 120, 90), (300, 1392, 300, -46), (700, 1420, 160, -70), (520, 1350, 90, 86)])
    return Group(id, children=[
        Rect(f"{id}_wall", x=540, y=960, w=3240, h=2400, fill=EDIFICIO),
        Rect(f"{id}_top", x=540, y=0, w=3240, h=96, fill=shade(NOCHE, -0.3), anchor="bottom"),
        Rect(f"{id}_skirt", x=540, y=HOUSE_FLOOR + 6, w=3240, h=30, fill=shade(EDIFICIO, 0.16), anchor="bottom"),
        Rect(f"{id}_floor", x=-600, y=HOUSE_FLOOR, w=2300, h=230, fill=shade(EDIFICIO, 0.1), anchor="top_left"),
        Path(f"{id}_boards", d=boards + joints, fill=shade(EDIFICIO, -0.25)), Path(f"{id}_marks", d=marks, fill=shade(EDIFICIO, 0.42), opacity=scratches),
        Rect(f"{id}_slab", x=-600, y=HOUSE_FLOOR + 230, w=2300, h=900, fill=EDIFICIO, anchor="top_left"),
        Rect(f"{id}_ledge", x=-600, y=HOUSE_FLOOR + 230, w=2300, h=26, fill=MURO_LUZ, anchor="top_left"),       # the floor below: two dark windows
        Path(f"{id}_below", d="".join(f"M{x} {HOUSE_FLOOR + 300}h560v70h-560ZM{x} {HOUSE_FLOOR + 390}h560v400h-560Z" for x in (-660, -60 - 40, 500)), fill=NOCHE)])


# ---------------------------------------------------------------- styleframes
def _puerta():
    return [*big_window(room("rm", gap=78.0, who=[crier()])), Text("sf_t", text="Testimonio anónimo. Kotaku, 2019", x=90, y=230, size=46, weight=500, family=DISPLAY, align="start", fill=PAPEL)]


def _nave():
    ins = {SALA: small_room("rm", gap=0.0, who=[crier(poses=[(0, CRY)])])}
    return [Rect("sky", x=540, y=960, w=3240, h=2400, fill=NOCHE), facade(lights=dict.fromkeys(SHIP, 1.0), inside=ins), seven(clap=lambda i: [0.5 + 0.02 * i])]


def _sillas():
    return [house(), tv("tv", 850, HOUSE_FLOOR - 80), chair("one", 190, HOUSE_FLOOR + 70, 1.1),
            Group("hang", x=640, y=360, children=[cluster("cl", 0.86), hook("hk", 0, 12)]),
            *_note(["Dragon Age,", "2017"], 80, 215)]


def _note(rows, size, y=230):
    return [Text(f"sf_t{i}", text=r, x=90, y=y + i * size * 1.08, size=size, weight=600, family=DISPLAY, align="start", fill=PAPEL) for i, r in enumerate(rows)]


NIGHT = [(4, 8), (5, 8), (5, 9), (4, 10), (5, 10)]


def _lamparas():
    who = [person("st", [(0, PULL)], x=52, y=FLOOR + 92, size=1.6, flip=True)]
    ins = {SALA: small_room("rm", on=0.0, gap=235.0, who=who, lamp_x=-150, lamp_size=1.5)}
    for k, w in enumerate(NIGHT):
        ins[w] = Group(f"mini{k}", scale_x=1 / RZ, scale_y=1 / RZ, children=[lamp_room(f"lr{k}", k, on=0.0)])
    return [framed("fr", [facade(lights=dict.fromkeys(ins, 1.0), inside=ins, rows=range(7, 12), cols=range(2, 8))], 6.6, at=(360, center(4, 9)[1]), to=(540, 860))]


STYLEFRAMES = {"puerta": _puerta, "nave": _nave, "sillas": _sillas, "sala a oscuras": _lamparas}
