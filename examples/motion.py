"""One small scene for each ready movement, shader, deformation, stroke, trick and camera order, with the name that the code uses. README.md shows every one of them as a GIF.
    python -m vectorframes moves                                     # the same names with their arguments
    python -m vectorframes preview examples/motion.py --count 40     # all of them in one sheet for each family
    python docs/images/tools.py motion-tricks-zipper               # the picture of one (`motion`: all of them, and their table in README.md)
A new piece in the library: one entry here, its Spanish name in vectorframes/library.py, and `python docs/images/tools.py motion-<family>-<name> gallery` (tested)."""

from collections.abc import Callable

from vectorframes import (
    Camera3D,
    Composition,
    Deform,
    Ellipse,
    Gradient,
    Group,
    Path,
    Puppet,
    Rect,
    Rig,
    Scene,
    Shader,
    Text,
    animate,
    keys,
)
from vectorframes import deform as d
from vectorframes import moves as m
from vectorframes import shaders as x
from vectorframes import strokes as k
from vectorframes import tricks as r
from vectorframes.elements import Element
from vectorframes.outline import text_path
from vectorframes.pathmath import bounds

W, D = 1080, 3.0
INK, PAPER, RED, GOLD, TEAL, NIGHT, GREEN, SKY = "#22304a", "#f5efe2", "#d9553f", "#f2c14e", "#8fc1b5", "#1a2238", "#7fce5c", "#6fc3ff"
Drawn = list[Element]
Cell = Callable[[str], Element | Drawn]
CELLS: dict[str, dict[str, Cell]] = {}                                          # family -> name -> what draws it, in a square of 240 around (0, 0)
LOOK: dict[str, tuple[int, str, str, str]] = {}                                 # columns, background, plate, letters


# ---- things to move ---------------------------------------------------------------------------------------------------
def R(id: str, x0: float, y: float, w: float, h: float, fill: str, r: float = 0) -> Rect:
    return Rect(id, x=x0, y=y, w=w, h=h, r=r, fill=fill)


def O(id: str, x0: float, y: float, rx: float, fill: str, ry: float | None = None) -> Ellipse:
    return Ellipse(id, x=x0, y=y, rx=rx, ry=ry, fill=fill)


def P(id: str, path: str, fill: str) -> Path:
    return Path(id, d=path, fill=fill)


def L(id: str, path: str, color: str, width: float = 6) -> Path:
    return Path(id, d=path, fill=None, stroke=color, stroke_width=width)


def word(id: str, color: str = GOLD, size: float = 70, text: str = "Boom", y: float = 0) -> Text:
    return Text(f"{id}w", text=text, size=size, weight=900, fill=color, y=y)


def pal(i: str, sleeping: bool = False) -> Drawn:
    """A small monster with headphones."""
    eyes = [L(f"{i}z{s}", f"M{s * 22 - 11} -30q11 10 22 0", INK, 5) for s in (-1, 1)] if sleeping else [e for s in (-1, 1) for e in (O(f"{i}e{s}", s * 22, -32, 17, "#ffffff"), O(f"{i}p{s}", s * 20, -30, 7.5, INK))]
    return [L(f"{i}al", "M-50 24q-26 4 -30 -20", "#d96f35", 15), L(f"{i}ar", "M50 24q26 4 30 -20", "#d96f35", 15), P(f"{i}b", "M-56 82V-24C-56 -100 56 -100 56 -24V82Q28 92 0 82Q-28 92 -56 82Z", "#ef854a"), O(f"{i}t", 0, 48, 33, "#fbd3a2", 36),
            *eyes, P(f"{i}m", "M-20 -4Q0 18 20 -4Q0 6 -20 -4Z", INK), L(f"{i}h", "M-60 -34C-60 -112 60 -112 60 -34", "#f5efe2", 9), R(f"{i}hl", -60, -26, 19, 38, RED, 9), R(f"{i}hr", 60, -26, 19, 38, RED, 9)]


def ball(i: str, rx: float = 38) -> Drawn:
    s = rx / 40
    return [O(f"{i}o", 0, 0, rx, RED), P(f"{i}s", f"M{-39 * s} {-8 * s}Q0 {-26 * s} {39 * s} {-8 * s}V{8 * s}Q0 {-10 * s} {-39 * s} {8 * s}Z", "#ffffff"), O(f"{i}g", -14 * s, -24 * s, 7 * s, "#f3a08f", 5 * s)]


HEART = "M0 80C-120 -10 -90 -90 -45 -85C-15 -82 0 -55 0 -45C0 -55 15 -82 45 -85C90 -90 120 -10 0 80Z"
STAR = "M0 -80L23 -28L79 -23L37 14L50 70L0 41L-50 70L-37 14L-79 -23L-23 -28Z"
GEAR = "M-13 -84H13L18 -62L36 -54L55 -67L73 -48L60 -30L66 -13L84 -13V13L66 18L58 36L70 54L52 72L34 60L18 66L13 84H-13L-18 66L-36 58L-54 70L-72 52L-60 34L-66 18L-84 13V-13L-66 -18L-58 -36L-70 -54L-52 -72L-34 -60L-18 -66Z"
pill = lambda i, text, fill=RED, ink="#ffffff", size=46, w=180, h=86: [R(f"{i}pl", 0, 0, w, h, fill, 22), word(i, ink, size, text)]


def landscape(i: str) -> Drawn:
    return [Rect(f"{i}sky", w=350, h=350, fill=Gradient(((0, "#2e4a8c"), (0.18, "#2e4a8c"), (0.55, "#e58a6a"), (1, "#f7cf7a")), angle=90)), O(f"{i}sun", 40, -8, 30, "#fff1c2"), P(f"{i}m1", "M-175 78L-140 34L-70 -46L-20 20L30 -26L175 88V175H-175Z", "#5a4a7a"),
            P(f"{i}snow", "M-70 -46L-88 -19L-74 -26L-62 -16L-50 -20Z", "#fff6e6"), P(f"{i}m2", "M-175 72L-140 60Q-60 14 10 54T140 40L175 34V175H-175Z", "#2f6a5c"), P(f"{i}m3", "M-175 108L-140 98Q-40 58 50 90T140 82L175 78V175H-175Z", "#1f4a45"), *(P(f"{i}t{n}", f"M{q} 96l-13 0l13 -40l13 40Z", "#14332f") for n, q in enumerate((-84, -62, 74)))]


def penguin(i: str) -> Drawn:
    return [P(f"{i}b", "M-50 74C-66 -10 -48 -86 0 -86C48 -86 66 -10 50 74Z", "#10182b"), P(f"{i}w", "M-34 74C-44 6 -30 -40 0 -40C30 -40 44 6 34 74Z", "#ffffff"), *(O(f"{i}e{s}", s * 15, -50, 8, "#ffffff") for s in (-1, 1)), *(O(f"{i}p{s}", s * 14, -49, 4, INK) for s in (-1, 1)), P(f"{i}k", "M-12 -36H12L0 -22Z", GOLD),
            *(O(f"{i}f{s}", s * 22, 78, 20, GOLD, 9) for s in (-1, 1)), *(P(f"{i}a{s}", f"M{s * 46} -26Q{s * 80} 10 {s * 62} 40Q{s * 50} 30 {s * 48} 10Z", "#10182b") for s in (-1, 1))]


def car(i: str) -> Drawn:
    return [P(f"{i}c", "M-88 30V2Q-86 -8 -70 -10L-40 -14L-20 -44Q-16 -50 -6 -50H34Q42 -50 48 -42L64 -12Q88 -8 88 8V30Z", RED), P(f"{i}w", "M-24 -14L-10 -38H10V-14ZM18 -14V-38H34L48 -14Z", "#cfe8ff"), *(e for s in (-1, 1) for e in (O(f"{i}t{s}", s * 50, 32, 21, "#10182b"), O(f"{i}h{s}", s * 50, 32, 9, "#cfd6e6"))), R(f"{i}l", -82, 6, 12, 9, "#ffe9a8", 3)]


def tv(i: str, text: str = "ON", screen: str = TEAL) -> Drawn:
    return [L(f"{i}an", "M-34 -92L0 -58L34 -92", "#cfe0ff", 7), R(f"{i}b", 0, 10, 180, 130, "#5b6b86", 22), R(f"{i}s", 0, 10, 150, 100, screen, 12), word(i, INK, 48, text, 11)]


def phone(i: str) -> Drawn:
    return [R(f"{i}b", 0, 0, 92, 168, "#10182b", 18), R(f"{i}s", 0, 0, 78, 146, "#cfe8ff", 8), P(f"{i}bl", "M-22 14Q-16 6 -16 -10Q-16 -28 0 -28Q16 -28 16 -10Q16 6 22 14Z", RED), O(f"{i}c", 0, 20, 7, RED), O(f"{i}n", 20, -30, 12, GOLD)]


def balloon(i: str) -> Drawn:
    return [L(f"{i}s", "M0 34Q-10 58 2 78T0 100", "#cfe0ff", 3), P(f"{i}k", "M0 26L-10 42H10Z", "#b13c2b"), O(f"{i}b", 0, -30, 50, RED, 60), O(f"{i}g", -20, -56, 9, "#f3a08f", 14)]


def invader(i: str) -> Drawn:
    rows = ("00100000100", "00010001000", "00111111100", "01101110110", "11111111111", "10111111101", "10100000101", "00011011000")
    return [R(f"{i}{a}_{b}", (b - 5) * 15, (a - 3.5) * 15, 15.6, 15.6, GREEN) for a, row in enumerate(rows) for b, c in enumerate(row) if c == "1"]


def pixel_heart(i: str) -> Drawn:
    rows = ("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")
    return [R(f"{i}{a}_{b}", (b - 3) * 22, (a - 2.5) * 22, 22.6, 22.6, "#ffffff" if (a, b) == (1, 1) else RED) for a, row in enumerate(rows) for b, c in enumerate(row) if c == "1"]


def game(i: str, color: str = RED, name: str = "JEFE") -> Drawn:
    return [R(f"{i}cb", 0, 0, 124, 172, "#fffaf0", 14), R(f"{i}cp", 0, -20, 102, 106, color, 8), Path(f"{i}cs", d=STAR, fill=GOLD, y=-18).scale(0.46), word(f"{i}c", INK, 27, name, 60)]


def slime(i: str) -> Drawn:
    return [P(f"{i}b", "M-74 60C-90 40 -72 -56 0 -56C72 -56 90 40 74 60Z", GREEN), L(f"{i}g", "M-50 -2Q-42 -30 -18 -38", "#c9f2b0", 8), *(O(f"{i}e{s}", s * 24, 0, 14, "#ffffff", 17) for s in (-1, 1)), *(O(f"{i}p{s}", s * 22, 3, 6.5, INK, 8) for s in (-1, 1)), P(f"{i}m", "M-16 26Q0 44 16 26Q0 33 -16 26Z", INK)]


def flan(i: str) -> Drawn:
    return [P(f"{i}b", "M-46 -40H46L68 56H-68Z", GOLD), P(f"{i}c", "M-50 -44Q0 -56 50 -44L56 -14Q46 4 38 -12Q26 14 12 -10Q0 6 -14 -10Q-28 16 -40 -8Q-50 2 -56 -14Z", "#8a4b22"), O(f"{i}h", 0, -56, 12, RED)]


def bomb(i: str) -> Drawn:
    return [L(f"{i}f", "M24 -44Q44 -86 72 -66", "#d9c39a", 8), O(f"{i}s", 74, -66, 13, GOLD), O(f"{i}s2", 74, -66, 6, "#ffffff"), O(f"{i}b", -6, 18, 62, "#10182b"), R(f"{i}n", 20, -42, 32, 22, "#10182b", 4), O(f"{i}g", -30, -10, 10, "#5b6b86", 15), L(f"{i}o", "M-50 14A46 46 0 0 0 40 14", "#26314d", 5)]


def lollipop(i: str) -> Drawn:
    wedge = lambda n: f"M0 0Q{_p(62 * 0.5, n * 60 - 40)} {_p(62, n * 60)}A62 62 0 0 1 {_p(62, n * 60 + 30)}Q{_p(62 * 0.5, n * 60 - 10)} 0 0Z"
    return [R(f"{i}s", 0, 70, 10, 90, "#fffaf0", 5), O(f"{i}b", 0, -12, 62, "#ffffff"), Group(f"{i}w", y=-12, children=[P(f"{i}{n}", wedge(n), RED) for n in range(6)])]


def _p(rad: float, deg: float) -> str:
    import math

    return f"{rad * math.cos(math.radians(deg)):.1f} {rad * math.sin(math.radians(deg)):.1f}"


def coin(i: str) -> Drawn:
    return [O(f"{i}a", 0, 0, 72, "#c98f1f"), O(f"{i}b", 0, 0, 60, GOLD), Path(f"{i}s", d=STAR, fill="#fff1c2").scale(0.52)]


def machine(i: str) -> Drawn:
    return [R(f"{i}b", 0, 4, 140, 160, "#e6edf8", 14), R(f"{i}p", 0, -58, 140, 6, "#b9c6dd"), O(f"{i}k", -48, -67, 6, RED), O(f"{i}k2", -30, -67, 6, TEAL), O(f"{i}o", 0, 18, 52, "#8795b3"), O(f"{i}g", 0, 18, 41, "#2f4c86"),
            Group(f"{i}t", y=18, clip=Ellipse(f"{i}tc", rx=41), children=[Group(f"{i}tt", rotation=keys((0, 0), (D, 1080, "linear")), children=[P(f"{i}c1", "M-44 6Q-20 -14 0 6T44 6V46H-44Z", SKY), O(f"{i}c2", 14, 22, 13, RED), O(f"{i}c3", -18, 24, 10, GOLD)])])]


def rocket(i: str) -> Drawn:
    return [P(f"{i}f", "M-16 60Q0 112 16 60Z", GOLD), P(f"{i}l", "M-24 20L-52 62L-22 54ZM24 20L52 62L22 54Z", RED), P(f"{i}b", "M0 -92C36 -56 34 20 22 60H-22C-34 20 -36 -56 0 -92Z", "#ffffff"), P(f"{i}n", "M0 -92C15 -77 23 -60 27 -44H-27C-23 -60 -15 -77 0 -92Z", RED), O(f"{i}w", 0, -14, 15, INK), O(f"{i}w2", 0, -14, 10, SKY)]


def family(name: str, columns: int, background: str, plate: str, ink: str, cells: dict[str, Cell]) -> None:
    CELLS[name], LOOK[name] = cells, (columns, background, plate, ink)


# ---- every movement of vectorframes.moves: what, and how it moves --------------------------------------------------------
def moving(thing: Callable[[str], Drawn], move: m.Move, before: Callable[[str], Drawn] | None = None, after: Callable[[str], Drawn] | None = None, blur: float = 0.0) -> Cell:
    return lambda i: [*(before(f"{i}u") if before else []), animate(Group(f"{i}_mv", children=thing(i)), move, blur=blur), *(after(f"{i}o") if after else [])]


ground = lambda y, color="#1d2943": lambda i: [R(f"{i}fl", 0, y + 60, 260, 120, color)]
moves: dict[str, Cell] = {
    # entrances
    "pop": moving(lambda i: [P(f"{i}b", "M-84 -58H84Q96 -58 96 -46V22Q96 34 84 34H-16L-46 66V34H-84Q-96 34 -96 22V-46Q-96 -58 -84 -58Z", "#ffffff"), word(i, RED, 58, "¡Hola!", -12)], m.pop(at=0.5)),
    "slam": moving(lambda i: [word(i, GOLD, 64, "BOOM")], m.slam(at=0.6, size=3)), "drop": moving(lambda i: [R(f"{i}b", 0, 26, 104, 104, "#c98a4b", 6), R(f"{i}t", 0, 26, 26, 104, "#e9c48c"), R(f"{i}h", 0, -20, 104, 12, "#a96f35", 4)], m.drop(at=0.4, height=260), ground(78)),
    "swoosh": moving(car, m.swoosh(at=0.5, far=280, side="right"), ground(53), blur=0.5), "spin_in": moving(lambda i: [P(f"{i}s", STAR, GOLD)], m.spin_in(at=0.4)),
    "unfold": moving(lambda i: [R(f"{i}p", 0, 0, 130, 150, "#fffaf0", 4), *(R(f"{i}l{n}", -10 if n == 4 else 0, -28 + 22 * n, 76 if n == 4 else 96, 8, "#c9c2b2", 4) for n in range(5)), R(f"{i}h", 0, -54, 96, 16, RED, 4)], m.unfold(at=0.5), lambda i: [R(f"{i}r", 0, -80, 156, 12, "#8795b3", 6)]),
    "stretch_in": moving(lambda i: tv(i)[1:], m.stretch_in(at=0.5)), "roll_in": moving(lambda i: [O(f"{i}t", 0, 0, 60, "#0d1424"), O(f"{i}r", 0, 0, 40, "#cfd6e6"), *(Path(f"{i}s{n}", d="M0 0V-38", fill=None, stroke="#5b6b86", stroke_width=9, rotation=72 * n) for n in range(5)), O(f"{i}c", 0, 0, 11, RED)], m.roll_in(at=0.3, far=260, dur=1.0), ground(60)),
    "flip_in": moving(game, m.flip_in(at=0.5)), "glitch_in": moving(lambda i: [word(i, "#ffffff", 62, "ERROR")], m.glitch_in(at=0.5, amount=40)), "appear": moving(lambda i: [word(i, "#ffffff", 62, "MAGIA")], m.appear(at=0.4, dur=1.0)),
    # exits
    "leave": moving(car, m.leave(at=1.5, far=300), ground(53), blur=0.5), "shrink": moving(balloon, m.shrink(at=1.7)), "topple": moving(lambda i: [R(f"{i}b", 0, 0, 150, 90, RED, 12), word(i, "#ffffff", 60, "FIN")], m.topple(at=1.2)),
    "sucked": moving(lambda i: [Group(f"{i}pp", y=-52, children=[R(f"{i}p", 0, 0, 76, 92, "#fffaf0", 4), *(R(f"{i}l{n}", 0, -24 + 16 * n, 52, 6, "#c9c2b2", 3) for n in range(4))])], m.sucked(at=1.4, to=(0, 118)), after=lambda i: [P(f"{i}t", "M-44 46H44L34 112H-34Z", "#8795b3"), R(f"{i}r", 0, 46, 100, 12, "#b9c6dd", 6), *(R(f"{i}v{n}", n * 20, 80, 6, 44, "#6b7896", 3) for n in (-1, 0, 1))]),
    "vanish": moving(lambda i: [R(f"{i}p", 0, 0, 124, 156, "#f3e3c0", 4), *(R(f"{i}l{n}", 0, -40 + 20 * n, 92, 8, "#c4a878", 4) for n in range(5)), O(f"{i}s", 36, 58, 12, RED)], m.vanish(at=1.0, dur=1.4)),
    # loops
    "headbop": moving(pal, m.headbop(bpm=120)), "bounce": moving(lambda i: [Group(f"{i}by", y=54, children=ball(i))], m.bounce(bpm=120, height=92), lambda i: [*ground(92)(i)]), "heartbeat": moving(lambda i: [P(f"{i}h", HEART, RED), O(f"{i}g", -46, -50, 13, "#f3a08f", 9)], m.heartbeat(bpm=80)),
    "wiggle": moving(slime, m.wiggle(amount=1.2)), "jitter": moving(lambda i: [Shader(f"{i}k", [P(f"{i}s", STAR, GOLD)], x.outline("#ffffff", 9))], m.jitter(1.4)), "rattle": moving(machine, m.rattle(1.0), ground(86)),
    "breathe": moving(lambda i: pal(i, sleeping=True), m.breathe(period=3, amount=0.05), after=lambda i: [Text(f"{i}z{n}", text="z", size=26 + 8 * n, weight=900, fill="#cfe0ff", x=72 + 14 * n, y=-54 - 24 * n, opacity=keys((0, 0), (0.4 * n + 0.2, 0), (0.4 * n + 0.6, 1), (2.3, 1), (2.8, 0))) for n in range(2)]),
    "float": moving(balloon, m.float_(height=14, period=3, turn=5)), "swing": moving(lambda i: [L(f"{i}r", "M-46 -100V-34M46 -100V-34", "#b9c6dd", 5), R(f"{i}b", 0, 4, 156, 78, GOLD, 12), word(i, INK, 44, "OPEN", 5)], m.swing(period=1.5, angle=12)),
    "rock": moving(penguin, m.rock(period=1), ground(84)), "spin": moving(lambda i: [P(f"{i}g", GEAR, GOLD), O(f"{i}h", 0, 0, 27, "#2c3c5b")], m.spin(speed=1 / 3, at=-3)),
    "orbit": lambda i: [O(f"{i}r", 0, 0, 92, "#40547c", 34), O(f"{i}r2", 0, 0, 88, "#2c3c5b", 31), O(f"{i}wh", 0, 0, 46, "#4a90d9"), P(f"{i}w2", "M2 12Q24 6 30 18Q18 36 0 40Q-8 24 2 12Z", GREEN), animate(Group(f"{i}m", children=[O(f"{i}mm", 0, 0, 15, "#ffffff"), O(f"{i}mc", 4, 3, 4, "#c3cde0")]), m.orbit(rx=90, ry=32, period=1.5, depth=0.35)), P(f"{i}pt", "M-46 0A46 46 0 0 1 46 0Q0 16 -46 0Z", "#4a90d9"), O(f"{i}c", -8, -22, 15, GREEN, 9)],
    "sway": lambda i: [animate(Group(f"{i}g", children=[L(f"{i}s", "M0 46V-46", "#4f9a45", 9), P(f"{i}l", "M0 16Q-46 12 -50 -22Q-10 -20 0 16ZM0 0Q42 -6 48 -38Q8 -34 0 0Z", GREEN), *(Group(f"{i}p{n}", y=-60, rotation=60 * n, children=[O(f"{i}pp{n}", 0, -20, 12, "#ffffff", 17)]) for n in range(6)), O(f"{i}o", 0, -60, 13, GOLD)]), m.sway(period=1.5, angle=14)), P(f"{i}t", "M-38 44H38L28 100H-28Z", RED), R(f"{i}e", 0, 46, 88, 16, "#b13c2b", 5)],
    "ripple": moving(lambda i: [word(i, SKY, 70, "OLAS")], m.ripple(amount=9, length=150, speed=2 / 3)), "scribble": moving(lambda i: [L(f"{i}h", "M-62 78V-14L0 -72L62 -14V78ZM-14 78V30H16V78M-42 -2H-24V18H-42Z", "#ffffff", 7), O(f"{i}s", 78, -74, 17, GOLD)], m.scribble(amount=2.6)),
    "hover3d": moving(game, m.hover3d(angle=26, period=3)),
    # accents
    "punch": moving(lambda i: [word(i, GOLD, 50, "GRATIS")], m.punch(at=0.8, amount=0.34)), "tada": moving(lambda i: [L(f"{i}a", "M-46 -56H-74Q-74 -8 -34 -4M46 -56H74Q74 -8 34 -4", "#c98f1f", 11), P(f"{i}c", "M-50 -76H50Q50 10 10 20V48H-10V20Q-50 10 -50 -76Z", GOLD), R(f"{i}b", 0, 62, 86, 28, "#8a5a2b", 6), Path(f"{i}s", d=STAR, y=-32, fill="#fff6dc").scale(0.3)], m.tada(at=0.8)),
    "rubber": moving(lambda i: pill(i, "CHICLE", "#f07ba5", size=40), m.rubber(at=0.7)), "jello": moving(flan, m.jello(at=0.7), lambda i: [O(f"{i}p", 0, 60, 96, "#e6edf8", 13)]),
    "nope": moving(lambda i: [R(f"{i}b", 0, 0, 176, 66, "#ffffff", 14), *(O(f"{i}d{n}", -56 + 28 * n, 0, 8, INK) for n in range(4)), L(f"{i}x", "M52 -10L72 10M72 -10L52 10", RED, 7)], m.nope(at=0.8, amount=26)), "hop": moving(slime, m.hop(at=0.6, height=78, dur=0.8), ground(60)),
    "hit": moving(pal, m.hit(at=0.7, power=0.6)), "shake": moving(bomb, m.shake(at=0.7, power=0.8, dur=0.9)), "tug": moving(slime, m.tug(at=0.7, dx=42, dy=-26, radius=80, point=(0.96, 0.6))), "whirl": moving(lambda i: lollipop(i)[1:], m.whirl(at=0.6, dur=1.6)),
    "spin3d": moving(coin, m.spin3d(at=0.6, dur=1.4, turns=2)), "blink": moving(pixel_heart, m.blink(at=0.8, times=4, gap=0.12)), "flash": moving(invader, m.flash(at=0.8, dur=0.45)),
}
family("moves", 9, INK, "#2c3c5b", "#cfe0ff", moves)

# ---- shaders --------------------------------------------------------------------------------------------------------------
go = keys((0, 0), (0.4, 0), (1.6, 1, "in_out"), (2.6, 0, "in_out"), (D, 0))
side = keys((0, -58), (0.75, 58, "in_out"), (1.5, -58, "in_out"), (2.25, 58, "in_out"), (D, -58, "in_out"))


def compare(thing: Callable[[str], Drawn], *effects: x.Effect) -> Cell:
    """Without and with it: a line crosses the drawing and leaves the effect behind."""
    edge = keys((0, -124), (0.2, -124), (1.3, 124, "in_out"), (1.9, 124), (2.9, -124, "in_out"), (D, -124))
    return lambda i: [*thing(f"{i}a"), Group(f"{i}g", mask=Group(f"{i}mk", x=edge, children=[R(f"{i}m", -200, 0, 400, 400, "#ffffff")]), children=[Shader(i, thing(f"{i}b"), *effects)]), Group(f"{i}ln", x=edge, children=[R(f"{i}l", 0, 0, 4, 260, "#ffffff")])]


hopping = lambda i: Group(f"{i}o", x=keys((0, -70), (1.5, 70, "in_out"), (D, -70, "in_out")), y=keys((0, 26), (0.75, -44, "out"), (1.5, 26, "in"), (2.25, -44, "out"), (D, 26, "in")), children=ball(f"{i}b", 28))
shaders: dict[str, Cell] = {
    "bloom": lambda i: Shader(i, [O(f"{i}s", 0, -22, 40, "#ffe9a8"), word(i, GOLD, 50, "bloom", 58)], x.bloom(keys((0, 0.1), (1.5, 1.6, "in_out"), (D, 0.1, "in_out")))), "glow": lambda i: Shader(i, [P(f"{i}h", STAR, "#ffffff")], x.glow("#4fd8ff", strength=keys((0, 0.2), (1.5, 1.4, "in_out"), (D, 0.2, "in_out")))),
    "neon": lambda i: Shader(i, [L(f"{i}f", "M-88 -46H88V46H-88Z", "#ffffff", 6), word(i, "#ffffff", 56, "OPEN")], x.neon("#ff4fd8", power=x.flicker(0.3, 0.8))), "flicker": lambda i: [L(f"{i}c", "M0 -130V-64", "#5b6b86", 5), O(f"{i}o", 0, -14, 36, "#46557a"), Group(f"{i}on", opacity=x.flicker(0.4, 1.4), children=[Shader(i, [O(f"{i}b", 0, -14, 36, "#fff2c4")], x.glow("#ffd76a", strength=1.5))]), P(f"{i}n", "M-16 -44H16V-64H-16Z", "#8795b3")],
    "relief": lambda i: Shader(i, [word(i, "#7d8fb8", 56, "METAL")], x.relief(keys((0, -140), (D, 220, "linear")))), "Shine": lambda i: x.Shine(i, [R(f"{i}b", 0, 0, 180, 110, "#c98f1f", 16), word(i, "#fff1c2", 62, "VIP")], 0.8, 0.9), "extrude": lambda i: Shader(i, [word(i, "#ffffff", 80, "3D", -12)], x.extrude(keys((0, 0), (0.4, 0), (1.2, 34, "back_out"), (2.6, 34), (D, 0, "in_out")), 50, RED)),
    "flat": compare(slime, x.flat("#15ff8a", rim="#ffffff", width=5)), "outline": compare(slime, x.outline("#ffffff", 9)), "shadow": lambda i: [R(f"{i}bg", 0, 0, 260, 260, "#e8ddc6"), Shader(i, [Group(f"{i}g", y=keys((0, 8), (1.5, -22, "in_out"), (D, 8, "in_out")), children=pill(i, "SOMBRA", RED, size=36))], x.shadow(0, keys((0, 6), (1.5, 44, "in_out"), (D, 6, "in_out")), 9))],
    "chroma": lambda i: Shader(i, [word(i, "#ffffff", 56, "LENTE")], x.chroma(keys((0, 2), (0.8, 2), (0.84, 18), (1.4, 2, "out"), (2.0, 2), (2.04, 12), (2.5, 2, "out"), (D, 2)))), "glitch": lambda i: Shader(i, [R(f"{i}b", 0, 0, 190, 100, RED, 10), word(i, "#ffffff", 50, "SEÑAL")], x.glitch([0.5, 1.7], 0.6, 36)),
    "vhs": lambda i: Shader(i, [*landscape(i), Text(f"{i}p", text="PLAY", size=24, weight=800, fill="#ffffff", x=-66, y=-88)], x.vhs()), "scanlines": lambda i: Shader(i, [Rect(f"{i}bg", w=260, h=260, fill="#16324a"), *invader(i)], x.scanlines(8, 0.5)), "film": lambda i: Shader(i, landscape(i), x.grade(saturation=0.25), x.film(0.5)),
    "water": lambda i: Shader(i, [Rect(f"{i}bg", w=300, h=300, fill="#2f7fc0"), P(f"{i}f", "M-62 0Q-20 -50 40 0L74 -30V30L40 0Q-20 50 -62 0Z", "#ff9a4f"), O(f"{i}e", -34, -8, 7, "#ffffff"), O(f"{i}e2", -35, -8, 3.5, INK)], x.water(14, 70), area=(-150, -150, 300, 300)),
    "heat": lambda i: Shader(i, [Rect(f"{i}bg", w=300, h=300, fill="#f2a65a"), O(f"{i}s", 50, -44, 32, "#fff1c2"), P(f"{i}g", "M-150 60H150V150H-150Z", "#d9783f"), L(f"{i}c", "M-40 70V-50M-40 20H-74V-14M-40 34H-8V2", "#3f8a4a", 22)], x.heat(9), area=(-150, -150, 300, 300)),
    "goo": lambda i: Shader(i, [O(f"{i}a", -30, 0, 46, GREEN), Ellipse(f"{i}b", x=keys((0, 82), (1.5, 14, "in_out"), (D, 82, "in_out")), rx=27, fill=GREEN), Ellipse(f"{i}c", x=-30, y=keys((0, 0), (1.5, -78, "in_out"), (D, 0, "in_out")), rx=20, fill=GREEN)], x.goo()), "dissolve": lambda i: Shader(i, [P(f"{i}h", HEART, RED)], x.dissolve(go, scale=36)),
    "focus": lambda i: Shader(i, landscape(i), x.focus(keys((0, 14), (1.2, 0, "in_out"), (2, 0), (D, 14, "in_out"))), area=(-150, -150, 300, 300)), "motion_blur": lambda i: Shader(i, [Group(f"{i}g", x=side, children=[Group(f"{i}cs", children=car(i)).scale(0.62)])], x.motion_blur(x=side, shutter=1.2)),
    "retimed": lambda i: [e for n, clock in enumerate((lambda t: t, lambda t: D - t)) for e in [Group(f"{i}r{n}", y=-44 + 92 * n, children=[x.retimed(Group(f"{i}c{n}", x=keys((0, -70), (D, 70, "in_out")), children=ball(f"{i}b{n}", 28)), clock, ""), L(f"{i}l{n}", "M-96 40H96", "#5b6b86", 5)])]],
    "stepped": lambda i: [Group(f"{i}s{n}", y=-44 + 92 * n, children=[x.stepped(Group(f"{i}c{n}", x=side, children=ball(f"{i}b{n}", 28)), fps, ""), L(f"{i}l{n}", "M-96 40H96", "#5b6b86", 5)]) for n, fps in enumerate((60, 6))],
    "contour": lambda i: [Shader(i, slime(f"{i}a"), x.contour("#ffffff", 4), x.neon("#ff4fd8", 7)), Group(f"{i}g", mask=Group(f"{i}mk", x=side, children=[R(f"{i}m", 200, 0, 400, 400, "#ffffff")]), children=slime(f"{i}b"))],
    "zoom_blur": lambda i: x.zoom_blur(i, rocket(i), keys((0, 0), (0.4, 0), (1.3, 0.8, "in_out"), (2.2, 0, "in_out"), (D, 0))), "echo": lambda i: x.echo(hopping(i), 6, 0.05), "delayed": lambda i: [x.delayed(e, 0.18 * n, f"_{n}") if n else e for n in range(4) for e in [animate(Group(f"{i}g", x=-72 + 48 * n, y=20, children=[P(f"{i}s", STAR, (GOLD, RED, TEAL, "#ffffff")[n])]).scale(0.3), m.hop(at=0.5, height=70, dur=0.7))]],
    "grade": lambda i: Shader(i, landscape(i), x.grade(saturation=keys((0, 1), (0.4, 1), (1.3, 0, "in_out"), (2, 0), (D, 1, "in_out")))), "duotone": compare(landscape, x.duotone()), "posterize": compare(landscape, x.posterize(4)),
    "vignette": lambda i: [*landscape(i), Group(f"{i}v", x=-120, y=-120, opacity=keys((0, 0), (0.5, 0), (1.3, 1, "in_out"), (2.3, 1), (D, 0, "in_out")), children=[x.vignette(f"{i}vg", 240, 240, strength=0.95)])], "leak": lambda i: [*landscape(i), Group(f"{i}v", x=-120, y=-120, children=[x.leak(f"{i}lk", 240, 240, at=0.3, dur=2.2, strength=1.0)])],
    "Matte": lambda i: x.Matte(i, [Group(f"{i}mv", x=keys((0, 0), (D, 88, "linear")), children=[P(f"{i}{n}", f"M{-260 + 22 * n} 60l60 -120h22.5l-60 120Z", (GOLD, RED, TEAL, "#ffffff")[n % 4]) for n in range(20)])], word(i, size=68)),
    "Blend": lambda i: [O(f"{i}a", 0, -34, 54, "#e0342f"), x.Blend(i, [Ellipse(f"{i}b", x=keys((0, -80), (1.5, -30, "in_out"), (D, -80, "in_out")), y=26, rx=54, fill="#2fae4f"), Ellipse(f"{i}c", x=keys((0, 80), (1.5, 30, "in_out"), (D, 80, "in_out")), y=26, rx=54, fill="#2f5fe0")], "screen")],
}
family("shaders", 6, NIGHT, "#222c48", "#b9c8ee", shaders)

# ---- deformations -----------------------------------------------------------------------------------------------------------
back = keys((0, 0), (0.75, 1, "in_out"), (1.5, 0, "in_out"), (2.25, -1, "in_out"), (D, 0, "in_out"))
by = lambda a: keys(*((q.t, q.value * a, q.ease) for q in back.keys))
flag = lambda i: [L(f"{i}pole", "M-98 -76V104", "#8795b3", 8), *(R(f"{i}{n}", 0, -54 + 28 * n, 190, 28.5, c) for n, c in enumerate((RED, GOLD, RED, GOLD)))]
board = lambda i, s=33, a=INK, b="#ffffff": [Rect(f"{i}{n}", x=-2 * s + s * (n % 5), y=-2 * s + s * (n // 5), w=s + 0.4, h=s + 0.4, fill=a if n % 2 else b) for n in range(25)]
arm = lambda i: [P(f"{i}s", "M-96 -18H84V18H-96Z", RED), O(f"{i}h", 96, 0, 25, "#f0c8a0"), L(f"{i}t", "M86 -16L98 -34", "#f0c8a0", 13)]
bones = {"up": ((-90, 0), (0, 0)), "low": ((0, 0), (100, 0), "up")}
target = (keys((0, 60), (1.5, 20, "in_out"), (D, 60, "in_out")), by(-60))
slide = keys((0, -42), (0.4, -42), (0.7, 42, "in_out"), (1.8, 42), (2.1, -42, "in_out"), (D, -42))
warps: dict[str, Cell] = {
    "bend": lambda i: Deform(i, [R(f"{i}b", 0, -10, 40, 130, GOLD), R(f"{i}e", 0, 68, 40, 28, "#f07ba5", 6), R(f"{i}m", 0, 50, 40, 12, "#b9c6dd"), P(f"{i}t", "M-20 -74H20L0 -106Z", "#f0c8a0"), P(f"{i}n", "M-7 -95H7L0 -106Z", INK)], d.bend(by(60), axis="y")), "wave": lambda i: [flag(i)[0], Deform(i, flag(i)[1:], d.wave(13, 180, 2 / 3, pin="left"))],
    "squash": lambda i: Deform(i, slime(i), d.squash(by(0.3), "bottom")), "lean": lambda i: Deform(i, tv(i, "TV"), d.lean(by(0.28))), "taper": lambda i: Deform(i, [word(i, RED, 58, "LEJOS")], d.taper(top=keys((0, 1), (1.5, 0.3, "in_out"), (D, 1, "in_out")))), "twist": lambda i: [Deform(i, [O(f"{i}bk", 0, 0, 84, GOLD), *(Group(f"{i}k{n}", rotation=60 * n, children=[P(f"{i}q{n}", "M0 0L84 0A84 84 0 0 1 72.7 42Z", RED)]) for n in range(6))], d.twist(by(150)))],
    "bulge": lambda i: Deform(i, [word(i, INK, 60, "LUPA")], d.bulge(0.9, center=(keys((0, 0), (1.5, 1, "in_out"), (D, 0, "in_out")), 0.5), radius=70)), "pull": lambda i: Deform(i, slime(i), d.pull((0.94, 0.6), keys((0, 0), (0.5, 0), (1.3, 40, "out"), (2.0, 0, "elastic_out"), (D, 0)), keys((0, 0), (0.5, 0), (1.3, -30, "out"), (2.0, 0, "elastic_out"), (D, 0)), radius=70)),
    "jelly": lambda i: Group(f"{i}g", x=slide, children=[Deform(i, flan(i), d.jelly(x=slide, lag=0.16))]), "shock": lambda i: Deform(i, board(i), d.shock(0.5, amp=22, speed=130, width=70, fade=1.6)), "melt": lambda i: Deform(i, [word(i, RED, 56, "CALOR", -24)], d.melt(keys((0, 0), (0.4, 0), (2.6, 1, "in"), (D, 1)))),
    "tremble": lambda i: Deform(i, [P(f"{i}g", "M-58 74V-20C-58 -100 58 -100 58 -20V74L38 56L19 74L0 56L-19 74L-38 56Z", "#8795b3"), *(O(f"{i}e{s}", s * 20, -26, 10, "#ffffff", 14) for s in (-1, 1)), O(f"{i}m", 0, 12, 12, "#ffffff", 16)], d.tremble(4, 60)), "tilt": lambda i: Deform(i, board(i), d.tilt(ry=by(55), rx=12, distance=420)),
    "cylinder": lambda i: [R(f"{i}cb", 0, 4, 136, 150, "#c3cde0"), O(f"{i}cl", 0, 79, 68, "#c3cde0", 15), Deform(i, [R(f"{i}lb", 0, 0, 427, 96, RED), *(Text(f"{i}w{n}", text="SODA", size=42, weight=900, fill="#ffffff", x=142.4 * n) for n in (-1, 0, 1))], d.cylinder(keys((0, 0), (D, 120, "linear")), radius=68)), O(f"{i}ct", 0, -71, 68, "#e6edf8", 15), O(f"{i}ci", 0, -71, 58, "#a9b6cf", 11)],
    "ball": lambda i: [O(f"{i}bg", 0, 0, 86, "#ffffff"), Deform(i, [R(f"{i}{a}_{b}", (a - 4) * 38.6, (b - 3) * 38.6, 39, 39, RED) for a in range(9) for b in range(7) if (a + b) % 2], d.ball(keys((0, -180 / 7), (D, 180 / 7, "linear")), radius=86)), Ellipse(f"{i}rim", rx=86, fill=None, stroke=INK, stroke_width=5)], "Puppet": lambda i: Puppet(i, pal(i), {"a": (-50, 78), "b": (50, 78), "c": (0, -60)}).pin("c", by(48), -60),
    "Rig.turn": lambda i: Group(f"{i}g", x=8, children=[Rig(i, arm(i), bones).turn("up", by(16)).turn("low", by(46))]).scale(0.82), "Rig.reach": lambda i: [Rig(i, arm(i), bones).reach(("up", "low"), *target), Ellipse(f"{i}q", x=target[0], y=target[1], rx=13, fill=GOLD, stroke=INK, stroke_width=5)],
}
family("deform", 6, PAPER, "#ffffff", INK, warps)

# ---- lines by hand -----------------------------------------------------------------------------------------------------------
SAID = {"underline": "clave", "double": "gratis", "zigzag": "herror", "circle": "nuevo", "box": "aquí", "cross": "falso", "strike": "$99", "scratch": "aburrido", "check": "", "burst": "¡ya!", "surprise": "¿qué?", "highlight": "dato"}


def said(kind: str) -> Cell:
    text = SAID[kind]

    def make(i: str) -> Drawn:
        if text:
            x0, _, x1, _ = bounds(text_path(text, 100, 900))
            room, y = {"circle": (128, 0), "burst": (84, 0), "surprise": (120, 34)}.get(kind, (176, 0))
            thing: Element = word(i, INK, min(62, 100 * room / (x1 - x0)), text, y)
            thing.x = -22 if kind == "surprise" else 0
        else:
            thing = R(f"{i}bx", 0, 0, 130, 130, "#e8ddc6", 18)
        line = k.mark(thing if text else (-46, -46, 46, 46), kind, 0.5, color=GOLD if kind == "highlight" else RED, width=None if kind == "highlight" else 9 if text else 16, id=f"{i}m", leave=2.5)
        return [line, thing] if kind == "highlight" else [thing, line]
    return make


strokes: dict[str, Cell] = {n: said(n) for n in (*k.MARKS, "highlight")}
strokes |= {"arrow": lambda i: [k.arrow(i, (-84, 62), (30, -34), 0.4, color=RED, head=34, width=11, leave=2.5), O(f"{i}o", 66, -62, 24, GOLD)], "scribble": lambda i: [L(f"{i}f", "M-92 -66H92V66H-92Z", INK, 6), Group(f"{i}g", clip=Rect(f"{i}cl", w=180, h=128), children=[k.scribble(i, 176, 124, 0.4, 1.6, color=TEAL, width=32)])],
            "sparkle": lambda i: [P(f"{i}g", "M-60 -30L-34 -58H34L60 -30L0 56Z", SKY), P(f"{i}g2", "M-60 -30H60L0 56Z", "#4a9fe0"), P(f"{i}g3", "M-24 -30H24L0 56Z", "#a8dcff"), *(k.sparkle(f"{i}{n}", 0.4 + 0.5 * n, size=s, color=GOLD, x=px, y=py) for n, (px, py, s) in enumerate(((-52, -52, 46), (58, -24, 34), (-14, 34, 40), (30, -66, 30))))],
            "ink": lambda i: k.ink(i, "M-90 20C-60 -80 -20 -70 -20 0S40 80 50 0S90 -60 95 -20", 0.4, 0.9, width=13, color=INK, boil=7, leave=2.4)}
family("strokes", 4, PAPER, "#ffffff", INK, strokes)

# ---- tricks -------------------------------------------------------------------------------------------------------------------
card = lambda i, t="Boom", c=RED: [Rect(f"{i}c", w=190, h=120, r=18, fill=c), word(i, "#ffffff", 62, t)]
later = lambda i, t: Group(f"{i}lt", opacity=keys((0, 0), (t, 1, "hold")), children=[R(f"{i}lb", 0, 0, 260, 260, "#16324a"), *invader(f"{i}li")])
frame = lambda e, s=240 / W: Group(f"{e.id}_s", children=[e], x=-W / 2 * s, y=-W / 2 * s).scale(s)
tricks: dict[str, Cell] = {
    "Glass": lambda i: [R(f"{i}bg", 0, 0, 260, 260, "#5f9e97"), Group(f"{i}g", y=88, children=[r.Glass(i, 110, 160, "#f2a33c", foam="#fff4d8").pour(0.4, 1.3, 0.8)])], "Liquid": lambda i: [P(f"{i}h", HEART, "#ffd9d2"), r.Liquid(i, HEART, RED).pour(0.4, 1.4, 0.8)], "Liquid (letters)": lambda i: [word(i, "#c3d6ea", 66, "AGUA"), r.Liquid(i, text_path("AGUA", 66, 900), "#3f8fd0").pour(0.4, 1.4, 0.75)],
    "zipper": lambda i: [*landscape(f"{i}u"), frame(r.zipper(i, [Text(f"{i}z", text="ABRE", size=330, weight=900, fill="#ffffff", x=540, y=540)], 0.4, 1.4, w=W, h=W))], "curtains": lambda i: [*landscape(f"{i}u"), frame(r.curtains(i, 0.4, 1.4, h=W))],
    "slice_": lambda i: r.slice_(i, card(i), 0.9, gap=16, color=INK), "shatter": lambda i: r.shatter(i, card(i), 0.9, n=14, power=0.5), "peel": lambda i: [word(f"{i}u", INK, 74, "$0"), r.peel(i, card(i, "$99"), 0.5, 1.2)], "scratch": lambda i: [R(f"{i}cv", 0, 0, 190, 120, "#b9b3a6", 18), word(f"{i}cw", "#8f897c", 42, "RASCA"), r.scratch(i, card(i, "$$$", "#3f9a5a"), 0.5, 1.3, width=30)],
    "unroll": lambda i: r.unroll(i, [R(f"{i}p", 0, 0, 150, 190, "#e9c48c"), word(i, RED, 27, "BUSCADO", -66), Group(f"{i}q", y=30, children=slime(f"{i}s")).scale(0.7)], 0.4, 1.0),
    "spotlight": lambda i: [*pal(i), frame(r.spotlight(f"{i}l", keys((0, 260), (1.0, 820, "in_out"), (1.8, 540, "in_out"), (2.6, 540), (D, 260, "in_out")), 500, 230, h=W))], "iris": lambda i: [*landscape(i), later(i, 1.8), frame(r.iris(f"{i}i", 0.6, 0.8, x=720, y=505, h=W, hold=0.4, back=0.5))],
    "splash": lambda i: [*landscape(i), later(i, 1.35), frame(r.splash(f"{i}s", 0.6, 1.5, h=W))], "bars": lambda i: [*landscape(i), later(i, 1.3), frame(r.bars(f"{i}b", 0.6, 1.4, h=W, angle=-20))],
}
family("tricks", 5, "#e8ddc6", PAPER, INK, tricks)


# ---- the camera -----------------------------------------------------------------------------------------------------------------
def film(shoot: Callable[[Camera3D, str], None], sky: str = "#141033", **kw: float) -> Cell:
    """A set of 1080 x 1080 seen by a camera."""
    def make(i: str) -> Drawn:
        cam = Camera3D(f"{i}cam", width=W, height=W, **{"lens": 900, **kw})
        shoot(cam, i)
        return [Rect(f"{i}sky", w=260, h=260, fill=sky), frame(cam.element(D))]
    return make


def city(cam: Camera3D, i: str, sign: bool = True) -> None:
    cam.floor(f"{i}fl", 860, "#c65bff", field="#1d1547")
    for n in range(6):
        cam.box(f"{i}tw{n}", 200, 420 + 160 * (n * 5 % 3), 200, ("#3a5bd9", "#e2557f", "#2aa6a0")[n % 3], x=540 + (-1 if n % 2 else 1) * (480 + 60 * (n % 3)), y=860 - (420 + 160 * (n * 5 % 3)) / 2, z=100 + 420 * n)
    if sign:
        cam.box(f"{i}dice", 260, 260, 260, GOLD, {f: [Text(f"{i}q{f}", text="?", size=190, weight=900, fill="#7a4d00")] for f in ("front", "back", "left", "right")}, x=540, y=730, z=300, ry=25)


def s_layer(cam: Camera3D, i: str) -> None:
    ridge = lambda y, h, w: f"M-3000 {y}" + "".join(f"L{-3000 + w * (n + 0.5)} {y - h * (1 + 0.35 * (n * 7 % 5 - 2) / 2)}L{-3000 + w * (n + 1)} {y}" for n in range(int(6000 / w))) + "V2400H-3000Z"
    cam.layer(f"{i}sun", O(f"{i}su", 0, 0, 260, "#fff1c2"), x=620, y=130, z=2600)
    for n, (y, h, w, c, z) in enumerate(((160, 620, 900, "#a8627e", 1900), (260, 520, 700, "#5a4a7a", 900), (300, 300, 190, "#2f6a5c", 250), (400, 420, 300, "#14332f", -250))):
        cam.layer(f"{i}h{n}", P(f"{i}hp{n}", ridge(y, h, w), c), x=540, y=540, z=z)
    cam.to(0, 1.5, x=420, ease="in_out").to(1.5, 1.5, x=0, ease="in_out")


def s_card(cam: Camera3D, i: str) -> None:
    big = lambda j, kids: [Group(j, children=kids).scale(4.2)]
    cam.card(f"{i}c", big(f"{i}f", [word(f"{i}f", INK, 90, "?")]), big(f"{i}b", [Path(f"{i}st", d=STAR, fill=GOLD).scale(0.62)]), w=520, h=720, color="#fffaf0", color_back=RED, y=540, ry=keys((0, 0), (0.4, 0), (1.3, 180, "smooth"), (1.9, 180), (2.8, 360, "smooth"), (D, 360)))


def s_box(cam: Camera3D, i: str) -> None:
    face = lambda f, t: [Text(f"{i}{f}", text=t, size=230, weight=900, fill="#7a4d00")]
    cam.box(f"{i}b", 460, 460, 460, GOLD, {f: face(f, "?") for f in ("front", "back", "left", "right")}, y=560, ry=keys((0, 20), (D, 380, "linear")))
    cam.to(0, 0.001, rx=-22)


def s_letters(cam: Camera3D, i: str) -> None:
    cam.letters(f"{i}l", "3D", 620, 190, "#ffffff", "#ff4f8b", y=540, ry=keys((0, -42), (1.5, 42, "in_out"), (D, -42, "in_out")))


def s_floor(cam: Camera3D, i: str) -> None:
    cam.floor(f"{i}a", 860, "#c65bff", field="#1d1547")
    cam.floor(f"{i}b", 160, "#4fd8ff", field="#10263f", roof=True)
    cam.to(0, D, z=960, ease="linear")


def s_ring(cam: Camera3D, i: str) -> None:
    items = [[Group(f"{i}g{n}", children=game(f"{i}k{n}", c, t)).scale(2.7)] for n, (c, t) in enumerate(((RED, "UNO"), (TEAL, "DOS"), ("#3a5bd9", "TRES"), ("#f07ba5", "CUATRO"), (GREEN, "CINCO"), ("#8a5a86", "SEIS")))]
    cam.ring(f"{i}r", items, 520, y=540, z=520, turn=keys((0, 0), (0.6, 60, "smooth"), (1.0, 60), (1.6, 120, "smooth"), (2.0, 120), (2.6, 180, "smooth"), (D, 180)), tip=-6)


def s_to(cam: Camera3D, i: str) -> None:
    city(cam, i)
    cam.to(0.3, 1.2, z=330, x=-120, ry=36, rx=-6).to(1.8, 1.0, z=0, x=0, ry=0, rx=0)


def s_whip(cam: Camera3D, i: str) -> None:
    for n, (t, c) in enumerate((("ANTES", RED), ("AHORA", "#2aa6a0"))):
        cam.layer(f"{i}l{n}", Rect(f"{i}p{n}", w=900, h=520, r=60, fill=c), Text(f"{i}t{n}", text=t, size=230, weight=900, fill="#ffffff"), x=540 + 2000 * n, y=540)
    cam.whip(0.9, x=2000).whip(2.3, x=0)


def s_shake(cam: Camera3D, i: str) -> None:
    city(cam, i, False)
    fall = keys((0, -700), (0.4, -700), (0.8, 0, "in"), (D, 0))
    cam.layer(f"{i}ly", Group(f"{i}g", y=fall, children=[Group(f"{i}gg", children=[P(f"{i}h", "M-60 -20H60V70H-60ZM-90 -50H90V-14H-90Z", "#c3cde0"), word(i, INK, 36, "1000", 26)]).scale(3.4)]), x=540, y=620, z=200)
    cam.shake(0.8, 1.6, 0.8)


def s_handheld(cam: Camera3D, i: str) -> None:
    city(cam, i)
    cam.handheld(3.2)


def s_beat(cam: Camera3D, i: str) -> None:
    cam.layer(f"{i}ly", Group(f"{i}g", children=pal(i)).scale(4), x=540, y=560)
    cam.layer(f"{i}bk", *(Group(f"{i}y{n}", rotation=30 * n, children=[P(f"{i}yy{n}", "M0 0L-130 -1100H130Z", "#241b55")]) for n in range(12)), x=540, y=560, z=500)
    cam.beat([0.5 * n for n in range(6)], 0.14)


def s_sharp(cam: Camera3D, i: str) -> None:
    near, far = (cam.layer(f"{i}{n}", Group(f"{i}g{n}", children=kids(f"{i}k{n}")).scale(s), x=px, y=py, z=z) for n, kids, s, px, py, z in (("f", rocket, 7.5, 960, 420, 900), ("n", slime, 3.0, 350, 640, -100))[::-1])
    cam.sharp(0, near).sharp(0.9, far, strength=1.6).sharp(2.2, near, strength=1.6)


camera: dict[str, Cell] = {"layer": film(s_layer, "#e58a6a"), "card": film(s_card), "box": film(s_box), "letters": film(s_letters), "floor": film(s_floor), "ring": film(s_ring), "to": film(s_to), "whip": film(s_whip), "shake": film(s_shake), "handheld": film(s_handheld), "beat": film(s_beat), "sharp": film(s_sharp, "#26386b")}
family("camera", 4, "#0d0a24", "#141033", "#d9ccff", camera)


# ---- seen one by one, and all together ---------------------------------------------------------------------------------------------
def alone(group: str, name: str) -> Composition:
    """One piece in a square, for its GIF."""
    made = CELLS[group][name]("a_")
    return Composition(480, 480, 30, [Scene("one", D, background=LOOK[group][2], elements=[Group("see", x=240, y=240, children=made if isinstance(made, list) else [made]).scale(2)])])


def sheet(group: str) -> Scene:
    (columns, background, plate, ink), cells = LOOK[group], CELLS[group]
    rows = -(-len(cells) // columns)
    w, h = W / columns, W / rows
    out: Drawn = []
    for i, (name, make) in enumerate(cells.items()):
        made = make(f"{group}{i}_")
        size = min(w - 8, h - 48) / 240
        out.append(Group(f"cell{i}", x=(i % columns + 0.5) * w, y=(i // columns + 0.5) * h, clip=Rect(f"cut{i}", w=w - 8, h=h - 8, r=14), children=[
            Rect(f"plate{i}", w=w - 8, h=h - 8, r=14, fill=plate),
            Group(f"see{i}", y=-20, clip=Rect(f"seen{i}", w=min(w - 8, 240 * size), h=240 * size), children=[Group(f"in{i}", children=made if isinstance(made, list) else [made]).scale(size)]),
            Text(f"name{i}", text=name, y=h / 2 - 22, size=min(23, 1.55 * w / max(9, len(name))), weight=700, fill=ink)]))
    return Scene(group, D, background=background, elements=out)


composition = Composition(W, W, 30, [sheet(g) for g in CELLS])
