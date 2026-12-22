"""The pictures of this style, for the README and for whoever has to draw with it. Run it after changing faces or painted people:
python styles/vecinos/images.py"""

import io
from pathlib import Path as File

from PIL import Image

from vectorframes import Text, preview
from vectorframes.cli import load
from vectorframes.elements import Group, Path
from vectorframes.faces import BLUSHES, BODIES, BROWS, EYES, IRISES, LASHES, MOUTH_STYLES, NOSES, SKULLS, Face
from vectorframes.painted import FRINGES, HAIRS, TIED, Painted
from vectorframes.project import project_look
from vectorframes.svgfile import illustration, svg_text

HERE, PAPER, INK = File(__file__).parent, "#e3d3bd", "#33302e"


def save(name, comp, at, width, box=None):
    im = Image.open(io.BytesIO(preview.svg_png(svg_text(comp, at)))).convert("RGB")
    im = im.crop(box) if box else im
    im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(HERE / "images" / f"{name}.jpg", quality=88, optimize=True)


def head(p, x, y):
    h = p._head2(2, 0)[0]
    h.x, h.y = x, y
    return h


def label(id, text, x, y, size=24, color=INK, weight=700):
    return Text(id, text=text, x=x, y=y, size=size, weight=weight, fill=color)


# ---------------------------------------------------------------- a frame of a short, with the pieces of look.py
def short(look):
    s, reader = 3, Face(eyes="round", iris="#6b3f2a", brows="thick", nose="wide", mouth="broad", skull="square")
    ana = look.person("ana", 300, size=1.3, body="woman_average", hair="shag", hair_color="#6d4a36", skin="#f0c0a0", top="coat", top_color="#5f7f78", shoes="boots", extras=("scarf",), accent="#c9663e", turn=0.5,
                      face=Face(eyes="cat", iris="#4f7f74", lashes="upper", brows="thin", nose="upturned", mouth="full", lips="#b8433f", skull="heart"))
    leo = look.person("leo", 740, size=1.3, body="man_big", hair="quiff", hair_color="#2b2a30", skin="#c98d68", top="sweater", top_color="#d9b45a", bottom_color="#46566e", shoes="sneakers", shoe_color="#ece0cc", turn=-0.3, face=reader)
    ana.feel("furious").pose("hips").gaze(0.8, 0)
    leo.feel("embarrassed").pose("think")
    return [*look.street(), leo.element(s), ana.element(s), label("t1", "¿Actualizaste", 540, 300, 104, look.INK, 800), label("t2", "un viernes?", 540, 414, 104, look.INK, 800)]


# ---------------------------------------------------------------- the 30 expressions
FEEL = {"neutral": "neutral", "happy": "feliz", "joyful": "alegre", "laugh": "risa", "proud": "orgulloso", "flirty": "seductor", "arrogant": "arrogante", "determined": "decidido", "serious": "serio", "sceptic": "escéptico",
        "curious": "curioso", "thinking": "pensando", "confused": "confundido", "surprised": "sorprendido", "scared": "asustado", "worried": "preocupado", "sad": "triste", "crying": "llorando", "embarrassed": "avergonzado", "blushing": "sonrojado",
        "flustered": "rojo como tomate", "annoyed": "molesto", "angry": "enojado", "furious": "enojado como tomate", "disgusted": "asqueado", "tired": "cansado", "asleep": "durmiendo", "dizzy": "mareado", "knocked_out": "noqueado", "blerp": "blerp"}
CAST = [{"body": "woman_average", "hair": "shag", "hair_color": "#6d4a36", "skin": "#f0c0a0", "face": Face(eyes="cat", iris="#4f7f74", iris_style="ring", lashes="upper", brows="thin", nose="upturned", mouth="full", lips="#b8433f", skull="heart")},
        {"body": "man_average", "hair": "quiff", "hair_color": "#2b2a30", "skin": "#d99e78", "face": Face(eyes="round", iris="#6b3f2a", iris_style="ring", brows="thick", nose="triangle", mouth="brush", skull="oval", blush_style="circles")},
        {"body": "woman_big", "hair": "bun", "hair_color": "#8a4a2c", "skin": "#a8714e", "face": Face(eyes="almond", iris="#b87a2c", iris_style="split", lashes="both", brows="arched", nose="button", mouth="lips", lips="#a83c4c", skull="round")}]


def expressions():
    w, h, els = 330, 350, []
    for n, (name, spanish) in enumerate(FEEL.items()):
        x, y = w * (n % 6) + w / 2, h * (n // 6)
        els += [head(Painted(f"f{n}", **CAST[(n + n // 6) % 3]).feel(name), x, y + h - 98), label(f"f{n}_t", name, x, y + h - 40, 26), label(f"f{n}_s", spanish, x, y + h - 14, 20, "#6d645a", 500)]
    return illustration(*els, width=w * 6, height=h * 5 + 20, duration=2, background=PAPER)


# ---------------------------------------------------------------- every piece of a face
def pieces():
    plain = {"eyes": "round", "iris_style": "ring", "iris": "#a8662c", "lashes": "none", "brows": "soft", "nose": "triangle", "mouth": "brush", "skull": "oval", "eye_size": 1, "spacing": 0, "blush": 0.4, "blush_style": "soft", "lid": "none"}
    rows = [("eyes", EYES, {}), ("iris_style", IRISES, {"iris": "#4f7f74"}), ("lashes", LASHES, {"eyes": "almond", "lid": None}), ("brows", BROWS, {}), ("nose", NOSES, {}), ("mouth", MOUTH_STYLES, {}), ("blush_style", BLUSHES, {"blush": 1}), ("skull", SKULLS, {})]
    w, h, els = 230, 280, []
    for r, (what, names, more) in enumerate(rows):
        els.append(label(f"r{r}", what, 100, h * r + 170, 30))
        for c, name in enumerate(names):
            woman = what == "lashes" or (what == "mouth" and MOUTH_STYLES[name]["lips"] > 0)
            look = {**plain, **more, **({"lashes": "upper", "lid": None, "brows": "thin"} if woman else {}), what: name}
            p = Painted(f"p{r}_{c}", body="woman_average" if woman else "man_average", hair="bun" if woman else "crew", hair_color="#54423c", skin="#e6ab84", face=Face(**look))
            x = 200 + w * c + w / 2
            els += [head(p, x, h * r + h - 64), label(f"p{r}_{c}_t", name, x, h * r + h - 10, 22)]
    return illustration(*els, width=200 + w * 12, height=h * len(rows) + 20, duration=2, background=PAPER)


def bodies():
    els, colors = [], ("#6f8a7c", "#d9c7a8", "#a8553f", "#7f9aa0", "#c98a7a", "#e2c48a", "#8a5a6e", "#b06a4a")
    for i, (name, c) in enumerate(zip(BODIES, colors, strict=True)):
        els += [Painted(f"b{i}", x=170 + i * 300, y=790, body=name, top="tee", top_color=c, bottom_color="#4a5568").element(2), label(f"b{i}_t", name, 170 + i * 300, 852, 28)]
    return illustration(*els, width=2440, height=890, duration=2, background=PAPER)


def hair():
    """What is behind, what falls on the forehead, and some of both."""
    w, h, els = 400, 540, []
    who = [{"body": "woman_average", "hair_color": "#6d4a36", "skin": "#f0c0a0", "top": "tee", "top_color": "#6f8a7c", "face": Face(eyes="round", iris="#6b3f2a", iris_style="ring", lashes="upper", brows="thin", nose="button", mouth="full", skull="oval", blush_style="soft")},
           {"body": "woman_curvy", "hair_color": "#8a4a2c", "skin": "#d99e78", "top": "dress", "top_color": "#7f9aa0", "face": Face(eyes="almond", iris="#4f7f74", iris_style="ring", lashes="both", brows="arched", nose="triangle", mouth="lips", skull="heart", blush_style="soft")},
           {"body": "woman_slim", "hair_color": "#3a2a26", "skin": "#a8714e", "top": "sweater", "top_color": "#d9b45a", "face": Face(eyes="cat", iris="#a8662c", iris_style="ring", lashes="wing", brows="thin", nose="upturned", mouth="pout", skull="oval", blush_style="soft")}]
    man = {"body": "man_average", "hair_color": "#54423c", "skin": "#e6ab84", "top": "tee", "top_color": "#a8553f", "face": Face(eyes="round", iris="#4f7390", iris_style="ring", brows="thick", nose="triangle", mouth="brush", skull="oval", blush_style="none")}
    tied = [x for x in HAIRS if x in TIED]
    mix = [("pigtails_ball", "hime"), ("braid_shoulder", "curtain"), ("ponytail", "cover_left"), ("pigtails_long", "straight"), ("curly", "messy"), ("long", "cover_right"), ("spiky", "pointed"), ("short", "swept"), ("bob", "uneven"), ("low_ponytail", "cover")]
    cells = [*[(k, {"hair": k}) for k in tied], *[(f"fringe: {f}", {"hair": "long" if n % 2 else "short", "fringe": f}) for n, f in enumerate(FRINGES)], *[(f"{k} + {f}", {"hair": k, "fringe": f}) for k, f in mix]]
    for n, (text, look) in enumerate(cells):
        x, y = w * (n % 11) + w / 2, h * (n // 11)
        p = Painted(f"h{n}", y=780, **(man if look["hair"] in ("spiky", "short") and n > 22 else who[n % 3]), **look)
        els += [Group(f"h{n}_cell", x=x, y=y, children=[Group(f"h{n}_in", x=-540, children=[p.element(2)])], clip=Path(f"h{n}_clip", d=f"M-198 0H198V{h - 50}H-198Z")), label(f"h{n}_t", text, x, y + h - 14, 23)]
    return illustration(*els, width=w * 11, height=h * 3 + 10, duration=2, background=PAPER)


if __name__ == "__main__":
    look = project_look(HERE)
    examples = HERE.parent.parent / "examples" / "illustrations"
    save("neighbours", load(str(examples / "neighbours.py")), 4.6, 1800)
    save("market", load(str(examples / "night_market.py")), 2.6, 720)
    save("short", illustration(*short(look), width=1080, height=1920, duration=3, background=look.AIR), 0.4, 720)
    save("expressions", expressions(), 0.5, 1600)
    save("pieces", pieces(), 0.3, 2000)
    save("bodies", bodies(), 0.4, 1800)
    save("hair", hair(), 0.4, 2200)
    print(*sorted((HERE / "images").glob("*.jpg")), sep="\n")
