"""The pictures of this style, for the README and for whoever has to draw with it. Run it after changing `irasuto.py` or `irasuto_props.py`:
python styles/vector-irasutoya/images.py"""

import io
from pathlib import Path as File

from PIL import Image

from vectorframes import Text, preview
from vectorframes import irasuto_props as props
from vectorframes.elements import Group, Rect
from vectorframes.irasuto import FEELINGS3, GESTURES3, HAIRS, Irasuto
from vectorframes.irasuto_pets import BREEDS, Pet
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
    return illustration(*els, width=w, height=h, duration=2, background="#ffffff")


def cast():
    poses, feels = ("clasp", "shrug", "offer", "peace", "think", "cheer", "rest", "cheeks", "wave", "hips", "point", "guts"), ("moved", "happy", "neutral", "joyful", "thinking", "joyful", "happy", "in_love", "neutral", "angry", "surprised", "determined")
    held = {2: props.sheet("held", 110)}
    return sheet([Irasuto(f"p{n}", x=230 + n % 6 * 400, y=790 + n // 6 * 800, held=held.get(n), **who).pose(poses[n]).feel(feels[n]).element(2) for n, who in enumerate(CAST)], 2460, 1630)


def expressions():
    w, h, els = 330, 410, []
    for n, name in enumerate(FEELINGS3):
        p = Irasuto(f"f{n}", **CAST[(n, n + 1, n + 2)[n // 7 % 3] % 7]).feel(name)
        head = p._head3(2, 0)[0]
        head.x, head.y = w * (n % 7) + w / 2, h * (n // 7) + h - 60
        els += [Group(f"f{n}_g", children=[head]), label(f"f{n}_t", name, w * (n % 7) + w / 2, h * (n // 7) + h - 8)]
    return sheet(els, w * 7, h * 5 + 30)


def hair():
    els = []
    for n, name in enumerate(HAIRS):
        x, y = 200 + n % 8 * 390, 770 + n // 8 * 790
        els += [Irasuto(f"h{n}", x=x, y=y, hair=name, turn=(0, 0.8, -0.8)[n % 3], skin="#ffd2ab").element(2), label(f"h{n}_t", name, x, y + 42, 30)]
    return sheet(els, 3130, 1640)


def poses():
    els = []
    for n, name in enumerate(GESTURES3):
        x, y = 200 + n % 9 * 400, 740 + n // 9 * 790
        els += [Irasuto(f"g{n}", x=x, y=y, **CAST[n % 4]).pose(name).element(2), label(f"g{n}_t", name, x, y + 42, 30)]
    return sheet(els, 3600, 2420)


def things():
    stands = {"bowl", "cup", "laptop", "monitor", "server", "console", "parcel", "trophy", "fire", "desk", "chair", "bench", "plant", "tree", "building"}
    small, els = {"phone", "server", "tree", "chair", "plant", "trophy", "building"}, []
    names = [n for n in props.__all__ if n not in ("bubble", "title", "petals", "room", "stage", "town", "sparkles", "cloud")]
    for n, name in enumerate(names):
        x, y = 170 + n % 9 * 300, 170 + n // 9 * 320
        els += [getattr(props, name)(f"p{n}", *((130, 1.5) if name == "building" else (130 if name in small else 190,)), x=x, y=y + (110 if name in stands else 0)), label(f"t{n}", name, x, y + 150)]
    els += [props.bubble("b1", 460, 200, "speech", x=300, y=1470, tail=(-120, 170)), props.bubble("b2", 460, 220, "thought", kind="thought", x=950, y=1470, tail=(170, 210)), props.bubble("b3", 420, 190, "shout", kind="shout", x=1600, y=1470), props.title("ti", "title()", 150, x=2250, y=1470, edge="#fff0a8")]
    return sheet(els, 2740, 1690)


def places():
    each = [[props.stage("s1", floor="#f9d5da")], [props.room("r1")], [props.room("r2", night=True, wall="#dfe3f5")], [props.town("t1")], [props.town("t2", night=True)]]
    return sheet([Group(f"g{n}", x=n * 1110, children=e, clip=Rect(f"c{n}", x=540, y=960, w=1080, h=1920)) for n, e in enumerate(each)], 5520, 1920)


def short(look):
    s = 3
    ana = look.person("ana", 330, 1500, 1.5, **CAST[0]).feel("surprised").pose("cheeks")
    leo = look.person("leo", 765, 1500, 1.4, kind="robot").feel("proud").pose("hips")
    return illustration(look.stage("page", "#e6f3fb", "#bfe0ee"), look.title("t", "¿Un robot escribió\neste código?", 104, "#d9405a", x=540, y=330), ana.element(s), leo.element(s), width=1080, height=1920, duration=s, background="#e6f3fb")


def pets():
    """Every breed."""
    els = []
    for n, name in enumerate(BREEDS):
        x, y = 215 + n % 5 * 405, 360 + n // 5 * 410
        els += [Pet(f"b{n}", name, x=x, y=y).element(2), label(f"b{n}_t", name, x, y + 34, 26)]
    return sheet(els, 2060, 1660)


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


if __name__ == "__main__":
    save("pets", pets(), 0.7, 1800)
    save("pet_moves", pet_moves(), 0.5, 1800)
    save("cast", cast(), 0.6, 1800)
    save("expressions", expressions(), 0.5, 1700)
    save("hair", hair(), 0.5, 1800)
    save("poses", poses(), 0.5, 1800)
    save("things", things(), 0.7, 1800)
    save("places", places(), 0.7, 1800)
    save("short", short(project_look(HERE)), 0.4, 720)
    print(*sorted((HERE / "images").glob("*.jpg")), sep="\n")
