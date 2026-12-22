"""The index of what moves: every ready movement, shader, deformation, mark and trick with the name that the code uses, in square sheets.
    python -m vectorframes moves                                     # the same names with their arguments
    python -m vectorframes preview examples/motion.py --count 40
    python docs/images/tools.py movimientos-vivos-index              # the pictures of README.md"""

from collections.abc import Callable

from vectorframes import Composition, Deform, Ellipse, Group, Path, Puppet, Rect, Rig, Scene, Shader, Text, animate, keys
from vectorframes import deform as d
from vectorframes import moves as m
from vectorframes import shaders as x
from vectorframes import strokes as k
from vectorframes import tricks as r
from vectorframes.elements import Element
from vectorframes.outline import text_path

W, D = 1080, 3.0
INK, PAPER, RED, GOLD, TEAL, NIGHT = "#22304a", "#f5efe2", "#d9553f", "#f2c14e", "#8fc1b5", "#1a2238"
composition = Composition(W, W, 30, [])


def sheet(id: str, cells: dict[str, Callable[[str], Element | list[Element]]], columns: int, background: str, plate: str, ink: str) -> None:
    rows = -(-len(cells) // columns)
    w, h = W / columns, W / rows
    out: list[Element] = []
    for i, (name, make) in enumerate(cells.items()):
        made = make(f"{id}{i}_")
        size = min(w / 240, h / 240)
        out.append(Group(f"cell{i}", x=(i % columns + 0.5) * w, y=(i // columns + 0.5) * h, clip=Rect(f"cut{i}", w=w - 8, h=h - 8, r=14), children=[
            Rect(f"plate{i}", w=w - 8, h=h - 8, r=14, fill=plate),
            Group(f"see{i}", clip=Rect(f"seen{i}", y=-20, w=w - 8, h=h - 48), children=[Group(f"in{i}", y=-20, children=made if isinstance(made, list) else [made]).scale(size)]),
            Text(f"name{i}", text=name, y=h / 2 - 22, size=min(23, 1.55 * w / max(9, len(name))), weight=700, fill=ink)]))
    composition.scenes.append(Scene(id, D, background=background, elements=out))


def tile(id: str, color: str = GOLD, ink: str = INK) -> Group:
    return Group(f"{id}t", children=[Rect(f"{id}r", w=112, h=112, r=26, fill=color), Text(f"{id}x", text="Aa", size=62, weight=900, fill=ink)])


def word(id: str, color: str = GOLD, size: float = 70, text: str = "Boom") -> Text:
    return Text(f"{id}w", text=text, size=size, weight=900, fill=color)


# ---- every movement of vectorframes.moves
def moving(name: str) -> Callable[[str], Element]:
    small = {"drop": {"at": 0.5, "height": 220}, "swoosh": {"at": 0.5, "far": 240}, "roll_in": {"at": 0.5, "far": 240}, "leave": {"at": 1.8, "far": 260}, "sucked": {"at": 1.8, "to": (0, 140)}, "bounce": {"height": 46}, "orbit": {"rx": 52, "period": 1.5}, "hop": {"at": 0.8, "height": 62},
             "float": {"period": 1.5}, "tug": {"at": 0.8, "dx": 60, "dy": -20, "radius": 90}, "hit": {"at": 0.8, "power": 0.5}, "glitch_in": {"at": 0.5, "amount": 40}, "breathe": {"period": 1.5, "amount": 0.06}, "ripple": {"amount": 7, "length": 130}, "scribble": {"amount": 3}, "sway": {"period": 1.5},
             "hover3d": {"angle": 24, "period": 1.5}, "nope": {"at": 0.8, "amount": 26}, "swing": {"period": 1.5}, "headbop": {"bpm": 120}, "spin": {"speed": 0.34}, "slam": {"at": 0.5, "size": 2.4}}
    exits = {"shrink", "topple", "vanish"}
    given = small.get(name, {} if name in {"heartbeat", "wiggle", "jitter", "rattle", "rock"} else {"at": 1.8 if name in exits else 0.6})
    return lambda id: animate(tile(id), m.MOVES[name](**given))


sheet("moves", {n: moving(n) for n in m.MOVES}, 9, INK, "#2c3c5b", "#cfe0ff")

# ---- shaders
go = keys((0, 0), (0.4, 0), (1.6, 1, "in_out"), (2.6, 0, "in_out"))
light = {
    "bloom": lambda i: Shader(i, [word(i)], x.bloom(1.1)), "glow": lambda i: Shader(i, [word(i, "#ffffff")], x.glow("#4fd8ff")), "neon": lambda i: Shader(i, [word(i, "#ffffff")], x.neon("#ff4fd8", power=x.flicker(0.3, 0.8))),
    "relief": lambda i: Shader(i, [word(i, "#7d8fb8")], x.relief(keys((0, -140), (D, 220, "linear")))), "Shine": lambda i: x.Shine(i, [word(i, "#c98f1f")], 0.8, 0.9), "extrude": lambda i: Shader(i, [word(i, "#ffffff", 66)], x.extrude(26, 50, RED)),
    "chroma": lambda i: Shader(i, [word(i, "#ffffff")], x.chroma(7)), "glitch": lambda i: Shader(i, [word(i, "#ffffff")], x.glitch([0.5, 1.7], 0.6, 36)), "vhs": lambda i: Shader(i, [Rect(f"{i}b", w=230, h=130, fill="#3f6f9a"), word(i, "#ffffff", 66)], x.vhs()),
    "scanlines": lambda i: Shader(i, [Rect(f"{i}b", w=230, h=130, fill="#3f6f9a"), word(i, "#ffffff", 66)], x.scanlines(8, 0.5)), "film": lambda i: Shader(i, [Rect(f"{i}b", w=230, h=130, fill="#8c7a5f"), word(i, "#fff4d8", 66)], x.film(0.5)),
    "water": lambda i: Shader(i, [word(i, "#6fc3ff")], x.water(16, 70)), "heat": lambda i: Shader(i, [word(i, "#ff9a4f")], x.heat(9)), "goo": lambda i: Shader(i, [Ellipse(f"{i}a", x=-38, rx=42, fill="#7fce5c"), Ellipse(f"{i}b", x=keys((0, 110), (1.5, 20, "in_out"), (D, 110, "in_out")), rx=30, fill="#7fce5c")], x.goo()),
    "dissolve": lambda i: Shader(i, [word(i)], x.dissolve(go, scale=36)), "focus": lambda i: Shader(i, [word(i, "#ffffff")], x.focus(keys((0, 14), (1.2, 0, "in_out"), (2, 0), (D, 14, "in_out")))),
    "motion_blur": lambda i: Shader(i, [Group(f"{i}g", x=(mv := keys((0, -70), (0.75, 70, "in_out"), (1.5, -70, "in_out"), (2.25, 70, "in_out"), (D, -70, "in_out"))), children=[Ellipse(f"{i}o", rx=34, fill=GOLD)])], x.motion_blur(x=mv, shutter=1.2)),
    "echo": lambda i: x.echo(Ellipse(f"{i}o", rx=30, fill=GOLD, x=keys((0, -70), (1.5, 70, "in_out"), (D, -70, "in_out")), y=keys((0, 0), (0.75, -40, "out"), (1.5, 0, "in"), (2.25, -40, "out"), (D, 0, "in"))), 6, 0.05), "zoom_blur": lambda i: x.zoom_blur(i, [word(i, "#ffffff")], go),
    "outline + shadow": lambda i: Shader(i, [word(i, RED)], x.outline("#ffffff", 9), x.shadow(0, 14, 9)), "grade": lambda i: Shader(i, [Rect(f"{i}b", w=230, h=130, fill=RED), word(i, GOLD, 66)], x.grade(saturation=keys((0, 1), (1.4, 0), (D, 1)))),
    "duotone": lambda i: Shader(i, [Rect(f"{i}b", w=230, h=130, fill="#3f6f9a"), word(i, GOLD, 66)], x.duotone()), "Matte": lambda i: x.Matte(i, [Rect(f"{i}{n}", y=-70 + 28 * n, w=260, h=14, fill=c, x=keys((0, -60), (D, 60, "linear"))) for n, c in enumerate((GOLD, RED, TEAL, GOLD, RED, TEAL))], word(i, size=76)),
    "Blend": lambda i: [Ellipse(f"{i}a", x=-34, rx=52, fill="#d43a5a"), x.Blend(i, [Ellipse(f"{i}b", x=keys((0, 60), (1.5, 0, "in_out"), (D, 60, "in_out")), rx=52, fill="#2f6fd0")], "screen")], "flicker": lambda i: Shader(i, [word(i, "#fff2c4")], x.glow("#ffd76a", strength=x.flicker(0.4, 1.2))),
}
sheet("shaders", light, 5, NIGHT, "#222c48", "#b9c8ee")

# ---- deformations
back = keys((0, 0), (0.75, 1, "in_out"), (1.5, 0, "in_out"), (2.25, -1, "in_out"), (D, 0, "in_out"))
by = lambda a: keys(*((q.t, q.value * a, q.ease) for q in back.keys))
flag = lambda i: [Rect(f"{i}{n}", y=-42 + 28 * n, w=190, h=28, fill=c) for n, c in enumerate((RED, "#ffffff", RED, "#ffffff"))]
board = lambda i: [Rect(f"{i}{n}", x=-66 + 33 * (n % 5), y=-66 + 33 * (n // 5), w=33, h=33, fill=INK if n % 2 else "#ffffff") for n in range(25)]
arm = lambda i: [Path(f"{i}s", d="M-90 -18H90V18H-90Z", fill=RED), Ellipse(f"{i}h", x=100, rx=26, fill="#f0c8a0")]
warps = {
    "bend": lambda i: Deform(i, [word(i, RED)], d.bend(by(45))), "wave": lambda i: Deform(i, flag(i), d.wave(12, 170, 0.9, pin="left")), "squash": lambda i: Deform(i, [word(i, RED, 66)], d.squash(by(0.4))), "lean": lambda i: Deform(i, [word(i, RED)], d.lean(by(0.6))), "taper": lambda i: Deform(i, [word(i, RED)], d.taper(top=keys((0, 1), (1.5, 0.35, "in_out"), (D, 1, "in_out")))),
    "twist": lambda i: Deform(i, board(i), d.twist(by(110))), "bulge": lambda i: Deform(i, board(i), d.bulge(by(0.7), radius=100)), "pull": lambda i: Deform(i, board(i), d.pull((66, -66), by(40), by(-40), radius=120)), "shock": lambda i: Deform(i, board(i), d.shock(0.5, amp=22, speed=130, width=70, fade=1.6)), "melt": lambda i: Deform(i, [word(i, RED)], d.melt(keys((0, 0), (0.4, 0), (2.6, 1, "in")))),
    "tremble": lambda i: Deform(i, [word(i, RED)], d.tremble(5, 60)), "tilt": lambda i: Deform(i, board(i), d.tilt(ry=by(55), rx=12, distance=420)), "cylinder": lambda i: Deform(i, [word(i, RED, 62, "Boom Boom")], d.cylinder(keys((0, -90), (D, 90, "linear")), radius=80)), "ball": lambda i: Deform(i, board(i), d.ball(by(40), radius=84)),
    "jelly": lambda i: Group(f"{i}g", x=(mv := keys((0, -45), (0.4, -45), (0.7, 45, "in_out"), (1.7, 45), (2.0, -45, "in_out"))), children=[Deform(i, board(i), d.jelly(x=mv, lag=0.16))]), "Puppet": lambda i: Puppet(i, [tile(i, RED, "#ffffff")], {"a": (-50, 50), "b": (50, 50), "c": (0, -50)}).pin("c", by(60), -50),
    "Rig.turn": lambda i: Rig(i, arm(i), {"up": ((-90, 0), (0, 0)), "low": ((0, 0), (100, 0), "up")}).turn("up", by(25)).turn("low", by(80)), "Rig.reach": lambda i: [Rig(i, arm(i), {"up": ((-90, 0), (0, 0)), "low": ((0, 0), (100, 0), "up")}).reach(("up", "low"), keys((0, 60), (1.5, 20, "in_out"), (D, 60, "in_out")), by(-60)),
                                                                                                                                                                                              Ellipse(f"{i}q", x=keys((0, 60), (1.5, 20, "in_out"), (D, 60, "in_out")), y=by(-60), rx=9, fill=INK)],
}
sheet("warps", warps, 6, PAPER, "#ffffff", INK)

# ---- lines by hand
said = lambda kind: lambda i: [*([k.mark((-68, -28, 68, 28), kind, 0.5, color=GOLD, id=f"{i}m", leave=2.5)] if kind == "highlight" else []), word(i, INK, 50, "gratis"),
                               *([] if kind == "highlight" else [k.mark((-34, -34, 34, 34) if kind == "check" else (-66, -24, 66, 24), kind, 0.5, color=RED, width=9 if kind not in ("check",) else 13, id=f"{i}m", leave=2.5)])]
hand = {n: said(n) for n in (*k.MARKS, "highlight")}
hand |= {"arrow": lambda i: k.arrow(i, (-80, 55), (70, -40), 0.4, color=RED, head=34, width=11, leave=2.5), "scribble": lambda i: k.scribble(i, 170, 110, 0.4, 1.4, color=TEAL, width=26), "sparkle": lambda i: [k.sparkle(f"{i}{n}", 0.4 + 0.5 * n, size=s, color=GOLD, x=px, y=py) for n, (px, py, s) in enumerate(((-30, 10, 62), (56, -40, 36), (50, 46, 28)))],
         "ink": lambda i: k.ink(i, "M-90 20C-60 -80 -20 -70 -20 0S40 80 50 0S90 -60 95 -20", 0.4, 0.9, width=13, color=INK, boil=7, leave=2.4)}
sheet("strokes", hand, 4, PAPER, "#ffffff", INK)

# ---- tricks
card = lambda i, t="Boom", c=RED: [Rect(f"{i}c", w=190, h=120, r=18, fill=c), word(i, "#ffffff", 62, t)]
small = lambda e, s: Group(f"{e.id}_s", children=[e], x=-540 * s, y=-540 * s).scale(s)
heart = "M0 80C-120 -10 -90 -90 -45 -85C-15 -82 0 -55 0 -45C0 -55 15 -82 45 -85C90 -90 120 -10 0 80Z"
shows = {
    "Glass": lambda i: Group(f"{i}g", y=88, children=[r.Glass(i, 110, 160, "#f2a33c", foam="#fff4d8").pour(0.4, 1.3, 0.8)]), "Liquid": lambda i: [Path(f"{i}h", d=heart, fill="#ffd9d2"), r.Liquid(i, heart, RED).pour(0.4, 1.4, 0.8)], "Liquid (letters)": lambda i: [word(i, "#d7e6f5", 74, "AGUA"), r.Liquid(i, text_path("AGUA", 74), "#3f8fd0").pour(0.4, 1.4, 0.75)],
    "zipper": lambda i: [word(f"{i}u", INK, 60, "hola"), small(r.zipper(i, [Text(f"{i}z", text="ABRE", size=330, weight=900, fill="#ffffff", x=540, y=540)], 0.4, 1.4, w=1080, h=1080), 0.23)], "curtains": lambda i: [word(f"{i}u", INK, 60, "hola"), small(r.curtains(i, 0.4, 1.4, h=1080), 0.23)],
    "slice_": lambda i: r.slice_(i, card(i), 0.7, gap=16, color=INK), "shatter": lambda i: r.shatter(i, card(i), 0.7, n=14, power=0.5), "peel": lambda i: [word(f"{i}u", INK, 60, "$0"), r.peel(i, card(i, "$99"), 0.5, 1.2)], "scratch": lambda i: r.scratch(i, card(i), 0.3, 1.3, width=30), "unroll": lambda i: r.unroll(i, card(i), 0.4, 1.0),
    "spotlight": lambda i: [*card(f"{i}k", "Boom", TEAL), small(r.spotlight(i, keys((0, 300), (1.5, 780, "in_out"), (D, 300, "in_out")), 540, 210, h=1080), 0.23)], "iris": lambda i: [*card(i, "Boom", TEAL), small(r.iris(f"{i}i", 0.6, 1.0, y=540, h=1080, hold=0.4), 0.23)],
    "splash": lambda i: [*card(i, "Boom", TEAL), small(r.splash(f"{i}s", 0.6, 1.5, h=1080), 0.23)], "bars": lambda i: [*card(i, "Boom", TEAL), small(r.bars(f"{i}b", 0.6, 1.4, h=1080, angle=-20), 0.23)],
}
sheet("tricks", shows, 5, "#e8ddc6", PAPER, INK)
