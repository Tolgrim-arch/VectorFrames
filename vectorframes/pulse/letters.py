"""Pixel letters drawn for VectorFrames: capitals, figures and signs, with the accents of Spanish. Needs numpy.

`small` is the 5x7 alphabet; `big` is the same drawn with double pixels, its steps smoothed and its strokes thickened, for titles.
"""

from __future__ import annotations

import functools
import unicodedata

import numpy as np

_ROWS = """
A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ###.. #..#. #...# #...# #...# #..#. ###..
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .###.
H #...# #...# #...# ##### #...# #...# #...#
I ### .#. .#. .#. .#. .#. ###
J ..### ...#. ...#. ...#. ...#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# ##..# ##..# #.#.# #..## #..## #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# ##.## #...#
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 .#. ##. .#. .#. .#. .#. ###
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ####. ....# ....# .###. ....# ....# ####.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 ..##. .#... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. ..#.. .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ...#. .##..
. . . . . . . #
, .. .. .. .. .. .# #.
: . . # . . # .
; .. .. .# .. .. .# #.
! # # # # # . #
¡ # . # # # # #
? .###. #...# ....# ...#. ..#.. ..... ..#..
¿ ..#.. ..... ..#.. .#... #.... #...# .###.
- .... .... .... #### .... .... ....
_ ..... ..... ..... ..... ..... ..... #####
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
= .... .... #### .... #### .... ....
/ ....# ....# ...#. ..#.. .#... #.... #....
% ##..# ##..# ...#. ..#.. .#... #..## #..##
' # # . . . . .
" #.# #.# ... ... ... ... ...
( .# #. #. #. #. #. .#
) #. .# .# .# .# .# #.
< ...# ..#. .#.. #... .#.. ..#. ...#
> #... .#.. ..#. ...# ..#. .#.. #...
* ..... #.#.# .###. ##### .###. #.#.# .....
× ..... #...# .#.#. ..#.. .#.#. #...# .....
· . . . # . . .
° ### #.# ### ... ... ... ...
@ .###. #...# #.### #.#.# #.### #.... .####
# .#.#. .#.#. ##### .#.#. ##### .#.#. .#.#.
& .##.. #..#. #.#.. .#... #.#.# #..#. .##.#
$ ..#.. .#### #.#.. .###. ..#.# ####. ..#..
~ ..... ..... .#... #.#.# ...#. ..... .....
→ ..... ..#.. ...#. ##### ...#. ..#.. .....
← ..... ..#.. .#... ##### .#... ..#.. .....
↑ ..#.. .###. #.#.# ..#.. ..#.. ..#.. ..#..
↓ ..#.. ..#.. ..#.. ..#.. #.#.# .###. ..#..
♥ .#.#. ##### ##### ##### .###. ..#.. .....
★ ..#.. ..#.. ##### .###. .###. #...# .....
"""
_MARKS = {"\u0301": ("..#", ".#."), "\u0303": (".#.#", "#.#."), "\u0308": ("#.#", "..."), "\u0300": ("#..", ".#.")}
TOP = 3                                                       # rows above the letters, for the accents


def _grid(rows) -> np.ndarray:
    return np.array([[c == "#" for c in r] for r in rows], bool)


GLYPHS = {r.split(" ")[0]: _grid(r.split(" ")[1:]) for r in _ROWS.strip().splitlines()}


def glyph(ch: str) -> np.ndarray:
    """One character, 10 rows high: three for the accent and seven for the letter."""
    parts = unicodedata.normalize("NFD", ch.upper())
    base = parts[0]
    if base == " ":
        return np.zeros((TOP + 7, 3), bool)
    if base not in GLYPHS:
        raise ValueError(f"the pixel alphabet has no {ch!r}: it has capitals, figures and {' '.join(k for k in GLYPHS if not k.isalnum())}")
    g = GLYPHS[base]
    out = np.zeros((TOP + 7, g.shape[1]), bool)
    out[TOP:] = g
    for m in parts[1:]:
        if m in _MARKS:
            a = _grid(_MARKS[m])
            if a.shape[1] > g.shape[1]:
                a = a[:, :g.shape[1]]
            x = (g.shape[1] - a.shape[1] + 1) // 2
            out[:2, x:x + a.shape[1]] |= a
    return out


def _double(a: np.ndarray) -> np.ndarray:
    """Twice as large with its diagonal steps filled; no corner is cut, or a D would read as an O."""
    p = np.pad(a, 1)
    c, u, d, lf, r = p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
    out = np.zeros((a.shape[0] * 2, a.shape[1] * 2), bool)
    ul, ur, dl, dr = p[:-2, :-2], p[:-2, 2:], p[2:, :-2], p[2:, 2:]
    out[0::2, 0::2] = c | (lf & u & ~ul & ~d & ~r)            # with the corner behind also drawn it is a joint, as in H, and stays square
    out[0::2, 1::2] = c | (u & r & ~ur & ~lf & ~d)
    out[1::2, 0::2] = c | (d & lf & ~dl & ~r & ~u)
    out[1::2, 1::2] = c | (r & d & ~dr & ~u & ~lf)
    return out


@functools.lru_cache(maxsize=4096)
def line(text: str, size: str = "small", gap: int | None = None) -> np.ndarray:
    """A line of text as a mask. sizes: small (7 px high), bold (7 px, thick), big (14 px, thick), huge (28 px, thick)."""
    if size not in ("small", "bold", "big", "huge"):
        raise ValueError(f"text size {size!r}: use small, bold, big or huge")
    gap = {"small": 1, "bold": 1, "big": 2, "huge": 3}[size] if gap is None else gap
    parts = []
    for ch in text:
        g = glyph(ch)
        if size in ("big", "huge"):
            g = _double(g)
        if size == "huge":
            g = _double(g)
        if size != "small":
            wide = {"bold": 1, "big": 1, "huge": 3}[size]
            q = np.pad(g, ((0, 0), (0, wide)))
            for k in range(1, wide + 1):
                q[:, k:k + g.shape[1]] |= g
            g = q
        parts += [g, np.zeros((g.shape[0], gap), bool)]
    return np.concatenate(parts[:-1], 1) if parts else np.zeros((TOP + 7, 0), bool)


def width(text: str, size: str = "small") -> int:
    return line(text, size).shape[1]


def height(size: str = "small") -> int:
    """Height of the capitals, without accents."""
    return {"small": 7, "bold": 7, "big": 14, "huge": 28}[size]


__all__ = ["GLYPHS", "TOP", "glyph", "height", "line", "width"]
