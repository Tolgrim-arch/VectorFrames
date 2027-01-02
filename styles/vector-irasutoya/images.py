"""The pictures of this style, for the README and for whoever has to draw with it. Run it after changing `irasuto.py` or one of its `irasuto_*.py`:
python styles/vector-irasutoya/images.py [names of some pictures]"""

import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path as File

from PIL import Image

from vectorframes import Text, preview
from vectorframes import irasuto_drinks as drink
from vectorframes import irasuto_food as dish
from vectorframes import irasuto_props as props
from vectorframes.elements import Ellipse, Group, Rect
from vectorframes.irasuto import BACKS, EFFECTS3, FEELINGS3, FRINGES, GESTURES3, HAIRS, Irasuto
from vectorframes.irasuto_acting import apex
from vectorframes.irasuto_birds import BIRDS, FRAMES, Bird
from vectorframes.irasuto_cast import ALIASES, ROLES, saved
from vectorframes.irasuto_creator import describe
from vectorframes.irasuto_figures import AGES, BROWS, EYES, FACES, FIGURES, FOR_KIDS, MARKS, NOSES
from vectorframes.irasuto_pets import BREEDS, HOOFED, Pet
from vectorframes.irasuto_wardrobe import EMBLEMS, GEAR, HATS, PATTERNS, SHOES
from vectorframes.project import project_look
from vectorframes.svgfile import illustration, svg_text

HERE, INK = File(__file__).parent, "#4a4048"
CAST = [{"hair": "bob", "top": "sweater", "top_color": "#e8808a", "bottom": "skirt", "hair_color": "#231a1d", "skin": "#ffd2ab"}, {"hair": "short", "top": "suit", "top_color": "#46525c", "bottom_color": "#46525c", "accent": "#3fa0c0", "hair_color": "#231a1d", "skin": "#fcc99c"},
        {"hair": "hime", "top": "coat", "top_color": "#ffffff", "hair_color": "#6d4a2c", "skin": "#ffd2ab"}, {"hair": "wolf", "hair_color": "#7a5c35", "top": "tee", "top_color": "#f0b95a", "bottom": "shorts", "skin": "#dc9a5f"},
        {"hair": "bald", "age": "elder", "top": "shirt", "top_color": "#9dc3a8", "extras": ("glasses", "moustache"), "skin": "#ffd2ab"}, {"hair": "twintails", "age": "child", "top": "dress", "top_color": "#f3a0b4", "hair_color": "#231a1d", "skin": "#ffd2ab"},
        {"kind": "cat"}, {"kind": "dog"}, {"kind": "rabbit"}, {"kind": "bear"}, {"kind": "fox"}, {"kind": "robot"}]


def save(name, comp, at, width):
    im = Image.open(io.BytesIO(preview.svg_png(svg_text(comp, at), 1.4 * width / comp.width))).convert("RGB")
    im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(HERE / "images" / f"{name}.jpg", quality=88, optimize=True)


def label(id, text, x, y, size=26):
    return Text(id, text=text, x=x, y=y, size=size, weight=800, family=props.FONT, fill=INK)


def sheet(els, w, h):
    return illustration(*els, width=w, height=h, duration=4, background="#ffffff")


def cast():
    poses, feels = ("clasp", "shrug", "offer", "peace", "think", "cheer", "rest", "cheeks", "wave", "hips", "point", "guts"), ("moved", "happy", "neutral", "joyful", "thinking", "joyful", "happy", "in_love", "neutral", "angry", "surprised", "determined")
    held = {2: props.sheet("held", 110)}
    return sheet([Irasuto(f"p{n}", x=230 + n % 6 * 400, y=790 + n // 6 * 800, held=held.get(n), **who).pose(poses[n]).feel(feels[n]).element(2) for n, who in enumerate(CAST)], 2460, 1630)


def roles():
    """The people of `cast`, by their English and their Spanish name."""
    els = []
    for n, name in enumerate(ROLES):
        x, y = 240 + n % 7 * 440, 800 + n // 7 * 890
        els += [saved(name, f"r{n}", x=x, y=y).element(2), label(f"r{n}_t", f'"{ALIASES[name][0]}"', x, y + 46, 32), label(f"r{n}_u", name, x, y + 80, 22)]
    return sheet(els, 7 * 440 + 40, 890 * -(-len(ROLES) // 7) + 10)


def figures():
    """Every body in the same clothes, and every age."""
    grown = [n for n in FIGURES if n not in FOR_KIDS]
    man = {"heavy", "sturdy", "muscular", "bony", "classic", "slim"}
    look = lambda n: {"woman": n not in man, "hair": "neat" if n in man else "bob", "hair_color": "#4a342c", "skin": "#ffd2ab", "top": "tee", "top_color": "#6fa8d6"}
    todo = [*((f"figure={n}", {**look(n), "figure": n}) for n in grown), *((f"age={n}", {**look("heavy" if n in ("child", "elder") else "curvy"), "age": n, **({"hair": None, "top": "onesie"} if n == "baby" else {})}) for n in AGES)]
    els, row = [], 8
    for n, (name, who) in enumerate(todo):
        x, y = 230 + n % row * 440, 740 + n // row * 790
        els += [Irasuto(f"i{n}", x=x, y=y, **who).element(2), label(f"i{n}_t", name, x, y + 44, 30)]
    return sheet(els, 440 * row + 20, 790 * -(-len(todo) // row) + 20)


def features():
    """Every head, eyes, brows, nose and mark: they combine freely."""
    w, m = {"hair": "bob", "woman": True, "face": "oval", "turn": 0}, {"hair": "slick", "woman": False, "turn": 0}
    old = {**m, "hair": "bald"}
    return busts([*[(f"face={n}", {**(m if n in ("square", "pear", "gaunt") else w), "hair": "bald" if n == "pear" else "bob" if n not in ("square", "gaunt") else "neat", "face": n}) for n in FACES if n not in ("kid", "baby")], *[(f"eyes={n}", {**w, "eyes": n, **({"eye_color": "#3f7fc4"} if n == "iris" else {})}) for n in EYES],
                  *[(f"brows={n}", {**m, "brows": n}) for n in BROWS], *[(f"nose={n}", {**m, "nose": n}) for n in NOSES], *[(f"marks={n}", {**old, "marks": (n,), "face": "pear" if n == "jowls" else "classic"}) for n in MARKS],
                  *[(f"extras: {n}", {**w, "extras": (n,)}) for n in ("sunglasses", "necklace", "flower", "hairband")]], 9)


def wardrobe():
    """Hats and gear, patterns, emblems, the clothes of a trade and the shoes; and, in the last row, hats from every side."""
    dressed = {"vest": "tee", "stethoscope": "scrubs", "badge": "shirt"}
    todo = [*((f"extras: {n}", {"extras": (n,), "top": "hoodie" if n == "hood" else dressed.get(n, "sweater")}) for n in (*HATS, *GEAR)), *((f"pattern={n}", {"pattern": n, "top": ("tee", "shirt", "dress", "shirt", "sweater")[k]}) for k, n in enumerate(PATTERNS[1:])),
            *((f"emblem={n}", {"emblem": n, "top": "tee"}) for n in EMBLEMS), *((f"top={n}", {"top": n, "top_color": c, "bottom_color": "#46525c"}) for n, c in (("scrubs", "#6cc0b4"), ("uniform", "#5f86b3"), ("chef", "#ffffff"), ("robe", "#3a3640"))), *((f"shoes={n}", {"shoes": n, "shoe_color": "#e0664f"}) for n in SHOES)]
    els, row = [], 9
    for n, (name, who) in enumerate(todo):
        x, y = 240 + n % row * 440, 800 + n // row * 850
        els += [Irasuto(f"i{n}", x=x, y=y, **{**CAST[n % 4], "bottom": "trousers", "top_color": ("#e8808a", "#6fa8d6", "#7fb77e", "#f0b95a")[n % 4], **who}).element(2), label(f"i{n}_t", name, x, y + 44, 28)]
    y = 800 + -(-len(todo) // row) * 850
    for n, (who, side) in enumerate([(w, s) for w in ("police", "hacker", "nurse") for s in ("right", "profile_right", "back")]):
        els.append(saved(who, f"v{n}", x=240 + n * 440, y=y, facing=side).element(2))
    return sheet(els, 440 * row + 40, y + 60)


def unknown():
    """Who has no known face, by their trade."""
    return sheet([Irasuto(f"u{n}", x=230 + n * 420, y=760, **describe(f"{who} desconocido").spec).pose(pose).element(2) for n, (who, pose) in enumerate((("programador", "rest"), ("streamer", "wave"), ("jefe", "hips"), ("periodista", "explain"), ("hacker", "think")))], 2150, 800)


def whole(p, x, y):
    """A head without its body, with what is behind it."""
    parts = [e for e in reversed(p._head3(2, 0)) if e]
    for e in parts:
        e.x, e.y = x, y
    return Group(f"{p.id}_g", children=parts)


def expressions():
    w, h, els, names, row = 345, 410, [], [], 9                                   # the names go last: flames and long hair would cover them
    for n, name in enumerate(FEELINGS3):
        who = CAST[(n, n + 1, n + 2)[n // 7 % 3] % 7]
        p = Irasuto(f"f{n}", **{**who, **({"back": "bob"} if who.get("hair") == "hime" else {})}).feel(name)
        els.append(whole(p, w * (n % row) + w / 2 + 35, h * (n // row) + h - 60))
        names.append(label(f"f{n}_t", name, w * (n % row) + w / 2 + 35, h * (n // row) + h - 8))
    return sheet(els + names, w * row + 70, h * -(-len(FEELINGS3) // row) + 30)


def details():
    """What can be added to any face, and every sign (`fx`)."""
    boy = {**CAST[1], "hair": "short"}
    todo = [("nose=\"triangle\"", {"nose": "triangle"}, {}), ("extras: messy", {"extras": ("messy",), "hair": "bob"}, {}), *[(f"{k}={v}", {}, {k: v}) for k, v in (("bold", 1), ("shade", 1), ("dusk", 1), ("rosy", 1), ("crease", 1), ("hatch", 1), ("bags", 1), ("bags", 2))], *[(n, {}, {"fx": n}) for n in EFFECTS3]]
    els, row = [], 7
    for n, (name, who, change) in enumerate(todo):
        p = Irasuto(f"d{n}", **{**boy, **who}).feel("neutral", **change)
        els += [whole(p, 420 * (n % row) + 210, 440 * (n // row) + 380), label(f"d{n}_t", name, 420 * (n % row) + 210, 440 * (n // row) + 432, 30)]
    return sheet(els, 420 * row, 440 * -(-len(todo) // row) + 30)


def busts(todo, row, w=440, h=560):
    """Heads and shoulders with their names: (name, what changes) for each."""
    els = []
    for n, (name, change) in enumerate(todo):
        x, y = w * (n % row) + w / 2, h * (n // row)
        who = {"skin": "#ffd2ab", "top": "sweater", "top_color": ("#e8808a", "#6fa8d6", "#7fb77e", "#f0b95a")[n % 4], "hair_color": ("#231a1d", "#6d4a2c", "#8a6238", "#3b2620")[n % 4], "turn": (0, 0.7, -0.7)[n % 3], **change}
        els += [Group(f"b{n}_g", children=[Irasuto(f"b{n}", x=x, y=y + 785, shadow=False, **who).element(2)], clip=Rect(f"b{n}_c", x=x, y=y + h / 2, w=w, h=h - 44)), label(f"b{n}_t", name, x, y + h - 8, 30)]
    return sheet(els, w * row, h * -(-len(todo) // row) + 20)


def hair():
    return busts([(name, {"hair": name}) for name in HAIRS], 9)


def hair_pieces():
    """Every fringe over the same back, and every back under the same fringe: they combine freely."""
    return busts([*[(f"fringe={n}", {"hair": "bob", "fringe": n}) for n in FRINGES], *[(f"back={n}", {"hair": "bob", "locks": "none", "back": n, "woman": True}) for n in BACKS]], 8)


def holds():
    """Things in the hand, each with the grip that it brings; the last four, in the other hand or in another place."""
    todo = [("cup", props.cup("t0", 90, "#6fa8d6"), {}), ("phone", props.phone("t1", 58), {}), ("coin", props.coin("t2", 54), {}), ("trophy", props.trophy("t3", 80), {}), ("magnifier", props.magnifier("t4", 100), {}), ("flag", props.flag("t5", 130), {}), ("mic", props.mic("t6"), {}), ("bag", props.bag("t7"), {}),
            ("pen", props.pen("t8"), {}), ("parcel", props.parcel("t9", 150), {}), ("book", props.book("t10", 150, open=True), {}), ("gamepad", props.gamepad("t11", 130), {}), ("swaddle", props.swaddle("t20"), {}), ("bottle", props.bottle("t21"), {}), ("cane", props.cane("t22"), {}), ("hand=left", props.phone("t12", 58), {"hand": "left"}), ("to=mouth", props.cup("t13", 80, "#6fa8d6"), {"to": "mouth"}), ("to=up", props.trophy("t14", 80), {"grip": "wrap", "to": "up", "by": (0.5, 0.75)}), ("bill", props.bill("t15", 100), {})]
    els, row = [], 10
    for n, (name, thing, how) in enumerate(todo):
        x, y = 215 + n % row * 440, 740 + n // row * 790
        els += [Irasuto(f"o{n}", x=x, y=y, **{**CAST[(n + n // row) % 4], "bottom": "trousers"}).hold(thing, **how).element(2), label(f"o{n}_t", name, x, y + 42, 30)]
    return sheet(els, 440 * row + 40, 790 * -(-len(todo) // row) + 40)


def poses():
    """Every pose at its best instant: high in the air if it jumps, down if it shrinks."""
    els, tall = [], 960
    for n, name in enumerate(GESTURES3):
        x, y = 240 + n % 10 * 430, 870 + n // 10 * tall
        els += [Irasuto(f"g{n}", x=x, y=y, **CAST[n % 4]).pose(name, at=1.5 - apex(name)).element(4), label(f"g{n}_t", name, x, y + 46, 34)]
    return sheet(els, 4350, tall * -(-len(GESTURES3) // 10) + 20)


def turns():
    """Some people from every side: `.facing(...)`; and in the last row, poses seen from them."""
    sides, high = ("left", "profile_left", "front", "profile_right", "right", "back"), 880
    els = [label(f"t{c}", f'"{v}"', 250 + c * 440, 60, 34) for c, v in enumerate(sides)]
    for r, who in enumerate(("jefe", "chica", "abuela", "embarazada", "niño")):
        els += [saved(who, f"v{r}{c}", x=250 + c * 440, y=880 + r * high, facing=v).element(2) for c, v in enumerate(sides)]
    for c, (who, v, pose) in enumerate((("empleado", "right", "point"), ("gerente", "profile_left", "scold"), ("mamá", "front", "cheer"), ("niña", "profile_right", "wave"), ("ejecutiva", "right", "explain"), ("gamer", "back", "hips"))):
        x, y = 250 + c * 440, 880 + 5 * high + 60
        els += [saved(who, f"q{c}", x=x, y=y, facing=v).pose(pose, at=1 - apex(pose)).element(3), label(f"q{c}_t", pose, x, y + 46, 34)]
    return sheet(els, 2700, 880 + 5 * high + 130)


def things():
    stands = {"bowl", "cup", "laptop", "monitor", "server", "console", "parcel", "trophy", "fire", "desk", "chair", "bench", "plant", "tree", "building", "barn", "egg", "fence", "hay", "swaddle"}
    small, els = {"phone", "server", "tree", "chair", "plant", "trophy", "building", "bag", "flag"}, []
    names = [n for n in props.__all__ if n not in ("bubble", "title", "petals", "room", "stage", "town", "field", "pond", "sparkles", "cloud")]
    for n, name in enumerate(names):
        x, y = 170 + n % 9 * 300, 170 + n // 9 * 320
        els += [getattr(props, name)(f"p{n}", *((130, 1.5) if name == "building" else (78,) if name in ("mic", "bottle") else (170,) if name == "cane" else (130 if name in small else 190,)), x=x - 95 * (name == "branch"), y=y + (110 if name in stands else -62 if name == "bag" else -85 if name == "cane" else -24 if name == "mic" else 0)), label(f"t{n}", name, x, y + 150)]
    low = 1780 + 320 * ((len(names) - 1) // 9 - 4)
    els += [props.bubble("b1", 460, 200, "speech", x=300, y=low, tail=(-120, 170)), props.bubble("b2", 460, 220, "thought", kind="thought", x=950, y=low, tail=(170, 210)), props.bubble("b3", 420, 190, "shout", kind="shout", x=1600, y=low), props.title("ti", "title()", 150, x=2250, y=low, edge="#fff0a8")]
    return sheet(els, 2740, low + 220)


def drinks():
    """A brand that does not exist, in every piece of a commercial."""
    can = lambda i, w, **k: drink.can(i, w, "#2fb9ac", **{"name": "Fizz\nPop", **k})
    small = lambda i, w: can(i, w, name="", drops=False)
    x, y = 330, 1020
    poster = Group("po", children=[Rect("pr", w=170, h=300, fill="#fbe08c"), can("pc", 110, y=100)])
    names = [("vending(can=, poster=, lit=)", 330), ("can(name=)", 850), ("can(turn=70)", 1230), ("can(color=, tab=1)", 1610)]
    els = [drink.vending("v", 500, can=small, poster=poster, lit=1, x=x, y=y), can("c1", 300, x=850, y=y), can("c2", 300, turn=70, x=1230, y=y), drink.can("c3", 300, "#e8606a", name="Kola", cola="#46525c", tab=1, x=1610, y=y),
           Rect("sky", x=2010, y=400, w=380, h=560, r=40, fill="#8fcdec"), drink.soap("s", 160, inside=Pet("d", "corgi", x=0, y=90, size=0.85).element(1), x=2010, y=400), drink.ice("i", 190, x=2010, y=900)]
    return sheet([*els, *(label(f"t{n}", s, a, y + 60) for n, (s, a) in enumerate(names)), label("s_t", "soap(inside=)", 2010, 730), label("i_t", "ice", 2010, y + 60)], 2240, 1130)


def food():
    """Six who eat, each in the middle of a bite, seen from the table up."""
    grey, skin, bite = "#a9a6a3", "#ffd2ab", 0.9
    todo = [("ramen", dish.ramen("d"), "right", "#fdeeee", {"hair": "medium", "hair_color": "#2f2628", "top": "sweater", "top_color": "#5d9c86"}), ("rice", dish.rice("d"), "right", "#fdf3dd", {"hair": "short", "hair_color": "#6d4a2c", "top": "hoodie", "top_color": "#e0a04a"}),
            ("soup", dish.soup("d"), "right", "#fdeeee", {"age": "elder", "woman": True, "hair": "bun", "hair_color": "#b9b7b5", "top": "sweater", "top_color": "#a58bc4"}), ("onigiri", dish.onigiri("d"), "right", "#fdf3dd", {"kind": "cat", "top": "tee", "top_color": "#6fa8d6"}),
            ("burger", dish.burger("d"), "right", "#fdeeee", {"hair": "boyish", "hair_color": "#6d4a2c", "top": "tee", "top_color": "#e0566a"}), ("cup (hand=left)", props.cup("d", 60, "#5f94c4"), "left", "#fdf3dd", {"hair": "long", "hair_color": "#2f2628", "top": "shirt", "top_color": "#f0b95a"})]
    els = []
    for n, (name, what, hand, wall, who) in enumerate(todo):
        who = {**who, "skin": grey if who.get("kind") else skin}
        x, y = 410 + n % 3 * 810, 405 + n // 3 * 920
        p = Irasuto(f"f{n}", **who).eat(what, hand=hand).fit(800, 800)
        els += [Group(f"g{n}", x=x - 400, y=y - 400, clip=Rect(f"c{n}", x=400, y=400, w=800, h=800, r=40), children=[Rect(f"w{n}", x=400, y=400, w=800, h=800, fill=wall), freeze(p.element(4), bite)]), label(f"f{n}_t", name, x, y + 460, 52)]
    return sheet(els, 2440, 1850)


def places():
    each = [[props.stage("s1", floor="#f9d5da")], [props.room("r1")], [props.room("r2", night=True, wall="#dfe3f5")], [props.town("t1")], [props.town("t2", night=True)], [props.field("f1")], [props.pond("p1")]]
    return sheet([Group(f"g{n}", x=n * 1110, children=e, clip=Rect(f"c{n}", x=540, y=960, w=1080, h=1920)) for n, e in enumerate(each)], 7740, 1920)


def short(look):
    s = 3
    ana = look.person("ana", 330, 1500, 1.5, **CAST[0]).feel("surprised").pose("cheeks")
    leo = look.person("leo", 765, 1500, 1.4, kind="robot").feel("proud").pose("hips")
    return illustration(look.stage("page", "#e6f3fb", "#bfe0ee"), look.title("t", "¿Un robot escribió\neste código?", 104, "#d9405a", x=540, y=330), ana.element(s), leo.element(s), width=1080, height=1920, duration=s, background="#e6f3fb")


def pets():
    """Every breed."""
    els = []
    for n, name in enumerate(b for b, r in BREEDS.items() if r["kind"] not in HOOFED):
        x, y = 215 + n % 5 * 405, 360 + n // 5 * 410
        els += [Pet(f"b{n}", name, x=x, y=y).element(2), label(f"b{n}_t", name, x, y + 34, 26)]
    return sheet(els, 2060, 1660)


def farm():
    """The animals of the country: every breed, and what they do."""
    todo = [("holstein", Pet("p", "holstein"), 1), ("jersey: graze", Pet("p", "jersey").graze(), 1), ("holstein: lie", Pet("p", "holstein").lie(), 1), ("jersey: walk", Pet("p", "jersey", x=0).walk(3000), 1.2),
            ("bay", Pet("p", "bay"), 1), ("palomino: run", Pet("p", "palomino", x=0).walk(3000, run=True), 1.3), ("white_horse: rear", Pet("p", "white_horse").rear(), 1), ("bay: graze", Pet("p", "bay").graze(), 1),
            ("pig", Pet("p", "pig"), 1), ("black_pig: walk", Pet("p", "black_pig", x=0).walk(3000), 1.1), ("pig: sit", Pet("p", "pig").sit(), 1), ("pig: sleep", Pet("p", "pig").sleep(), 1)]
    els = []
    for n, (name, p, t) in enumerate(todo):
        p.id, x, y = f"f{n}", 330 + n % 4 * 690, (590, 1440, 1830)[n // 4]
        g = p.element(3)
        g.x, g.y = x - 20, y
        els += [freeze(g, t), label(f"f{n}_t", name, x, y + 40, 28)]
    return sheet(els, 2770, 1910)


def bird(breed, high):
    """Every bird at the same height in the picture, although a sparrow is much smaller than an eagle."""
    return Bird("p", breed, x=0, size=high / FRAMES[BIRDS[breed]["kind"]].k)


def birds():
    """Every breed of bird."""
    els = []
    for n, name in enumerate(BIRDS):
        b = bird(name, 1.0)
        b.id, b.x, b.y = f"b{n}", 230 + n % 5 * 410, 390 + n // 5 * 440
        els += [b.element(2), label(f"b{n}_t", name, b.x, b.y + 44, 26)]
    return sheet(els, 2070, 1780)


def bird_moves():
    """One bird in each movement."""
    go = 5000
    todo = [("walk", bird("pigeon", 1).walk(go), 1.1), ("hop", bird("sparrow", 1).walk(go), 1.13), ("walk", bird("goose", 1).walk(go), 1.2), ("peck", bird("brown_hen", 1).peck(0.2, 3), 1.02), ("call", bird("rooster", 1).call(0.2, 2), 0.86), ("preen", bird("duck", 1).preen(0.2, 3), 1),
            ("sit", bird("hen", 1).sit(), 1), ("sleep", bird("white_pigeon", 1).sleep(), 1), ("flap", bird("goose", 0.9).flap(0, 3), 1.14), ("swim", bird("mallard", 1).swim(), 1), ("dabble", bird("mallard", 1).dabble(), 1), ("carry=", Bird("p", "pigeon", x=0, size=1 / 0.44, carry=props.envelope("e", 100, y=30)), 1),
            ("fly", bird("white_pigeon", 1).fly(until=3), 1.02), ("fly", bird("crow", 0.9).fly(until=3), 0.96), ("glide", bird("seagull", 0.9).glide(until=3), 1), ("glide", bird("golden_eagle", 0.8).glide(until=3), 1), ("dive", Bird("p", "falcon", x=0, size=1.5, air=True).dive(800, 2300, until=2), 1.2), ("landing", bird("eagle", 0.85).fly(900, 1500, until=2.2), 1.92)]
    els = []
    for n, (name, b, t) in enumerate(todo):
        b.id, x, y = f"m{n}", 240 + n % 6 * 440, 430 + n // 6 * 490
        g = b.element(3)
        dy = b.place(t)[1]
        if name in ("swim", "dabble"):
            els.append(Ellipse(f"m{n}_w", x=x, y=y + 6, rx=190, ry=34, fill="#a5d9ea"))
        g = freeze(g, t)
        g.x, g.y = x - 15, y - (dy if name != "dive" else dy + 60)
        els += [g, label(f"m{n}_t", name, x, y + 62, 28)]
    return sheet(els, 2680, 1520)


def pet_moves():
    """One animal in each posture, act and gait."""
    y, run = 1000, lambda b, **k: Pet("p", b, x=0, y=1).walk(3000, at=0, **k)
    todo = [("stand", Pet("p", "retriever"), 1), ("sit", Pet("p", "calico").sit(), 1), ("lie", Pet("p", "corgi").lie(), 1), ("sleep", Pet("p", "tabby").sleep(), 1), ("bow", Pet("p", "husky").bow(), 1), ("crouch", Pet("p", "black").crouch(), 1),
            ("beg", Pet("p", "hare").beg(), 1), ("sniff", Pet("p", "dachshund").sniff(), 1), ("paw", Pet("p", "shiba").sit().paw(0.3), 1), ("wash", Pet("p", "tuxedo").sit().wash(0.2), 1.05), ("scratch", Pet("p", "retriever").sit().scratch(0.2), 1), ("shake", Pet("p", "poodle").shake(0.1), 0.42),
            ("walk", run("siamese"), 1.25), ("trot", run("dalmatian", gait="trot", speed=400), 1.06), ("run", run("red_fox", run=True), 1.21), ("hop", run("bunny"), 1.2), ("jump", Pet("p", "grey").jump(0.1, 900, height=60), 0.6), ("jump(twist=True)", Pet("p", "lop").jump(0.1, 700, twist=True), 0.52)]
    els = []
    for n, (name, p, t) in enumerate(todo):
        p.id, x, y = f"m{n}", 230 + n % 6 * 420, 370 + n // 6 * 420
        g = p.element(3)
        g.x, g.y = x - 20, y
        els += [freeze(g, t), label(f"m{n}_t", name, x, y + 36, 26)]
    return sheet(els, 2560, 1290)


def freeze(e, t):
    """The element as it is at second t."""
    for name in ("x", "y", "rotation", "scale_x", "scale_y", "opacity"):
        setattr(e, name, e.prop(name, t))
    for k in getattr(e, "children", ()):
        freeze(k, t)
    return e


SHEETS = {"pets": (pets, 0.7, 1800), "farm": (farm, 0.5, 1800), "birds": (birds, 0.6, 1800), "bird_moves": (bird_moves, 0.5, 1800), "pet_moves": (pet_moves, 0.5, 1800), "cast": (cast, 0.6, 1800), "roles": (roles, 0.5, 1800), "figures": (figures, 0.5, 1800), "features": (features, 0.5, 1800), "wardrobe": (wardrobe, 0.5, 1800), "unknown": (unknown, 1.0, 1500), "expressions": (expressions, 0.5, 1700), "details": (details, 0.5, 1700),
          "hair": (hair, 0.5, 1800), "hair_pieces": (hair_pieces, 0.5, 1800), "holds": (holds, 0.5, 1800), "poses": (poses, 1.5, 1900), "turns": (turns, 1.0, 1500), "things": (things, 0.7, 1800), "drinks": (drinks, 0.7, 1500), "food": (food, 0.9, 1200), "places": (places, 0.7, 1800), "short": (lambda: short(project_look(HERE)), 0.4, 720)}


def draw(name):
    make, at, width = SHEETS[name]
    save(name, make(), at, width)
    return name


if __name__ == "__main__":                                                     # images.py [names]: all of them, or only those
    names = sys.argv[1:] or list(SHEETS)
    if wrong := set(names) - set(SHEETS):
        sys.exit(f"no picture {', '.join(sorted(wrong))}: use {', '.join(SHEETS)}")
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        print(*pool.map(draw, names), sep="\n")
