"""Procedural pixel-art backgrounds: planes at different depths, one pixel size, a short palette, parallax in whole pixels.

    look.py    def bg(id, pan=None): return pixelscape(id, "city", palette=PALETTE_BG, seed=4, pan=pan)
    video.py   bg("bg", pan=keys((0, 0), (s.duration, 60, "linear")))      # pan: art pixels that the nearest plane travels

The haze is the distance: each plane is a mix of the horizon and the ink, never a new colour. Skies change tone with an ordered dither.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable
from typing import Any

from vectorframes.animation import Anim, Key
from vectorframes.elements import Group, Path, _n
from vectorframes.motion import _Derived

_BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
Grid = list[list[int]]  # colour index per art pixel, -1 = transparent

# sky (top to horizon), ink = the darkest near plane, light = windows, stars, sun
PALETTES: dict[str, dict[str, Any]] = {
    "dusk": {"sky": ("#2b2f55", "#6a4a78", "#c66b6d", "#f2b179"), "ink": "#1c1b30", "light": "#ffe3a3"},
    "night": {"sky": ("#0d1226", "#17224a", "#28407a", "#4d6fa3"), "ink": "#080b18", "light": "#f6e7b0"},
    "morning": {"sky": ("#7fb2d6", "#a9cfe0", "#d6e6dc", "#f7ecd0"), "ink": "#2f4a52", "light": "#fff8e0"},
    "mint": {"sky": ("#1f4a4c", "#3b7a6e", "#86b48d", "#dfe3b0"), "ink": "#122b30", "light": "#fff2c4"},
    "ember": {"sky": ("#24141c", "#57202a", "#a33a2c", "#ee8a3c"), "ink": "#150b10", "light": "#ffd27a"},
    "mono": {"sky": ("#d9d4c7", "#cbc5b6", "#bdb6a6", "#aea694"), "ink": "#35322c", "light": "#f5f1e6"},
}
KINDS = ("mountains", "city", "forest", "sea", "space", "cave")


def _mix(a: str, b: str, k: float) -> str:
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02x}" for i in (1, 3, 5))


def _paths(id: str, grid: Grid, colors: list[str], px: float) -> list[Path]:
    """One path per colour, from horizontal runs that are merged downwards when the next row repeats them."""
    rects: dict[int, list[str]] = {}
    alive: dict[tuple[int, int, int], int] = {}  # (x, run, colour) -> first row

    def close(key: tuple[int, int, int], y0: int, y1: int) -> None:
        x, run, c = key
        rects.setdefault(c, []).append(f"M{_n(x * px)} {_n(y0 * px)}h{_n(run * px)}v{_n((y1 - y0) * px)}h{_n(-run * px)}z")

    for y, row in enumerate([*grid, []]):
        now, x = {}, 0
        while x < len(row):
            c, x0 = row[x], x
            while x < len(row) and row[x] == c:
                x += 1
            if c >= 0:
                key = (x0, x - x0, c)
                now[key] = alive.pop(key, y)
        for key, y0 in alive.items():
            close(key, y0, y)
        alive = now
    return [Path(f"{id}_c{c}", d="".join(ds), fill=colors[c]) for c, ds in sorted(rects.items())]


def _ridge(rng: random.Random, n: int, base: float, amp: float, rough: float) -> list[int]:
    """A skyline in whole pixels: three waves without a common period."""
    ph = [rng.uniform(0, math.tau) for _ in range(3)]
    f = [rng.uniform(0.8, 1.2) * rough * k for k in (1, 2.3, 5.1)]
    return [round(base - amp * (0.62 * math.sin(x * f[0] + ph[0]) + 0.28 * math.sin(x * f[1] + ph[1]) + 0.1 * math.sin(x * f[2] + ph[2]))) for x in range(n)]


def _blank(w: int, h: int) -> Grid:
    return [[-1] * w for _ in range(h)]


def _fill_below(g: Grid, top: list[int], c: int) -> None:
    for x, y0 in enumerate(top):
        for y in range(max(0, y0), len(g)):
            g[y][x] = c


def _sky(w: int, h: int, horizon: int, n: int) -> Grid:
    g = _blank(w, h)
    for y in range(h):
        v = min(1.0, y / max(1, horizon)) * (n - 1)
        for x in range(w):
            # flat bands, with a dithered seam between them: calm areas stay calm
            k, f = int(v), v - int(v)
            g[y][x] = min(n - 1, k + (max(0.0, min(1.0, (f - 0.62) / 0.38)) > (_BAYER[y % 4][x % 4] + 0.5) / 16))
    return g


def _mountains(g: Grid, rng: random.Random, depth: float, horizon: int, c: dict[str, int]) -> None:
    h = len(g)
    top = _ridge(rng, len(g[0]), horizon + h * (0.02 + 0.3 * depth), h * (0.075 + 0.02 * depth), 0.085 - 0.035 * depth)
    _fill_below(g, top, c["body"])
    for x, y0 in enumerate(top):  # the side that faces the light, in broken strokes
        if x and top[x - 1] > y0 - 1:
            for y in range(y0, min(h, y0 + 3 + (x * 7 + y0) % 9)):
                if (x + y) % 5:
                    g[y][x] = c["lit"]


def _city(g: Grid, rng: random.Random, depth: float, horizon: int, c: dict[str, int]) -> None:
    h, w, x = len(g), len(g[0]), -rng.randint(0, 5)
    while x < w:
        bw = rng.randint(9, 15) + round(12 * depth)
        top = round(horizon + h * (0.3 * depth - 0.02) - rng.uniform(0.03, 0.17) * h)
        roof = rng.choice(("flat", "flat", "step", "mast", "tank"))
        for i in range(bw):
            if 0 <= x + i < w:
                y0 = top + (4 if roof == "step" and (i < 3 or i >= bw - 3) else 0)
                for y in range(max(0, y0), h):
                    g[y][x + i] = c["lit"] if i >= bw - 2 else c["body"]
        extra = [(bw // 2, -k) for k in range(1, 9)] if roof == "mast" else [(3 + i, -1 - k) for i in range(5) for k in range(4 if i in (0, 4) else 5)] if roof == "tank" else []
        for i, k in extra:
            if 0 <= x + i < w and 0 <= top + k < h:
                g[top + k][x + i] = c["body"]
        step = 5 if depth > 0.4 else 4
        for y in range(top + 6, h - 1, step + 1):  # windows in columns; whole floors stay dark
            if rng.random() < 0.35:
                continue
            for i in range(2, bw - 4, step):
                if rng.random() < 0.38 and 0 <= x + i < w - 1:
                    for a in range(2):
                        g[y][x + i + a] = c["light"]
        x += bw + (rng.randint(0, 4) if depth < 0.7 else rng.randint(2, 9))


def _forest(g: Grid, rng: random.Random, depth: float, horizon: int, c: dict[str, int]) -> None:
    h, w = len(g), len(g[0])
    ground = _ridge(rng, w, horizon + h * (0.06 + 0.33 * depth), h * 0.018, 0.06)
    _fill_below(g, ground, c["body"])
    x = -4
    while x < w + 6:
        tall = round((0.055 + 0.13 * depth) * h * rng.uniform(0.7, 1.25))
        foot = ground[max(0, min(w - 1, x))]
        for k in range(tall):  # tiers that widen and step back
            tier = max(4, tall // 5)
            half = round(k / tall * tall * 0.2 + (k % tier) / tier * tall * 0.09)
            for i in range(-half, half + 1):
                y = foot - tall + k + 2
                if 0 <= x + i < w and 0 <= y < h:
                    g[y][x + i] = c["lit"] if i > half * 0.35 and k % tier > tier // 2 and (i + k) % 3 else c["body"]
        x += max(4, round(tall * rng.uniform(0.22, 0.5)))


def _sea(g: Grid, rng: random.Random, depth: float, horizon: int, c: dict[str, int]) -> None:
    h, w = len(g), len(g[0])
    y0 = horizon if depth < 0.2 else round(horizon + (h - horizon) * depth * 0.72)
    _fill_below(g, [y0] * w, c["body"])
    for y in range(y0, h):  # dashes that grow towards the viewer, and the column of light under the sun
        near = (y - horizon) / max(1, h - horizon)
        for _ in range(3 if depth < 0.2 else 2):
            if rng.random() < 0.5 - 0.25 * near:
                centre = rng.random() < 0.6
                x = round(rng.gauss(w * 0.62, 3 + 16 * near)) if centre else rng.randrange(w)
                for i in range(rng.randint(2, 4 + round(12 * near))):
                    if 0 <= x + i < w:
                        g[y][x + i] = c["light"] if centre and rng.random() < 0.9 else c["lit"]


def _cave(g: Grid, rng: random.Random, depth: float, horizon: int, c: dict[str, int]) -> None:
    h, w = len(g), len(g[0])
    floor = _ridge(rng, w, h * (0.7 + 0.16 * depth), h * 0.03, 0.1)
    roof = _ridge(rng, w, h * (0.3 - 0.17 * depth), h * 0.045, 0.12)
    _fill_below(g, floor, c["body"])
    for x in range(w):
        for y in range(max(0, roof[x])):
            g[y][x] = c["body"]
        if floor[x] < h:
            g[max(0, floor[x])][x] = c["lit"]
    for _ in range(round(w / 16)):  # stalactites and stalagmites
        x, n, up = rng.randrange(w), round(h * rng.uniform(0.03, 0.09) * (0.7 + depth)), rng.random() < 0.35
        for k in range(n):
            half = round((1 - k / n) * n * 0.16)
            for i in range(-half, half + 1):
                if 0 <= x + i < w:
                    y = floor[x] - k if up else roof[x] + k
                    if 0 <= y < h:
                        g[y][x + i] = c["lit"] if i == half and half else c["body"]


def _disc(g: Grid, cx: int, cy: int, r: int, c: int) -> None:
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y <= r * r + r * 0.6 and 0 <= cy + y < len(g) and 0 <= cx + x < len(g[0]):
                g[cy + y][cx + x] = c


def pixelscape(id: str, kind: str = "mountains", *, palette: str | dict[str, Any] = "dusk", seed: int = 1, px: int = 8, width: int = 1080, height: int = 1920,
               pan: Anim | None = None, reach: int = 80, horizon: float = 0.5, planes: int = 3, sun: bool = True) -> Group:
    """A background of `kind` (mountains, city, forest, sea, space, cave). Origin: the top left corner of the frame.

    palette: a name in PALETTES or {"sky": colours from top to horizon, "ink": darkest plane, "light": windows, stars and sun}.
    px: side of an art pixel; use the same one for the sprites on top. pan: art pixels travelled by the nearest plane (0 .. reach); far planes move less.
    horizon: fraction of the height. Keep the lower third for captions: planes there are dark and quiet.
    """
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r}: use one of {', '.join(KINDS)}")
    pal = PALETTES.get(palette) if isinstance(palette, str) else palette
    if pal is None:
        raise ValueError(f"unknown palette {palette!r}: use one of {', '.join(PALETTES)}, or a dict with sky, ink and light")
    if width % px or height % px:
        raise ValueError(f"px={px} does not divide {width}x{height}: use 4, 5, 6, 8, 10 or 12, so that every art pixel is whole")
    w, h, sky, rng = width // px, height // px, list(pal["sky"]), random.Random(seed)
    hz = round(h * horizon)
    far = sky[-1]
    root = Group(id)
    if kind == "cave":
        sky = [_mix(far, pal["ink"], 0.55), _mix(far, pal["ink"], 0.35), _mix(far, pal["ink"], 0.5)]
    if kind == "space":
        sky, hz = sky[:-1], h
    base = _sky(w, h, hz, len(sky))
    colors = [*sky, pal["light"], _mix(sky[0], pal["light"], 0.45)]
    lum = sum(int(sky[0][i:i + 2], 16) for i in (1, 3, 5)) / 765
    if kind != "cave" and lum < 0.42:  # stars: few, and only where the sky is dark
        for _ in range(round(w * hz * (0.004 if kind == "space" else 0.0016))):
            x, y = rng.randrange(w), rng.randrange(max(1, round(hz * (1 if kind == "space" else 0.6))))
            base[y][x] = len(sky) + (rng.random() < 0.6)
    if sun and kind not in ("cave", "space"):
        _disc(base, round(w * 0.62), round(hz * (0.9 if kind == "sea" else 0.72)), round(w * 0.1), len(sky))
    root.add(Group(f"{id}_sky", children=_paths(f"{id}_sky", base, colors, px)))
    if kind == "space":
        r = round(w * 0.3)
        for k, (cx, cy, rad) in enumerate(((round(w * 0.7), round(h * 0.3), r), (round(w * 0.2), round(h * 0.62), r // 4))):
            g, tones = _blank(w, h), [_mix(pal["ink"], far, q) for q in (0.25, 0.5, 0.78, 1.0)]
            for y in range(max(0, cy - rad), min(h, cy + rad + 1)):
                for x in range(max(0, cx - rad), min(w, cx + rad + 1)):
                    dx, dy = (x - cx) / rad, (y - cy) / rad
                    if dx * dx + dy * dy <= 1:
                        nz = math.sqrt(max(0.0, 1 - dx * dx - dy * dy))
                        v = max(0.0, min(0.999, (-0.6 * dx - 0.55 * dy + 0.58 * nz) * 0.9 + 0.07 * math.sin(dy * 14 + dx * 3))) * 3.4
                        g[y][x] = min(3, int(v + (_BAYER[y % 4][x % 4] + 0.5) / 16 * 0.6))
            root.add(Group(f"{id}_p{k}", x=_parallax(pan, 0.12 + 0.2 * k, px), children=_paths(f"{id}_p{k}", g, tones, px)))
        return root
    draw: Callable[..., None] = {"mountains": _mountains, "city": _city, "forest": _forest, "sea": _sea, "cave": _cave}[kind]
    for k in range(planes):
        depth = k / max(1, planes - 1)  # 0 far .. 1 near
        body = _mix(far, pal["ink"], 0.22 + 0.78 * depth ** 0.8)
        tones = [body, _mix(body, far, 0.2 if depth < 1 else 0.1), _mix(body, pal["light"], 0.55 + 0.35 * depth)]
        move = 0.15 + 0.85 * depth
        g = _blank(w + (math.ceil(reach * move) if pan else 0), h)
        draw(g, random.Random(seed * 31 + k), depth, hz, {"body": 0, "lit": 1, "light": 2})
        root.add(Group(f"{id}_p{k}", x=_parallax(pan, move, px), children=_paths(f"{id}_p{k}", g, tones, px)))
    return root


def _parallax(pan: Anim | None, move: float, px: int) -> Any:
    return 0.0 if pan is None else _Derived(lambda t: -px * round(pan.value(t) * move))


def drift(speed: float, *, start: float = 0.0) -> Anim:
    """A constant pan of `speed` art pixels per second."""
    return Anim([Key(0.0, start), Key(1000.0, start + speed * 1000.0, "linear")])
