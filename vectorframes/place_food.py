"""The things of the kitchens and shops of Japan: bowls of noodles, pots with steam, sushi and the belt that carries it, racks of clothes, mannequins. Pieces for a `Place` like those of place_rooms.py (`p.ramen(...)`, `p.sushi_belt(...)`, `p.rail(...)`)."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

from vectorframes.colour import mix, shadow
from vectorframes.place_rooms import BUTTER, CORAL, CREAM, DARK, GOODS, INK, PALE, STEEL, TEAL, WHITE, WOOD, light, method, piece
from vectorframes.place_streets import ring

if TYPE_CHECKING:
    from vectorframes.places import Face, Place

INDIGO, LEAF, NORI, SALMON, TUNA, PRAWN, EGG = "#4a679f", "#8fb35c", "#4c6657", "#f2a07a", "#d86a60", "#f4b49a", "#f3cd6e"
RAIL = (CORAL, CREAM, TEAL, INDIGO, BUTTER, "#e08fa3", "#9a86b8", "#8fb35c", "#c98f62")


# ----------------------------------------------------------------------------- noodles
@piece
def ramen(self: Place, r: float = 0.11, color: str = CORAL, soup: str = "#e2a35a", steam: bool = True) -> None:
    """A bowl of noodles: its soup, noodles, half an egg, a leaf of seaweed and its sticks."""
    h, m = r * 0.78, r * 0.92
    self.drum(0, 0, r, r * 0.5, h * 0.16, shadow(color, 0.2), n=16)
    self.drum(0, h * 0.14, r, r * 0.52, h * 0.86, color, top=CREAM, r2=r, n=18, bands=((0.72, 0.84, CREAM),))
    flat = lambda x, z, q, c, n=14: ([(x + math.cos(math.tau * k / n) * q, h + 0.004, r + z + math.sin(math.tau * k / n) * q) for k in range(n)], c)
    self.add(flat(0, 0, m, soup, 20), marks=[flat(-r * 0.25, -r * 0.1, r * 0.5, "#f7dc96"), flat(-r * 0.2, -r * 0.05, r * 0.32, "#efc978"), flat(r * 0.35, -r * 0.35, r * 0.27, CREAM), flat(r * 0.35, -r * 0.35, r * 0.13, "#f0a94a"), flat(r * 0.3, r * 0.35, r * 0.3, "#d99a84"), flat(-r * 0.35, r * 0.5, r * 0.2, LEAF)], casts=False)
    self.add(([(-r * 0.75, h * 0.8, r * 1.55), (-r * 0.2, h * 0.8, r * 1.72), (-r * 0.2, h * 1.75, r * 1.8), (-r * 0.75, h * 1.75, r * 1.62)], NORI), casts=False)
    if steam:
        self.steam(0.02, r, 0.26, 0.022, y=h * 1.3)


@piece
def stockpot(self: Place, r: float = 0.24, h: float = 0.42, color: str = STEEL, steam: float = 0.7) -> None:
    """A great pot of broth with its two handles."""
    self.drum(0, 0, r, r, h, color, top="#e2b170", n=20, bands=((0.9, 1.0, light(color, 0.5)), (0.12, 0.18, shadow(color, 0.2))))
    for s in (-1, 1):
        self.box(s * (r + 0.03) - 0.03, h * 0.68, r - 0.05, 0.06, 0.035, 0.1, shadow(color, 0.3))
    if steam:
        self.steam(0, r, steam, 0.06, 4, y=h + 0.03)


@piece
def noodle_boiler(self: Place, w: float = 0.7, h: float = 0.86, d: float = 0.5, n: int = 3) -> None:
    """The boiler of noodles, with its baskets of wire hanging from the edge."""
    self.box(-w / 2, 0, 0, w, h, d, STEEL, side=shadow(STEEL, 0.12), top="#dfe7e6", marks=[(self.front(-w / 2 + 0.05, 0.12, w / 2 - 0.05, h - 0.2, 0), shadow(STEEL, 0.1)), (self.front(-0.05, h - 0.14, 0.05, h - 0.07, 0), CORAL)])
    for i in range(n):
        x = -w / 2 + w * (i + 0.5) / n
        self.drum(x, h, d * 0.5, 0.06, 0.09, "#c9b48c", top="#f3dc9c", r2=0.075, n=12)
        self.add(([(x - 0.012, h + 0.08, d * 0.35), (x + 0.012, h + 0.08, d * 0.35), (x + 0.03, h + 0.24, d * 0.05), (x + 0.006, h + 0.24, d * 0.05)], DARK))
    self.steam(0, d * 0.5, 0.6, 0.06, 5, y=h + 0.1)


@piece
def ticket_machine(self: Place, w: float = 0.62, h: float = 1.6, d: float = 0.42, title: str = "食券", color: str = CREAM) -> None:
    """The machine where one buys the ticket of a dish before one sits down."""
    from vectorframes.places import Glow

    a, b = -w / 2, w / 2
    marks = [(self.front(a + 0.03, h - 0.26, b - 0.03, h - 0.04, 0), CORAL), *self.write(title, 0, h - 0.215, 0, 0.13, CREAM)]
    for j in range(4):
        for i in range(4):
            x, y, c = a + 0.05 + i * (w - 0.1) / 4, h - 0.42 - j * 0.135, (CORAL, BUTTER, TEAL, "#e08fa3", CREAM)[(i * 2 + j * 3) % 5]
            marks += [(self.front(x, y, x + (w - 0.1) / 4 - 0.02, y + 0.11, 0), Glow(light(c, 0.35))), (ring(x + (w - 0.1) / 8 - 0.01, y + 0.065, 0, 0.03, 10), shadow(c, 0.3) if c != CREAM else CORAL)]
    marks += [(self.front(a + 0.06, 0.5, b - 0.06, 0.74, 0), INK), (self.front(b - 0.18, 0.62, b - 0.1, 0.635, 0), BUTTER), (self.front(a + 0.1, 0.56, a + 0.3, 0.67, 0), Glow("#8fd3c4")), (self.front(a, 0, b, 0.1, 0), INK)]
    self.box(a, 0, 0, w, h, d, color, side=shadow(color, 0.12), top=light(color, 0.3), marks=marks)


@method
def slips(self: Place, words: Sequence[str], a: float, b: float, y: float, z: float, h: float = 0.46, w: float = 0.13, color: str = "#f3dcae", ink: str = INK, every: int = 3) -> None:
    """The names of the dishes on slips of wood that hang on a wall, from x a to x b; y: their lower edge."""
    n = len(words)
    for i, word in enumerate(words):
        x = a + (b - a) * (i + 0.5) / n
        c = CORAL if every and i % every == every - 1 else ink
        k = min(h * 0.86 / max(1, len(word)), w * 0.82)
        self.box(x - w / 2, y, z - 0.012, w, h, 0.012, color, marks=self.write(word, x, y + h - (h - k * len(word)) / 2, z - 0.012, k, c, down=True))


# ----------------------------------------------------------------------------- sushi
@piece
def sushi(self: Place, kind: str = "tuna", s: float = 0.075) -> None:
    """One piece of sushi, seen from its long side. kind: tuna, salmon, prawn, egg, roll, ikura, or cucumber."""
    if kind in ("roll", "cucumber"):
        c = SALMON if kind == "roll" else LEAF
        for x in (-s * 0.55, s * 0.55):
            self.drum(x, 0, s * 0.5, s * 0.5, s * 0.75, NORI, top=WHITE, n=12)
            self.add(([(x + math.cos(math.tau * k / 10) * s * 0.22, s * 0.755, s * 0.5 + math.sin(math.tau * k / 10) * s * 0.22) for k in range(10)], c), casts=False)
        return
    if kind == "ikura":
        self.drum(0, 0, s * 0.5, s * 0.72, s * 0.7, NORI, top="#ee8a55", n=14)
        self.add(*((ring(-s * 0.42 + i * s * 0.28, s * 0.78, s * 0.3, s * 0.14, 8), "#f3a06a" if i % 2 else "#e97c4c") for i in range(4)), casts=False)
        return
    c = {"tuna": TUNA, "salmon": SALMON, "prawn": PRAWN, "egg": EGG}[kind]
    self.box(-s * 0.85, 0, 0, s * 1.7, s * 0.5, s * 0.8, WHITE, top=WHITE)
    top = [(-s * 1.05, s * 0.38, 0.0), (s * 1.05, s * 0.38, 0.0), (s * 0.95, s * 0.86, 0.0), (-s * 0.95, s * 0.86, 0.0)]
    self.box(-s, s * 0.45, -0.004, s * 2, s * 0.4, s * 0.88, c, top=light(c, 0.2), marks=[] if kind == "egg" else [([(-s * 0.7 + i * s * 0.45, s * 0.45, -0.004), (-s * 0.62 + i * s * 0.45, s * 0.45, -0.004), (-s * 0.42 + i * s * 0.45, s * 0.85, -0.004), (-s * 0.5 + i * s * 0.45, s * 0.85, -0.004)], light(c, 0.5)) for i in range(4)])
    if kind == "egg":
        self.add(([(-s * 0.16, 0, -0.008), (s * 0.16, 0, -0.008), (s * 0.16, top[2][1], -0.008), (-s * 0.16, top[2][1], -0.008)], NORI), casts=False)


@piece
def plate(self: Place, color: str = CORAL, r: float = 0.095, kind: str = "tuna", n: int = 2) -> None:
    """A small plate with n pieces of sushi; the colour of its rim says the price. kind="": empty."""
    self.drum(0, 0, r, r * 0.55, 0.018, CREAM, top=color, r2=r, n=18)
    self.add(([(math.cos(math.tau * k / 16) * r * 0.78, 0.0185, r + math.sin(math.tau * k / 16) * r * 0.78) for k in range(16)], light(CREAM, 0.4)), casts=False)
    if kind:
        s = r * 0.42
        for i in range(n):
            self.sushi((i - (n - 1) / 2) * r * 0.3, r * (0.55 + 0.7 * i), kind, s, y=0.02)


@piece
def sushi_belt(self: Place, w: float = 3.0, d: float = 0.3, h: float = 0.12, speed: float = 0.12, step: float = 0.3, color: str = STEEL) -> None:
    """The belt of a kaiten sushi, that carries its plates to the right for ever. y: the counter on which it runs."""
    kinds, rims = ("tuna", "roll", "egg", "salmon", "ikura", "prawn", "cucumber"), (CORAL, INDIGO, BUTTER, TEAL, "#e08fa3", CREAM, LEAF)
    self.box(-w / 2, 0, 0, w, h, d, color, side=shadow(color, 0.15), top="#7a8398", marks=[(self.front(-w / 2, h * 0.7, w / 2, h, 0), light(color, 0.4))])
    n, loop = len(kinds), len(kinds) * step
    with self.moving(speed, loop):
        for k in range(-math.ceil((w / 2 + loop) / step), math.floor((w / 2) / step) + 1):
            x = k * step
            if x < -w / 2 - loop + 0.1:
                continue
            self.add(([(x + step / 2 - 0.006, h + 0.003, 0.02), (x + step / 2 + 0.006, h + 0.003, 0.02), (x + step / 2 + 0.006, h + 0.003, d - 0.02), (x + step / 2 - 0.006, h + 0.003, d - 0.02)], "#636c82"))
            self.plate(x, d / 2 - 0.095, rims[k % n], 0.095, kinds[k % n], y=h + 0.004)


@piece
def fish_case(self: Place, w: float = 1.4, d: float = 0.34, h: float = 0.26) -> None:
    """The low case of glass with the fish of the day, on the counter of a sushi bar; seen from who eats."""
    from vectorframes.places import Glow

    self.box(-w / 2, 0, 0, w, 0.07, d, PALE, top="#eaf3f2")
    n = max(3, round(w / 0.19))
    for i in range(n):
        x, c = -w / 2 + w * (i + 0.5) / n, (TUNA, SALMON, "#f1e3da", PRAWN, EGG, "#c9d3d6")[i % 6]
        self.box(x - w / n * 0.38, 0.07, 0.08, w / n * 0.76, 0.055, 0.17, c, top=light(c, 0.25), marks=[([(x - w / n * 0.3 + k * 0.04, 0.07, 0.08), (x - w / n * 0.3 + k * 0.04 + 0.008, 0.07, 0.08), (x - w / n * 0.3 + k * 0.04 + 0.024, 0.125, 0.08), (x - w / n * 0.3 + k * 0.04 + 0.016, 0.125, 0.08)], light(c, 0.5)) for k in range(3)])
        self.add(([(x + w / n * 0.38, 0.07, 0.07), (x + w / n * 0.5, 0.07, 0.07), (x + w / n * 0.46, 0.16, 0.07)], LEAF), casts=False)
    glass = Glow("#e6f3f2")
    for q in (self.front(-w / 2, h, w / 2, h + 0.014, 0.0), self.front(-w / 2, 0.07, -w / 2 + 0.012, h, 0.0), self.front(w / 2 - 0.012, 0.07, w / 2, h, 0.0)):
        self.add((q, glass), casts=False)
    for u in (0.12, 0.62):
        self.add(([(-w / 2 + w * u, 0.09, -0.002), (-w / 2 + w * u + 0.03, 0.09, -0.002), (-w / 2 + w * u + 0.11, h - 0.01, -0.002), (-w / 2 + w * u + 0.08, h - 0.01, -0.002)], glass), casts=False)
    self.add((self.lay(-w / 2, 0.0, w / 2, d, h + 0.014), "#d5e6e6"), casts=False)


@piece
def bamboo(self: Place, h: float = 3.0, n: int = 5, w: float = 0.7, color: str = "#8fae62") -> None:
    """A clump of bamboo with its leaves."""
    for i in range(n):
        x, t, z = -w / 2 + w * (i + 0.5) / n + self.r.uniform(-0.05, 0.05), h * self.r.uniform(0.75, 1.05), self.r.uniform(0, 0.3)
        lean, c = self.r.uniform(-0.12, 0.12), mix(color, self.r.choice(("#5f9069", "#cfd98a")), self.r.uniform(0.0, 0.4))
        self.add(([(x - 0.03, 0, z), (x + 0.03, 0, z), (x + 0.022 + lean, t, z), (x - 0.022 + lean, t, z)], c), marks=[([(x - 0.034 + lean * k / 8, t * k / 8, z), (x + 0.034 + lean * k / 8, t * k / 8, z), (x + 0.034 + lean * k / 8, t * k / 8 + 0.025, z), (x - 0.034 + lean * k / 8, t * k / 8 + 0.025, z)], light(c, 0.45)) for k in range(1, 8)])
    self.leaves(0, h * 0.78, -0.03, w * 1.7, h * 0.55, int(34 * h), ("#5f9069", "#86b266", "#b4cf72"), (0.1, 0.2))


# ----------------------------------------------------------------------------- clothes
def garment(x: float, y: float, z: float, w: float, kind: str, c: str, line: str = CREAM) -> list[Face]:
    """Marks or a sheet: a piece of clothing seen from the front, hung from (x, y). kind: shirt, tee, dress, coat, trousers, skirt."""
    q = lambda *ps, k=c: ([(x + u * w, y + v * w, z) for u, v in ps], k)
    dark = shadow(c, 0.18)
    if kind == "trousers":
        return [q((-0.26, 0), (0.26, 0), (0.34, -1.5), (0.06, -1.5), (0, -0.45), (-0.06, -1.5), (-0.34, -1.5)), q((-0.26, 0), (0.26, 0), (0.27, -0.1), (-0.27, -0.1), k=dark)]
    if kind == "skirt":
        return [q((-0.24, 0), (0.24, 0), (0.46, -0.85), (-0.46, -0.85)), *(q((u * 0.5, -0.1), (u * 0.5 + 0.02, -0.1), (u + 0.03, -0.85), (u, -0.85), k=dark) for u in (-0.25, 0.0, 0.25)), q((-0.24, 0), (0.24, 0), (0.25, -0.1), (-0.25, -0.1), k=dark)]
    long, wide, sleeve = {"tee": (0.95, 0.31, 0.34), "shirt": (1.0, 0.32, 0.78), "coat": (1.5, 0.38, 0.86), "dress": (1.55, 0.5, 0.3)}[kind]
    waist = 0.24 if kind == "dress" else wide
    out = [q((s * 0.2, -0.04), (s * 0.36, -0.12), (s * (0.36 + sleeve * 0.34), -0.12 - sleeve), (s * (0.2 + sleeve * 0.32), -0.18 - sleeve), (s * 0.28, -0.4), k=mix(c, dark, 0.5)) for s in (-1, 1)]
    out += [q((-0.14, 0), (0.14, 0), (0.36, -0.12), (0.29, -0.42), (waist, -0.6), (wide, -long), (-wide, -long), (-waist, -0.6), (-0.29, -0.42), (-0.36, -0.12)), q((-0.13, 0.0), (0.13, 0.0), (0.0, -0.14), k=dark)]
    if kind == "coat":
        out += [q((-0.012, -0.14), (0.012, -0.14), (0.012, -long), (-0.012, -long), k=dark), *(q((s * 0.13, 0), (s * 0.02, -0.4), (s * 0.18, -0.24), k=light(c, 0.2)) for s in (-1, 1)), *(q((0.04, v), (0.09, v), (0.09, v - 0.05), (0.04, v - 0.05), k=line) for v in (-0.5, -0.72, -0.94))]
    elif kind == "tee":
        out += [q((-0.16, -0.36), (0.16, -0.36), (0.16, -0.62), (-0.16, -0.62), k=line)]
    elif kind == "shirt":
        out += [q((-wide * 0.98, v), (wide * 0.98, v), (wide * 0.98, v - 0.07), (-wide * 0.98, v - 0.07), k=line) for v in (-0.5, -0.72)]
    elif kind == "dress":
        out += [q((-0.25, -0.56), (0.25, -0.56), (0.25, -0.64), (-0.25, -0.64), k=line), *(q((u * 0.6, -0.8), (u * 0.6 + 0.02, -0.8), (u + 0.02, -long), (u, -long), k=dark) for u in (-0.25, 0.02, 0.27))]
    return out


@piece
def rail(self: Place, w: float = 1.4, h: float = 1.45, kinds: str = "coat dress shirt tee", colors: Sequence[str] = RAIL, posts: bool = True, dense: float = 0.13, color: str = INK, size: float = 0.42) -> None:
    """A rail of clothes on hangers, one behind the other, a little turned; posts=False: fixed to a wall."""
    names = kinds.split()
    if posts:
        for x in (-w / 2, w / 2 - 0.03):
            self.box(x, 0, 0.18, 0.03, h, 0.03, color)
            self.box(x, 0, 0, 0.03, 0.03, 0.4, color)
    self.box(-w / 2, h, 0.18, w, 0.03, 0.03, color)
    n = max(2, int((w - 0.36) / dense))
    for i in range(n):
        x = -w / 2 + 0.2 + (w - 0.4) * i / (n - 1)
        with self.at(x, 0.2 - 0.006 * i, turn=38):
            self.add(([(-0.008, h - 0.1, 0), (0.008, h - 0.1, 0), (0.008, h + 0.04, 0), (-0.008, h + 0.04, 0)], STEEL), *garment(0, h - 0.09, 0, size * self.r.uniform(0.94, 1.04), names[i * len(names) // n], colors[(i * 5 + 2) % len(colors)]))


@piece
def mannequin(self: Place, h: float = 1.72, top: str = "coat", color: str = CORAL, below: str = "trousers", other: str = INDIGO, skin: str = "#e9dcc6", hat: str = "", scarf: str = "") -> None:
    """A figure of a shop, without a face, dressed. top: a kind of `garment`; below="" under a dress."""
    s = h / 1.72
    q = lambda *ps: [(x * s, y * s, 0.02) for x, y in ps]
    self.drum(0, 0, 0.1, 0.2, 0.03, STEEL, n=16)
    legs = [(q((u - 0.05, 0.03), (u + 0.05, 0.03), (u + 0.075, 0.8), (u - 0.075, 0.8)), skin) for u in (-0.1, 0.1)]
    arms = [(q((t * 0.19, 1.38), (t * 0.25, 1.36), (t * 0.36, 0.86), (t * 0.3, 0.84)), skin) for t in (-1, 1)]
    self.add(*legs, *arms, (q((-0.045, 1.38), (0.045, 1.38), (0.045, 1.54), (-0.045, 1.54)), skin), casts=False)
    self.add((ring(0, 1.6 * s, 0.02, 0.105 * s, 20, 1.2), skin))
    if below:
        self.add(*garment(0, 0.93 * s, 0.01, 0.56 * s, below, other))
    self.add(*garment(0, 1.43 * s, 0.0, 0.62 * s, top, color))
    if scarf:
        self.add((q((-0.12, 1.36), (0.12, 1.36), (0.1, 1.46), (-0.1, 1.46)), scarf), (q((0.02, 1.4), (0.12, 1.4), (0.14, 1.05), (0.05, 1.05)), light(scarf, 0.12)), casts=False)
    if hat:
        self.add((q((-0.2, 1.68), (0.2, 1.68), (0.2, 1.71), (-0.2, 1.71)), shadow(hat, 0.15)), (q((-0.105, 1.7), (0.105, 1.7), (0.085, 1.82), (-0.085, 1.82)), hat), casts=False)


@method
def folded(self: Place, a: float, b: float, y: float, z: float, d: float = 0.28, high: int = 4, colors: Sequence[str] = GOODS, w: float = 0.27) -> None:
    """Piles of folded clothes, from x a to x b at height y."""
    n = max(1, int((b - a) / (w + 0.03)))
    for i in range(n):
        x, k = a + (b - a) * (i + 0.5) / n, self.r.randint(max(1, high - 2), high)
        for j in range(k):
            c = colors[(i * 3 + j * 2) % len(colors)]
            self.box(x - w / 2 + self.r.uniform(0, 0.012), y + j * 0.045, z, w - 0.012, 0.04, d, c, top=light(c, 0.2), marks=[(self.front(x - w / 2, y + j * 0.045 + 0.017, x + w / 2 - 0.02, y + j * 0.045 + 0.023, z), shadow(c, 0.25))])


@piece
def fitting_room(self: Place, w: float = 1.0, h: float = 2.2, color: str = CORAL, wall: str = "#e9d3b0", open: float = 0.0) -> None:
    """A fitting room behind its curtain, 0.9 deep; open: 0 to 0.7 of its width."""
    self.box(-w / 2 - 0.05, 0, 0, 0.05, h + 0.1, 0.9, wall)
    self.box(w / 2, 0, 0, 0.05, h + 0.1, 0.9, wall)
    self.box(-w / 2 - 0.05, h, 0, w + 0.1, 0.12, 0.9, wall, top=light(wall, 0.3))
    if open:
        self.add((self.front(-w / 2, 0, w / 2, h, 0.86), light(wall, 0.1)))
        self.mirror(0, 0.84, w * 0.5, 1.4, WOOD, y=0.4)
    s = w * (1 - open)
    self.curtain(w / 2 - s / 2, 0.06, s, h - 0.12, color, max(3, int(7 * (1 - open) + 1)), y=0.08)


@piece
def handbag(self: Place, w: float = 0.24, color: str = CORAL) -> None:
    from vectorframes.place_streets import hoop

    h = w * 0.72
    self.add(*hoop(0, h, 0.03, w * 0.26, 0.014, shadow(color, 0.25), 16), casts=False)
    self.box(-w / 2, 0, 0, w, h, w * 0.35, color, top=light(color, 0.2), marks=[([(-w / 2, h, 0), (w / 2, h, 0), (w * 0.35, h * 0.5, 0), (-w * 0.35, h * 0.5, 0)], shadow(color, 0.12)), (self.front(-0.015, h * 0.42, 0.015, h * 0.55, 0), BUTTER)])


@piece
def shoes(self: Place, color: str = CORAL, s: float = 0.2) -> None:
    """A pair of shoes, from the side."""
    for k, z in ((0.0, 0.09), (0.05, 0.0)):
        q = lambda *ps, k=k, z=z: [(x * s + k, y * s, z) for x, y in ps]
        self.add((q((-0.6, 0.1), (0.62, 0.1), (0.6, 0.26), (0.2, 0.38), (-0.05, 0.62), (-0.58, 0.62)), color), (q((-0.62, 0), (0.64, 0), (0.64, 0.12), (-0.62, 0.12)), CREAM), (q((-0.02, 0.5), (0.18, 0.38), (0.12, 0.33), (-0.08, 0.45)), CREAM))
